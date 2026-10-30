#!/usr/bin/env python3
"""clusters.py — 输入端知识簇注册表（v6.9.12）。

设计目标（对应用户四点需求中的"聚类 + 防冗余"）：
    1. 持久化簇注册表：聚类结果跨周存活，不再每周无状态重猜。
    2. 增量归簇：新摘要优先匹配已有 open 簇（"沿已有类融入"），
       匹配失败才挂 orphans（单篇不成簇，凑齐 ≥2 篇才开新簇）。
    3. 簇生命周期：open（积累中）→ linked（已路由到课题）→ closed
       （陈旧关闭）。linked/closed 簇不再吸收新成员，但保留在注册
       表中供查重（防止同样的主题未来重复开簇）。
    4. 全部归簇逻辑零 LLM（确定性关键词 Jaccard），LLM 只用于簇内
       提炼（cluster_distill job），成本可控、可回归测试。

用法：
    from weekend_pipeline.clusters import (
        load_clusters, assign_summaries, form_new_clusters,
    )
"""

from __future__ import annotations

import re
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Tuple

from common import file_lock, load_json, now_utc, save_json
from paths import PROJECT_ROOT

try:
    from logger import get_logger
    _log = get_logger("weekend_pipeline")
except Exception:
    _log = None


CLUSTERS_PATH = PROJECT_ROOT / "memory" / "weekend-input" / "clusters.json"

# 簇状态
CLUSTER_OPEN = "open"        # 积累中，可吸收新成员
CLUSTER_LINKED = "linked"    # 已路由到课题（merge/new/expansion 均算）
CLUSTER_CLOSED = "closed"    # 陈旧关闭（长期无新成员且未链接课题）
CLUSTER_DEFERRED = "deferred"  # v6.9.18：路由暂缓（不满足 new 门槛，继续积累）

# 归簇参数（实测标定，见 _kw_similarity 注释）
# v7.2.56（输入端熔断根因修复）双阈值数据标定：对真实孤儿池 200 条样本
# 19900 对 item_similarity 全分布实测——均值 0.028 / 中位 0.011 / p99
# 0.140 / p99.9 0.202 / max 0.440。旧阈值 FORM 0.30 / ASSIGN 0.22 在
# 统计上不可达（≥0.30 对占比 0.005%，度数 ≥2 孤儿 0 条）——5 个周末
# assigned=0 / new_clusters=0 / ideas=0 即 input_pipeline_broken 的直接
# 根因。标定到 p99~p99.5 区间（0.15）：样本对通过率 0.68%、可成团种子
# 58 条；配合 FORM_CLUSTER_DEDUP 0.45 查重 + MIN_CLUSTER_MEMBERS=3 +
# topic_match 四重门槛（成员≥3 + LLM 知识卡 + 方向相关 + 相似度<0.50）
# 防乱聚。
ASSIGN_SIM_THRESHOLD = 0.15       # 新摘要 vs 已有簇：超过即归入
FORM_CLUSTER_SIM_THRESHOLD = 0.15  # orphans 互相之间：超过可聚团
# v6.10.28: 防换皮查重独立阈值——原与聚团共用过严：部分重叠但
# 研究问题不同的合法新方向（如"超快光谱孤儿团 vs 已有 HHG 簇"共享
# 泛词但核心词不同）被挡在簇外，09-19 实测 orphans 积压 567 条、
# assigned=0 即源于此。仅"与已有簇高度重合"（≥0.45）才拒开新簇；
# 聚团阈值本身已由 v7.2.56 按实测分布另行标定（见上）。
FORM_CLUSTER_DEDUP_THRESHOLD = 0.45
# v6.10.28: 相似度摘要正文通道截断（三通道之一，见 summary_similarity）
SUMMARY_TEXT_LIMIT = 500
MIN_CLUSTER_MEMBERS = 3           # 成新簇最少成员数（v6.9.18: 2→3，两篇
                                  # 凑数簇占 08-16 实测 143 簇的绝大多数）
ORPHAN_MAX_AGE_DAYS = 42          # orphan 超龄丢弃（一直凑不成簇的散料）
CLUSTER_STALE_WEEKS = 4           # open 簇 N 周无新成员且未链接 → closed
# v6.10.7: 路由信号（topic_match defer 时回写，供 stale 清理判定）
ROUTE_SIGNAL_ACCUMULATE = "accumulate"  # 高相关但成员 <3 继续积累（抢救对象）
ROUTE_SIGNAL_OFF_TOPIC = "off_topic"    # 主题不对齐（积累无意义，可正常关闭）


# ---------------------------------------------------------------------------
# 注册表 I/O
# ---------------------------------------------------------------------------


def load_clusters(path: Optional[Path] = None) -> Dict[str, Any]:
    """加载簇注册表（不存在返回空骨架）。"""
    path = path or CLUSTERS_PATH
    data = load_json(path, default={})
    if "clusters" not in data:
        data["clusters"] = []
    if "orphans" not in data:
        data["orphans"] = []
    return data


def save_clusters(data: Dict[str, Any], path: Optional[Path] = None) -> None:
    """原子保存簇注册表。"""
    path = path or CLUSTERS_PATH
    path.parent.mkdir(parents=True, exist_ok=True)
    data["updated_at"] = now_utc()
    with file_lock("weekend-clusters"):
        save_json(path, data)


# ---------------------------------------------------------------------------
# 相似度（零 LLM，确定性）
# ---------------------------------------------------------------------------


def _tokenize(text: str) -> set:
    """中英文混合分词：中文 2-gram 滑窗 + 英文单词（v6.9.18）。

    旧实现中文按 {2,8} 贪婪连续切分——中文无空格，整句被切成超长
    token，两个不同句子的 token 集几乎恒不相交，标题相似度对中文
    恒近 0（08-16 实测乱聚与好聚的标题分量无区分度）。2-gram 与
    kb_text 索引同口径（内联实现，避免跨包导入私有函数），长短语
    匹配由相邻 2-gram 组合覆盖。
    """
    if not text:
        return set()
    tokens = set()
    for m in re.finditer(r"[a-zA-Z]{3,}", text.lower()):
        tokens.add(m.group())
    for m in re.finditer(r"[\u4e00-\u9fff]{2,}", text):
        w = m.group()
        for i in range(len(w) - 1):
            tokens.add(w[i : i + 2])
    return tokens


def norm_keyword(kw: str) -> str:
    """关键词归一化（v6.9.14）。

    08-15 实测：GLM 摘要关键词存在同义不同形——"高次谐波产生" vs
    "高次谐波产生 (HHG)"，作为集合成员永不相等。统一去尾部括注、
    去首尾空白、转小写。
    """
    if not kw:
        return ""
    kw = re.sub(r"\s*[（(][^（）()]*[)）]\s*$", "", str(kw)).strip().lower()
    return kw


def kw_set(keywords) -> set:
    """关键词列表 → 归一化集合。"""
    return {norm_keyword(k) for k in (keywords or []) if norm_keyword(k)}


def _jaccard(a: set, b: set) -> float:
    if not a or not b:
        return 0.0
    return len(a & b) / len(a | b)


def _overlap(a: set, b: set) -> float:
    """overlap 系数：|A∩B| / min(|A|,|B|)。

    08-15 实测标定：摘要关键词仅 5-15 个，同子领域两篇论文通常共享
    2-4 个核心词。Jaccard 分母是并集（2 共享/9 并集 ≈ 0.22），对短
    集合系统性偏低——435 对真实摘要最高仅 0.161，阈值 0.22/0.30
    永远达不到，簇零形成、输入链空转。overlap 以较小集合为分母
    （2/5 = 0.40），语义是"这篇的核心词是否落在簇的核心词内"，与
    归簇意图一致。标题 token 分量保持 Jaccard（token 集较长，无此问题）。
    """
    if not a or not b:
        return 0.0
    return len(a & b) / min(len(a), len(b))


def cluster_summary_text(cluster: Dict[str, Any], limit: int = 800) -> str:
    """簇侧文本：簇摘要 + 成员摘要拼接（相似度摘要通道用）。

    v6.10.28: 纯 keywords+title 对"关键词抽取不全但研究同源"的文献
    系统性失配（09-19 实测 10 条新料 assigned=0 全落 orphans）。簇的
    主题信号不只在其关键词，成员摘要正文是关键词缺失时的兜底。
    """
    parts = [cluster.get("summary", "") or ""]
    for m in (cluster.get("member_summaries") or [])[:6]:
        s = (m.get("summary") or "").strip()
        if s:
            parts.append(s)
    return " ".join(parts)[:limit]


def summary_similarity(item: Dict[str, Any], cluster: Dict[str, Any]) -> float:
    """摘要条目 vs 簇的相似度：关键词 overlap 0.5 + 标题 Jaccard 0.25 + 摘要正文 0.25。

    v6.10.28: 新增摘要正文通道（原 0.7/0.3 双通道）。关键词仍是主题
    最强信号，正文 2-gram 作关键词漏提时的兜底；标题权重下调以让位。
    """
    kw_a = kw_set(item.get("keywords"))
    kw_b = kw_set(cluster.get("keywords"))
    ti_a = _tokenize(item.get("title", ""))
    ti_b = _tokenize(cluster.get("title", ""))
    su_a = _tokenize((item.get("summary") or "")[:SUMMARY_TEXT_LIMIT])
    su_b = _tokenize(cluster_summary_text(cluster))
    return (
        0.5 * _overlap(kw_a, kw_b)
        + 0.25 * _jaccard(ti_a, ti_b)
        + 0.25 * _jaccard(su_a, su_b)
    )


def item_similarity(a: Dict[str, Any], b: Dict[str, Any]) -> float:
    """两条摘要之间的相似度（orphan 聚团用），三通道口径与归簇一致。"""
    kw_a = kw_set(a.get("keywords"))
    kw_b = kw_set(b.get("keywords"))
    ti_a = _tokenize(a.get("title", ""))
    ti_b = _tokenize(b.get("title", ""))
    su_a = _tokenize((a.get("summary") or "")[:SUMMARY_TEXT_LIMIT])
    su_b = _tokenize((b.get("summary") or "")[:SUMMARY_TEXT_LIMIT])
    return (
        0.5 * _overlap(kw_a, kw_b)
        + 0.25 * _jaccard(ti_a, ti_b)
        + 0.25 * _jaccard(su_a, su_b)
    )


def cluster_similarity(a: Dict[str, Any], b: Dict[str, Any]) -> float:
    """两簇之间的相似度（v6.9.18 compose 同课题归并注入用）。

    口径与归簇一致：关键词 overlap 0.7 + 标题 Jaccard 0.3。同目标
    课题的多个簇若彼此相似，只注入成员最多簇的知识卡，其余只挂
    信息源——根治 08-16 实测 BSV 课题被 6 个变体簇重复注入。
    """
    return item_similarity(a, b)


# ---------------------------------------------------------------------------
# 增量归簇
# ---------------------------------------------------------------------------


# v7.2.4: orphan → 现有课题直连路由参数（不经簇的补充通道）
# v7.2.57: 0.35 → 0.25——按真实分布重标定（与 v7.2.56 聚类阈值同方法论）。
ORPHAN_ROUTE_SIM_THRESHOLD = 0.25
"""orphan vs 课题文本路由线。口径 = 0.6×关键词命中率 + 0.4×正文 overlap：

关键词命中率（主信号，可解释）＝ orphan 关键词中其全部 2-gram/整词
都出现在课题设想文本里的比例；正文 overlap ＝ orphan 摘要 token 落在
课题文本中的比例（min 集合分母）。

v7.2.57 标定依据：首版 0.35 落在真实分布远端统计不可达——917 孤儿 ×
11 课题实测每孤儿最高分分布 max=0.359 / p99=0.331 / p95=0.288 / p85
≈0.25 / 中位 0.183，≥0.35 仅 1 条（0.1%），通道连续多周零路由（10-29
健康检查 #9 残余项实测）。下调至 0.25（p85 区间）后过线 135 条，其中
86% 同时通过方向词表+核心范式双命中（input_jobs 侧 route_filter 前置
过滤，与 _new_gates 同口径），叠加每课题周上限 5 条防灌水。"""

ORPHAN_ROUTE_MAX_PER_PROPOSAL = 5
"""每课题每周挂载上限（防灌水：低分长尾大量涌入会稀释课题视野）。"""


def _kw_in_text(kw: str, text_tokens: set) -> bool:
    """关键词是否命中课题文本 token 集（v7.2.4）。

    中文词：其全部相邻 2-gram 均在文本 token 集中才算命中（整词级
    匹配，避免单 2-gram 巧合）；英文词：整词（≥3 字符 lower）在集合。
    """
    nk = norm_keyword(kw)
    if not nk:
        return False
    if re.fullmatch(r"[a-z0-9 \-]+", nk):
        words = [w for w in nk.split() if len(w) >= 3]
        if not words:
            return False
        return all(w in text_tokens for w in words)
    grams = {nk[i:i + 2] for i in range(len(nk) - 1)}
    if not grams:
        return nk in text_tokens
    return grams.issubset(text_tokens)


def orphan_proposal_similarity(orphan: Dict[str, Any], proposal_text: str) -> float:
    """orphan vs 课题设想文本相似度（v7.2.4，零 LLM 确定性）。

    口径：0.6×关键词命中率 + 0.4×正文 overlap。课题文本无现成
    keywords（设想文档非摘要产物），关键词通道反向实现——逐个检查
    orphan 关键词是否被课题文本覆盖；正文通道与 item_similarity 的
    overlap 口径一致（短集合分母，语义"该文献核心词是否落在课题内"）。
    """
    p_tokens = _tokenize(proposal_text)
    if not p_tokens:
        return 0.0
    kws = kw_set(orphan.get("keywords"))
    if kws:
        hits = sum(1 for kw in kws if _kw_in_text(kw, p_tokens))
        kw_hit = hits / len(kws)
    else:
        kw_hit = 0.0
    o_tokens = _tokenize((orphan.get("summary") or "")[:SUMMARY_TEXT_LIMIT])
    text_ov = _overlap(o_tokens, p_tokens)
    return 0.6 * kw_hit + 0.4 * text_ov


def route_orphans_to_proposals(
    registry: Dict[str, Any],
    proposal_texts: Dict[str, str],
    threshold: float = ORPHAN_ROUTE_SIM_THRESHOLD,
    max_per_proposal: int = ORPHAN_ROUTE_MAX_PER_PROPOSAL,
    route_filter: Optional[Callable[[Dict[str, Any]], bool]] = None,
) -> Dict[str, Any]:
    """orphan 池直连现有课题（v7.2.4）——不经簇的补充路由。

    背景：簇池常态 linked 化后 open 簇清零（09-28 实测 62 簇 0 open），
    recycle_orphans 二次匹配无对象；单篇不成簇的新文献（每周 ~9 篇）
    只剩 42 天超龄清理＝知识流失。本通道以课题设想文本为靶，超阈值
    的 orphan 挂载为课题 supplementary 信息源并移出池子（挂载动作由
    调用方 input_jobs 执行——本函数只做匹配与池操作，保持纯函数可测）。

    v7.2.57: 新增 route_filter 前置过滤——阈值只保证"与某课题文本相
    似"，不保证"方向在射程内"（实测过线条目中 14% 双命中不过）。
    调用方传入方向闸（scope_hit + core_theme_hit，与 _new_gates 同
    口径）双重把关；filter 拒绝的 orphan 一律留池（不移出，继续等待
    聚簇或超龄清理），不产生路由记录。

    Args:
        registry: 簇注册表（orphans 原地更新：命中项移除，余者保留）
        proposal_texts: {proposal_id: 设想文本}
        threshold: 路由线（ORPHAN_ROUTE_SIM_THRESHOLD）
        max_per_proposal: 每课题本周挂载上限
        route_filter: 可选方向闸（入参 orphan 条目，True 才允许路由）

    Returns:
        {"routed": [{"source_id", "proposal_id", "score"}...],
         "candidates": N, "remaining": N}
    """
    routed: List[Dict[str, Any]] = []
    orphans = registry.setdefault("orphans", [])
    per_proposal: Dict[str, int] = {}
    keep: List[Dict[str, Any]] = []
    for o in orphans:
        sid = o.get("source_id", "")
        best_pid, best_score = None, 0.0
        if sid and proposal_texts and (route_filter is None or route_filter(o)):
            for pid, text in proposal_texts.items():
                if per_proposal.get(pid, 0) >= max_per_proposal:
                    continue
                score = orphan_proposal_similarity(o, text)
                if score > best_score:
                    best_score, best_pid = score, pid
        if best_pid is not None and best_score >= threshold:
            routed.append({
                "source_id": sid,
                "proposal_id": best_pid,
                "score": round(best_score, 3),
                # v7.2.4: 原始条目副本——调用方挂载失败时塞回池防丢
                "entry": dict(o),
            })
            per_proposal[best_pid] = per_proposal.get(best_pid, 0) + 1
        else:
            keep.append(o)
    registry["orphans"] = keep
    return {
        "routed": routed,
        "candidates": len(orphans),
        "remaining": len(keep),
    }


def _new_cluster_id(existing_ids: Optional[set] = None) -> str:
    """生成簇 id：cl_{日期}_{uuid6}，注册表内查重（v6.9.18）。

    旧实现用 id(object()) 做 hash seed——CPython 中临时对象立即回收，
    id 高频复用，同批创建大量碰撞（08-16 实测 143 簇中同一 ID 最多
    重复 10 次，mark_linked/cluster_index 按 ID 索引全部错绑）。
    """
    import uuid
    existing = existing_ids or set()
    while True:
        cid = f"cl_{now_utc()[:10].replace('-', '')}_{uuid.uuid4().hex[:6]}"
        if cid not in existing:
            return cid


def _top_group_keywords(group: List[Dict[str, Any]], top: int = 3) -> List[str]:
    """团内高频关键词（v6.9.18 簇标题来源）。

    按关键词在团内出现的成员数排序（被 ≥2 个成员共享的词更能代表
    共同主题），同频按首次出现顺序。取代旧实现直接拿种子论文标题
    当簇标题（单篇标题不是主题名）。
    """
    counts: Dict[str, int] = {}
    order: Dict[str, int] = {}
    for idx, g in enumerate(group):
        for kw in (g.get("keywords") or []):
            nk = norm_keyword(kw)
            if not nk:
                continue
            counts[nk] = counts.get(nk, 0) + 1
            order.setdefault(nk, idx)
    ranked = sorted(counts, key=lambda k: (-counts[k], order[k]))
    shared = [k for k in ranked if counts[k] >= 2]
    picked = (shared or ranked)[:top]
    return picked


def _merge_keywords(cluster: Dict[str, Any], item: Dict[str, Any], cap: int = 12) -> None:
    """簇关键词合并：归一化去重，保留新词，上限 cap。"""
    existing: list = []
    seen = set()
    for kw in list(cluster.get("keywords", []) or []):
        nk = norm_keyword(kw)
        if nk and nk not in seen:
            existing.append(nk)
            seen.add(nk)
    for kw in item.get("keywords", []) or []:
        nk = norm_keyword(kw)
        if nk and nk not in seen:
            existing.append(nk)
            seen.add(nk)
    cluster["keywords"] = existing[:cap]


# v6.10.38: 吸收上限——linked 簇影子吸收防无限膨胀
MAX_ABSORB_MEMBERS = 30


def absorbable_clusters(registry: Dict[str, Any]) -> List[Dict[str, Any]]:
    """可吸收簇：open 簇 + 未超上限的 linked 簇（closed 排除）。

    v6.10.38：linked 簇恢复吸收（"影子吸收"）——簇生命周期是"成簇→
    当周路由→linked→死"，open 簇常态清零（09 月连续 4 周 assigned=0
    实测），同主题新文献被开簇查重挡回孤儿池等 42 天清理=知识流失。
    linked 簇新成员不触发重新路由，只作增量信息源。
    """
    out: List[Dict[str, Any]] = []
    for c in registry.get("clusters", []):
        if c.get("status") == CLUSTER_OPEN:
            out.append(c)
        elif (
            c.get("status") == CLUSTER_LINKED
            and len(c.get("member_source_ids") or []) < MAX_ABSORB_MEMBERS
        ):
            out.append(c)
    return out


def assign_summaries(
    summaries: List[Dict[str, Any]],
    registry: Dict[str, Any],
    threshold: float = ASSIGN_SIM_THRESHOLD,
    llm_arbiter=None,
    borderline_low: float = 0.12,
) -> Dict[str, Any]:
    """把本周摘要增量归入可吸收簇（open + linked）；未匹配的挂 orphans。

    防冗余核心：closed 簇不吸收（已陈旧关闭）。v6.10.38 重大修正——
    linked 簇恢复吸收（"影子吸收"）：旧口径只与 open 簇匹配，而簇的
    生命周期是"成簇→当周路由→linked→死"，open 簇常态清零（09 月连续
    4 周 assigned=0 实测），同主题新文献被开簇查重（防换皮）挡回孤儿
    池等 42 天清理=系统性知识流失。linked 簇吸收的新成员不触发重新
    路由，只作增量信息源（cluster_assign 侧挂载 supplementary）。
    成员上限 MAX_ABSORB_MEMBERS 防无限膨胀。单条摘要可归多个簇时选最高分。

    v6.10.12: borderline LLM 仲裁层——纯 Jaccard 阈值 0.22 对跨术语语义
    相关的新文献系统性失配（实测 09-12/13 三天 assigned=0、50 条摘要全
    orphan、orphan 池膨胀至 471 且 42 天清理=知识流失）。对最佳候选分
    落在 [borderline_low, threshold) 的摘要，交 llm_arbiter(summary,
    cluster, score) 做语义判断：True 归入（method="llm"），False/不可用
    保持 orphan（零成本兜底）。保护簇（accumulate 等第 3 篇）直接受益。

    Args:
        llm_arbiter: 可选回调 (item, cluster, score) -> bool；None 保持
            纯 Jaccard 行为（回归兼容）。

    Returns:
        {"assigned": [{cluster_id, source_id, score, method?, cluster_status?}...],
         "orphaned": [source_id...]}
    """
    assigned: List[Dict[str, Any]] = []
    orphaned: List[str] = []
    candidates = absorbable_clusters(registry)

    for item in summaries:
        sid = item.get("source_id", "")
        if not sid:
            continue
        best_cluster, best_score = None, 0.0
        for c in candidates:
            score = summary_similarity(item, c)
            if score > best_score:
                best_score, best_cluster = score, c

        method = "jaccard"
        if best_cluster is None or best_score < threshold:
            # v6.10.12: borderline 区间交 LLM 语义仲裁
            if (
                llm_arbiter is not None
                and best_cluster is not None
                and best_score >= borderline_low
            ):
                try:
                    if llm_arbiter(item, best_cluster, best_score):
                        method = "llm"
                    else:
                        best_cluster = None
                except Exception:
                    best_cluster = None  # 仲裁异常保守 orphan
            else:
                best_cluster = None

        if best_cluster is not None:
            _absorb_member(best_cluster, item)
            entry = {"cluster_id": best_cluster["cluster_id"], "source_id": sid, "score": round(best_score, 3)}
            if method != "jaccard":
                entry["method"] = method
            if best_cluster.get("status") == CLUSTER_LINKED:
                entry["cluster_status"] = "linked"
            assigned.append(entry)
        else:
            # 挂 orphans 等凑簇（单篇不成簇）
            orphans = registry.setdefault("orphans", [])
            if not any(o.get("source_id") == sid for o in orphans):
                orphans.append({
                    "source_id": sid,
                    "title": item.get("title", ""),
                    "summary": item.get("summary", ""),
                    "keywords": item.get("keywords", []) or [],
                    "path": item.get("path", ""),
                    "first_seen": now_utc(),
                })
            orphaned.append(sid)

    return {"assigned": assigned, "orphaned": orphaned}


def _absorb_member(cluster: Dict[str, Any], item: Dict[str, Any]) -> None:
    """成员吸收（assign_summaries / recycle_orphans 共用）。

    沿已有类融入：追加成员、合并关键词、刷新时间戳。
    v6.9.18: member_summaries 补存 path——compose 的信息源挂载以
    簇内成员自述为准（跨周可用），不再依赖当天 summaries。
    """
    members = cluster.setdefault("member_source_ids", [])
    sid = item.get("source_id", "")
    if sid and sid not in members:
        members.append(sid)
        cluster.setdefault("member_summaries", []).append({
            "source_id": sid,
            "title": item.get("title", ""),
            "summary": item.get("summary", ""),
            "keywords": item.get("keywords", []) or [],
            "path": item.get("path", ""),
        })
        _merge_keywords(cluster, item)
        cluster["updated_at"] = now_utc()


# v6.10.29: 孤儿池规模防护上限（v7.2.56 起不再触发回退，保留常量供
# 历史引用与监控对账；邻接表一次预计算后度数选取为查表 O(n)）
MAX_LEADER_SEARCH = 800


def form_new_clusters(
    registry: Dict[str, Any],
    threshold: float = FORM_CLUSTER_SIM_THRESHOLD,
    min_members: int = MIN_CLUSTER_MEMBERS,
) -> List[Dict[str, Any]]:
    """从 orphans 中聚团成新簇（领袖优先 + 组内生长）。

    v6.10.29: 原"首种子贪心"对弥散簇失配——团内成员两两相似但首条
    orphan 只与部分成员相似时，首种子吸不满 3 篇就退场，链式簇
    （A~B~C 而 A≁C）永远聚不起来（实测 567 孤儿仅聚 2 簇，386 条
    强场相关散料滞留 42 天清理线前）。改进：
    ① 领袖优先：每轮取度数（与其余 orphan 相似 ≥threshold 的数量）
       最高者当种子，顺序无关；② 组内生长：吸收与组内**任一**成员
       相似 ≥threshold 的 orphan 直至收敛，链式簇也能成团；
    ③ 规模防护：孤儿池 > MAX_LEADER_SEARCH 时退回首种子模式防失控。
    其余规则不变：团规模 ≥min_members 才开新簇；新簇需与全部已有
    簇（含 linked/closed）查重，过近不开（防换皮重开，成员退回）。
    v6.9.18: 簇标题用团内高频关键词拼接；簇 ID uuid 防碰撞。
    """
    orphans: List[Dict[str, Any]] = registry.get("orphans", [])
    all_clusters = registry.get("clusters", [])
    formed: List[Dict[str, Any]] = []
    deferred: List[Dict[str, Any]] = []  # 已当过种子或查重退回的，本轮不再当种子
    existing_ids = {c.get("cluster_id") for c in all_clusters}
    if len(orphans) < min_members:
        registry["orphans"] = list(orphans)
        return formed

    # ── 邻接表一次预计算（v7.2.56）──
    n = len(orphans)
    neighbors: List[set] = [set() for _ in range(n)]
    for i in range(n):
        for j in range(i + 1, n):
            if item_similarity(orphans[i], orphans[j]) >= threshold:
                neighbors[i].add(j)
                neighbors[j].add(i)

    remaining = set(range(n))  # 仍可当种子/被吸收的下标

    def _degree(i: int) -> int:
        return len(neighbors[i] & remaining)

    while len(remaining) >= min_members:
        # 领袖优先：度数最高者当种子（并列取先出现，确定性）
        best_i, best_d = -1, -1
        for i in sorted(remaining):
            d = _degree(i)
            if d > best_d:
                best_i, best_d = i, d
        if best_d < min_members - 1:
            # 最连通领袖都凑不满 3 篇 → 池内不存在可聚团，收尾
            deferred.extend(orphans[i] for i in remaining)
            remaining = set()
            break
        seed = best_i
        remaining.discard(seed)
        # 组内生长：BFS 吸收与组内任一成员相邻的 orphan 直至收敛
        group_idx = [seed]
        frontier = [seed]
        while frontier:
            nxt = []
            for g in frontier:
                for cand in sorted(neighbors[g] & remaining):
                    remaining.discard(cand)
                    group_idx.append(cand)
                    nxt.append(cand)
            frontier = nxt
        group = [orphans[i] for i in group_idx]

        if len(group) < min_members:
            # 单篇不成簇：本轮已试过 → deferred（不静默丢失）
            deferred.extend(group)
            continue

        # 与全部已有簇查重（防换皮重开；关键词 overlap 口径与归簇一致）。
        # v6.10.28: 阈值独立为 FORM_CLUSTER_DEDUP_THRESHOLD（0.45）——原与
        # 聚团共用 0.30，部分重叠但研究问题不同的团被误杀（超快光谱孤儿
        # 团与 HHG 簇共享泛词即被挡），阈值提高后仅"主题高度重合"拒开。
        candidate_title = "、".join(_top_group_keywords(group))
        candidate_kw = kw_set([k for g in group for k in (g.get("keywords") or [])])
        too_close = False
        for c in all_clusters + formed:
            kw_sim = _overlap(candidate_kw, kw_set(c.get("keywords")))
            ti_sim = _jaccard(_tokenize(candidate_title), _tokenize(c.get("title", "")))
            if 0.7 * kw_sim + 0.3 * ti_sim >= FORM_CLUSTER_DEDUP_THRESHOLD:
                too_close = True
                break
        if too_close:
            # 团员全部退回 deferred（防止同轮反复聚同一个不合格团）
            deferred.extend(group)
            continue

        cluster = {
            "cluster_id": _new_cluster_id(existing_ids),
            "title": candidate_title,
            "keywords": sorted(candidate_kw)[:12],
            "summary": "",  # 待 cluster_distill 提炼
            "member_source_ids": [g.get("source_id", "") for g in group],
            "member_summaries": [
                {
                    "source_id": g.get("source_id", ""),
                    "title": g.get("title", ""),
                    "summary": g.get("summary", ""),
                    "keywords": g.get("keywords", []) or [],
                    "path": g.get("path", ""),
                }
                for g in group
            ],
            "status": CLUSTER_OPEN,
            "linked_proposal_id": None,
            "created_at": now_utc(),
            "updated_at": now_utc(),
        }
        existing_ids.add(cluster["cluster_id"])
        all_clusters.append(cluster)
        formed.append(cluster)

    # orphans 收敛为：剩余可聚项 + 本轮已试过种子的散料
    registry["orphans"] = [orphans[i] for i in sorted(remaining)] + deferred
    return formed


# ---------------------------------------------------------------------------
# 生命周期维护
# ---------------------------------------------------------------------------


def prune_orphans(
    registry: Dict[str, Any],
    max_age_days: int = ORPHAN_MAX_AGE_DAYS,
    keep_fn=None,
) -> int:
    """丢弃超龄 orphan（一直凑不成簇的散料，避免无限堆积）。

    v6.10.29: 强场相关孤儿豁免——keep_fn(o) 为真的超龄 orphan 保留
    并标记 theme_protected。背景：孤儿池 348 条处于 28-42 天濒临清理
    窗口，其中 267 条命中强场/超快核心范式（HHG 光源、阿秒计量、
    Berry 相光学）——纯聚类失配的散料不是垃圾，是未来成簇/课题的
    候选素材（form_new_clusters 与 recycle_orphans 每周末对整个池
    重跑，超龄保留不阻断继续参与聚类）。仅核心范式豁免，其余超龄
    照常清理（防无限堆积的初衷不变）。
    """
    cutoff = (datetime.now(timezone.utc) - timedelta(days=max_age_days)).strftime("%Y-%m-%dT%H:%M:%SZ")
    before = len(registry.get("orphans", []))
    kept: List[Dict[str, Any]] = []
    for o in registry.get("orphans", []):
        if o.get("first_seen", "") >= cutoff:
            kept.append(o)
            continue
        if keep_fn is not None and keep_fn(o):
            o["theme_protected"] = True
            kept.append(o)
    registry["orphans"] = kept
    return before - len(kept)


def recycle_orphans(registry: Dict[str, Any], threshold: float = ASSIGN_SIM_THRESHOLD) -> int:
    """孤儿回收（v6.10.29）：聚团后剩余孤儿与可吸收簇二次匹配。

    背景：旧孤儿从未参与增量归簇——assign_summaries 只处理当轮摘要，
    form_new_clusters 只在孤儿互相之间配对，跨轮孤儿与已有簇（含本轮
    新簇）之间没有匹配通道。09-19 实测 R27 十条新料归簇失败全落
    orphans、orphans 膨胀至 567 且 320 条逼近 42 天清理线，其中 386 条
    命中强场/超快核心范式（HHG 光源、阿秒计量、Berry 相光学）——纯
    聚类算法失配导致的散料，不是知识本身无价值。

    本 pass 在 form_new_clusters 之后执行：新簇已入注册表，剩余孤儿
    与可吸收簇（v6.10.38 扩展为 open + linked，与 assign_summaries
    同口径）按 ASSIGN_SIM_THRESHOLD（0.22）取最高分回收，零 LLM、
    确定性。被回收孤儿从池中移除（免于本轮 42 天清理），吸收沿用
    _absorb_member（成员/关键词/时间戳同步），簇的提炼闭环会随蒸馏
    轮补知识卡。

    Args:
        registry: 簇注册表（form_new_clusters 已更新 orphans 与 clusters）
        threshold: 回收相似度门槛（默认与归簇一致 0.22）

    Returns:
        回收的孤儿数量
    """
    candidates = absorbable_clusters(registry)
    if not candidates:
        return 0
    remaining: List[Dict[str, Any]] = registry.get("orphans", [])
    kept: List[Dict[str, Any]] = []
    recycled = 0
    for o in remaining:
        best_c, best_s = None, 0.0
        for c in candidates:
            s = summary_similarity(o, c)
            if s > best_s:
                best_s, best_c = s, c
        if best_c is not None and best_s >= threshold:
            _absorb_member(best_c, o)
            recycled += 1
        else:
            kept.append(o)
    registry["orphans"] = kept
    return recycled


def close_stale_clusters(registry: Dict[str, Any], stale_weeks: int = CLUSTER_STALE_WEEKS) -> Dict[str, Any]:
    """open 簇 N 周无新成员且未链接课题 → closed（不再吸收，防僵尸簇）。

    v6.10.7 保护分支：route_signal == accumulate 的超期簇不自动关闭——
    这类簇被 topic_match 判为"高相关但成员 <3 继续积累"（差 1 篇过
    new 门槛），自动 closed 会把跨周积累作废（实测 09-12：4 个高相关
    簇卡 2/3 成员 26 天，距 4 周 stale 线仅 2 天）。改为标记
    pending_human_review 进人工队列裁决（补检索凑第 3 篇 / 手工关闭），
    簇保持 open 可继续吸收新成员。

    Returns:
        {"closed": 关闭数, "protected": 保护数, "protected_ids": [...]}
    """
    cutoff = (datetime.now(timezone.utc) - timedelta(weeks=stale_weeks)).strftime("%Y-%m-%dT%H:%M:%SZ")
    closed = 0
    protected: List[str] = []
    for c in registry.get("clusters", []):
        if c.get("status") != CLUSTER_OPEN or c.get("updated_at", "") >= cutoff:
            continue
        if c.get("route_signal") == ROUTE_SIGNAL_ACCUMULATE:
            # 高相关待积累：保护 + 人工裁决标记（幂等：已有标记不重复记时）
            if not c.get("pending_human_review"):
                c["pending_human_review"] = True
                c["stale_notified_at"] = now_utc()
            protected.append(c.get("cluster_id", ""))
            continue
        c["status"] = CLUSTER_CLOSED
        closed += 1
    return {"closed": closed, "protected": len(protected), "protected_ids": protected}


def mark_linked(registry: Dict[str, Any], cluster_id: str, proposal_id: str) -> bool:
    """簇路由到课题后标记 linked。"""
    for c in registry.get("clusters", []):
        if c.get("cluster_id") == cluster_id:
            c["status"] = CLUSTER_LINKED
            c["linked_proposal_id"] = proposal_id
            c["updated_at"] = now_utc()
            return True
    return False


def open_clusters_with_fresh_members(registry: Dict[str, Any], week_start_iso: str) -> List[Dict[str, Any]]:
    """列出本周有新成员的 open 簇（cluster_distill 的处理对象）。"""
    return [
        c for c in registry.get("clusters", [])
        if c.get("status") == CLUSTER_OPEN and c.get("updated_at", "") >= week_start_iso
    ]


def open_clusters_needing_distill(registry: Dict[str, Any], week_start_iso: str) -> List[Dict[str, Any]]:
    """待提炼 open 簇：本周有新成员 或 上次提炼不合格待重试（pending_redistill）。

    v6.10.28: 提炼闭环——原 fallback 降级（distilled_by != llm）后知识卡
    永久定格，new 门槛（要求 LLM 知识卡）永不通过，簇只能等新成员
    才再进提炼队列。pending_redistill 标记让"LLM 提炼失败/质量不合格"
    的簇不受周窗口限制、下轮自动重试，直至提炼成功或簇被路由/关闭。
    """
    fresh = {c.get("cluster_id") for c in open_clusters_with_fresh_members(registry, week_start_iso)}
    return [
        c for c in registry.get("clusters", [])
        if c.get("status") == CLUSTER_OPEN
        and (c.get("cluster_id") in fresh or c.get("pending_redistill"))
    ]

# -*- coding: utf-8 -*-
"""课题启动包管线（v8）——每日问题发现（v8.0.166，LLM 单遍）。

为什么需要这一步：发现端原先只靠「文献之间的字面相似度」工作——新文献与已有簇够像
就并入，孤儿之间够像就聚成新簇，新簇再由课题匹配判 new。2026-11-26 实测这套机制
已经认不出新文献：
  · 当天深读的 7 篇在题新文献，与 119 个已有簇的最高相似度只有 0.04–0.10（判定线
    0.15，模型仲裁区间 0.12 起步）——系统其实找对了最接近的方向（「AI 辅助拓扑高次
    谐波」→「固态高次谐波探测拓扑物态」），只是分数够不着线；
  · 孤儿池 572 篇里 519 篇与池内任何一篇都不相似，新簇恒为 0。
于是候选恒为 0，每日深研 worker 一直「队列为空」。再等多少天都一样。

本模块改用语义发现：每天输入链跑完后，把近 WINDOW_DAYS 天新消化的文献连同**现有
课题清单**交给 LLM，请它找出尚未被现有课题覆盖的方向、提出候选问题。这正是 v8 里
唯一成功产出过课题的路径——ati-holography 与 solid-nsdr 都是「读新文献 → 提出一个
聚焦的问题 → 注册」，只是当时由人工会话完成。

LLM 只负责提议；落盘前经零 LLM 硬规则把关（_validate）：
  ① 问题须是单一、可判定的问句；② ≥ MIN_EVIDENCE 篇支撑文献，且逐字取自本次清单
  （不许凭记忆编造）；③ 支撑文献里命中课题组范式（强场驱动 / 超快测量 / 高次谐波）的
  须 ≥ MIN_ON_TOPIC 篇**且过半**——文献基础得在本领域，但允许带入静态物性 / 理论背景
  文献（2026-11-27 首次真实试跑：按「几乎全部命中」把关会误杀「超快写入 + 对称性
  理论」这类混合证据的合格方向）；④ 须写明与最接近课题的实质差异（深研的问题定位步
  以此为种子）；⑤ 注册时再过 A2 新颖性硬门。周配额 DEFAULT_WEEKLY_QUOTA（每个候选都会
  触发一次整轮深研）。

  被硬规则拒收的候选记入审计文件，并在之后 FEEDBACK_DAYS 天内回流进提示词——否则模型
  每天都会原样重提同一批被拒候选，白耗提议名额。配额满了之后的合格候选记为「顺延」并
  **留队**（v9.0.22 起：`_audit/discovery-deferred.json`，含支撑文献全量记录；下次配额
  可用时先来后到优先放行，超过 WINDOW_DAYS 天或注册未过 A2/语义判重的就地出队——此前
  「不落盘、下周靠模型从同一窗口重新提出」在 12-03→12-08 的五天空窗里丢掉了 4 条有
  3 篇支撑的合格候选，等于白白漏掉）。

输入端不断流（v9.0.27，用户要求「不要有阻塞，自动化输入产出」）：
  · **按日匀速**：周配额不再一天注册完——每天最多注册 discovery_daily_quota 个（缺省 2），
    其余进顺延队列。2026-12-15 一次注册 5 个，worker 两三天消化完后半周就没活干了；
    匀速后总量不变（周配额仍是成本闸门），队列整周都有货。
  · **配额用尽也照常提案**：此前 left<=0 直接早退、LLM 根本不跑，顺延队列因此永远攒不到
    东西（v9.0.22 的留队设计只在「同一次运行里注册数超过余量」时生效）。现在照常跑那一
    次 LLM（每天 1 次小调用），合格候选全部留队，下周配额一恢复就先来后到放行。
  · **队列空时补位**：worker 此刻没活干（队首与 ready 返工都空）而顺延队列里有货时，
    用补位配额（discovery_backlog_quota，缺省 3 / 周，周配额之外）放行——不让产线空转。
    每个补位候选照常触发一次整轮深研（约 1 小时模型时间），是成本增加项，置 0 即关。

注册进 questions/ 后由每日深研 worker（09:30）消费。开关与配额在
memory/config/workbench.json：{"discovery_enabled": true, "discovery_weekly_quota": 3}。

用法示例：
    python3 scripts/topic_pipeline.py --discover            # 每日运行（cron lc-topic-discover）
    python3 scripts/topic_pipeline.py --discover --dry-run  # 只看不注册
"""
from __future__ import annotations

import json
import re
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from common import load_json, now_utc, save_json

from . import constants as _C, daily, registration, snapshot, state
from .constants import PROJECT_ROOT

SOURCE = "daily-discovery"
WINDOW_DAYS = 14                 # 回看窗口：新方向通常在数天到两周内积累出 2–3 篇文献
MIN_EVIDENCE = 3                 # 候选须由 ≥3 篇新文献支撑（与「成新簇至少 3 篇」同口径）
DEFAULT_WEEKLY_QUOTA = 3         # 每周新候选上限（沿用发现端原周配额）
DEFAULT_DAILY_QUOTA = 2          # 每天最多注册几个（v9.0.27 按日匀速；0 = 不限，回到一次注册完）
DEFAULT_BACKLOG_QUOTA = 3        # 队列空时的补位配额（v9.0.27，每周，周配额之外；0 = 关）
MAX_PAPERS = 220                 # 送入 LLM 的文献条数上限（按新到旧截断，防上下文失控）
MAX_PROPOSE = 8                  # 一次最多提几个候选（多于配额，给硬规则拒收留余量；v9.0.34 由 5 提到 8：
                                 # 日配额 2 → 4、一天跑两次，提 5 个不够挑）
MIN_ON_TOPIC = 2                 # 命中课题组范式的支撑文献下限（另须过半）
FEEDBACK_DAYS = 14               # 被硬规则拒收的候选回流进提示词的天数
MIN_DIFFERENCE_CHARS = 30        # 「与最接近课题的差异」最少字数
_CORE_EXCERPT = 200              # 每篇送入 LLM 的核心结论截断长度
DEFERRED_MAX = 40                # 顺延留队上限（v9.0.22：超出丢最老的；v9.0.34 由 20 提到 40——每天放行 4 条）

WEEKEND_INPUT_DIR = PROJECT_ROOT / "memory" / "weekend-input"


def _audit_dir() -> Path:
    """审计输出目录：跟随当前数据域（测试的临时数据域不得写进生产 _audit）。"""
    return Path(_C.TOPICS_ROOT) / "_audit"


def _deferred_path() -> Path:
    """顺延候选的留队文件（v9.0.22：跟随当前数据域，与审计同目录）。"""
    return Path(_C.TOPICS_ROOT) / "_audit" / "discovery-deferred.json"


def _load_deferred(now: Optional[datetime] = None) -> List[Dict[str, Any]]:
    """读顺延队列（零 LLM）；证据窗口（WINDOW_DAYS 天）已过的就地剔除，不进队列。"""
    now = now or datetime.now(timezone.utc)
    data = load_json(_deferred_path(), default=[]) or []
    items = [x for x in data if isinstance(x, dict) and x.get("title") and x.get("question")]
    floor = (now - timedelta(days=WINDOW_DAYS)).strftime("%Y-%m-%d")
    return [x for x in items if str(x.get("deferred_at", ""))[:10] >= floor]


def _save_deferred(items: List[Dict[str, Any]]) -> None:
    save_json(_deferred_path(), items[-DEFERRED_MAX:])


def _register_deferred(item: Dict[str, Any], topics: Dict[str, Dict[str, str]],
                       dry_run: bool = False) -> Dict[str, Any]:
    """把顺延候选注册为问题候选——与当日新提议同一条注册路径（A2 硬门 / 语义判重照走）。"""
    if dry_run:
        return {"registered": True, "dry_run": True, "item": dict(item)}
    c = {"rationale": item.get("rationale"), "difference": item.get("difference"),
         "closest_topic_id": item.get("closest_topic_id")}
    res = registration.register_question(
        title=item["title"], problem=item["question"], source=SOURCE, slug=item.get("slug") or "",
        knowledge_card=_knowledge_card(c, item.get("evidence_records") or [], topics),
        related=[item["closest_topic_id"]] if item.get("closest_topic_id") else [])
    if res.get("registered"):
        out = {k: v for k, v in item.items() if k != "evidence_records"}
        out["topic_id"] = res["topic_id"]
        return {"registered": True, "item": out}
    return {"registered": False, "reason": str(res.get("reason", ""))}

_QUESTION_RE = re.compile(r"[？?]|能否|能不能|可否|是否|有无|如何|怎样|为何|为什么|何以|什么|哪些|哪种|多大|多长|多少")
_NONE_IDS = ("", "none", "null", "无", "none.", "n/a")


# ---------------------------------------------------------------------------
# 取数
# ---------------------------------------------------------------------------

def window_summaries(now: Optional[datetime] = None, input_dir: Optional[Path] = None,
                     window_days: int = WINDOW_DAYS) -> List[Dict[str, Any]]:
    """近 window_days 天深读产物的去重汇总（同一 source_id 取最新一轮；按 source_id 排序）。

    读的是输入链每轮落盘的 summaries-<日期>[-rN].json；日期取文件名里的日期
    （一轮一份，不依赖文件 mtime）。
    """
    now = now or datetime.now(timezone.utc)
    floor = (now - timedelta(days=window_days)).strftime("%Y-%m-%d")
    root = Path(input_dir) if input_dir is not None else WEEKEND_INPUT_DIR
    out: Dict[str, Dict[str, Any]] = {}
    for p in sorted(root.glob("summaries-*.json")):
        day = p.name[len("summaries-"):-len(".json")].split("-r")[0]
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", day) or day < floor:
            continue
        data = load_json(p, default={}) or {}
        for s in (data.get("summaries") or []) if isinstance(data, dict) else []:
            if isinstance(s, dict) and s.get("source_id"):
                out[str(s["source_id"])] = s
    return [out[k] for k in sorted(out)]


def _existing_context(data: Dict[str, Any]) -> Tuple[List[Dict[str, str]], List[str]]:
    """现有课题（全阶段）与否决台账标题——候选不得与之同题。"""
    topics = [{"id": tid, "stage": rec.get("stage", ""), "title": rec.get("title", ""),
               "problem": (rec.get("problem") or "")[:160]}
              for tid, rec in sorted((data.get("topics") or {}).items()) if isinstance(rec, dict)]
    rejected = [str(r.get("title") or "") for r in (data.get("rejected") or {}).values()
                if isinstance(r, dict) and r.get("title")]
    return topics, rejected


def rule_rejected(now: Optional[datetime] = None, audit_dir: Optional[Path] = None,
                 days: int = FEEDBACK_DAYS) -> List[Dict[str, str]]:
    """近 days 天被硬规则拒收的候选（按标题去重，取最近一次原因）——回流进提示词。"""
    now = now or datetime.now(timezone.utc)
    floor = (now - timedelta(days=days)).strftime("%Y-%m-%d")
    root = Path(audit_dir) if audit_dir is not None else _audit_dir()
    out: Dict[str, Dict[str, str]] = {}
    for p in sorted(root.glob("discovery-*.json")):
        day = p.name[len("discovery-"):-len(".json")]
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", day) or day < floor:
            continue
        data = load_json(p, default={}) or {}
        for r in (data.get("rejected") or []) if isinstance(data, dict) else []:
            if isinstance(r, dict) and r.get("title"):
                out[str(r["title"])] = {"title": str(r["title"]), "reason": str(r.get("reason") or "")}
    return list(out.values())


def _created(rec: Dict[str, Any]) -> Optional[datetime]:
    try:
        return datetime.fromisoformat(str(rec.get("created_at", "")).replace("Z", "+00:00"))
    except ValueError:
        return None


def _local(dt: datetime) -> datetime:
    """配额按**本地**自然周 / 自然日计（v9.0.29）。

    此前按 UTC：07:05 的发现跑在本地时间周一早上 07:05 ＝ UTC 周日 23:05，仍属上一周，
    于是周配额明明该重置了，这跑却永远算「已用尽」——只能提案留队、不能注册（2026-12-21 实测：
    周一 07:05 报「本周新候选配额余 0」，实际上一周的配额周一 08:00 本地才重置）。
    """
    return dt.astimezone() if dt.tzinfo else dt


def quota_left(data: Dict[str, Any], now: Optional[datetime] = None,
               weekly_quota: Optional[int] = None, daily_quota: Optional[int] = None) -> int:
    """现在还能注册几个新候选（按**本地**自然周持久计数，口径同发现端原周配额）。

    返回值是周余量与今日余量取小——是「此刻还能注册几个」，不是周配额的余量。12-24 07:05 注册满
    当天 4 个后它报 0，日志行（v9.0.42 已改措辞）读起来像本周配额用完，实际本周只用了 8/24。

    v9.0.27：加按日匀速——周配额若在同一天注册完（2026-12-15 一次注册 5 个），worker 两三天
    消化完后半周就没活干。每天最多注册 daily_quota 个（缺省 DEFAULT_DAILY_QUOTA），其余进
    顺延队列先来后到放行；周总量不变。daily_quota=0 表示不限（回到旧行为）。
    v9.0.29：周 / 日边界改按本地时间（见 _local）。
    v9.0.32：补位注册（带 discovery_backlog 标记）不计入——它由 backlog_left 另计，不占周配额。
    """
    now = now or datetime.now(timezone.utc)
    cfg = daily._config()
    quota = int(weekly_quota if weekly_quota is not None
                 else cfg.get("discovery_weekly_quota", DEFAULT_WEEKLY_QUOTA))
    local_now = _local(now)
    week = local_now.isocalendar()[:2]
    day = local_now.strftime("%Y-%m-%d")
    used = used_today = 0
    for rec in (data.get("topics") or {}).values():
        if not isinstance(rec, dict) or rec.get("source") != SOURCE:
            continue
        # 补位注册的在周配额之外另计（backlog_left 按同一标记数），周配额与按日上限都不占（v9.0.32：
        # 此前一并计入，worker 空转时补位放行的反而把当周常规配额吃掉）
        if rec.get("discovery_backlog"):
            continue
        created = _created(rec)
        if created is None:
            continue
        created = _local(created)
        if created.isocalendar()[:2] != week:
            continue
        used += 1
        if created.strftime("%Y-%m-%d") == day:
            used_today += 1
    left = max(0, quota - used)
    cap = cfg.get("discovery_daily_quota", DEFAULT_DAILY_QUOTA) if daily_quota is None else daily_quota
    try:
        cap = int(cap or 0)
    except (TypeError, ValueError):
        cap = 0
    if cap > 0:
        left = min(left, max(0, cap - used_today))
    return left


def backlog_left(data: Dict[str, Any], now: Optional[datetime] = None,
                 backlog_quota: Optional[int] = None) -> int:
    """本周补位配额余量（v9.0.27）：只在 worker 队列空时动用，在周配额之外另计。

    v9.0.29：周边界按本地时间（与 quota_left 同口径）。
    """
    now = now or datetime.now(timezone.utc)
    cfg = daily._config()
    cap = backlog_quota if backlog_quota is not None else cfg.get("discovery_backlog_quota", DEFAULT_BACKLOG_QUOTA)
    try:
        cap = int(cap or 0)
    except (TypeError, ValueError):
        return 0
    if cap <= 0:
        return 0
    week = _local(now).isocalendar()[:2]
    used = 0
    for rec in (data.get("topics") or {}).values():
        if not isinstance(rec, dict) or rec.get("source") != SOURCE or not rec.get("discovery_backlog"):
            continue
        created = _created(rec)
        if created is not None and _local(created).isocalendar()[:2] == week:
            used += 1
    return max(0, cap - used)


def _worker_queue_empty(cfg: Dict[str, Any]) -> bool:
    """worker 此刻有没有活干（队首与 ready 返工都空）——空了才值得动补位配额。

    判不出来（状态读不了等）一律当作「有活干」：补位是成本增加项，宁可不动。
    """
    try:
        rework = int(cfg.get("ready_rework_quota", _C.DEFAULT_READY_REWORK_QUOTA))
    except (TypeError, ValueError):
        rework = _C.DEFAULT_READY_REWORK_QUOTA
    try:
        return not daily.queue_head(1, ready_limit=rework)
    except Exception:  # noqa: BLE001
        return False


def _mark_backlog(topic_id: str) -> None:
    """给补位注册的候选打标记（周补位配额按它计数，不占周配额）。"""
    if not topic_id:
        return
    with state.state_lock():
        d = state.load_state()
        state.upsert_topic(d, topic_id, {"discovery_backlog": True})
        state.save_state(d)


def backlog_fill(now: Optional[datetime] = None, max_items: int = 1) -> List[str]:
    """worker 侧补位（v9.0.27）：队列空了而顺延队列有货时，当场放行几条（返回注册的课题 ID）。

    问题发现每天只在 07:05 跑一次，而 worker 一天三跑——队列在下午 / 凌晨被消化空时，
    顺延队列里合格的候选只能干等到第二天早上（2026-12-20 实测：队列 0、顺延 9 条，
    15:30 与 02:30 两跑都「队列为空」空转）。这里让 worker 自己补位，受**同一个**每周补位配额
    约束（`discovery_backlog_quota`，置 0 即关），成本上限不变，只是把放行时机提前。

    每次至多 max_items 条（缺省 1）：一跑里补一条就够它忙，其余留给后面的跑。
    """
    now = now or datetime.now(timezone.utc)
    cfg = daily._config()
    if max_items <= 0 or not _worker_queue_empty(cfg):
        return []
    queue = _load_deferred(now)
    if not queue:
        return []
    b_left = min(int(max_items), backlog_left(state.load_state(), now))
    if b_left <= 0:
        return []
    topics_map = {t["id"]: t for t in _existing_context(state.load_state())[0]}
    ids: List[str] = []
    keep: List[Dict[str, Any]] = []
    dropped: List[Dict[str, str]] = []
    for i, item in enumerate(queue):
        if b_left <= 0:
            keep.extend(queue[i:])
            break
        r = _register_deferred(item, topics_map, dry_run=False)
        if r.get("registered"):
            tid = r["item"].get("topic_id")
            _mark_backlog(tid)
            if tid:
                ids.append(tid)
            b_left -= 1
        else:
            dropped.append({"title": str(item.get("title", ""))[:60],
                            "reason": f"补位注册未通过: {r.get('reason', '')[:120]}"})
    _save_deferred(keep)
    if ids or dropped:
        # 写完即提交（v8.0.163）：注册出的候选目录与顺延队列不留未提交状态
        try:
            snapshot.commit_topics(ids, f"topics: worker 侧补位注册候选 {','.join(ids)}" if ids
                                   else "topics: 顺延候选出队（补位注册未通过）",
                                   extra_paths=[str(_deferred_path())])
        except Exception:  # noqa: BLE001 —— 提交失败不影响补位结果（下一跑的快照会带上）
            pass
    return ids


# ---------------------------------------------------------------------------
# 提示词
# ---------------------------------------------------------------------------

def _clean(text: Any) -> str:
    return re.sub(r"\s+", " ", str(text or "")).strip()


def build_prompt(summaries: List[Dict[str, Any]], topics: List[Dict[str, str]],
                 rejected: List[str], rule_rejected: Optional[List[Dict[str, str]]] = None,
                 max_propose: int = MAX_PROPOSE) -> Tuple[str, str]:
    """构造 (system, user) 两段式提示词。

    Args:
        rule_rejected: 此前被硬规则拒收的候选 [{title, reason}]（回流，防原样重提）
    """
    system = (
        "你是强场超快光学课题组的科研秘书。任务：从「近两周新消化的文献」里发现**尚未被现有课题"
        "覆盖**的研究方向，并提出可以立项的候选问题。\n"
        "原则——宁缺毋滥：没有合格候选就输出空列表 {\"candidates\": []}，不要为了交差硬凑。\n"
        "硬性要求：\n"
        "1. 候选问题必须是单一、具体、可判定的问句（含「能否 / 是否 / 如何 / 有无」或问号），"
        "不要写成领域综述或并列多个问题。\n"
        "2. 每个候选至少由 3 篇清单里的文献支撑；evidence 填它们的 source_id，必须逐字抄自清单，"
        "不得凭记忆补清单外的文献。\n"
        "3. 必须落在课题组范式内：强场驱动（光场作为超快旋钮）、超快（阿秒/飞秒）测量或调控、"
        "固体与二维材料的高次谐波与强场光谱，以及它们与拓扑、磁性、莫尔/二维材料的交叉。"
        "纯材料物性、纯器件工程、准静态第一性原理计算、机器学习方法学本身不算。\n"
        "4. 不得与「现有课题」或「已否决课题」中的任何一个同题。若与某个现有课题最接近，"
        "必须在 difference 里具体写清：对方做了什么、本候选不同在哪。\n"
        "5. 「此前未通过硬规则的候选」列出的方向不要原样重提；确要再提，须先解决所列问题"
        "（通常是换成命中课题组范式的支撑文献，或把陈述改成单一问句）。\n"
        "6. 一次最多提 %d 个候选，按把握从高到低排列（本周配额有限，最有把握的放最前）。\n"
        "7. 只输出一个 JSON 对象，不要任何解释文字。" % max_propose
    )
    lines = ["【近两周新消化的文献】（共 %d 篇）" % len(summaries)]
    for s in summaries:
        kw = "、".join(str(k) for k in (s.get("keywords") or [])[:5])
        lines.append("- [%s] %s ｜ %s%s" % (
            s.get("source_id"), _clean(s.get("title")), _clean(s.get("core") or s.get("summary"))[:_CORE_EXCERPT],
            (" ｜ 关键词: " + kw) if kw else ""))
    lines.append("")
    lines.append("【现有课题】（共 %d 个，候选不得与之同题）" % len(topics))
    for t in topics:
        lines.append("- %s ｜ %s ｜ %s" % (t["id"], _clean(t["title"]), _clean(t["problem"])[:120]))
    if rejected:
        lines.append("")
        lines.append("【已否决课题】（不得重新提出）")
        for title in rejected:
            lines.append("- " + _clean(title))
    if rule_rejected:
        lines.append("")
        lines.append("【此前未通过硬规则的候选】（近 %d 天；不要原样重提）" % FEEDBACK_DAYS)
        for r in rule_rejected:
            lines.append("- %s ｜ 原因: %s" % (_clean(r.get("title"))[:80], _clean(r.get("reason"))[:120]))
    lines.append("")
    lines.append(
        "输出格式（严格 JSON）：\n"
        "{\"candidates\": [{"
        "\"title\": \"不超过 30 字的中文标题\", "
        "\"question\": \"一句话问句\", "
        "\"evidence\": [\"source_id\", \"source_id\", \"source_id\"], "
        "\"closest_topic_id\": \"最接近的现有课题 id；确无接近者填 none\", "
        "\"difference\": \"与最接近课题的实质差异（不少于 50 字；closest 为 none 时写与整批课题的关系）\", "
        "\"rationale\": \"为什么现在值得立项（不超过 120 字，引用 evidence 中的具体结果）\", "
        "\"keywords\": [\"3-6 个英文关键词\"]}]}"
    )
    return system, "\n".join(lines)


def _llm_json(system: str, user: str, timeout: int = 240) -> Any:
    """调 LLM 并容错解析 JSON（经 llm_gateway；不可用/解析失败返回 None，由调用方如实报告）。"""
    from llm_gateway import is_llm_available, llm_complete
    from llm_json_lib import extract_json
    if not is_llm_available():
        return None
    ok, text, meta = llm_complete(system, user, timeout=timeout, prefer="weekend_input")
    if not ok:
        return None
    value, _reason = extract_json(text)
    return value


# ---------------------------------------------------------------------------
# 把关（零 LLM）
# ---------------------------------------------------------------------------

def _in_paradigm(s: Dict[str, Any], scope_terms: List[str]) -> bool:
    """支撑文献是否命中课题组范式（与发现端新课题门槛同口径：方向词表 + 核心范式词）。"""
    from weekend_pipeline.sources import core_theme_hit, scope_hit
    text = " ".join([str(s.get("title") or ""),
                     str(s.get("summary") or s.get("core") or "")[:1200],
                     " ".join(str(k) for k in (s.get("keywords") or []))])
    return scope_hit(text, scope_terms) is not None and core_theme_hit(text) is not None


def _closest(c: Dict[str, Any]) -> str:
    """最接近的现有课题 id（none / 无 / 空 统一为空串）。"""
    value = _clean(c.get("closest_topic_id"))
    return "" if value.lower() in _NONE_IDS else value


def _validate(c: Any, index: Dict[str, Dict[str, Any]], topic_ids: set,
              scope_terms: List[str]) -> Tuple[bool, str]:
    """候选硬规则；返回 (是否通过, 不通过原因)。"""
    if not isinstance(c, dict):
        return False, "候选不是对象"
    title = _clean(c.get("title"))
    question = _clean(c.get("question"))
    if not (4 <= len(title) <= 60):
        return False, f"标题长度不合要求（{len(title)} 字）"
    if not (15 <= len(question) <= 300) or not _QUESTION_RE.search(question):
        return False, "问题不是可判定的问句"
    raw = c.get("evidence")
    if not isinstance(raw, list) or not raw:
        return False, "缺支撑文献"
    if any(str(e) not in index for e in raw):
        return False, "evidence 含清单外的 source_id（不许凭记忆补文献）"
    evidence = list(dict.fromkeys(str(e) for e in raw))
    if len(evidence) < MIN_EVIDENCE:
        return False, f"支撑文献 {len(evidence)} 篇 < {MIN_EVIDENCE}"
    on_topic = sum(1 for e in evidence if _in_paradigm(index[e], scope_terms))
    if on_topic < max(MIN_ON_TOPIC, (len(evidence) + 1) // 2):
        return False, (f"支撑文献仅 {on_topic}/{len(evidence)} 篇命中课题组范式"
                       f"（须 ≥{MIN_ON_TOPIC} 篇且过半）")
    closest = _closest(c)
    if closest and closest not in topic_ids:
        return False, f"closest_topic_id 不存在: {closest[:60]}"
    if len(_clean(c.get("difference"))) < MIN_DIFFERENCE_CHARS:
        return False, "未写明与最接近课题的实质差异"
    return True, ""


# ---------------------------------------------------------------------------
# 落地
# ---------------------------------------------------------------------------

def _slug(c: Dict[str, Any]) -> str:
    """候选 id 的 slug：取英文关键词；没有再退回标题。"""
    from .weekend_bridge import _slug_from_cluster
    kw = [str(k) for k in (c.get("keywords") or []) if re.search(r"[A-Za-z]", str(k))]
    return _slug_from_cluster({"title": _clean(c.get("title")), "keywords": kw})


def _knowledge_card(c: Dict[str, Any], evidence: List[Dict[str, Any]],
                    topics: Dict[str, Dict[str, str]]) -> str:
    closest = _closest(c)
    lines = [f"来源：每日问题发现（{now_utc()[:10]}）——由近 {WINDOW_DAYS} 天新消化文献中 {len(evidence)} 篇支撑。",
             "", "## 提出理由", "", _clean(c.get("rationale")) or "（未给出）", "", "## 支撑文献（深研请先读原文）", ""]
    for s in evidence:
        path = s.get("path") or ""
        lines.append(f"- [{s.get('source_id')}] {_clean(s.get('title'))}" + (f"  ／ 原文: {path}" if path else ""))
    lines += ["", "## 与最接近课题的差异", ""]
    if closest and closest in topics:
        lines.append(f"- 最接近课题: {closest}（{topics[closest]['title']}）")
    lines.append(f"- {_clean(c.get('difference'))}")
    return "\n".join(lines) + "\n"


def build_retry_prompt(summaries: List[Dict[str, Any]], topics: List[Dict[str, str]],
                       rejected: List[str], rule_rejected: Optional[List[Dict[str, str]]] = None,
                       dropped: Optional[List[Dict[str, Any]]] = None,
                       max_propose: int = MAX_PROPOSE) -> Tuple[str, str]:
    """0 产出时的重试提示词（v9.0.29）：常规提示词 + 本轮拒收原因，要求 evidence 逐字取自清单。"""
    system, user = build_prompt(summaries, topics, rejected, rule_rejected=rule_rejected, max_propose=max_propose)
    reasons = [f"- 「{d.get('title', '')}」：{d.get('reason', '')}" for d in (dropped or [])[:5]]
    tail = ("\n\n【上一轮你的候选全部被拒】原因：\n" + "\n".join(reasons)) if reasons \
        else "\n\n【上一轮你没有提出任何候选】"
    tail += ("\n请重新提出：evidence 里的每个 source_id 必须**逐字**取自上面清单里的 source_id，"
             "不得凭记忆写 arXiv 号或杜撰；确实没有合格方向就输出空列表。")
    return system, user + tail


def _adjudicate(proposed: List[Any], index: Dict[str, Any], topic_ids: set, scope_terms: Any,
                topics: List[Dict[str, str]], left: int, now: datetime,
                dry_run: bool) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]], List[Dict[str, Any]]]:
    """逐个审查提议：合格的注册（配额内）或留队（配额外），不合格的记拒收原因。

    不先截断提议列表——排在前面的不合格候选会挤掉排在后面的合格候选；
    配额满了之后仍合格的记为「顺延」（如实报告，不静默丢弃）。
    Returns: (registered, dropped, deferred)
    """
    registered: List[Dict[str, Any]] = []
    dropped: List[Dict[str, Any]] = []
    deferred: List[Dict[str, Any]] = []
    for c in proposed:
        ok, reason = _validate(c, index, topic_ids, scope_terms)
        if not ok:
            dropped.append({"title": _clean(c.get("title") if isinstance(c, dict) else c)[:60], "reason": reason})
            continue
        evidence = [index[e] for e in dict.fromkeys(str(e) for e in c["evidence"])]
        closest = _closest(c)
        item = {"title": _clean(c["title"]), "question": _clean(c["question"]),
                "evidence": [s["source_id"] for s in evidence], "closest_topic_id": closest}
        if len(registered) >= left:
            # v9.0.22：留队（含支撑文献全量记录 + rationale/difference/slug），
            # 下次配额可用时先来后到优先放行——不再依赖模型下周重新提出
            deferred.append({**item,
                             "rationale": _clean(c.get("rationale")),
                             "difference": _clean(c.get("difference")),
                             "slug": _slug(c),
                             "deferred_at": now.strftime("%Y-%m-%dT%H:%M:%SZ"),
                             "evidence_records": [{"source_id": s.get("source_id"),
                                                   "title": s.get("title"), "path": s.get("path"),
                                                   "summary": s.get("summary"),
                                                   "keywords": s.get("keywords")} for s in evidence]})
            continue
        if dry_run:
            item["dry_run"] = True
            registered.append(item)
            continue
        res = registration.register_question(
            title=item["title"], problem=item["question"], source=SOURCE, slug=_slug(c),
            knowledge_card=_knowledge_card(c, evidence, {t["id"]: t for t in topics}),
            related=[closest] if closest else [])
        if not res.get("registered"):
            dropped.append({"title": item["title"], "reason": f"注册未通过: {res.get('reason', '')[:120]}"})
            continue
        item["topic_id"] = res["topic_id"]
        registered.append(item)
    return registered, dropped, deferred


def run(dry_run: bool = False, runner=None, now: Optional[datetime] = None,
        input_dir: Optional[Path] = None) -> Dict[str, Any]:
    """每日入口：取窗口文献 → LLM 提议 → 硬规则把关 → 注册问题候选 → 提交。

    Args:
        runner: 可注入的 LLM 调用函数 (system, user, timeout) -> Any（测试用 mock）
    Returns:
        {success, skipped?, window, quota_left, proposed, registered: [...],
         rejected: [...], deferred: [...], deferred_registered: [...], deferred_pending: int}
    """
    now = now or datetime.now(timezone.utc)
    cfg = daily._config()
    if not cfg.get("discovery_enabled", True):
        return {"success": True, "skipped": "discovery_enabled=false（workbench.json）"}
    data = state.load_state()
    left = quota_left(data, now)
    # v9.0.22（C-1）：顺延候选先来后到优先放行——配额先给攒下的合格候选，
    # 注册未过 A2/语义判重的出队（如实记因），证据窗口过期的在 _load_deferred 已剔除。
    deferred_queue = _load_deferred(now)
    deferred_registered: List[Dict[str, Any]] = []
    deferred_dropped: List[Dict[str, str]] = []
    if deferred_queue and left > 0:
        topics_map = {t["id"]: t for t in _existing_context(data)[0]}
        keep: List[Dict[str, Any]] = []
        n_drained = 0
        for item in deferred_queue:
            if n_drained >= left:
                keep.append(item)
                continue
            r = _register_deferred(item, topics_map, dry_run=dry_run)
            if r.get("registered"):
                if r.get("dry_run"):
                    r["item"]["dry_run"] = True
                deferred_registered.append(r["item"])
                if not r.get("dry_run"):
                    n_drained += 1
            else:
                deferred_dropped.append({"title": str(item.get("title", ""))[:60],
                                         "reason": f"顺延注册未通过: {r.get('reason', '')[:120]}"})
        if not dry_run:
            _save_deferred(keep)
        deferred_queue = keep
        left -= n_drained
    summaries = window_summaries(now, input_dir=input_dir)[-MAX_PAPERS:]
    skip_reason = ""
    # v9.0.27：配额用尽也照常提案（合格候选全部留队）——早退的话 LLM 根本不跑，顺延队列永远
    # 攒不到东西（v9.0.22 的留队只在「同一次运行里注册数超过余量」时生效），下周配额恢复时
    # 没有先来后到的存货可放行。discovery_propose_when_full=false 回到早退。
    propose_when_full = bool(cfg.get("discovery_propose_when_full", True))
    if left <= 0 and not propose_when_full:
        weekly_left = quota_left(data, now, daily_quota=0)
        skip_reason = ("本周新候选配额已用尽" if weekly_left <= 0
                       else "今日新候选配额已用尽（按日匀速，余量进顺延队列）")
    elif len(summaries) < MIN_EVIDENCE:
        skip_reason = f"近 {WINDOW_DAYS} 天可用文献不足 {MIN_EVIDENCE} 篇"
    if skip_reason:
        # v9.0.22：早退也要如实报告顺延放行结果（LLM 没跑 ≠ 没有注册）
        report = {"success": True, "skipped": skip_reason, "window": len(summaries),
                  "quota_left": max(0, left), "proposed": 0,
                  "registered": deferred_registered, "rejected": deferred_dropped,
                  "deferred": [], "deferred_registered": deferred_registered,
                  "deferred_pending": len(deferred_queue)}
        if not dry_run and (deferred_registered or deferred_dropped):
            report["snapshot_commit"] = _finish_and_commit(
                now, registered=deferred_registered, dropped=deferred_dropped,
                deferred=[], deferred_registered=deferred_registered,
                deferred_dropped=deferred_dropped, quota_left=max(0, left),
                window=len(summaries), proposed=0)
        return report
    topics, rejected_titles = _existing_context(data)
    topic_ids = {t["id"] for t in topics}
    index = {str(s["source_id"]): s for s in summaries}
    system, user = build_prompt(summaries, topics, rejected_titles, rule_rejected=rule_rejected(now))

    runner = runner or _llm_json
    out = runner(system, user, timeout=240)
    if not isinstance(out, dict) or not isinstance(out.get("candidates", []), list):
        # v9.0.22：LLM 失败当天，已放行的顺延注册仍要提交（写完即提交纪律），错误如实入审计
        report = {"success": False, "error": "LLM 输出不可解析或不合格式", "window": len(summaries),
                  "quota_left": left, "registered": deferred_registered, "rejected": deferred_dropped,
                  "deferred": [], "deferred_registered": deferred_registered,
                  "deferred_pending": len(deferred_queue)}
        if not dry_run and (deferred_registered or deferred_dropped):
            report["snapshot_commit"] = _finish_and_commit(
                now, registered=deferred_registered, dropped=deferred_dropped,
                deferred=[], deferred_registered=deferred_registered,
                deferred_dropped=deferred_dropped, quota_left=left,
                window=len(summaries), proposed=0,
                error="LLM 输出不可解析或不合格式")
        return report
    proposed = out.get("candidates") or []

    from weekend_pipeline.sources import load_scope_terms
    scope_terms = load_scope_terms(persist=False)
    registered, dropped, deferred = _adjudicate(proposed, index, topic_ids, scope_terms, topics,
                                                left, now, dry_run)
    # v9.0.29：本轮 0 产出（模型没提，或提的全是 evidence 引用了清单外 source_id 这类硬伤）时，
    # 把拒收原因回灌给模型再问一次——2026-12-21 实测 5 个提议全被拒收，当天输入端零产出、
    # worker 空转一整天。开关 discovery_retry_on_empty（缺省 true）；多花一次小调用。
    retry_info: Dict[str, Any] = {}
    if (not dry_run and bool(cfg.get("discovery_retry_on_empty", True))
            and not registered and not deferred and not deferred_registered):
        system2, user2 = build_retry_prompt(summaries, topics, rejected_titles, rule_rejected(now), dropped)
        retry_info = {"attempted": True, "first_pass_rejected": len(dropped),
                      "reasons": [str(d.get("reason", ""))[:60] for d in dropped][:5]}
        out2 = runner(system2, user2, timeout=240)
        if isinstance(out2, dict) and isinstance(out2.get("candidates"), list):
            r2, d2, f2 = _adjudicate(out2["candidates"], index, topic_ids, scope_terms, topics,
                                     left, now, dry_run)
            registered += r2
            dropped += d2
            deferred += f2
            retry_info.update({"proposed": len(out2["candidates"]), "registered": len(r2),
                               "deferred": len(f2), "rejected": len(d2)})
        else:
            retry_info["error"] = "重试输出不可解析或不合格式"

    # v9.0.27：队列空了还卡着周配额就是阻塞——worker 此刻没活干而顺延队列有货时，用补位配额
    # 放行（周配额之外另计，discovery_backlog_quota 置 0 即关）。每个补位候选照常触发一次
    # 整轮深研，是成本增加项，所以只在「产线真的要空转」时才动。
    backlog_registered: List[Dict[str, Any]] = []
    pending_deferred = deferred_queue + deferred
    if not dry_run and pending_deferred and _worker_queue_empty(cfg):
        b_left = backlog_left(state.load_state(), now)
        if b_left > 0:
            topics_map = {t["id"]: t for t in _existing_context(state.load_state())[0]}
            keep: List[Dict[str, Any]] = []
            for item in pending_deferred:
                if b_left <= 0:
                    keep.append(item)
                    continue
                r = _register_deferred(item, topics_map, dry_run=False)
                if r.get("registered"):
                    _mark_backlog(r["item"].get("topic_id"))
                    backlog_registered.append(r["item"])
                    b_left -= 1
                else:
                    dropped.append({"title": str(item.get("title", ""))[:60],
                                    "reason": f"补位注册未通过: {r.get('reason', '')[:120]}"})
            pending_deferred = keep
    consumed = {str(r.get("title")) for r in backlog_registered}
    deferred_left = [d for d in deferred if str(d.get("title")) not in consumed]

    report = {
        "success": True, "dry_run": dry_run, "window": len(summaries), "proposed": len(proposed),
        "registered": deferred_registered + registered + backlog_registered,
        "rejected": deferred_dropped + dropped,
        "deferred": deferred_left,
        "deferred_registered": deferred_registered,
        "backlog_registered": backlog_registered,
        "deferred_pending": len(pending_deferred),
        "quota_left": left - len([r for r in registered if not r.get("dry_run")]),
        **({"retry": retry_info} if retry_info else {}),
    }
    if not dry_run:
        if deferred or backlog_registered:
            # 顺延队列更新：留队旧项 + 新攒项（超出上限丢最老）；排空路径已在放行时保存
            _save_deferred(pending_deferred[-DEFERRED_MAX:])
        report["snapshot_commit"] = _finish_and_commit(
            now, registered=deferred_registered + registered + backlog_registered,
            dropped=deferred_dropped + dropped, deferred=deferred_left,
            deferred_registered=deferred_registered + backlog_registered,
            deferred_dropped=deferred_dropped,
            quota_left=report["quota_left"], window=len(summaries), proposed=len(proposed))
    return report


def _finish_and_commit(now: datetime, *, registered: List[Dict[str, Any]],
                       dropped: List[Dict[str, Any]], deferred: List[Dict[str, Any]],
                       deferred_registered: List[Dict[str, Any]],
                       deferred_dropped: List[Dict[str, str]],
                       quota_left: int, window: int, proposed: int,
                       error: str = "") -> Dict[str, Any]:
    """写当日审计记录并提交（v9.0.22 从 run 抽出，早退 / LLM 失败 / 正常三路共用同一口径）。

    提交内容：注册的候选 + 审计记录 + 顺延队列文件 + 启动包总览。
    被拒 / 顺延的记录是次日回流的依据，同样要入库（v8.0.166 首日实测审计文件
    被漏在快照外，靠人工补提交）。
    """
    audit_dir = _audit_dir()
    audit_dir.mkdir(parents=True, exist_ok=True)
    audit_path = audit_dir / f"discovery-{now.strftime('%Y-%m-%d')}.json"
    run_rec = {
        "at": now_utc(), "window": window, "proposed": proposed,
        "registered": registered, "rejected": dropped, "deferred": deferred,
        "deferred_registered": deferred_registered, "deferred_dropped": deferred_dropped,
        "quota_left": quota_left}
    if error:
        run_rec["error"] = error
    # v9.0.34：问题发现一天跑两次（07:05 / 20:40）。审计文件按日期命名，而拒收原因回流
    # （rule_rejected）与总览都只认这个文件名——第二次不能覆盖第一次：列表类字段累加、
    # 单值字段取最新一次，runs 留每一次的明细。此前只有一天一跑，不存在这个问题。
    payload = {**run_rec, "runs": [run_rec]}
    prev = load_json(audit_path, default={}) if audit_path.exists() else {}
    if isinstance(prev, dict) and prev:
        runs = [r for r in (prev.get("runs") or []) if isinstance(r, dict)]
        if not runs:
            # 旧格式（没有 runs 字段）：把已有的那份整体当作当天第一次
            runs = [{k: prev[k] for k in run_rec if k in prev}]
        runs.append(run_rec)
        merged = dict(run_rec)
        for k in ("registered", "rejected", "deferred", "deferred_registered", "deferred_dropped"):
            merged[k] = list(prev.get(k) or []) + list(run_rec[k])
        merged["proposed"] = int(prev.get("proposed") or 0) + int(proposed)
        merged["runs"] = runs
        payload = merged
    save_json(audit_path, payload)
    ids = [r["topic_id"] for r in registered if r.get("topic_id")]
    day = now.strftime("%Y-%m-%d")
    subject = (f"topics: 每日问题发现注册候选 {','.join(ids)}" if ids
               else f"topics: 每日问题发现审计记录 {day}（注册 0、拒收 {len(dropped)}、顺延 {len(deferred)}）")
    extra = [str(audit_path)]
    dp = _deferred_path()
    if dp.exists():
        extra.append(str(dp))
    # 启动包总览随同一次提交入库（v8.0.168：候选队列有变化）
    from . import overview
    ov = overview.refresh_path()
    if ov:
        extra.append(ov)
    return snapshot.commit_topics(ids, subject, extra_paths=extra)


def _self_check() -> None:
    """自检：纯函数（窗口选取 / 硬规则把关），零 LLM、零生产写入。"""
    import tempfile
    s_on = {"source_id": "paper:a", "title": "Solid-state high harmonic generation in a Moire superlattice",
            "summary": "Attosecond dynamics of high harmonic generation driven by a strong field.", "keywords": ["HHG"],
            "path": "knowledge/raw/papers/a.md"}
    s_off = {"source_id": "paper:b", "title": "Implied volatility surface calibration", "summary": "Option pricing.", "keywords": []}
    idx = {s["source_id"]: s for s in (s_on, s_off)}
    scope = load_scope_terms_for_check()
    good = {"title": "莫尔超晶格中强场驱动高次谐波的阿秒动力学", "question": "莫尔超晶格能否用高次谐波读出强场下的阿秒动力学？",
            "evidence": ["paper:a", "paper:a"], "closest_topic_id": "none",
            "difference": "现有课题未涉及莫尔超晶格中的强场阿秒动力学与高次谐波读出，本候选聚焦该空白。"}
    assert _validate(good, idx, {"general-x-20260101"}, scope)[0] is False, "2 篇不得通过"
    idx["paper:c"] = dict(s_on, source_id="paper:c")
    good["evidence"] = ["paper:a", "paper:c", "paper:b"]
    assert _validate(good, idx, set(), scope)[1] == "", "3 篇（2 篇在范式内）应通过"
    assert _validate(dict(good, question="莫尔超晶格的强场高次谐波研究综述"), idx, set(), scope)[0] is False, "非问句"
    assert _validate(dict(good, evidence=["paper:a", "paper:c", "paper:zzz"]), idx, set(), scope)[0] is False, "清单外文献"
    assert _validate(dict(good, closest_topic_id="general-nope-20260101"), idx, set(), scope)[0] is False, "课题 id 不存在"
    # 范式口径：命中范式的 ≥2 篇且过半（允许带入静态物性 / 理论背景文献）
    idx["paper:d"] = dict(s_off, source_id="paper:d")
    idx["paper:e"] = dict(s_off, source_id="paper:e")
    assert _validate(dict(good, evidence=["paper:a", "paper:c", "paper:b", "paper:d"]), idx, set(), scope)[0], "2/4 过半应通过"
    assert _validate(dict(good, evidence=["paper:a", "paper:b", "paper:d", "paper:e"]), idx, set(), scope)[0] is False, "1/4 不得通过"
    assert _validate(dict(good, evidence=["paper:a", "paper:c", "paper:b", "paper:d", "paper:e"]), idx, set(), scope)[0] is False, "2/5 不过半"
    with tempfile.TemporaryDirectory() as tmp:
        from common import save_json as _save
        root = Path(tmp)
        _save(root / "summaries-2026-11-20.json", {"summaries": [dict(s_on, title="old")]})
        _save(root / "summaries-2026-11-26-r1.json", {"summaries": [s_on]})
        _save(root / "summaries-2026-10-01.json", {"summaries": [s_off]})
        now = datetime(2026, 11, 27, tzinfo=timezone.utc)
        got = window_summaries(now=now, input_dir=root)
        assert [s["source_id"] for s in got] == ["paper:a"] and got[0]["title"] != "old", "窗口选取与去重（取最新一轮）"
        data = {"topics": {"t1": {"source": SOURCE, "created_at": "2026-11-23T00:00:00Z"},
                           "t2": {"source": SOURCE, "created_at": "2026-11-01T00:00:00Z"}}}
        assert quota_left(data, now, weekly_quota=3) == 2, "周配额只数本周"
        data["topics"]["t3"] = {"source": SOURCE, "created_at": "2026-11-23T00:00:00Z", "discovery_backlog": True}
        assert quota_left(data, now, weekly_quota=3) == 2, "补位注册不占周配额"
        _save(root / "discovery-2026-11-27.json", {"rejected": [{"title": "被拒候选甲", "reason": "非问句"}]})
        _save(root / "discovery-2026-10-01.json", {"rejected": [{"title": "窗口外旧候选", "reason": "x"}]})
        fed = rule_rejected(now, audit_dir=root)
        assert [r["title"] for r in fed] == ["被拒候选甲"] and fed[0]["reason"] == "非问句", "拒收候选回流（窗口外不回流）"
        system, user = build_prompt([s_on], [], [], rule_rejected=fed)
        assert "被拒候选甲 ｜ 原因: 非问句" in user and "一次最多提 %d 个" % MAX_PROPOSE in system, "拒收回流与提议上限须进提示词"
    print("✓ topic_pipeline.discovery 自检通过")


def load_scope_terms_for_check() -> List[str]:
    """自检用：加载方向词表（只读，不落盘）。"""
    from weekend_pipeline.sources import load_scope_terms
    return load_scope_terms(persist=False)


if __name__ == "__main__":
    _self_check()

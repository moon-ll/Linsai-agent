# -*- coding: utf-8 -*-
"""课题启动包管线（v8）——ready 包的 agent 语义仲裁（v8.0.195）；v8.0.208 起兼作出口门。

定位：验收十三项（A1-A7 + G1-G4 + H1-H2）是零 LLM 可查证的**形式门**；本模块把「达标 = 具备
开始做的完整信息」的**语义维度**交给 agent 复审——问题准确清晰、意义明确、研究对象具体、
方案可操作、方法完整可复现（用户裁决 2026-11-29：关键判断不能只靠机械指标，引入对应 agent
执行）。评分口径与 writer 的撰写规范同源（writing_standard.judge_rubric）。每轮标准升级后可对
存量 ready 包重跑。

两种用法：
· 出口门（v8.0.208，用户裁决「agent 仲裁作为出口前的审核，不达标则随意见退回，由自动优化
  继续修改」）：acceptance.check_topic 在机械全过的 kickoff 包晋级前调用——pass 才晋级，
  weak / fail 退回，意见落状态 arbitral_gaps，由 exit_review.fix_until_pass 带意见重研方案；
  未判暂不晋级。
· 存量复审（`--arbitrate`，建议性）：只写报告（`research_topics/_audit/arbiter-*.json`），
  不改课题状态、不晋级、不挂起、不触发修复。

证据：问题定位在建议篇幅内给全文，否则给陈述 / 意义 / 对象的节选；方案在篇幅上限内
（G3）给**全文**，判官审全文；超限的存量稿给按步骤截的节选（≤8000 字）。带记忆复审时，
上一轮点名的缺口逐条裁定 resolved / open / unverifiable，仍未解决的旧缺口封顶裁决。

verdict：pass（六维均 ≥4）/ weak（有 3 分项）/ fail（有 ≤2 分的实质缺失）；LLM 失败记
「未判」，不阻塞整轮。回归保险丝 LINSAI_NO_LLM / LINSAI_NO_HERMES。

用法示例：
    python3 scripts/topic_pipeline.py --arbitrate all            # 全部 ready 包（只写报告）
    python3 scripts/topic_pipeline.py --arbitrate <topic_id>     # 单包
    cd scripts && python3 -m topic_pipeline.arbiter              # 自检
"""
from __future__ import annotations

import json
import math
import os
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from . import acceptance, constants as _C, state
from .writing_standard import (
    MAIN_REPORT_REL, MAIN_SUPPLEMENT_REL, PROBLEM_MAX_CHARS, SUPPLEMENT_REL,
    judge_rubric, unified_review_addendum,
)

#: 证据里每段的截断长度（字符）
_CUT = {"statement": 400, "meaning": 450, "object": 300, "criterion": 700, "method": 220, "calib": 1600}
#: 节选式证据的单包总上限（字符）——防长方案撑爆 prompt。判据段是可操作性的核心，给足预算；
#: 2026-11-29 首轮实跑教训：判据 220 字句中硬切被 agent 当成「关键参数未钉死」（节选伪影）。
_EVIDENCE_MAX = 8000
#: v8.0.205：上一轮点名的缺口另附相关原文段的总预算（字符），加在 _EVIDENCE_MAX 之外。
#: 只在节选式证据下使用——方案全文入证时判官自己就看得到全文。
_GAP_CTX_MAX = 4500
_GAP_CTX_PARA = 550
#: 一条意见（gap）的保留长度（字符）。v8.0.208 起意见要写清位置 / 缺什么 / 怎么算解决，160 字不够
_GAP_MAX = 400
#: 相关段落的入选线。打分 = 缺口与段落的 2-gram 包含率（只比汉字部分）+ 缺口里的标识符命中
#: （按稀有度加权，每个至多 0.3）+ 缺口点名的步骤（+0.15）。2026-12-02 用 5 个包最近一轮的
#: 15 条真实缺口校准：每条附 3 段共 45 段，36 段直接讲被点名的事，其余 9 段沾边（同节的风险条目、
#: 里程碑、阅读路线清单），没有无关段落。
_GAP_CTX_MIN = 0.10

#: 六个维度（v8.0.208 加「规范简洁」：用户裁决「字数压缩不是目的，目的是去掉冗余内容，规范内容和
#: 写作风格」）。前五维出自用户裁决 2026-11-29（v8.0.191）。
_DIMS = ("问题清晰", "意义明确", "对象具体", "方案可操作", "方法可复现", "规范简洁")
#: 判定规则版本号（写进报告）：规则变了，旧报告里的结论按新规则重判，不与新一轮混比。
#:   v1 = 纯打分；v2 = 带记忆复审（上轮 gaps 必查，未解决的旧缺口封顶裁决）；
#:   v3 = 出口门 + 评分口径与撰写规范同源（writing_standard.judge_rubric）+ 方案限内审全文
ARBITER_VERSION = "v3"


def _now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def exit_gate_on(gate: Optional[bool] = None) -> bool:
    """出口前仲裁门是否生效（v8.0.208）：显式参数 > 回归保险丝（置位即跳过）> workbench.json 的
    arbitral_gate（缺省开）。

    保险丝置位时跳过：回归用例保持「机械全过即晋级」的原行为，测试进程零 LLM——与 sem_dedup
    同一条纪律（夹具自己置位 LINSAI_NO_LLM，不靠入口）。生产进程不置位。
    """
    if gate is not None:
        return bool(gate)
    if os.environ.get("LINSAI_NO_LLM") or os.environ.get("LINSAI_NO_HERMES"):
        return False
    try:
        from common import load_json
        cfg = load_json(_C.PROJECT_ROOT / "memory" / "config" / "workbench.json", default={}) or {}
        return bool(cfg.get("arbitral_gate", True))
    except Exception:  # noqa: BLE001 —— 配置读不到按开着处理：宁可多审一次，不可漏审
        return True


def _nonspace(text: str) -> int:
    return len(re.sub(r"\s", "", text or ""))


def scheme_chars(tdir: Path) -> int:
    f = tdir / "03_scheme" / "scheme.md"
    return _nonspace(f.read_text(encoding="utf-8")) if f.exists() else 0


def full_scheme_mode(tdir: Path) -> bool:
    """方案在篇幅上限（G3）内 → 证据直接给方案全文，判官审全文；超限的存量稿走节选。"""
    return 0 < scheme_chars(tdir) <= _C.G3_SCHEME_MAX_CHARS


def _section(text: str, head_re: "re.Pattern[str]", limit: int) -> str:
    body = acceptance._section_body(text, head_re)
    body = re.sub(r"\s+", " ", body).strip()
    return _sentence_cut(body, limit)


def _sentence_cut(text: str, limit: int) -> str:
    """截断到句边界（。；！?），避免句中硬切被 agent 误读成「内容缺失」."""
    if len(text) <= limit:
        return text
    cut = text[:limit]
    for i in range(len(cut) - 1, max(len(cut) - 120, 0), -1):
        if cut[i] in "。；！?":
            return cut[: i + 1] + "……（节选）"
    return cut.rstrip("，、") + "……（节选）"


def _audit_dir() -> Path:
    return _C.TOPICS_ROOT / "_audit"


def _stamp() -> str:
    """报告文件名里的 UTC 时间戳（精确到秒）。"""
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H%M%SZ")


def _report_paths() -> List[Path]:
    """历次仲裁报告，按**记录的时间与轮次**升序：读文件里的 at / seq，不靠文件名排序。

    同一秒内连跑多轮时文件名无法稳定表达先后（「-02」「.02」在字典序上都排到无序号的前面），
    所以每份报告落盘时写一个单调递增的 seq；at 相同就比 seq。旧版 arbiter-<日期>.json
    没有 seq，按 0 计、排在同一时刻的最前。损坏的文件 at 为空，排最前，读的时候会被跳过。
    """
    d = _audit_dir()
    if not d.exists():
        return []
    keyed: List[Tuple[str, int, str, Path]] = []
    # v9 合并验收：历史的 delivery-*.json 也纳入同一条时间线（同一道判官的结论，不另起炉灶）。
    paths = list(d.glob("arbiter-*.json")) + list(d.glob("delivery-*.json"))
    for p in paths:
        at, seq = "", 0
        try:
            data = json.loads(p.read_text(encoding="utf-8"))
            at, seq = str(data.get("at") or ""), int(data.get("seq") or 0)
        except Exception:  # noqa: BLE001
            pass
        keyed.append((at, seq, p.name, p))
    keyed.sort()
    return [p for _, _, _, p in keyed]


def has_delivery(tdir: Path) -> bool:
    """包内是否具备两份最终交付（主报告 + 补充材料）。联审模式与 digest 都据此判定。"""
    return all((tdir / rel).exists() and (tdir / rel).stat().st_size >= 50
               for rel in (MAIN_REPORT_REL, MAIN_SUPPLEMENT_REL))


def _scheme_digest(tdir: Path) -> str:
    """联审内容哈希——报告里记下它，任何一轮都能对回当时的文本。

    单一的出口哈希（v9 合并验收）：覆盖问题定位 + 方案 + 补充材料目录 + 两份最终交付。
    两份最终交付都在时一并计入——改了主报告或补充材料也算「稿子改过」，要重新联审；
    存量包没有这两份文件，哈希算法与记录里的旧值逐字节一致（零迁移）。
    """
    import hashlib
    h = hashlib.sha256()
    rels = ["02_problem/problem.md", "03_scheme/scheme.md"]
    if (tdir / SUPPLEMENT_REL).exists():
        rels.append(SUPPLEMENT_REL)
    if has_delivery(tdir):
        rels.append(MAIN_REPORT_REL)
        rels.append(MAIN_SUPPLEMENT_REL)
    for rel in rels:
        f = tdir / rel
        h.update(rel.encode("utf-8"))
        h.update(f.read_bytes() if f.exists() else b"")
    return h.hexdigest()[:16]


def supplement_outline(tdir: Path, max_items: int = 60) -> str:
    """补充材料的目录：只列小节标题与字数（零 LLM）。

    方案 = 主报告 + 补充材料：判官审主报告全文，补充材料只给目录——核得出主报告里
    「详见补充材料 §X」指向得到不到，又不必读上万字的全文。没有补充材料时返回空串。
    """
    f = tdir / SUPPLEMENT_REL
    if not f.exists():
        return ""
    text = f.read_text(encoding="utf-8")
    heads: List[Tuple[int, str, int]] = []
    in_code = False
    for line in text.splitlines():
        if line.lstrip().startswith("```"):
            in_code = not in_code
            continue
        m = None if in_code else re.match(r"^(#{1,6})\s+(.+?)\s*$", line)
        if m:
            heads.append((len(m.group(1)), m.group(2), 0))
        elif heads:
            heads[-1] = (heads[-1][0], heads[-1][1], heads[-1][2] + _nonspace(line))
    if not heads:
        return (f"【补充材料目录】（{SUPPLEMENT_REL}，{_nonspace(text)} 字；没有小节标题）")
    lines = [f"【补充材料目录】（{SUPPLEMENT_REL}，{_nonspace(text)} 字；只列小节与字数，判官不审其全文）"]
    for level, title, chars in heads[:max_items]:
        lines.append(f"{'  ' * max(level - 1, 0)}- {title} · {chars} 字")
    if len(heads) > max_items:
        lines.append(f"……（共 {len(heads)} 节，只列前 {max_items} 节）")
    return "\n".join(lines)


def prior_findings(topic_id: str, tdir: Path) -> Dict[str, Any]:
    """该包最近一次「非 pass 且带缺口」的仲裁记录（带记忆复审的输入）。

    v8.0.200：此前每轮仲裁都从零打分，上一轮点名的缺口下一轮凭空消失——2026-11-30
    实测 key-transient 的「S7 循环验证」原样未改，却从 fail 升到 pass。现在把上轮
    gaps 作为必查项带进证据，由判官逐条裁定。

    只取判定为 weak / fail 的记录：pass 包也会带「补强建议」（基线 11 个 pass 包共 22 条，
    如 eute4「K9/K10 待标定，属开工前例行补测」），那是建议不是缺口，不该封顶下一轮。

    跳过作废的报告（voided=true）：判官给分与内容脱节的那种轮次不能当记忆——否则要么把
    外围意见当缺口带进去，要么把错误的「已解决」当事实沿用。文件按名字排序 = 时间序。
    """
    for path in reversed(_report_paths()):
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except Exception:  # noqa: BLE001
            continue
        if data.get("voided"):
            continue
        for r in data.get("results", []):
            if r.get("topic_id") == topic_id and r.get("gaps") and r.get("verdict") in ("weak", "fail"):
                return {"report": path.name, "verdict": r.get("verdict"),
                        "digest": r.get("digest"), "gaps": r["gaps"],
                        "resolved": r.get("resolved")}
    return {}


def latest_record(topic_id: str) -> Optional[Dict[str, Any]]:
    """该包最新一次有效仲裁记录（v8.0.208）：跳过作废的报告，按 (at, seq) 取最后一条。

    与 prior_findings 的区别：那个只找最近一次 weak / fail（带记忆复审的输入），会越过之后的
    pass；这个取的是「现在算数的那一次」——已 pass 的包不再有未解决缺口。记录里附 report 文件名。
    """
    hit: Optional[Dict[str, Any]] = None
    for path in _report_paths():
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except Exception:  # noqa: BLE001
            continue
        if data.get("voided"):
            continue
        for r in data.get("results") or []:
            if isinstance(r, dict) and r.get("topic_id") == topic_id and r.get("verdict") in ("pass", "weak", "fail"):
                hit = dict(r)
                hit["report"] = path.name
    return hit


def _llm_enabled() -> bool:
    if os.environ.get("LINSAI_NO_LLM") or os.environ.get("LINSAI_NO_HERMES"):
        return False
    try:
        from llm_gateway import is_llm_available
        return bool(is_llm_available())
    except Exception:  # noqa: BLE001
        return False


def _refcheck_status(tdir: Path) -> str:
    p = tdir / "04_references" / "refcheck.json"
    if not p.exists():
        return "未核实"
    try:
        data = json.loads(p.read_text(encoding="utf-8"))
        entries = data.get("entries") or data.get("results") or []
        if not isinstance(entries, list) or not entries:
            return "未核实"
        n = len(entries)
        ok = sum(1 for e in entries if isinstance(e, dict) and str(e.get("status", "")).startswith("一致"))
        return f"一致 {ok}/{n}"
    except Exception:  # noqa: BLE001
        return "未核实"


_CRIT_MARK_RE = re.compile(r"判据|判为|判定|阈值|≤|≥|<\s*\d|>\s*\d|不劣于|不超过|至少")
#: writer 自述「缺口 N 已在某处解决」的段落与「遗留项」类小节——不算证据（见 gap_context）。
_SELF_REPORT_RE = re.compile(r"遗留项|仲裁.{0,6}回应|销项|缺口\s*\d+\s*[：:]\s*已在|已在.{0,12}解决")
#: 方案开头的修改说明（课题 ID / 产出日期 /「本文件只写…」/「沿用…骨架，做五处改动」）：
#: 它逐条复述被点名的缺口，按词面相关度永远排第一，却只是 writer 的改动清单。2026-12-02 实测
#: berry / houston / floquet 三个包的全部缺口都被它占了头名。
_PREAMBLE_RE = re.compile(r"课题\s*ID|本文件只写|产出日期|沿用.{0,80}骨架|阶段[：:]\s*B\d")
_ASCII_ID_RE = re.compile(r"[A-Za-z][A-Za-z0-9_]+(?:-[A-Za-z0-9]+)*")
_TABLE_SEP_RE = re.compile(r"^\|?\s*:?-{2,}")


def _criterion_sents(body: str) -> str:
    """步骤没有单列「判据」字段时，取步骤内带判定 / 阈值字样的句子（保持原顺序）。

    v8.0.205：tdse-tddft 的 S5 把判据写成「**K4b：稳定性退化阈值**。迁移成立的判据……」，
    没有「判据」字段标题。此前证据里直接给判官一行「S5 判据：（缺）」——判官照着判了缺口，
    2026-12-02 核对：23 个包 145 个步骤里有 2 步是这种写法（另一处 order-parameter S2）。
    """
    # step_blocks 把文末的里程碑 / 预期 / 遗留项都并进最后一个步骤；只取到下一个全文性小节之前
    kept: List[str] = []
    for ln in (body or "").splitlines():
        if re.match(r"^#{1,2}\s", ln) and not acceptance._STEP_LINE_RE.match(ln):
            break
        kept.append(ln)
    sents = [s.strip() for s in re.split(r"(?<=[。；])|\n", "\n".join(kept)) if s.strip()]
    return " ".join(s for s in sents if _CRIT_MARK_RE.search(s))


def _paragraphs(text: str) -> List[Tuple[str, str]]:
    """方案 / 问题定位里的段落 → [(出处, 段落)]。出处是所在步骤号（S3）或最近的标题。

    按空行切段；表格的每一行单独算一段（相关的那一行可能在一长张表的末尾）。
    标题落在「遗留项」「对仲裁的回应」这类小节里的段落不收，writer 说自己改好了不是证据。
    """
    out: List[Tuple[str, str]] = []
    head, label, skip = "", "", False
    buf: List[str] = []

    def flush() -> None:
        nonlocal buf
        if buf and not skip:
            para = " ".join(buf).strip()
            if len(para) >= 40 and not _PREAMBLE_RE.search(para[:160]):
                out.append((label, para))
        buf = []

    for ln in (text or "").splitlines():
        s = ln.strip()
        if not s:
            flush()
            continue
        if s.startswith("#"):
            flush()
            head = s.lstrip("#").strip()
            m = acceptance._STEP_LINE_RE.match(s)
            if m:
                label = f"S{m.group(1)}"
            elif head:
                label = head[:24]
            skip = bool(_SELF_REPORT_RE.search(head))
            continue
        if s.startswith("|"):
            flush()
            if skip or _TABLE_SEP_RE.match(s.lstrip("|")) or len(s) < 20:
                continue
            out.append((label, re.sub(r"\s+", " ", s)))
            continue
        buf.append(s)
    flush()
    return out


_ID_STOP = {"md", "json", "bib", "py", "ref", "eq", "s", "t", "x", "p"}
_STEP_ID_RE = re.compile(r"(?<![A-Za-z0-9])S(\d{1,2})(?!\d)")


def _gap_ids(gap: str) -> set:
    """缺口里有辨识力的标识符：带数字的（K4b、Raj2026ref2、C1.1④），或 ≥3 字符且含大写的（TDDFT、HERO）。

    小写的普通英文词与文件扩展名不算：tmd-bic 的缺口带「problem.md」，而全方案的段落都在引用
    这个文件名，按它加分等于人人有份。
    """
    out = set()
    for t in _ASCII_ID_RE.findall(gap or ""):
        if t.lower() in _ID_STOP:
            continue
        if re.search(r"\d", t) or (len(t) >= 3 and any(c.isupper() for c in t)):
            out.add(t)
    return out


def _cjk_only(s: str) -> str:
    """去掉 ASCII 词，只留汉字与数字——2-gram 只比这部分。

    缺口里的英文词（problem.md 的 problem）会与所有引用同一文件的段落共享 2-gram，
    把不相干的段落顶到前面。
    """
    return re.sub(r"[A-Za-z_]+", " ", s or "")


def _relevance(gap: str, para: str, idf: Optional[Dict[str, float]] = None, label: str = "") -> float:
    """缺口与段落的相关度（0 起，可超过 1）：

    · 汉字部分的 2-gram 包含率——缺口的词组有多大比例出现在这一段里；
    · 标识符命中，按稀有度加权（每个至多 0.3）：只在几段里出现的标识符才说明问题，
      floquet-quantum-geometry 的缺口带 Raj2026ref2，而这个键在方案的 347 段里随处可见；
    · 缺口点名的步骤（「S5 判据…」）里的段落 +0.15：仲裁要求 writer「回到被点名的步骤正文里改」。
    """
    score = _containment(_cjk_only(gap), _cjk_only(para))
    ids = _gap_ids(gap)
    if ids:
        score += sum(0.3 * (idf or {}).get(t, 0.1) for t in ids if t in para)
    steps = _STEP_ID_RE.findall(gap or "")
    if steps and label.startswith("S") and label[1:] in steps:
        score += 0.15
    return score


def gap_context(tdir: Path, gaps: List[str], budget: int = _GAP_CTX_MAX) -> str:
    """上一轮点名的缺口 → 方案 / 问题定位里与它最相关的原文段（v8.0.205，带记忆复审的定向证据）。

    证据按步骤节选，一份 80 KB 的方案判官只看得到 7000 字；找不到对应段落时只能裁
    「证据里看不到」。2026-12-02 实测 tdse-tddft：旧缺口三条都已闭环，判官新点的三条里
    「体系 / 初态 / 哈密顿量与训练数据生成细节不可见」是节选截断（判官自己也写了
    「可能是节选截断，但需确认」），另一条是证据里的「S5 判据：（缺）」伪影——
    它们都进了下一轮必查项，不改证据就永远过不了。必查项既然点名，就把最相关的原文段
    一并交给判官裁定。

    每条缺口取相关度最高的至多两段，全体贴着预算走；没有够相关的段落就不附——不拿无关段落充数。
    """
    gaps = [g for g in (gaps or []) if str(g or "").strip()]
    if not gaps:
        return ""
    paras: List[Tuple[str, str, str]] = []  # (文件, 出处, 段落)
    for rel, tag in (("03_scheme/scheme.md", "方案"), ("02_problem/problem.md", "问题定位")):
        f = tdir / rel
        if f.exists():
            paras.extend((tag, label, p) for label, p in _paragraphs(f.read_text(encoding="utf-8")))
    if not paras:
        return ""
    df: Dict[str, int] = {}
    for _, _, p in paras:
        for t in _gap_ids(p):
            df[t] = df.get(t, 0) + 1
    idf = {t: 1.0 / math.sqrt(n) for t, n in df.items()}
    lines: List[str] = []
    used: List[int] = []
    left = budget
    for i, g in enumerate(gaps, 1):
        ranked = sorted(((-_relevance(g, p, idf, label), j) for j, (_, label, p) in enumerate(paras)))
        picked: List[Tuple[str, str, str]] = []
        for neg, j in ranked:
            if -neg < _GAP_CTX_MIN or len(picked) >= 3:
                break
            if j in used:
                continue
            used.append(j)
            picked.append(paras[j])
        for tag, label, p in picked:
            cut = _sentence_cut(re.sub(r"\s+", " ", p), min(_GAP_CTX_PARA, left))
            if len(cut) < 20:
                continue
            lines.append(f"【缺口 {i} 相关原文｜{tag} {label}】{cut}")
            left -= len(cut)
            if left <= 200:
                break
        if left <= 200:
            break
    if not lines:
        return ""
    return ("\n\n【上一轮点名缺口的相关原文——按相关度自动检索，可能不全；裁定以这里的正文为准，"
            "writer 在「遗留项」里的自述不算证据】\n" + "\n".join(lines))


def _acceptance_line(tdir: Path) -> str:
    """验收 A4/A5 证据与文献核实状态一行；没有自检记录返回空串。"""
    chk = tdir / "kickoff-check.json"
    if not chk.exists():
        return ""
    try:
        v = json.loads(chk.read_text(encoding="utf-8"))
        ev = {r.get("code"): r.get("evidence", {}) for r in v.get("results", []) if isinstance(r, dict)}
        a4 = ev.get("A4", {}) or {}
        a5 = ev.get("A5", {}) or {}
        return (f"【验收证据】A4 引用覆盖率 {a4.get('cited_ratio')}｜A5 已锚定步骤 "
                f"{a5.get('anchored_steps')}/{a5.get('steps')}｜文献核实 {_refcheck_status(tdir)}")
    except Exception:  # noqa: BLE001
        return ""


def build_evidence(tdir: Path, prior_gaps: Optional[List[str]] = None) -> str:
    """组装单包仲裁证据（v8.0.208 两种形态）。

    · 方案在篇幅上限内（full_scheme_mode）：陈述 / 意义 / 对象的要点 + 问题定位全文（建议篇幅内）
      + 方案**全文** + 补充材料目录（只列小节）+ 验收证据。判官审主报告全文，不附相关原文段。
    · 超限的存量稿：节选式证据（≤_EVIDENCE_MAX）；带上一轮缺口时另附 ≤_GAP_CTX_MAX 的相关原文。
    """
    prob = tdir / "02_problem" / "problem.md"
    sch = tdir / "03_scheme" / "scheme.md"
    ptext = prob.read_text(encoding="utf-8") if prob.exists() else ""
    stext = sch.read_text(encoding="utf-8") if sch.exists() else ""

    parts = _head_parts(ptext)
    acc = _acceptance_line(tdir)
    if full_scheme_mode(tdir):
        if 0 < _nonspace(ptext) <= PROBLEM_MAX_CHARS:
            parts.append(f"【问题定位全文】（{_nonspace(ptext)} 字，未节选）\n{ptext.strip()}")
        parts.append(f"【方案全文】（{scheme_chars(tdir)} 字，未节选）\n{stext.strip()}")
        outline = supplement_outline(tdir)
        if outline:
            parts.append(outline)
        if acc:
            parts.append(acc)
        body = "\n\n".join(parts)
    else:
        blocks = acceptance.step_blocks(stext) if stext else {}
        lines = [f"【方案步骤】共 {len(blocks)} 步：" + "；".join(f"S{k}" for k in blocks)]
        for k, b in blocks.items():
            crit = acceptance._field_segment(b, "判据")
            crit_note = ""
            if not crit.strip():
                crit = _criterion_sents(b)
                if crit.strip():
                    crit_note = "（本步未单列「判据」字段，以下取步骤内带判定 / 阈值字样的句子）"
            crit = _sentence_cut(re.sub(r"\s+", " ", crit).strip(), _CUT["criterion"])
            method = acceptance._field_segment(b, "方法")
            anchors = len(re.findall(r"\[ref:[^\]]+\]", method)) + len(re.findall(r"\[\[", method))
            method_head = _sentence_cut(re.sub(r"\s+", " ", method).strip(), _CUT["method"])
            lines.append(f"- S{k} 方法：{method_head or '（缺）'}（锚点 {anchors} 处）")
            lines.append(f"  S{k} 判据{crit_note}：{crit or '（缺）'}")
        calib = acceptance._section_body(stext, re.compile(r"^#{1,4}\s[^\n]*判据口径[^\n]*\n", re.M))
        calib_rows = [ln.strip() for ln in calib.splitlines()
                      if ln.strip().startswith("|") and re.search(r"\d", ln)]
        if calib_rows:
            lines.append(f"【判据口径表】量化行 {len(calib_rows)} 行（共享判据源，步骤可引用）：")
            lines.append(_sentence_cut("\n  ".join(calib_rows), _CUT["calib"]))
        else:
            lines.append("【判据口径表】无")
        parts.append("\n".join(lines))
        if acc:
            parts.append(acc)
        # 老对象证据节选 + 上轮缺口原文（只作用于启动包证据，不切断联审全文）
        body = "\n\n".join(parts)[:_EVIDENCE_MAX] + gap_context(tdir, prior_gaps)

    # v9 联审：两份最终交付全文无条件附上（「只给名字」的缺陷常藏在中段，不可节选）。
    # 独立于 full_scheme_mode 与 _EVIDENCE_MAX——交付本身必须全文审，不参与老对象证据的截断。
    if has_delivery(tdir):
        for rel, label in ((MAIN_REPORT_REL, "主报告"), (MAIN_SUPPLEMENT_REL, "补充材料")):
            f = tdir / rel
            text = f.read_text(encoding="utf-8") if f.exists() else ""
            body += f"\n\n【{label} {rel}】（{_nonspace(text)} 字，全文未节选）\n{text.strip()}"
    return body


def _head_parts(ptext: str) -> List[str]:
    """陈述 / 意义 / 对象三个要点（两种形态都带：判官先看到锚点，再看全文）。"""
    parts: List[str] = []
    stmt = _section(ptext, acceptance._STATEMENT_HEAD, _CUT["statement"])
    parts.append(f"【问题一句话陈述】{stmt or '（缺）'}")
    meaning = _section(ptext, acceptance._MEANING_HEAD, _CUT["meaning"])
    parts.append(f"【为什么是这个问题（意义）】{meaning or '（缺）'}")
    obj = _section(ptext, acceptance._OBJECT_HEAD, _CUT["object"])
    if not obj:
        obj = _section(ptext, acceptance._STATEMENT_HEAD, _CUT["object"])
    parts.append(f"【研究对象/判定路径】{obj or '（缺）'}")
    return parts

def arbitrate_topic(topic_id: str, llm_fn: Optional[Any] = None, dry_run: bool = False,
                    tdir: Optional[Path] = None) -> Dict[str, Any]:
    """对单个包执行 agent 语义仲裁（出口门与存量复审共用）。

    Args:
        tdir: 直接指定课题目录（自检/测试用）；缺省从状态总线定位。

    Returns:
        {topic_id, verdict: pass|weak|fail|unjudged, scores, gaps, suggestions, reason, digest,
         prior_report, resolved, mode: full|excerpt}
        gaps 是退回修改的「意见」：仍未解决的旧缺口（沿用原文）+ 判官本轮新点的；不阻塞的改进在 suggestions。
    """
    if tdir is None:
        tdir_path = state.topic_dir(topic_id)
        if tdir_path is None:
            return {"topic_id": topic_id, "verdict": "unjudged", "reason": "课题目录不存在"}
        tdir = Path(tdir_path)
    full = full_scheme_mode(tdir)
    prior = prior_findings(topic_id, tdir) if tdir is not None else {}
    evidence = build_evidence(tdir, None if full else prior.get("gaps"))
    digest = _scheme_digest(tdir)

    carry = ""
    schema_gaps = ('"gaps": ["导致某一维不到 4 分的问题，≤3条，每条写清位置 / 缺什么 / 怎么算解决"], '
                   '"suggestions": ["不阻塞开工的改进，没有就给 []"], ')
    if prior.get("gaps"):
        changed = bool(prior.get("digest")) and prior["digest"] != digest
        where = ("到方案全文里找对应内容" if full
                 else "到上面的证据里找对应内容（每条缺口另附了按相关度检索到的原文段）")
        # v9.0.13：文本改过就要重新核对，别照抄上一轮的描述。
        # 实测（houston 2026-12-06）：连修 9 轮后判官仍把上一轮的缺口原文（"再次抄写C1—C14阈值"）
        # 照抄进 gaps——而客观上阈值只剩在判据口径表里。上一轮缺口是必查项，但它是「要核的问题」，
        # 不是「已核的结论」；改了稿就必须对着当前文本重新核一遍。
        recheck = (
            "**本轮文本已经改过**（内容哈希变了）——逐条对着当前文本重新核对：改过的地方裁 resolved，"
            "只有当前文本里确实还在的问题才裁 open。上一轮那几条的描述是「要核的问题」，不是结论，"
            "不要照抄它的措辞。" if changed else
            "**本轮文本未改动**——上一轮的问题原样还在，除非证据里明确写了解决办法，否则一律 open。"
        )
        carry = (
            f"\n\n【上一轮仲裁点名的缺口——必查项，逐条裁定】（出处 {prior['report']}，"
            f"当时判定 {prior.get('verdict')}；{'此后方案/问题定位的文本有改动' if changed else '文本未改动'}）\n"
            + "\n".join(f"{i + 1}. {g}" for i, g in enumerate(prior["gaps"]))
            + f"\n对每一条{where}，裁定 resolved"
            "（已解决：能看到针对它的修改）/ open（仍存在：原问题照旧，或看不到任何针对性修改）/ "
            "unverifiable（证据里都找不到相关段落，无法判定）。"
            + recheck +
            "新发现的缺口照常写进 gaps；仍 open 的旧缺口必须原样保留"
            "在 gaps 里，不得因为证据更新而略去。"
        )
        schema_gaps = ('"resolved": [{"gap": "上轮缺口原文或其序号", "status": "resolved|open|unverifiable", '
                       '"note": "≤40字"}], ' + schema_gaps)

    joint = has_delivery(tdir)                      # v9 联审：有最终交付就一并评判，同一道 agent
    note = ("方案主报告全文完整给出（未节选）——主报告里的实质缺失都要指出；细节放进补充材料、"
            "主报告一句指向是规范做法，不算缺失（补充材料只给目录：指向不到的小节才算）。" if full else
            "证据是节选——只判证据里可见的实质缺失。")
    system = (
        "你是课题的出口验收 agent（唯一评判 agent）。机械初筛（文献量 / 引用可解析 / 篇幅 / "
        "步骤要素等十三项）已由零 LLM 门禁另行通过，你只做语义评判。"
        "六维标准各 1-5 分：问题清晰、意义明确、对象具体、方案可操作、方法可复现、规范简洁。"
        f"注意：{note}问题定位的节选以「……（节选）」标记，截断本身不算缺陷。\n"
        + judge_rubric()
        + (unified_review_addendum() if joint else "") + "\n"
        "verdict：pass（六维均 ≥4）/ weak（有 3 分项）/ fail（有 ≤2 分）。\n"
        '只输出 JSON：{"verdict": "pass|weak|fail", "scores": {'
        + ", ".join(f'"{k}": n' for k in _DIMS) + '}, ' + schema_gaps + '"reason": "≤80字"}'
    )
    user = f"【课题】{topic_id}\n\n{evidence}{carry}"
    try:
        if llm_fn is not None:
            verdict = llm_fn(system, user)
        else:
            if not _llm_enabled():
                return {"topic_id": topic_id, "verdict": "unjudged",
                        "reason": "仲裁未启用（回归保险丝 / LLM 不可用）"}
            from llm_gateway import llm_complete
            ok, text, _meta = llm_complete(system, user, timeout=120, prefer="weekend_input")
            if not ok:
                raise RuntimeError(f"LLM 调用失败: {str(_meta)[:80]}")
            try:
                verdict = json.loads(text)
            except Exception:
                m = re.search(r"\{.*\}", text, re.S)
                if not m:
                    raise RuntimeError("LLM 未返回可解析 JSON")
                verdict = json.loads(m.group(0))
        v = str(verdict.get("verdict", "")).lower()
        if v not in ("pass", "weak", "fail"):
            raise RuntimeError(f"未知 verdict: {v!r}")
        scores = {k: int(verdict.get("scores", {}).get(k, 0)) for k in _DIMS}
        # 判官自报的 verdict 不得高于它自己给的分数（v8.0.208）：pass 的定义是六维均 ≥4。
        # 只往下压、不往上抬；分数缺失（全 0）时不动 verdict。2026-12-03 复核 26 份有效报告，
        # 没有出现过 verdict 高于分数的情况——这是道保险，不是补丁。
        if all(scores.values()):
            low = min(scores.values())
            if low <= 2:
                v = "fail"
            elif low == 3 and v == "pass":
                v = "weak"
        resolved = _resolve_table(prior, verdict.get("resolved"))
        # 进下一轮记忆的 gaps：仍未解决的旧缺口**沿用原文**，不被判官每轮的重述替换。
        # 判官每轮都用自己的话再说一遍，几轮下来一条具体、带出处的批评会被稀释成
        # 「闭环不足」这种泛话（2026-11-30 实测：key-transient 的基线缺口一轮就被改写）。
        # 判官本轮另写的条目，与已认领的旧缺口不是同一件事的，作为新缺口追加在后面。
        carried = [x["gap"] for x in resolved if x["status"] in ("open", "unverifiable")]
        fresh = []
        for g in (verdict.get("gaps") or []):
            g = str(g)[:_GAP_MAX]
            if not g:
                continue
            # 是某条旧缺口的重述，或与本轮已收的另一条新缺口重复：不收
            if any(_same_gap(g, c) for c in carried + fresh):
                continue
            fresh.append(g)
        gaps = (carried + fresh)[:5]
        # v9 合并验收：gaps 是「导致不满 4 分的问题」——pass 不允许带未解决缺口，
        # 判官自报 pass 却列了缺口时压成 weak（沿用交付验收的诚实性约束，只会更保守）。
        if v == "pass" and gaps:
            v = "weak"
        # 「仍存在」与「节选里看不清」都算未解决：看不清不等于没问题，封顶并交回重研写明白
        n_open = sum(1 for r in resolved if r["status"] in ("open", "unverifiable"))
        if n_open:
            # 上一轮点名的缺口仍未解决：裁决不得高于上一轮。pass 被判出来也不认——
            # 满分而旧缺陷原样保留，正是 2026-11-30 那轮 23 包全 pass 的成因。
            rank = {"fail": 0, "weak": 1, "pass": 2}
            if prior.get("verdict") in rank and rank[v] > rank[prior["verdict"]]:
                v = prior["verdict"]
            elif v == "pass":
                v = "weak"
        return {"topic_id": topic_id, "verdict": v, "scores": scores,
                "gaps": gaps, "reason": str(verdict.get("reason", ""))[:120],
                "suggestions": [str(s)[:200] for s in (verdict.get("suggestions") or []) if str(s).strip()][:5],
                "digest": digest, "prior_report": prior.get("report"),
                "resolved": resolved, "mode": "full" if full else "excerpt"}
    except Exception as exc:  # noqa: BLE001 —— 单包失败不阻塞整轮
        return {"topic_id": topic_id, "verdict": "unjudged", "reason": f"仲裁失败: {str(exc)[:80]}"}


def _norm_gap(s: str) -> str:
    """缺口文本的归一化键：去空白与一切标点，只留字母数字与 CJK。

    判官回写缺口时不会逐字照抄——2026-11-30 实测把「K9复位保真度与K10」写成「K9复位保真度与、K10」，
    差一个顿号。按原文精确匹配会把判官已裁定的条目全判成「未裁定」。
    """
    return "".join(ch.lower() for ch in str(s or "") if ch.isalnum())


#: 判官本轮写的缺口与某条旧缺口是否「同一件事」的判别线（2-gram 包含率）。
#: 2026-11-30 实测 12 对真实文字：同一缺口的改写 0.41 / 0.21 / 0.39，不同缺口（跨包与基线
#: 彼此之间共 9 对）最高 0.08。取 0.15。改这个数必须过 test_same_gap_threshold_table。
#: 为什么不用 Jaccard：原文 63 字、改写 28 字，Jaccard 被长度差压到 0.13–0.26，与「不同」
#: 的上限 0.03 挤在一起分不开；包含率只看短的一方的词组有多少出现在长的一方里，不受长度影响。
_SAME_GAP_CONTAIN = 0.15


def _gram_set(s: str, n: int = 2) -> set:
    k = "".join(c for c in str(s or "").lower() if c.isalnum())
    return {k[i:i + n] for i in range(len(k) - n + 1)}


def _containment(a: str, b: str) -> float:
    """较短一方的 2-gram 有多大比例出现在较长一方里（0–1）。"""
    A, B = _gram_set(a), _gram_set(b)
    if not A or not B:
        return 0.0
    S, L = (A, B) if len(A) <= len(B) else (B, A)
    return len(S & L) / len(S)


def _same_gap(a: str, b: str) -> bool:
    """两段缺口文字是否指同一件事：2-gram 包含率 >= _SAME_GAP_CONTAIN。

    判官在 resolved 与 gaps 里对同一条旧缺口写的是两种说法，字面上没有子串关系
    （「S7反演似然依赖S6前向引擎再对标S6」vs「S7似然由S6前向引擎给出再对标S6」），
    所以不能比子串，比包含率。比不了就当不是同一件事（多收一条，不丢新问题）。
    """
    try:
        return _containment(a, b) >= _SAME_GAP_CONTAIN
    except Exception:  # noqa: BLE001
        return False


def _resolve_table(prior: Dict[str, Any], raw: Any) -> List[Dict[str, str]]:
    """把判官对上轮缺口的裁定对回原缺口；没被裁到的条目按 open 算（不许悄悄漏掉）。

    匹配顺序：归一化后全等 → 序号（判官常写「1. <改写的摘要>」）→ 摘录（只摘半句）→
    改写（词组重合度最高的一条，须过 _SAME_GAP_CONTAIN）。
    """
    if not prior.get("gaps"):
        return []
    judged: List[Tuple[str, Dict[str, str]]] = []
    for item in (raw if isinstance(raw, list) else []):
        if not isinstance(item, dict):
            continue
        st = str(item.get("status", "")).lower()
        if st not in ("resolved", "open", "unverifiable"):
            st = "open"
        judged.append((str(item.get("gap", "")), {"status": st, "note": str(item.get("note", ""))[:80]}))

    def take(j: int) -> Dict[str, str]:
        used.add(j)
        return judged[j][1]

    def match(i: int, gap: str) -> Optional[Dict[str, str]]:
        """把原缺口第 i 条对到判官的一条裁定上；同一条裁定不许对两条缺口。"""
        key = _norm_gap(gap)
        # ① 归一化后全等（判官只改了标点）
        for j, (text, _hit) in enumerate(judged):
            if j not in used and _norm_gap(text) == key:
                return take(j)
        # ② 序号：判官常写「1. <自己改写的摘要>」「缺口 2：…」「第3条」。2026-11-30 实测
        #    两次调用都写「1. S7反演似然依赖…」——文字是改写的，按内容对不上，序号是明确的。
        for j, (text, _hit) in enumerate(judged):
            if j in used:
                continue
            head = re.match(r"^\s*(?:缺口\s*|第\s*)?(\d{1,2})(?:\s*[条.．:：、)]|\s|$)", text)
            if head and int(head.group(1)) == i + 1:
                return take(j)
        # ③ 摘录：判官只摘半句。片段须覆盖原缺口的 >=30% 且自身 >=6 个有效字符——
        #    「S2」「判据」这种两三个字的短串不许当匹配。
        for j, (text, _hit) in enumerate(judged):
            if j in used:
                continue
            k = _norm_gap(text)
            if len(k) >= 6 and len(k) >= 0.3 * len(key) and (k in key or key in k):
                return take(j)
        # ④ 改写：判官既不带你给的序号，也不摘原文，只用自己的话把缺口再说一遍。
        #    2026-12-03 实测四次真实调用：两次写「1. <原文>」（②接得住），两次纯改写——三条裁定
        #    全落成「判官未裁定、按仍存在计」，而判官的 reason 明明写着三条都已闭环。
        #    按词组重合度找最像的一条，判别线沿用 _SAME_GAP_CONTAIN（2026-12-03 实测这三对改写
        #    为 0.83 / 0.95 / 0.78；错位配对 0.00，与同轮新缺口的重合度 0.00–0.04）。
        best, best_score = None, 0.0
        for j, (text, _hit) in enumerate(judged):
            if j in used:
                continue
            score = _containment(gap, text)
            if score > best_score:
                best, best_score = j, score
        if best is not None and best_score >= _SAME_GAP_CONTAIN:
            return take(best)
        return None

    out = []
    used: set = set()
    for i, g in enumerate(prior["gaps"]):
        hit = match(i, g)
        out.append({"gap": g, "status": hit["status"] if hit else "open",
                    "note": hit["note"] if hit else "判官未裁定这条，按仍存在计"})
    return out


def arbitrate_all(topic_ids: Optional[List[str]] = None, llm_fn: Optional[Any] = None,
                  dry_run: bool = False, limit: Optional[int] = None) -> Dict[str, Any]:
    """对 ready 包执行一轮仲裁；落盘 `_audit/arbiter-<日期>T<时分秒>Z.json`（dry-run 不写、不覆盖）。

    v8.0.200 带记忆：每包带上其最近一次仲裁的 gaps 作必查项；仍有 open 的旧缺口时裁决不高于上一轮。

    Returns:
    {ran, pass, weak, fail, unjudged, results: [...], report, report_file}
    """
    if topic_ids is None:
        root = _C.TOPICS_ROOT / "ready"
        topic_ids = sorted(d.name for d in root.iterdir() if d.is_dir()) if root.exists() else []
    if limit:
        topic_ids = topic_ids[:limit]
    results = [arbitrate_topic(tid, llm_fn=llm_fn, dry_run=dry_run) for tid in topic_ids]
    summary = {"ran": len(results),
               "pass": sum(1 for r in results if r["verdict"] == "pass"),
               "weak": sum(1 for r in results if r["verdict"] == "weak"),
               "fail": sum(1 for r in results if r["verdict"] == "fail"),
               "unjudged": sum(1 for r in results if r["verdict"] == "unjudged")}
    n_open = sum(1 for r in results for x in (r.get("resolved") or [])
                 if x["status"] in ("open", "unverifiable"))
    report = {"at": _now(), "standard": "具备开始做的完整信息（agent 语义复审）",
              "arbiter_version": ARBITER_VERSION,
              "prior_open": n_open, **summary, "results": results}
    if not dry_run and results:
        # 报告不覆盖、顺序不靠文件名（v8.0.200）：此前按日期命名，同日重跑互相覆盖，11-29 的
        # 完整基线被三次单包仲裁盖掉，只能从 git 历史恢复。后来给文件名加时分秒 + 同秒序号，
        # 又发现「同秒内的先后」没法用文件名字典序稳定表达（「-02」「.02」都会排到无序号的前面）。
        # 所以顺序记在报告里：seq 取现有报告的最大值 + 1，_report_paths 按 (at, seq) 排。
        existing = _report_paths()
        seq = 1
        for q in existing:
            try:
                seq = max(seq, int(json.loads(q.read_text(encoding="utf-8")).get("seq") or 0) + 1)
            except Exception:  # noqa: BLE001
                pass
        report["seq"] = seq
        _audit_dir().mkdir(parents=True, exist_ok=True)
        path = _audit_dir() / f"arbiter-{_stamp()}-{seq:04d}.json"
        n = 2
        while path.exists():                      # 同一秒且 seq 也撞上（极少见）：再加后缀
            path = _audit_dir() / f"arbiter-{_stamp()}-{seq:04d}.{n}.json"
            n += 1
        path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return {**summary, "prior_open": n_open, "results": results,
            "report": report if not dry_run else None,
            "report_file": path.name if (not dry_run and results) else ""}


def latest_verdicts() -> Dict[str, Dict[str, Any]]:
    """每个包最新一次有效仲裁（v8.0.207，供总览展示）：跳过作废的报告，按 (at, seq) 取最后一条。

    v8.0.208：带 digest（仲裁时方案与问题定位的内容哈希）与 at——总览据此判断结论是否过期
    （此后文本改过就要复仲裁）。

    Returns:
        {topic_id: {"verdict": pass|weak|fail, "gaps": 缺口条数, "report": 文件名, "digest": …, "at": …}}
    """
    out: Dict[str, Dict[str, Any]] = {}
    for p in _report_paths():
        try:
            data = json.loads(p.read_text(encoding="utf-8"))
        except Exception:  # noqa: BLE001
            continue
        if data.get("voided"):
            continue
        for r in data.get("results") or []:
            if isinstance(r, dict) and r.get("topic_id") and r.get("verdict") in ("pass", "weak", "fail"):
                out[r["topic_id"]] = {"verdict": r["verdict"], "gaps": len(r.get("gaps") or []),
                                      "report": p.name, "digest": r.get("digest"),
                                      # v9.0.36：判官留给通过包的建议条数（总览据此标「待精修」）
                                      "suggestions": len(r.get("suggestions") or []),
                                      "at": data.get("at") or "", "reason": r.get("reason") or ""}
    return out


def _self_check() -> None:
    """自检：证据组装截断 + 裁决解析 + 失败不阻塞。"""
    import tempfile
    with tempfile.TemporaryDirectory() as tmp:
        tdir = Path(tmp) / "t1"
        (tdir / "02_problem").mkdir(parents=True)
        (tdir / "03_scheme").mkdir(parents=True)
        (tdir / "02_problem" / "problem.md").write_text(
            "## 问题一句话陈述\n\n能否分离贝里曲率偶极贡献？\n\n"
            "## 为什么是这个问题（现状与空白）\n\n" + "意义论证。" * 100 + "\n\n"
            "## 新颖性对照\n\n1. 差异。\n", encoding="utf-8")
        (tdir / "03_scheme" / "scheme.md").write_text(
            "## S1 第一步\n- **方法**：做法 [ref:refA]。\n- **判据**：信噪比大于 3。\n\n"
            "## 首月路线\n先做 S1。\n", encoding="utf-8")
        ev = build_evidence(tdir)
        assert "能否分离贝里曲率偶极贡献" in ev and "S1" in ev and len(ev) <= _EVIDENCE_MAX
        def _llm(system, user):
            assert "S1" in user, "证据须进 prompt"
            return {"verdict": "weak", "scores": {"问题清晰": 5, "意义明确": 4, "对象具体": 4,
                                                  "方案可操作": 3, "方法可复现": 4},
                    "gaps": ["S2 判据未量化"], "reason": "整体达标，个别判据待量化"}
        r = arbitrate_topic("t1", llm_fn=_llm, dry_run=True, tdir=tdir)
        assert r["verdict"] == "weak" and r["scores"]["问题清晰"] == 5, r
        r2 = arbitrate_topic("t1", llm_fn=lambda s, u: (_ for _ in ()).throw(RuntimeError("接口抖动")),
                             dry_run=True, tdir=tdir)
        assert r2["verdict"] == "unjudged" and "仲裁失败" in r2["reason"]
    print("✓ arbiter 自检通过")


if __name__ == "__main__":
    _self_check()

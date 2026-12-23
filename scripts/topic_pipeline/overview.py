# -*- coding: utf-8 -*-
"""课题启动包管线（v8）——启动包总览（v8.0.168，零 LLM）。

用户裁决 2026-11-27：项目的目的就是产出课题启动包，启动包之后的事由用户自行安排；关注点是
「高质量、有效启动包的产出效率」。所以产出物要一页看清：哪些包达标可用、哪些不达标及缺什么、
在途的有多少。

本模块按**当前**验收规则对每个已产出的包做 dry-run 复判（不改动任何状态），写成
research_topics/_audit/启动包总览.md。刷新时机：每日深研 worker 跑完、每日问题发现之后、
--repair 之后；也可手动刷新。

用法示例：
    python3 scripts/topic_pipeline.py --overview            # 刷新并提交
    python3 scripts/topic_pipeline.py --overview --dry-run  # 只打印不落盘
    cd scripts && python3 -m topic_pipeline.overview         # 自检
"""
from __future__ import annotations

import json
import re
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

from common import load_json, now_utc

from . import (acceptance, arbiter, constants as _C, daily, deep_research, gap_repair, physics_review,
               polish, ranking, refcheck, snapshot, state)

OVERVIEW_NAME = "启动包总览.md"

#: 「近 N 天产出效率」的统计窗口（天）
EFFICIENCY_DAYS = 7
#: 计量账本里 agent 调用的用途标记：`深研 <步骤>` / `修复 <步骤>` / `完善 <步骤>`（deep_research 打的；完善 = --refine，
#: v8.0.188）；没有标记的是别的流程
# v9.0.36：精修（一次 writer 会话）与物理审读（critic）各算一类，别混进「未标记用途」
_TAG_RE = re.compile(r"^(深研|修复|完善|精修|物理审读)(?:\s+(\w+))?$")
#: 深研步骤 → 标签（用途标记里记的是步骤名，不是 profile 名）
_STEP_LABEL = {"background": "背景调研", "problem": "问题定位", "scheme": "方案分解"}
#: 深研 / 修复各步骤对应的 hermes profile（计量账本里的 name）
_PROFILE_LABEL = {"researcher": "背景调研", "analyst": "问题定位", "writer": "方案分解"}


def _ledger_files() -> List[Path]:
    """计量账本的月分片（当月与上月）：近 7 天的记录可能跨月。"""
    try:
        import step_usage
        usage = Path(step_usage.USAGE_DIR)
        prefix = step_usage.SHARD_PREFIX
    except Exception:  # noqa: BLE001
        return []
    now = datetime.now(timezone.utc)
    months = [now.strftime("%Y-%m"), (now - timedelta(days=31)).strftime("%Y-%m")]
    return [usage / f"{prefix}{m}.jsonl" for m in months]


def efficiency(days: int = EFFICIENCY_DAYS, ledger_files: Optional[List[Path]] = None) -> Dict[str, Any]:
    """近 N 天的产出与开销（零 LLM；读计量账本 step-usage-*.jsonl 与课题状态）。

    用户裁决 2026-11-28「持续产出优化」：要持续优化，先得有连续的度量。
    """
    now = datetime.now(timezone.utc)
    since = (now - timedelta(days=days)).strftime("%Y-%m-%dT%H:%M:%SZ")
    out: Dict[str, Any] = {"days": days, "since": since, "steps": {}, "tagged": {}, "untagged": {"n": 0, "min": 0.0},
                           "agent_minutes": 0.0, "agent_calls": 0, "agent_fail": 0, "llm_minutes": 0.0, "llm_calls": 0}
    for f in (ledger_files if ledger_files is not None else _ledger_files()):
        if not f or not f.exists():
            continue
        try:
            lines = f.read_text(encoding="utf-8").splitlines()
        except OSError:
            continue
        for line in lines:
            try:
                r = json.loads(line)
            except ValueError:
                continue
            if not isinstance(r, dict) or str(r.get("ts") or "") < since:
                continue
            try:
                minutes = float(r.get("elapsed_s") or 0) / 60
            except (TypeError, ValueError):
                minutes = 0.0
            if r.get("kind") == "hermes_agent":
                st = out["steps"].setdefault(str(r.get("name") or "?"), {"n": 0, "min": 0.0, "fail": 0})
                st["n"] += 1
                st["min"] += minutes
                if r.get("success") is False:
                    st["fail"] += 1
                    out["agent_fail"] += 1
                out["agent_minutes"] += minutes
                out["agent_calls"] += 1
                m = _TAG_RE.match(str(r.get("note") or ""))
                if m:
                    tg = out["tagged"].setdefault(m.group(1), {})
                    st = tg.setdefault(m.group(2) or "", {"n": 0, "min": 0.0})
                    st["n"] += 1
                    st["min"] += minutes
                else:
                    out["untagged"]["n"] += 1
                    out["untagged"]["min"] += minutes
            else:
                out["llm_minutes"] += minutes
                out["llm_calls"] += 1
    return out


#: 各判据不过时「缺什么」的短话（按证据取最贴切的一条）
#: 各判据对应的「做达标需要什么」（耗时为 2026-11-27 真实运行实测的量级）
FIX_ACTION = {
    "A1": "重做背景调研（约 10 分钟）",
    "A2": "重做问题定位（约 13 分钟）",
    "A3": "重做方案分解（约 8 分钟）",
    "A5": "重做方案分解（约 8 分钟）",
    "A6": "重做方案分解（约 8 分钟）",
    "A7": "重做方案分解（约 8 分钟）",
    "A4": "引用 / 溯源修复（零 LLM 修复链）",
    "H1": "重新组装（零 LLM）",
    "H2": "重新组装（零 LLM）",
    "G1": "压缩报告篇幅",
    "G2": "内联知识库链接（零 LLM 修复链）",
    "G3": "整理成主报告 + 补充材料（约 8 分钟）",
}
ALL_CODES = ("A1", "A2", "A3", "A4", "A5", "A6", "A7", "G1", "G2", "G3", "H1", "H2")
#: 2026-11-27 生产实测：B1 9.8 分钟、B2 11.2 分钟（修复存量包时 13.0 分钟）、B3 8.0 分钟
_STEP_COST_MIN = {"A1": 10, "A2": 13, "A3": 8, "A5": 8, "A6": 8, "A7": 8, "G3": 8}


def _audit_dir() -> Path:
    return Path(_C.TOPICS_ROOT) / "_audit"


def _cell(text: Any, limit: int = 90) -> str:
    """表格单元格：压平空白、转义竖线、截断。"""
    s = re.sub(r"\s+", " ", str(text or "")).replace("|", "｜").strip()
    return s if len(s) <= limit else s[: limit - 1] + "…"


def _problem_line(tdir: Path, rec: Dict[str, Any]) -> str:
    """一句话问题：优先取报告「一、问题一句话陈述」的首行，其次课题卡，最后标题。"""
    rp = tdir / "topic-report.md"
    if rp.exists():
        try:
            m = re.search(r"^##\s*一、问题一句话陈述\s*\n(.*?)(?=^##\s|\Z)", rp.read_text(encoding="utf-8"), re.M | re.S)
        except Exception:  # noqa: BLE001
            m = None
        if m:
            for line in (m.group(1) if m else "").splitlines():
                s = re.sub(r"^[\s>*_\-–—|`#]+", "", line).strip().strip("*_").strip()
                if s and not s.startswith(("迁移自", "注：", "注:")):
                    return s
    return str(rec.get("problem") or rec.get("title") or "")


def _gap_brief(result: Dict[str, Any]) -> str:
    """把一条未过判据的证据压成一句人话。"""
    ev = result.get("evidence") or {}
    code = result.get("code")
    if not isinstance(ev, dict):
        return _cell(ev or result.get("name"), 60)
    if code == "A2":
        parts = []
        if not ev.get("problem_md") or not ev.get("statement"):
            parts.append("缺问题定位文件或一句话陈述")
        elif not ev.get("is_question"):
            parts.append("陈述不是可判定的问句")
        if not ev.get("novelty_section"):
            parts.append("缺实质的新颖性对照")
        if not ev.get("meaning_section"):
            parts.append("缺意义节（为什么是这个问题）")
        if not ev.get("object_locked"):
            parts.append("研究对象未锁定（缺判定路径或对象范围节）")
        return "；".join(parts) or "问题定位不达标"
    if code == "A1":
        from .constants import A1_MIN_RECENT, A1_MIN_SOURCES
        return (f"实引文献不足（论文 {ev.get('cited_refs', 0)} 篇 / 笔记 {ev.get('paper_notes', 0)} 篇，"
                f"须 ≥{A1_MIN_SOURCES} 且近两年 ≥{A1_MIN_RECENT}）")
    if code == "A3":
        return "方案步骤不足或缺判据 / 方法要素 / 量化判据 / 首月路线"
    if code == "A6":
        return "报告缺「预期结果」节或缺量化预期"
    if code == "A7":
        return (f"启动阅读路线缺分组 {ev.get('missing_groups') or ''} 或实引不足"
                if ev.get("missing_groups") or (ev.get("route_refs") or 0) < 3
                else "启动阅读路线不达标")
    if code == "H1":
        return "缺说明文档 00_README.md（重新组装即得）"
    if code == "H2":
        return "缺 agent-brief.md 或覆盖步骤不全（重新组装即得）"
    if code == "A5":
        missing = ev.get("unanchored_steps") or []
        return (f"步骤 {'、'.join(missing)} 的「方法」缺文献锚点" if missing
                else "方案无步骤节，方法文献无从锚定")
    if code == "A4":
        bits = []
        if ev.get("entries") and ev.get("with_source", 0) < ev.get("entries", 0):
            bits.append("文献条目缺溯源")
        if ev.get("dangling_recoverable"):
            bits.append("正文引用了不存在的条目")
        if (ev.get("cited_ratio") or 0) < (ev.get("min_ratio") or 0.6):
            bits.append(f"文献被正文实引的比例 {round((ev.get('cited_ratio') or 0) * 100)}% 不足 60%")
        return "；".join(bits) or "参考文献不达标"
    if code == "G1":
        return f"报告 {ev.get('report_chars', '?')} 字，超出 8000 字上限"
    if code == "G3":
        return f"方案主报告 {ev.get('scheme_chars', '?')} 字，超出 8000 字上限（细节移入补充材料、冗余删除）"
    if code == "仲裁":
        return _cell(result.get("_brief") or "出口仲裁未通过", 90)
    if code == "G2":
        return "正文内联知识库链接不足 5 个或链接损坏"
    return _cell(result.get("name"), 60)


def _fix_action(failed: List[Dict[str, Any]]) -> str:
    codes = [r["code"] for r in failed if r["code"] in FIX_ACTION]
    extra = [r["_action"] for r in failed if r.get("_action")]
    if not codes:
        return "；".join(extra)
    text = " + ".join(FIX_ACTION[c] for c in codes) + ("；" if extra else "") + "；".join(extra)
    if len(codes) < 2:
        return text                                   # 单项：动作里已带耗时
    minutes = sum(_STEP_COST_MIN[c] for c in codes if c in _STEP_COST_MIN)
    return f"{text}，合计约 {minutes} 分钟" if minutes else text


def _latest_discovery() -> Dict[str, Any]:
    root = _audit_dir()
    files = sorted(p for p in root.glob("discovery-*.json") if re.fullmatch(r"discovery-\d{4}-\d{2}-\d{2}\.json", p.name))
    if not files:
        return {}
    return load_json(files[-1], default={}) or {}


def _deferred_queue_titles() -> List[str]:
    """顺延留队队列的标题（v9.0.27）：读 `_audit/discovery-deferred.json`，过期项按证据窗口剔除。

    总览此前只报「上一次运行新攒了几条」（审计记录里的 deferred），不报队列实况——2026-12-20
    实测审计记 4、队列 9，一页看清的口径不能只报增量。
    """
    try:
        from . import discovery
        return [str(x.get("title") or "") for x in discovery._load_deferred() if x.get("title")]
    except Exception:  # noqa: BLE001 —— 总览是只读报表，读不到就少报一行，不崩
        return []


def _discovery_totals(since_day: str) -> Dict[str, int]:
    """近 N 天问题发现的累计：提议 / 注册 / 拒收 / 顺延（读每日审计记录）。"""
    tot = {"proposed": 0, "registered": 0, "rejected": 0, "deferred": 0, "days": 0}
    for p in sorted(_audit_dir().glob("discovery-????-??-??.json")):
        if p.name[len("discovery-"):-len(".json")] < since_day:
            continue
        d = load_json(p, default={}) or {}
        if not isinstance(d, dict):
            continue
        tot["days"] += 1
        tot["proposed"] += int(d.get("proposed") or 0)
        for k in ("registered", "rejected", "deferred"):
            tot[k] += len(d.get(k) or [])
    return tot


def collect() -> Dict[str, Any]:
    """汇总当前所有启动包与在途候选（零 LLM，只读）。"""
    data = state.load_state()
    # 每个包最新一次 agent 仲裁的等级（v8.0.207）：机械验收只查结构，能不能开工以仲裁为准。
    # v8.0.208：达标 = 十三项全过 + 出口仲裁 pass 且结论未过期（digest 与当前文本一致）
    arb = arbiter.latest_verdicts()
    ready: List[Dict[str, Any]] = []
    for tid in state.list_by_stage(data, "ready") + state.list_by_stage(data, "active"):
        rec = state.get_topic(data, tid) or {}
        tdir = state.topic_dir(tid)
        if not tdir:
            continue
        tdir = Path(tdir)
        out = acceptance.check_topic(tid, dry_run=True)
        v = out.get("verdict") or {}
        failed = [r for r in v.get("results", []) if not r.get("passed")]
        if v.get("dir_issues"):
            failed = failed + [{"code": "目录", "name": "阶段目录一致性", "evidence": "；".join(v["dir_issues"])}]
        a = arb.get(tid) or {}
        fresh = bool(a.get("digest")) and a.get("digest") == arbiter._scheme_digest(tdir)
        arb_ok = a.get("verdict") == "pass" and fresh
        if v.get("passed") and not v.get("dir_issues") and not arb_ok:
            # 机械全过而仲裁没放行：总览里算不达标，写清是哪一种、怎么修
            if a.get("verdict") == "pass" and not fresh:
                brief, action = "仲裁结论已过期（此后方案或问题定位改过，须复仲裁）", "复仲裁（--arbitrate，约 10 秒）"
            elif not a:
                brief, action = "还没过出口仲裁", "复仲裁（--arbitrate，约 10 秒）"
            else:
                brief = f"出口仲裁 {a.get('verdict')}（{a.get('gaps') or 0} 条缺口）"
                action = "带意见重研方案（--repair，约 10 分钟）"
            failed = failed + [{"code": "仲裁", "name": "出口仲裁", "evidence": {"verdict": a.get("verdict"),
                                                                               "stale": bool(a) and not fresh},
                                "_brief": brief, "_action": action}]
        papers = 0
        try:
            papers = len(acceptance._cited_refs(tdir)[0])
        except Exception:  # noqa: BLE001
            papers = 0
        chars = 0
        rp = tdir / "topic-report.md"
        if rp.exists():
            try:
                chars = len(re.sub(r"\s", "", rp.read_text(encoding="utf-8")))
            except Exception:  # noqa: BLE001
                chars = 0
        ready.append({
            "topic_id": tid, "title": rec.get("title") or tid, "stage": rec.get("stage"),
            "source": rec.get("source") or "", "created_at": str(rec.get("created_at") or ""),
            "repaired": (tdir / "_attempts").is_dir(),
            # 首检即过（v8.0.208）：状态里没有任何计过数的失败（验收不过 / 深研缺口）。此前按有没有
            # _attempts/ 判断，后来的完善与补节也会留下归档——近 7 天 5 个新候选被算成 0 个首检即过
            "first_pass": not (rec.get("gap_repair_counts") or {}),
            "needs_human": bool(rec.get("needs_human")),
            "passed": bool(v.get("passed")) and not v.get("dir_issues") and arb_ok,
            "failed": failed, "problem": _problem_line(tdir, rec), "papers": papers, "chars": chars,
            "related": rec.get("related") or [],
            # 方案是 v8 原生稿，还是从 v7 项目书映射来的迁移稿（多方向并列，未必对准新问题定位）
            "scheme_native": not deep_research._scheme_is_migration_draft(tdir),
            # 参考文献核实（v8.0.171，--refcheck / 达标后自动）：一致 / 不一致 / 未核实
            "refcheck": refcheck.summary_line(refcheck.read_report(tdir).get("summary") or {}),
            "arbitral": dict(a, fresh=fresh),
            # v9.0.35 质量标尺：物理审读（只记录不拦截）与同批相对排行
            "review": physics_review.summary_line(rec),
            "rank": ranking.rank_cell(rec),
            # v9.0.36 精修：判官留了建议、还没精修过的达标包标「待精修」（只按状态与建议条数估，不逐包复判）
            # v9.0.41：没有两份交付的旧式存量包按设计不进精修（与 polish.status 同一判据）——此前也标成「待精修」，
            # 首夜总览写着「待精修 46 个」，其中 18 个永远不会被精修
            "polish": (polish.cell(rec, todo=bool(a.get("suggestions")) and not rec.get("polish")
                                   and not rec.get("needs_human"))
                       if rec.get("polish") or arbiter.has_delivery(tdir) else "—（存量包）"),
            "polish_status": str((rec.get("polish") or {}).get("status") or ""),
        })
    ready.sort(key=lambda r: (not r["passed"], r["topic_id"]))
    disc = _latest_discovery()
    cfg = daily._config()
    eff = efficiency()
    # 近 N 天的新候选（问题发现注册的）与问题发现的提议 / 注册 / 顺延
    eff["new_candidates"] = sum(
        1 for rec in (data.get("topics") or {}).values()
        if isinstance(rec, dict) and rec.get("source") == "daily-discovery"
        and str(rec.get("created_at") or "") >= eff["since"])
    eff["discovery"] = _discovery_totals(eff["since"][:10])
    weekly_left, daily_left = _quota_views(data)
    return {
        "eff": eff,
        "generated_at": now_utc(),
        "ready": ready,
        "questions": [{"topic_id": t, "title": (state.get_topic(data, t) or {}).get("title") or t}
                      for t in state.list_by_stage(data, "questions")],
        "kickoff": [{"topic_id": t, "title": (state.get_topic(data, t) or {}).get("title") or t,
                     "gaps": (state.get_topic(data, t) or {}).get("check_gaps") or (state.get_topic(data, t) or {}).get("deep_dive_gaps") or []}
                    for t in state.list_by_stage(data, "kickoff")],
        "deferred": [d.get("title") for d in (disc.get("deferred") or []) if d.get("title")],
        # v9.0.27：顺延**队列**实况（留队文件），不是「上一次运行新攒了几条」——12-20 实测两者
        # 相差 5 条（审计记 4、队列 9），一页看清的口径不能只报增量。
        "deferred_queue": _deferred_queue_titles(),
        # v9.0.34：配额余量按实况分报——审计记录里的 quota_left 是「周余量与按日余量取小」，此前
        # 直接标成「本周配额余」，今天注册满就显示 0（2026-12-23 实况：周配额其实还剩 6）。
        "discovery": ({**{k: disc.get(k) for k in ("at", "window", "proposed", "quota_left")},
                       "weekly_left": weekly_left, "daily_left": daily_left,
                       "runs": len(disc.get("runs") or []) or 1} if disc else {}),
        "config": {"discovery_weekly_quota": int(cfg.get("discovery_weekly_quota", 3) or 3),
                   "discovery_daily_quota": int(cfg.get("discovery_daily_quota", 2) or 0),
                   "daily_quota": int(cfg.get("daily_quota") or 1),
                   "auto_repair": bool(cfg.get("auto_repair_enabled", True)),
                   "arbitral_gate": bool(cfg.get("arbitral_gate", True)),
                   "arbitral_limit": gap_repair.arbitral_repair_limit()},
    }


def _yardstick_line(rows: List[Dict[str, Any]]) -> str:
    """质量标尺一行（v9.0.35）：物理审读的覆盖、同批相对排行的进度、精修的去向（v9.0.36）。"""
    # v9.0.40：只有 ✓ / ⚠ / ◐ 开头的格子算审过——「✗ 审读未产出」此前也被算进「已审」
    cells = [str(r.get("review") or "") for r in rows]
    reviewed = [c for c in cells if c[:1] in ("✓", "⚠", "◐")]
    flagged = [c for c in reviewed if c.startswith("⚠")]
    unfinished = [c for c in reviewed if c.startswith("◐")]
    ranked = [r for r in rows if str(r.get("rank") or "—") != "—"]
    kinds = [r.get("polish_status") for r in rows if r.get("polish_status")]
    todo = sum(1 for r in rows if str(r.get("polish") or "").startswith("○"))
    return (f"**质量标尺**　｜　物理审读：已审 {len(reviewed)} / {len(rows)}（其中未写完 {len(unfinished)}），"
            f"需核对 {len(flagged)} 个"
            f"　｜　相对排行：已排 {len(ranked)} / {len(rows)}（`_audit/课题排行.md`）"
            f"　｜　精修：保留 {kinds.count('kept')} / 回滚 {kinds.count('rolled_back')} / "
            f"未改动 {kinds.count('unchanged') + kinds.count('failed')}，待精修 {todo} 个"
            "——判官六维量的是「信息完整、可开工」，这两项量的是物理是否可靠、同批之间的高下；"
            "都是模型意见，不参与晋级")


def _quota_views(data: Dict[str, Any]) -> tuple:
    """(本周配额余量, 今日配额余量)——总览是只读报表，算不出来就都报 0。"""
    try:
        from . import discovery
        return (discovery.quota_left(data, daily_quota=0), discovery.quota_left(data))
    except Exception:  # noqa: BLE001
        return (0, 0)


def _arb_cell(r: Dict[str, Any]) -> str:
    """达标表的「仲裁」格：最新一次 agent 仲裁的等级与缺口条数。"""
    a = r.get("arbitral") or {}
    v, n = a.get("verdict"), int(a.get("gaps") or 0)
    if v == "pass":
        return "✓ pass" if a.get("fresh", True) else "◐ pass（文本已改，待复仲裁）"
    if v in ("weak", "fail"):
        icon = "◐" if v == "weak" else "✗"
        return f"{icon} {v}（{n} 条缺口）" if n else f"{icon} {v}"
    return "—（未仲裁）"


def render(d: Dict[str, Any]) -> str:
    ready = d["ready"]
    ok = [r for r in ready if r["passed"]]
    bad = [r for r in ready if not r["passed"]]
    # 达标表里仲裁非 pass 的排在前面：机械验收过了但判官点名了缺口，是最该先看的；未仲裁的居中
    def _rank(r: Dict[str, Any]) -> int:
        v = (r.get("arbitral") or {}).get("verdict")
        return 0 if v in ("weak", "fail") else (2 if v == "pass" else 1)

    ok.sort(key=lambda r: (_rank(r), r["topic_id"]))
    n_q, n_k, n_d = len(d["questions"]), len(d["kickoff"]), len(d["deferred"])
    # v9.0.27：顺延报队列实况（留队文件），不是上一次运行的增量
    dq = d.get("deferred_queue") or []
    n_dq = len(dq)
    cfg = d["config"]
    total_fix = sum(sum(_STEP_COST_MIN.get(f["code"], 0) for f in r["failed"]) for r in bad)
    grades = [r for r in ready if (r.get("arbitral") or {}).get("verdict")]
    if grades:
        arb_line = "　｜　仲裁：pass {pass} / weak {weak} / fail {fail}　（未仲裁 {none}）".format(
            **{k: sum(1 for r in ready if (r.get("arbitral") or {}).get("verdict") == k) for k in ("pass", "weak", "fail")},
            none=len(ready) - len(grades))
        n_queue = sum(1 for r in ready if (r.get("arbitral") or {}).get("verdict") in ("weak", "fail"))
        if n_queue:
            arb_line += f"　｜　优化队列 {n_queue} 个（仲裁退回待改）"
    else:
        arb_line = ""
    lines = [
        "# 课题启动包总览",
        "",
        f"> 生成于 {d['generated_at']}（UTC）。按**当前**验收规则（A1–A7 + G1–G4 + H1–H2，共十三项）对每个"
        "已产出的包逐个复判，复判是只读的，不改动任何状态。达标 = 十三项全过，且出口仲裁 pass、结论未过期"
        "（v8.0.208：agent 仲裁是出口前的审核，只管仲裁；不过的随意见退回、进入优化队列，由自动优化带意见重研后再送审）；"
        "「仲裁」列是 agent 语义复审的最新等级——"
        "weak / fail 用 `--repair <课题 ID>` 带意见重研，过期的用 `--arbitrate <课题 ID>` 复仲裁。路径相对项目根。",
        "",
        f"**达标可用 {len(ok)} 个**　｜　已产出、不达标 {len(bad)} 个"
        + (f"（做达标合计约 {total_fix} 分钟模型时间）" if total_fix else "")
        + f"　｜　候选待深研 {n_q} 个　｜　深研中 / 待补 {n_k} 个　｜　问题发现顺延队列 {n_dq} 条" + arb_line,
        *([_yardstick_line(ok)] if ok else []),
        "",
        "## 一、达标可用",
        "",
    ]
    if ok:
        lines += ["| # | 课题 | 一句话问题 | 实引论文 | 报告字数 | 方案 | 文献核实 | 仲裁 | 审读 | 排行 | 精修 | 报告 |",
                 "|---|------|-----------|---------:|---------:|------|------|------|------|------|------|------|"]
        for i, r in enumerate(ok, 1):
            rel = f"research_topics/{r['stage']}/{r['topic_id']}/topic-report.md"
            scheme = "v8 原生" if r["scheme_native"] else "v7 迁移稿"
            lines.append(f"| {i} | {_cell(r['title'], 44)}<br>`{r['topic_id']}` | {_cell(r['problem'], 110)} | "
                         f"{r['papers']} | {r['chars']} | {scheme} | {r['refcheck'] or '未核实'} | "
                         f"{_arb_cell(r)} | {r.get('review') or '—'} | {r.get('rank') or '—'} | "
                         f"{r.get('polish') or '—'} | [报告]({rel}) |")
    else:
        lines.append("（暂无）")
    lines += ["", "## 二、已产出、不达标", ""]
    if bad:
        lines += ["| # | 课题 | 未过 | 缺什么 | 做达标需要 |", "|---|------|------|--------|-----------|"]
        for i, r in enumerate(bad, 1):
            codes = ",".join(str(f.get("code")) for f in r["failed"])
            gaps = "；".join(_gap_brief(f) for f in r["failed"])
            lines.append(f"| {i} | {_cell(r['title'], 44)}<br>`{r['topic_id']}` | {codes} | {_cell(gaps, 90)} | {_cell(_fix_action(r['failed']), 60)} |")
        lines += ["", "修复命令：`python3 scripts/topic_pipeline.py --repair <课题 ID>`（修到出口放行为止：机械缺口 → "
                      "定向重研，仲裁退回 → 带意见重研）；全部一次修完：`--repair all`；先看会做什么：加 `--dry-run`。"]
    else:
        lines.append("（暂无）")
    lines += ["", "## 三、在途", ""]
    lines.append(f"- **候选待深研 {n_q} 个**（每天 {cfg['daily_quota']} 个；先续在途的、再开新候选）："
                 + ("；".join(f"{q['title']}（`{q['topic_id']}`）" for q in d["questions"]) or "无"))
    lines.append(f"- **深研中 / 待补缺口 {n_k} 个**："
                 + ("；".join(f"{k['title']}（`{k['topic_id']}`）" for k in d["kickoff"]) or "无"))
    lines.append(f"- **问题发现顺延队列 {n_dq} 条**（合格但配额已满，已留队 `_audit/discovery-deferred.json`："
                 f"下次配额可用时先来后到放行；worker 队列空时还会用补位配额放行）："
                 + ("；".join(dq) or "无")
                 + (f"（上一次运行新攒 {n_d} 条）" if n_d else ""))
    disc = d.get("discovery") or {}
    if disc:
        runs = int(disc.get("runs") or 1)
        lines.append(f"- **最近一次问题发现**：{disc.get('at', '')}（当日第 {runs} 次）｜ 窗口 {disc.get('window', '?')} 篇 → 提议 "
                     f"{disc.get('proposed', '?')} 个 ｜ 本周配额余 {disc.get('weekly_left', '?')}、今日余 {disc.get('daily_left', '?')}")
    lines += ["", "## 四、产出节奏（当前配置）", "",
              f"- 新候选：每周最多 {cfg['discovery_weekly_quota']} 个、每天最多 {cfg.get('discovery_daily_quota', 0)} 个"
              "（`discovery_weekly_quota` / `discovery_daily_quota`）；每个候选触发一次整轮深研",
              f"- 深研：每跑至少 {cfg['daily_quota']} 个，墙时还够就继续取下一个（`daily_quota` 是保底，`daily_fill_budget`）；"
              "单包约 72 分钟模型时间（背景调研约 11 + 问题定位约 7 + 方案分解约 20 + 主报告约 7 + 补充材料约 28；"
              "2026-12 近 7 天实测）",
              f"- 验收不过时自动修复：{'开' if cfg['auto_repair'] else '关'}（`auto_repair_enabled`）",
              f"- 出口前 agent 仲裁门：{'开' if cfg.get('arbitral_gate', True) else '关'}（`arbitral_gate`）；"
              f"不过的随意见退回、进入优化队列；自动流程每个包每次至多 1 轮（带意见重研 → 再送审），"
              f"累计至多 {cfg.get('arbitral_limit', 3)} 次（`arbitral_repair_limit`），仍不过挂 needs_human",
              "", "## 五、近 7 天产出效率", ""]
    eff = d.get("eff") or {}
    if eff:
        since = eff.get("since", "")
        new_ok = [r for r in ready if r["passed"] and r.get("source") == "daily-discovery" and r.get("created_at", "") >= since]
        first_pass = [r for r in new_ok if r.get("first_pass")]
        repaired_all = [r for r in ready if r["passed"] and r.get("repaired")]
        new_total = int(eff.get("new_candidates", 0) or 0)
        lines.append(f"- **新候选**注册 {new_total} 个 → 其中已达标 {len(new_ok)} 个"
                     f"（首检即过 {len(first_pass)} 个，自动修复后达标 {len(new_ok) - len(first_pass)} 个），"
                     f"其余 {max(0, new_total - len(new_ok))} 个在队列 / 深研中 / 不达标")
        lines.append(f"- **存量修复**达标 {len(repaired_all)} 个（经自动修复或 `--repair` 后十三项全过且出口仲裁 pass 的全部启动包）")
        disc = eff.get("discovery") or {}
        proposed = int(disc.get("proposed", 0) or 0)
        registered = int(disc.get("registered", 0) or 0)
        if disc.get("days"):
            rate = f"{round(100 * registered / proposed)}%" if proposed else "—"
            lines.append(f"- **问题发现**运行 {disc['days']} 天：提议 {proposed} 个 → 注册 {registered} 个（通过率 {rate}），"
                         f"拒收 {disc.get('rejected', 0)} 个，顺延 {disc.get('deferred', 0)} 个")
        def _group(tagged: Dict[str, Any], label: str) -> str:
            tg = tagged.get(label) or {}
            if not tg:
                return ""
            parts = [f"{_STEP_LABEL[k]} {tg[k]['n']} 次 {tg[k]['min']:.0f} 分" for k in _STEP_LABEL if tg.get(k)]
            extra = [f"{k or '整个包'} {v['n']} 次 {v['min']:.0f} 分" for k, v in tg.items() if k not in _STEP_LABEL]
            total = sum(v["min"] for v in tg.values())
            return f"{label}：{total:.0f} 分钟（{' ｜ '.join(parts + extra)}）"

        tagged = eff.get("tagged") or {}
        unt = eff.get("untagged") or {"n": 0, "min": 0.0}
        groups = [g for g in (_group(tagged, "深研"), _group(tagged, "修复"), _group(tagged, "完善"),
                            _group(tagged, "精修"), _group(tagged, "物理审读")) if g]
        fail = int(eff.get("agent_fail", 0) or 0)
        lines.append(f"- **模型时间**（agent）：合计 {eff.get('agent_minutes', 0):.0f} 分钟"
                     + (f"——{'；'.join(groups)}" if groups else "")
                     + (f"；未标记用途的 agent 调用 {unt['n']} 次 {unt['min']:.0f} 分（别的批处理，或打标记之前"
                        f"的记录——同一角色会被不同流程使用，账本里分不出来）" if unt["n"] else "")
                     + f"；失败 {fail} 次。文献链等直接 LLM 调用 {eff.get('llm_calls', 0)} 次 {eff.get('llm_minutes', 0):.0f} 分钟")
        lines += ["", "口径：模型时间取自计量账本 `memory/usage/step-usage-*.jsonl`（agent 耗时，不含其内部 token 用量）；"
                      "新候选按注册时间计，首检即过 = 状态里没有任何计过数的失败（验收不过或深研缺口）。"]
    lines += ["", "---", "",
              "由 `python3 scripts/topic_pipeline.py --overview` 生成（零 LLM）；每日深研、问题发现、`--repair` 之后自动刷新。"]
    return "\n".join(lines) + "\n"


def write(dry_run: bool = False, commit: bool = True) -> Dict[str, Any]:
    """生成总览并落盘；非 dry-run 时随快照提交。Returns {path?, text, counts, commit?}"""
    d = collect()
    text = render(d)
    ok = sum(1 for r in d["ready"] if r["passed"])
    res: Dict[str, Any] = {"text": text, "counts": {"ok": ok, "bad": len(d["ready"]) - ok,
                                                      "questions": len(d["questions"]), "kickoff": len(d["kickoff"]),
                                                      "deferred": len(d["deferred"])}}
    if dry_run:
        return res
    path = _audit_dir() / OVERVIEW_NAME
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    res["path"] = str(path)
    if commit:
        res["commit"] = snapshot.commit_topics([], "topics: 刷新启动包总览", extra_paths=[str(path)])
    return res


def path() -> Path:
    return _audit_dir() / OVERVIEW_NAME


def refresh_path() -> Optional[str]:
    """刷新总览但不提交，返回其路径，供调用方放进**同一次**运行的快照提交
    （每日深研 / 问题发现 / --repair 各自只留一个提交，总览随行入库）。失败不影响主流程。"""
    try:
        return str(write(commit=False)["path"])
    except Exception:  # noqa: BLE001
        return None


def _self_check() -> None:
    """自检：纯函数（表格单元格、缺口短话、修复动作、节内容提取）。"""
    assert _cell("a | b\n c") == "a ｜ b c", "竖线转义、空白压平"
    assert _cell("x" * 50, 10).endswith("…") and len(_cell("x" * 50, 10)) == 10, "截断"
    with __import__("tempfile").TemporaryDirectory() as tmp:
        p = Path(tmp) / "topic-report.md"
        p.write_text("## 一、问题一句话陈述\n\n> **能否用螺旋度做确定性写入？**\n\n## 二、背景调研摘要\nxxx\n", encoding="utf-8")
        assert _problem_line(Path(tmp), {}) == "能否用螺旋度做确定性写入？", "一句话问题取报告首行并去掉装饰"
        p.unlink()
        assert _problem_line(Path(tmp), {"problem": "卡片里的问题", "title": "t"}) == "卡片里的问题"
    # v9.0.34：夹具补齐 v8.0.191 起的两项证据（意义节 / 研究对象锁定）——此前缺着，
    # 自检在这一条上一直是失败的，只是没人单独跑过它
    a2 = {"code": "A2", "name": "问题定位清晰", "evidence": {"problem_md": True, "statement": True, "is_question": False,
                                                           "novelty_section": False, "meaning_section": True,
                                                           "object_locked": True}}
    assert _gap_brief(a2) == "陈述不是可判定的问句；缺实质的新颖性对照", _gap_brief(a2)
    assert _fix_action([a2]) == "重做问题定位（约 13 分钟）"
    both = [a2, {"code": "A4"}]
    assert "重做问题定位" in _fix_action(both) and "零 LLM" in _fix_action(both)
    print("✓ topic_pipeline.overview 自检通过")


if __name__ == "__main__":
    _self_check()

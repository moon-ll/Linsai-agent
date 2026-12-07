# -*- coding: utf-8 -*-
"""课题启动包管线（v8）——每日深研调度（--daily，cron lc-topic-daily 入口）。

对队首课题执行：深研（B1→B3）→ 组装（B4）→ 验收自检 → 出口仲裁 → 提交生产数据快照。
自检不过先自动修复再复检（v8.0.167，gap_repair）：内容缺口只重研失败的那一步，引用 / 链接缺口
走零 LLM 修复链；出口仲裁只管仲裁，不过的随意见退回、进入优化队列——本次至多带意见重研 1 轮再送审，
没过的留在队列里下次排最前（v8.0.208，exit_review.fix_until_pass）。同一缺口补满次数或已挂 needs_human 的不修，留给人工节点。
配额默认 1 课题/天，`memory/config/workbench.json` 可调：
    {"daily_quota": 1, "deep_research_enabled": true, "auto_repair_enabled": true,
     "arbitral_gate": true, "arbitral_repair_limit": 3}

队列顺序（v8.0.208）：先续在途的（深研缺口 / 验收缺口 / 被出口仲裁退回 / 待仲裁的 kickoff 包），
再开新候选——把在途的做完才有达标的包；新候选只在 questions/ 里等，不会丢。

末尾的快照提交（topic_pipeline.snapshot）只提交 _topics.json 与本批课题目录，
结果记在返回值的 snapshot_commit；提交失败不影响深研产出，但 CLI 以非 0 退出。
agent 运行出错（API 错误 / 超时）记在返回值的 run_failed，CLI 同样以非 0 退出——
此前这种日子 cron 状态显示 ok，产出却是零（2026-12-01/02 两次深研都死在背景调研）。

用法示例：
    python3 scripts/topic_pipeline.py --daily
    python3 scripts/topic_pipeline.py --daily --dry-run
"""
from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, List, Optional

from common import file_lock, load_json

from . import acceptance, assemble, deep_research, exit_review, snapshot, state
from . import constants as _C
from .constants import DEFAULT_DAILY_QUOTA, PROJECT_ROOT

_CONFIG_PATH = PROJECT_ROOT / "memory" / "config" / "workbench.json"
#: 每日深研的跨进程互斥锁名（见 run_daily）
_RUN_LOCK = "topic-daily"


def _config() -> Dict[str, Any]:
    return load_json(_CONFIG_PATH, default={}) or {}


def _ready_rework_why(tid: str, rec: Dict[str, Any]) -> str:
    """ready 包是否需要返工（零 LLM，只读状态与报告文件）；不需要返回空串。

    v9.0.4：只认「明确的返工信号」——机械缺口、仲裁退回、weak/fail、pass 但文本改过、
    未判待重试。不把「从未仲裁」当信号（那交给 --arbitrate all / --repair all 人工入口）。
    needs_human（含连续未判挂起）与正在深研的一律跳过。
    """
    if rec.get("needs_human"):
        return ""
    if deep_research.deep_dive_in_progress(tid):
        return ""
    if rec.get("check_gaps"):
        return "返工：验收缺口"
    if rec.get("deep_dive_gaps"):
        return "返工：深研缺口 " + ",".join(rec["deep_dive_gaps"])
    if rec.get("arbitral_gaps"):
        return "返工：仲裁退回待修"
    from . import arbiter
    record = arbiter.latest_record(tid)
    if record:
        v = record.get("verdict")
        tdir = state.topic_dir(tid)
        fresh = bool(record.get("digest")) and tdir is not None and \
            record.get("digest") == arbiter._scheme_digest(Path(tdir))
        if v in ("weak", "fail"):
            return f"返工：仲裁 {v}"
        if v == "unjudged":
            return "返工：仲裁未判待重试"
        if v == "pass" and not fresh:
            return "返工：仲裁结论过期（文本改过）"
    return ""


def queue_head(limit: int, ready_limit: int = 0) -> List[Dict[str, Any]]:
    """每日队列（先到先研，needs_human 跳过）。

    v8.0.208：kickoff 在途优先、questions 新候选随后。
    v9.0.4：ready_limit > 0 时在末尾追加 ready 未放行包（返工），用单列配额、
    不占新候选的 limit。缺省 ready_limit=0，历史调用方行为不变。
    """
    data = state.load_state()
    out: List[Dict[str, Any]] = []

    def _take(tid: str, rec: Dict[str, Any], why: str) -> None:
        out.append({"topic_id": tid, "title": rec.get("title", ""),
                    "created_at": rec.get("created_at", ""), "why": why})

    def _with_ready(items: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        if ready_limit > 0:
            n = 0
            for tid in state.list_by_stage(data, "ready"):
                rec = state.get_topic(data, tid) or {}
                why = _ready_rework_why(tid, rec)
                if not why:
                    continue
                items.append({"topic_id": tid, "title": rec.get("title", ""),
                              "created_at": rec.get("created_at", ""), "why": why,
                              "rework": True})
                n += 1
                if n >= ready_limit:
                    break
        return items

    for tid in state.list_by_stage(data, "kickoff"):
        rec = state.get_topic(data, tid) or {}
        if rec.get("needs_human"):
            continue
        arb_pending = (rec.get("arbitral_gaps") or []) or \
            (rec.get("arbitration") or {}).get("verdict") == "unjudged" or \
            (rec.get("last_arbitration_attempt") or {}).get("verdict") == "unjudged"
        if rec.get("deep_dive_gaps"):
            why = "深研缺口 " + ",".join(rec["deep_dive_gaps"])
        elif rec.get("check_gaps"):
            why = "验收缺口"
        elif rec.get("arbitral_gaps"):
            why = "仲裁退回待修"
        elif arb_pending:
            why = "待出口仲裁"
        else:
            continue
        _take(tid, rec, why)
        if len(out) >= limit:
            return _with_ready(out)
    for tid in state.list_by_stage(data, "questions"):
        rec = state.get_topic(data, tid) or {}
        if rec.get("needs_human"):
            continue
        _take(tid, rec, "新候选")
        if len(out) >= limit:
            return _with_ready(out)
    return _with_ready(out)

def run_daily(dry_run: bool = False, runner=None, llm_fn=None, gate: Optional[bool] = None) -> Dict[str, Any]:
    """每日入口：取队首 → 深研 → 组装 → 自检（→ 自动修复 → 复检）→ 出口仲裁
    （→ 退回则入优化队列，本次至多优化 1 轮：带意见重研 → 重组装 → 送审）。

    v8.0.167：跨进程互斥。cron worker 与工作台「运行深研」分属两个进程，同时触发会对同一个
    队首课题各跑一遍深研、互相覆写。真实运行期间持有 topic-daily 锁，拿不到就跳过本次
    （cron 下个 tick 再来）；dry-run 只读，不加锁。

    llm_fn：出口仲裁判官的注入点（测试用）；缺省走 llm_gateway。
    gate：出口仲裁门的显式开关（测试用；缺省按配置与保险丝）。
    """
    if dry_run:
        return _run_daily(dry_run=True, runner=runner, llm_fn=llm_fn, gate=gate)
    try:
        guard = file_lock(_RUN_LOCK, blocking=False)
        guard.__enter__()
    except TimeoutError:
        return {"success": True,
                "skipped": "深研 worker 已在运行（另一进程持有 topic-daily 锁，本次跳过）"}
    try:
        return _run_daily(dry_run=False, runner=runner, llm_fn=llm_fn, gate=gate)
    finally:
        guard.__exit__(None, None, None)


def _repair_view(log: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    """机械修复日志的对外形态（沿用 v8.0.167 的 repair 字段：acted / research / error）。"""
    reps = [r for r in log.get("mechanical") or [] if r]
    if not reps:
        return None
    if len(reps) == 1:
        return {k: v for k, v in reps[0].items() if k != "plan"}
    merged: Dict[str, Any] = {"acted": any(r.get("acted") for r in reps), "research": [], "rounds": len(reps)}
    for r in reps:
        merged["research"].extend(r.get("research") or [])
        if r.get("error"):
            merged["error"] = r["error"]
    return merged


def _agent_error(entry: Dict[str, Any]) -> str:
    """深研运行记录里最近一次出错的说明（没有则空串）。"""
    for e in reversed(entry.get("steps_run") or []):
        if isinstance(e, dict) and e.get("error") and e.get("success") is False:
            return str(e["error"])
    return ""


def _run_daily(dry_run: bool = False, runner=None, cfg: Optional[Dict[str, Any]] = None,
               llm_fn: Optional[Any] = None, gate: Optional[bool] = None) -> Dict[str, Any]:
    cfg = _config() if cfg is None else cfg
    if not cfg.get("deep_research_enabled", True):
        return {"success": True, "skipped": "deep_research_enabled=false（workbench.json）"}
    quota = int(cfg.get("daily_quota") or DEFAULT_DAILY_QUOTA)
    rework_quota = int(cfg.get("ready_rework_quota", _C.DEFAULT_READY_REWORK_QUOTA))
    batch = queue_head(quota, ready_limit=rework_quota)
    if not batch:
        return {"success": True, "skipped": "问题队列为空（等待每日问题发现注册候选）"}

    auto_repair_on = bool(cfg.get("auto_repair_enabled", True))
    results: List[Dict[str, Any]] = []
    run_failed: List[Dict[str, str]] = []
    extra_paths: List[str] = []
    for item in batch:
        tid = item["topic_id"]
        # v9.0.4：每课题写入锁——同课题的 cron worker 与会话外 --repair 互斥，不同课题可并行
        tguard = None
        if not dry_run:
            try:
                tguard = state.topic_lock(tid, blocking=False)
                tguard.__enter__()
            except TimeoutError:
                results.append({"topic_id": tid, "title": item["title"],
                                "skipped": f"课题 {tid} 正被另一进程修复（per-topic 锁忙），本次跳过"})
                continue
        try:
            _process_one(item, tid, dry_run, runner, llm_fn, gate, auto_repair_on,
                         results, run_failed, extra_paths)
        finally:
            if tguard is not None:
                tguard.__exit__(None, None, None)
    out = _run_daily_tail(batch, results, run_failed, extra_paths, quota, dry_run)
    out["rework_quota"] = rework_quota
    return out


def _process_one(item: Dict[str, Any], tid: str, dry_run: bool, runner, llm_fn, gate,
                 auto_repair_on: bool, results: List[Dict[str, Any]],
                 run_failed: List[Dict[str, str]], extra_paths: List[str]) -> None:
    """处理队列中的一个课题（深研 → 组装 → 自检 → 修复 → 仲裁）。从 _run_daily 拆出以便 per-topic 锁包裹。"""
    rec = state.get_topic(state.load_state(), tid) or {}
    # v9.0.4：ready 返工包走完整深研路径（用户裁决「允许重新深研」），不走 carried 捷径
    carried = not item.get("rework") and bool(rec.get("arbitral_gaps")) and \
        not (rec.get("deep_dive_gaps") or rec.get("check_gaps"))
    if carried:
        dive: Dict[str, Any] = {"success": True, "skipped": "仲裁退回待修", "gaps": [], "steps_run": []}
        chk: Any = {"success": True, "returned": True, "verdict": {
            "topic_id": tid, "passed": True, "gaps": [],
            "arbitration": {"verdict": (rec.get("arbitration") or {}).get("verdict"),
                            "gaps": rec.get("arbitral_gaps") or []}}}
    else:
        dive = deep_research.deep_dive(tid, dry_run=dry_run, runner=runner)
        if dive.get("stage_dir_conflict"):
            results.append({"topic_id": tid, "title": item["title"], "deep_dive": dive,
                            "assemble": {"skipped": "阶段目录冲突"},
                            "check": {"skipped": "阶段目录冲突"}})
            return
        assemble.assemble_report(tid, dry_run=dry_run)
        chk = acceptance.check_topic(tid, dry_run=dry_run, count_failures=True, llm_fn=llm_fn, gate=gate) \
            if not dive.get("gaps") else {"skipped": "深研有缺口"}
    # v8.0.167 + v8.0.208：自检不过 → 自动修复 → 复检；机械全过 → 送审（判官只判）；
    # 被退回 → 入优化队列 → 本次至多 1 轮（带意见重研 → 复检 → 送审），没过的留在队列里下次排最前
    chk, log = exit_review.fix_until_pass(tid, chk, dry_run=dry_run, runner=runner, llm_fn=llm_fn, gate=gate,
                                          count_failures=True, enabled=auto_repair_on)
    verdict = (chk.get("verdict", {}) if isinstance(chk, dict) else {}) or {}
    err = _agent_error(dive)
    if dive.get("gaps") and err:
        run_failed.append({"topic_id": tid, "error": err})
    for r in log["arbitral"]:
        if not r.get("ok") and not r.get("nothing") and r.get("error"):
            run_failed.append({"topic_id": tid, "error": f"带意见重研方案：{r['error']}"})
    for r in log["mechanical"]:
        for x in r.get("research") or []:
            if not x.get("ok") and x.get("error"):
                run_failed.append({"topic_id": tid, "error": f"重研 {x.get('step')}：{x['error']}"})
    if verdict.get("exit_passed") and not dry_run and not dive.get("gaps"):
        # v8.0.171：达标的包顺带核实参考文献（arXiv / Crossref，零 LLM，只查不改；失败不影响主流程）
        from . import refcheck
        refcheck.run_after_pass(tid)
    arb_report = str((verdict.get("arbitration") or {}).get("report") or "")
    if arb_report and not dry_run:
        # 出口仲裁的报告随本次快照一起入库（带记忆复审以 _audit/arbiter-*.json 为准）
        p = _C.TOPICS_ROOT / "_audit" / arb_report
        if p.exists() and str(p) not in extra_paths:
            extra_paths.append(str(p))
    results.append({"topic_id": tid, "title": item["title"], "why": item.get("why", ""),
                    "deep_dive": {**{k: v for k, v in dive.items() if k != "steps_run"}, "error": err},
                    "repair": _repair_view(log),
                    "fix": {k: v for k, v in (chk.get("fix") or {}).items() if k != "mechanical"},
                    "check": {**{k: v for k, v in (chk if isinstance(chk, dict) else {"skipped": chk}).items()
                                 if k not in ("verdict", "fix")},
                              "passed": bool(verdict.get("passed")), "gaps": verdict.get("gaps", []),
                              "exit_passed": bool(verdict.get("exit_passed")),
                              "arbitration": verdict.get("arbitration"),
                              "stage_dir_conflict": bool((chk if isinstance(chk, dict) else {}).get("stage_dir_conflict"))}
                    if isinstance(chk, dict) else chk})


def _run_daily_tail(batch: List[Dict[str, Any]], results: List[Dict[str, Any]],
                    run_failed: List[Dict[str, str]], extra_paths: List[str],
                    quota: int, dry_run: bool) -> Dict[str, Any]:
    """汇总 + 快照提交（从 _run_daily 拆出）。"""
    out = {
        "success": True,
        "quota": quota,
        "processed": len(batch),
        "results": results,
        "summary": "；".join(f"{r['topic_id']}: {_one_line(r)}" for r in results),
    }
    if run_failed:
        out["run_failed"] = run_failed
    if not dry_run:
        # v8.0.163：无人值守的产出写完即提交，生产数据不悬在未提交状态
        # （2026-11-23 教训：worker 产出数小时未提交，被一次 git 回退吞掉）
        tids = [item["topic_id"] for item in batch]
        # v8.0.168：刷新启动包总览（一页看清达标 / 不达标 / 在途），随本次快照一起入库
        from . import overview
        out["overview"] = overview.refresh_path()
        out["snapshot_commit"] = snapshot.commit_topics(
            tids, f"topics: 每日深研自动提交 {','.join(tids)}",
            extra_paths=([out["overview"]] if out["overview"] else []) + extra_paths)
    return out


def _auto_repair(tid: str, chk: Any, dry_run: bool, runner, enabled: bool) -> Dict[str, Any]:
    """自检不过时调用缺口自动修复（增益步骤：任何异常都只记录，不打断深研产出）。

    v8.0.208 起每日流程走 exit_review.fix_until_pass（机械修复 + 出口送审 + 优化队列，每个包每次 1 轮）；
    本函数保留给只需要机械修复一次的调用方与自检。
    """
    if not enabled:
        return {}
    if not isinstance(chk, dict) or chk.get("stage_dir_conflict"):
        return {}
    verdict = chk.get("verdict") or {}
    if verdict.get("passed") is not False:
        return {}
    from . import gap_repair
    try:
        rep = gap_repair.auto_repair(tid, dry_run=dry_run, runner=runner)
    except Exception as e:  # noqa: BLE001
        return {"error": f"{type(e).__name__}: {e}"}
    return {k: v for k, v in rep.items() if k != "plan"}


def _one_line(r: Dict[str, Any]) -> str:
    """单课题汇总行（cron 日志用）。"""
    chk = r.get("check") or {}
    if chk.get("stage_dir_conflict") or (r.get("deep_dive") or {}).get("stage_dir_conflict"):
        return "✗ 阶段目录冲突（已挂 needs_human，须人工合并）"
    rep = r.get("repair") or {}
    fix = r.get("fix") or {}
    arb = chk.get("arbitration") or {}
    n_arb = len(fix.get("arbitral") or [])
    if chk.get("returned"):
        if fix.get("exhausted"):
            return f"✗ 出口仲裁 {arb.get('verdict')}：优化队列里带意见重研 {n_arb} 次仍未通过 → 出队，needs_human（等人裁决）"
        done = f"本次带意见重研 {n_arb} 次仍被退回；" if n_arb else ""
        return f"◐ 出口仲裁 {arb.get('verdict')}：退回（{len(arb.get('gaps') or [])} 条意见；{done}留在优化队列）"
    if chk.get("held"):
        return f"◐ 出口仲裁未判（{str(arb.get('reason', ''))[:40]}）：暂不晋级，下次运行重试"
    if chk.get("passed"):
        tag = "✓ 全过"
        if rep.get("acted"):
            tag += "（自检不过 → 自动修复 → 复检）"
        if n_arb:
            tag += f"（仲裁退回 → 带意见重研 {n_arb} 次 → 仲裁 pass）"
        elif arb.get("verdict") == "pass":
            tag += "（出口仲裁 pass）"
        return tag
    dive = r.get("deep_dive") or {}
    if dive.get("gaps"):
        err = dive.get("error") or _agent_error(dive)
        if err:
            return "✗ 深研未产出: " + ",".join(dive["gaps"]) + f"（{err[:60]}）"
    return "◐ 缺口 " + ",".join(chk.get("gaps") or dive.get("gaps", [])) + \
        ("（自检不过 → 自动修复 → 复检）" if rep.get("acted") else "")


def _self_check() -> None:
    """自检：汇总行与修复日志的口径（纯函数）。"""
    assert _one_line({"check": {"passed": True}}) == "✓ 全过", "首检即过不加修复说明"
    line = _one_line({"check": {"passed": True}, "repair": {"acted": True, "research": [{"step": "problem", "ok": True}]}})
    assert line == "✓ 全过（自检不过 → 自动修复 → 复检）", line
    line2 = _one_line({"check": {"passed": False, "gaps": ["新颖性对照不足"]},
                       "repair": {"acted": False, "skipped": "没有可自动修复的缺口"}})
    assert line2.startswith("◐ 缺口 新颖性对照不足") and "自动修复" not in line2, line2
    back = _one_line({"check": {"passed": True, "returned": True, "arbitration": {"verdict": "weak", "gaps": ["a"]}},
                      "fix": {"arbitral": [{"ok": True}]}})
    assert back.startswith("◐ 出口仲裁 weak：退回（1 条意见；本次带意见重研 1 次仍被退回；留在优化队列）"), back
    back0 = _one_line({"check": {"passed": True, "returned": True, "arbitration": {"verdict": "fail", "gaps": ["a", "b"]}},
                      "fix": {"arbitral": []}})
    assert back0 == "◐ 出口仲裁 fail：退回（2 条意见；留在优化队列）", back0
    done = _one_line({"check": {"passed": True, "arbitration": {"verdict": "pass"}}, "fix": {"arbitral": [{"ok": True}]}})
    assert done == "✓ 全过（仲裁退回 → 带意见重研 1 次 → 仲裁 pass）", done
    dead = _one_line({"check": {"passed": False, "gaps": []},
                      "deep_dive": {"gaps": ["background"], "steps_run": [{"step": "background", "success": False, "error": "API 错误特征命中: API call failed"}]}})
    assert dead.startswith("✗ 深研未产出: background"), dead
    assert _auto_repair("x", {"verdict": {"passed": True}}, dry_run=False, runner=None, enabled=True) == {}, "通过的自检不触发修复"
    assert _auto_repair("x", {"verdict": {"passed": False}}, dry_run=False, runner=None, enabled=False) == {}, "开关关闭不修复"
    assert _repair_view({"mechanical": []}) is None
    one = {"acted": True, "plan": {}, "research": [{"step": "scheme", "ok": True}]}
    assert _repair_view({"mechanical": [one]}) == {"acted": True, "research": [{"step": "scheme", "ok": True}]}
    print("✓ topic_pipeline.daily 自检通过")


if __name__ == "__main__":
    _self_check()

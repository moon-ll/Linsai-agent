# -*- coding: utf-8 -*-
"""课题启动包管线（v8）——每日深研调度（--daily，cron lc-topic-daily 入口）。

每个工作日对队首问题候选执行：深研（B1→B3）→ 组装（B4）→ 验收自检 → 提交生产数据快照。
自检不过时先自动修复再复检一次（v8.0.167，gap_repair）：内容缺口（A1/A2/A3）只重研失败的那一步，
引用 / 链接缺口（A4/G2）走零 LLM 修复链；同一缺口补满 GAP_REPAIR_LIMIT 次或已挂 needs_human
的不修，留给人工节点。配额默认 1 课题/天，`memory/config/workbench.json` 可调：
    {"daily_quota": 1, "deep_research_enabled": true, "auto_repair_enabled": true}

末尾的快照提交（topic_pipeline.snapshot）只提交 _topics.json 与本批课题目录，
结果记在返回值的 snapshot_commit；提交失败不影响深研产出，但 CLI 以非 0 退出。

用法示例：
    python3 scripts/topic_pipeline.py --daily
    python3 scripts/topic_pipeline.py --daily --dry-run
"""
from __future__ import annotations

from typing import Any, Dict, List, Optional

from common import file_lock, load_json

from . import acceptance, assemble, deep_research, snapshot, state
from .constants import DEFAULT_DAILY_QUOTA, PROJECT_ROOT

_CONFIG_PATH = PROJECT_ROOT / "memory" / "config" / "workbench.json"
#: 每日深研的跨进程互斥锁名（见 run_daily）
_RUN_LOCK = "topic-daily"


def _config() -> Dict[str, Any]:
    return load_json(_CONFIG_PATH, default={}) or {}


def queue_head(limit: int) -> List[Dict[str, Any]]:
    """问题候选队列（questions 阶段，先到先研，needs_human 跳过）。"""
    data = state.load_state()
    out: List[Dict[str, Any]] = []
    # 1) questions 队列（先到先研）
    for tid in state.list_by_stage(data, "questions"):
        rec = state.get_topic(data, tid) or {}
        if rec.get("needs_human"):
            continue
        out.append({"topic_id": tid, "title": rec.get("title", ""), "created_at": rec.get("created_at", "")})
        if len(out) >= limit:
            return out
    # 2) kickoff 缺口续研（含 v7 迁移课题——check 记录的缺口由深研补齐流程消化）
    for tid in state.list_by_stage(data, "kickoff"):
        rec = state.get_topic(data, tid) or {}
        if rec.get("needs_human"):
            continue
        if not (rec.get("deep_dive_gaps") or rec.get("check_gaps") or []):
            continue
        out.append({"topic_id": tid, "title": rec.get("title", ""), "created_at": rec.get("created_at", "")})
        if len(out) >= limit:
            break
    return out


def run_daily(dry_run: bool = False, runner=None) -> Dict[str, Any]:
    """每日入口：取队首候选 → 深研 → 组装 → 自检（→ 自动修复 → 复检）。

    v8.0.167：跨进程互斥。cron worker 与工作台「运行深研」分属两个进程，同时触发会对同一个
    队首课题各跑一遍深研、互相覆写。真实运行期间持有 topic-daily 锁，拿不到就跳过本次
    （cron 下个 tick 再来）；dry-run 只读，不加锁。
    """
    if dry_run:
        return _run_daily(dry_run=True, runner=runner)
    try:
        guard = file_lock(_RUN_LOCK, blocking=False)
        guard.__enter__()
    except TimeoutError:
        return {"success": True,
                "skipped": "深研 worker 已在运行（另一进程持有 topic-daily 锁，本次跳过）"}
    try:
        return _run_daily(dry_run=False, runner=runner)
    finally:
        guard.__exit__(None, None, None)


def _run_daily(dry_run: bool = False, runner=None, cfg: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    cfg = _config() if cfg is None else cfg
    if not cfg.get("deep_research_enabled", True):
        return {"success": True, "skipped": "deep_research_enabled=false（workbench.json）"}
    quota = int(cfg.get("daily_quota") or DEFAULT_DAILY_QUOTA)
    batch = queue_head(quota)
    if not batch:
        return {"success": True, "skipped": "问题队列为空（等待每日问题发现注册候选）"}

    auto_repair_on = bool(cfg.get("auto_repair_enabled", True))
    results: List[Dict[str, Any]] = []
    for item in batch:
        tid = item["topic_id"]
        dive = deep_research.deep_dive(tid, dry_run=dry_run, runner=runner)
        if dive.get("stage_dir_conflict"):
            # v8.0.161：阶段目录冲突——已挂 needs_human，组装/自检一并跳过
            results.append({"topic_id": tid, "title": item["title"], "deep_dive": dive,
                            "assemble": {"skipped": "阶段目录冲突"},
                            "check": {"skipped": "阶段目录冲突"}})
            continue
        asm = assemble.assemble_report(tid, dry_run=dry_run)
        chk = acceptance.check_topic(tid, dry_run=dry_run) if not dive.get("gaps") else {"skipped": "深研有缺口"}
        # v8.0.167：自检不过 → 自动修复 → 重新组装 → 复检。此前「缺口清单写回」之后没有任何
        # 环节真的去补：三步产物都在就被补齐模式跳过，连查三次后挂 needs_human。
        repair_log = _auto_repair(tid, chk, dry_run=dry_run, runner=runner, enabled=auto_repair_on)
        if repair_log.get("acted"):
            asm = assemble.assemble_report(tid, dry_run=dry_run)
            chk = acceptance.check_topic(tid, dry_run=dry_run)
        verdict = (chk or {}).get("verdict", {}) if isinstance(chk, dict) else {}
        if verdict.get("passed") and not dry_run:
            # v8.0.171：达标的包顺带核实参考文献（arXiv / Crossref，零 LLM，只查不改；失败不影响主流程）
            from . import refcheck
            refcheck.run_after_pass(tid)
        results.append({"topic_id": tid, "title": item["title"],
                        "deep_dive": {k: v for k, v in dive.items() if k != "steps_run"},
                        "assemble": {k: v for k, v in asm.items() if k != "report"},
                        "repair": repair_log or None,
                        # v8.0.161：补 passed/gaps 平铺字段——汇总行原先读 verdict，
                        # 而 verdict 已在此处剥离，「✓ 全过」分支从未可达
                        "check": {**{k: v for k, v in (chk or {}).items() if k != "verdict"},
                                  "passed": bool(verdict.get("passed")), "gaps": verdict.get("gaps", []),
                                  "stage_dir_conflict": bool((chk or {}).get("stage_dir_conflict"))}
                        if isinstance(chk, dict) else chk})
    out = {
        "success": True,
        "quota": quota,
        "processed": len(batch),
        "results": results,
        "summary": "；".join(f"{r['topic_id']}: {_one_line(r)}" for r in results),
    }
    if not dry_run:
        # v8.0.163：无人值守的产出写完即提交，生产数据不悬在未提交状态
        # （2026-11-23 教训：worker 产出数小时未提交，被一次 git 回退吞掉）
        tids = [item["topic_id"] for item in batch]
        # v8.0.168：刷新启动包总览（一页看清达标 / 不达标 / 在途），随本次快照一起入库
        from . import overview
        out["overview"] = overview.refresh_path()
        out["snapshot_commit"] = snapshot.commit_topics(
            tids, f"topics: 每日深研自动提交 {','.join(tids)}",
            extra_paths=[out["overview"]] if out["overview"] else [])
    return out


def _auto_repair(tid: str, chk: Any, dry_run: bool, runner, enabled: bool) -> Dict[str, Any]:
    """自检不过时调用缺口自动修复（增益步骤：任何异常都只记录，不打断深研产出）。"""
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
    fixed = "（自检不过 → 自动修复 → 复检）" if rep.get("acted") else ""
    if chk.get("passed"):
        return "✓ 全过" + fixed
    return "◐ 缺口 " + ",".join(chk.get("gaps") or (r.get("deep_dive") or {}).get("gaps", [])) + fixed


def _self_check() -> None:
    """自检：汇总行与修复日志的口径（纯函数）。"""
    assert _one_line({"check": {"passed": True}}) == "✓ 全过", "首检即过不加修复说明"
    line = _one_line({"check": {"passed": True}, "repair": {"acted": True, "research": [{"step": "problem", "ok": True}]}})
    assert line == "✓ 全过（自检不过 → 自动修复 → 复检）", line
    line2 = _one_line({"check": {"passed": False, "gaps": ["新颖性对照不足"]},
                       "repair": {"acted": False, "skipped": "没有可自动修复的缺口"}})
    assert line2.startswith("◐ 缺口 新颖性对照不足") and "自动修复" not in line2, line2
    assert _auto_repair("x", {"verdict": {"passed": True}}, dry_run=False, runner=None, enabled=True) == {}, "通过的自检不触发修复"
    assert _auto_repair("x", {"verdict": {"passed": False}}, dry_run=False, runner=None, enabled=False) == {}, "开关关闭不修复"
    print("✓ topic_pipeline.daily 自检通过")


if __name__ == "__main__":
    _self_check()

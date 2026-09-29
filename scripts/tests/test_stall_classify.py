#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v7.2.6 test_stall_classify

测试 lifecycle_monitor._classify_stall_kind 与 _check_proposal_stall 在
新分类逻辑（queue_tail / job_stuck / blocked / idle）下的行为。

覆盖场景：
  1. queue_tail：proposal 在 queue 后 1/3、无 failed → 命中 queue_tail_warn
  2. job_stuck：有 failed attempts>=MAX + finished>=24h → 命中 stalled (job_stuck)
  3. blocked：有 failed 但 attempts<MAX → 命中 stalled (blocked)
  4. idle：无 failed 无 pending 但 48h 无新 job → stalled (idle)
  5. 短时间 stalled：hours_since < 48h → 不触发任何告警
  6. queue 位置解析：queue_index / queue_total 正确性
  7. berry-mnps3-rashba 真实回归：原 queue[9] 不再误判 stalled

时间策略：
  使用明确的、远过去的 finished_at（10 天前/5 天前），跨多个周末确保
 净工时 ≥ 48h 阈值。当前是周二，5 天前是周四，跨 1 个完整周末（48h）。
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from datetime import datetime, timezone, timedelta
from typing import Any, Dict, List

import importlib.util
spec = importlib.util.spec_from_file_location(
    "lifecycle_monitor_test",
    Path(__file__).resolve().parent.parent / "lifecycle_monitor.py",
)
lm = importlib.util.module_from_spec(spec)
spec.loader.exec_module(lm)


# 固定时间锚（10 天前、5 天前），跨多周末确保 effective>=48h
_NOW = datetime.now(timezone.utc)
_T_10D_AGO = _NOW - timedelta(days=10)   # done job
_T_5D_AGO = _NOW - timedelta(days=5)    # failed job
_T_2H_AGO = _NOW - timedelta(hours=2)   # 短窗口测试


def _iso_z(dt):
    return dt.isoformat().replace("+00:00", "Z")


def make_jobs(*, n_done=10, n_pending=5, n_failed=0, failed_attempts_max=False,
              failed_finished_at=None, last_done_at=None):
    """构造一组 pipeline_jobs 样本。

    默认：done 10 天前 / failed 5 天前 / pending 无时间戳。
    """
    jobs: List[Dict[str, Any]] = []
    for i in range(n_done):
        jobs.append({
            "job_id": f"job-done-{i}",
            "status": "done",
            "finished_at": _iso_z(last_done_at or _T_10D_AGO),
        })
    for i in range(n_pending):
        jobs.append({
            "job_id": f"job-pending-{i}",
            "status": "pending",
        })
    for i in range(n_failed):
        attempts = 3 if failed_attempts_max else 1
        fin = failed_finished_at if failed_finished_at is not None else _T_5D_AGO
        jobs.append({
            "job_id": f"job-failed-{i}",
            "status": "failed",
            "attempts": attempts,
            "finished_at": _iso_z(fin),
            "last_error": "超时(1500s)" if failed_attempts_max else "API 失败",
        })
    return jobs


def make_proposal(pid, jobs, updated_at=None):
    return {
        "proposal_id": pid,
        "status": "optimizing",
        "updated_at": _iso_z(updated_at or _T_10D_AGO),
        "pipeline_jobs": jobs,
    }


def _run_check(pid, p, jobs, anomalies):
    total = len(jobs)
    done = sum(1 for j in jobs if j.get("status") == "done")
    lm._check_proposal_stall(pid, p, jobs, total, done, anomalies)


def test_queue_tail_low_priority():
    """queue_tail：proposal 在 queue 后 1/3、无 failed → 命中 queue_tail_warn，不发 stalled。"""
    pid = "test-queue-tail-low"
    jobs = make_jobs(n_done=10, n_pending=20, n_failed=0)
    p = make_proposal(pid, jobs)
    anomalies: List[Dict[str, Any]] = []

    _inject_queue_with_n_items(13, pid, pos=11)
    try:
        _run_check(pid, p, jobs, anomalies)
        kinds = [a.get("type") for a in anomalies]
        assert "stalled" not in kinds, f"queue_tail 不应触发 stalled: {kinds}"
        assert "queue_tail_warn" in kinds, f"应触发 queue_tail_warn: {kinds}"
        a = next(a for a in anomalies if a.get("type") == "queue_tail_warn")
        assert a["queue_index"] == 11, f"queue_index 应=11: {a}"
        assert a["queue_total"] == 13, f"queue_total 应=13: {a}"
        print(f"  ✓ queue_tail 触发 queue_tail_warn（queue[11/13]）")
    finally:
        _restore_queue()


def test_job_stuck_subtype():
    """job_stuck：有 failed attempts>=MAX + finished>=24h → stalled (job_stuck)。

    注意：failed_finished_at 设 5 天前确保净工时够大；同时 _classify_stall_kind
    自身的 finished>=24h 判定（job_stuck 标准）也满足。
    """
    pid = "test-job-stuck-subtype"
    jobs = make_jobs(n_done=10, n_pending=5, n_failed=1,
                      failed_attempts_max=True,
                      failed_finished_at=_T_5D_AGO)
    p = make_proposal(pid, jobs)
    anomalies: List[Dict[str, Any]] = []

    _inject_queue_with_n_items(10, pid, pos=0)
    try:
        _run_check(pid, p, jobs, anomalies)
        kinds = [a.get("type") for a in anomalies]
        assert "stalled" in kinds, f"job_stuck 应触发 stalled: {kinds}"
        a = next(a for a in anomalies if a.get("type") == "stalled")
        assert a.get("subtype") == "job_stuck", f"subtype 应=job_stuck: {a}"
        assert a["stall_detail"].get("stuck_job_id") == "job-failed-0", \
            f"stuck_job_id 应=job-failed-0: {a}"
        assert a["stall_detail"]["attempts"] == 3, f"attempts 应=3: {a}"
        print(f"  ✓ job_stuck 触发 stalled subtype=job_stuck")
    finally:
        _restore_queue()


def test_blocked_subtype():
    """blocked：有 failed 但 attempts<MAX → stalled (blocked)。

    注：blocked 判定只看是否有 failed job（不论 attempts 与 finished）。
    """
    pid = "test-blocked-subtype"
    jobs = make_jobs(n_done=10, n_pending=5, n_failed=1,
                      failed_attempts_max=False,
                      failed_finished_at=_T_5D_AGO)
    p = make_proposal(pid, jobs)
    anomalies: List[Dict[str, Any]] = []

    _inject_queue_with_n_items(10, pid, pos=0)
    try:
        _run_check(pid, p, jobs, anomalies)
        kinds = [a.get("type") for a in anomalies]
        assert "stalled" in kinds, f"blocked 应触发 stalled: {kinds}"
        a = next(a for a in anomalies if a.get("type") == "stalled")
        assert a.get("subtype") == "blocked", f"subtype 应=blocked: {a}"
        assert "blocking_jobs" in a["stall_detail"], f"应含 blocking_jobs: {a}"
        print(f"  ✓ blocked 触发 stalled subtype=blocked")
    finally:
        _restore_queue()


def test_idle_subtype():
    """idle：无 failed 无 pending 但 48h 无新 job → stalled (idle)。"""
    pid = "test-idle-subtype"
    jobs = make_jobs(n_done=20, n_pending=0, n_failed=0)
    p = make_proposal(pid, jobs)
    anomalies: List[Dict[str, Any]] = []

    _inject_queue_with_n_items(10, pid, pos=0)
    try:
        _run_check(pid, p, jobs, anomalies)
        kinds = [a.get("type") for a in anomalies]
        assert "stalled" in kinds, f"idle 应触发 stalled: {kinds}"
        a = next(a for a in anomalies if a.get("type") == "stalled")
        assert a.get("subtype") == "idle", f"subtype 应=idle: {a}"
        print(f"  ✓ idle 触发 stalled subtype=idle")
    finally:
        _restore_queue()


def test_short_window_no_alert():
    """短时间窗口（< 48h）不应触发任何告警。"""
    pid = "test-short-window"
    jobs = make_jobs(n_done=10, n_pending=5, n_failed=0, last_done_at=_T_2H_AGO)
    p = make_proposal(pid, jobs, updated_at=_T_2H_AGO)
    anomalies: List[Dict[str, Any]] = []

    _inject_queue_with_n_items(10, pid, pos=0)
    try:
        _run_check(pid, p, jobs, anomalies)
        assert len(anomalies) == 0, f"短窗口不应告警: {anomalies}"
        print(f"  ✓ 短窗口（2h）无告警")
    finally:
        _restore_queue()


def test_queue_position_parser():
    """_get_proposal_queue_position 正确返回 (index, total)。"""
    _inject_queue_with_n_items(8, "test-queue-parser", pos=3)
    try:
        idx, total = lm._get_proposal_queue_position("test-queue-parser")
        assert idx == 3, f"应=3: {idx}"
        assert total == 8, f"应=8: {total}"

        idx, total = lm._get_proposal_queue_position("not-in-queue")
        assert idx == -1, f"不在 queue 应=-1: {idx}"
        assert total == 8, f"queue_total 应=8（即使 proposal 不在）: {total}"
        print(f"  ✓ _get_proposal_queue_position 解析正确")
    finally:
        _restore_queue()


def test_berry_mnps3_real_case():
    """真实回归：berry-mnps3-rashba 状态应归类到 queue_tail 或 blocked。"""
    from pathlib import Path as P
    import json

    pid = "general-berry-mnps3-rashba-20260816"
    lc = json.loads((P(__file__).resolve().parent.parent.parent /
                     "research_proposals" / "_lifecycle.json").read_text())
    p_real = lc["proposals"][pid]
    jobs = p_real["pipeline_jobs"]

    kind, detail = lm._classify_stall_kind(pid, jobs, pending_count=20)
    print(f"  ✓ berry-mnps3-rashba 真实分类: kind={kind}, detail={detail}")
    # r6-writer 是 pending（lc-repair 清了 attempts），所以要么 queue_tail，要么 blocked
    assert kind in ("queue_tail", "blocked"), f"应=queue_tail 或 blocked: {kind}"


_QUEUE_BACKUP = None


def _inject_queue_with_n_items(n, pid, pos):
    """临时把 lifecycle-focus.json 的 queue 改成 n 个 proposal，pid 在 pos。"""
    global _QUEUE_BACKUP
    from pathlib import Path as P
    from common import load_json, save_json

    focus_path = P(__file__).resolve().parent.parent.parent / "memory" / "lifecycle-focus.json"
    if not focus_path.exists():
        return

    focus = load_json(focus_path, default={})
    _QUEUE_BACKUP = dict(focus)
    new_queue = [f"filler-{i}" for i in range(n)]
    if 0 <= pos < n:
        new_queue[pos] = pid
    focus["queue"] = new_queue
    save_json(focus_path, focus)


def _restore_queue():
    global _QUEUE_BACKUP
    if _QUEUE_BACKUP is None:
        return
    from pathlib import Path as P
    from common import save_json
    focus_path = P(__file__).resolve().parent.parent.parent / "memory" / "lifecycle-focus.json"
    save_json(focus_path, _QUEUE_BACKUP)
    _QUEUE_BACKUP = None


def main():
    print("=== v7.2.6: 停滞分类测试 ===\n")
    test_queue_tail_low_priority()
    test_job_stuck_subtype()
    test_blocked_subtype()
    test_idle_subtype()
    test_short_window_no_alert()
    test_queue_position_parser()
    test_berry_mnps3_real_case()
    print("\n✓ 全部测试通过")


if __name__ == "__main__":
    main()
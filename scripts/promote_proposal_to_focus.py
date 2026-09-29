#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v7.2.5: promote_proposal_to_focus

聚焦工具：把指定 proposal 提到 lifecycle-focus queue 的头部，
让下一次 micro_scheduler tick 立即优先处理它。

实战回归：berry-mnps3-rashba r6-rationale-writer 9-25 失败后 queue 第 9 位
（10 个里倒数第二），r6 后续 20 个 pending job 累计 4+ 天未触发。
监控只能告警 stalled，无法干预轮转。

用法：
  python3 scripts/promote_proposal_to_focus.py --dry-run
  python3 scripts/promote_proposal_to_focus.py --proposal <id>
  python3 scripts/promote_proposal_to_focus.py --proposal <id> --reason '优先处理 R6 待补'
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
FOCUS_PATH = PROJECT_ROOT / "memory" / "lifecycle-focus.json"


def cmd_dry_run() -> int:
    if not FOCUS_PATH.exists():
        print(f"✗ lifecycle-focus.json 不存在: {FOCUS_PATH}")
        return 1
    state = json.loads(FOCUS_PATH.read_text(encoding="utf-8"))
    queue = state.get("queue", [])
    last_pid = state.get("last_proposal_id", "")
    last_idx = state.get("last_proposal_index", 0)
    print(f"=== 当前 queue 顺序（{len(queue)} 个）===")
    for i, pid in enumerate(queue):
        marker = "← last" if pid == last_pid else ""
        short = pid.replace("general-", "").replace("-20260726", "").replace("-20260727", "").replace("-20260816", "").replace("-20260822", "").replace("-20260905", "").replace("-20260920", "")
        print(f"  [{i:2d}] {short} {marker}")
    return 0


def cmd_promote(proposal_id: str, reason: str) -> int:
    if not FOCUS_PATH.exists():
        print(f"✗ lifecycle-focus.json 不存在: {FOCUS_PATH}")
        return 1
    state = json.loads(FOCUS_PATH.read_text(encoding="utf-8"))
    queue = state.get("queue", [])
    if proposal_id not in queue:
        print(f"✗ proposal 不在 queue 中: {proposal_id}")
        print(f"   当前 queue: {queue}")
        return 1

    # 移动到 queue 第 0 位
    queue = [proposal_id] + [q for q in queue if q != proposal_id]
    state["queue"] = queue

    # last_proposal_index / last_proposal_id 校准：下一个 tick 会选 queue[0]
    state["last_proposal_index"] = 0  # 让 _rebalance_index 触发刷新
    # v6.8.1 reset_at 之类不动；只调整 queue 顺序

    # 记录 promote 审计
    from common import now_utc  # noqa
    state["promote_history"] = state.get("promote_history", [])
    state["promote_history"].append({
        "proposal_id": proposal_id,
        "reason": reason[:200],
        "at": now_utc(),
        "by": "v7.2.5 promote_proposal_to_focus",
    })
    state["promote_history"] = state["promote_history"][-20:]  # 保留最近 20 条

    # 写回
    from common import save_json  # noqa
    save_json(FOCUS_PATH, state)
    short = proposal_id.replace("general-", "").replace("-20260726", "").replace("-20260727", "").replace("-20260816", "").replace("-20260822", "").replace("-20260905", "").replace("-20260920", "")
    print(f"✓ {short} 已提升到 queue[0]")
    print(f"  新 queue 顺序：")
    for i, pid in enumerate(queue[:5]):
        s = pid.replace("general-", "").replace("-20260726", "").replace("-20260727", "").replace("-20260816", "").replace("-20260822", "").replace("-20260905", "").replace("-20260920", "")
        marker = "← 目标" if pid == proposal_id else ""
        print(f"    [{i:2d}] {s} {marker}")
    print(f"\n下次 micro-scheduler tick（15 分钟内）会聚焦 {short}")
    print(f"本轮 R6 待补 20 个 pending job 会逐步执行")
    return 0


def main():
    parser = argparse.ArgumentParser(description="v7.2.5: 把 proposal 提到 queue 头部优先聚焦")
    sub = parser.add_subparsers(dest="cmd")

    p_dry = sub.add_parser("dry-run", help="只查看当前 queue 顺序")
    p_dry.set_defaults(func=lambda a: cmd_dry_run())

    p_apply = sub.add_parser("apply", help="把 proposal 提升到 queue[0]")
    p_apply.add_argument("--proposal", required=True, help="proposal_id")
    p_apply.add_argument("--reason", default="manual_promote", help="提升原因")
    p_apply.set_defaults(func=lambda a: cmd_promote(a.proposal, a.reason))

    args = parser.parse_args()
    if not hasattr(args, "func"):
        parser.print_help()
        return 1
    return args.func(args) or 0


if __name__ == "__main__":
    sys.exit(main())
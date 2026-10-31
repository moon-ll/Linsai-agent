#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""轮转队列双键的跨模块单一真相源（v7.2.71）。

**为什么是独立模块**：`lifecycle/` 是一个包，导入任意子模块（如
`lifecycle.utils`）都会先执行 `lifecycle/__init__.py`，而后者 `from
.controller import ...` 会连带拉起 `proposal_lifecycle` 全链。人工干预
工具（如 `promote_proposal_to_focus.py`）只需要「读/写轮转名单」这一
件事，不该为此付出全链导入代价，也不该在模块内各自实现双键逻辑
（v7.2.66 双键化后各模块各读各的，正是 BUG-28 的根因）。

**双键语义**（v7.2.66 起 `micro_scheduler._sync_queue` 双键维护）：

- `queue_full` = 完整候补名单（全部 optimizing 课题）
- `queue`      = 前 `MAX_ROTATION_WIP` 个（WIP 硬窗口），其余候补等待
  「成员晋级/归档/冻结后窗口自动下移」的 pull-based 推进

**跨模块消费者必须经 `get_rotation_queue()` / `set_rotation_queue()`**，
不要直接读写 `queue` 键——只读 `queue` 会漏掉窗口外候补（被当成
「不在队列中」），只写 `queue` 会被下一个 tick 的 `_sync_queue`
以 `queue_full` 为准的重建静默还原。

用法：
    from rotation_queue import get_rotation_queue, set_rotation_queue
    order = get_rotation_queue(state)          # 完整名单
    set_rotation_queue(state, [pid] + rest)    # 双键同步改写
"""
from __future__ import annotations

from typing import Any, Dict, List

# 轮转 WIP 硬窗口（v7.2.66 定案 4）。v7.2.71 从 micro_scheduler 上移至此，
# 使跨模块消费者（monitor / promote）可引用同一常量。
MAX_ROTATION_WIP = 3

# 轮转队列双键名
ROTATION_QUEUE_KEY = "queue"
ROTATION_QUEUE_FULL_KEY = "queue_full"


def get_rotation_queue(state: Dict[str, Any]) -> List[str]:
    """取轮转**完整**候补名单。

    优先读 `queue_full`（完整名单）；无该键时回退旧 `queue` 键
    （兼容 v7.2.66 之前的数据形态）。
    """
    full = state.get(ROTATION_QUEUE_FULL_KEY) or []
    if full:
        return list(full)
    return list(state.get(ROTATION_QUEUE_KEY) or [])


def set_rotation_queue(state: Dict[str, Any], order: List[str]) -> None:
    """按给定顺序重写轮转双键（`queue_full` 全量 + `queue` WIP 窗口）。

    人工提升（promote）等需要改写轮转顺序的调用方必须经此函数，
    否则只改一个键会被下一个 tick 的 `_sync_queue` 还原。
    """
    state[ROTATION_QUEUE_FULL_KEY] = list(order)
    state[ROTATION_QUEUE_KEY] = list(order[:MAX_ROTATION_WIP])


def _self_check() -> None:
    """自检：双键读写一致性。"""
    state = {"queue": ["a", "b"], "queue_full": ["a", "b", "c", "d"]}
    assert get_rotation_queue(state) == ["a", "b", "c", "d"], "应读完整名单"
    assert len(state["queue"]) == 2, "读不应改写"

    set_rotation_queue(state, ["c", "a", "b", "d"])
    assert state["queue_full"] == ["c", "a", "b", "d"], "queue_full 应为全量新序"
    assert state["queue"] == ["c", "a", "b"], "queue 应为窗口前 N 个"

    legacy = {"queue": ["x", "y"]}
    assert get_rotation_queue(legacy) == ["x", "y"], "无 queue_full 时回退旧键"

    print("✓ rotation_queue 自检通过")


if __name__ == "__main__":
    _self_check()

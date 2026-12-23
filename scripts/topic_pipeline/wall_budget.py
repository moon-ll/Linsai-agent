# -*- coding: utf-8 -*-
"""课题启动包管线（v8）——墙内时间预算（v9.0.27）。

gateway 的 cron 脚本墙 3600s 固定不可调（v9.0.24 已确认）。v9.0.0 起单包完整链多了主报告
与补充材料两步，实测已经贴着墙走：altermagnetism（2026-12-16 夜跑）全链 3376s ＝ 56.3 分钟
（背景 23.4 + 问题 6.7 + 方案 8.0 + 主报告 6.3 + 补充材料 11.9），02:30:26 起跑、03:26:44 链完成，
组装自检发现 A6 缺口、修复刚起步，03:30:26 被墙杀。被杀后靠 v9.0.25 的「死 pid 残留标记」自愈，
但那是事后补救：finally 清标记被跳过、步级没有在途记录，写了一半的产物会被下一跑当成已完成。

本模块给 worker 一本「还剩多少墙时」的账，让它在墙到来之前自己收尾：
    fits(need_s)    剩下的时间够不够再起一步（不够就干净收尾，交给下一跑）
    clamp(timeout)  把单步超时压到剩余墙时内（宁可自己超时收场，也别被墙杀）
    expired()       预算是否已用尽

时钟取单调时钟，与 gateway / subprocess 的超时同一口径（机器休眠期间都不走——休眠不算 worker
的错；真正卡死的调用由 hermes_runner 的墙钟硬顶兜底）。

用法示例：
    from topic_pipeline.wall_budget import WallBudget
    budget = WallBudget(total_s=3600, safety_s=300)
    if budget.fits(900):
        ...
    python3 -m topic_pipeline.wall_budget     # 自检
"""
from __future__ import annotations

import time
from typing import Callable, Dict, Optional

#: 各深研步骤的典型耗时（秒）——取自计量账本 2026-12-09~16 的中位数（背景 16.6 分、问题 9.9 分、
#: 方案 15.6 分、主报告 8.3 分、补充材料 18.5 分），取整到分钟。只用于「还够不够起这一步」的
#: 判断，不是超时（超时仍按 constants.STEP_TIMEOUTS）。账本里那两次离群值（background 813 分、
#: supplement 258 分，2026-12-14 provider 劣化窗）不计入——那是卡死，不是耗时。
#: v9.0.34：背景 1000 → 1200、方案 900 → 1200——近 7 天实测方案步均值 19.6 分（12 次 235 分），
#: 背景步的文献下限由 8 提到 15、检索量上升；估算偏低会让一步起了又做不完、白白被墙掐断。
STEP_ESTIMATE_S: Dict[str, int] = {
    "background": 1200,
    "problem": 600,
    "scheme": 1200,
    "report": 500,
    "supplement": 1100,
}

#: 一轮修复（定向重研一步 → 重组装 → 复检）的典型耗时——fix_until_pass 起一轮前先问够不够
REPAIR_ROUND_S = 900
#: 少于这个秒数就不再起任何 agent 步骤（起了也做不完，纯浪费）
MIN_VIABLE_S = 300
#: 缺省墙时与收尾余量（组装 + 自检 + 仲裁 + 总览刷新 + 快照提交都落在余量里）
DEFAULT_WALL_S = 3600
DEFAULT_SAFETY_S = 300


class WallBudget:
    """一次 worker 运行的墙内时间账本（total_s=0 表示不设预算，行为与旧版一致）。"""

    def __init__(self, total_s: Optional[float] = None, safety_s: float = DEFAULT_SAFETY_S,
                 clock: Callable[[], float] = time.monotonic,
                 t0: Optional[float] = None) -> None:
        self.total_s = float(total_s or 0.0)
        self.safety_s = float(safety_s or 0.0)
        self._clock = clock
        self._t0 = clock() if t0 is None else float(t0)

    # ------------------------------------------------------------------ 查询
    def elapsed(self) -> float:
        return self._clock() - self._t0

    def remaining(self) -> float:
        """还能用多少秒（已扣收尾余量；不设预算时为无穷大）。"""
        if not self.total_s:
            return float("inf")
        return max(0.0, self.total_s - self.safety_s - self.elapsed())

    def fits(self, need_s: float) -> bool:
        """剩下的时间够不够再做 need_s 秒的事。"""
        if not self.total_s:
            return True
        return self.remaining() >= max(float(need_s or 0.0), 0.0)

    def expired(self) -> bool:
        """预算是否已经用尽（连 0 秒的事都做不了）。"""
        return bool(self.total_s) and self.remaining() <= 0.0

    def clamp(self, timeout_s: Optional[int]) -> Optional[int]:
        """把单步超时压到剩余墙时内（不设预算时原样返回）。"""
        if not self.total_s:
            return timeout_s
        rem = self.remaining()
        if timeout_s is None:
            return max(1, int(rem))
        return max(1, int(min(float(timeout_s), rem)))

    def describe(self) -> str:
        if not self.total_s:
            return "墙内预算：未设"
        return f"墙内预算：已用 {self.elapsed() / 60:.1f} 分，剩 {self.remaining() / 60:.1f} 分" \
               f"（墙 {self.total_s / 60:.0f} 分，收尾余量 {self.safety_s / 60:.0f} 分）"


def _self_check() -> None:
    """自检：账本口径（纯函数，注入时钟）。"""
    now = {"t": 1000.0}
    b = WallBudget(total_s=3600, safety_s=300, clock=lambda: now["t"])
    assert b.remaining() == 3300 and b.fits(3300) and not b.fits(3301) and not b.expired()
    assert b.clamp(1800) == 1800, "够用时不动单步超时"
    now["t"] = 1000.0 + 3000.0
    assert abs(b.remaining() - 300.0) < 1e-6 and b.fits(300) and not b.fits(301)
    assert b.clamp(1800) == 300, "不够用时把单步超时压到剩余墙时"
    now["t"] = 1000.0 + 3400.0
    assert b.remaining() == 0.0 and b.expired() and not b.fits(MIN_VIABLE_S)
    assert b.clamp(1800) == 1, "用尽后仍给 1 秒（调用方据此立刻超时收场，不留 0 秒的子进程）"
    off = WallBudget(total_s=0, clock=lambda: now["t"])
    assert off.remaining() == float("inf") and off.fits(10 ** 9) and not off.expired()
    assert off.clamp(1800) == 1800 and off.clamp(None) is None, "不设预算时行为与旧版一致"
    assert set(STEP_ESTIMATE_S) == {"background", "problem", "scheme", "report", "supplement"}
    print("✓ topic_pipeline.wall_budget 自检通过")


if __name__ == "__main__":
    _self_check()

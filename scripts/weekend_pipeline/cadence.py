# -*- coding: utf-8 -*-
"""输入链节奏（v8.0.165）：周末模式（缺省，历史语义不变）/ 每日模式。

v8 框架下发现端应每天运行（用户裁决 2026-11-26）。此前输入链只在周六、周日触发，
问题收件箱一周只补一次，而每日深研 worker 每个工作日都要消耗候选——v8 上线以来
自动注册的候选为 0，worker 一直「队列为空」。

开关：memory/config/workbench.json 的 `input_daily`。
- false（缺省）：周末模式。工作日不开轮；阶段重置锚点 = 最近过去的周六 00:00；
  深读周配额一次性可用；new 课题配额按「每次运行」计。
- true：每日模式。
  · 窗口：每天 23:59（北京时间）前开；
  · 阶段重置：跨天重置，锚点 = 当天 00:00——每天一个轮次；
  · 深读：把周配额**摊到每天**（周上限不变——50 篇/周是 2026-11-15 的 token
    治理裁决，每日运行不得把它放大）；
  · new 课题配额：按自然周持久计数（此前是每次运行上限 3，每天跑会放大 7 倍，
    而每个候选都会触发一次整轮深研）。

用法示例：
    from weekend_pipeline.cadence import input_daily_enabled, window_closed, stage_anchor
"""
from __future__ import annotations

import json
import math
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, Optional

# 业务时区（北京时间）——与 rounds.BUSINESS_TZ 同口径
BUSINESS_TZ = timezone(timedelta(hours=8))


def _config_path():
    """workbench.json 路径（调用时取 paths.PROJECT_ROOT，隔离环境打桩生效）。"""
    import paths
    return paths.PROJECT_ROOT / "memory" / "config" / "workbench.json"


def _cfg() -> Dict[str, Any]:
    try:
        data = json.loads(_config_path().read_text(encoding="utf-8"))
    except Exception:  # noqa: BLE001 —— 配置缺失/损坏按缺省（周末模式）
        return {}
    return data if isinstance(data, dict) else {}


def input_daily_enabled() -> bool:
    """是否每日输入模式（测试可打桩本函数）。"""
    return bool(_cfg().get("input_daily", False))


def window_closed(now: Optional[datetime] = None) -> bool:
    """输入窗口是否已闭合（不再开新轮）。"""
    if not input_daily_enabled():
        from .rounds import weekend_window_closed
        return weekend_window_closed(now)
    now = (now or datetime.now(BUSINESS_TZ)).astimezone(BUSINESS_TZ)
    return now.hour > 23 or (now.hour == 23 and now.minute >= 59)


def stage_anchor(local_now: datetime) -> datetime:
    """阶段重置锚点（本地时间）：周末模式 = 最近过去的周六 00:00；每日模式 = 当天 00:00。"""
    midnight = local_now.replace(hour=0, minute=0, second=0, microsecond=0)
    if input_daily_enabled():
        return midnight
    return midnight - timedelta(days=(local_now.weekday() - 5) % 7)


def digest_daily_limit(weekly_quota: int) -> Optional[int]:
    """每日模式下每天最多深读篇数（周配额 / 7 向上取整）；周末模式返回 None（不限）。"""
    if not input_daily_enabled():
        return None
    return max(1, math.ceil(int(weekly_quota) / 7))


def _self_check() -> None:
    """自检：周末/每日两种模式的窗口、锚点、日限。"""
    import sys
    import tempfile
    from pathlib import Path
    from unittest import mock

    mon = datetime(2026, 11, 23, 4, 0, tzinfo=timezone.utc)      # 北京时间周一 12:00
    sat = datetime(2026, 11, 28, 4, 0, tzinfo=timezone.utc)      # 北京时间周六 12:00
    late = datetime(2026, 11, 23, 15, 59, 30, tzinfo=timezone.utc)  # 北京时间周一 23:59:30

    with tempfile.TemporaryDirectory() as tmp:
        import paths
        orig = paths.PROJECT_ROOT
        paths.PROJECT_ROOT = Path(tmp)
        try:
            (Path(tmp) / "memory" / "config").mkdir(parents=True)
            cfg = Path(tmp) / "memory" / "config" / "workbench.json"

            cfg.write_text("{}", encoding="utf-8")               # 周末模式
            assert not input_daily_enabled()
            assert window_closed(mon) is True, "周末模式：周一窗口闭合"
            assert window_closed(sat) is False, "周末模式：周六窗口开"
            assert stage_anchor(mon).date().isoformat() == "2026-11-21", "周末模式锚点 = 最近周六"

            cfg.write_text('{"input_daily": true}', encoding="utf-8")   # 每日模式
            assert input_daily_enabled()
            assert window_closed(mon) is False, "每日模式：周一窗口开"
            assert window_closed(late) is True, "每日模式：23:59 后闭合"
            assert stage_anchor(mon).date().isoformat() == "2026-11-23", "每日模式锚点 = 当天"
            assert digest_daily_limit(50) == 8, "每日模式：50/7 向上取整 = 8"

            cfg.write_text("{not json", encoding="utf-8")       # 配置损坏 → 缺省
            assert input_daily_enabled() is False, "配置损坏须退回周末模式"
        finally:
            paths.PROJECT_ROOT = orig
    with mock.patch.object(sys.modules[__name__], "input_daily_enabled", return_value=False):
        assert digest_daily_limit(50) is None, "周末模式不限每日篇数"
    print("✓ weekend_pipeline.cadence 自检通过")


if __name__ == "__main__":
    _self_check()

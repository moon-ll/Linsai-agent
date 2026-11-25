# -*- coding: utf-8 -*-
"""课题启动包管线（v8）——流转后的工作台衔接（v8.0.164）。

课题管线不得导入会话/记忆/任务等核心模块（AGENTS.md「模块分类与导入边界」），
所以启动/归档之后的工作台衔接经子进程调用核心层脚本 scripts/topic_handoff.py：
- 启动后：建「课题推进」任务（幂等），任务描述带启动包路径；
- 归档后：核心文件回流知识库 raw 层 + 项目索引 + 知识库页面（门面），并关闭推进任务。

用法示例：
    from topic_pipeline import handoff
    res = handoff.notify("activated", "general-xxx-20261125")
"""
from __future__ import annotations

import json
import subprocess
from pathlib import Path
from typing import Any, Dict, Optional

from . import constants as _C

# 路径从本文件位置推导、调用时才取——不绑定 constants.PROJECT_ROOT：测试套件会临时
# 改写那个常量做隔离，导入期绑定会把被改写（且随后被清理）的路径固化进来。
_REPO_ROOT = Path(__file__).resolve().parent.parent.parent
PRODUCTION_TOPICS_ROOT = _REPO_ROOT / "research_topics"
HANDOFF_SCRIPT = _REPO_ROOT / "scripts" / "topic_handoff.py"
_EVENTS = ("activated", "archived")
_TIMEOUT_S = 180   # 归档回流要写知识库页面与图谱，给足余量


def notify(event: str, topic_id: str, script: Path = None,
           topics_root: Optional[Path] = None) -> Dict[str, Any]:
    """通知工作台衔接脚本（失败只返回结果，不抛异常——流转本身已经完成）。

    非生产数据域（测试的临时目录）直接跳过：衔接脚本按项目根定位任务库与知识库，
    在临时数据域上运行会写到生产的 tasks/ 与 knowledge/。

    Args:
        script / topics_root: 可注入（测试用）；默认为生产脚本与生产数据域
    """
    if event not in _EVENTS:
        return {"ok": False, "error": f"未知衔接事件: {event}"}
    root = Path(topics_root) if topics_root is not None else Path(_C.TOPICS_ROOT)
    if root.resolve() != PRODUCTION_TOPICS_ROOT.resolve():
        return {"ok": True, "skipped": "非生产数据域，跳过工作台衔接"}
    script = Path(script) if script is not None else HANDOFF_SCRIPT
    try:
        proc = subprocess.run([str(_python()), str(script), f"--{event}", topic_id],
                              capture_output=True, text=True, timeout=_TIMEOUT_S,
                              cwd=str(script.resolve().parent.parent) if script.exists() else None)
    except (subprocess.TimeoutExpired, OSError) as e:  # noqa: BLE001
        return {"ok": False, "error": f"{type(e).__name__}: {e}"[:300]}
    last = (proc.stdout.strip().splitlines() or [""])[-1]
    try:
        res = json.loads(last)
    except ValueError:
        res = {"ok": False, "error": (proc.stderr or proc.stdout).strip()[-300:] or f"退出码 {proc.returncode}"}
    if not isinstance(res, dict):
        res = {"ok": False, "error": f"衔接脚本返回了非对象结果: {last[:200]}"}
    return res


def _python() -> str:
    import sys
    return sys.executable

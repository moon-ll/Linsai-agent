# -*- coding: utf-8 -*-
"""课题启动包管线（v8）——cron 安装（hermes gateway no-agent 脚本 job）。

v8 深研链四个定时任务（docs/WORKBENCH-ARCHITECTURE.md §6.3）：
    lc-topic-input        50 8 * * *     每日输入链（发现端：文献消化→聚类→课题匹配→注册候选）
    lc-topic-discover     5 7 * * *      每日问题发现（v8.0.166：LLM 从近两周新文献里找未覆盖方向并注册候选；
                                          v9.0.22 由 09:05 错峰至 07:05——原先与 09:30 深研 worker 挤同一
                                          限流窗口，12-05 09:05 全 provider 429 两次空跑；07:05 在 06:23
                                          检索入池完成之后、08:28 候选判定之前的空档）
    lc-topic-daily-night  30 2 * * *     凌晨深研 worker（v9.0.24：同一入口 --daily；02:30 在
                                          00:23 简报与 00:40/01:10 KB 治理之后、06:23 简报之前，
                                          限流最少的空闲窗口干最重的活；回滚：cron pause 即回滚）
    lc-topic-daily        30 9 * * *     每日深研 worker（09:30 消费 07:05/08:50 注册的候选；队列空则直接退出）
    lc-topic-daily-pm     30 15 * * *    下午深研 worker（v9.0.21：同一入口 --daily，队列空秒退、
                                          限流失败回队尾；回滚：hermes --profile linsai cron delete <id>）
    lc-workbench-monitor  0 */6 * * *    工作台轻量健康检查

v9.0.24 任务分散（用户指示 2026-12-09「任务分散，充分利用凌晨时段等空闲时间」）：
每日深研从两跑（09:30/15:30）变三跑（02:30/09:30/15:30）。每次运行各取 daily_quota 个
队列项（在途优先，队列空秒退零成本）——「每天 1 课题」没有按日累计闸门，实际能力 =
运行次数 × daily_quota，本次如实把能力从 ~2 课题/天升到 ~3 课题/天（积压期约 3–4 天消化完，
之后受 discovery_weekly_quota=5/周 约束自然回落）。回滚：cron pause lc-topic-daily-night。
同时 KB 治理挪进凌晨（lc-kb-sync 12:40→00:40、lc-kb-distill 12:50→01:10，经 hermes cron edit
改期，不经本文件——两 job 是 gateway 侧 v7 遗留定义）。

v9.0.21 关于 15:30 的取舍（须如实告知用户）：v8.0.189（2026-11-28）曾裁决 13:00–18:00 留空，
当时把午后 job 挪走是「避免与上午产线抢 Token 额度」；本 job 队列驱动、限流失败即回队尾
（不再弃整天重试），成本可控；若要恢复午后空闲，pause 或改期即可（监控期望表同步后不会误报）。

幂等：同名 job 先删后建（与 lifecycle/framework 的 _cron_create_idempotent 语义一致）。

v8.0.172：深研 worker 由「工作日」改为每天——问题发现每天都跑（含周末），周末注册的候选原先要等到
周一才处理；worker 队列空时直接退出，所以周末跑不增加开销，只是让周末发现的候选当天就能深研。

v8.0.165（用户裁决 2026-11-26：输入端应每天运行）：发现端由「周末输入链」改为每日输入链。
安装时清理 v6/v7 遗留的 lc-weekend-input* 共 10 个周末 job（同一入口周末各触发 5 次，
保留会与每日 job 叠加、把周配额在周末提前耗尽）。清理前的 job 定义写入
memory/v8-input-daily-cron-migration.json 供回滚。

用法示例：
    python3 scripts/topic_pipeline.py --setup-cron
"""
from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List

from .constants import PROJECT_ROOT

HERMES_PROFILE_SCRIPTS = Path.home() / ".hermes" / "profiles" / "linsai" / "scripts"

#: v6/v7 遗留的周末输入链 job 名前缀——v8.0.165 起由 lc-topic-input 取代，安装时清理
LEGACY_WEEKEND_INPUT_PREFIX = "lc-weekend-input"
#: 周末输入链 job 定义备份（回滚依据）
LEGACY_CRON_AUDIT_PATH = PROJECT_ROOT / "memory" / "v8-input-daily-cron-migration.json"

# (job 名, cron 表达式, wrapper 文件名, 说明)
V8_CRON_JOBS = [
    ("lc-topic-input", "50 8 * * *", "lc_topic_input.sh",
     "每日输入链：文献消化 → 聚类 → 课题匹配 → 组合新想法 → 注册问题候选（发现端）"),
    ("lc-topic-discover", "5 7 * * *", "lc_topic_discover.sh",
     "每日问题发现：LLM 从近两周新文献里找出未覆盖方向，注册候选问题（周配额见 workbench.json；"
     "v9.0.22 错峰 09:05→07:05，避开 09:30 深研 worker 的限流窗口）"),
    ("lc-topic-daily-night", "30 2 * * *", "lc_topic_daily_night.sh",
     "凌晨深研 worker（v9.0.24）：与 09:30/15:30 同一入口，复用 topic-daily 锁与公平队首；"
     "02:30 限流最少，队列空则直接退出"),
    ("lc-topic-daily", "30 9 * * *", "lc_topic_daily.sh",
     "每日深研 worker：取队首问题候选 → 单遍深研 → 组装 → 验收自检"),
    ("lc-topic-daily-pm", "30 15 * * *", "lc_topic_daily_pm.sh",
     "下午深研 worker（v9.0.21）：与上午同一入口，复用 topic-daily 锁与公平队首；队列空则直接退出"),
    ("lc-workbench-monitor", "0 */6 * * *", "lc_workbench_monitor.sh",
     "工作台轻量健康检查：cron 对账 + topics 健康 + KB 告警"),
]

_WRAPPER_TEMPLATE = """#!/bin/bash
# {comment}
cd {project_root} || exit 1
{command} >> logs/{logfile} 2>&1
"""


def _write_wrapper(filename: str, command: str, comment: str) -> Path:
    """写 wrapper 脚本；内容没变则不写，要写则原子替换。

    幂等安装可能发生在另一个 job 正被执行的时候（2026-11-27：08:51 安装时 08:50 的
    输入链正在跑）。此前无条件「先清空再写」——内容虽相同，但有一个空文件窗口，
    正在读这个脚本的 bash 可能读到截断的内容。现在：内容一致直接返回；确有变化时
    写临时文件再 rename（正在运行的进程继续用旧 inode，不受影响）。
    """
    HERMES_PROFILE_SCRIPTS.mkdir(parents=True, exist_ok=True)
    path = HERMES_PROFILE_SCRIPTS / filename
    content = _WRAPPER_TEMPLATE.format(
        comment=comment, project_root=PROJECT_ROOT,
        command=command, logfile=filename.replace(".sh", ".log"))
    try:
        if path.read_text(encoding="utf-8") == content:
            return path
    except OSError:
        pass
    tmp = path.with_name(f".{filename}.tmp")
    tmp.write_text(content, encoding="utf-8")
    tmp.chmod(0o755)
    tmp.replace(path)
    return path


def setup_cron() -> Dict[str, Any]:
    """安装 v8 深研链 cron（幂等，同名先删后建）。"""
    try:
        import hermes_bridge as hb
    except Exception as e:  # noqa: BLE001
        return {"success": False, "error": f"hermes_bridge 不可用: {e}"}

    jobs: List[Dict[str, Any]] = []
    removed_legacy: List[Dict[str, Any]] = []
    for name, schedule, wrapper, comment in V8_CRON_JOBS:
        command = {
            "lc-topic-input": "python3 scripts/weekend_orchestrator.py --input",
            "lc-topic-discover": "python3 scripts/topic_pipeline.py --discover",
            "lc-topic-daily-night": "python3 scripts/topic_pipeline.py --daily",
            "lc-topic-daily": "python3 scripts/topic_pipeline.py --daily",
            "lc-topic-daily-pm": "python3 scripts/topic_pipeline.py --daily",
        }.get(name, "python3 scripts/workbench_monitor.py")
        _write_wrapper(wrapper, command, comment)
        existing = {j.get("name"): j.get("id") for j in hb.cron_list_profile("linsai")}
        if existing.get(name):
            hb.cron_delete(existing[name])
        res = hb.cron_create_no_agent(
            script_name=wrapper, name=name, schedule=schedule,
            workdir=str(PROJECT_ROOT),
        )
        jobs.append({"name": name, "schedule": schedule, "wrapper": wrapper,
                     "success": res.get("success", False), "message": res.get("message", "")})
    removed_legacy = _remove_legacy_weekend_input(hb)
    return {"success": all(j["success"] for j in jobs), "jobs": jobs,
            "removed_legacy": removed_legacy}


def _remove_legacy_weekend_input(hb) -> List[Dict[str, Any]]:
    """清理 v6/v7 遗留的 lc-weekend-input* job；先备份定义再删（幂等：没有就什么都不做）。"""
    legacy = [j for j in hb.cron_list_profile("linsai")
              if str(j.get("name", "")).startswith(LEGACY_WEEKEND_INPUT_PREFIX)]
    if not legacy:
        return []
    audit: Dict[str, Any] = {"at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                             "why": "v8.0.165：发现端由周末输入链改为每日输入链（lc-topic-input）",
                             "rollback": "按 removed 里的定义用 hermes --profile linsai cron add 逐个重建，"
                                         "wrapper 脚本 ~/.hermes/profiles/linsai/scripts/lc_weekend_input.sh 未删",
                             "removed": legacy}
    try:
        LEGACY_CRON_AUDIT_PATH.parent.mkdir(parents=True, exist_ok=True)
        LEGACY_CRON_AUDIT_PATH.write_text(
            json.dumps(audit, ensure_ascii=False, indent=2, default=str) + "\n", encoding="utf-8")
    except OSError:
        pass
    removed = []
    for j in legacy:
        res = hb.cron_delete(j.get("id"))
        removed.append({"name": j.get("name"), "schedule": j.get("schedule"),
                        "success": res.get("success", False)})
    return removed


def teardown_cron() -> Dict[str, Any]:
    """移除 v8 深研链 cron（回滚用）。"""
    try:
        import hermes_bridge as hb
    except Exception as e:  # noqa: BLE001
        return {"success": False, "error": str(e)}
    removed: List[str] = []
    for name, _, _, _ in V8_CRON_JOBS:
        for j in hb.cron_list_profile("linsai"):
            if j.get("name") == name:
                res = hb.cron_delete(j.get("id"))
                if res.get("success"):
                    removed.append(name)
    return {"success": True, "removed": removed}

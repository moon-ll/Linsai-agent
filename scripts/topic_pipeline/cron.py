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

v9.0.35 在上表基础上新增（用户裁决 2026-12-23「提产提质的建议全部直接上」）——每日深研 3 跑 → 6 跑，
问题发现一天两次；现行清单以 V8_CRON_JOBS 为准：
    lc-topic-discover-pm   40 20 * * *    问题发现晚间一跑（读得到当天 08:50 输入链新消化的文献）
    lc-topic-daily-dawn    0 6 * * *      深研 worker（06:00–07:00，07:05 问题发现之前）
    lc-topic-daily-noon    0 13 * * *     深研 worker（13:00–14:00）
    lc-topic-daily-evening 0 21 * * *     深研 worker（21:00–22:00，22:30 备份之前）
worker 已被墙时卡满（最近 6 跑忙时 77–94%），每跑 55 分钟可用墙时。回滚：
`hermes --profile linsai cron pause lc-topic-daily-dawn`（其余同理）。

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
from typing import Any, Dict, List, Tuple

from .constants import PROJECT_ROOT

HERMES_PROFILE_SCRIPTS = Path.home() / ".hermes" / "profiles" / "linsai" / "scripts"

#: v6/v7 遗留的周末输入链 job 名前缀——v8.0.165 起由 lc-topic-input 取代，安装时清理
LEGACY_WEEKEND_INPUT_PREFIX = "lc-weekend-input"
#: 周末输入链 job 定义备份（回滚依据）
LEGACY_CRON_AUDIT_PATH = PROJECT_ROOT / "memory" / "v8-input-daily-cron-migration.json"

#: 每日深研 worker 的 a 路时刻（一天之内先后）：(job 名, cron 表达式, wrapper 文件名, 说明)。
#: 每跑占满 60 分钟的 cron 墙，所以相邻两跑的起点至少隔 60 分钟（test_flow_unblocked 守这条）。
DAILY_WORKER_SLOTS = [
    ("lc-topic-daily-night", "30 2 * * *", "lc_topic_daily_night.sh",
     "凌晨深研 worker（v9.0.24）：与 09:30/15:30 同一入口，复用公平队首；02:30 限流最少，队列空则直接退出"),
    # v9.0.35（用户裁决 2026-12-23「建议全部直接上」）：每日深研 3 跑 → 6 跑。最近 6 跑忙时 77–94%，
    # 墙时已是瓶颈；每跑 55 分钟可用墙时，约 +0.75 包 / 跑。回滚：hermes --profile linsai cron pause <name>。
    #   dawn 06:00–07:00：01:10 的 KB 蒸馏收尾之后、07:05 问题发现之前
    #   noon 13:00–14:00：午间空档（v8.0.189「13:00–18:00 留空」的裁决同 v9.0.21 一并被本次裁决覆盖）
    #   evening 21:00–22:00：20:40 问题发现之后、22:30 备份之前
    ("lc-topic-daily-dawn", "0 6 * * *", "lc_topic_daily_dawn.sh",
     "清晨深研 worker（v9.0.35）：同一入口 --daily，队列空则直接退出"),
    ("lc-topic-daily", "30 9 * * *", "lc_topic_daily.sh",
     "每日深研 worker：取队首问题候选 → 单遍深研 → 组装 → 验收自检"),
    ("lc-topic-daily-noon", "0 13 * * *", "lc_topic_daily_noon.sh",
     "午间深研 worker（v9.0.35）：同一入口 --daily，队列空则直接退出"),
    ("lc-topic-daily-pm", "30 15 * * *", "lc_topic_daily_pm.sh",
     "下午深研 worker（v9.0.21）：与上午同一入口，复用公平队首；队列空则直接退出"),
    ("lc-topic-daily-evening", "0 21 * * *", "lc_topic_daily_evening.sh",
     "晚间深研 worker（v9.0.35）：同一入口 --daily，队列空则直接退出"),
]

#: b 路相对 a 路错后的分钟数（v9.0.35）。错开几分钟让 a 路先把队首课题的每课题锁拿到手，
#: b 路排到时看见锁忙就跳过、直接取下一个——两路一上来不会抢同一个课题。
B_LANE_DELAY_MIN = 5


def _shift(schedule: str, minutes: int) -> str:
    """「分 时 * * *」往后挪 minutes 分钟（worker 的时刻都是整点 / 半点，不跨小时）。"""
    minute, hour, *rest = schedule.split()
    total = int(hour) * 60 + int(minute) + minutes
    return f"{total % 60} {total // 60 % 24} {' '.join(rest)}"


def _worker_jobs() -> List[Tuple[str, str, str, str]]:
    """a 路六个时刻 + 各自错后 5 分钟的 b 路（v9.0.35）。

    b 路抢第二个并发槽位（workbench.json 的 daily_workers）；槽位数是 1 时它进来即退，零成本。
    """
    out: List[Tuple[str, str, str, str]] = []
    for name, schedule, wrapper, comment in DAILY_WORKER_SLOTS:
        out.append((name, schedule, wrapper, comment))
        out.append((f"{name}-b", _shift(schedule, B_LANE_DELAY_MIN), wrapper.replace(".sh", "_b.sh"),
                    f"{comment}；b 路（v9.0.35）：抢第二个并发槽位，槽位数为 1 时进来即退"))
    return out


# (job 名, cron 表达式, wrapper 文件名, 说明)
V8_CRON_JOBS = [
    ("lc-topic-input", "50 8 * * *", "lc_topic_input.sh",
     "每日输入链：文献消化 → 聚类 → 课题匹配 → 组合新想法 → 注册问题候选（发现端）"),
    ("lc-topic-discover", "5 7 * * *", "lc_topic_discover.sh",
     "每日问题发现：LLM 从近两周新文献里找出未覆盖方向，注册候选问题（周配额见 workbench.json；"
     "v9.0.22 错峰 09:05→07:05，避开 09:30 深研 worker 的限流窗口）"),
    # v9.0.35：问题发现一天两次。早跑读的是截至昨天的深读摘要，晚跑读得到当天 08:50 输入链新消化的文献；
    # 20:40 在 20:00 汇总 / 20:23 经典文献之后、21:00 晚间 worker 之前——注册出的候选当夜就能开工。
    # 审计与早跑同日合并（v9.0.34），两次运行不会互相覆盖。
    ("lc-topic-discover-pm", "40 20 * * *", "lc_topic_discover_pm.sh",
     "问题发现晚间一跑（v9.0.35）：与 07:05 同一入口 --discover；读得到当天新消化的文献"),
    # v9.0.35：质量标尺——相对排行。周一、周四 08:20（07:05 问题发现之后、08:50 输入链之前）；
    # 没有未排队的达标包时直接退出，零成本。
    ("lc-topic-rank", "20 8 * * 1,4", "lc_topic_rank.sh",
     "课题相对排行（v9.0.35，质量标尺）：还没排过队的达标包分批做相对比较；不参与晋级"),
    *_worker_jobs(),
    ("lc-workbench-monitor", "0 */6 * * *", "lc_workbench_monitor.sh",
     "工作台轻量健康检查：cron 对账 + topics 健康 + KB 告警"),
]

#: 每日深研 worker 的全部 job 名（a 路与 b 路交错，按一天内的先后）
DAILY_WORKER_JOBS = tuple(name for name, *_ in _worker_jobs())

#: 各 job 名 → wrapper 里执行的命令
JOB_COMMANDS = {
    "lc-topic-input": "python3 scripts/weekend_orchestrator.py --input",
    "lc-topic-discover": "python3 scripts/topic_pipeline.py --discover",
    "lc-topic-discover-pm": "python3 scripts/topic_pipeline.py --discover",
    "lc-topic-rank": "python3 scripts/topic_pipeline.py --rank",
    **{name: "python3 scripts/topic_pipeline.py --daily" for name in DAILY_WORKER_JOBS},
}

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
        command = JOB_COMMANDS.get(name, "python3 scripts/workbench_monitor.py")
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

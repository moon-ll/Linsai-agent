#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""test_input_daily_cadence.py — 输入链每日模式回归测试（v8.0.165）

背景（用户裁决 2026-11-26）：v8 框架下发现端应每天运行。此前输入链只在周六、周日
触发（10 个 lc-weekend-input* job），问题收件箱一周只补一次；v8 上线以来自动注册的
候选为 0，每日深研 worker 一直「队列为空」。

本套件覆盖每日模式（workbench.json 的 input_daily=true）的四个分流点，并确认
周末模式（缺省）的既有语义不变：
    1. 节奏开关：窗口 / 阶段重置锚点 / 每日深读上限
    2. 深读：周配额摊到每天（周总量 50 不变）
    3. new 课题配额：每日模式按自然周持久计数（周末模式仍是每次运行上限）
    4. 阶段重置：工作日也重置（跨天），当天已完成的 job 不重置
    5. cron：安装 lc-topic-input（每天）并清理 10 个周末 job（先备份定义）；监控对账
    6. v8 注册成功后簇标 linked（此前缺 success 字段，簇会被重复路由）

零 LLM / 零 hermes / 隔离临时目录，不触碰生产 cron 与状态。
"""

import importlib
import json
import shutil
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

from test_runner import TestSuite, create_isolated_env, patch_module_root, REAL_ROOT

TZ8 = timezone(timedelta(hours=8))
_REAL_DATETIME = datetime


class InputDailyCadenceTests(TestSuite):
    def __init__(self):
        super().__init__("输入链每日模式回归（v8.0.165）")
        self.tmp_root = None
        self.cadence = None

    # ------------------------------------------------------------------
    # 隔离环境
    # ------------------------------------------------------------------

    def setup(self):
        self.tmp_root = create_isolated_env()
        for stage in ["drafts", "optimizing", "pending_review", "archived"]:
            (self.tmp_root / "research_proposals" / stage).mkdir(parents=True, exist_ok=True)
        for mod_name in list(sys.modules.keys()):
            if mod_name.startswith(("weekend_pipeline", "proposal_lifecycle", "topic_pipeline")):
                del sys.modules[mod_name]

        import paths
        self._orig_project_root = paths.PROJECT_ROOT
        paths.PROJECT_ROOT = self.tmp_root

        import weekend_pipeline
        patch_module_root("weekend_pipeline", self.tmp_root)
        patch_module_root("proposal_lifecycle", self.tmp_root)
        patch_module_root("topic_pipeline", self.tmp_root)
        self.cadence = importlib.import_module("weekend_pipeline.cadence")

    def teardown(self):
        if self.tmp_root and self.tmp_root.exists():
            shutil.rmtree(self.tmp_root, ignore_errors=True)
        if hasattr(self, "_orig_project_root"):
            import paths
            paths.PROJECT_ROOT = self._orig_project_root

    def _daily(self, enabled: bool):
        """打桩节奏开关（不读写任何配置文件）。"""
        return mock.patch.object(self.cadence, "input_daily_enabled", return_value=enabled)

    # ------------------------------------------------------------------
    # 用例
    # ------------------------------------------------------------------

    def _test_cadence_switches(self):
        """窗口 / 锚点 / 每日深读上限在两种模式下的取值。"""
        mon = datetime(2026, 11, 23, 4, 0, 0, tzinfo=timezone.utc)        # 北京时间周一 12:00
        sat = datetime(2026, 11, 28, 4, 0, 0, tzinfo=timezone.utc)        # 北京时间周六 12:00
        late = datetime(2026, 11, 23, 15, 59, 30, tzinfo=timezone.utc)    # 北京时间周一 23:59:30
        from weekend_pipeline import rounds

        with self._daily(False):
            self.assert_true(rounds.input_window_closed(mon), "周末模式：周一窗口闭合（语义不变）")
            self.assert_eq(rounds.input_window_closed(sat), False, "周末模式：周六窗口开")
            self.assert_eq(self.cadence.stage_anchor(mon).date().isoformat(), "2026-11-21",
                           "周末模式锚点 = 最近过去的周六")
            self.assert_eq(self.cadence.digest_daily_limit(50), None, "周末模式不限每日篇数")
            self.assert_eq(rounds.should_open_next_round({}, now=mon)[0], False,
                           "周末模式：工作日不得开新轮")

        with self._daily(True):
            self.assert_eq(self.cadence.window_closed(mon), False, "每日模式：周一窗口开")
            self.assert_true(self.cadence.window_closed(late), "每日模式：23:59 后闭合")
            self.assert_eq(self.cadence.stage_anchor(mon).date().isoformat(), "2026-11-23",
                           "每日模式锚点 = 当天 00:00")
            self.assert_eq(self.cadence.digest_daily_limit(50), 8, "每日模式：50/7 向上取整 = 8")
            self.assert_eq(self.cadence.digest_daily_limit(1), 1, "极小周配额至少 1")

    def _test_digest_spreads_weekly_quota(self):
        """深读篇数：周配额是 token 上限，每日运行不得放大——每天至多 ceil(周配额 / 7) 篇。

        v9.0.34（用户裁决「提产提质建议全部直接上」）：周配额 50 → 112（每天 8 → 16）、单轮上限 10 → 20。
        断言改为引用常量；另外钉住当前取值——再调额时要有意识地改这两行，而不是让数字悄悄漂。
        """
        from weekend_pipeline import input_jobs
        from weekend_pipeline.constants import DIGEST_BATCH_LIMIT
        weekly = input_jobs.DEEP_DIGEST_WEEKLY_QUOTA
        self.assert_eq(weekly, 112, "周配额（v9.0.34：50 → 112）")
        self.assert_eq(DIGEST_BATCH_LIMIT, 20, "单轮上限（v9.0.34：10 → 20）")
        self.assert_eq(input_jobs._digest_batch_limit(30, weekly), DIGEST_BATCH_LIMIT, "周末模式：受单轮上限约束")
        self.assert_eq(input_jobs._digest_batch_limit(30, 4), 4, "周末模式：尾轮补到配额余额")
        self.assert_eq(input_jobs._digest_batch_limit(30, 0), 0, "周配额尽 → 0")
        with self._daily(True):
            daily = self.cadence.digest_daily_limit(weekly)
            self.assert_eq(daily, 16, "每日模式：112/7 = 16")
            self.assert_eq(input_jobs._digest_batch_limit(30, weekly), daily, "每日模式：每天至多 daily 篇")
            self.assert_eq(input_jobs._digest_batch_limit(30, 3), 3, "每日模式：周尾补到余额")
            # 7 天累计恰好不超过周上限
            left, total = weekly, 0
            for _ in range(7):
                n = input_jobs._digest_batch_limit(30, left)
                left -= n
                total += n
            self.assert_eq(total, weekly, "一周累计 = 周上限")
            self.assert_eq(left, 0, "周配额恰好用完")

    def _test_new_quota_persistent_in_daily_mode(self):
        """new 课题配额：周末模式每次运行都是 3；每日模式按自然周持久计数。"""
        from weekend_pipeline import input_jobs
        state = {}
        with self._daily(False):
            self.assert_eq(input_jobs._new_quota_left(state), 3, "周末模式：每次运行上限 3")
            input_jobs._bump_new_quota(state, "general-a-20261126")
            self.assert_eq(input_jobs._new_quota_left(state), 3, "周末模式不计数（语义不变）")
            self.assert_true("new_topic_quota" not in state, "断言: 'new_topic_quota' not in state")
        state = {}
        with self._daily(True):
            self.assert_eq(input_jobs._new_quota_left(state), 3, "每日模式：本周初始余量 3")
            input_jobs._bump_new_quota(state, "general-a-20261126")
            input_jobs._bump_new_quota(state, "general-b-20261126")
            self.assert_eq(input_jobs._new_quota_left(state), 1, "每日模式：余量")
            input_jobs._bump_new_quota(state, "general-c-20261126")
            self.assert_eq(input_jobs._new_quota_left(state), 0, "本周 3 个用尽")
            self.assert_eq(state["new_topic_quota"]["topic_ids"],
                           ["general-a-20261126", "general-b-20261126", "general-c-20261126"], "断言: state['new_topic_quota']['topic_ids']")
            state["new_topic_quota"]["week"] = "2000-W01"        # 跨周滚动
            self.assert_eq(input_jobs._new_quota_left(state), 3, "新的一周重新计数")

    def _test_weekday_stage_reset_in_daily_mode(self):
        """阶段重置：每日模式在工作日按「跨天」重置；周末模式工作日不重置。"""
        from weekend_pipeline.pipeline import WeekendPipeline
        import weekend_pipeline.pipeline as pl

        class FakeDT(datetime):
            _frozen = datetime(2026, 11, 26, 0, 50, 0, tzinfo=timezone.utc)   # 北京时间周四 08:50

            @classmethod
            def now(cls, tz=None):
                return cls._frozen.astimezone() if tz is None else cls._frozen.astimezone(tz)

        def _pipeline():
            p = WeekendPipeline.__new__(WeekendPipeline)
            p.state_path = self.tmp_root / "memory" / "weekend-pipeline.json"
            p.state = {"jobs": [
                {"job_id": "input_collect_sources", "stage": "input", "step": "collect", "status": "done",
                 "attempts": 0, "started_at": "2026-11-25T10:30:00Z", "finished_at": "2026-11-25T10:30:00Z",
                 "last_error": "", "depends_on": [], "round": 1},
                {"job_id": "input_compose_ideas", "stage": "input", "step": "compose", "status": "done",
                 "attempts": 0, "started_at": "2026-11-26T00:40:00Z", "finished_at": "2026-11-26T00:40:00Z",
                 "last_error": "", "depends_on": [], "round": 1},
            ], "stage_status": {"input": "done"}, "input_round": {"round": 1}}
            return p

        pl.datetime = FakeDT
        try:
            p = _pipeline()
            with self._daily(False):
                n = p._reset_stage_for_new_week("input")
            self.assert_eq(n, 0, "周末模式：周四不是跨周，不重置")

            p = _pipeline()
            with self._daily(True):
                n = p._reset_stage_for_new_week("input")
        finally:
            pl.datetime = _REAL_DATETIME
        self.assert_eq(n, 1, "每日模式：只重置今天 0 点之前完成的 job")
        jobs = {j["job_id"]: j for j in p.state["jobs"]}
        self.assert_eq(jobs["input_collect_sources"]["status"], "pending", "昨天完成的重置")
        self.assert_eq(jobs["input_compose_ideas"]["status"], "done", "今天已完成的不重置（幂等）")
        self.assert_eq(jobs["input_collect_sources"]["round"], 1, "断言: jobs['input_collect_sources']['round']")
        self.assert_eq(p.state["input_round"]["round"], 1, "断言: p.state['input_round']['round']")

    def _test_cron_setup_installs_daily_input_and_removes_legacy(self):
        """安装：新增 lc-topic-input（每天）；清理 10 个 lc-weekend-input*（先备份定义）。"""
        from topic_pipeline import cron
        scripts_dir = self.tmp_root / "hermes-scripts"
        audit_path = self.tmp_root / "memory" / "v8-input-daily-cron-migration.json"
        names = ["lc-topic-daily", "lc-workbench-monitor"] + ["lc-weekend-input", "lc-weekend-input-r2"]
        jobs = [{"id": f"id-{i}", "name": n, "schedule": "30 9 * * 6", "script": "lc_weekend_input.sh"}
                for i, n in enumerate(names)]
        created, deleted = [], []

        fake_hb = SimpleNamespace(
            cron_list_profile=lambda profile: [dict(j) for j in jobs],
            cron_delete=lambda job_id, **kw: (deleted.append(job_id), {"success": True})[1],
            cron_create_no_agent=lambda **kw: (created.append((kw["name"], kw["schedule"], kw["script_name"])),
                                               {"success": True, "message": ""})[1],
        )
        with mock.patch.dict(sys.modules, {"hermes_bridge": fake_hb}), \
                mock.patch.object(cron, "HERMES_PROFILE_SCRIPTS", scripts_dir), \
                mock.patch.object(cron, "LEGACY_CRON_AUDIT_PATH", audit_path):
            res = cron.setup_cron()
            removed_first = [r["name"] for r in res["removed_legacy"]]
            first_deleted = list(deleted)
            wrapper_stat = (scripts_dir / "lc_topic_input.sh").stat()
            wrapper_key = (wrapper_stat.st_ino, wrapper_stat.st_mtime_ns)
            jobs[:] = [j for j in jobs if not j["name"].startswith("lc-weekend-input")]   # 模拟已删除
            res2 = cron.setup_cron()
            # 幂等重装不得改写内容未变的 wrapper（安装时另一个 job 可能正在执行它）
            wrapper_stat2 = (scripts_dir / "lc_topic_input.sh").stat()
            self.assert_eq((wrapper_stat2.st_ino, wrapper_stat2.st_mtime_ns), wrapper_key,
                           "内容未变的 wrapper 不得被重写")
            # v9.0.35：清单从六个 job 长到十七个（六跑 × 两路 + 问题发现一天两次 + 相对排行），
            # 期望改为从清单推导——wrapper 齐备指「清单里每个 job 一个」，不再写死文件名
            self.assert_eq(sorted(p.name for p in scripts_dir.iterdir()),
                           sorted(wrapper for _name, _schedule, wrapper, _comment in cron.V8_CRON_JOBS),
                           "不得残留临时文件；清单里每个 job 的 wrapper 齐备且不多不少")

        self.assert_true(res["success"], json.dumps(res, ensure_ascii=False))
        self.assert_eq(sorted(r["name"] for r in res["removed_legacy"]), ["lc-weekend-input", "lc-weekend-input-r2"],
                       "清理清单须列出身兼周末输入的 job")
        self.assert_eq(removed_first and sorted(removed_first), ["lc-weekend-input", "lc-weekend-input-r2"], "断言: removed_first and sorted(removed_first)")
        self.assert_eq(res2["removed_legacy"], [], "幂等：没有遗留 job 时什么都不删")
        daily = [c for c in created if c[0] == "lc-topic-input"]
        self.assert_eq(len(daily), 2, "两次安装各建一次（先删后建语义）")
        self.assert_eq(daily[0][1], "50 8 * * *", "每天 08:50：早于 09:30 的每日深研 worker")
        wrapper = (scripts_dir / "lc_topic_input.sh").read_text(encoding="utf-8")
        self.assert_true("weekend_orchestrator.py --input" in wrapper, "wrapper 须调用输入链入口")
        audit = json.loads(audit_path.read_text(encoding="utf-8"))
        self.assert_eq(sorted(j["name"] for j in audit["removed"]),
                       ["lc-weekend-input", "lc-weekend-input-r2"], "删除前须备份定义（回滚依据）")
        # 首次安装的删除 = 周末输入 job（id-2/id-3）+ 同名先删后建的既有 v8 job（id-0/id-1），不得有别的
        self.assert_eq(sorted(set(first_deleted) - {"id-0", "id-1"}), ["id-2", "id-3"],
                       "除同名重建外，只删周末输入 job")

    def _test_monitor_expects_daily_input(self):
        """监控对账：清单含 lc-topic-input、不含 lc-weekend-input；缺失时报警。"""
        import workbench_monitor
        self.assert_true("lc-topic-input" in workbench_monitor.V8_CRON_EXPECTED, "断言: 'lc-topic-input' in workbench_monitor.V8_CRON_EXPECTED")
        self.assert_eq("lc-weekend-input" in workbench_monitor.V8_CRON_EXPECTED, False,
                       "周末输入 job 已退役，不得再出现在对账清单")
        present = [{"name": n, "id": n} for n in workbench_monitor.V8_CRON_EXPECTED]
        fake_hb = SimpleNamespace(cron_list_profile=lambda profile: [dict(j) for j in present])
        with mock.patch.dict(sys.modules, {"hermes_bridge": fake_hb}):
            self.assert_eq(workbench_monitor.check_crons(), [], "全部在册 → 无告警")
            present[:] = [j for j in present if j["name"] != "lc-topic-input"]
            issues = workbench_monitor.check_crons()
        self.assert_true(issues and "lc-topic-input" in issues[0]["issue"], "缺每日输入 job 须报警")
        self.assert_eq(issues[0]["severity"], "high", "断言: issues[0]['severity']")

    def _test_compose_links_cluster_after_v8_registration(self):
        """v8 注册成功后簇须标 linked 并计入周配额——此前缺 success 字段，簇会被重复路由。"""
        from weekend_pipeline import input_jobs
        from weekend_pipeline import clusters as cl
        from topic_pipeline import weekend_bridge

        registry = {"clusters": [{
            "cluster_id": "cl_daily_1", "title": "强场驱动下莫尔超晶格的贝里曲率读出", "status": "open",
            "summary": "簇摘要", "keywords": ["莫尔", "贝里曲率"], "member_source_ids": ["a", "b", "c"],
            # 立题门槛：至少 3 篇互不重复的论文（不足则降级为补充文献池、不立题）
            "unique_paper_count": 3,
            "member_summaries": [{"source_id": k, "title": "Paper " + k.upper(), "summary": "强场超快摘要"}
                                 for k in ("a", "b", "c")],
        }], "orphans": []}
        routes_path = self.tmp_root / "memory" / "weekend-input" / "routes-2026-11-26.json"
        routes_path.parent.mkdir(parents=True, exist_ok=True)
        routes_path.write_text(json.dumps({"routes": [
            {"cluster_id": "cl_daily_1", "cluster_title": "强场驱动下莫尔超晶格的贝里曲率读出",
             "action": "new", "target_id": None}]}), encoding="utf-8")
        reg = {"registered": True, "topic_id": "general-daily-test-20261126",
               "proposal_id": "general-daily-test-20261126"}
        state = {"input_round": {"last_routes_path": str(routes_path.relative_to(self.tmp_root))}}
        with mock.patch.object(cl, "load_clusters", lambda path=None: registry), \
                mock.patch.object(cl, "save_clusters", lambda reg_, path=None: None), \
                mock.patch.object(input_jobs, "_load_round_summaries", return_value=[]), \
                mock.patch.object(input_jobs, "_enrich_idea_six_modules", lambda idea, cluster: idea), \
                mock.patch.object(weekend_bridge, "weekend_register_mode", return_value="topics"), \
                mock.patch.object(weekend_bridge, "register_from_idea_v8", return_value=dict(reg)) as reg_v8, \
                self._daily(True):
            res = input_jobs.run_input_compose(state, {}, dry_run=False)
        self.assert_true(res.get("success"), json.dumps(res, ensure_ascii=False))
        self.assert_eq(reg_v8.call_count, 1, "断言: reg_v8.call_count")
        c = registry["clusters"][0]
        self.assert_eq(c["status"], cl.CLUSTER_LINKED, "注册成功后簇标 linked，下一轮不再重复路由")
        self.assert_eq(c["linked_proposal_id"], "general-daily-test-20261126", "断言: c['linked_proposal_id']")
        self.assert_eq(state["new_topic_quota"]["registered"], 1, "计入本周 new 配额")

    def run_tests(self):
        self._test_cadence_switches()
        self._test_digest_spreads_weekly_quota()
        self._test_new_quota_persistent_in_daily_mode()
        self._test_weekday_stage_reset_in_daily_mode()
        self._test_cron_setup_installs_daily_input_and_removes_legacy()
        self._test_monitor_expects_daily_input()
        self._test_compose_links_cluster_after_v8_registration()


if __name__ == "__main__":
    suite = InputDailyCadenceTests()
    suite.setup()
    try:
        suite.run_tests()
    finally:
        suite.teardown()
    s = suite.summary()
    print(f"\n{s['name']}：通过 {s['passed']}/{s['total']}")
    for r in s["results"]:
        if not r.passed:
            print(f"  ✗ {r.name} | {r.msg}")
    raise SystemExit(0 if s["failed"] == 0 else 1)

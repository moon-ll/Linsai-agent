# -*- coding: utf-8 -*-
"""workbench_monitor 备份新鲜度检查回归测试（v8.0.28）。

覆盖动机：cron 对账只校验 lc-daily-backup job 存在性，2026-11 保留窗内
11-14/11-16 两天实际缺 *-auto.zip 包而监控全绿——job 在 ≠ 产物在。
本测试用临时备份目录 + mtime 打桩验证分级告警：
  目录缺失 / 无 auto 包 → high；>54h → high；>30h → medium；新鲜 → 无告警。

v8.0.161 增补阶段目录一致性（check_topics）：状态阶段 = 目录位置、无跨阶段
副本、启动包有报告、无孤儿目录——2026-11-24 ati-holography 假就绪实例的盲区。

零 LLM / 零 hermes / 零真实 backups 目录触碰。
"""
import json
import os
import sys
import tempfile
import time
import unittest
from unittest import mock
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SCRIPTS))

from topic_pipeline import constants as tconstants  # noqa: E402
from workbench_monitor import (  # noqa: E402
    BACKUP_CRITICAL_HOURS,
    BACKUP_WARN_HOURS,
    check_arbitration_health,
    check_backups,
    check_topics,
    run_monitor,
)


def _make_auto_zip(root: Path, name: str, age_hours: float = 0.0) -> Path:
    """在 root 下造一个 *-auto.zip 并把 mtime 拨回 age_hours 小时前。"""
    root.mkdir(parents=True, exist_ok=True)
    p = root / name
    p.write_text("stub", encoding="utf-8")
    ts = time.time() - age_hours * 3600.0
    os.utime(p, (ts, ts))
    return p


class TestCheckBackups(unittest.TestCase):
    """check_backups 分级告警：fresh→[]、30-54h→medium、>54h→high。"""

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name) / "backups"
        self.addCleanup(self._tmp.cleanup)

    def test_fresh_backup_no_issue(self):
        _make_auto_zip(self.root, "2026-11-20T05-00-00Z-auto.zip", age_hours=10)
        self.assertEqual(check_backups(self.root), [])

    def test_stale_one_cycle_medium(self):
        _make_auto_zip(self.root, "2026-11-18T05-00-00Z-auto.zip",
                       age_hours=BACKUP_WARN_HOURS + 6)
        issues = check_backups(self.root)
        self.assertEqual(len(issues), 1)
        self.assertEqual(issues[0]["severity"], "medium")
        self.assertIn("-auto.zip", issues[0]["issue"])

    def test_stale_two_cycles_high(self):
        _make_auto_zip(self.root, "2026-11-17T05-00-00Z-auto.zip",
                       age_hours=BACKUP_CRITICAL_HOURS + 6)
        issues = check_backups(self.root)
        self.assertEqual(len(issues), 1)
        self.assertEqual(issues[0]["severity"], "high")

    def test_missing_dir_high(self):
        issues = check_backups(self.root)  # 目录未创建
        self.assertEqual(len(issues), 1)
        self.assertEqual(issues[0]["severity"], "high")

    def test_no_auto_zip_high(self):
        # 只有专项/partial 包 → 不算每日自动备份，high
        _make_auto_zip(self.root, "2026-11-20T06-00-00Z-manual-partial.zip")
        issues = check_backups(self.root)
        self.assertEqual(len(issues), 1)
        self.assertEqual(issues[0]["severity"], "high")

    def test_latest_auto_wins(self):
        # 新旧 auto 并存：以最新 mtime 为准，新鲜 → 无告警
        _make_auto_zip(self.root, "2026-11-17T05-00-00Z-auto.zip",
                       age_hours=BACKUP_CRITICAL_HOURS + 12)
        _make_auto_zip(self.root, "2026-11-20T05-00-00Z-auto.zip", age_hours=8)
        self.assertEqual(check_backups(self.root), [])

    def test_threshold_ordering(self):
        self.assertLess(BACKUP_WARN_HOURS, BACKUP_CRITICAL_HOURS)


class TestStageDirConsistency(unittest.TestCase):
    """v8.0.161 check_topics：阶段目录一致性（临时数据域，零真实 research_topics 触碰）。"""

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name) / "research_topics"
        self.root.mkdir(parents=True)
        self._orig = tconstants.TOPICS_ROOT
        tconstants.TOPICS_ROOT = self.root
        self.addCleanup(self._teardown)

    def _teardown(self):
        tconstants.TOPICS_ROOT = self._orig
        self._tmp.cleanup()

    def _write_state(self, **topics):
        (self.root / "_topics.json").write_text(
            json.dumps({"topics": topics, "rejected": {}}, ensure_ascii=False), encoding="utf-8")

    def _mk(self, stage, tid, report=True):
        d = self.root / stage / tid
        d.mkdir(parents=True)
        (d / "topic-card.md").write_text("# 卡\n", encoding="utf-8")
        if report:
            (d / "topic-report.md").write_text("# 报告\n", encoding="utf-8")
        return d

    def test_consistent_topics_no_issue(self):
        self._write_state(**{"general-a-20260101": {"stage": "ready"},
                            "general-b-20260101": {"stage": "questions"},
                            "general-c-20260101": {"stage": "archive"}})
        self._mk("ready", "general-a-20260101")
        self._mk("questions", "general-b-20260101", report=False)
        self._mk("archive", "general-c-20260101")
        self.assertEqual(check_topics(), [])

    def test_split_ready_topic_flagged_high(self):
        # 现场：状态记 ready，ready/ 只有课题卡，完整包留在 kickoff/
        tid = "general-ati-20261122"
        self._write_state(**{tid: {"stage": "ready"}})
        self._mk("kickoff", tid)
        self._mk("ready", tid, report=False)
        issues = check_topics()
        self.assertEqual([i["severity"] for i in issues], ["high", "high"])
        self.assertIn("阶段目录重复", issues[0]["issue"])
        self.assertIn("启动包不完整", issues[1]["issue"])

    def test_state_ahead_of_dir_flagged(self):
        tid = "general-a-20260101"
        self._write_state(**{tid: {"stage": "ready"}})
        self._mk("kickoff", tid)
        issues = check_topics()
        self.assertCountEqual([i["issue"].split(":")[0] for i in issues],
                              ["阶段目录缺失", "阶段目录重复"])
        self.assertTrue(all(i["severity"] == "high" for i in issues))

    def test_orphan_dir_flagged(self):
        self._write_state()
        self._mk("ready", "general-orphan-20260101")
        issues = check_topics()
        self.assertEqual(len(issues), 1)
        self.assertEqual(issues[0]["severity"], "medium")
        self.assertIn("孤儿课题目录", issues[0]["issue"])
        self.assertIn("ready/general-orphan-20260101", issues[0]["issue"])


class TestArbitrationHealth(unittest.TestCase):
    """v9.0.4 check_arbitration_health：仲裁新鲜度 / 新交付齐备 / 优化队列积压。"""

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name) / "research_topics"
        self.root.mkdir(parents=True)
        self._orig = tconstants.TOPICS_ROOT
        tconstants.TOPICS_ROOT = self.root
        self.addCleanup(self._teardown)

    def _teardown(self):
        tconstants.TOPICS_ROOT = self._orig
        self._tmp.cleanup()

    def _write_state(self, **topics):
        (self.root / "_topics.json").write_text(
            json.dumps({"topics": topics, "rejected": {}}, ensure_ascii=False), encoding="utf-8")

    def _make_ready(self, tid, main=True, sup=True):
        d = self.root / "ready" / tid
        d.mkdir(parents=True, exist_ok=True)
        (d / "topic-card.md").write_text("# 卡\n", encoding="utf-8")
        if main:
            (d / "research-report.md").write_text("# 报告\n", encoding="utf-8")
        if sup:
            (d / "research-report-supplement.md").write_text("# 补充\n", encoding="utf-8")
        (d / "03_scheme").mkdir(exist_ok=True)
        (d / "03_scheme" / "scheme.md").write_text("# 方案\n", encoding="utf-8")
        return d

    def test_fresh_pass_ready_is_healthy(self):
        tid = "general-healthy-20260101"
        self._write_state(**{tid: {"stage": "ready"}})
        self._make_ready(tid)
        with mock.patch("topic_pipeline.arbiter.latest_verdicts",
                        return_value={tid: {"verdict": "pass", "digest": "abc"}}), \
                mock.patch("topic_pipeline.arbiter._scheme_digest", return_value="abc"):
            self.assertEqual(check_arbitration_health(), [])

    def test_stale_verdict_flagged(self):
        tid = "general-stale-20260101"
        self._write_state(**{tid: {"stage": "ready"}})
        self._make_ready(tid)
        with mock.patch("topic_pipeline.arbiter.latest_verdicts",
                        return_value={tid: {"verdict": "pass", "digest": "old"}}), \
                mock.patch("topic_pipeline.arbiter._scheme_digest", return_value="new"):
            issues = check_arbitration_health()
        self.assertEqual(len(issues), 1)
        self.assertEqual(issues[0]["group"], "arbitration")
        self.assertIn("过期", issues[0]["issue"])

    def test_weak_verdict_flagged(self):
        tid = "general-weak-20260101"
        self._write_state(**{tid: {"stage": "ready"}})
        self._make_ready(tid)
        with mock.patch("topic_pipeline.arbiter.latest_verdicts",
                        return_value={tid: {"verdict": "weak", "digest": "abc"}}), \
                mock.patch("topic_pipeline.arbiter._scheme_digest", return_value="abc"):
            issues = check_arbitration_health()
        self.assertTrue(any(i["group"] == "arbitration" for i in issues))

    def test_missing_supplement_flagged(self):
        tid = "general-nosup-20260101"
        self._write_state(**{tid: {"stage": "ready"}})
        self._make_ready(tid, sup=False)
        with mock.patch("topic_pipeline.arbiter.latest_verdicts", return_value={}), \
                mock.patch("topic_pipeline.arbiter._scheme_digest", return_value=""):
            issues = check_arbitration_health()
        self.assertTrue(any(i["group"] == "delivery" and "补充材料" in i["issue"] for i in issues))

    def test_legacy_ready_without_new_delivery_not_flagged(self):
        tid = "general-legacy-20260101"
        self._write_state(**{tid: {"stage": "ready"}})
        self._make_ready(tid, main=False, sup=False)
        with mock.patch("topic_pipeline.arbiter.latest_verdicts", return_value={}), \
                mock.patch("topic_pipeline.arbiter._scheme_digest", return_value=""):
            self.assertEqual(check_arbitration_health(), [])

    def test_optimize_queue_flagged(self):
        tid = "general-queued-20260101"
        self._write_state(**{tid: {"stage": "ready", "arbitral_gaps": ["意见"]}})
        self._make_ready(tid)
        with mock.patch("topic_pipeline.arbiter.latest_verdicts", return_value={}), \
                mock.patch("topic_pipeline.arbiter._scheme_digest", return_value=""):
            issues = check_arbitration_health()
        self.assertTrue(any(i["group"] == "queue" for i in issues))

    def test_run_monitor_groups_and_exit_semantics(self):
        import workbench_monitor as wm
        with mock.patch.object(wm, "check_arbitration_health",
                               return_value=[{"issue": "x", "severity": "medium", "group": "arbitration"}]), \
                mock.patch.object(wm, "check_crons", return_value=[]), \
                mock.patch.object(wm, "check_topics", return_value=[]), \
                mock.patch.object(wm, "check_backups", return_value=[]), \
                mock.patch.object(wm, "check_kb", return_value=[]):
            report = wm.run_monitor(dry_run=True)
        self.assertFalse(report["ok"])
        self.assertIn("arbitration", report["groups"])
        self.assertEqual(report["groups"]["arbitration"][0]["issue"], "x")


if __name__ == "__main__":
    unittest.main()

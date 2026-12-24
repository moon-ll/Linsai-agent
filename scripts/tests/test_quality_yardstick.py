# -*- coding: utf-8 -*-
"""v9.0.35 质量标尺回归测试：物理审读（只记录不拦截）+ 课题相对排行（自包含夹具）。

背景（2026-12-23 复盘 25 个通过包）：判官 22 个一审即过、六维里五维几乎全是满分——判官量的是
「信息完整、可开工」，不是物理对不对、也不区分同批之间的高下。这里补两把尺子：
  · 物理审读：独立的 critic（与 writer 不是同一个模型）读方案与两份交付，意见写进课题目录；
  · 相对排行：同批达标包之间比科学价值 / 新颖性 / 可行性 / 文献基础。
两者都不参与晋级。本文件验证它们「只记录、不添乱」：开关、墙时、每课题锁、失败不丢旧意见、
坏输出不落记录、干跑不调模型。

本文件自包含（夹具内置），不从别的测试文件导入夹具（原因见 test_native_formats._FixtureBase）。
运行：
    python3 -m unittest scripts.tests.test_quality_yardstick
零 LLM 零 hermes（mock runner + 双重安全网），零生产写入（临时数据域、隔离锁目录）。
"""
from __future__ import annotations

import contextlib
import io
import json
import os
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

SCRIPTS = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SCRIPTS))

from topic_pipeline import (  # noqa: E402
    cli,
    constants,
    daily,
    hermes_runner,
    overview,
    physics_review,
    ranking,
    state as tstate,
)

_PROBLEM = "## 问题一句话陈述\n\n能否用圆二色信号读出瞬态自旋织构？\n\n"
_NOVELTY = "## 新颖性对照（差异点）\n\n1. 与既有工作甲的差异说明文字足够长了。\n2. 与既有工作乙的另一条差异说明文字也够长。\n"


class _Base(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name) / "research_topics"
        self.root.mkdir(parents=True)
        self._orig_root = constants.TOPICS_ROOT
        constants.TOPICS_ROOT = self.root
        self.addCleanup(self._teardown)
        patcher = mock.patch.object(hermes_runner, "run_hermes",
                                    side_effect=AssertionError("测试中不得调用真实 hermes"))
        patcher.start()
        self.addCleanup(patcher.stop)
        lock_dir = tempfile.mkdtemp(prefix="lc-test-locks-")
        env = mock.patch.dict(os.environ, {"LINSAI_LOCK_DIR": lock_dir, "LINSAI_NO_LLM": "1",
                                           "LINSAI_NO_HERMES": "1"})
        env.start()
        self.addCleanup(env.stop)
        self.addCleanup(shutil.rmtree, lock_dir, True)
        cfg = mock.patch.object(daily, "_config", return_value={})
        cfg.start()
        self.addCleanup(cfg.stop)

    def _teardown(self):
        constants.TOPICS_ROOT = self._orig_root
        self._tmp.cleanup()

    def _pkg(self, tid: str, ready_at: str) -> Path:
        """直接在 ready 阶段铺一个带两份交付的包（不经 hermes）。"""
        d = self.root / "ready" / tid
        files = {
            "topic-card.md": f"# 课题卡\n\n- 课题 ID: {tid}\n- 标题: {tid}\n- 状态: ready\n",
            "02_problem/problem.md": _PROBLEM + _NOVELTY,
            "03_scheme/scheme.md": ("## S1 步骤一\n方法：偏振分辨谐波谱。\n判据：信噪比不低于 3 且圆二色符号随螺旋度翻转。\n\n"
                                   "## 预期结果与成功图景\n\n预期信号幅度约 0.1，成功时符号翻转。\n"),
            "research-report.md": "# 课题主报告\n\n## （一）立项依据与研究意义\n\n" + "论证内容。" * 60 + "\n",
            "research-report-supplement.md": "# 补充材料\n\n## 理论基座\n\n" + "定义、公式与数值实现。" * 60 + "\n",
        }
        for rel, text in files.items():
            p = d / rel
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(text, encoding="utf-8")
        with tstate.state_lock():
            data = tstate.load_state()
            tstate.upsert_topic(data, tid, {"title": tid, "stage": "ready", "problem": "能否用圆二色读出瞬态自旋织构？",
                                            "source": "test",
                                            "stage_history": [{"stage": "ready", "at": ready_at, "note": "测试"}]})
            tstate.save_state(data)
        return d

    @staticmethod
    def _rec(tid: str) -> dict:
        return tstate.load_state()["topics"][tid]


class TestRanking(_Base):
    @staticmethod
    def _llm():
        seen = []

        def fn(system, user):
            seen.append((system, user))
            return json.dumps({"ranking": [
                {"topic_id": "pk-b", "scores": {"科学价值": 5, "新颖性": 4, "可行性": 4, "文献基础": 4},
                 "reason": "量级估计扎实，判据够得着"},
                {"topic_id": "pk-a", "scores": {"科学价值": 3, "新颖性": 3, "可行性": 3, "文献基础": 3},
                 "reason": "依赖尚无的样品"}]}, ensure_ascii=False)
        return seen, fn

    def test_unranked_ready_packages_are_ranked_once_in_time_order(self):
        self._pkg("pk-a", "2026-12-20T00:00:00Z")
        self._pkg("pk-b", "2026-12-21T00:00:00Z")
        self._pkg("pk-c", "2026-12-22T00:00:00Z")
        self.assertEqual(ranking.unranked_ready(), ["pk-a", "pk-b", "pk-c"])
        seen, fn = self._llm()
        res = ranking.run(llm_fn=fn)
        self.assertTrue(res["success"], res)
        self.assertEqual(res["ranked"], 3)
        self.assertEqual(len(seen), 1, "三个包一批排完，只调一次模型")
        system, user = seen[0]
        self.assertIn("每批必须有先后", system, "要求模型做相对比较")
        self.assertLess(user.index("pk-a"), user.index("pk-b"), "摘要按达标时间先后给模型")
        self.assertEqual(self._rec("pk-b")["ranking"]["rank"], 1)
        self.assertEqual(self._rec("pk-b")["ranking"]["of"], 3)
        self.assertAlmostEqual(self._rec("pk-b")["ranking"]["composite"], 0.35 * 5 + 0.25 * 4 + 0.25 * 4 + 0.15 * 4)
        self.assertEqual(self._rec("pk-c")["ranking"]["rank"], 3, "模型没列出的按末位计")
        self.assertTrue(self._rec("pk-c")["ranking"]["reason"].startswith("模型未列出"))
        self.assertEqual(len(list((self.root / "_audit").glob("ranking-*.json"))), 1, "每批一份原始记录")
        md = (self.root / "_audit" / "课题排行.md").read_text(encoding="utf-8")
        for needle in ("第 1 批", "1/3", "3/3", "量级估计扎实", "模型未列出", "只在同一批内可比"):
            self.assertIn(needle, md)
        again = ranking.run(llm_fn=fn)
        self.assertEqual(again.get("skipped"), "没有未排队的达标包")
        self.assertEqual(len(seen), 1, "排过的不再调模型")

    def test_bad_llm_output_leaves_the_cohort_for_next_time(self):
        self._pkg("pk-a", "2026-12-20T00:00:00Z")
        self._pkg("pk-b", "2026-12-21T00:00:00Z")
        res = ranking.run(llm_fn=lambda s, u: "这不是 JSON")
        self.assertFalse(res["success"], res)
        self.assertEqual(res["ranked"], 0)
        self.assertIn("error", res["cohorts"][0])
        self.assertEqual(len(ranking.unranked_ready()), 2, "失败的一批不落记录，下次再排")
        self.assertFalse((self.root / "_audit" / "课题排行.md").exists())
        self.assertNotIn("ranking", self._rec("pk-a"))

    def test_cohorts_are_capped_and_dry_run_calls_no_llm(self):
        for i in range(13):
            self._pkg(f"pk-{i:02d}", f"2026-12-{10 + i:02d}T00:00:00Z")
        res = ranking.run(llm_fn=lambda s, u: self.fail("干跑不得调模型"), dry_run=True)
        self.assertEqual([len(c["cohort"]) for c in res["cohorts"]], [12, 1])

    def test_fuse_means_skipped_not_failure(self):
        """LINSAI_NO_LLM 置位（回归进程）时不调模型，如实报「未启用」。"""
        self._pkg("pk-a", "2026-12-20T00:00:00Z")
        res = ranking.rank_cohort(["pk-a"])
        self.assertIn("skipped", res)
        self.assertNotIn("error", res)

    def test_cli_rank_dry_run(self):
        self._pkg("pk-a", "2026-12-20T00:00:00Z")
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc = cli.main(["--rank", "--dry-run"])
        self.assertEqual(rc, 0, buf.getvalue())
        self.assertIn("(预览)", buf.getvalue())
        self.assertFalse((self.root / "_audit" / "课题排行.md").exists())


class TestPhysicsReview(_Base):
    @staticmethod
    def _review_runner(tid: str, text: str):
        seen = []

        def runner(profile, prompt, timeout=900, note=""):
            seen.append((profile, prompt, note))
            target = Path(tstate.topic_dir(tid)) / physics_review.REVIEW_REL
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(text, encoding="utf-8")
            return {"success": True, "output": "", "error": "", "elapsed_s": 0.1}
        return seen, runner

    def test_review_is_recorded_and_fresh_until_the_draft_changes(self):
        self._pkg("pk-a", "2026-12-20T00:00:00Z")
        seen, runner = self._review_runner(
            "pk-a", "审读结论：需核对 2 处（严重 1、一般 1）\n\n## 逐条发现\n\n### 发现 1\n" + "位置与依据。" * 30 + "\n")
        res = physics_review.review_topic("pk-a", runner=runner)
        self.assertTrue(res["ok"], res)
        self.assertEqual((res["total"], res["critical"], res["major"]), (2, 1, 1))
        profile, prompt, note = seen[0]
        self.assertEqual(profile, physics_review.REVIEW_PROFILE)
        self.assertIn("不改任何稿件", prompt, "只写审读意见")
        self.assertIn(str(Path(tstate.topic_dir("pk-a")) / physics_review.REVIEW_REL), prompt, "产物路径写明")
        self.assertEqual(note, "物理审读", "用途标记进计量账本")
        # v9.0.40：先落盘是有先后顺序的一步（首夜它只是【纪律】里的一条，没人照做）；时间预算与超时同源
        self.assertLess(prompt.index("这一步排在任何查证之前"), prompt.index("【逐项核查】"), "先落盘排在核查之前")
        self.assertIn("审读结论：进行中（已记 N 条，已核 k/6 项）", prompt, "进行中的首行写法给出原样")
        self.assertIn(f"【时间预算：共 {physics_review.REVIEW_TIMEOUT_S // 60} 分钟】", prompt)
        self.assertIn("一次不超过 300 行", prompt, "大文件分段读（首夜一次读完 82 KB 归档稿把上下文撑满）")
        rv = self._rec("pk-a")["physics_review"]
        self.assertEqual((rv["status"], rv["total"]), ("ok", 2))
        self.assertIn("需核对 2 处（严重 1）", physics_review.summary_line(self._rec("pk-a")))
        self.assertIn("只记录不拦截", (Path(tstate.topic_dir("pk-a")) / "topic-card.md").read_text(encoding="utf-8"))
        self.assertTrue(physics_review.review_status("pk-a")["fresh"])
        self.assertIn("已审读过", physics_review.review_topic("pk-a", runner=runner).get("skipped", ""),
                      "已审且稿子未改 → 不重审")
        (Path(tstate.topic_dir("pk-a")) / "research-report.md").write_text("改过的主报告", encoding="utf-8")
        self.assertFalse(physics_review.review_status("pk-a")["fresh"], "稿子改了 → 审读过期")
        self.assertEqual(physics_review.review_ready(dry_run=True)["candidates"], ["pk-a"], "过期的进补审名单")

    def test_failed_review_restores_the_previous_opinion(self):
        self._pkg("pk-a", "2026-12-20T00:00:00Z")
        _seen, good = self._review_runner("pk-a", "审读结论：未发现实质问题\n\n" + "说明。" * 80 + "\n")
        self.assertTrue(physics_review.review_topic("pk-a", runner=good)["ok"])
        # 审读件太短（< REVIEW_MIN_BYTES）不算产出：空壳文件不能当意见
        _seen2, stub = self._review_runner("pk-a", "审读结论：未发现实质问题\n")
        res = physics_review.review_topic("pk-a", runner=stub, force=True)
        self.assertIn("审读未产出", res.get("error", ""), res)
        target = Path(tstate.topic_dir("pk-a")) / physics_review.REVIEW_REL
        self.assertTrue(target.read_text(encoding="utf-8").startswith("审读结论：未发现实质问题"), "旧意见放回原位")
        self.assertEqual(self._rec("pk-a")["physics_review"]["status"], "failed")
        self.assertEqual(physics_review.summary_line(self._rec("pk-a")), "✗ 审读未产出")

    def test_busy_topic_is_skipped_and_fuse_blocks_real_hermes(self):
        self._pkg("pk-a", "2026-12-20T00:00:00Z")
        _seen, runner = self._review_runner("pk-a", "审读结论：未发现实质问题\n" + "x" * 300)
        with tstate.topic_lock("pk-a", blocking=False):
            res = physics_review.review_topic("pk-a", runner=runner)
            self.assertIn("正被另一进程处理", res.get("skipped", ""))
        res = physics_review.review_topic("pk-a")          # 不注入 runner：保险丝置位 → 不启动真实 hermes
        self.assertIn("审读未产出", res.get("error", ""), res)
        self.assertFalse((Path(tstate.topic_dir("pk-a")) / physics_review.REVIEW_REL).exists())
        dry = physics_review.review_topic("pk-a", runner=runner, dry_run=True)
        self.assertTrue(dry.get("dry_run"))
        self.assertEqual(physics_review.review_topic("pk-none", runner=runner).get("error"), "课题不存在或目录缺失")

    def test_caller_that_holds_the_topic_lock_passes_locked(self):
        """v9.0.35：每日 worker 在每课题锁里做「达标后顺带审读」——flock 不认同一进程，换一个文件描述符
        再拿同一把锁照样锁忙。locked=True = 调用方已持锁、不再拿（首版漏了这条，那条路径一次都没审过）。"""
        self._pkg("pk-a", "2026-12-20T00:00:00Z")
        _seen, runner = self._review_runner("pk-a", "审读结论：未发现实质问题\n" + "x" * 300)
        with tstate.topic_lock("pk-a", blocking=False):
            self.assertTrue(physics_review.review_topic("pk-a", runner=runner, locked=True)["ok"])
        self.assertEqual(self._rec("pk-a")["physics_review"]["status"], "ok")

    def test_interrupted_draft_is_recorded_as_incomplete_and_resumed(self):
        """v9.0.40：被掐断留下的稿子如实标成未完成稿——不冒充完整审读，更不能被读成「未发现实质问题」。
        v9.0.43：没写完的不算审过，下一个空闲窗口接着做（不新建、不推翻）；写完才算 ok。"""
        self._pkg("pk-a", "2026-12-20T00:00:00Z")
        body = "审读结论：进行中（已核 2/6 项）\n\n## 逐条发现\n\n" + "已核两处的发现。" * 30 + "\n"
        _seen, runner = self._review_runner("pk-a", body)
        cut = lambda profile, prompt, timeout=900, note="": runner(profile, prompt, timeout, note) | {  # noqa: E731
            "success": False, "error": "hermes agent 超时（900s）"}
        res = physics_review.review_topic("pk-a", runner=cut)
        self.assertEqual((res["ok"], res["status"], res["windows"], res["no_progress"]), (True, "partial", 1, 0), res)
        self.assertIsNone(res["total"], "进行中不是结论")
        st = physics_review.review_status("pk-a")
        self.assertEqual((st["done"], st["fresh"]), (False, True), "没写完的不算审过；稿子没改，可以接着做")
        self.assertIn("pk-a", physics_review.review_ready(dry_run=True)["candidates"])
        rec = self._rec("pk-a")["physics_review"]
        self.assertEqual((rec["status"], rec["note"], rec["items_done"]), ("partial", "hermes agent 超时（900s）", 2))
        self.assertEqual(physics_review.summary_line(self._rec("pk-a")), "◐ 审读未完成（已核 2/6）")
        card = (Path(tstate.topic_dir("pk-a")) / "topic-card.md").read_text(encoding="utf-8")
        self.assertIn("物理审读（只记录不拦截）：◐ 审读未完成", card)
        self.assertNotIn("未产出", card, "有稿子就不叫未产出")
        # 第二段：续审——提示词指向已有的稿、要求从没核的那项接着做；稿子留在原处（不挪走）
        seen2, whole = self._review_runner("pk-a", "审读结论：需核对 1 处（严重 0、一般 1）\n\n" + "依据。" * 60 + "\n")
        done = physics_review.review_topic("pk-a", runner=whole)
        self.assertEqual((done["status"], done["total"], done["windows"]), ("ok", 1, 2), done)
        self.assertIn("读上一次没写完的审读件", seen2[0][1])
        self.assertIn("已核 2/6 项，从没核的第一项接着做", seen2[0][1])
        self.assertIn("不要新建、不要推翻重写", seen2[0][1])
        draft_dir = Path(tstate.topic_dir("pk-a")) / "05_review"
        self.assertEqual([f.name for f in draft_dir.iterdir() if f.name.startswith("physics-review.prev-")], [],
                         "续审不挪走已有的稿")
        self.assertTrue(physics_review.review_status("pk-a")["done"])
        self.assertEqual(self._rec("pk-a")["physics_review"]["items_done"], 6)

    def test_unfinished_drafts_are_resumed_in_ready_order(self):
        """v9.0.43：没写完的稿按晋级先后续——排最前的包在连续几个空闲窗口里被续到写完才轮到下一个
        （不按「没审过的先铺开」：单段写完率只有四分之一，铺开一遍要几十个窗口）。"""
        self._pkg("pk-a", "2026-12-20T00:00:00Z")
        self._pkg("pk-b", "2026-12-21T00:00:00Z")
        half = "审读结论：进行中（已核 1/6 项）\n\n## 逐条发现\n\n" + "一条发现。" * 30 + "\n"
        physics_review.review_topic("pk-a", runner=self._review_runner("pk-a", half)[1])
        self.assertEqual(self._rec("pk-a")["physics_review"]["status"], "partial")
        self.assertEqual(physics_review.review_ready(dry_run=True)["candidates"], ["pk-a", "pk-b"], "没写完的还在原来的位置")
        with mock.patch.object(physics_review, "review_topic", return_value={"topic_id": "pk-a", "ok": True}) as rt:
            physics_review.review_ready(limit=1)
        self.assertEqual([c.args[0] for c in rt.call_args_list], ["pk-a"], "下一个空闲窗口先把它续完")

    def test_resume_stops_after_two_windows_without_progress(self):
        """v9.0.43：连续两段没有进展就停——不再自动重审（免得每个空闲窗口都被同一个包吃掉），标「已停」；
        显式点名（force）才重做，且从头审。"""
        self._pkg("pk-a", "2026-12-20T00:00:00Z")
        skeleton = "审读结论：进行中（已记 0 条，已核 0/6 项）\n\n## 逐条发现\n\n## 量级与量纲抽查\n\n" + "占位。" * 40 + "\n"
        seen, runner = self._review_runner("pk-a", skeleton)
        cut = lambda profile, prompt, timeout=900, note="": runner(profile, prompt, timeout, note) | {  # noqa: E731
            "success": False, "error": "hermes agent 超时（2400s）"}
        first = physics_review.review_topic("pk-a", runner=cut)
        self.assertEqual((first["status"], first["no_progress"]), ("partial", 1))
        self.assertIn("pk-a", physics_review.review_ready(dry_run=True)["candidates"], "一段没进展还在名单里")
        second = physics_review.review_topic("pk-a", runner=cut)
        self.assertEqual((second["status"], second["windows"], second["no_progress"]), ("partial", 2, 2))
        self.assertTrue(physics_review.review_status("pk-a")["done"], "连续两段没进展 → 算审完（未完成）")
        self.assertNotIn("pk-a", physics_review.review_ready(dry_run=True)["candidates"])
        self.assertIn("续审已停", physics_review.review_topic("pk-a", runner=runner).get("skipped", ""))
        self.assertEqual(len(seen), 2, "自动路径不再派活")
        self.assertTrue(physics_review.summary_line(self._rec("pk-a")).endswith("·已停"))
        with tstate.state_lock():                       # 段数用完也一样停
            data = tstate.load_state()
            tstate.upsert_topic(data, "pk-a", {"physics_review": dict(self._rec("pk-a")["physics_review"], no_progress=0,
                                                                       windows=physics_review.MAX_WINDOWS)})
            tstate.save_state(data)
        self.assertNotIn("pk-a", physics_review.review_ready(dry_run=True)["candidates"])
        redo = physics_review.review_topic("pk-a", runner=self._review_runner(   # 显式点名：从头重做
            "pk-a", "审读结论：未发现实质问题\n" + "说明。" * 80 + "\n")[1], force=True)
        self.assertEqual((redo["status"], redo["windows"]), ("ok", 1))
        draft_dir = Path(tstate.topic_dir("pk-a")) / "05_review"
        self.assertEqual(len([f for f in draft_dir.iterdir() if f.name.startswith("physics-review.prev-")]), 1,
                         "从头重做时旧稿挪走留底")

    def test_edited_package_is_reviewed_from_scratch_not_resumed(self):
        """稿子在两段之间改过（比如精修过）→ 旧稿作废，从头审，不接着写。"""
        self._pkg("pk-a", "2026-12-20T00:00:00Z")
        half = "审读结论：进行中（已核 2/6 项）\n\n## 逐条发现\n\n" + "一条发现。" * 30 + "\n"
        physics_review.review_topic("pk-a", runner=self._review_runner("pk-a", half)[1])
        (Path(tstate.topic_dir("pk-a")) / "research-report.md").write_text("改过的主报告", encoding="utf-8")
        self.assertFalse(physics_review.review_status("pk-a")["fresh"])
        seen, fresh = self._review_runner("pk-a", "审读结论：未发现实质问题\n" + "说明。" * 80 + "\n")
        dry = physics_review.review_topic("pk-a", runner=fresh, dry_run=True)
        self.assertEqual((dry.get("dry_run"), dry.get("stale"), dry.get("resume")), (True, False, False),
                         "稿子改过 → 不续，从头审")
        self.assertEqual(seen, [], "干跑不派活")
        self.assertTrue(physics_review.review_topic("pk-a", runner=fresh)["ok"])
        self.assertNotIn("读上一次没写完的审读件", seen[0][1])
        draft_dir = Path(tstate.topic_dir("pk-a")) / "05_review"
        self.assertEqual(len([f for f in draft_dir.iterdir() if f.name.startswith("physics-review.prev-")]), 1,
                         "从头审时旧稿挪走留底")

    def test_review_timeout_is_capped_by_the_remaining_wall(self):
        """审读超时此前是定值 1500 秒：a 路在墙时只剩 30 分钟时起了补审，审读自己可以跑到 25 分钟——再晚几分钟
        就越过这一跑的墙，收尾的快照提交一起没了（v9.0.27 ② 对深研各步做了「压到剩余墙时内」，审读漏了）。"""
        self._pkg("pk-a", "2026-12-20T00:00:00Z")

        class _B:
            def __init__(self, left):
                self.left, self.clamped = left, None

            def fits(self, need):
                return True

            def clamp(self, timeout_s):
                self.clamped = min(timeout_s, self.left)
                return self.clamped

        got = []
        whole = self._review_runner("pk-a", "审读结论：未发现实质问题\n" + "说明。" * 80 + "\n")[1]

        def spy(profile, prompt, timeout=900, note=""):
            got.append(timeout)
            return whole(profile, prompt, timeout, note)

        b = _B(1000)
        self.assertTrue(physics_review.review_topic("pk-a", runner=spy, budget=b)["ok"])
        self.assertEqual(got, [1000], "超时压到剩余墙时")
        b2 = _B(9000)
        physics_review.review_topic("pk-a", runner=spy, budget=b2, force=True)
        self.assertEqual(got[1], physics_review.REVIEW_TIMEOUT_S, "墙时够就用标称超时")
        physics_review.review_topic("pk-a", runner=spy, force=True)
        self.assertEqual(got[2], physics_review.REVIEW_TIMEOUT_S, "没有账本按标称值")


class TestDailyHooks(_Base):
    class _Budget:
        def __init__(self, left: float):
            self.left = left

        def fits(self, need):
            return self.left >= need

    def test_after_pass_review_gates_on_switch_and_wall_budget(self):
        self._pkg("pk-a", "2026-12-20T00:00:00Z")
        with mock.patch.object(daily, "_config", return_value={"physics_review_enabled": False}), \
                mock.patch.object(physics_review, "review_topic") as rt:
            self.assertEqual(daily._review_after_pass("pk-a", None), "")
            rt.assert_not_called()
        done = {"topic_id": "pk-a", "ok": True, "status": "ok", "fresh": True, "total": 2, "critical": 1}
        with mock.patch.object(daily, "_config", return_value={}), \
                mock.patch.object(physics_review, "review_topic", return_value=done) as rt:
            self.assertIn("留给后面的跑", daily._review_after_pass("pk-a", self._Budget(physics_review.REVIEW_ESTIMATE_S - 1)))
            rt.assert_not_called()
            b = self._Budget(physics_review.REVIEW_ESTIMATE_S)
            line = daily._review_after_pass("pk-a", b)
            rt.assert_called_once_with("pk-a", runner=None, locked=False, budget=b)   # 账本传下去：超时压到剩余墙时内
            self.assertIn("需核对 2 处", line)
            fn = lambda *a, **k: None  # noqa: E731
            daily._review_after_pass("pk-a", None, runner=fn, locked=True)
            self.assertEqual(rt.call_args.kwargs, {"runner": fn, "locked": True, "budget": None},
                             "runner 与「已持锁」原样传下去")
        with mock.patch.object(daily, "_config", return_value={}), \
                mock.patch.object(physics_review, "review_topic", return_value={"topic_id": "pk-a", "error": "审读未产出"}):
            self.assertEqual(daily._review_after_pass("pk-a", None), "物理审读未产出")

    def test_idle_run_reviews_the_stock_and_reports_it(self):
        self._pkg("pk-a", "2026-12-20T00:00:00Z")
        self._pkg("pk-b", "2026-12-21T00:00:00Z")
        done = {"topic_id": "pk-a", "ok": True, "status": "ok", "fresh": True, "total": 0,
                "verdict_line": "未发现实质问题"}
        with mock.patch.object(physics_review, "review_topic", return_value=done) as rt:
            res = daily.run_daily()                          # 队列为空 → 拿空闲补审
        self.assertEqual(rt.call_count, 2, "两个没审过的存量包都排到")
        self.assertIn("队列为空", res["skipped"])
        self.assertIn("物理审读 2 个", res["summary"], res)
        self.assertIn("未发现实质问题", res["summary"])
        with mock.patch.object(daily, "_config", return_value={"physics_review_fill": False}), \
                mock.patch.object(physics_review, "review_topic") as rt2:
            res = daily.run_daily()
        self.assertEqual(rt2.call_count, 0, "补审开关关着就不做")
        self.assertNotIn("reviews", res)

    def test_no_fill_when_budget_is_low_or_switched_off(self):
        with mock.patch.object(physics_review, "review_ready") as rr:
            self.assertEqual(daily._review_fill({"physics_review_fill": True}, self._Budget(10))["results"], [])
            self.assertEqual(daily._review_fill({"physics_review_fill": False}, None)["results"], [])
            self.assertEqual(daily._review_fill({"physics_review_enabled": False}, None)["results"], [])
            rr.assert_not_called()
        with mock.patch.object(physics_review, "review_ready", side_effect=RuntimeError("boom")):
            self.assertIn("error", daily._review_fill({}, None), "补审出错只记录，不抛")
        fn = lambda *a, **k: None  # noqa: E731
        with mock.patch.object(physics_review, "review_ready", return_value={"results": []}) as rr:
            daily._review_fill({}, None, runner=fn)
            rr.assert_called_once_with(limit=3, runner=fn, budget=None)      # 注入的 runner 贯通到补审

    def test_failed_fill_reviews_are_committed_and_explained(self):
        """v9.0.40 首夜：b 路两次补审都没出件，课题卡上的「审读未产出」记录悬到人工补提交；日志行只有
        「未产出 2 个」，原因得翻 critic 的会话库才知道。"""
        self._pkg("pk-a", "2026-12-20T00:00:00Z")
        self._pkg("pk-b", "2026-12-21T00:00:00Z")
        out = {"results": [{"topic_id": "pk-a", "error": "审读未产出：hermes agent 超时（2400s）"},
                           {"topic_id": "pk-b", "skipped": "课题正被另一进程处理，本次不审"}],
               "stopped_by_budget": False}
        with mock.patch.object(physics_review, "review_ready", return_value=out), \
                mock.patch.object(daily, "snapshot") as snap:
            res = daily._review_fill({}, None)
        self.assertEqual([c.args[0] for c in snap.commit_topics.call_args_list], [["pk-a"]],
                         "动过的课题（哪怕没出件）一并提交；锁忙跳过的没动过，不提交")
        self.assertIn("0/1 个出件", snap.commit_topics.call_args.args[1])
        line = daily._review_line(res)
        self.assertIn("物理审读 0 个", line)
        self.assertIn("未产出 1 个：pk-a 审读未产出：hermes agent 超时（2400s）", line, "原因写进日志行")
        half = {"results": [{"topic_id": "pk-c", "ok": True, "status": "partial", "fresh": True,
                             "verdict_line": "进行中（已核 3/6 项）"}]}
        self.assertIn("pk-c ◐ 审读未完成", daily._review_line(half), "未完成稿单独标出")


class TestOverviewYardstick(_Base):
    def test_overview_shows_review_and_rank_columns(self):
        d = overview.collect()
        fake = {"topic_id": "general-fake-20261223", "title": "假包", "stage": "ready", "passed": True,
                "failed": [], "problem": "p", "papers": 16, "chars": 10, "scheme_native": True,
                "refcheck": "一致 3/3", "arbitral": {"verdict": "pass", "fresh": True, "gaps": 0},
                "review": "⚠ 需核对 2 处（严重 1）", "rank": "2/3", "source": "daily-discovery",
                "created_at": "2026-12-23T00:00:00Z", "first_pass": True, "repaired": False, "related": []}
        d["ready"].append(fake)
        d["ready"].append(dict(fake, topic_id="general-fake-20261224", title="没出件的",
                               review="✗ 审读未产出", rank="—"))
        d["ready"].append(dict(fake, topic_id="general-fake-20261225", title="没写完的",
                               review="◐ 审读未完成", rank="—"))
        text = overview.render(d)
        for needle in ("| 审读 | 排行 |", "| 2/3 |", "需核对 2 处", "**质量标尺**",
                       "物理审读：已审 2 / 3（其中未写完 1），需核对 1 个", "相对排行：已排 1 / 3"):
            self.assertIn(needle, text)


if __name__ == "__main__":
    unittest.main()

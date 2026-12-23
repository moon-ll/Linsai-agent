# -*- coding: utf-8 -*-
"""v9.0.27「链路不阻塞」回归测试（自包含夹具，不从别的测试文件导入）。

覆盖四处曾把自动化卡住的地方：
  1. 墙内预算：3600s 的 cron 墙固定不可调，单包完整链实测 56–75 分钟——放不下的步骤不再起，
     worker 主动收尾并写「深研中断待续」，下一跑续研（不再被墙杀）。
  2. 步级在途标记：进程被打断时记着正在做哪一步；续跑把那一大步的半截产物归档重做，
     不再「文件在、够大」就当完成。
  3. 暂时性失败（API 错误 / 超时 / 断网）不消耗补齐次数，连败也不挂 needs_human。
  4. 输入端不断流：按日匀速、配额用尽仍提案留队、队列空时补位。

零 LLM / 零 hermes：runner 用 mock；数据域重定向到临时目录；workbench.json 一律打桩。
"""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest import mock

SCRIPTS = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SCRIPTS))

from topic_pipeline import (  # noqa: E402
    constants,
    daily,
    deep_research,
    discovery,
    registration,
    state as tstate,
)
from topic_pipeline.wall_budget import WallBudget  # noqa: E402


def _dead_pid() -> int:
    """一个确定已经退出的 pid（残留标记用它表示「进程已死」）。"""
    p = subprocess.Popen([sys.executable, "-c", "pass"])
    p.wait()
    return p.pid


class FakeBudget:
    """假墙内账本：只实现 deep_research / daily 用到的四个接口，剩余墙时由用例改。"""

    def __init__(self, remaining: float):
        self.remaining_value = float(remaining)

    def remaining(self) -> float:
        return self.remaining_value

    def fits(self, need_s: float) -> bool:
        return self.remaining_value >= float(need_s or 0.0)

    def clamp(self, timeout_s):
        if timeout_s is None:
            return max(1, int(self.remaining_value))
        return max(1, int(min(float(timeout_s), self.remaining_value)))

    def describe(self) -> str:
        return f"假账本剩 {self.remaining_value:.0f}s"


class FlowBase(unittest.TestCase):
    """公共基座：临时数据域 + 配置打桩（不读生产 workbench.json）。"""

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name) / "research_topics"
        self.root.mkdir(parents=True)
        self._orig_root = constants.TOPICS_ROOT
        constants.TOPICS_ROOT = self.root
        self.addCleanup(self._teardown)
        for mod in (daily, deep_research):
            patcher = mock.patch.object(mod, "_config" if mod is daily else "_cfg", return_value={})
            patcher.start()
            self.addCleanup(patcher.stop)
        # v9.0.35：物理审读的两个挂点在本文件整体停掉——本文件的 runner 都不认 critic，而审读开关的
        # 缺省值是开；在挂点层面停，用例整体改写 _config 也不会把它带回来（审读见 test_quality_yardstick）
        for name, ret in (("_review_after_pass", ""), ("_review_fill", {"results": []})):
            patcher = mock.patch.object(daily, name, return_value=ret)
            patcher.start()
            self.addCleanup(patcher.stop)
        env = mock.patch.dict(os.environ, {"LINSAI_NO_LLM": "1", "LINSAI_NO_HERMES": "1",
                                           # 回归进程用独立锁目录：不与真实 cron worker / 工作台争锁
                                           "LINSAI_LOCK_DIR": str(Path(self._tmp.name) / "locks")})
        env.start()
        self.addCleanup(env.stop)

    def _teardown(self):
        constants.TOPICS_ROOT = self._orig_root
        self._tmp.cleanup()

    # ------------------------------------------------------------ 夹具
    def _register(self, title="预算测试课题", slug="budget-probe",
                  problem="强场驱动的关联电子能否被谐波谱反演"):
        res = registration.register_question(
            title=title, problem=problem, source="test", slug=slug,
            knowledge_card="测试知识卡", related=[])
        self.assertTrue(res["registered"], res.get("reason"))
        return res["topic_id"]

    def _writer(self, topic_id: str, budget=None, after=None, fail_step=None):
        """写产物型 runner：每步落一个 ≥50 字节的产物；after(step) 在每步后改账本。"""

        def runner(profile, prompt, timeout=900):
            tdir = Path(tstate.topic_dir(topic_id))
            if fail_step and fail_step in (prompt or ""):
                return {"success": False, "output": "", "error": "hermes agent 超时（%ds）" % timeout,
                        "elapsed_s": float(timeout)}
            if profile == "researcher":
                p = tdir / "01_background" / "literature-map.md"
                p.parent.mkdir(parents=True, exist_ok=True)
                p.write_text("## 领域地图\n" + "强场驱动固体高次谐波的领域脉络。[ref:refA2026]\n" * 4,
                             encoding="utf-8")
            elif profile == "analyst":
                p = tdir / "02_problem" / "problem.md"
                p.parent.mkdir(parents=True, exist_ok=True)
                p.write_text("## 问题一句话陈述\n\n能否在实验上分离几何与分布两类贡献？\n", encoding="utf-8")
            elif "B4 主报告撰写" in prompt:
                (tdir / "research-report.md").write_text("# 课题主报告\n\n（一）立项依据\n\n论证。\n" * 3,
                                                       encoding="utf-8")
            elif "B5 补充材料撰写" in prompt:
                (tdir / "research-report-supplement.md").write_text("# 方法与实施指南\n\n原理—公式—实现。\n" * 3,
                                                                  encoding="utf-8")
            else:
                p = tdir / "03_scheme" / "scheme.md"
                p.parent.mkdir(parents=True, exist_ok=True)
                p.write_text("## S1 步骤一\n方法：偏振分辨谐波谱。\n判据：信噪比 > 3。\n" * 3, encoding="utf-8")
                bib = tdir / "04_references" / "references.bib"
                bib.parent.mkdir(parents=True, exist_ok=True)
                bib.write_text("@article{refA2026,\n  title={Demo A},\n  year={2026},\n  source = {KB页}\n}\n",
                               encoding="utf-8")
            if after is not None:
                after(prompt)
            return {"success": True, "output": "ok", "error": "", "elapsed_s": 0.1}

        return runner

    def _steps_of(self, dive):
        return [s["step"] for s in dive.get("steps_run") or []]


class TestWallBudget(FlowBase):
    """账本口径（纯函数，注入时钟）。"""

    def test_remaining_fits_clamp(self):
        now = {"t": 100.0}
        b = WallBudget(total_s=3600, safety_s=300, clock=lambda: now["t"])
        self.assertEqual(b.remaining(), 3300)
        self.assertTrue(b.fits(3300))
        self.assertFalse(b.fits(3301))
        self.assertFalse(b.expired())
        self.assertEqual(b.clamp(1800), 1800, "够用时不动单步超时")
        now["t"] = 100.0 + 3000.0
        self.assertEqual(b.clamp(1800), 300, "不够用时把单步超时压到剩余墙时")
        now["t"] = 100.0 + 3400.0
        self.assertTrue(b.expired())
        self.assertEqual(b.clamp(1800), 1, "用尽后给 1 秒，让调用方立刻超时收场")

    def test_disabled_budget_keeps_old_behavior(self):
        b = WallBudget(total_s=0)
        self.assertEqual(b.remaining(), float("inf"))
        self.assertTrue(b.fits(10 ** 9))
        self.assertFalse(b.expired())
        self.assertEqual(b.clamp(1800), 1800)
        self.assertIsNone(b.clamp(None))


class TestBudgetedDeepDive(FlowBase):
    """墙内预算：放不下的步骤不起，主动收尾写中断标记，下一跑续研。"""

    def test_stops_before_step_that_does_not_fit(self):
        tid = self._register()
        budget = FakeBudget(2500)

        def after(prompt):
            # background 跑完剩 1200（problem 600 放得下），problem 跑完剩 300（scheme 900 放不下）
            budget.remaining_value = 1200 if "B1 背景调研" in prompt else 300

        dive = deep_research.deep_dive(tid, runner=self._writer(tid, after=after), budget=budget)
        self.assertEqual(self._steps_of(dive), ["background", "problem", "scheme"])
        self.assertEqual(dive["gaps"], [], "主动收尾不是缺口")
        self.assertTrue(dive["success"])
        info = dive["interrupted"]
        self.assertEqual(info["reason"], "墙内预算用尽")
        self.assertEqual(info["pending"], ["scheme", "report", "supplement"])
        self.assertEqual(info["ran"], 2)
        rec = tstate.load_state()["topics"][tid]
        self.assertEqual(rec["deep_dive_interrupted"]["pending"], ["scheme", "report", "supplement"])
        self.assertEqual(rec.get("deep_dive_gaps", []), [], "待做步骤由中断标记带着，不是缺口")
        self.assertNotIn("deep_dive_running", rec, "正常收尾须清掉在途标记")
        # 队列认这个标记（否则包就成了队列不可见的僵尸）
        head = daily.queue_head(5)
        self.assertEqual([h["topic_id"] for h in head], [tid])
        self.assertIn("墙内预算", head[0]["why"])

    def test_next_run_resumes_and_clears_marker(self):
        tid = self._register()
        budget = FakeBudget(2500)

        def after(prompt):
            budget.remaining_value = 1200 if "B1 背景调研" in prompt else 300

        deep_research.deep_dive(tid, runner=self._writer(tid, after=after), budget=budget)
        # 下一跑：预算充足 → 补齐模式只做缺的步骤，走完整条链后清掉中断标记
        dive2 = deep_research.deep_dive(tid, runner=self._writer(tid), budget=FakeBudget(99999))
        self.assertEqual(self._steps_of(dive2),
                         ["background", "problem", "scheme", "report", "supplement"])
        self.assertNotIn("interrupted", dive2)
        self.assertTrue(dive2["success"])
        rec = tstate.load_state()["topics"][tid]
        self.assertNotIn("deep_dive_interrupted", rec)

    def test_step_cut_by_budget_archives_partial_and_is_not_a_gap(self):
        tid = self._register()
        # 剩 1200s：background（标称超时 1800s）被压到 1200s，agent 写到一半就被掐断
        budget = FakeBudget(1200)

        def half_writer(profile, prompt, timeout=900):
            tdir = Path(tstate.topic_dir(tid))
            p = tdir / "01_background" / "literature-map.md"
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text("## 领域地图\n写了一半……\n" * 3, encoding="utf-8")
            return {"success": False, "output": "", "error": f"hermes agent 超时（{timeout}s）",
                    "elapsed_s": float(timeout)}

        dive = deep_research.deep_dive(tid, runner=half_writer, budget=budget)
        self.assertEqual(dive["gaps"], [], "被预算掐断不计缺口（不消耗补齐次数）")
        info = dive["interrupted"]
        self.assertEqual(info["reason"], "步骤被墙内预算掐断")
        self.assertEqual(info["pending"], ["background", "problem", "scheme", "report", "supplement"])
        tdir = Path(tstate.topic_dir(tid))
        self.assertFalse((tdir / "01_background" / "literature-map.md").exists(), "半截产物不得留在原位")
        archived = list((tdir / "_attempts").glob("*/01_background/literature-map.md"))
        self.assertEqual(len(archived), 1, "半截产物归档不删除")
        self.assertIn("写了一半", archived[0].read_text(encoding="utf-8"))
        rec = tstate.load_state()["topics"][tid]
        self.assertNotIn("background", rec.get("gap_repair_counts", {}))

    def test_interrupted_step_gets_whole_budget(self):
        """上一跑被打断的那一步不受「放不放得下」限制——它是队首最该做的事。"""
        tid = self._register()
        with tstate.state_lock():
            d = tstate.load_state()
            tstate.upsert_topic(d, tid, {"stage": "kickoff",
                                         "deep_dive_running": {"at": "2026-12-16T00:00:00Z",
                                                               "pid": _dead_pid(), "step": "background"}})
            tstate.save_state(d)
        tdir = Path(tstate.topic_dir(tid))
        (tdir / "01_background").mkdir(parents=True, exist_ok=True)
        (tdir / "01_background" / "literature-map.md").write_text("## 领域地图\n半截……\n" * 3, encoding="utf-8")
        # 剩余墙时 500s < background 的典型耗时 1000s，但它是被打断的那一步 → 照起
        dive = deep_research.deep_dive(tid, runner=self._writer(tid), budget=FakeBudget(500))
        first = dive["steps_run"][0]
        self.assertEqual(first["step"], "background")
        self.assertIn("上次被打断", first.get("skipped", ""))
        self.assertEqual(first.get("archived"), ["01_background/literature-map.md"])
        self.assertIn("强场驱动固体高次谐波", (tdir / "01_background" / "literature-map.md").read_text(encoding="utf-8"),
                      "重做后的产物是完整的")

    def test_live_pid_marker_is_left_alone(self):
        tid = self._register()
        with tstate.state_lock():
            d = tstate.load_state()
            tstate.upsert_topic(d, tid, {"stage": "kickoff",
                                         "deep_dive_running": {"at": "2026-12-16T00:00:00Z",
                                                               "pid": os.getpid(), "step": "background"}})
            tstate.save_state(d)
        self.assertEqual(deep_research._interrupted_step(tid), "", "pid 还活着 = 本机正在深研，不动它的产物")


class TestTransientFailures(FlowBase):
    """接口抖动不消耗补齐次数，连败也不挂 needs_human。"""

    def test_three_transient_failures_never_park_the_package(self):
        tid = self._register()

        def flaky(profile, prompt, timeout=900):
            return {"success": False, "output": "", "error": "API 错误特征命中: API call failed", "elapsed_s": 0.1}

        for _ in range(3):
            dive = deep_research.deep_dive(tid, runner=flaky)
            self.assertEqual(dive["gaps"], ["background"])
        rec = tstate.load_state()["topics"][tid]
        self.assertEqual(rec.get("gap_repair_counts", {}), {}, "暂时性失败不进补齐次数")
        self.assertEqual(rec["transient_gap_counts"]["background"], 3)
        self.assertFalse(rec.get("needs_human", False), "基础设施抖动不得把包挂给人")
        self.assertEqual(daily.queue_head(5)[0]["topic_id"], tid, "缺口照记，队列下一跑续研")

    def test_content_gap_still_counts(self):
        """runner 成功但没写产物 = 内容缺口，照旧计次（连败会挂 needs_human）。"""
        tid = self._register()

        def empty(profile, prompt, timeout=900):
            return {"success": True, "output": "ok", "error": "", "elapsed_s": 0.1}

        for _ in range(3):
            deep_research.deep_dive(tid, runner=empty)
        rec = tstate.load_state()["topics"][tid]
        self.assertEqual(rec["gap_repair_counts"]["background"], 3)
        self.assertTrue(rec.get("needs_human", False))


class TestDailyWallBudget(FlowBase):
    """worker 层：墙时见底就不再碰剩下的课题，收尾照常提交。"""

    def test_exhausted_budget_skips_everything_untouched(self):
        tids = [self._register(title="预算见底课题甲", slug="budget-out-a",
                               problem="强场下载流子分布能否被角分辨光电子谱直接成像"),
                self._register(title="预算见底课题乙", slug="budget-out-b",
                               problem="莫尔超晶格的层间激子能否用瞬态谐波标定")]
        with mock.patch.object(daily, "_config",
                               return_value={"daily_wall_s": 1, "daily_wall_safety_s": 0,
                                             "daily_fill_budget": False}):
            res = daily.run_daily(runner=self._writer(tids[0]))
        self.assertTrue(res["success"])
        self.assertEqual(res["processed"], 0)
        self.assertTrue(all(r.get("skipped") for r in res["results"]), res["summary"])
        self.assertIn("墙内预算见底", res["summary"])
        data = tstate.load_state()
        for tid in tids:
            rec = data["topics"][tid]
            self.assertEqual(rec["stage"], "questions", "没碰过的候选不许被搬进 kickoff")
            self.assertNotIn("last_worker_at", rec, "没处理过就不写触碰时间（不占队首）")
        self.assertIn("snapshot_commit", res, "收尾照常走快照提交")

    def test_wall_zero_disables_budget(self):
        tid = self._register()
        with mock.patch.object(daily, "_config",
                               return_value={"daily_wall_s": 0, "daily_fill_budget": False,
                                             "auto_repair_enabled": False}):
            res = daily.run_daily(runner=self._writer(tid), gate=False)
        self.assertEqual(res["processed"], 1)
        self.assertNotIn("wall_budget", res)

    def test_starved_item_keeps_its_place_in_the_queue(self):
        """补位拉进来却一步没跑成的课题不算「被触碰」——下一跑仍排最前。

        2026-12-19 实测（修复前）：补位课题记了触碰时间，排序落到刚跑完那一项后面，
        floquet-02 的 supplement 因此拖了四跑才补上。
        """
        a = self._register(title="先跑一步的课题", slug="starve-a",
                           problem="强场下载流子分布能否被角分辨光电子谱直接成像")
        b = self._register(title="被挤后的课题", slug="starve-b",
                           problem="莫尔超晶格的层间激子能否用瞬态谐波标定")
        # 排队顺序按 created_at（都没被触碰过）：a 排前、b 排后；真实队列里两者都早于本次运行，
        # 同一秒注册会按 ID 破平局，所以这里显式给两个不同的注册时间。
        with tstate.state_lock():
            d = tstate.load_state()
            tstate.upsert_topic(d, a, {"created_at": "2026-12-19T00:00:00Z"})
            tstate.upsert_topic(d, b, {"created_at": "2026-12-19T01:00:00Z"})
            tstate.save_state(d)
        budget = FakeBudget(5000)

        def after(prompt):
            if "B1 背景调研" in prompt:
                budget.remaining_value = 400        # a 跑完 background 后只剩 400s

        res = daily.run_daily(runner=self._writer(a, after=after), gate=False, budget=budget)
        by_tid = {r["topic_id"]: r for r in res["results"]}
        self.assertEqual(by_tid[a]["deep_dive"]["interrupted"]["ran"], 1, "a 跑成了一步")
        self.assertEqual(by_tid[b]["deep_dive"]["interrupted"]["ran"], 0, "b 一步没跑成")
        data = tstate.load_state()
        self.assertTrue(data["topics"][a].get("last_worker_at"), "跑过一步的照常记触碰")
        self.assertNotIn("last_worker_at", data["topics"][b], "饿死的还原触碰时间")
        self.assertEqual(data["topics"][b].get("budget_starved"), 1)
        self.assertEqual([h["topic_id"] for h in daily.queue_head(5)], [b, a],
                         "下一跑 b 排最前（它一步都没跑成，不是它的错）")


class TestParallelLanes(FlowBase):
    """v9.0.35 两路并行：撞到另一路正在处理的课题就跳过、接着做下一个（每课题锁跨进程互斥）。"""

    def test_lane_skips_a_topic_held_by_another_lane_and_takes_the_next(self):
        held = self._register(title="被 a 路占着的课题", slug="lane-held",
                              problem="甲课题：谐波谱能否读出瞬态关联强度")
        nxt = self._register(title="留给 b 路的课题", slug="lane-next",
                             problem="乙课题：圆二色信号能否读出自旋织构")
        seen = []

        def runner(profile, prompt, timeout=900):
            seen.append(profile)
            return {"success": True, "output": "ok", "error": "", "elapsed_s": 0.1}

        with tstate.topic_lock(held, blocking=False):          # a 路正持有队首课题的锁
            with mock.patch.object(daily, "_config", return_value={"daily_fill_budget": False,
                                                                    "auto_repair_enabled": False}):
                res = daily.run_daily(runner=runner, gate=False)
        by_id = {r["topic_id"]: r for r in res["results"]}
        self.assertIn("正被另一进程处理", by_id[held].get("skipped", ""), res["summary"])
        self.assertIn("deep_dive", by_id[nxt], "b 路接着做了下一个课题: %s" % res["summary"])
        self.assertTrue(seen, "确实起了 agent 步骤")
        self.assertEqual(len(res["results"]), 2, "跳过一次、补位一次，不空转也不打转")


class TestHermesDeadlines(FlowBase):
    """双时钟超时：标称超时与墙钟硬顶都收得掉进程（sleep 当替身，不碰真实 hermes）。"""

    def test_nominal_timeout_kills_process_group(self):
        from topic_pipeline import hermes_runner
        t0 = hermes_runner.time.time()
        rc, out, err, timed_out = hermes_runner._run_with_deadlines(
            [sys.executable, "-c", "import time; time.sleep(30)"], dict(os.environ), ".", timeout=1, poll_s=0.2)
        self.assertEqual(timed_out, "timeout")
        self.assertLess(hermes_runner.time.time() - t0, 10, "1 秒的超时不能等满 30 秒")

    def test_wall_clock_cap_fires_even_when_nominal_is_long(self):
        from topic_pipeline import hermes_runner
        rc, out, err, timed_out = hermes_runner._run_with_deadlines(
            [sys.executable, "-c", "import time; time.sleep(30)"], dict(os.environ), ".",
            timeout=600, hard_wall_s=0.5, poll_s=0.2)
        self.assertEqual(timed_out, "wall")

    def test_normal_exit_is_untouched(self):
        from topic_pipeline import hermes_runner
        rc, out, err, timed_out = hermes_runner._run_with_deadlines(
            [sys.executable, "-c", "print('ok')"], dict(os.environ), ".", timeout=10, poll_s=0.2)
        self.assertEqual((rc, out.strip(), timed_out), (0, "ok", ""))


class TestDiscoveryFlow(FlowBase):
    """输入端不断流：按日匀速 / 配额用尽仍提案 / 队列空时补位。"""

    NOW = datetime(2026, 11, 27, 1, 5, tzinfo=timezone.utc)
    NEXT_DAY = datetime(2026, 11, 28, 1, 5, tzinfo=timezone.utc)

    def _papers(self):
        inp = Path(self._tmp.name) / "memory" / "weekend-input"
        inp.mkdir(parents=True, exist_ok=True)

        def on(i):
            return {"source_id": f"paper:on{i}", "keywords": ["HHG", "moire"],
                    "title": f"Solid-state high harmonic generation in a moire superlattice driven by strong fields {i}",
                    "core": f"Paper {i} reports attosecond dynamics of high harmonic generation in moire superlattices.",
                    "summary": "Attosecond strong-field dynamics of high harmonic generation.",
                    "path": f"knowledge/raw/papers/on{i}.md"}

        (inp / "summaries-2026-11-26-r1.json").write_text(
            json.dumps({"summaries": [on(1), on(2)]}), encoding="utf-8")
        (inp / "summaries-2026-11-20.json").write_text(json.dumps({"summaries": [on(3)]}), encoding="utf-8")
        return inp

    def _cand(self, title, question, keywords):
        return {"title": title, "question": question,
                "evidence": ["paper:on1", "paper:on2", "paper:on3"], "closest_topic_id": "none",
                "difference": f"现有课题都没有涉及{title[:10]}，本候选聚焦这一空白，与既有工作路径不同。",
                "rationale": "三篇文献给出了互补证据，但都未做统一读出方案。",
                "keywords": keywords}

    def _four(self):
        return [self._cand("莫尔超晶格强场谐波的阿秒读出", "莫尔超晶格能否用高次谐波读出强场阿秒动力学？",
                           ["moire", "attosecond"]),
                self._cand("能谷极化的线偏振泵浦写入", "线偏振强场泵浦能否写入能谷极化并读出？",
                           ["valley", "pump"]),
                self._cand("相干声子对谐波产率的调制", "相干声子能否调制固体高次谐波产率？",
                           ["phonon", "coherence"]),
                self._cand("Keldysh 交叉区隧穿通道定标", "Keldysh 交叉区隧穿通道占比能否全光定标？",
                           ["keldysh", "tunneling"])]

    @staticmethod
    def _runner(out):
        return lambda system, user, timeout=240: out

    def _set_created(self, topic_id: str, iso: str) -> None:
        """把注册时间改到用例的「当天」——配额按 created_at 的自然周 / 自然日计数，
        而真实注册写的是系统当前时间（用例的 now 是固定日期）。"""
        with tstate.state_lock():
            d = tstate.load_state()
            tstate.upsert_topic(d, topic_id, {"created_at": iso})
            tstate.save_state(d)

    def test_daily_pacing_spreads_weekly_quota(self):
        cfg = {"discovery_weekly_quota": 3, "discovery_daily_quota": 2, "discovery_backlog_quota": 0}
        inp = self._papers()
        with mock.patch.object(daily, "_config", return_value=cfg):
            day1 = discovery.run(runner=self._runner({"candidates": self._four()}), now=self.NOW, input_dir=inp)
            self.assertEqual(len(day1["registered"]), 2, "周配额 3 不再一天注册完：每日上限 2")
            self.assertEqual(len(day1["deferred"]), 2, "其余留队，不丢弃")
            for r in day1["registered"]:
                self._set_created(r["topic_id"], "2026-11-27T01:05:00Z")
            day2 = discovery.run(runner=self._runner({"candidates": []}), now=self.NEXT_DAY, input_dir=inp)
            self.assertEqual(len(day2["registered"]), 1, "次日先来后到放行，周余量只剩 1")
            self.assertEqual(day2["deferred_pending"], 1)

    def test_proposes_and_defers_when_quota_is_exhausted(self):
        cfg = {"discovery_weekly_quota": 0, "discovery_backlog_quota": 0}
        inp = self._papers()
        seen = []
        with mock.patch.object(daily, "_config", return_value=cfg):
            res = discovery.run(runner=lambda s, u, timeout=240: (seen.append(1), {"candidates": self._four()})[1],
                                now=self.NOW, input_dir=inp)
        self.assertEqual(len(seen), 1, "配额用尽仍跑那一次 LLM")
        self.assertEqual(res["registered"], [])
        self.assertEqual(len(res["deferred"]), 4, "合格候选全部留队")
        q = json.loads((self.root / "_audit" / "discovery-deferred.json").read_text(encoding="utf-8"))
        self.assertEqual(len(q), 4)

    def test_backlog_fills_an_empty_worker_queue(self):
        cfg = {"discovery_weekly_quota": 0, "discovery_backlog_quota": 3}
        inp = self._papers()
        with mock.patch.object(daily, "_config", return_value=cfg):
            res = discovery.run(runner=self._runner({"candidates": self._four()}), now=self.NOW, input_dir=inp)
        self.assertEqual(len(res["backlog_registered"]), 3, "队列空 → 用补位配额放行（每周 3 个）")
        tids = [r["topic_id"] for r in res["backlog_registered"]]
        self.assertEqual(len(tids), 3, "补位配额每周 3 个")
        for tid in tids:
            self._set_created(tid, "2026-11-27T01:05:00Z")
        data = tstate.load_state()
        for tid in tids:
            self.assertTrue(data["topics"][tid].get("discovery_backlog"), "补位候选要打标记（周补位配额按它计数）")
        self.assertEqual(discovery.backlog_left(data, self.NOW, 3), 0, "本周补位配额用完")
        with mock.patch.object(daily, "_config", return_value=cfg):
            self.assertEqual(discovery.quota_left(data, self.NOW, weekly_quota=3, daily_quota=0), 3,
                             "补位注册的 3 个不占周配额（v9.0.32）")
        q = json.loads((self.root / "_audit" / "discovery-deferred.json").read_text(encoding="utf-8"))
        self.assertEqual(len(q), 1, "放行 3 个，剩 1 个留队")

    def test_backlog_registration_does_not_use_weekly_quota(self):
        """补位注册不占周配额（v9.0.32）。此前 quota_left 把带补位标记的候选也计入：worker 空转时
        补位放行的那几个反而把当周常规配额吃掉（2026-12-21 实测 5 → 4）。"""
        data = {"topics": {
            "general-regular-20261127": {"source": discovery.SOURCE, "created_at": "2026-11-27T01:05:00Z"},
            "general-backlog-20261127": {"source": discovery.SOURCE, "created_at": "2026-11-27T01:05:00Z",
                                         "discovery_backlog": True},
        }}
        cfg = {"discovery_weekly_quota": 3, "discovery_daily_quota": 2}
        with mock.patch.object(daily, "_config", return_value=cfg):
            self.assertEqual(discovery.quota_left(data, self.NOW, weekly_quota=3, daily_quota=0), 2,
                             "周配额只数常规注册：3 − 1")
            self.assertEqual(discovery.quota_left(data, self.NOW), 1,
                             "按日上限同理只数常规注册：min(3 − 1, 2 − 1)")
            self.assertEqual(discovery.backlog_left(data, self.NOW, backlog_quota=3), 2,
                             "补位配额按标记另计：3 − 1")

    def test_backlog_off_or_queue_busy_registers_nothing(self):
        inp = self._papers()
        with mock.patch.object(daily, "_config",
                               return_value={"discovery_weekly_quota": 0, "discovery_backlog_quota": 0}):
            res = discovery.run(runner=self._runner({"candidates": self._four()}), now=self.NOW, input_dir=inp)
        self.assertEqual(res["backlog_registered"], [], "补位配额 0 = 关")
        # 队列里有候选（worker 有活干）→ 不动补位配额
        self._register(title="已在队列里的候选", slug="queue-busy", problem="队列里这个候选能否被深研")
        with mock.patch.object(daily, "_config",
                               return_value={"discovery_weekly_quota": 0, "discovery_backlog_quota": 3}):
            res2 = discovery.run(runner=self._runner({"candidates": self._four()}), now=self.NEXT_DAY, input_dir=inp)
        self.assertEqual(res2["backlog_registered"], [], "worker 有活干时不补位（不额外花钱）")

    def _deferred_item(self, i: int) -> dict:
        rows = [("莫尔激子层间弛豫的瞬态谐波标定", "强场驱动下莫尔激子的层间弛豫能否用瞬态高次谐波标定？"),
                ("交变磁体自旋劈裂的太赫兹全光翻转", "交变磁体的自旋劈裂能否由圆偏振太赫兹场全光翻转？"),
                ("拓扑边缘态对固体谐波产额的贡献", "拓扑边缘态对固体高次谐波产额的贡献能否与体态分离？")]
        title, question = rows[i]
        return {"title": title, "question": question,
                "evidence": ["paper:on1", "paper:on2", "paper:on3"], "closest_topic_id": "",
                "rationale": "三篇文献给出了互补证据，但都未做统一读出方案。",
                "difference": f"现有课题都没有涉及{title[:8]}，本候选聚焦这一空白，与既有工作路径不同。",
                "slug": f"deferred-{i}",
                "deferred_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                "evidence_records": [{"source_id": f"paper:on{j}", "title": f"Paper {j}",
                                      "path": f"knowledge/raw/papers/on{j}.md", "summary": "强场超快动力学。",
                                      "keywords": ["HHG"]} for j in (1, 2, 3)]}

    def test_retry_when_first_pass_yields_nothing(self):
        """首轮全被硬规则拒收 → 带拒收原因再问一次（v9.0.29）。

        2026-12-21 实测：5 个提议全部因「evidence 含清单外的 source_id」被拒，当天输入端零产出。
        """
        inp = self._papers()
        calls = []
        good = self._cand("莫尔超晶格强场谐波的阿秒读出", "莫尔超晶格能否用高次谐波读出强场阿秒动力学？",
                          ["moire", "attosecond"])
        bad = self._cand("清单外文献的候选", "清单外文献支撑的方向能否被谐波读出？", ["moire"])
        bad["evidence"] = ["paper:on1", "paper:on2", "paper:ghost"]

        def runner(system, user, timeout=240):
            calls.append(user)
            return {"candidates": [bad]} if len(calls) == 1 else {"candidates": [good]}

        with mock.patch.object(daily, "_config",
                               return_value={"discovery_weekly_quota": 3, "discovery_daily_quota": 2,
                                             "discovery_backlog_quota": 0}):
            res = discovery.run(runner=runner, now=self.NOW, input_dir=inp)
        self.assertEqual(len(calls), 2, "首轮 0 产出 → 重试一次")
        self.assertIn("上一轮你的候选全部被拒", calls[1], "重试提示词带拒收原因")
        self.assertIn("清单外", calls[1])
        self.assertEqual(len(res["registered"]), 1, res)
        self.assertTrue(res["retry"]["attempted"])
        self.assertEqual(res["retry"]["registered"], 1)

    def test_no_retry_when_something_qualified(self):
        inp = self._papers()
        calls = []

        def runner(system, user, timeout=240):
            calls.append(user)
            return {"candidates": self._four()}

        with mock.patch.object(daily, "_config",
                               return_value={"discovery_weekly_quota": 3, "discovery_daily_quota": 2,
                                             "discovery_backlog_quota": 0}):
            res = discovery.run(runner=runner, now=self.NOW, input_dir=inp)
        self.assertEqual(len(calls), 1, "有合格候选就不重试（不多花那次调用）")
        self.assertNotIn("retry", res)

    def test_retry_can_be_switched_off(self):
        inp = self._papers()
        calls = []
        bad = self._cand("清单外文献的候选", "清单外文献支撑的方向能否被谐波读出？", ["moire"])
        bad["evidence"] = ["paper:on1", "paper:on2", "paper:ghost"]

        def runner(system, user, timeout=240):
            calls.append(user)
            return {"candidates": [bad]}

        with mock.patch.object(daily, "_config",
                               return_value={"discovery_weekly_quota": 3, "discovery_daily_quota": 2,
                                             "discovery_retry_on_empty": False}):
            res = discovery.run(runner=runner, now=self.NOW, input_dir=inp)
        self.assertEqual(len(calls), 1, "开关关掉就不重试")
        self.assertEqual(res["registered"], [])

    def test_quota_week_and_day_follow_local_time(self):
        """周 / 日边界按本地时间算（v9.0.29）：07:05 本地跑在 UTC 前一日 23:05，按 UTC 算永远落在上一周。"""
        tz = datetime.now().astimezone().tzinfo
        now = datetime(2026, 12, 21, 8, 30, tzinfo=tz)                    # 本地周一 08:30
        created = (now - timedelta(hours=1)).astimezone(timezone.utc)     # 本地 07:30（UTC+8 下是周日 23:30）
        with tstate.state_lock():
            d = tstate.load_state()
            tstate.upsert_topic(d, "general-local-week-20261221",
                                {"title": "本地周一早上注册的候选", "stage": "questions",
                                 "source": "daily-discovery",
                                 "created_at": created.strftime("%Y-%m-%dT%H:%M:%SZ"), "related": []})
            tstate.save_state(d)
        with mock.patch.object(daily, "_config",
                               return_value={"discovery_weekly_quota": 3, "discovery_daily_quota": 2}):
            self.assertEqual(discovery.quota_left(tstate.load_state(), now), 1,
                             "本地同一天注册 1 个 → 周余 2、日余 1 → 1（按 UTC 算会把它算进上一周，误报 2）")

    def test_worker_fills_an_empty_queue_from_deferred(self):
        """队列空 + 顺延队列有货 → worker 当场补位一条（同一个每周补位配额，成本上限不变）。

        2026-12-20 实测：问题发现每天只在 07:05 跑，队列在下午被消化空后，9 条顺延候选只能干等。
        """
        (self.root / "_audit").mkdir(parents=True, exist_ok=True)
        (self.root / "_audit" / "discovery-deferred.json").write_text(
            json.dumps([self._deferred_item(i) for i in range(3)], ensure_ascii=False), encoding="utf-8")

        def noop_runner(profile, prompt, timeout=900):
            return {"success": True, "output": "", "error": "", "elapsed_s": 0.1}

        with mock.patch.object(daily, "_config",
                               return_value={"discovery_backlog_quota": 3, "auto_repair_enabled": False}):
            res = daily.run_daily(runner=noop_runner, gate=False)
        self.assertEqual(len(res["results"]), 1, res.get("summary") or res.get("skipped"))
        tid = res["results"][0]["topic_id"]
        rec = tstate.load_state()["topics"][tid]
        self.assertTrue(rec.get("discovery_backlog"), "补位候选要打标记")
        self.assertEqual(rec["stage"], "kickoff")
        q = json.loads((self.root / "_audit" / "discovery-deferred.json").read_text(encoding="utf-8"))
        self.assertEqual(len(q), 2, "每次至多补 1 条，其余留给后面的跑")

    def test_worker_does_not_fill_when_queue_is_busy(self):
        (self.root / "_audit").mkdir(parents=True, exist_ok=True)
        (self.root / "_audit" / "discovery-deferred.json").write_text(
            json.dumps([self._deferred_item(0)], ensure_ascii=False), encoding="utf-8")
        self._register(title="队列里已有候选", slug="worker-busy", problem="队列里这个候选能否被深研")
        with mock.patch.object(daily, "_config", return_value={"discovery_backlog_quota": 3}):
            self.assertEqual(discovery.backlog_fill(max_items=1), [], "worker 有活干时不补位")
        q = json.loads((self.root / "_audit" / "discovery-deferred.json").read_text(encoding="utf-8"))
        self.assertEqual(len(q), 1, "顺延队列原样不动")


class TestWorkerCadence(unittest.TestCase):
    """v9.0.35 每日深研 3 跑 → 6 跑、问题发现一天两次，每个时刻两路并行——
    cron 清单自身的一致性与并发槽位（零 LLM、不碰 hermes、不碰生产数据域）。"""

    @staticmethod
    def _minutes(schedule):
        minute, hour, *_rest = schedule.split()
        return int(hour) * 60 + int(minute)

    def test_six_worker_runs_are_an_hour_apart_and_all_expected_by_the_monitor(self):
        from topic_pipeline import cron
        import workbench_monitor
        jobs = {name: schedule for name, schedule, *_ in cron.V8_CRON_JOBS}
        self.assertEqual(len(cron.DAILY_WORKER_SLOTS), 6)
        starts = []
        for name, schedule, *_ in cron.DAILY_WORKER_SLOTS:
            self.assertEqual(jobs.get(name), schedule, "a 路时刻须原样进安装清单")
            self.assertEqual(schedule.split()[2:], ["*", "*", "*"], "每日 job 的表达式须是「分 时 * * *」")
            starts.append(self._minutes(schedule))
        starts.sort()
        # cron 脚本墙 3600s：两跑起点至少隔 60 分钟（含跨午夜），否则后一跑会撞上前一跑的墙
        gaps = [b - a for a, b in zip(starts, starts[1:])] + [starts[0] + 1440 - starts[-1]]
        self.assertTrue(all(g >= 60 for g in gaps), (starts, gaps))
        self.assertEqual(jobs["lc-topic-discover-pm"], "40 20 * * *")
        # 监控的期望表必须覆盖安装清单里的每一个 job：漏了，新 job 没装时没人报；多了，装好之前天天误报
        self.assertTrue({name for name, *_ in cron.V8_CRON_JOBS} <= set(workbench_monitor.V8_CRON_EXPECTED),
                        set(name for name, *_ in cron.V8_CRON_JOBS) - set(workbench_monitor.V8_CRON_EXPECTED))
        for name in cron.DAILY_WORKER_JOBS + ("lc-topic-discover", "lc-topic-discover-pm"):
            self.assertIn("topic_pipeline.py", cron.JOB_COMMANDS[name])

    def test_b_lane_starts_five_minutes_after_its_a_lane(self):
        """b 路错后 5 分钟：a 路先把队首课题的每课题锁拿到手，b 路排到时看见锁忙就取下一个。"""
        from topic_pipeline import cron
        jobs = {name: schedule for name, schedule, *_ in cron.V8_CRON_JOBS}
        wrappers = {wrapper for _name, _schedule, wrapper, _comment in cron.V8_CRON_JOBS}
        self.assertEqual(len(cron.DAILY_WORKER_JOBS), 12, "六个时刻 × 两路")
        for name, schedule, wrapper, _comment in cron.DAILY_WORKER_SLOTS:
            self.assertEqual(self._minutes(jobs[f"{name}-b"]) - self._minutes(jobs[name]), 5, name)
            self.assertIn(wrapper.replace(".sh", "_b.sh"), wrappers, "b 路有自己的 wrapper 与日志")
        self.assertEqual(cron._shift("30 2 * * *", 5), "35 2 * * *")
        self.assertEqual(cron._shift("0 6 * * *", 5), "5 6 * * *")

    def test_second_lane_takes_the_second_slot_and_a_third_is_skipped(self):
        """并发槽位：第二路拿 topic-daily-2 照常运行；槽位用满时跳过（不算失败）；
        daily_workers 缺省 / 写坏 = 1，行为与旧版一致（一把 topic-daily 锁）。"""
        import shutil
        from common import file_lock
        from topic_pipeline import daily
        lock_dir = tempfile.mkdtemp(prefix="lc-test-locks-")
        self.addCleanup(shutil.rmtree, lock_dir, True)
        self.assertEqual(daily._worker_slots({}), ["topic-daily"])
        self.assertEqual(daily._worker_slots({"daily_workers": "abc"}), ["topic-daily"])
        self.assertEqual(daily._worker_slots({"daily_workers": 0}), ["topic-daily"])
        self.assertEqual(daily._worker_slots({"daily_workers": 2}), ["topic-daily", "topic-daily-2"])
        with mock.patch.dict(os.environ, {"LINSAI_LOCK_DIR": lock_dir}), \
                mock.patch.object(daily, "_run_daily", return_value={"success": True, "ran": True}) as run:
            two = {"daily_workers": 2}
            with file_lock("topic-daily", blocking=False):          # a 路在跑
                with mock.patch.object(daily, "_config", return_value=two):
                    self.assertTrue(daily.run_daily().get("ran"), "第二路拿到第二个槽，照常运行")
                    self.assertEqual(run.call_count, 1)
                    with mock.patch.object(daily, "_config", return_value={}):
                        skipped = daily.run_daily()
                    self.assertIn("跳过", skipped.get("skipped", ""), skipped)
                    self.assertTrue(skipped.get("success"), "跳过不是失败")
                    self.assertEqual(run.call_count, 1, "并发上限 1：a 路在跑，后来者跳过")
            with file_lock("topic-daily", blocking=False), file_lock("topic-daily-2", blocking=False):
                with mock.patch.object(daily, "_config", return_value=two):
                    skipped = daily.run_daily()
                self.assertIn("2 个并发槽位", skipped.get("skipped", ""), skipped)
                self.assertEqual(run.call_count, 1, "两个槽都占着：第三路跳过")


if __name__ == "__main__":
    unittest.main()

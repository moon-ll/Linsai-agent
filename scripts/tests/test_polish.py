# -*- coding: utf-8 -*-
"""v9.0.36 精修轮回归测试：把判官留给通过包的建议用起来（限一轮，改坏了回滚）。

背景：出口仲裁 pass 的包，判官常同时留几条「不阻塞开工的改进」——此前没有任何环节去用它们。
这里验证：① 哪些包算「可以精修」；② 改完仍达标 → 保留；③ 不再达标（复审 weak / fail / 未判、机械
不过）→ 原稿放回、这一轮的复审报告作废、状态还原，包回到精修前达标的样子；④ 没产出 / 没改动 / 接口
故障 / 改到一半超时各自怎么记；⑤ 中途被杀后的自愈；⑥ 每日 worker 的接入：排在真正的返工之后、墙时
放不下就延后、摘要行、审读留到精修之后；⑦ CLI 与总览。

本文件自包含（夹具内置），不从别的测试文件导入夹具（原因见 test_native_formats._FixtureBase）。
运行：
    python3 -m unittest scripts.tests.test_polish
零 LLM 零 hermes（mock runner + 双重安全网），零生产写入（临时数据域、隔离锁目录）。
"""
from __future__ import annotations

import contextlib
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

SCRIPTS = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SCRIPTS))

from topic_pipeline import (  # noqa: E402
    acceptance,
    arbiter,
    assemble,
    cli,
    constants,
    daily,
    deep_research,
    hermes_runner,
    migration,
    overview,
    physics_review,
    polish,
    registration,
    state as tstate,
)

_SUGGESTIONS = ["预期结果一节可补一句数值范围", "补充材料 §2 的参数表建议给出处"]
_POLISH_LINE = "精修：按建议补充的论证段。"
_PROBLEM_REL = "02_problem/problem.md"
_SCHEME_REL = "03_scheme/scheme.md"
_REPORT_REL = "research-report.md"
_SUPP_REL = "research-report-supplement.md"

_PROBLEM = (
    "## 问题一句话陈述\n\n能否在实验上分离贝里曲率偶极贡献。\n\n"
    "**判定性说明**：本问题有三值答案——能分离（谐波圆二色符号翻转）/ 仅热效应（符号不翻转但产额随温度变化）/ "
    "无差异；三支互斥且由同一组偏振分辨谐波测量区分，因此可判定。\n\n"
    "## 为什么是这个问题（现状与空白）\n\n"
    "静态贝里曲率偶极已在输运测量中被反复证实，但其非平衡光学的可分离性仍无定论：既有工作要么把光场当作只带"
    "热学效应的标量源，要么只在平衡态线性响应区讨论几何贡献。强场驱动下载流子分布完全脱离费米-狄拉克统计，"
    "几何与分布两类贡献在这一区间如何交织，是当前文献没有覆盖的空白；而偏振分辨谐波谱恰好是唯一能把两者分开的"
    "实验通道。若能分离，将为二维材料的几何光学响应建立第一个非平衡标尺；若不能分离，则说明现行几何光学框架"
    "在强场区间需要修正——两个方向的答案都有明确的科学价值，且所需样品、装置与测量链路在现有实验室条件下均可"
    "实现；同时，分离几何与分布两类贡献也是谐波谱反演唯一解的前提——这一前提在既有文献的实验参数区间内从未被"
    "检验，正是本课题要补的一环，也是后续方法路线选择的依据。相关样品生长、泵浦-探测装置与偏振分辨谱仪在本领域"
    "实验室均属成熟配置。\n\n"
    "## 新颖性对照（差异点）\n\n"
    "1. 与既有工作差异一：既有工作只讨论静态贝里曲率偶极，本课题关注非平衡分布。\n"
    "2. 差异二：本课题用偏振分辨谐波谱，方法路径与既有输运测量不同。\n"
    "3. 差异三：以谐波圆二色性符号翻转为判据，判据口径不同。\n\n"
    "## 可检验判据\n\n- [V] 谐波圆二色性符号翻转\n- [P] 判据阈值 0.1\n- [D] 待标定\n"
)

_SCHEME = (
    "".join(
        f"## S{i} 步骤{i}\n方法：{m}（[ref:refA2026]）。\n输入：样本。\n输出：数据。\n"
        f"判据：信噪比 > 3。\n工作量：{i} 周。\n\n"
        for i, m in enumerate(["样品表征", "光路搭建", "谐波采集", "数据分析"], 1))
    + "## 里程碑\n\n## 首月路线\n先做 S1。\n\n## 风险与备选\nfallback 换样品。\n\n"
    + "## 预期结果与成功图景\n\n预期在 S2 起观察到谐波圆二色符号随入射螺旋度翻转，符号翻转幅度 ≥ 0.1 且 "
    "Welch t 检验 p < 0.05；S3 三次重复测量的翻转曲线彼此一致（相关系数 ≥ 0.9）。成功图景：得到可重复的 "
    "符号翻转曲线并据此反演偶极贡献大小（相对误差 ≤ 15%）。失败情形：无显著翻转（p ≥ 0.05）或信噪比 < 3 "
    "被噪声淹没——此时降级为产额比值判据并复核光路稳定性。\n\n"
    + "## 启动阅读路线\n\n### 背景入门\n- 贝里曲率偶极的非平衡光学基础 [ref:refA2026]\n"
    + "### 方法与实现\n- 偏振分辨谐波谱计算方法 [ref:refB2026]\n- 圆二色信号提取与统计检验 [ref:refC2026]\n"
    + "### 结果分析与对照\n- 既有静态输运测量对照 [ref:refA2026]\n\n"
    + "## 前置要求\n- 知识背景：贝里曲率与高次谐波产生基础（先读背景入门组文献）\n"
    + "- 工具与环境：Python 数值计算环境、DFT 计算套件\n"
)

_BIB = ("@article{refA2026,\n  title={Demo A},\n  year={2026},\n  source = {KB页}\n}\n"
        "@article{refB2026,\n  title={Demo B},\n  year={2026},\n  source = {KB页}\n}\n"
        "@article{refC2026,\n  title={Demo C},\n  year={2026},\n  source = {KB页}\n}\n")

_ERRORS = {"timeout": "hermes agent 超时（1500s）",
           "api": "API 错误特征命中: 网络错误: connection reset by peer",
           "crash": "hermes agent 异常退出（exit 2）"}


def _judge(suggestions=None, verdict="pass", gaps=None, raw=None):
    """复审判官的替身：缺省 pass、不留建议；raw 给定时原样返回（不成形的输出）。"""
    def fn(system, user):
        if raw is not None:
            return raw
        return {"verdict": verdict, "scores": {k: 5 for k in arbiter._DIMS}, "gaps": gaps or [],
                "suggestions": suggestions or [], "reason": "可开工"}
    return fn


class _Budget:
    """假墙内账本：只实现 polish / daily 用到的三个接口。"""

    def __init__(self, left):
        self.left = float(left)

    def fits(self, need):
        return self.left >= float(need or 0)

    def describe(self):
        return f"假账本剩 {self.left:.0f}s"


def _dead_pid() -> int:
    p = subprocess.Popen([sys.executable, "-c", "pass"])
    p.wait()
    return p.pid


class _Base(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name) / "research_topics"
        self.root.mkdir(parents=True)
        self._orig_root = constants.TOPICS_ROOT
        self._orig_legacy = migration.LEGACY_ROOT
        constants.TOPICS_ROOT = self.root
        migration.LEGACY_ROOT = Path(self._tmp.name) / "legacy_proposals"
        migration.LEGACY_ROOT.mkdir(parents=True)
        for s in ("drafts", "optimizing", "pending_review", "archived"):
            (migration.LEGACY_ROOT / s).mkdir()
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
        # 回归保险丝会让出口仲裁门「关着」；精修要靠复审把关，门关着就不做——这里按生产的样子把门打开，
        # 判官一律用注入的替身
        gate = mock.patch.object(arbiter, "exit_gate_on", return_value=True)
        gate.start()
        self.addCleanup(gate.stop)
        from topic_pipeline import refcheck as _refcheck
        for p in (mock.patch.object(_refcheck, "http_get_text", return_value=("error", "")),
                  mock.patch.object(_refcheck, "cache_path",
                                    return_value=Path(self._tmp.name) / "refcheck-cache.json")):
            p.start()
            self.addCleanup(p.stop)

    def _teardown(self):
        constants.TOPICS_ROOT = self._orig_root
        migration.LEGACY_ROOT = self._orig_legacy
        self._tmp.cleanup()

    # ------------------------------------------------------------ 夹具
    @staticmethod
    def _dive_runner(topic_id):
        """写产物型 runner（五步齐全，满足十三项验收口径）。"""

        def runner(profile, prompt, timeout=900):
            tdir = Path(tstate.topic_dir(topic_id))
            if profile == "researcher":
                bg = tdir / "01_background"
                bg.mkdir(parents=True, exist_ok=True)
                (bg / "literature-map.md").write_text(
                    "## 领域地图\n固体 HHG 走向 [[固体HHG]] 与 [[贝里曲率]] 应用。\n"
                    + "".join(f"### 文献 N{i} (20{25 + i % 2})\n要点 [[知识页{i}]] 数值 1.2 eV。\n"
                              f"[ref:{'refA2026' if i % 2 == 0 else 'refB2026'}]\n\n" for i in range(16)),
                    encoding="utf-8")
                for i in range(16):
                    (bg / f"note-{i}.md").write_text(
                        f"笔记 {i}：arXiv:26{i:02d}.12345（2026 年）关键结论。[[知识页{i}]]\n" * 3,
                        encoding="utf-8")
            elif profile == "analyst":
                pr = tdir / "02_problem"
                pr.mkdir(parents=True, exist_ok=True)
                (pr / "problem.md").write_text(_PROBLEM, encoding="utf-8")
            elif "B4 主报告撰写" in prompt:
                (tdir / _REPORT_REL).write_text(
                    "# 课题主报告\n\n## 立项依据\n" + "论证内容。" * 120 + "\n", encoding="utf-8")
            elif "B5 补充材料撰写" in prompt:
                (tdir / _SUPP_REL).write_text(
                    "# 补充材料\n\n## 理论基座\n" + "方法公式与实现步骤。" * 120 + "\n", encoding="utf-8")
            else:
                sc = tdir / "03_scheme"
                ref = tdir / "04_references"
                sc.mkdir(parents=True, exist_ok=True)
                ref.mkdir(parents=True, exist_ok=True)
                (sc / "scheme.md").write_text(_SCHEME, encoding="utf-8")
                (ref / "references.bib").write_text(_BIB, encoding="utf-8")
            return {"success": True, "output": "ok", "error": "", "elapsed_s": 0.1}

        return runner

    def _ready_pkg(self, slug="polish-a", suggestions=_SUGGESTIONS,
                   problem="甲课题：谐波谱能否读出瞬态关联强度") -> str:
        """走真流程做出一个达标的包：注册 → 五步深研（mock）→ 组装 → 自检 → 出口仲裁 pass（带建议）。"""
        res = registration.register_question(
            title=f"精修测试 {slug}", slug=slug, source="test", problem=problem,
            knowledge_card="测试知识卡", related=[])
        self.assertTrue(res["registered"], res.get("reason"))
        tid = res["topic_id"]
        deep_research.deep_dive(tid, runner=self._dive_runner(tid))
        assemble.assemble_report(tid)
        chk = acceptance.check_topic(tid, gate=True, llm_fn=_judge(suggestions))
        self.assertTrue(chk["verdict"]["exit_passed"], chk)
        self.assertEqual(tstate.get_topic(tstate.load_state(), tid)["stage"], "ready")
        return tid

    @staticmethod
    def _polish_runner(tid, seen, mode="edit"):
        """精修替身（一次 writer 会话）。mode：
        "edit" = 方案主报告与两份交付各追加一行（跨文件）；"same" = 什么都不写（没改动）；
        "api" / "timeout" / "crash" = 什么都没写就报错；"edit_then_timeout" = 改了方案主报告之后超时。"""

        def runner(profile, prompt, timeout=900, note=""):
            seen.append((profile, prompt, note))
            if mode in _ERRORS:
                return {"success": False, "output": "", "elapsed_s": float(timeout), "error": _ERRORS[mode]}
            if mode == "same":
                return {"success": True, "output": "ok", "error": "", "elapsed_s": 0.1}
            tdir = Path(tstate.topic_dir(tid))

            def append(rel):
                p = tdir / rel
                p.write_text(p.read_text(encoding="utf-8") + "\n\n" + _POLISH_LINE + "\n", encoding="utf-8")
            if mode == "edit_then_timeout":
                append(_SCHEME_REL)
                return {"success": False, "output": "", "elapsed_s": float(timeout), "error": _ERRORS["timeout"]}
            for rel in (_SCHEME_REL, _REPORT_REL, _SUPP_REL):
                append(rel)
            (tdir / "05_review").mkdir(exist_ok=True)
            (tdir / polish.NOTE_REL).write_text("处理说明\n", encoding="utf-8")
            return {"success": True, "output": "ok", "error": "", "elapsed_s": 0.1}

        return runner

    @staticmethod
    def _rec(tid):
        return tstate.load_state()["topics"][tid]

    def _digest(self, tid):
        return arbiter._scheme_digest(Path(tstate.topic_dir(tid)))

    def _texts(self, tid):
        """可改文稿 + 问题定位的现行内容。"""
        d = Path(tstate.topic_dir(tid))
        return {rel: (d / rel).read_text(encoding="utf-8")
                for rel in polish.TARGETS + (_PROBLEM_REL,) if (d / rel).exists()}

    def _assert_restored(self, tid, before):
        self.assertEqual(self._texts(tid), before, "所有原稿逐字放回，问题定位始终没动")


class TestEligibility(_Base):
    def test_pass_with_suggestions_is_eligible_exactly_once(self):
        tid = self._ready_pkg()
        st = polish.status(tid)
        self.assertTrue(st["eligible"], st)
        self.assertEqual(st["suggestions"], list(_SUGGESTIONS))
        self.assertEqual(polish.why(tid), "精修：判官留了 2 条建议未处理")
        self.assertEqual(polish.candidates(), [tid])
        self.assertEqual(daily._ready_rework_why(tid, self._rec(tid)), "精修：判官留了 2 条建议未处理")
        with tstate.state_lock():
            data = tstate.load_state()
            tstate.upsert_topic(data, tid, {"polish_rounds": 1})
            tstate.save_state(data)
        self.assertEqual(polish.status(tid)["reason"], "精修轮已用完")
        self.assertEqual(polish.why(tid), "")
        self.assertEqual(daily._ready_rework_why(tid, self._rec(tid)), "", "精修过的包不再进返工列")

    def test_ineligible_cases(self):
        tid = self._ready_pkg()
        plain = self._ready_pkg(slug="polish-plain", suggestions=[], problem="乙课题：圆二色信号能否读出自旋织构")
        self.assertEqual(polish.status(plain)["reason"], "判官没有留建议")
        with mock.patch.object(daily, "_config", return_value={"polish_enabled": False}):
            self.assertIn("未启用", polish.status(tid)["reason"])
        # 稿子改过 → 仲裁结论过期：那是「复仲裁」的事，不是精修
        (Path(tstate.topic_dir(tid)) / _REPORT_REL).write_text("改过的主报告", encoding="utf-8")
        self.assertIn("过期", polish.status(tid)["reason"])
        self.assertEqual(daily._ready_rework_why(tid, self._rec(tid)), "返工：仲裁结论过期（文本改过）")
        tid2 = self._ready_pkg(slug="polish-b", problem="丙课题：莫尔超晶格能否读出瞬态关联强度")
        with tstate.state_lock():
            data = tstate.load_state()
            tstate.upsert_topic(data, tid2, {"needs_human": True})
            tstate.save_state(data)
        self.assertIn("needs_human", polish.status(tid2)["reason"])
        self.assertEqual(daily._ready_rework_why(tid2, self._rec(tid2)), "", "挂起的包不进队列")
        tid3 = self._ready_pkg(slug="polish-c", problem="丁课题：瞬态自旋织构能否被圆二色读出")
        with mock.patch.object(acceptance, "check_topic", return_value={"verdict": {"passed": False}}):
            self.assertIn("机械验收", polish.status(tid3)["reason"])

    def test_closed_gate_means_not_eligible(self):
        tid = self._ready_pkg()
        with mock.patch.object(arbiter, "exit_gate_on", return_value=False):
            self.assertIn("仲裁门关着", polish.status(tid)["reason"])
        self.assertEqual(polish.status("no-such-topic")["reason"], "不在 ready 阶段")
        self.assertEqual(polish.run("no-such-topic")["error"], "不在 ready 阶段")


class TestPolishRun(_Base):
    def test_kept_when_the_judge_still_passes(self):
        tid = self._ready_pkg()
        before = self._texts(tid)
        seen = []
        with mock.patch.object(acceptance, "record_arbitration", wraps=acceptance.record_arbitration) as rec_arb:
            res = polish.run(tid, runner=self._polish_runner(tid, seen), llm_fn=_judge(), gate=True)
        self.assertEqual(res["status"], "kept", res)
        self.assertTrue(res["ok"])
        after = self._texts(tid)
        self.assertEqual({k: v.replace("\n\n" + _POLISH_LINE + "\n", "") for k, v in after.items()}, before,
                         "在原稿末尾改，其余原样")
        self.assertEqual(after[_PROBLEM_REL], before[_PROBLEM_REL], "问题定位不动")
        self.assertEqual(res["changed"], [_SCHEME_REL, _REPORT_REL, _SUPP_REL])
        self.assertEqual([n for _p, _m, n in seen], ["精修"], "用途标记进计量账本")
        self.assertEqual(seen[0][0], "writer")
        prompt = seen[0][1]
        for needle in ("不是返工", "· 建议 1：预期结果一节可补一句数值范围", "· 建议 2：补充材料 §2 的参数表建议给出处",
                       "不许改 `02_problem/problem.md`", "不要整篇重写", "不要删**正文里已有的", "本次限时 30 分钟", polish.NOTE_REL,
                       "【规范 · 课题主报告】", "【规范 · 方法学补充材料】"):
            self.assertIn(needle, prompt)
        base = Path(tstate.topic_dir(tid)) / "_attempts" / res["stamp"]
        for rel in polish.TARGETS:                        # 原稿备份在 pre-polish/，精修稿生效
            if rel in before:
                self.assertEqual((base / "pre-polish" / rel).read_text(encoding="utf-8"), before[rel])
        rec = self._rec(tid)
        self.assertEqual((rec["polish_rounds"], rec["polish"]["status"], rec["polish"]["n"]), (1, "kept", 2))
        self.assertEqual(rec["polish"]["after"]["verdict"], "pass")
        self.assertEqual(rec["arbitration"]["verdict"], "pass")
        self.assertNotIn("optimize_queued_at", rec)
        self.assertNotIn("arbitral_repair_counts", rec, "精修不计入优化队列的轮数")
        self.assertNotIn("polish_running", rec, "在途标记收尾即清")
        self.assertEqual(arbiter.latest_record(tid)["report"], res["report"], "现在算数的是精修后的复审")
        self.assertEqual(rec_arb.call_count, 1)
        card = (Path(tstate.topic_dir(tid)) / "topic-card.md").read_text(encoding="utf-8")
        self.assertIn("✓ 精修保留", card)
        self.assertEqual(polish.one_line(res),
                         "✓ 精修保留：2 条建议已落实，复审 pass（六维合计 30 → 30；"
                         "改了 scheme.md、research-report.md、research-report-supplement.md）")

    def test_rolled_back_when_the_judge_returns_weak(self):
        tid = self._ready_pkg()
        before = self._texts(tid)
        before_digest = self._digest(tid)
        before_report = arbiter.latest_record(tid)["report"]
        # 复审 weak 会把包写进优化队列——回滚必须把这一笔也撤掉
        res = polish.run(tid, runner=self._polish_runner(tid, []), gate=True,
                         llm_fn=_judge(verdict="weak", gaps=["S2 判据的分母未写明"]))
        self.assertEqual(res["status"], "rolled_back", res)
        self.assertIn("复审 weak（1 条意见）", res["why"])
        self._assert_restored(tid, before)
        self.assertEqual(self._digest(tid), before_digest)
        base = Path(tstate.topic_dir(tid)) / "_attempts" / res["stamp"]
        for rel in res["changed"]:                        # 精修稿留底，没有删
            self.assertIn(_POLISH_LINE, (base / "polished" / rel).read_text(encoding="utf-8"))
        data = json.loads((self.root / "_audit" / res["report"]).read_text(encoding="utf-8"))
        self.assertTrue(data["voided"], "这一轮的复审报告作废")
        self.assertIn("精修轮回滚", data["voided_reason"])
        self.assertEqual(arbiter.latest_record(tid)["report"], before_report, "算数的回到精修前那一次 pass")
        rec = self._rec(tid)
        self.assertEqual(rec["arbitration"]["verdict"], "pass")
        self.assertEqual(rec["arbitral_gaps"], [])
        self.assertNotIn("optimize_queued_at", rec, "不因精修被判 weak 而进优化队列")
        self.assertEqual(rec.get("deep_dive_gaps"), [], "回滚不给达标的包留下缺口")
        self.assertEqual((rec["polish_rounds"], rec["polish"]["status"]), (1, "rolled_back"))
        self.assertTrue(res["rollback"]["verified"])
        self.assertEqual(daily._ready_rework_why(tid, rec), "", "回滚后不再进队列")
        row = next(r for r in overview.collect()["ready"] if r["topic_id"] == tid)
        self.assertTrue(row["passed"], "回滚后仍是达标包")
        self.assertEqual(row["polish"], "⚠ 回滚（2 条建议）")
        self.assertIn("⚠ 精修回滚", (Path(tstate.topic_dir(tid)) / "topic-card.md").read_text(encoding="utf-8"))

    def test_rolled_back_when_mechanical_checks_fail(self):
        tid = self._ready_pkg()
        before = self._texts(tid)
        orig = acceptance.check_topic
        judge = mock.MagicMock(return_value={})

        def fake_check(topic_id, dry_run=False, **kw):
            if dry_run:
                return orig(topic_id, dry_run=True, **kw)
            return {"success": True, "topic_id": topic_id, "verdict": {"passed": False, "gaps": ["G4"]}}
        with mock.patch.object(acceptance, "check_topic", side_effect=fake_check):
            res = polish.run(tid, runner=self._polish_runner(tid, []), llm_fn=judge, gate=True)
        self.assertEqual(res["status"], "rolled_back")
        self.assertEqual(res["why"], "机械验收不过：G4")
        judge.assert_not_called()
        self._assert_restored(tid, before)
        self.assertEqual(self._rec(tid)["arbitration"]["verdict"], "pass")

    def test_rolled_back_when_the_judge_is_unavailable(self):
        tid = self._ready_pkg()
        before = self._texts(tid)
        res = polish.run(tid, runner=self._polish_runner(tid, []), gate=True, llm_fn=_judge(raw="这不是 JSON"))
        self.assertEqual(res["status"], "rolled_back", res)
        self.assertIn("复审未判", res["why"])
        self._assert_restored(tid, before)
        rec = self._rec(tid)
        self.assertEqual(rec["arbitration"]["verdict"], "pass")
        self.assertNotIn("unjudged_transient", rec)
        self.assertEqual(rec["polish_rounds"], 1, "稿子改过了、复审没判成：这一轮算用掉，不反复重做")

    def test_partial_edit_judged_by_its_artifacts(self):
        """agent 改到一半超时：以产物为准——复审仍 pass 就保留，被退回就整套放回。"""
        tid = self._ready_pkg(slug="partial-a")
        res = polish.run(tid, runner=self._polish_runner(tid, [], mode="edit_then_timeout"), gate=True, llm_fn=_judge())
        self.assertEqual(res["status"], "kept", res)
        self.assertEqual(res["changed"], [_SCHEME_REL])
        self.assertIn("超时", res["error"])
        tid2 = self._ready_pkg(slug="partial-b", problem="乙课题：圆二色信号能否读出自旋织构")
        before2 = self._texts(tid2)
        res2 = polish.run(tid2, runner=self._polish_runner(tid2, [], mode="edit_then_timeout"), gate=True,
                          llm_fn=_judge(verdict="fail", gaps=["证据不足"]))
        self.assertEqual(res2["status"], "rolled_back", res2)
        self._assert_restored(tid2, before2)

    def test_unchanged_draft_consumes_the_round_without_judging(self):
        tid = self._ready_pkg()
        before = self._texts(tid)
        judge = mock.MagicMock(return_value={})
        res = polish.run(tid, runner=self._polish_runner(tid, [], mode="same"), llm_fn=judge, gate=True)
        self.assertEqual(res["status"], "unchanged", res)
        judge.assert_not_called()
        self._assert_restored(tid, before)
        self.assertEqual(self._rec(tid)["polish_rounds"], 1)
        self.assertFalse((Path(tstate.topic_dir(tid)) / "_attempts").exists(),
                         "没改动就撤掉备份——_attempts/ 的存在会被总览当成「修复过」")
        self.assertIn("○ 精修未改变内容", polish.one_line(res))

    def test_no_output_leaves_everything_alone(self):
        """agent 什么都没写：原稿分毫未动、没有留下缺口、没进优化队列——达标的包还是达标的包。"""
        tid = self._ready_pkg()
        before = self._texts(tid)
        res = polish.run(tid, runner=self._polish_runner(tid, [], mode="crash"), gate=True,
                         llm_fn=mock.MagicMock(return_value={}))
        self.assertEqual(res["status"], "failed", res)
        self._assert_restored(tid, before)
        rec = self._rec(tid)
        self.assertEqual((rec["arbitration"]["verdict"], rec.get("deep_dive_gaps"), rec["polish_rounds"]),
                         ("pass", [], 1), "异常退出算用掉这一轮，但不留下任何缺口")
        self.assertNotIn("polish_running", rec)
        self.assertFalse((Path(tstate.topic_dir(tid)) / "_attempts").exists(), "没改动，备份撤掉")
        self.assertTrue(polish.one_line(res).startswith("✗ 精修未产出"))

    def test_timeout_counts_as_transient(self):
        tid = self._ready_pkg(slug="timeout-a", problem="乙课题：圆二色信号能否读出自旋织构")
        before = self._texts(tid)
        res = polish.run(tid, runner=self._polish_runner(tid, [], mode="timeout"), gate=True,
                         llm_fn=mock.MagicMock(return_value={}))
        self.assertEqual(res["status"], "transient", res)
        self._assert_restored(tid, before)
        rec = self._rec(tid)
        self.assertEqual((rec.get("polish_rounds", 0), rec["polish_transient"], rec.get("deep_dive_gaps")),
                         (0, 1, []), "超时按接口故障计：不消耗轮数、不留下缺口")

    def test_transient_failure_is_retried_but_only_twice(self):
        tid = self._ready_pkg()
        runner = self._polish_runner(tid, [], mode="api")
        res = polish.run(tid, runner=runner, gate=True)
        self.assertEqual(res["status"], "transient", res)
        rec = self._rec(tid)
        self.assertEqual((rec.get("polish_rounds", 0), rec["polish_transient"]), (0, 1), "接口故障不消耗轮数")
        self.assertTrue(polish.status(tid)["eligible"])
        polish.run(tid, runner=runner, gate=True)
        self.assertIn("不再自动重试", polish.status(tid)["reason"])
        self.assertEqual(polish.candidates(), [])

    def test_budget_lock_and_dry_run(self):
        tid = self._ready_pkg()
        seen = []
        runner = self._polish_runner(tid, seen)
        dry = polish.run(tid, runner=runner, dry_run=True)
        self.assertEqual(dry["opinions"], list(_SUGGESTIONS))
        self.assertEqual(polish.run(tid, runner=runner, budget=_Budget(polish.POLISH_ESTIMATE_S - 1)).get("deferred"),
                         "墙内预算放不下精修，留给下一跑")
        self.assertEqual(seen, [], "干跑与延后都不派活")
        self.assertFalse((Path(tstate.topic_dir(tid)) / "_attempts").exists())
        with tstate.topic_lock(tid, blocking=False):
            self.assertIn("正被另一进程处理", polish.run(tid, runner=runner).get("skipped", ""))
            self.assertEqual(polish.run(tid, runner=runner, locked=True, gate=True, llm_fn=_judge())["status"],
                             "kept", "调用方已持锁时复用它（flock 不可重入）")
        self.assertEqual([n for _p, _m, n in seen], ["精修"])

    def test_polish_writer_timeout_is_capped_by_the_wall_budget(self):
        """v9.0.42：起步估算 35 → 15 分钟（实测一次 3–6 分钟）之后，writer 的超时必须按剩余墙时压——
        否则剩 16 分钟起的精修可以自己跑 30 分钟，越过这一跑的收尾提交。"""
        got = []

        class _B:
            def __init__(self, left):
                self.left = left

            def fits(self, need):
                return True

            def clamp(self, timeout_s):
                return min(timeout_s, self.left)

            def describe(self):
                return "假账本"

        tid = self._ready_pkg(slug="cap-run", problem="课题癸：瞬态自旋织构能否由高次谐波圆二色读出")
        inner = self._polish_runner(tid, [])

        def spy(profile, prompt, timeout=900, note=""):
            got.append(timeout)
            return inner(profile, prompt, timeout, note)

        res = polish.run(tid, runner=spy, gate=True, llm_fn=_judge(), budget=_B(780))
        self.assertEqual((res["status"], got), ("kept", [780]), "超时压到剩余墙时")
        tid2 = self._ready_pkg(slug="cap-run2", problem="课题子：谐波谱能否读出莫尔超晶格的瞬态关联强度")
        inner2 = self._polish_runner(tid2, [])

        def spy2(profile, prompt, timeout=900, note=""):
            got.append(timeout)
            return inner2(profile, prompt, timeout, note)

        res2 = polish.run(tid2, runner=spy2, gate=True, llm_fn=_judge(), budget=_Budget(3000))
        self.assertEqual((res2["status"], got[1]), ("kept", polish.POLISH_TIMEOUT_S), "账本没有 clamp 就按标称值")


class TestInterruptedPolish(_Base):
    def _leave_interrupted(self, tid, pid):
        tdir = Path(tstate.topic_dir(tid))
        stamp = "20261223T150000Z"
        polish._backup(tdir, stamp)
        (tdir / _REPORT_REL).write_text("改到一半的稿子", encoding="utf-8")
        with tstate.state_lock():
            data = tstate.load_state()
            tstate.upsert_topic(data, tid, {"polish_running": {"at": tstate._now(), "pid": pid, "stamp": stamp}})
            tstate.save_state(data)
        return stamp

    def test_dead_process_means_roll_back_before_queueing(self):
        tid = self._ready_pkg(slug="heal-a")
        before = self._texts(tid)
        self._leave_interrupted(tid, _dead_pid())
        self.assertNotEqual(self._digest(tid), self._rec(tid)["arbitration"]["digest"],
                         "自愈之前确实处在「稿子改过」的状态")
        self.assertTrue(polish.heal_interrupted(tid))
        self._assert_restored(tid, before)
        self.assertNotIn("polish_running", self._rec(tid))
        # 排队入口自己也会自愈：不必等谁先调 heal
        self._leave_interrupted(tid, _dead_pid())
        self.assertEqual(daily._ready_rework_why(tid, self._rec(tid)), "精修：判官留了 2 条建议未处理")
        self._assert_restored(tid, before)
        self.assertIn("原稿已放回", (Path(tstate.topic_dir(tid)) / "topic-card.md").read_text(encoding="utf-8"))

    def test_live_process_is_left_alone(self):
        tid = self._ready_pkg(slug="heal-b", problem="乙课题：圆二色信号能否读出自旋织构")
        self._leave_interrupted(tid, os.getpid())
        self.assertFalse(polish.heal_interrupted(tid))
        self.assertEqual((Path(tstate.topic_dir(tid)) / _REPORT_REL).read_text(encoding="utf-8"),
                         "改到一半的稿子", "另一路正在精修：不动它")
        self.assertIn("polish_running", self._rec(tid))
        plain = self._ready_pkg(slug="heal-c", problem="丙课题：莫尔超晶格能否读出瞬态关联强度")
        self.assertFalse(polish.heal_interrupted(plain), "没有在途标记时什么都不做")


class TestDailyHooks(_Base):
    def test_queue_puts_polish_after_real_rework(self):
        a = self._ready_pkg(slug="hook-a", problem="甲课题：谐波谱能否读出瞬态关联强度")
        b = self._ready_pkg(slug="hook-b", problem="乙课题：圆二色信号能否读出自旋织构")
        (Path(tstate.topic_dir(b)) / _SCHEME_REL).write_text(_SCHEME + "\n改动。\n", encoding="utf-8")
        head = daily.queue_head(1, ready_limit=1)
        self.assertEqual([i["topic_id"] for i in head], [b], "真正的返工排前面")
        self.assertFalse(head[0].get("polish"))
        head2 = daily.queue_head(1, ready_limit=2)
        self.assertEqual([i["topic_id"] for i in head2], [b, a])
        self.assertTrue(head2[1]["polish"])
        self.assertTrue(head2[1]["rework"])
        self.assertEqual(head2[1]["why"], "精修：判官留了 2 条建议未处理")

    def test_daily_run_polishes_and_reports(self):
        tid = self._ready_pkg(slug="hook-run")
        seen = []
        cfg = {"daily_fill_budget": False, "daily_workers": 1, "physics_review_enabled": False}
        with mock.patch.object(daily, "_config", return_value=cfg), \
                mock.patch.object(daily, "snapshot") as snap:
            snap.commit_topics.return_value = {"ok": True, "skipped": "测试"}
            out = daily.run_daily(runner=self._polish_runner(tid, seen), llm_fn=_judge(), gate=True)
        r = out["results"][0]
        self.assertEqual(r["polish"]["status"], "kept", out)
        self.assertEqual(out["processed"], 1)
        self.assertIn("✓ 精修保留：2 条建议已落实，复审 pass", out["summary"])
        self.assertEqual([n for _p, _m, n in seen], ["精修"], "精修不重跑深研")
        self.assertEqual(self._rec(tid)["stage"], "ready")

    def test_daily_defers_polish_when_the_wall_is_short_without_touching(self):
        tid = self._ready_pkg(slug="hook-run2", problem="乙课题：圆二色信号能否读出自旋织构")
        with tstate.state_lock():
            data = tstate.load_state()
            tstate.upsert_topic(data, tid, {"last_worker_at": "2026-12-20T00:00:00Z"})
            tstate.save_state(data)
        seen = []
        cfg = {"daily_fill_budget": False, "daily_workers": 1, "physics_review_enabled": False}
        # 墙时够起一步（≥ 300 秒）、不够起一次精修（< 1800 秒）
        with mock.patch.object(daily, "_config", return_value=cfg), \
                mock.patch.object(daily, "_make_budget", return_value=_Budget(600)), \
                mock.patch.object(daily, "snapshot") as snap:
            snap.commit_topics.return_value = {"ok": True, "skipped": "测试"}
            out = daily.run_daily(runner=self._polish_runner(tid, seen), llm_fn=_judge(), gate=True)
        r = out["results"][0]
        self.assertIn("留给下一跑", r.get("skipped", ""), out)
        self.assertTrue(r["budget_starved"])
        self.assertEqual(seen, [], "没派活")
        self.assertEqual(self._rec(tid)["last_worker_at"], "2026-12-20T00:00:00Z", "延后不算触碰，下一跑仍排最前")
        self.assertTrue(daily._stalled([r]))

    def test_daily_counts_a_failed_polish_as_run_failure_but_not_a_rollback(self):
        tid = self._ready_pkg(slug="hook-run3", problem="丙课题：莫尔超晶格能否读出瞬态关联强度")
        cfg = {"daily_fill_budget": False, "daily_workers": 1, "physics_review_enabled": False}
        with mock.patch.object(daily, "_config", return_value=cfg), \
                mock.patch.object(daily, "snapshot") as snap:
            snap.commit_topics.return_value = {"ok": True, "skipped": "测试"}
            out = daily.run_daily(runner=self._polish_runner(tid, [], mode="crash"), llm_fn=_judge(), gate=True)
        self.assertEqual(out["results"][0]["polish"]["status"], "failed", out)
        self.assertIn("精修：", out["run_failed"][0]["error"])
        self.assertEqual(daily._ready_rework_why(tid, self._rec(tid)), "", "失败后不再进队列，也没有被改成别的返工")
        tid2 = self._ready_pkg(slug="hook-run4", problem="丁课题：瞬态自旋织构能否被圆二色读出")
        with mock.patch.object(daily, "_config", return_value=cfg), \
                mock.patch.object(daily, "snapshot") as snap:
            snap.commit_topics.return_value = {"ok": True, "skipped": "测试"}
            out2 = daily.run_daily(runner=self._polish_runner(tid2, []), gate=True,
                                   llm_fn=_judge(verdict="fail", gaps=["证据不足"]))
        self.assertEqual(out2["results"][0]["polish"]["status"], "rolled_back", out2)
        self.assertNotIn("run_failed", out2, "回滚不是运行失败")
        self.assertIn("⚠ 精修回滚", out2["summary"])

    def test_daily_cli_survives_entries_without_a_dive_record(self):
        """2026-12-24 实况：两路 worker 都在收尾打印处崩（KeyError: 'deep_dive'）——精修项的结果里没有
        深研记录（做成、延后都一样），而 `--daily` 的逐条打印直接下标。数据已在崩溃前提交，但每一路都以
        非 0 退出收场。此前用例只走到 run_daily，没走到 cli.main 的收尾。"""
        cfg = {"daily_fill_budget": False, "daily_workers": 1, "physics_review_enabled": False}
        real = daily.run_daily

        def via_cli(runner, *extra):
            with contextlib.ExitStack() as st:
                st.enter_context(mock.patch.object(daily, "_config", return_value=cfg))
                snap = st.enter_context(mock.patch.object(daily, "snapshot"))
                snap.commit_topics.return_value = {"ok": True, "skipped": "测试"}
                st.enter_context(mock.patch.object(
                    daily, "run_daily",
                    side_effect=lambda dry_run=False: real(dry_run=dry_run, runner=runner, llm_fn=_judge(), gate=True)))
                for p in extra:
                    st.enter_context(p)
                out = io.StringIO()
                with contextlib.redirect_stdout(out):
                    rc = cli.main(["--daily"])
            return rc, out.getvalue()

        kept = self._ready_pkg(slug="hook-cli", problem="课题庚：瞬态关联强度能否由谐波谱读出")
        seen = []
        rc, text = via_cli(self._polish_runner(kept, seen))
        self.assertEqual((rc, [n for _p, _m, n in seen]), (0, ["精修"]), text)
        self.assertIn("✓ 精修保留", text)
        deferred = self._ready_pkg(slug="hook-cli2", problem="课题辛：瞬态自旋织构能否由谐波圆二色读出")
        # 墙时够起一步（≥ 300 秒）、不够起一次精修（< 1800 秒）→ 延后项同样没有深研记录
        rc, text = via_cli(self._polish_runner(deferred, []),
                           mock.patch.object(daily, "_make_budget", return_value=_Budget(600)))
        self.assertEqual(rc, 0, text)
        self.assertIn("留给下一跑", text)

    def test_after_pass_review_waits_for_polish(self):
        tid = self._ready_pkg(slug="hook-review", problem="课题戊：能否用圆二色读出瞬态自旋织构")
        runner = self._polish_runner(tid, [])
        with mock.patch.object(physics_review, "review_topic") as rt:
            self.assertEqual(daily._review_after_pass(tid, None, runner=runner, locked=True), "物理审读留给精修之后")
            rt.assert_not_called()
        plain = self._ready_pkg(slug="hook-review2", suggestions=[], problem="课题己：能否用谐波谱反演瞬态自旋织构")
        done = {"topic_id": plain, "ok": True, "status": "ok", "fresh": True, "total": 0}
        with mock.patch.object(physics_review, "review_topic", return_value=done) as rt:
            self.assertIn("未发现实质问题", daily._review_after_pass(plain, None, runner=runner, locked=True))
            rt.assert_called_once_with(plain, runner=runner, locked=True, budget=None)

    def test_cli_polish_dry_run_and_nothing_to_do(self):
        tid = self._ready_pkg(slug="hook-cli")
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc = cli.main(["--polish", "all", "--dry-run"])
        self.assertEqual(rc, 0, buf.getvalue())
        self.assertIn("(预览) 将按判官 2 条建议精修", buf.getvalue())
        self.assertFalse((Path(tstate.topic_dir(tid)) / "_attempts").exists())
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf), \
                mock.patch.object(daily, "_config", return_value={"polish_enabled": False}):
            rc = cli.main(["--polish", "all", "--dry-run"])
        self.assertEqual(rc, 0, buf.getvalue())
        self.assertIn("没有可以精修的达标包", buf.getvalue())


class TestOverviewPolish(_Base):
    def test_overview_marks_todo_and_outcome(self):
        tid = self._ready_pkg(slug="ov-a")
        plain = self._ready_pkg(slug="ov-b", suggestions=[], problem="课题庚：莫尔超晶格能否读出瞬态自旋织构")
        rows = {r["topic_id"]: r for r in overview.collect()["ready"]}
        self.assertEqual(rows[tid]["polish"], "○ 待精修")
        self.assertEqual(rows[plain]["polish"], "—")
        text = overview.render(overview.collect())
        self.assertIn("| 仲裁 | 审读 | 排行 | 精修 | 报告 |", text)
        self.assertIn("待精修 1 个", text)
        polish.run(tid, runner=self._polish_runner(tid, []), gate=True, llm_fn=_judge())
        text = overview.render(overview.collect())
        self.assertIn("✓ 保留（2 条建议）", text)
        self.assertIn("精修：保留 1 / 回滚 0 / 未改动 0，待精修 0 个", text)

    def test_overview_does_not_mark_stock_packages_without_deliveries_as_todo(self):
        """v9.0.41：没有两份交付的旧式存量包按设计不进精修（polish.status 同一判据）——总览此前照样标「待精修」，
        首夜写着「待精修 46 个」，其中 18 个永远不会被精修。"""
        tid = self._ready_pkg(slug="ov-c", problem="课题壬：瞬态关联强度能否由圆二色读出")
        # 照实物的样子做：拿掉两份交付再送审一次（新交付不设独立晋级门，没有它们照样达标），判官仍留 2 条建议
        tdir = Path(tstate.topic_dir(tid))
        for rel in (_REPORT_REL, _SUPP_REL):
            (tdir / rel).unlink()
        # 对已在 ready 的包再跑 check_topic 只是人工复检预览、不写仲裁记录——照精修复核那样写一份新记录
        from topic_pipeline import exit_review
        arb = exit_review.arbitrate_into(tid, acceptance.check_topic(tid, count_failures=False), True,
                                         _judge(_SUGGESTIONS))
        self.assertEqual(arb["verdict"]["arbitration"]["verdict"], "pass", arb.get("verdict", {}).get("arbitration"))
        d = overview.collect()
        self.assertEqual((d["ready"][0]["passed"], d["ready"][0]["polish"]), (True, "—（存量包）"))
        self.assertIn("待精修 0 个", overview.render(d))

    def test_agent_time_is_attributed_to_polish_and_review(self):
        from datetime import datetime, timedelta, timezone
        since = (datetime.now(timezone.utc) - timedelta(minutes=5)).strftime("%Y-%m-%dT%H:%M:%SZ")
        with tempfile.TemporaryDirectory() as d:
            led = Path(d) / "usage.jsonl"
            rows = [{"kind": "hermes_agent", "name": "writer", "note": "精修", "elapsed_s": 1200, "success": True,
                     "ts": since},
                    {"kind": "hermes_agent", "name": "critic", "note": "物理审读", "elapsed_s": 600, "success": True,
                     "ts": since},
                    {"kind": "hermes_agent", "name": "writer", "note": "深研 scheme", "elapsed_s": 300, "success": True,
                     "ts": since}]
            led.write_text("\n".join(json.dumps(r, ensure_ascii=False) for r in rows) + "\n", encoding="utf-8")
            eff = overview.efficiency(ledger_files=[led])
        self.assertEqual({k: round(v[""]["min"]) for k, v in eff["tagged"].items() if k in ("精修", "物理审读")},
                         {"精修": 20, "物理审读": 10})
        self.assertEqual(eff["untagged"]["n"], 0, "精修与审读不再算「未标记用途」")


if __name__ == "__main__":
    unittest.main()

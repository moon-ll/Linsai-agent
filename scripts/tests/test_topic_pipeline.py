# -*- coding: utf-8 -*-
"""topic_pipeline（v8 课题启动包管线）回归测试。

覆盖：注册与新颖性硬门、单遍深研（含 mock hermes runner）、B4 组装、
验收自检 A1-A4/G1-G2、阶段流转（questions→kickoff→ready→active→archive）、
否决台账、v7 迁移、周末链桥接、每日调度。

零 LLM / 零 hermes：runner 用 mock 写产物；数据域重定向到临时目录。
"""
import contextlib
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path
from unittest import mock

SCRIPTS = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SCRIPTS))

from topic_pipeline import (  # noqa: E402
    acceptance,
    assemble,
    cli,
    constants,
    daily,
    deep_research,
    migration,
    registration,
    similarity,
    snapshot,
    state as tstate,
    weekend_bridge,
)


class TopicPipelineBase(unittest.TestCase):
    """公共基座：临时数据域 + 迁移 LEGACY_ROOT 打桩。"""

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
        # v8.0.193：语义判重的 agent 仲裁在测试进程零 LLM（回归进程零 LLM 纪律）
        env = mock.patch.dict(os.environ, {"LINSAI_NO_LLM": "1"})
        env.start()
        self.addCleanup(env.stop)
        # 回归纪律 3：夹具自己隔离锁目录，不能只靠入口（self_test --module）。
        # 2026-12-17 实测：另一会话的 phase_benchmark 直接跑本文件、抢到生产的 topic-daily 锁，
        # 同一时刻这一路的 run_daily 用例全部变成「已在运行，跳过」——测试与生产互相阻塞。
        locks = mock.patch.dict(os.environ, {"LINSAI_LOCK_DIR": str(Path(self._tmp.name) / "locks")})
        locks.start()
        self.addCleanup(locks.stop)
        # v9.0.35：物理审读的两个挂点在本文件整体停掉（审读见 test_quality_yardstick）——本文件的用例
        # 验的是注册 / 深研 / 调度 / 发现这条链，runner 不认 critic，结论不该因生产开关或多出的调用而变。
        for name, ret in (("_review_after_pass", ""), ("_review_fill", {"results": []})):
            hook = mock.patch.object(daily, name, return_value=ret)
            hook.start()
            self.addCleanup(hook.stop)
        # 并发槽位读生产配置（workbench.json）：钉成单路（两路并行见 test_flow_unblocked）
        _prod_config = daily._config
        cfg_patch = mock.patch.object(daily, "_config", side_effect=lambda: {**_prod_config(), "daily_workers": 1})
        cfg_patch.start()
        self.addCleanup(cfg_patch.stop)
        self.addCleanup(self._teardown)

    def _teardown(self):
        constants.TOPICS_ROOT = self._orig_root
        migration.LEGACY_ROOT = self._orig_legacy
        self._tmp.cleanup()

    # ------------------------------------------------ mock hermes runner
    def _mock_runner(self, topic_id: str, content_scale: int = 1):
        """写产物型 runner：按 profile 写深研产物，满足验收口径。

        tdir 在调用时解析（模拟真实 hermes 从 prompt 读目录——目录可能在
        questions→kickoff 晋级时被搬移）。
        """

        def runner(profile: str, prompt: str, timeout: int = 900):
            tdir = Path(tstate.topic_dir(topic_id))
            bg = tdir / "01_background"
            pr = tdir / "02_problem"
            sc = tdir / "03_scheme"
            ref = tdir / "04_references"
            if profile == "researcher":
                bg.mkdir(parents=True, exist_ok=True)
                # v9.0.34：文献下限 8 → 15（近 24 个月 5），夹具的笔记数随之 8 → 16
                (bg / "literature-map.md").write_text(
                    "## 领域地图\n固体 HHG 走向 [[固体HHG]] 与 [[贝里曲率]] 应用。\n"
                    + "".join(f"### 文献 N{i} (20{25 + i % 2})\n要点 [[知识页{i}]] 数值 1.2 eV。\n"
                              f"[ref:{'refA2026' if i % 2 == 0 else 'refB2026'}]\n\n"
                              for i in range(16)) * content_scale,
                    encoding="utf-8")
                for i in range(16):
                    (bg / f"note-{i}.md").write_text(
                        f"笔记 {i}：arXiv:26{i:02d}.12345（2026 年）关键结论。[[知识页{i}]]\n" * 3,
                        encoding="utf-8")
            elif profile == "analyst":
                pr.mkdir(parents=True, exist_ok=True)
                (pr / "problem.md").write_text(
                    # v8.0.191：陈述节须带判定性说明（研究对象锁定）；意义节 ≥300 字
                    "## 问题一句话陈述\n\n能否在实验上分离贝里曲率偶极贡献。\n\n"
                    "**判定性说明**：本问题有三值答案——能分离（谐波圆二色符号翻转）/ "
                    "仅热效应（符号不翻转但产额随温度变化）/ 无差异；三支互斥且由同一组"
                    "偏振分辨谐波测量区分，因此可判定。\n\n"
                    "## 为什么是这个问题（现状与空白）\n\n"
                    "静态贝里曲率偶极已在输运测量中被反复证实，但其非平衡光学的可分离性仍无定论：既有工作要么把光场当作只带热学效应的标量源，要么只在平衡态线性响应区讨论几何贡献。强场驱动下载流子分布完全脱离费米-狄拉克统计，几何与分布两类贡献在这一区间如何交织，是当前文献没有覆盖的空白；而偏振分辨谐波谱恰好是唯一能把两者分开的实验通道。若能分离，将为二维材料的几何光学响应建立第一个非平衡标尺；若不能分离，则说明现行几何光学框架在强场区间需要修正——两个方向的答案都有明确的科学价值，且所需样品、装置与测量链路在现有实验室条件下均可实现；同时，分离几何与分布两类贡献也是谐波谱反演唯一解的前提——这一前提在既有文献的实验参数区间内从未被检验，正是本课题要补的一环，也是后续方法路线选择的依据。相关样品生长、泵浦-探测装置与偏振分辨谱仪在本领域实验室均属成熟配置。\n\n"
                    # v8.0.164：新颖性对照须有 ≥2 条实质条目（≥30 字），一句话陈述须是问句
                    "## 新颖性对照（差异点）\n\n"
                    "1. 与既有工作差异一：既有工作只讨论静态贝里曲率偶极，本课题关注非平衡分布。\n"
                    "2. 差异二：本课题用偏振分辨谐波谱，方法路径与既有输运测量不同。\n"
                    "3. 差异三：以谐波圆二色性符号翻转为判据，判据口径不同。\n\n"
                    "## 可检验判据\n\n- [V] 谐波圆二色性符号翻转\n- [P] 判据阈值 0.1\n- [D] 待标定\n",
                    encoding="utf-8")
            elif profile == "writer" and "B5 补充材料撰写" in prompt:
                # v8.0.209 新增交付步骤 B5：补充材料（完备理论与方法）
                (tdir / "research-report-supplement.md").write_text(
                    "# 研究方法与实施指南\n\n"
                    "## 第一部分 理论基座\n\n作用量 S(p,t,t′) 与鞍点方程 ∂S/∂t′=0。\n\n"
                    "## 第二部分 各方法\n\n每个方法按原理—公式—实现—操作展开。\n" * 3,
                    encoding="utf-8")
            elif profile == "writer" and "B4 主报告撰写" in prompt:
                # v8.0.209 新增交付步骤 B4：主报告（申请书体）
                (tdir / "research-report.md").write_text(
                    "# 课题主报告\n\n（一）立项依据\n\n领域现状与空白。\n"
                    "（二）研究内容与目标\n\n（三）研究方案\n\n（四）特色与创新\n\n"
                    "（五)预期研究结果\n" * 3,
                    encoding="utf-8")
            elif profile == "writer":
                sc.mkdir(parents=True, exist_ok=True)
                ref.mkdir(parents=True, exist_ok=True)
                (sc / "scheme.md").write_text(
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
                    + "- 工具与环境：Python 数值计算环境、DFT 计算套件\n",
                    encoding="utf-8")
                (ref / "references.bib").write_text(
                    "@article{refA2026,\n  title={Demo A},\n  year={2026},\n  source: [[知识页0]]\n}\n"
                    "@article{refB2026,\n  title={Demo B},\n  year={2026},\n  source: raw/papers/demo-b.md\n}\n"
                    "@article{refC2026,\n  title={Demo C},\n  year={2026},\n  source: raw/papers/demo-c.md\n}\n",
                    encoding="utf-8")
            return {"success": True, "output": "ok", "error": "", "elapsed_s": 0.1}

        return runner

    def _register(self, title="贝里曲率偶极谐波探测", slug="berry-dipole-probe", problem=None, **kw):
        return registration.register_question(
            title=title, problem=problem or "非中心对称固体中偶极贡献能否分离", source="test",
            slug=slug, knowledge_card="测试知识卡", related=[], **kw)


class TestRegistration(TopicPipelineBase):
    def test_register_basic_and_board(self):
        res = self._register()
        self.assertTrue(res["registered"])
        tid = res["topic_id"]
        self.assertTrue((self.root / "questions" / tid / "topic-card.md").exists())
        data = tstate.load_state()
        self.assertEqual(data["topics"][tid]["stage"], "questions")
        self.assertIn("related", data["topics"][tid])  # G2 显式 related 字段

    def test_novelty_gate_blocks_duplicate(self):
        r1 = self._register()
        self.assertTrue(r1["registered"])
        # 同题重复注册（无 force）应被 0.50 硬门拦截
        r2 = registration.register_question(
            title="贝里曲率偶极谐波探测", problem="非中心对称固体中偶极贡献能否分离",
            source="test", slug="berry-dipole-probe-dup")
        self.assertFalse(r2["registered"])
        self.assertIn("新颖性不过", r2["reason"])

    def test_id_collision_appends_seq(self):
        r1 = self._register()
        # 同 slug 不同问题（相似度低于 0.50 门），触发 ID 序号顺延
        r2 = registration.register_question(
            title="层间滑移费米子的红外响应", problem="滑移费米子能否产生可调红外偶极响应",
            source="test", slug="berry-dipole-probe")
        self.assertTrue(r2["registered"], r2.get("reason"))
        self.assertNotEqual(r1["topic_id"], r2["topic_id"])
        self.assertTrue(r2["topic_id"].endswith("-02"))

    def test_similarity_reasonable(self):
        self.assertGreater(similarity.jaccard_similarity("固体高次谐波调控", ["固体高次谐波产生机制"]), 0.2)
        self.assertLess(similarity.jaccard_similarity("拓扑声学", ["量子计算纠错"]), 0.2)


class TestDeepDiveAndAcceptance(TopicPipelineBase):
    def _tid(self):
        res = self._register()
        assert res["registered"]
        return res["topic_id"]

    def test_full_pipeline_questions_to_ready(self):
        tid = self._tid()
        runner = self._mock_runner(tid)
        dive = deep_research.deep_dive(tid, runner=runner)
        self.assertTrue(dive["success"], dive)
        # questions → kickoff 晋级
        data = tstate.load_state()
        self.assertEqual(data["topics"][tid]["stage"], "kickoff")
        asm = assemble.assemble_report(tid)
        self.assertTrue(asm["success"])
        self.assertFalse(asm["over_limit"])
        chk = acceptance.check_topic(tid)
        v = chk["verdict"]
        self.assertTrue(v["passed"], "缺口: " + "; ".join(v["gaps"]))
        # 自检全过 → ready
        data = tstate.load_state()
        self.assertEqual(data["topics"][tid]["stage"], "ready")

    def test_gap_on_runner_failure_and_repair(self):
        tid = self._tid()
        calls = {"n": 0}

        def failing_runner(profile, prompt, timeout=900):
            calls["n"] += 1
            return {"success": False, "output": "", "error": "API 错误特征命中: 余额不足", "elapsed_s": 0.1}

        dive = deep_research.deep_dive(tid, runner=failing_runner)
        self.assertFalse(dive["success"])
        self.assertEqual(dive["gaps"], ["background"])
        data = tstate.load_state()
        # v9.0.27：接口抖动是暂时性失败，不消耗补齐次数（否则连败两次就挂 needs_human，
        # 把基础设施抖动变成人工阻塞——2026-12-14 moir-exciton 的 supplement 就是这么挂的）。
        # 缺口照记（队列下一跑续研），次数记在 transient_gap_counts。
        self.assertNotIn("background", data["topics"][tid].get("gap_repair_counts", {}))
        self.assertEqual(data["topics"][tid]["transient_gap_counts"]["background"], 1)
        self.assertFalse(data["topics"][tid].get("needs_human", False))
        # 开关 count_transient_failures=true 回到旧口径（补齐次数照计）
        with mock.patch.object(deep_research, "_cfg", return_value={"count_transient_failures": True}):
            deep_research.deep_dive(tid, runner=failing_runner)
        data = tstate.load_state()
        self.assertEqual(data["topics"][tid]["gap_repair_counts"]["background"], 1)
        # 补齐模式：成功 runner 只跑缺的步
        dive2 = deep_research.deep_dive(tid, runner=self._mock_runner(tid))
        self.assertTrue(dive2["success"])
        skipped = [s for s in dive2["steps_run"] if s.get("skipped")]
        self.assertEqual(len(skipped), 0)  # background 失败无产物，不跳过
        # 但 background 之后其余步骤尚未跑，dive2 应续跑完（v8.0.209 含主报告/补充材料）
        self.assertEqual([s["step"] for s in dive2["steps_run"]],
                         ["background", "problem", "scheme", "report", "supplement"])

    def test_timeout_with_verified_artifact_not_a_gap(self):
        """v8.0.6 任务1反向用例：runner 超时但产物过验 → 不计缺口、继续下一步。

        复现 attosecond 11-18 实况：background 1800s 超时（success=false），
        却已产出 49,917 字节 literature-map.md（verify.ok=true）。旧代码仍记
        gaps=["background"] 并 break——本用例在旧代码下必然失败。
        """
        tid = self._tid()
        bg_called = {"n": 0}

        def timeout_runner(profile, prompt, timeout=900):
            if profile == "researcher":
                bg_called["n"] += 1
                tdir = Path(tstate.topic_dir(tid))
                bg = tdir / "01_background"
                bg.mkdir(parents=True, exist_ok=True)
                # 同构产物：真实超时留下的 literature-map（≥50 字节）
                (bg / "literature-map.md").write_text(
                    "## 领域地图\n超时前已落盘的检索骨架。\n" * 5, encoding="utf-8")
                return {"success": False, "output": "", "error": "hermes agent 超时（1800s）",
                        "elapsed_s": 1800.32}
            return self._mock_runner(tid)(profile, prompt, timeout=timeout)

        dive = deep_research.deep_dive(tid, runner=timeout_runner)
        self.assertEqual(dive["gaps"], [], "产物过验的超时步不得计入缺口")
        self.assertTrue(dive["success"])
        steps = [s["step"] for s in dive["steps_run"]]
        self.assertEqual(steps, ["background", "problem", "scheme", "report", "supplement"],
                         "background 过验后必须继续执行后续步骤")
        note = dive["steps_run"][0].get("note", "")
        self.assertIn("产物已过验", note)
        # 缺口计数不增长（attosecond 已 2 次，再计 1 次即 needs_human 停摆）
        data = tstate.load_state()
        self.assertNotIn("background", data["topics"][tid].get("gap_repair_counts", {}))
        self.assertFalse(data["topics"][tid].get("needs_human", False))
        # 重跑不重复执行已过验的步（产物存在即跳过；v8.0.209 五步产物齐全）
        dive2 = deep_research.deep_dive(tid, runner=timeout_runner)
        self.assertEqual([s["step"] for s in dive2["steps_run"] if s.get("skipped")],
                         ["background", "problem", "scheme", "report", "supplement"])
        self.assertEqual(bg_called["n"], 1)

    def test_migration_draft_scheme_forces_rewrite(self):
        """v8.0.6 任务2反向用例：迁移稿 scheme 不算完成 → B3 强制重写。

        旧代码只校验「产物存在且 ≥50 字节」，迁移稿（steps=0）被跳过，
        A3 永挂——本用例在旧代码下 scheme 不会被执行。
        """
        tid = self._tid()
        # 模拟 migration.py 迁移产物：scheme-source.md + 迁移稿头 + 无 S 步
        tdir = Path(tstate.topic_dir(tid))
        sc = tdir / "03_scheme"
        sc.mkdir(parents=True, exist_ok=True)
        (sc / "scheme-source.md").write_text("# v7 方案章节\n\n正文。\n", encoding="utf-8")
        (sc / "kb-methods-pack.md").write_text("# 方法素材包（迁移挂载）\n\n方法：演示。\n", encoding="utf-8")
        (sc / "scheme.md").write_text(
            "# 方案分解（v7 迁移稿）\n\n> 迁移自 research_proposals/optimizing/x/04_proposal/"
            "sections/scheme.md；步骤编号/首月路线/判据格式待深研改写为 S1..Sn 口径。\n\n"
            "### 1. 总体技术路线\n\n散文式旧章节，无 S1..Sn 步骤节。\n", encoding="utf-8")
        # 三个特征逐一自检（识别逻辑本身）
        self.assertTrue(deep_research._scheme_is_migration_draft(tdir))  # source 存在
        (sc / "scheme-source.md").unlink()
        self.assertTrue(deep_research._scheme_is_migration_draft(tdir))  # 头部声明
        (sc / "scheme.md").write_text("# 方案分解\n\n无迁移声明但零步骤。\n", encoding="utf-8")
        self.assertTrue(deep_research._scheme_is_migration_draft(tdir))  # steps=0
        # 正式 scheme（S1..Sn）不判迁移稿
        proper = self._tmp.name + "/proper"
        Path(proper).mkdir(parents=True)
        (Path(proper) / "scheme.md").write_text(
            "## S1 步骤一\n判据：信噪比 > 3。\n\n## S2 步骤二\n判据：误差 < 5%。\n",
            encoding="utf-8")
        self.assertFalse(deep_research._scheme_is_migration_draft(Path(proper)))
        # 深研行为：scheme 必须被执行（不被跳过），writer 重写后 A3 可过
        calls = []

        def tracking_runner(profile, prompt, timeout=900):
            calls.append(profile)
            return self._mock_runner(tid)(profile, prompt, timeout=timeout)

        dive = deep_research.deep_dive(tid, runner=tracking_runner)
        self.assertIn("writer", calls, "迁移稿必须触发 B3 重写（writer profile）")
        # scheme 迁移稿不得以「产物已存在」跳过
        skipped = [s for s in dive["steps_run"] if s.get("skipped")]
        self.assertEqual([s["step"] for s in skipped], [],
                         "scheme 迁移稿不得跳过（background/problem 本就无产物需执行）")
        rewritten = [s for s in dive["steps_run"] if s.get("step") == "scheme"]
        self.assertTrue(rewritten and rewritten[0].get("verify", {}).get("ok"))
        # v8.0.164：A3 同时查报告含首月路线——与真实流程一致，先组装再验收
        assemble.assemble_report(tid)
        chk = acceptance.check_topic(tid)
        a3 = next(r for r in chk["verdict"]["results"] if r["code"] == "A3")
        self.assertTrue(a3["passed"], "B3 重写后 A3 应转 pass")
        self.assertGreaterEqual(a3["evidence"]["steps"], 3)

    def test_check_gaps_cleared_on_pass(self):
        """v8.0.7 反向用例：先失败后过检，check_gaps 必须随晋级清零。

        旧代码晋级路径只清 deep_dive_gaps/needs_human，check_gaps 残留旧
        缺口字样（与 kickoff-check.json passed=true 矛盾，queue_head 会把它
        当缺口续研）——本用例在旧代码下必然失败。
        """
        tid = self._tid()
        # 先制造一次失败自检（无产物 → A1/A3/A4/G2 记缺口）
        chk0 = acceptance.check_topic(tid)
        self.assertFalse(chk0["verdict"]["passed"])
        data = tstate.load_state()
        self.assertTrue(data["topics"][tid].get("check_gaps"))
        # 补齐产物后过检晋级
        deep_research.deep_dive(tid, runner=self._mock_runner(tid))
        assemble.assemble_report(tid)
        chk = acceptance.check_topic(tid)
        self.assertTrue(chk["verdict"]["passed"], chk["verdict"]["gaps"])
        data = tstate.load_state()
        self.assertEqual(data["topics"][tid]["stage"], "ready")
        self.assertEqual(data["topics"][tid].get("check_gaps"), [],
                         "晋级后 check_gaps 必须清零（与 kickoff-check.json 一致）")
        self.assertEqual(data["topics"][tid].get("deep_dive_gaps"), [])
        self.assertFalse(data["topics"][tid].get("needs_human", False))
        # 清理后不再被 queue_head 选中（kickoff 缺口续研口径）
        self.assertEqual([i["topic_id"] for i in daily.queue_head(10) if i["topic_id"] == tid], [])

    def test_check_gaps_cleared_on_ready_recheck(self):
        """v8.0.15 反向用例：已晋级 ready 的课题复检全过也必须清残留缺口标记。

        bsv 实例：晋级前已 in ready，过检路径只对 kickoff 生效，旧 check_gaps
        长期残留、与 kickoff-check.json passed=true 矛盾——本用例在旧代码下失败。
        """
        tid = self._tid()
        deep_research.deep_dive(tid, runner=self._mock_runner(tid))
        assemble.assemble_report(tid)
        self.assertTrue(acceptance.check_topic(tid)["verdict"]["passed"])
        self.assertEqual(tstate.load_state()["topics"][tid]["stage"], "ready")
        # 模拟残留：手工写入旧缺口字样
        with tstate.state_lock():
            d = tstate.load_state()
            tstate.upsert_topic(d, tid, {"check_gaps": ["报告 wikilink 0 < 5"]})
            tstate.save_state(d)
        # 复检全过 → 残留必须清零
        self.assertTrue(acceptance.check_topic(tid)["verdict"]["passed"])
        self.assertEqual(tstate.load_state()["topics"][tid].get("check_gaps"), [])

    def test_acceptance_fails_without_artifacts(self):

        tid = self._tid()
        chk = acceptance.check_topic(tid)
        self.assertFalse(chk["verdict"]["passed"])
        codes = {r["code"] for r in chk["verdict"]["results"] if not r["passed"]}
        self.assertIn("A1", codes)
        self.assertIn("G2", codes)

    def test_human_nodes_activate_reject_archive(self):
        tid = self._tid()
        runner = self._mock_runner(tid)
        deep_research.deep_dive(tid, runner=runner)
        assemble.assemble_report(tid)
        acceptance.check_topic(tid)
        # activate ready → active
        data = tstate.load_state()
        self.assertEqual(data["topics"][tid]["stage"], "ready")
        with tstate.state_lock():
            d = tstate.load_state()
            tstate.set_stage(d, tid, "active", "测试启动")
            tstate.save_state(d)
        data = tstate.load_state()
        self.assertEqual(data["topics"][tid]["stage"], "active")
        # reject questions 候选
        r2 = self._register(title="另一个问题候选", slug="another-q", problem="完全不同的另一个问题")
        with tstate.state_lock():
            d = tstate.load_state()
            tstate.reject_topic(d, r2["topic_id"], "测试否决")
            tstate.save_state(d)
        data = tstate.load_state()
        self.assertNotIn(r2["topic_id"], data["topics"])
        self.assertEqual(data["rejected"][r2["topic_id"]]["reason"], "测试否决")


class TestAssembleG1(TopicPipelineBase):
    def test_over_limit_shrinks_to_cap(self):
        tid_res = self._register()
        tid = tid_res["topic_id"]
        runner = self._mock_runner(tid, content_scale=40)  # 制造超长产物
        deep_research.deep_dive(tid, runner=runner)
        asm = assemble.assemble_report(tid)
        self.assertTrue(asm["success"])
        self.assertFalse(asm["over_limit"], f"报告 {asm['report_chars']} 超限未收缩")
        self.assertLessEqual(asm["report_chars"], constants.G1_REPORT_MAX_CHARS)


class TestMigration(TopicPipelineBase):
    def _mk_legacy(self, pid: str, stage: str, with_sections: bool = True):
        d = migration.LEGACY_ROOT / stage / pid
        d.mkdir(parents=True)
        (d / "00_research_idea.md").write_text(
            "# 研究设想\n\n## 核心科学问题\n\n莫尔平带载流子的轨道磁矩能否测量？\n\n"
            "## 研究背景\n\n背景内容。\n", encoding="utf-8")
        (d / "00_proposal-brief.md").write_text(
            f"# 课题卡\n\n- 课题名称: {pid}\n- 当前状态: v7 {stage}\n", encoding="utf-8")
        lit = d / "02_literature"
        lit.mkdir()
        (lit / "reading-notes.md").write_text("## 阅读笔记\n文献一 (2026-01) [[固体HHG]]。\n" * 3,
                                              encoding="utf-8")
        if with_sections:
            sec = d / "04_proposal" / "sections"
            sec.mkdir(parents=True)
            (sec / "rationale.md").write_text("# 立项依据\n\n依据内容。\n", encoding="utf-8")
            (sec / "scheme.md").write_text("# 研究方案\n\n步骤内容。\n", encoding="utf-8")
            (sec / "references.md").write_text("# 参考文献\n\n[1] Demo 2026。\n", encoding="utf-8")
        return d

    def test_migrate_all_stages(self):
        self._mk_legacy("general-moire-orbital-20260726", "optimizing")
        self._mk_legacy("general-bsv-hhg-20260726", "pending_review")
        self._mk_legacy("general-quantum-geometry-20260726", "archived", with_sections=False)
        report = migration.migrate_v7(dry_run=False)
        self.assertEqual(report["count"], 3)
        by_stage = {r["topic_id"]: r["stage_v8"] for r in report["results"]}
        self.assertEqual(by_stage["general-moire-orbital-20260726"], "kickoff")
        self.assertEqual(by_stage["general-bsv-hhg-20260726"], "ready")
        self.assertEqual(by_stage["general-quantum-geometry-20260726"], "archive")
        # 新域文件齐备
        tdir = self.root / "kickoff" / "general-moire-orbital-20260726"
        for rel in ("topic-card.md", "topic-report.md", "02_problem/problem.md",
                    "02_problem/idea-source.md", "03_scheme/scheme.md",
                    "04_references/references-source.md", "01_background/reading-notes.md"):
            self.assertTrue((tdir / rel).exists(), f"缺 {rel}")
        # 状态登记 + migrated_from
        data = tstate.load_state()
        rec = data["topics"]["general-moire-orbital-20260726"]
        self.assertEqual(rec["migrated_from"], "research_proposals/optimizing/general-moire-orbital-20260726")
        self.assertIn("related", rec)
        # 迁移报告落审计目录
        audit = self.root / "_audit" / "v8-migration-report.json"
        self.assertTrue(audit.exists())
        # legacy 保留原位 + README 标注
        self.assertTrue((migration.LEGACY_ROOT / "optimizing" / "general-moire-orbital-20260726").exists())
        self.assertTrue((migration.LEGACY_ROOT / "README-v7-LEGACY.md").exists())

    def test_migrate_dry_run_no_writes(self):
        self._mk_legacy("general-dry-run-20260726", "optimizing")
        report = migration.migrate_v7(dry_run=True)
        self.assertEqual(report["count"], 1)
        self.assertFalse((self.root / "kickoff" / "general-dry-run-20260726").exists())
        self.assertFalse((self.root / "_topics.json").exists())


class TestWeekendBridge(TopicPipelineBase):
    def test_register_from_idea(self):
        idea = {
            "title": "转角 TMD 平带的轨道磁性",
            "background": "知识簇综合：多篇文献指向平带磁性。",
            "gap": "轨道磁矩响应的测量空白",
            "keywords": ["moire", "orbital magnetism"],
            "cluster_id": "cl_20260816_a21e61",
            "sources": [{"title": "Paper A", "source_type": "weekend_cluster"}],
        }
        res = weekend_bridge.register_from_idea_v8(idea)
        self.assertTrue(res["registered"])
        self.assertEqual(res["proposal_id"], res["topic_id"])
        card = (self.root / "questions" / res["topic_id"] / "topic-card.md").read_text(encoding="utf-8")
        self.assertIn("weekend_cluster:cl_20260816_a21e61", card)
        self.assertIn("知识簇综合", card)

    def test_enrich_and_supplementary(self):
        res = self._register(title="已有课题", slug="existing-topic")
        tid = res["topic_id"]
        # 登记 related 字段（G2 口径）
        with tstate.state_lock():
            d = tstate.load_state()
            tstate.upsert_topic(d, tid, {"related": []})
            tstate.save_state(d)
        idea = {"title": "融入", "background": "簇知识", "gap": "g", "cluster_id": "cl_x",
                "sources": [{"title": "P1"}]}
        er = weekend_bridge.enrich_from_idea_v8(tid, idea)
        self.assertTrue(er["success"])
        bg = tstate.topic_dir(tid) / "01_background"
        self.assertTrue(list(bg.glob("knowledge-card-*.md")))
        ok = weekend_bridge.write_supplementary_sources_v8(
            tid, {"member_summaries": [{"source_id": "s1", "title": "P1", "summary": "摘要"}]},
            {"s1": {"title": "P1", "summary": "摘要", "path": "p.md"}})
        self.assertTrue(ok)
        self.assertTrue(list(bg.glob("supplementary-sources-*.json")))
        # 不存在的课题 → False
        self.assertFalse(weekend_bridge.write_supplementary_sources_v8("nope", {}, {}))

    def test_snapshot_skipped_outside_git(self):
        # v8.0.163：数据域不在 git 工作区内（临时目录）时快照提交跳过，写入本身不受影响
        tid = self._register()["topic_id"]
        er = weekend_bridge.enrich_from_idea_v8(tid, {"cluster_id": "c1", "background": "b", "gap": "g"})
        self.assertTrue(er["success"])
        self.assertTrue(er["snapshot_commit"]["ok"])
        self.assertIn("不在 git", er["snapshot_commit"]["skipped"])


class TestDaily(TopicPipelineBase):
    def test_daily_processes_queue(self):
        r = self._register()
        tid = r["topic_id"]
        runner = self._mock_runner(tid)
        # daily 模块用全局 runner 注入
        res = daily.run_daily(runner=runner)
        self.assertTrue(res["success"], res)
        self.assertEqual(res["processed"], 1)
        data = tstate.load_state()
        self.assertIn(data["topics"][tid]["stage"], ("kickoff", "ready"))

    def test_daily_empty_queue(self):
        res = daily.run_daily()
        self.assertTrue(res["success"])
        self.assertIn("队列为空", res["skipped"])

    def test_daily_quota_respected(self):
        problems = ["轨道磁矩响应的测量方案", "声子散射谱的中子测量", "双层转角体系的输运计算"]
        first_tid = None
        for i, prob in enumerate(problems):
            res = self._register(title=f"候选问题之{prob[:6]}", slug=f"quota-cand-{chr(97 + i)}", problem=prob)
            if i == 0:
                first_tid = res["topic_id"]
        # v8.0.2 修复：原硬编码 ...20261116 日期后缀，跨日即 TypeError
        # （topic_dir 返回 None）——时间敏感用例改用注册返回的真实 tid
        runner = self._mock_runner(first_tid)
        # v9.0.27：daily_quota 是保底（每次运行至少处理几项）；daily_fill_budget=false 时它就是上限
        with mock.patch.object(daily, "_config", return_value={"daily_fill_budget": False}):
            res = daily.run_daily(runner=runner)
        self.assertEqual(res["quota"], constants.DEFAULT_DAILY_QUOTA)
        self.assertEqual(res["processed"], 1)
        # 缺省（墙时还够就继续取下一个）：处理数超过保底配额，但不超过 daily_max_items
        res2 = daily.run_daily(runner=runner)
        self.assertGreater(res2["processed"], 1, res2["summary"])
        self.assertLessEqual(res2["processed"], 4, "daily_max_items 兜底")
        self.assertTrue(res2.get("filled"), "继续取的那些记在 filled")

    def test_daily_summary_reports_pass(self):
        # v8.0.161：汇总行原先读已被剥离的 verdict，「✓ 全过」分支从未可达
        tid = self._register()["topic_id"]
        res = daily.run_daily(runner=self._mock_runner(tid))
        self.assertTrue(res["results"][0]["check"]["passed"], res["summary"])
        self.assertEqual(res["results"][0]["check"]["gaps"], [])
        self.assertIn("✓ 全过", res["summary"])


class TestHonestAcceptance(TopicPipelineBase):
    """v8.0.164 验收门做实：每条用例对应一个曾被占位内容钻过的漏洞。

    实测背景（18 个就绪包）：15 个报告背景节是占位、16 个靠过程文档凑 A1、
    13 个一句话陈述不是问句、16 个没有任何新颖性对照、11 个报告不含首月路线、
    8 个正文有切坏的链接——六项检查却全部放行。
    """

    def _check_all(self, tid):
        return {r["code"]: r for r in acceptance.check_topic(tid, dry_run=True)["verdict"]["results"]}

    def test_process_documents_do_not_count_as_literature(self):
        tid = self._register()["topic_id"]
        tdir = Path(tstate.topic_dir(tid))
        tstate.transition(tid, "kickoff", "测试")
        bg = tdir / "01_background"
        bg.mkdir(parents=True, exist_ok=True)
        for name in ("gap-report.md", "README-index.md", "direction-calibration.md",
                     "novelty-inventory.md", "literature-report.md", "calibration-notes.md",
                     "method-notes.md", "extra-process-doc.md"):
            (bg / name).write_text("过程文档，不是文献笔记。" * 20, encoding="utf-8")
        a1 = acceptance.check_a1(tdir)
        self.assertFalse(a1["passed"], "8 个过程文档不得让 A1 通过")
        self.assertIn("文献 0 < 15", a1["gaps"][0])      # v9.0.34：文献下限 8 → 15
        self.assertEqual((a1["evidence"]["paper_notes"], a1["evidence"]["cited_refs"]), (0, 0))

    def test_cited_references_count_when_notes_are_aggregated(self):
        # NSDR 式布局：没有每篇一个的 note-*.md，文献靠 bib + 正文引用体现
        tid = self._register()["topic_id"]
        tdir = Path(tstate.topic_dir(tid))
        tstate.transition(tid, "kickoff", "测试")
        (tdir / "04_references").mkdir(parents=True, exist_ok=True)
        (tdir / "04_references" / "references.bib").write_text(
            "".join("@article{k%d,\n  title={Paper %d},\n  year={2026},\n  source: [[知识页0]]\n}\n" % (i, i)
                    for i in range(9)), encoding="utf-8")
        (tdir / "01_background").mkdir(parents=True, exist_ok=True)
        (tdir / "01_background" / "core-refs.md").write_text(
            "核心文献组。" + " ".join("[ref:k%d]" % i for i in range(9)) + "\n", encoding="utf-8")
        a1 = acceptance.check_a1(tdir)
        self.assertEqual((a1["evidence"]["paper_notes"], a1["evidence"]["cited_refs"]), (0, 9))
        self.assertEqual(a1["evidence"]["recent_count"], 9)

    def test_report_background_placeholder_is_a_gap(self):
        tid = self._to_ready_pkg()
        tdir = Path(tstate.topic_dir(tid))
        rep = (tdir / "topic-report.md").read_text(encoding="utf-8")
        head, _, tail = rep.partition("## 二、背景调研摘要")
        _, _, rest = tail.partition("## 三、问题定位")
        (tdir / "topic-report.md").write_text(
            head + "## 二、背景调研摘要\n\n（产物缺失，待深研补齐）\n\n## 三、问题定位" + rest, encoding="utf-8")
        a1 = self._check_all(tid)["A1"]
        self.assertFalse(a1["passed"])
        self.assertTrue(any("背景调研摘要」为占位" in g for g in a1["gaps"]), a1["gaps"])

    def test_migration_todo_note_is_not_a_novelty_comparison(self):
        tid = self._to_ready_pkg()
        tdir = Path(tstate.topic_dir(tid))
        (tdir / "02_problem" / "problem.md").write_text(
            "# 问题定位（v7 迁移稿）\n\n> 迁移自 research_proposals/optimizing/x/00_research_idea.md；"
            "新颖性对照与判据三标记待深研补齐。\n\n## 问题一句话陈述\n\n" + "综述性陈述，不是问题。" * 8 + "\n",
            encoding="utf-8")
        rec = tstate.load_state()["topics"][tid]
        a2 = acceptance.check_a2(tdir, tid, rec)
        self.assertFalse(a2["passed"])
        self.assertTrue(any("不是可判定的问题" in g for g in a2["gaps"]), a2["gaps"])
        self.assertTrue(any("新颖性对照」节" in g for g in a2["gaps"]), a2["gaps"])
        self.assertEqual((a2["evidence"]["novelty_chars"], a2["evidence"]["novelty_items"]), (0, 0))

    def test_real_question_with_comparison_passes_a2(self):
        tid = self._to_ready_pkg()
        tdir = Path(tstate.topic_dir(tid))
        rec = tstate.load_state()["topics"][tid]
        a2 = acceptance.check_a2(tdir, tid, rec)
        self.assertTrue(a2["passed"], a2["gaps"])
        self.assertTrue(a2["evidence"]["is_question"])
        self.assertGreaterEqual(a2["evidence"]["novelty_items"], 2)

    def test_report_must_contain_first_month_roadmap(self):
        tid = self._to_ready_pkg()
        tdir = Path(tstate.topic_dir(tid))
        rep = (tdir / "topic-report.md").read_text(encoding="utf-8")
        self.assertIn("首月路线", rep, "组装后报告应含首月路线")
        cut = rep.replace("### 首月路线", "### 路线").replace("首月路线", "路线")
        (tdir / "topic-report.md").write_text(cut, encoding="utf-8")
        a3 = self._check_all(tid)["A3"]
        self.assertFalse(a3["passed"])
        self.assertTrue(any("报告未含「首月路线」" in g for g in a3["gaps"]), a3["gaps"])
        self.assertTrue(a3["evidence"]["first_month"], "scheme.md 本身仍有首月路线")

    def test_malformed_wikilink_is_a_gap_and_injector_no_longer_creates_it(self):
        tid = self._to_ready_pkg()
        tdir = Path(tstate.topic_dir(tid))
        note = tdir / "01_background" / "note-0.md"
        note.write_text(note.read_text(encoding="utf-8") + "\n此前 [[RABBIT]]ITT]] 与条纹谱两类手段。\n", encoding="utf-8")
        self.assertEqual(acceptance.malformed_wikilinks(note.read_text(encoding="utf-8")), ["[[RABBIT]]ITT]]"])
        self.assertFalse(self._check_all(tid)["G2"]["passed"])
        note.write_text(note.read_text(encoding="utf-8").replace("[[RABBIT]]ITT]]", "RABBITT"), encoding="utf-8")
        # 注入器：RABBITT 里的 RABBIT 不得被链接；原文写法与页面标题长度不同时不得吃字
        wiki = Path(self._tmp.name) / "knowledge" / "wiki" / "concepts"
        wiki.mkdir(parents=True, exist_ok=True)
        (wiki / "rabbit.md").write_text('---\ntitle: "RABBIT"\n---\n\n内容\n', encoding="utf-8")
        (wiki / "berry.md").write_text('---\ntitle: "Berry 曲率"\n---\n\n内容\n', encoding="utf-8")
        target = tdir / "01_background" / "literature-map.md"
        target.write_text("此前 RABBITT 与 Berry曲率偶极 两类手段。\n", encoding="utf-8")
        from topic_pipeline import wikilinks
        wikilinks.inject_inline_links(tdir, files=[target], project_root=Path(self._tmp.name))
        out = target.read_text(encoding="utf-8")
        self.assertIn("RABBITT 与", out, "拉丁词不得在更长单词内部被链接")
        self.assertIn("[[Berry 曲率]]偶极", out, "按归一化位置切原文：不得吃掉「偶」")
        self.assertEqual(acceptance.malformed_wikilinks(out), [])

    def _to_ready_pkg(self):
        tid = self._register()["topic_id"]
        deep_research.deep_dive(tid, runner=self._mock_runner(tid))
        assemble.assemble_report(tid)
        chk = acceptance.check_topic(tid)
        self.assertTrue(chk["verdict"]["passed"], chk["verdict"]["gaps"])
        return tid

    def test_assemble_background_falls_back_to_reading_notes(self):
        tid = self._register()["topic_id"]
        deep_research.deep_dive(tid, runner=self._mock_runner(tid))
        tdir = Path(tstate.topic_dir(tid))
        (tdir / "01_background" / "literature-map.md").unlink()
        notes = tdir / "01_background" / "reading-notes.md"
        notes.write_text("# 文献阅读笔记\n\n## 2601.00001\n\n这是实打实的文献笔记内容。" * 30, encoding="utf-8")
        res = assemble.assemble_report(tid)
        self.assertEqual(res["background_source"], "reading-notes.md")
        rep = (tdir / "topic-report.md").read_text(encoding="utf-8")
        sec = acceptance._report_section(rep, "背景调研摘要")
        self.assertIn("这是实打实的文献笔记内容", sec)
        self.assertIn("reading-notes.md", sec)
        self.assertTrue(acceptance.check_a1(tdir, rep)["passed"])

    def test_assemble_reports_missing_background_honestly(self):
        tid = self._register()["topic_id"]
        deep_research.deep_dive(tid, runner=self._mock_runner(tid))
        tdir = Path(tstate.topic_dir(tid))
        (tdir / "01_background" / "literature-map.md").unlink()
        res = assemble.assemble_report(tid)
        self.assertEqual(res["background_source"], "")
        self.assertFalse(acceptance.check_a1(tdir, (tdir / "topic-report.md").read_text(encoding="utf-8"))["passed"])

    def test_assemble_keeps_report_within_g1(self):
        tid = self._register()["topic_id"]
        deep_research.deep_dive(tid, runner=self._mock_runner(tid, content_scale=6))
        res = assemble.assemble_report(tid)
        self.assertFalse(res["over_limit"], res["report_chars"])
        self.assertLessEqual(len(re.sub(r"\s", "", (Path(tstate.topic_dir(tid)) / "topic-report.md").read_text(encoding="utf-8"))),
                             constants.G1_REPORT_MAX_CHARS)


class TestRelated(TopicPipelineBase):
    """v8.0.164 课题间关联：共享文献/知识库页 → related 字段 + 报告「关联课题」节。"""

    _PROBLEMS = [
        "莫尔超晶格中的贝里曲率符号能否用圆偏振谐波读出",
        "拓扑边缘态的高次谐波能否区分手征方向",
        "二维缺陷态载流子寿命能否用皮秒超声测量",
        "激子绝缘体的序参量能否用太赫兹脉冲翻转",
        "量子度规张量能否用二次谐波相位直接标定",
    ]

    def _pkg(self, slug, refs, kb):
        n = len(tstate.load_state()["topics"])
        tid = self._register(title=f"关联测试{slug}", problem=self._PROBLEMS[n % len(self._PROBLEMS)], slug=slug)["topic_id"]
        tstate.transition(tid, "kickoff", "测试")
        tdir = Path(tstate.topic_dir(tid))
        (tdir / "04_references").mkdir(parents=True, exist_ok=True)
        (tdir / "04_references" / "references.bib").write_text(
            "".join("@article{k%d,\n  title={Paper %d},\n  doi={10.1000/x%d},\n  year={2026},\n  source: [[p]]\n}\n" % (r, r, r)
                    for r in refs), encoding="utf-8")
        (tdir / "01_background").mkdir(parents=True, exist_ok=True)
        (tdir / "01_background" / "reading-notes.md").write_text(
            " ".join("[[%s]]" % k for k in kb) + "\n" + "正文内容。" * 60, encoding="utf-8")
        (tdir / "topic-report.md").write_text(
            "# 报告\n\n## 一、问题一句话陈述\n\n能否成立？\n\n## 五、参考文献\n\n共若干条。\n", encoding="utf-8")
        return tid, tdir

    def test_shared_refs_link_topics_and_update_report(self):
        from topic_pipeline import related
        a, tdir_a = self._pkg("rel-a", [1, 2, 3, 4], ["k%d" % i for i in range(7)])
        b, _ = self._pkg("rel-b", [3, 4, 5], ["k1", "k2"])          # 共享 2 篇文献 → 关联
        c, _ = self._pkg("rel-c", [9], ["z1"])                       # 孤立
        with tstate.state_lock():
            d = tstate.load_state()
            tstate.upsert_topic(d, a, {"related": [c]})              # 人工声明过一条关联
            tstate.save_state(d)
        res = related.relate_all()
        self.assertEqual(sorted(res["changed"]), sorted([a, b]))
        self.assertEqual(res["isolated"], [c])
        rec = tstate.load_state()["topics"][a]
        self.assertEqual(rec["related"], [c, b], "人工声明在前，自动关联在后")
        self.assertEqual(rec["related_auto"]["manual"], [c])
        self.assertEqual(list(rec["related_auto"]["links"]), [b])
        rep = (tdir_a / "topic-report.md").read_text(encoding="utf-8")
        self.assertIn("## 六、关联课题", rep)
        self.assertIn("`%s`" % b, rep)
        self.assertIn("共享文献 2 篇、共享知识库页 2 个", rep)
        self.assertIn("人工声明关联", rep)
        self.assertLess(rep.index("## 六、关联课题"), rep.index("## 五、参考文献"), "关联节排在参考文献之前")
        self.assertEqual(related.relate_all()["changed"], [], "幂等：无变化不再改写")
        self.assertEqual(rep.count(related._SECTION_START), 1, "受管区块只出现一次")

    def test_assemble_attaches_related_section(self):
        # 组装（B4）落盘后报告须带「关联课题」节——回归：assemble_report 的局部变量
        # related 曾遮蔽同名模块，attach 调用报错被吞，报告静默缺节
        from topic_pipeline import related
        first = self._register()["topic_id"]
        deep_research.deep_dive(first, runner=self._mock_runner(first))
        assemble.assemble_report(first)
        second = self._register(title="第二课题", problem="第二课题研究能否用双色场调控", slug="rel-second")["topic_id"]
        deep_research.deep_dive(second, runner=self._mock_runner(second))
        res = assemble.assemble_report(second)
        self.assertNotIn("error", res.get("related") or {}, res.get("related"))
        rep = (Path(tstate.topic_dir(second)) / "topic-report.md").read_text(encoding="utf-8")
        self.assertIn("## 六、关联课题", rep)
        self.assertIn("`%s`" % first, rep, "两个 mock 包共享 2 条 bib 文献，应互为关联")
        # 单课题组装只刷新自己；反向关联（老课题 → 新课题）由全库刷新补齐，且幂等
        self.assertEqual(related.relate_all()["changed"], [first], "老课题应在全库刷新时补上指向新课题的关联")
        first_rep = (Path(tstate.topic_dir(first)) / "topic-report.md").read_text(encoding="utf-8")
        self.assertIn("`%s`" % second, first_rep)
        self.assertEqual(related.relate_all()["changed"], [], "全库刷新幂等")

    def test_shared_kb_pages_link_topics(self):
        from topic_pipeline import related
        a, _ = self._pkg("kb-a", [1], ["p%d" % i for i in range(6)])
        b, _ = self._pkg("kb-b", [2], ["p%d" % i for i in range(6)])
        c, _ = self._pkg("kb-c", [3], ["p0", "p1", "p2", "p3"])      # 只共享 4 个，不到阈值
        res = related.link(apply=False)
        self.assertEqual([x["id"] for x in res[a]], [b])
        self.assertEqual(res[c], [])

    def test_report_section_yields_to_g1_limit(self):
        from topic_pipeline import related
        a, tdir_a = self._pkg("g1-a", [1, 2, 3, 4], ["k%d" % i for i in range(7)])
        for i in range(3):
            self._pkg("g1-n%d" % i, [3, 4, 20 + i], [])
        pad = "x" * (constants.G1_REPORT_MAX_CHARS - 40)
        (tdir_a / "topic-report.md").write_text("# 报告\n\n" + pad + "\n\n## 五、参考文献\n\n共若干条。\n", encoding="utf-8")
        out = related.attach(a, tdir_a)
        self.assertFalse(out["report_updated"], "加了关联节会超 G1 上限 → 不动报告")
        self.assertNotIn("## 六、关联课题", (tdir_a / "topic-report.md").read_text(encoding="utf-8"))
        self.assertGreater(len(out["links"]), 0, "状态里的关联照常落盘")


class TestHandoff(TopicPipelineBase):
    """v8.0.164 流转后的工作台衔接：启动建任务 / 归档回流知识库（经核心层脚本）。"""

    def test_notify_skips_non_production_domain(self):
        from topic_pipeline import handoff
        tid = self._register()["topic_id"]
        res = handoff.notify("activated", tid)
        self.assertEqual(res.get("skipped"), "非生产数据域，跳过工作台衔接",
                         "临时数据域上不得调用衔接脚本（会写到生产 tasks/ 与 knowledge/）")
        self.assertFalse(handoff.notify("bogus", tid).get("ok"))

    def test_notify_parses_json_and_reports_failures(self):
        import stat
        from topic_pipeline import handoff
        tid = self._register()["topic_id"]
        prod_root = handoff.PRODUCTION_TOPICS_ROOT   # 模拟生产数据域，脚本换成假的
        good = Path(self._tmp.name) / "good.py"
        good.write_text("import json\nprint('noise line')\nprint(json.dumps({'ok': True, 'task_id': 'TASK-1', 'created': True}))\n", encoding="utf-8")
        bad = Path(self._tmp.name) / "bad.py"
        bad.write_text("import sys\nprint('boom', file=sys.stderr)\nsys.exit(1)\n", encoding="utf-8")
        ok = handoff.notify("activated", tid, script=good, topics_root=prod_root)
        self.assertEqual((ok["ok"], ok["task_id"]), (True, "TASK-1"), "取标准输出最后一行 JSON")
        self.assertEqual(ok["created"], True)
        err = handoff.notify("archived", tid, script=bad, topics_root=prod_root)
        self.assertFalse(err["ok"])
        self.assertIn("boom", err["error"], "脚本失败须带回错误输出")

    def test_handoff_script_self_check(self):
        import subprocess
        r = subprocess.run([sys.executable, str(SCRIPTS / "topic_handoff.py"), "--self-check"],
                           capture_output=True, text=True, timeout=120)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)


class TestDiscovery(TopicPipelineBase):
    """v8.0.166 每日问题发现（语义发现）：LLM 只提议，零 LLM 硬规则把关后才注册。

    动机：字面聚类发现端已失效（新文献与已有簇最高相似度 0.04–0.10 < 判定线 0.15，
    孤儿池 572 篇里 519 篇互不相似）→ 候选恒为 0。本类用 mock LLM 验证注册与把关。
    """

    NOW = datetime(2026, 11, 27, 1, 5, tzinfo=timezone.utc)

    def setUp(self):
        super().setUp()
        # 配额类用例不读生产配置：workbench.json 的 discovery_weekly_quota 是可调的运营参数
        # （v8.0.170 起为 5），用例按缺省值 3 断言，所以把配置打桩成空
        patcher = mock.patch.object(daily, "_config", return_value={})
        patcher.start()
        self.addCleanup(patcher.stop)

    def _papers(self):
        """近两周窗口的文献：3 篇在范式内、1 篇离题、1 篇在窗口外。"""
        inp = Path(self._tmp.name) / "memory" / "weekend-input"
        inp.mkdir(parents=True, exist_ok=True)

        def on(i):
            return {"source_id": f"paper:on{i}", "keywords": ["HHG", "moire"],
                    "title": f"Solid-state high harmonic generation in a moire superlattice driven by strong fields {i}",
                    "core": f"Paper {i} reports attosecond dynamics of high harmonic generation in moire superlattices.",
                    "summary": "Attosecond strong-field dynamics of high harmonic generation.",
                    "path": f"knowledge/raw/papers/on{i}.md"}
        off = [{"source_id": f"paper:off{i}", "title": f"Implied volatility surface calibration model {i}",
                "core": "Option pricing with deep learning.", "keywords": []} for i in range(3)]
        (inp / "summaries-2026-11-26-r1.json").write_text(
            json.dumps({"summaries": [on(1), on(2)] + off}), encoding="utf-8")
        (inp / "summaries-2026-11-20.json").write_text(json.dumps({"summaries": [on(3)]}), encoding="utf-8")
        (inp / "summaries-2026-10-01.json").write_text(
            json.dumps({"summaries": [dict(on(9))]}), encoding="utf-8")
        return inp

    def _cand(self, **over):
        c = {"title": "莫尔超晶格中强场高次谐波的阿秒动力学",
             "question": "莫尔超晶格能否用高次谐波读出强场下的阿秒动力学？",
             "evidence": ["paper:on1", "paper:on2", "paper:on3"], "closest_topic_id": "none",
             "difference": "现有课题都没有涉及莫尔超晶格中的强场阿秒动力学读出，本候选聚焦这一空白。",
             "rationale": "三篇文献各自给出了莫尔超晶格中高次谐波的阿秒动力学证据，但都未做统一的读出方案。",
             "keywords": ["moire", "attosecond", "hhg"]}
        c.update(over)
        return c

    @staticmethod
    def _runner(seen, out):
        def runner(system, user, timeout=240):
            seen.append((system, user, timeout))
            return out() if callable(out) else out
        return runner

    def test_window_selection_and_dedup(self):
        from topic_pipeline import discovery
        inp = self._papers()
        got = discovery.window_summaries(self.NOW, input_dir=inp)
        self.assertEqual([s["source_id"] for s in got],
                         ["paper:off0", "paper:off1", "paper:off2", "paper:on1", "paper:on2", "paper:on3"],
                         "只取近 14 天；窗口外的 10-01 文件不进")

    def test_valid_candidate_is_registered_with_evidence_on_card(self):
        from topic_pipeline import discovery
        inp = self._papers()
        existing = self._register(title="既有交变磁体谐波课题甲", problem="交变磁体高次谐波能否探测反铁磁序", slug="existing-alt")["topic_id"]
        seen = []
        res = discovery.run(runner=self._runner(seen, {"candidates": [self._cand(closest_topic_id=existing)]}),
                            now=self.NOW, input_dir=inp)
        self.assertTrue(res["success"], res)
        self.assertEqual(len(res["registered"]), 1, res)
        self.assertEqual(res["rejected"], [])
        tid = res["registered"][0]["topic_id"]
        rec = tstate.load_state()["topics"][tid]
        self.assertEqual((rec["stage"], rec["source"]), ("questions", "daily-discovery"))
        self.assertEqual(rec["related"], [existing], "最接近的课题记入 related，供问题定位步做新颖性对照")
        card = (Path(tstate.topic_dir(tid)) / "topic-card.md").read_text(encoding="utf-8")
        for needle in ("paper:on1", "knowledge/raw/papers/on1.md", "与最接近课题的差异", "聚焦这一空白", "提出理由"):
            self.assertIn(needle, card)
        system, user, _ = seen[0]
        self.assertIn("宁缺毋滥", system)
        self.assertIn("paper:on1", user, "清单须带 source_id")
        self.assertIn("既有交变磁体谐波课题甲", user, "现有课题清单须进提示词（防同题）")
        audit = json.loads((self.root / "_audit" / "discovery-2026-11-27.json").read_text(encoding="utf-8"))
        self.assertEqual(audit["registered"][0]["topic_id"], tid)
        # v9.0.27 按日匀速：周配额 3、每日上限 2 → 本次可注册 2，注册 1 个后余 1
        self.assertEqual(res["quota_left"], 1)

    def test_hard_rules_reject_bad_candidates(self):
        from topic_pipeline import discovery
        inp = self._papers()
        bad = [
            self._cand(question="莫尔超晶格强场高次谐波研究的综述"),                 # 非问句
            self._cand(evidence=["paper:on1", "paper:on2"]),                      # 不足 3 篇
            self._cand(evidence=["paper:on1", "paper:on2", "paper:ghost"]),       # 清单外文献
            self._cand(evidence=["paper:off0", "paper:off1", "paper:off2"]),    # 离题（3 篇不同文献）
            self._cand(closest_topic_id="general-nope-20260101"),                 # 课题 id 不存在
            self._cand(difference="无"),                                         # 未写差异
            "not-a-dict",
        ]
        res = discovery.run(runner=self._runner([], {"candidates": bad + [self._cand()]}),
                            now=self.NOW, input_dir=inp)
        self.assertEqual(len(res["registered"]), 1, "只有合格候选被注册")
        self.assertEqual(len(res["rejected"]), len(bad))
        reasons = " | ".join(r["reason"] for r in res["rejected"])
        for needle in ("可判定的问句", "篇 <", "清单外", "课题组范式", "不存在", "实质差异", "不是对象"):
            self.assertIn(needle, reasons)
        self.assertEqual(res["proposed"], len(bad) + 1)

    def test_quota_and_switch_skip_without_calling_llm(self):
        from topic_pipeline import discovery
        inp = self._papers()
        with tstate.state_lock():
            d = tstate.load_state()
            for i in range(3):
                tstate.upsert_topic(d, f"general-used-{i}-20261123",
                                   {"title": f"本周已用 {i}", "stage": "questions", "source": "daily-discovery",
                                    "created_at": "2026-11-23T00:00:00Z", "related": []})
            tstate.upsert_topic(d, "general-lastweek-20261101",
                               {"title": "上周的不占配额", "stage": "questions", "source": "daily-discovery",
                                "created_at": "2026-11-01T00:00:00Z", "related": []})
            tstate.save_state(d)
        # v9.0.27：配额用尽也照常提案——合格的留队（顺延），下周先来后到放行；
        # 早退的话顺延队列永远攒不到东西。开关 discovery_propose_when_full=false 回到早退。
        seen = []
        res = discovery.run(runner=self._runner(seen, {"candidates": [self._cand()]}), now=self.NOW, input_dir=inp)
        self.assertNotIn("skipped", res, res)
        self.assertEqual(len(seen), 1, "配额用尽仍要跑那一次 LLM（每天 1 次小调用）")
        self.assertEqual(res["registered"], [], "配额用尽不注册")
        self.assertEqual(len(res["deferred"]), 1, "合格候选留队")
        self.assertEqual(res["deferred_pending"], 1)
        seen2 = []
        with mock.patch.object(daily, "_config", return_value={"discovery_propose_when_full": False}):
            res1 = discovery.run(runner=self._runner(seen2, {"candidates": [self._cand()]}),
                                 now=self.NOW, input_dir=inp)
        self.assertEqual(res1.get("skipped"), "本周新候选配额已用尽")
        self.assertEqual(seen2, [], "关掉开关后配额用尽不得调用 LLM")
        seen3 = []
        with mock.patch.object(daily, "_config", return_value={"discovery_enabled": False}):
            res2 = discovery.run(runner=self._runner(seen3, {"candidates": [self._cand()]}), now=self.NOW, input_dir=inp)
        self.assertTrue(res2["skipped"].startswith("discovery_enabled=false"))
        self.assertEqual(seen3, [])

    def test_dry_run_and_llm_failure_register_nothing(self):
        from topic_pipeline import discovery
        inp = self._papers()
        res = discovery.run(dry_run=True, runner=self._runner([], {"candidates": [self._cand()]}),
                            now=self.NOW, input_dir=inp)
        self.assertEqual([r.get("dry_run") for r in res["registered"]], [True])
        failed = discovery.run(runner=lambda s, u, timeout=240: None, now=self.NOW, input_dir=inp)
        self.assertFalse(failed["success"])
        self.assertIn("不可解析", failed["error"])
        self.assertFalse((self.root / "_audit" / "discovery-2026-11-27.json").exists(), "未注册成功不落审计")
        self.assertNotIn("daily-discovery", {r.get("source") for r in tstate.load_state()["topics"].values()})

    def test_no_candidates_is_a_normal_outcome(self):
        from topic_pipeline import discovery
        inp = self._papers()
        res = discovery.run(runner=self._runner([], {"candidates": []}), now=self.NOW, input_dir=inp)
        self.assertTrue(res["success"])
        self.assertEqual((res["proposed"], res["registered"], res["rejected"]), (0, [], []))

    def test_paradigm_rule_allows_mixed_evidence(self):
        """范式口径（2026-11-27 真实试跑后放宽）：命中范式的支撑文献 ≥2 篇且过半即可——
        允许带入静态物性 / 理论背景文献；但文献基础大半不在本领域的不收。"""
        from topic_pipeline import discovery
        inp = self._papers()
        mix = [
            self._cand(evidence=["paper:on1", "paper:on2", "paper:off0", "paper:off1"],
                       title="混合证据之超快写入与对称性理论", question="圆偏振泵浦能否超快选择性地写入手性畴？",
                       keywords=["ultrafast", "chirality", "writing"]),                       # 2/4 过半 → 通过
            self._cand(evidence=["paper:on1", "paper:off0", "paper:off1", "paper:off2"],
                       title="混合证据之仅一篇超快", question="静态手性畴能否仅凭圆偏振光场实现选择性操控？",
                       keywords=["chiral", "domain", "light"]),                              # 1/4 → 拒收
            self._cand(evidence=["paper:on1", "paper:on2", "paper:off0", "paper:off1", "paper:off2"],
                       title="混合证据之二比三", question="层状晶体中的隐藏态能否被光写入？",
                       keywords=["hidden", "state", "stacking"]),                            # 2/5 不过半 → 拒收
            self._cand(evidence=["paper:on1", "paper:on2", "paper:on3", "paper:off0", "paper:off1", "paper:off2"],
                       title="混合证据之三比三", question="强场驱动下二维材料的载流子能否被阿秒计时？",
                       keywords=["carrier", "timing", "attosecond"]),                        # 3/6 → 通过
        ]
        res = discovery.run(runner=self._runner([], {"candidates": mix}), now=self.NOW, input_dir=inp)
        self.assertEqual([r["title"] for r in res["registered"]],
                         ["混合证据之超快写入与对称性理论", "混合证据之三比三"], res)
        self.assertEqual([r["reason"] for r in res["rejected"]],
                         ["支撑文献仅 1/4 篇命中课题组范式（须 ≥2 篇且过半）",
                          "支撑文献仅 2/5 篇命中课题组范式（须 ≥2 篇且过半）"], res["rejected"])

    def test_rule_rejected_candidates_feed_back_into_prompt(self):
        """被硬规则拒收的候选记入审计，之后 14 天内回流进提示词（防模型天天原样重提）。"""
        from datetime import timedelta
        from topic_pipeline import discovery
        inp = self._papers()
        bad = self._cand(title="被拒的综述式候选", question="莫尔超晶格强场高次谐波研究的综述")
        first = discovery.run(runner=self._runner([], {"candidates": [bad]}), now=self.NOW, input_dir=inp)
        self.assertEqual(first["registered"], [])
        self.assertIn("discovery-2026-11-27.json", [p.name for p in (self.root / "_audit").glob("discovery-*.json")],
                      "即使零注册也要落审计——拒收记录是回流的来源")

        seen = []
        discovery.run(runner=self._runner(seen, {"candidates": []}), now=self.NOW + timedelta(days=1), input_dir=inp)
        system, user, _ = seen[0]
        self.assertIn("不要原样重提", system)
        self.assertIn("此前未通过硬规则的候选", user)
        self.assertIn("被拒的综述式候选", user)
        self.assertIn("可判定的问句", user, "回流须带拒收原因，模型才知道改什么")
        self.assertIn("一次最多提 8 个", system)          # v9.0.34：MAX_PROPOSE 5 → 8

        # 窗口外的旧审计不回流
        old = self.root / "_audit" / "discovery-2026-10-01.json"
        old.write_text(json.dumps({"rejected": [{"title": "十天半月之前的旧候选", "reason": "x"}]},
                                  ensure_ascii=False), encoding="utf-8")
        titles = [r["title"] for r in discovery.rule_rejected(self.NOW)]
        self.assertEqual(titles, ["被拒的综述式候选"])

    def test_two_runs_on_the_same_day_merge_into_one_audit(self):
        """v9.0.34：问题发现一天跑两次，审计文件按日期命名——第二次不得覆盖第一次。

        拒收原因回流（rule_rejected）与总览都只认 `discovery-<日期>.json` 这一个文件名：覆盖的话，
        早跑的拒收记录就回流不进晚跑的提示词，模型会把被拒的方向原样重提。
        """
        from datetime import timedelta
        from topic_pipeline import discovery
        inp = self._papers()
        bad = self._cand(title="早跑被拒的候选", question="莫尔超晶格强场高次谐波研究的综述")
        discovery.run(runner=self._runner([], {"candidates": [bad]}), now=self.NOW, input_dir=inp)
        later = self.NOW + timedelta(hours=2)
        second = discovery.run(runner=self._runner([], {"candidates": [self._cand()]}), now=later, input_dir=inp)
        self.assertEqual(len(second["registered"]), 1, second)
        files = sorted(p.name for p in (self.root / "_audit").glob("discovery-*.json"))
        self.assertEqual(files, ["discovery-2026-11-27.json"], "同一天的两次运行写同一个审计文件")
        audit = json.loads((self.root / "_audit" / "discovery-2026-11-27.json").read_text(encoding="utf-8"))
        self.assertEqual(len(audit["runs"]), 2, "runs 留每一次的明细")
        # 首轮零产出会触发带拒收原因的重试（mock 每次返回同一份输出），同一个被拒候选在首轮就记了两次——
        # 这里只断言「早跑的拒收记录还在」，不去数次数
        self.assertIn("早跑被拒的候选", [r["title"] for r in audit["rejected"]], "早跑的拒收记录不能被晚跑覆盖")
        self.assertEqual([r["title"] for r in audit["registered"]], [self._cand()["title"]], "注册记录是晚跑的那一个")
        self.assertEqual(audit["proposed"], 2, "提议数按当天累计")
        titles = [r["title"] for r in discovery.rule_rejected(later, audit_dir=self.root / "_audit")]
        self.assertEqual(titles, ["早跑被拒的候选"], "晚跑之后的回流仍读得到早跑的拒收原因")

    def test_candidates_beyond_quota_are_deferred_not_dropped(self):
        """配额满了之后仍合格的候选记为「顺延」并进审计，不静默丢弃。"""
        from topic_pipeline import discovery
        inp = self._papers()
        with tstate.state_lock():
            d = tstate.load_state()
            for i in range(2):
                tstate.upsert_topic(d, f"general-used-{i}-20261123",
                                    {"title": f"本周已用 {i}", "stage": "questions", "source": "daily-discovery",
                                     "created_at": "2026-11-23T00:00:00Z", "related": []})
            tstate.save_state(d)
        cands = [
            self._cand(title="转角双层体系中谐波偏振的拓扑读出",
                       question="转角双层体系的谐波偏振能否读出能带拓扑不变量？",
                       keywords=["twisted", "harmonic", "polarization"]),
            self._cand(title="椭圆偏振强场下二维材料的阿秒电离计时",
                       question="椭圆偏振强场下二维材料的阿秒电离时刻能否被量化？",
                       keywords=["elliptical", "ionization", "timing"]),
            self._cand(title="莫尔超晶格中强场高次谐波的阿秒动力学",
                       question="莫尔超晶格能否用高次谐波读出强场下的阿秒动力学？",
                       keywords=["moire", "attosecond", "hhg"]),
        ]
        res = discovery.run(runner=self._runner([], {"candidates": cands}), now=self.NOW, input_dir=inp)
        self.assertEqual(len(res["registered"]), 1, res)
        self.assertEqual(res["quota_left"], 0)
        self.assertEqual([r["title"] for r in res["deferred"]], [c["title"] for c in cands[1:]], res)
        audit = json.loads((self.root / "_audit" / "discovery-2026-11-27.json").read_text(encoding="utf-8"))
        self.assertEqual(len(audit["deferred"]), 2)
        self.assertEqual(sum(1 for r in tstate.load_state()["topics"].values()
                             if r.get("source") == "daily-discovery"), 3, "顺延的不注册")

    def test_cli_dispatch_discover_and_check_all(self):
        """CLI 分发：--discover 的输出带问句；--check-all 必须可达。

        回归（v8.0.166 开发中引入）：插入 --discover 分支时吃掉了 `if args.check_all:`
        这一行，全量自检的函数体变成不可达代码，而当时没有任何用例覆盖它。
        """
        from topic_pipeline import cli, discovery
        inp = self._papers()
        real_run = discovery.run

        def fixed_run(dry_run=False, runner=None):
            return real_run(dry_run=dry_run, runner=runner, now=self.NOW, input_dir=inp)

        buf = io.StringIO()
        with mock.patch.object(discovery, "run", fixed_run), \
                mock.patch.object(discovery, "_llm_json", return_value={"candidates": [self._cand()]}), \
                contextlib.redirect_stdout(buf):
            rc = cli.main(["--discover", "--dry-run"])
        out = buf.getvalue()
        self.assertEqual(rc, 0, out)
        for needle in ("每日问题发现：近 6 篇新文献", "通过 1 个", "(预览，未注册)", "问句: 莫尔超晶格能否"):
            self.assertIn(needle, out)
        self.assertEqual(tstate.load_state()["topics"], {}, "dry-run 不注册")

        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc = cli.main(["--check-all"])
        self.assertEqual(rc, 0, buf.getvalue())
        self.assertIn("无 kickoff/ready 课题", buf.getvalue())


class _GitRepoTopicBase(TopicPipelineBase):
    """临时数据域同构为生产布局的 git 仓库（<tmp>/research_topics/），供快照提交集成测试使用。"""

    def _git(self, *args):
        env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
        # core.quotepath=off：中文文件名（如启动包总览）不被转义加引号，路径判断才准
        return subprocess.run(["git", "-c", "core.quotepath=off", *args], cwd=self._tmp.name,
                              capture_output=True, text=True, env=env)

    def _track_root(self):
        """git init + 初始提交，返回初始 HEAD。"""
        hooks = Path(self._tmp.name) / "no-hooks"
        hooks.mkdir(exist_ok=True)
        self._git("init", "-q")
        for k, v in (("user.email", "t@example.com"), ("user.name", "t"),
                     ("commit.gpgsign", "false"), ("core.hooksPath", str(hooks))):
            self._git("config", k, v)
        self._git("add", "-A")
        self._git("commit", "-q", "-m", "init")
        return self._git("rev-parse", "HEAD").stdout.strip()

    def _committed_since(self, base):
        return self._git("diff", "--no-renames", "--name-only", base, "HEAD").stdout.split()

    def _pending(self):
        return self._git("status", "--porcelain", "--", "research_topics").stdout


@unittest.skipUnless(shutil.which("git"), "需要 git")
class TestDailySnapshotCommit(_GitRepoTopicBase):
    """v8.0.163：每日 worker 跑完即提交生产数据。

    动机（2026-11-23 事故）：09:30 worker 的产出直到 17:53 才提交，其间 15:19 被
    一次 git 回退吞掉状态记录。末尾的 test_uncommitted_output_is_lost_to_git_revert
    是事故的对照组，test_committed_output_survives_git_revert 是处置组。
    """

    def test_daily_run_commits_worker_output(self):
        tid = self._register()["topic_id"]
        base = self._track_root()
        res = daily.run_daily(runner=self._mock_runner(tid))
        sc = res["snapshot_commit"]
        self.assertTrue(sc["ok"] and sc.get("commit"), sc)
        committed = self._committed_since(base)
        self.assertIn("research_topics/_topics.json", committed)
        self.assertTrue(all(p.startswith("research_topics/") for p in committed), committed)
        stage = tstate.load_state()["topics"][tid]["stage"]
        self.assertIn(f"research_topics/{stage}/{tid}/topic-report.md", committed)
        self.assertEqual(self._pending(), "", "worker 的产出应全部提交，无残留")
        self.assertTrue(self._git("log", "-1", "--format=%s").stdout.startswith(f"topics: 每日深研自动提交 {tid}"))

    def test_committed_output_survives_git_revert(self):
        # 处置组：产出已提交 → 会话在工作区上整树回退 + 清未跟踪文件也丢不掉
        tid = self._register()["topic_id"]
        self._track_root()
        daily.run_daily(runner=self._mock_runner(tid))
        self._git("checkout", "--", ".")
        self._git("clean", "-fdq")
        self.assertEqual(self._git("status", "--porcelain").stdout, "")
        self.assertEqual(tstate.load_state()["topics"][tid]["stage"], "ready")
        self.assertEqual(tstate.stage_dir_issues(tid, "ready", require_report=True), [])
        self.assertEqual(tstate.stage_copies(tid), [self.root / "ready" / tid])

    def test_uncommitted_output_is_lost_to_git_revert(self):
        # 对照组（事故复现）：不提交就回退 → 状态记录被打回注册态，整包消失
        tid = self._register()["topic_id"]
        self._track_root()
        noop = {"ok": True, "skipped": "测试停用提交"}
        with mock.patch.object(snapshot, "commit_topics", return_value=noop):
            res = daily.run_daily(runner=self._mock_runner(tid))
        self.assertEqual(res["snapshot_commit"], noop)
        self._git("checkout", "--", ".")
        self._git("clean", "-fdq")
        self.assertEqual(tstate.load_state()["topics"][tid]["stage"], "questions")
        self.assertFalse(any((p / "topic-report.md").exists() for p in tstate.stage_copies(tid)))

    def test_daily_dry_run_does_not_commit(self):
        tid = self._register()["topic_id"]
        base = self._track_root()
        res = daily.run_daily(dry_run=True, runner=self._mock_runner(tid))
        self.assertNotIn("snapshot_commit", res)
        self.assertEqual(self._git("rev-parse", "HEAD").stdout.strip(), base)
        self.assertEqual(self._git("diff", "--cached", "--name-only").stdout, "")

    def test_daily_empty_queue_has_no_snapshot(self):
        self.assertNotIn("snapshot_commit", daily.run_daily())

    def test_daily_cli_exits_nonzero_when_commit_fails(self):
        tid = self._register()["topic_id"]
        self._track_root()
        failed = {"ok": False, "error": "git add 失败: index.lock: File exists"}
        buf = io.StringIO()
        with mock.patch.object(snapshot, "commit_topics", return_value=failed), \
                mock.patch.object(deep_research, "run_hermes", self._mock_runner(tid)), \
                contextlib.redirect_stdout(buf):
            rc = cli.main(["--daily"])
        self.assertEqual(rc, 1)
        self.assertIn("生产数据未提交", buf.getvalue())
        self.assertEqual(tstate.load_state()["topics"][tid]["stage"], "ready", "深研产出不受影响")

    def test_daily_cli_prints_commit(self):
        tid = self._register()["topic_id"]
        self._track_root()
        buf = io.StringIO()
        with mock.patch.object(deep_research, "run_hermes", self._mock_runner(tid)), \
                contextlib.redirect_stdout(buf):
            rc = cli.main(["--daily"])
        self.assertEqual(rc, 0)
        self.assertIn("生产数据已提交", buf.getvalue())


@unittest.skipUnless(shutil.which("git"), "需要 git")
class TestWeekendBridgeSnapshot(_GitRepoTopicBase):
    """v8.0.163：周末输入链三个写入点（注册 / 知识卡注入 / 补充信息源）写完即提交。"""

    def test_weekend_bridge_writes_are_committed(self):
        tid = self._register()["topic_id"]
        base = self._track_root()
        day = datetime.now(timezone.utc).strftime("%Y%m%d")

        er = weekend_bridge.enrich_from_idea_v8(tid, {"cluster_id": "c1", "background": "b", "gap": "g"})
        self.assertTrue(er["snapshot_commit"]["ok"] and er["snapshot_commit"].get("commit"), er)
        self.assertIn(f"research_topics/questions/{tid}/01_background/knowledge-card-{day}.md",
                      self._committed_since(base))
        h1 = self._git("rev-parse", "HEAD").stdout.strip()

        ok = weekend_bridge.write_supplementary_sources_v8(
            tid, {"member_summaries": [{"source_id": "s1", "title": "P1", "summary": "摘要"}]},
            {"s1": {"title": "P1", "summary": "摘要", "path": "p.md"}})
        self.assertTrue(ok)
        self.assertIn(f"research_topics/questions/{tid}/01_background/supplementary-sources-{day}.json",
                      self._committed_since(h1))
        h2 = self._git("rev-parse", "HEAD").stdout.strip()

        rr = weekend_bridge.register_from_idea_v8({"title": "簇知识", "background": "x", "gap": "y",
                                                   "cluster_id": "c9", "keywords": ["Floquet Engineering"]})
        self.assertTrue(rr["registered"], rr)
        self.assertTrue(rr["snapshot_commit"].get("commit"), rr)
        self.assertIn(f"research_topics/questions/{rr['topic_id']}/topic-card.md",
                      self._committed_since(h2))
        self.assertEqual(self._pending(), "")


class TestReadyReworkAndTopicLock(TopicPipelineBase):
    """v9.0.4：ready 返工进队列 + 单列配额 + per-topic 写入锁。"""

    def _to_ready(self, slug="rework-ready"):
        tid = self._register(slug=slug)["topic_id"]
        deep_research.deep_dive(tid, runner=self._mock_runner(tid))
        assemble.assemble_report(tid)
        chk = acceptance.check_topic(tid)
        self.assertTrue(chk["verdict"]["passed"])
        return tid

    def test_ready_fresh_pass_not_queued(self):
        tid = self._to_ready()
        with mock.patch("topic_pipeline.arbiter.latest_verdicts",
                        return_value={tid: {"verdict": "pass", "digest": "same"}}), \
                mock.patch("topic_pipeline.arbiter._scheme_digest", return_value="same"):
            q = daily.queue_head(1, ready_limit=1)
        self.assertEqual(q, [], "无返工信号的 ready 包不进队列")

    def test_ready_arbitral_gaps_queued_as_rework(self):
        tid = self._to_ready("rework-gaps")
        with tstate.state_lock():
            d = tstate.load_state()
            tstate.upsert_topic(d, tid, {"arbitral_gaps": ["改方法"]})
            tstate.save_state(d)
        q = daily.queue_head(1, ready_limit=1)
        self.assertEqual([x["topic_id"] for x in q], [tid])
        self.assertTrue(q[0].get("rework"))
        self.assertIn("返工", q[0]["why"])

    def test_ready_default_ready_limit_zero_keeps_old_behavior(self):
        """缺省 ready_limit=0：历史调用方（含旧测试）不受影响。"""
        tid = self._to_ready("rework-off")
        with tstate.state_lock():
            d = tstate.load_state()
            tstate.upsert_topic(d, tid, {"arbitral_gaps": ["改方法"]})
            tstate.save_state(d)
        self.assertEqual(daily.queue_head(1), [])

    def test_ready_limit_is_separate_from_new_candidate_quota(self):
        """ready 返工配额与 daily_quota 分开：一个候选 + 一个返工同时进队。"""
        rework = self._to_ready("rework-sep")
        with tstate.state_lock():
            d = tstate.load_state()
            tstate.upsert_topic(d, rework, {"arbitral_gaps": ["改方法"]})
            tstate.save_state(d)
        fresh = self._register(slug="rework-new")["topic_id"]
        batch = daily.queue_head(1, ready_limit=1)
        ids = [x["topic_id"] for x in batch]
        self.assertIn(fresh, ids, "新候选占 daily_quota")
        self.assertIn(rework, ids, "返工占单列配额，不与之争抢")

    def test_topic_lock_serializes_same_id_and_allows_other_id(self):
        """同一课题锁互斥、不同课题互不阻塞（per-topic 的核心契约）。"""
        a = tstate.topic_lock("general-a-20260101", blocking=False)
        b2 = tstate.topic_lock("general-b-20260101", blocking=False)
        b2.__enter__()
        try:
            a.__enter__()
            try:
                with self.assertRaises(TimeoutError):
                    dup = tstate.topic_lock("general-a-20260101", blocking=False)
                    dup.__enter__()
            finally:
                a.__exit__(None, None, None)
        finally:
            b2.__exit__(None, None, None)

    def test_daily_uses_per_topic_lock(self):
        """run_daily 处理每个包时持 per-topic 锁（锁忙则跳过该包）。"""
        tid = self._register(slug="rework-lock")["topic_id"]
        seen = []
        orig = tstate.topic_lock

        def spy(topic_id, blocking=True):
            seen.append((topic_id, blocking))
            return orig(topic_id, blocking=blocking)

        with mock.patch.object(tstate, "topic_lock", side_effect=spy):
            daily.run_daily(runner=self._mock_runner(tid), gate=False)
        self.assertTrue(any(t == tid and b is False for t, b in seen), seen)


class TestReadyReworkAndTopicLock(TopicPipelineBase):
    """v9.0.4：ready 返工进队列 + 单列配额 + per-topic 写入锁。"""

    def _to_ready(self, slug="rework-ready"):
        tid = self._register(slug=slug)["topic_id"]
        deep_research.deep_dive(tid, runner=self._mock_runner(tid))
        assemble.assemble_report(tid)
        chk = acceptance.check_topic(tid)
        self.assertTrue(chk["verdict"]["passed"])
        return tid

    def test_ready_fresh_pass_not_queued(self):
        tid = self._to_ready()
        with mock.patch("topic_pipeline.arbiter.latest_verdicts",
                        return_value={tid: {"verdict": "pass", "digest": "same"}}), \
                mock.patch("topic_pipeline.arbiter._scheme_digest", return_value="same"):
            q = daily.queue_head(1, ready_limit=1)
        self.assertEqual(q, [], "无返工信号的 ready 包不进队列")

    def test_ready_arbitral_gaps_queued_as_rework(self):
        tid = self._to_ready("rework-gaps")
        with tstate.state_lock():
            d = tstate.load_state()
            tstate.upsert_topic(d, tid, {"arbitral_gaps": ["改方法"]})
            tstate.save_state(d)
        q = daily.queue_head(1, ready_limit=1)
        self.assertEqual([x["topic_id"] for x in q], [tid])
        self.assertTrue(q[0].get("rework"))
        self.assertIn("返工", q[0]["why"])

    def test_ready_default_ready_limit_zero_keeps_old_behavior(self):
        tid = self._to_ready("rework-off")
        with tstate.state_lock():
            d = tstate.load_state()
            tstate.upsert_topic(d, tid, {"arbitral_gaps": ["改方法"]})
            tstate.save_state(d)
        self.assertEqual(daily.queue_head(1), [])

    def test_ready_limit_is_separate_from_new_candidate_quota(self):
        rework = self._to_ready("rework-sep")
        with tstate.state_lock():
            d = tstate.load_state()
            tstate.upsert_topic(d, rework, {"arbitral_gaps": ["改方法"]})
            tstate.save_state(d)
        fresh = self._register(slug="rework-new", title="新候选", problem="新候选：能否用飞秒脉冲探测莫尔超晶格能带重构")["topic_id"]
        batch = daily.queue_head(1, ready_limit=1)
        ids = [x["topic_id"] for x in batch]
        self.assertIn(fresh, ids, "新候选占 daily_quota")
        self.assertIn(rework, ids, "返工占单列配额")

    def test_topic_lock_serializes_same_id(self):
        a = tstate.topic_lock("general-a-20260101", blocking=False)
        b = tstate.topic_lock("general-b-20260101", blocking=False)
        b.__enter__()
        try:
            a.__enter__()
            try:
                with self.assertRaises(TimeoutError):
                    dup = tstate.topic_lock("general-a-20260101", blocking=False)
                    dup.__enter__()
            finally:
                a.__exit__(None, None, None)
        finally:
            b.__exit__(None, None, None)

    def test_daily_uses_per_topic_lock(self):
        tid = self._register(slug="rework-lock")["topic_id"]
        seen = []
        orig = tstate.topic_lock
        def spy(topic_id, blocking=True):
            seen.append((topic_id, blocking))
            return orig(topic_id, blocking=blocking)
        with mock.patch.object(tstate, "topic_lock", side_effect=spy):
            daily.run_daily(runner=self._mock_runner(tid), gate=False)
        self.assertTrue(any(t == tid and b is False for t, b in seen), seen)


if __name__ == "__main__":
    unittest.main()


class TestDailyKickoffGapPickup(TopicPipelineBase):
    """v8.0.0 补：kickoff 缺口课题纳入每日续研队列（迁移课题自动补齐路径）。"""

    def test_kickoff_gap_topic_picked_when_no_questions(self):
        tid_res = self._register()
        tid = tid_res["topic_id"]
        runner = self._mock_runner(tid)
        deep_research.deep_dive(tid, runner=runner)
        assemble.assemble_report(tid)
        # 人为制造缺口：删掉 method pack → check 记录缺口
        pack = Path(tstate.topic_dir(tid)) / "03_scheme" / "kb-methods-pack.md"
        pack.unlink()
        acceptance.check_topic(tid)
        data = tstate.load_state()
        self.assertTrue(data["topics"][tid].get("check_gaps"))
        self.assertEqual(data["topics"][tid]["stage"], "kickoff")
        # 队列应取到该 kickoff 缺口课题（questions 为空）
        q = daily.queue_head(2)
        self.assertEqual([x["topic_id"] for x in q], [tid])

    def test_kickoff_without_gap_not_picked(self):
        # 无缺口的 kickoff（材料齐全但不晋级——例如 G2 差一条且 related 缺失被人工补上）
        tid_res = self._register()
        tid = tid_res["topic_id"]
        with tstate.state_lock():
            d = tstate.load_state()
            tstate.set_stage(d, tid, "kickoff", "测试")
            tstate.upsert_topic(d, tid, {"deep_dive_gaps": [], "check_gaps": []})
            tstate.save_state(d)
        self.assertEqual(daily.queue_head(3), [])


class TestTransitionInvariant(TopicPipelineBase):
    """v8.0.1 补：「阶段即目录」不变量——所有流转必须物理搬移目录。"""

    def _to_ready(self):
        tid_res = self._register()
        tid = tid_res["topic_id"]
        deep_research.deep_dive(tid, runner=self._mock_runner(tid))
        assemble.assemble_report(tid)
        chk = acceptance.check_topic(tid)
        self.assertTrue(chk["verdict"]["passed"], chk["verdict"]["gaps"])
        return tid

    def test_check_promotion_moves_dir_to_ready(self):
        tid = self._to_ready()
        self.assertTrue((self.root / "ready" / tid).exists(),
                        "自检晋级后目录应物理搬到 ready/")
        self.assertFalse((self.root / "kickoff" / tid).exists())

    def test_activate_moves_dir_to_active(self):
        tid = self._to_ready()
        moved = tstate.transition(tid, "active", "测试启动")
        self.assertEqual(moved["from"], "ready")
        self.assertTrue((self.root / "active" / tid).exists())
        self.assertFalse((self.root / "ready" / tid).exists())
        data = tstate.load_state()
        self.assertEqual(data["topics"][tid]["stage"], "active")

    def test_archive_moves_dir(self):
        tid = self._to_ready()
        tstate.transition(tid, "active", "测试")
        tstate.transition(tid, "archive", "测试归档")
        self.assertTrue((self.root / "archive" / tid).exists())
        self.assertFalse((self.root / "active" / tid).exists())

    def test_reject_moves_any_stage_dir_to_ledger(self):
        tid = self._to_ready()
        with tstate.state_lock():
            d = tstate.load_state()
            tstate.reject_topic(d, tid, "测试否决")
            tstate.save_state(d)
        moved = tstate.move_to_rejected(tid)
        self.assertTrue(moved and Path(moved).exists())
        self.assertTrue((self.root / "_rejected-questions" / tid).exists())
        self.assertFalse((self.root / "ready" / tid).exists())

    def test_transition_rejects_unknown_topic_and_stage(self):
        with self.assertRaises(KeyError):
            tstate.transition("general-nope-20260101", "active")
        with self.assertRaises(ValueError):
            tstate.transition(self._register()["topic_id"], "bogus-stage")

    # ---------------- v8.0.161 阶段目录冲突护栏（2026-11-24 ati-holography 假就绪实例）

    def _split_topic(self):
        """复刻现场：状态被重置回 questions，questions/ 与 ready/ 各有一个空壳，
        kickoff/ 留着完整包。"""
        tid = self._register()["topic_id"]
        deep_research.deep_dive(tid, runner=self._mock_runner(tid))
        with tstate.state_lock():
            d = tstate.load_state()
            tstate.set_stage(d, tid, "questions", "测试：模拟状态被重置回注册态")
            tstate.save_state(d)
        for stub in ("questions", "ready"):
            (self.root / stub / tid).mkdir(parents=True)
            (self.root / stub / tid / "topic-card.md").write_text("# 空壳\n", encoding="utf-8")
        return tid

    def _snapshot(self, tid):
        return {p.relative_to(self.root).as_posix(): p.stat().st_size
                for st in constants.STAGES
                for p in (self.root / st / tid).rglob("*") if p.is_file()}

    def _to_kickoff_package(self):
        tid = self._register()["topic_id"]
        deep_research.deep_dive(tid, runner=self._mock_runner(tid))
        assemble.assemble_report(tid)
        return tid

    def test_transition_conflict_keeps_state_and_dirs(self):
        tid = self._register()["topic_id"]
        leftover = self.root / "kickoff" / tid
        leftover.mkdir(parents=True)
        (leftover / "topic-card.md").write_text("残留\n", encoding="utf-8")
        with self.assertRaises(tstate.StageDirConflict) as cm:
            tstate.transition(tid, "kickoff", "进入深研")
        self.assertIn("kickoff", str(cm.exception))
        rec = tstate.load_state()["topics"][tid]
        self.assertEqual(rec["stage"], "questions", "冲突时状态不得前进")
        self.assertEqual(len(rec["stage_history"]), 1)
        self.assertEqual(len(tstate.stage_copies(tid)), 2)
        self.assertTrue((self.root / "questions" / tid).exists())
        self.assertEqual((leftover / "topic-card.md").read_text(encoding="utf-8"), "残留\n",
                         "残留目录不得被覆盖")

    def test_transition_ambiguous_copies_raise(self):
        tid = self._register()["topic_id"]
        for st in ("kickoff", "ready"):
            (self.root / st / tid).mkdir(parents=True)
        with self.assertRaises(tstate.StageDirConflict):
            tstate.transition(tid, "active", "测试启动")
        self.assertEqual(tstate.load_state()["topics"][tid]["stage"], "questions")
        self.assertFalse((self.root / "active" / tid).exists())

    def test_transition_idempotent_when_dir_already_in_place(self):
        tid = self._register()["topic_id"]
        moved = tstate.move_topic_dir(tid, "kickoff")  # 目录先行、状态落后
        self.assertEqual(Path(moved), self.root / "kickoff" / tid)
        res = tstate.transition(tid, "kickoff", "进入深研")
        self.assertEqual(Path(res["dir"]), self.root / "kickoff" / tid)
        self.assertEqual(tstate.load_state()["topics"][tid]["stage"], "kickoff")
        self.assertEqual(len(tstate.stage_copies(tid)), 1)

    def test_transition_single_stray_copy_is_reconciled(self):
        # 状态领先于目录（记 ready，目录还在 kickoff/，单副本）→ 重发流转即收口
        tid = self._to_kickoff_package()
        with tstate.state_lock():
            d = tstate.load_state()
            tstate.set_stage(d, tid, "ready", "测试：状态领先于目录")
            tstate.save_state(d)
        tstate.transition(tid, "ready", "补发流转")
        self.assertTrue((self.root / "ready" / tid / "topic-report.md").exists())
        self.assertFalse((self.root / "kickoff" / tid).exists())

    def test_daily_refuses_split_topic_and_flags_human(self):
        tid = self._split_topic()
        before = self._snapshot(tid)

        def must_not_run(profile, prompt, timeout=900):
            raise AssertionError("目录冲突时不得派活深研")

        res = daily.run_daily(runner=must_not_run)
        self.assertIn("阶段目录冲突", res["summary"])
        self.assertTrue(res["results"][0]["deep_dive"]["stage_dir_conflict"])
        self.assertEqual(res["results"][0]["check"], {"skipped": "阶段目录冲突"})
        rec = tstate.load_state()["topics"][tid]
        self.assertEqual(rec["stage"], "questions", "冲突时状态不得前进")
        self.assertTrue(rec["needs_human"])
        self.assertIn("阶段目录冲突", rec["check_gaps"][0])
        self.assertEqual(self._snapshot(tid), before, "冲突时目录不得改动")
        self.assertEqual(daily.queue_head(3), [], "挂起后不得再进每日队列")

    def test_check_blocked_by_leftover_ready_stub_then_recovers(self):
        tid = self._to_kickoff_package()
        stub = self.root / "ready" / tid
        stub.mkdir(parents=True)
        (stub / "topic-card.md").write_text("# 空壳\n", encoding="utf-8")
        chk = acceptance.check_topic(tid)
        self.assertTrue(chk["verdict"]["passed"], "六项本身应全过")
        self.assertFalse(chk["success"])
        self.assertTrue(chk["stage_dir_conflict"])
        self.assertTrue(chk["verdict"]["dir_issues"])
        rec = tstate.load_state()["topics"][tid]
        self.assertEqual(rec["stage"], "kickoff", "目录冲突时不得晋级")
        self.assertTrue(rec["needs_human"])
        self.assertEqual((stub / "topic-card.md").read_text(encoding="utf-8"), "# 空壳\n",
                         "空壳不得被覆盖")
        self.assertTrue((self.root / "kickoff" / tid / "topic-report.md").exists())
        # 人工清掉空壳后复检 → 晋级并清挂起标记
        (stub / "topic-card.md").unlink()
        stub.rmdir()
        chk2 = acceptance.check_topic(tid)
        self.assertTrue(chk2["success"] and chk2["verdict"]["passed"], chk2)
        rec2 = tstate.load_state()["topics"][tid]
        self.assertEqual(rec2["stage"], "ready")
        self.assertFalse(rec2["needs_human"])
        self.assertEqual(rec2["check_gaps"], [])
        self.assertEqual(rec2["stage_dir_conflict"], [])
        self.assertTrue((self.root / "ready" / tid / "topic-report.md").exists())
        self.assertFalse((self.root / "kickoff" / tid).exists())

    def test_check_flags_ready_topic_with_stray_copy(self):
        tid = self._to_ready()
        stray = self.root / "kickoff" / tid
        stray.mkdir(parents=True)
        (stray / "topic-card.md").write_text("# 游离副本\n", encoding="utf-8")
        chk = acceptance.check_topic(tid)
        self.assertTrue(chk["verdict"]["passed"] and not chk["success"])
        rec = tstate.load_state()["topics"][tid]
        self.assertEqual(rec["stage"], "ready")
        self.assertTrue(rec["needs_human"])
        self.assertTrue(any("阶段目录重复" in g for g in rec["check_gaps"]))
        self.assertEqual((stray / "topic-card.md").read_text(encoding="utf-8"), "# 游离副本\n",
                         "自检不得擅自删除副本")

    def test_stage_dir_issues(self):
        tid = self._register()["topic_id"]
        self.assertEqual(tstate.stage_dir_issues(tid, "questions"), [])
        self.assertEqual(
            tstate.stage_dir_issues(tid, "ready"),
            [f"阶段目录缺失: {tid} 状态为 ready 但 ready/ 下无目录（磁盘副本在: questions）",
             f"阶段目录重复: {tid} 在 ready/ 之外另有副本: questions"])
        shutil.move(str(self.root / "questions" / tid), str(self.root / "ready" / tid))
        self.assertEqual(tstate.stage_dir_issues(tid, "ready"), [])
        self.assertEqual(tstate.stage_dir_issues(tid, "ready", require_report=True),
                         [f"启动包不完整: {tid} 的 ready/ 目录缺 topic-report.md"])
        self.assertEqual(tstate.stage_dir_issues("general-nope-20260101", "ready"),
                         ["阶段目录缺失: general-nope-20260101 状态为 ready 但 ready/ 下无目录（磁盘无目录）"])

    def test_cli_activate_and_archive_abort_on_dir_conflict(self):
        tid = self._register()["topic_id"]
        (self.root / "ready" / tid).mkdir(parents=True)
        for flag in ("--activate", "--archive"):
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                rc = cli.main([flag, tid])
            self.assertEqual(rc, 1, flag)
            self.assertIn("中止（状态未变）", buf.getvalue())
        self.assertEqual(tstate.load_state()["topics"][tid]["stage"], "questions")
        self.assertFalse((self.root / "active" / tid).exists())
        self.assertFalse((self.root / "archive" / tid).exists())

    def test_migration_backfills_novelty(self):
        self._mk_legacy_two() if hasattr(self, "_mk_legacy_two") else None
        d1 = migration.LEGACY_ROOT / "optimizing" / "general-mo-a-20260101"
        d1.mkdir(parents=True)
        (d1 / "00_research_idea.md").write_text("# 设想\n\n## 核心科学问题\n\n莫尔平带轨道磁矩测量。\n", encoding="utf-8")
        d2 = migration.LEGACY_ROOT / "optimizing" / "general-mo-b-20260101"
        d2.mkdir(parents=True)
        (d2 / "00_research_idea.md").write_text("# 设想\n\n## 核心科学问题\n\n声子谱中子散射测量方案。\n", encoding="utf-8")
        report = migration.migrate_v7(dry_run=False)
        data = tstate.load_state()
        for tid in ("general-mo-a-20260101", "general-mo-b-20260101"):
            nov = data["topics"][tid].get("novelty") or {}
            self.assertIn("max_score", nov, f"{tid} 缺新颖性回填")
            self.assertLess(nov["max_score"], 1.0, "相似度对照须排除自身")


class TestFairQueueAndFallback(TopicPipelineBase):
    """v9.0.21：公平队首（最久未触碰优先）+ 限流型失败当日续跑。

    背景（2026-12-01~08 实况）：kickoff 枚举按字母序，attosecond-light-field 限流连败、
    每天被重选，独占唯一深研槽 7 天；chiral-hhg（12-02 起 background 缺口）被饿 6 天，
    questions 里 5 个新候选（最老 11-30）8 天无人开题。
    本类用例在旧代码（字母序 / 失败即弃整天）下必然失败。
    """

    def _set_rec(self, tid, **fields):
        with tstate.state_lock():
            d = tstate.load_state()
            tstate.upsert_topic(d, tid, fields)
            tstate.save_state(d)

    def _to_kickoff_gap(self, tid, gap="background"):
        with tstate.state_lock():
            d = tstate.load_state()
            tstate.set_stage(d, tid, "kickoff", "测试置入")
            tstate.upsert_topic(d, tid, {"deep_dive_gaps": [gap]})
            tstate.save_state(d)

    def test_kickoff_fair_order_by_touch(self):
        """同阶段内最久未触碰者优先：字母序靠前但刚失败的排到队尾。"""
        starved = self._register(title="被饿课题手性甄别", slug="fair-starved",
                                 problem="线偏振谐波手性能否甄别材料手性")["topic_id"]
        hogger = self._register(title="占槽课题条纹测量", slug="fair-hogger",
                                problem="阿秒条纹能否测量量子相位")["topic_id"]
        for tid in (starved, hogger):
            self._to_kickoff_gap(tid)
        # 占槽者今天刚失败（触碰=现在）；被饿者 6 天前触碰——旧字母序（hogger<s tarved）会反着选
        self._set_rec(hogger, last_worker_at="2026-12-08T01:30:00Z")
        self._set_rec(starved, last_worker_at="2026-12-02T01:38:00Z")
        ids = [x["topic_id"] for x in daily.queue_head(10)]
        self.assertEqual(ids, [starved, hogger], "最久未触碰的先得到槽位")

    def test_interrupted_marker_requeues(self):
        """v9.0.25：被外杀的 run（残留 running 标记、pid 已死）进队列续跑。

        背景（2026-12-10~11 实况）：gateway 对 cron job 有 60 分钟墙上钟硬顶，
        worker 被杀时来不及写缺口信号、finally 清标记也被跳过——旧代码下该包
        对 queue_head 永远不可见，成为无人续跑的僵尸（4 个包快照断流 48 小时）。
        pid 仍存活的（正在本机深研）照旧不可见。
        """
        import subprocess
        import sys as _sys
        # 已死 pid：真起一个子进程并回收，保证 kill(pid,0) 抛 ProcessLookupError
        proc = subprocess.Popen([_sys.executable, "-c", "pass"])
        proc.wait()
        zombie = self._register(title="中断续跑课题", slug="fair-zombie",
                                problem="多体隧穿能否非绝热分解")["topic_id"]
        with tstate.state_lock():
            d = tstate.load_state()
            tstate.set_stage(d, zombie, "kickoff", "测试置入")
            tstate.upsert_topic(d, zombie, {"deep_dive_running":
                                            {"at": "2026-12-11T08:30:00Z", "pid": proc.pid}})
            tstate.save_state(d)
        head = daily.queue_head(10)
        self.assertIn(zombie, [x["topic_id"] for x in head],
                      "残留死 pid 标记的包必须进队列（深研中断待续）")
        self.assertEqual(next(x["why"] for x in head if x["topic_id"] == zombie), "深研中断待续")
        # pid 存活（本测试进程）→ 正在深研，不可见
        self._set_rec(zombie, deep_dive_running={"at": "2026-12-11T08:30:00Z",
                                                 "pid": __import__("os").getpid()})
        self.assertNotIn(zombie, [x["topic_id"] for x in daily.queue_head(10)],
                         "活 pid 的 running 标记＝正在深研，队列须跳过")

    def test_kickoff_untouched_sorts_by_created_at(self):
        """从未被 worker 触碰的课题按注册时间排序（老的先）。"""
        late = self._register(title="新注册课题", slug="fair-new-q",
                              problem="非平衡分布能否谐波读取")["topic_id"]
        early = self._register(title="早注册课题", slug="fair-old-q",
                               problem="激子关联能否调制二次谐波")["topic_id"]
        self._set_rec(late, created_at="2026-12-07T00:00:00Z")
        self._set_rec(early, created_at="2026-11-30T00:00:00Z")
        ids = [x["topic_id"] for x in daily.queue_head(10)]
        self.assertEqual(ids, [early, late], "未触碰的按注册时间从老到新")

    def test_kickoff_phase_precedes_questions(self):
        """阶段优先级不变（v8.0.208）：在途优先于新候选，即使候选更老。"""
        inflight = self._register(title="在途优先验证", slug="fair-phase-k",
                                  problem="Floquet 工程能否切换晶格")["topic_id"]
        candidate = self._register(title="更老候选验证", slug="fair-phase-q",
                                   problem="拓扑反演能否全光实现")["topic_id"]
        self._to_kickoff_gap(inflight)
        self._set_rec(inflight, last_worker_at="2026-12-08T02:00:00Z")  # 刚被触碰
        self._set_rec(candidate, created_at="2026-01-01T00:00:00Z")     # 远更老
        ids = [x["topic_id"] for x in daily.queue_head(10)]
        self.assertEqual(ids, [inflight, candidate], "kickoff 在途整体先于 questions")

    def test_run_daily_touches_and_falls_back(self):
        """限流型失败：触碰写入 + 当日回队尾 + 当场续跑下一个课题。"""
        a = self._register(title="限流失败课题", slug="fair-fb-fail",
                           problem="强场载流子能否瞬态成像")["topic_id"]
        b = self._register(title="当日续跑课题", slug="fair-fb-ok",
                           problem="贝里曲率能否谐波反演")["topic_id"]
        self._set_rec(a, created_at="2026-11-30T00:00:00Z")
        self._set_rec(b, created_at="2026-12-01T00:00:00Z")
        ok_runner = self._mock_runner(b)

        def runner(profile, prompt, timeout=900):
            if a in (prompt or ""):
                return {"success": False, "output": "",
                        "error": "API 错误特征命中: API call failed", "elapsed_s": 0.1}
            return ok_runner(profile, prompt, timeout=timeout)

        res = daily.run_daily(runner=runner, gate=False)
        self.assertEqual([r["topic_id"] for r in res["results"]], [a, b], res["summary"])
        self.assertEqual(res.get("fallback"), [b], "失败后当日续跑拉入下一个课题")
        data = tstate.load_state()
        for tid in (a, b):
            self.assertTrue(data["topics"][tid].get("last_worker_at"), f"{tid} 须写触碰时间")
        self.assertEqual(data["topics"][a].get("deep_dive_gaps"), ["background"])
        self.assertTrue(any(f["topic_id"] == a for f in res.get("run_failed") or []))

    def test_fallback_bounded(self):
        """级联限流时至多处理 quota + 2 个课题（不把整天烧在重试上）。"""
        tids = []
        problems = ["谐波圆二色符号能否作为手性判据", "能谷极化能否用线偏振泵浦写入",
                    "相干声子能否调制谐波产率", "Keldysh 交叉区隧穿通道占比能否定标"]
        for i, (slug, prob) in enumerate(zip(("fair-bf-a", "fair-bf-b", "fair-bf-c", "fair-bf-d"), problems)):
            tids.append(self._register(title=f"连锁限流课题{i}", slug=slug, problem=prob)["topic_id"])
            self._set_rec(tids[-1], created_at=f"2026-11-2{i}T00:00:00Z")

        def fail_runner(profile, prompt, timeout=900):
            return {"success": False, "output": "",
                    "error": "API 错误特征命中: API call failed", "elapsed_s": 0.1}

        # v9.0.27：关掉「墙时还够就继续取」（daily_fill_budget）单测续跑上限本身
        with mock.patch.object(daily, "_config", return_value={"daily_fill_budget": False}):
            res = daily.run_daily(runner=fail_runner, gate=False)
        processed = [r["topic_id"] for r in res["results"]]
        self.assertEqual(processed, tids[:3], "quota=1 + 续跑 ≤2 → 至多 3 个课题")
        self.assertEqual(res.get("fallback"), tids[1:3])

    def test_non_quota_failure_does_not_fall_back(self):
        """超时型失败不触发当日续跑（走原有「下次运行续研」路径）。"""
        a = self._register(title="超时失败课题", slug="fair-to-fail",
                           problem="时间分辨谱能否分辨序参量")["topic_id"]
        b = self._register(title="不应被拉入课题", slug="fair-to-skip",
                           problem="量子度规能否光学提取")["topic_id"]
        self._set_rec(a, created_at="2026-11-30T00:00:00Z")
        self._set_rec(b, created_at="2026-12-01T00:00:00Z")

        def runner(profile, prompt, timeout=900):
            return {"success": False, "output": "", "error": "hermes agent 超时（1800s）", "elapsed_s": 0.1}

        # v9.0.27：关掉补位（daily_fill_budget）单测「限流型才续跑」这条判据本身
        with mock.patch.object(daily, "_config", return_value={"daily_fill_budget": False}):
            res = daily.run_daily(runner=runner, gate=False)
        self.assertEqual([r["topic_id"] for r in res["results"]], [a], res["summary"])
        self.assertNotIn("fallback", res)


class TestDiscoveryDeferredQueue(TopicPipelineBase):
    """v9.0.22（C-1）：顺延候选保留入队——配额满后合格候选不再丢弃。

    背景（12-03→12-08 五天空窗实测）：周配额用满后「顺延」= 直接丢弃，靠模型下周
    从同一窗口重新提出——LLM 中断的两天里 4 条有 3 篇支撑的合格候选就此漏掉。
    本类用例在旧代码（顺延不落盘）下必然失败。
    """

    NOW = datetime(2026, 11, 27, 1, 5, tzinfo=timezone.utc)
    NEXT_WEEK = datetime(2026, 12, 4, 1, 5, tzinfo=timezone.utc)

    def setUp(self):
        super().setUp()
        # v9.0.27：本类单测 v9.0.22 的「先来后到 + 周配额」本身，按日匀速（discovery_daily_quota）
        # 会把一周的配额摊到每天、改变这里的数字——关掉它（0 = 不限）隔离出被测行为。
        patcher = mock.patch.object(daily, "_config", return_value={"discovery_daily_quota": 0})
        patcher.start()
        self.addCleanup(patcher.stop)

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

    def _four_cands(self):
        return [self._cand("莫尔超晶格强场谐波的阿秒读出", "莫尔超晶格能否用高次谐波读出强场阿秒动力学？", ["moire", "attosecond"]),
                self._cand("能谷极化的线偏振泵浦写入", "线偏振强场泵浦能否写入能谷极化并读出？", ["valley", "pump"]),
                self._cand("相干声子对谐波产率的调制", "相干声子能否调制固体高次谐波产率？", ["phonon", "coherence"]),
                self._cand("Keldysh 交叉区隧穿通道定标", "Keldysh 交叉区隧穿通道占比能否全光定标？", ["keldysh", "tunneling"])]

    @staticmethod
    def _runner(out):
        return lambda system, user, timeout=240: out

    def _deferred_file(self):
        return self.root / "_audit" / "discovery-deferred.json"

    def test_deferred_registers_first_next_week(self):
        from topic_pipeline import discovery
        inp = self._papers()
        # 第一周：配额 3，提议 4 个合格候选 → 3 注册 + 1 顺延留队
        res1 = discovery.run(runner=self._runner({"candidates": self._four_cands()}),
                             now=self.NOW, input_dir=inp)
        self.assertEqual(len(res1["registered"]), 3, res1)
        self.assertEqual(len(res1["deferred"]), 1, res1)
        q = json.loads(self._deferred_file().read_text(encoding="utf-8"))
        self.assertEqual(len(q), 1)
        self.assertEqual(q[0]["title"], "Keldysh 交叉区隧穿通道定标")
        self.assertTrue(q[0]["evidence_records"], "留队须带支撑文献全量记录")
        self.assertIn("paper:on1", [e["source_id"] for e in q[0]["evidence_records"]])
        # 第二周（新配额）：模型提议 0 个 → 顺延候选先来后到放行注册
        res2 = discovery.run(runner=self._runner({"candidates": []}),
                             now=self.NEXT_WEEK, input_dir=inp)
        self.assertEqual(len(res2["registered"]), 1, res2)
        tid = res2["registered"][0]["topic_id"]
        rec = tstate.load_state()["topics"][tid]
        self.assertEqual((rec["stage"], rec["source"]), ("questions", "daily-discovery"))
        card = (Path(tstate.topic_dir(tid)) / "topic-card.md").read_text(encoding="utf-8")
        self.assertIn("paper:on1", card, "放行时用留队的支撑文献记录建知识卡")
        self.assertIn("knowledge/raw/papers/on1.md", card)
        self.assertEqual(json.loads(self._deferred_file().read_text(encoding="utf-8")), [], "放行后队列清空")
        self.assertEqual(res2["deferred_pending"], 0)

    def test_deferred_fifo_respects_quota(self):
        from topic_pipeline import discovery
        inp = self._papers()
        # 第一周只剩 1 个配额（本周已注册 2 个 discovery 候选）→ 4 个提议里 1 注册 3 顺延
        with tstate.state_lock():
            d = tstate.load_state()
            for i in range(2):
                tstate.upsert_topic(d, f"general-week-used-{i}-20261126",
                                    {"title": f"本周已用 {i}", "stage": "questions", "source": "daily-discovery",
                                     "created_at": "2026-11-26T00:00:00Z", "related": []})
            tstate.save_state(d)
        discovery.run(runner=self._runner({"candidates": self._four_cands()}),
                      now=self.NOW, input_dir=inp)
        q = json.loads(self._deferred_file().read_text(encoding="utf-8"))
        self.assertEqual(len(q), 3)
        # 第二周：配额 3 → 先来后到放行 3 个，模型无需再提议
        res2 = discovery.run(runner=self._runner({"candidates": []}),
                             now=self.NEXT_WEEK, input_dir=inp)
        self.assertEqual(len(res2["registered"]), 3, res2)
        self.assertEqual(json.loads(self._deferred_file().read_text(encoding="utf-8")), [])

    def test_deferred_dropped_when_registration_fails(self):
        from topic_pipeline import discovery
        inp = self._papers()
        # 留队候选与之后注册的同题课题相撞 → A2 硬门拦下，如实出队
        stale = {"title": "与既有课题同题的留队候选", "question": "既有课题的同一问题能否重做？",
                 "evidence": ["paper:on1", "paper:on2", "paper:on3"], "closest_topic_id": "",
                 "rationale": "r", "difference": "d" * 40, "slug": "stale-deferred",
                 "deferred_at": self.NOW.strftime("%Y-%m-%dT%H:%M:%SZ"),
                 "evidence_records": [{"source_id": "paper:on1", "title": "t", "path": "p", "summary": "s", "keywords": []}]}
        self._deferred_file().parent.mkdir(parents=True, exist_ok=True)
        self._deferred_file().write_text(json.dumps([stale]), encoding="utf-8")
        dup = self._register(title="与既有课题同题的留队候选", slug="stale-dup",
                             problem="既有课题的同一问题能否重做？")["topic_id"]
        res = discovery.run(runner=self._runner({"candidates": []}), now=self.NOW, input_dir=inp)
        self.assertTrue(any("顺延注册未通过" in r["reason"] for r in res["rejected"]), res["rejected"])
        self.assertEqual(json.loads(self._deferred_file().read_text(encoding="utf-8")), [], "注册未过的出队")

    def test_deferred_expiry_drops_old_items(self):
        from topic_pipeline import discovery
        inp = self._papers()
        old = {"title": "证据窗口已过的留队候选", "question": "过期候选能否自动出队？",
               "evidence": ["paper:on1"], "deferred_at": "2026-11-01T00:00:00Z"}
        recent = {"title": "窗口内的留队候选", "question": "窗口内候选能否放行？",
                  "evidence": ["paper:on1", "paper:on2", "paper:on3"], "closest_topic_id": "",
                  "rationale": "r", "difference": "d" * 40, "slug": "recent-deferred",
                  "deferred_at": self.NOW.strftime("%Y-%m-%dT%H:%M:%SZ"),
                  "evidence_records": [{"source_id": "paper:on1", "title": "t", "path": "p", "summary": "s", "keywords": []},
                                       {"source_id": "paper:on2", "title": "t", "path": "p", "summary": "s", "keywords": []},
                                       {"source_id": "paper:on3", "title": "t", "path": "p", "summary": "s", "keywords": []}]}
        self._deferred_file().parent.mkdir(parents=True, exist_ok=True)
        self._deferred_file().write_text(json.dumps([old, recent]), encoding="utf-8")
        res = discovery.run(runner=self._runner({"candidates": []}), now=self.NOW, input_dir=inp)
        self.assertEqual([r["title"] for r in res["registered"]], ["窗口内的留队候选"])
        self.assertEqual(json.loads(self._deferred_file().read_text(encoding="utf-8")), [], "过期与已放行均不在队")

    def test_deferred_dry_run_keeps_queue_untouched(self):
        from topic_pipeline import discovery
        inp = self._papers()
        recent = {"title": "dry-run 不动队列的候选", "question": "dry-run 下留队候选是否只预览？",
                  "evidence": ["paper:on1", "paper:on2", "paper:on3"], "closest_topic_id": "",
                  "rationale": "r", "difference": "d" * 40, "slug": "dryrun-deferred",
                  "deferred_at": self.NOW.strftime("%Y-%m-%dT%H:%M:%SZ"),
                  "evidence_records": [{"source_id": "paper:on1", "title": "t", "path": "p", "summary": "s", "keywords": []},
                                       {"source_id": "paper:on2", "title": "t", "path": "p", "summary": "s", "keywords": []},
                                       {"source_id": "paper:on3", "title": "t", "path": "p", "summary": "s", "keywords": []}]}
        self._deferred_file().parent.mkdir(parents=True, exist_ok=True)
        self._deferred_file().write_text(json.dumps([recent]), encoding="utf-8")
        res = discovery.run(dry_run=True, runner=self._runner({"candidates": []}),
                            now=self.NOW, input_dir=inp)
        self.assertEqual([r.get("dry_run") for r in res["registered"]], [True])
        self.assertEqual(json.loads(self._deferred_file().read_text(encoding="utf-8"))[0]["title"],
                         "dry-run 不动队列的候选", "dry-run 不得改写队列文件")
        self.assertNotIn("daily-discovery", {r.get("source") for r in tstate.load_state()["topics"].values()})

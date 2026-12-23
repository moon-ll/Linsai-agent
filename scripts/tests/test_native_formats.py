# -*- coding: utf-8 -*-
"""v8.0.167 回归测试：让真实深研产物过得了验收门 + 缺口自动修复 + 回归套件安全网。

背景（2026-11-27，v8 上线后第一批真实深研包）：B1→B3 的产物内容充实（文献地图 49 KB、
方案 51 KB、新颖性对照 16 条），但验收 6 项第一次挂 3 项——不是 agent 没写，而是管线一侧
认不出它自然的写法：
  · 引用：B1 按提示词写了 163 个 [ref:N] 与逐条带 arXiv 号的定义行，B2 用 [R1] 标签 + 文末
    「引用索引」表，B3 写「R1（bib 键）」溯源表；而 N→bib 键的映射只有 ①–④ 四种来源，一个都
    对不上 → 判「0 篇实引」；
  · 溯源：36 条 bib 全写了标准字段 source = {…}，检测只认「source: …」冒号写法；
  · 新颖性对照：节内容取到「任意级别的下一个标题」为止，第一个 ### 子标题就把节截成空；
  · 覆盖率：writer 把 15 个知识库页登记成条目、正文用 [[methods/…]] 引用，被判全部未引用。

同日还暴露两个流程缺陷：验收不过时没有任何环节真的去补（三步产物都在就被跳过，连查三次
挂 needs_human）；工作台「验收自检」按钮在深研进行中被点了几次，就把课题挂成 needs_human。

本文件自包含（夹具内置），原因见 _FixtureBase 的说明。

运行：
    python3 -m unittest scripts.tests.test_native_formats
零 LLM 零 hermes（mock runner + 双重安全网），零生产写入（临时数据域）。
"""
from __future__ import annotations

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
from pathlib import Path
from unittest import mock

SCRIPTS = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SCRIPTS))

from topic_pipeline import (  # noqa: E402
    acceptance,
    assemble,
    citations,
    constants,
    daily,
    deep_research,
    gap_repair,
    hermes_runner,
    migration,
    arbiter,
    registration,
    repair,
    sem_dedup,
    snapshot,
    state as tstate,
)

# v9 起 deep_dive 的默认步骤扩到 B1–B5（新增 report / supplement）。本文件的 mock runner
# 只写 B1–B3 产物，历史门限用例显式锁定前三步：它们验的是 A1–A7 / G1–G3 / H1–H2 与
# 修复链，不是新交付；新交付自身由 test_topic_pipeline / test_delivery_review 覆盖。
_LEGACY_DIVE_STEPS = ["background", "problem", "scheme"]

# v9.0.35：物理审读两个挂点的原函数——夹具在 setUp 里把它们换成空操作，TestDailyPhysicsReview 再换回来
_ORIG_REVIEW_HOOKS = {"_review_after_pass": daily._review_after_pass, "_review_fill": daily._review_fill}


def _legacy_dive(tid, **kwargs):
    kwargs.setdefault("steps", _LEGACY_DIVE_STEPS)
    return deep_research.deep_dive(tid, **kwargs)


class _FixtureBase(unittest.TestCase):
    """公共夹具：临时数据域 + 迁移 LEGACY_ROOT 打桩 + 写产物型 mock runner。

本文件**自包含**，不从别的测试模块导入夹具：self_test --module 按裸模块名加载各测试文件，
而 test_input_* 等模块会 del sys.modules 重载 topic_pipeline*——排在前面的测试文件若提前
导入了后面的测试模块，后者就绑定了过期对象，数据域隔离随之失效（2026-11-27 实测）。
"""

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
        # 安全网：本文件任何用例都不得启动真实 hermes（self_test 进程另有一道环境变量保险丝）
        patcher = mock.patch.object(deep_research, "run_hermes",
                                    side_effect=AssertionError("测试中不得调用真实 hermes"))
        patcher.start()
        self.addCleanup(patcher.stop)
        # 锁目录隔离：每日深研的跨进程互斥锁（topic-daily）按名字落在 LINSAI_LOCK_DIR 下。
        # 回归入口 self_test 会把它指到临时目录，但直接 `python -m unittest` 不会——
        # 2026-11-28 实测：直接跑测试时互斥用例去拿生产的真实锁，恰好生产的深研 worker 持有它，
        # 用例一直等下去（反过来，用例抢到锁也会让真实 worker 跳过本次运行）。夹具自己隔离。
        lock_dir = tempfile.mkdtemp(prefix="lc-test-locks-")
        # v8.0.193：语义判重的 agent 仲裁在测试进程零 LLM（LINSAI_NO_LLM 保险丝）——
        # 直接 python -m unittest 跑时 self_test 入口的保险丝不生效，夹具自己隔离。
        env = mock.patch.dict(os.environ, {"LINSAI_LOCK_DIR": lock_dir, "LINSAI_NO_LLM": "1"})
        env.start()
        self.addCleanup(env.stop)
        self.addCleanup(shutil.rmtree, lock_dir, True)
        # v9.0.35：物理审读的两个挂点在本文件整体停掉——本文件的用例验的是深研—验收—修复—仲裁这条链
        # （有的按 runner 的调用序列逐项断言），不该因为生产开关、或某个用例整体改写了 _config 而多出
        # critic 调用。审读本身见 test_quality_yardstick 与本文件的 TestDailyPhysicsReview（换回原函数）。
        for name, ret in (("_review_after_pass", ""), ("_review_fill", {"results": []})):
            hook = mock.patch.object(daily, name, return_value=ret)
            hook.start()
            self.addCleanup(hook.stop)
        # 并发槽位读生产配置（workbench.json）：钉成单路，结论不随生产开关变化（两路并行见 test_flow_unblocked）
        _prod_config = daily._config
        cfg_patch = mock.patch.object(daily, "_config", side_effect=lambda: {**_prod_config(), "daily_workers": 1})
        cfg_patch.start()
        self.addCleanup(cfg_patch.stop)
        # 安全网：文献核实不打网络、不写生产的标识符缓存。v8.0.179 起「修正」会对没有标识符的条目
        # 按标题检索——此前只有「不一致」才发请求，不少用例没打桩检索函数。这里一律按「查询失败」处理。
        from topic_pipeline import refcheck as _refcheck
        for patcher in (mock.patch.object(_refcheck, "http_get_text", return_value=("error", "")),
                        mock.patch.object(_refcheck, "cache_path",
                                          return_value=Path(self._tmp.name) / "refcheck-cache.json")):
            patcher.start()
            self.addCleanup(patcher.stop)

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
            elif profile == "writer":
                # v9：B4/B5 也走 writer profile。默认深研五步时按提示词标记写两份新交付，
                # 否则每日/出口链会因缺 research-report.md 误报「深研有缺口」。
                if "B4 主报告撰写" in prompt:
                    (tdir / "research-report.md").write_text(
                        "# 课题主报告\n\n## 立项依据\n" + "论证内容。" * 120 + "\n", encoding="utf-8")
                    return {"success": True, "output": "ok", "error": "", "elapsed_s": 0.1}
                if "B5 补充材料撰写" in prompt:
                    (tdir / "research-report-supplement.md").write_text(
                        "# 补充材料\n\n## 理论基座\n" + "方法公式与实现步骤。" * 120 + "\n", encoding="utf-8")
                    return {"success": True, "output": "ok", "error": "", "elapsed_s": 0.1}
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

    def _touch_scheme(self, tid: str, profile: str, mark: int) -> None:
        """mock runner 每次写出同一份稿子；真实的重研会改文本——稿子没改（digest 相同）出口仲裁不复议，
        所以 writer 跑完后补一行修改记录，模拟「按意见改了」。"""
        if profile == "writer":
            p = Path(tstate.topic_dir(tid)) / "03_scheme" / "scheme.md"
            p.write_text(p.read_text(encoding="utf-8") + f"\n\n本轮修改记录（第 {mark} 次）：S7 已改为独立于 S6 的观测模型 + 留出验证。\n",
                         encoding="utf-8")

    def _arb_pass(self, tid: str, reply=None):
        """给包记一次出口仲裁（缺省 pass）。v8.0.208 起达标 = 机械全过 + 出口仲裁 pass（结论未过期）。"""
        fn = reply or (lambda s, u: {"verdict": "pass", "scores": {k: 5 for k in arbiter._DIMS},
                                     "gaps": [], "reason": "可开工"})
        return arbiter.arbitrate_all(topic_ids=[tid], llm_fn=fn)["results"][0]

    def _register(self, title="贝里曲率偶极谐波探测", slug="berry-dipole-probe", problem=None, **kw):
        return registration.register_question(
            title=title, problem=problem or "非中心对称固体中偶极贡献能否分离", source="test",
            slug=slug, knowledge_card="测试知识卡", related=[], **kw)


class _GitRepoFixtureBase(_FixtureBase):
    """临时数据域同构为生产布局的 git 仓库（<tmp>/research_topics/），供快照提交集成测试使用。"""

    def _git(self, *args):
        env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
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




ALL_CODES = ("A1", "A2", "A3", "A4", "A5", "G1", "G2")
BAD_PROBLEM = "## 问题一句话陈述\n\n本课题研究贝里曲率偶极的贡献。\n"


class TestGapRepair(_FixtureBase):
    """缺口自动修复：定向重研、零 LLM 修复链、次数约束、写入边界。"""

    def _package(self, runner=None) -> str:
        """注册 → 单遍深研（mock runner，产物满足验收口径）→ 返回 topic_id（已在 kickoff）。"""
        tid = self._register()["topic_id"]
        res = _legacy_dive(tid, runner=runner or self._mock_runner(tid))
        self.assertFalse(res["gaps"], res)
        return tid

    @staticmethod
    def _tdir(tid: str) -> Path:
        return Path(tstate.topic_dir(tid))

    def _write_verdict(self, tid: str, failed) -> None:
        """直接写一份自检结果（驱动修复计划；不跑真自检）。failed: [(判据, 证据)]"""
        codes = {c for c, _ in failed}
        results = [{"code": c, "passed": True} for c in ALL_CODES if c not in codes]
        results += [{"code": c, "passed": False, "evidence": ev, "gaps": [ev]} for c, ev in failed]
        (self._tdir(tid) / "kickoff-check.json").write_text(json.dumps(
            {"topic_id": tid, "stage": "kickoff", "passed": False, "results": results,
             "gaps": [ev for _, ev in failed]}, ensure_ascii=False, indent=2), encoding="utf-8")

    def _set(self, tid: str, **fields) -> None:
        with tstate.state_lock():
            data = tstate.load_state()
            tstate.upsert_topic(data, tid, fields)
            tstate.save_state(data)

    def _rec(self, tid: str) -> dict:
        return tstate.get_topic(tstate.load_state(), tid) or {}

    # ------------------------------------------------ 计划（纯函数）
    def test_plan_maps_codes_to_steps_and_respects_limit(self):
        tid = self._package()
        self._write_verdict(tid, [("A2", "陈述不是问句"), ("A3", "报告不含首月路线"),
                                  ("G2", "正文 wikilink 2 < 5"), ("G1", "报告超出 8000 字")])
        self._set(tid, gap_repair_counts={"A2": gap_repair.GAP_REPAIR_LIMIT + 1, "A3": gap_repair.GAP_REPAIR_LIMIT})
        p = gap_repair.plan(self._tdir(tid), self._rec(tid))
        self.assertEqual(p["research"], ["scheme"], "A2 已补满留给人工；A3 到上限仍可再修一次")
        self.assertEqual(p["exhausted"], ["A2"])
        self.assertTrue(p["zero_llm"], "G2 走零 LLM 修复链")
        self.assertEqual(p["failed"], ["A2", "A3", "G2", "G1"])
        self.assertEqual(p["evidence"]["A2"], "陈述不是问句")

    def test_gap_note_lists_only_this_step_with_absolute_paths(self):
        tid = self._package()
        self._write_verdict(tid, [("A2", "陈述不是问句"), ("A3", "报告不含首月路线")])
        p = gap_repair.plan(self._tdir(tid), {})
        note = gap_repair.gap_note("problem", p, self._tdir(tid))
        self.assertIn("A2 未通过：陈述不是问句", note)
        self.assertIn("改法：02_problem/problem.md 须有标题含「新颖性对照」", note, "须给出可执行的改法，而不是倾倒证据")
        self.assertNotIn("首月路线", note, "只带本步的缺口")
        self.assertIn(str(self._tdir(tid) / "02_problem" / "problem.md"), note)
        self.assertIn("research_proposals/", note)

    # ------------------------------------------------ R3.7 补缺失条目
    def test_usage_tag_distinguishes_refine_from_repair_in_the_ledger(self):
        """计量账本的用途标记：带缺口说明的定向重研记「修复 <步骤>」，调用方指定了用途（完善）就记「完善 <步骤>」。"""
        tid = self._register()["topic_id"]
        seen = []
        base = self._mock_runner(tid)

        def spy_runner(profile, prompt, timeout=900, note=""):
            seen.append(note)
            return base(profile, prompt, timeout)
        with mock.patch.object(deep_research, "run_hermes", spy_runner):
            _legacy_dive(tid, steps=["background"], note="【缺口】背景不足", usage_tag="完善")
            _legacy_dive(tid, steps=["problem"], note="【缺口】陈述不是问句")
        self.assertEqual(seen, ["完善 background", "修复 problem"])

    def test_dangling_real_keys_are_filled_or_downgraded(self):
        """R3.7（v8.0.183）：方案引用了文献库里没有的实键（keldysh 包 2026-11-28：Wachter2012RescatteringNanotip）。
        agent 只往文献库追加条目：键名对得上且带溯源行的收下；既有条目被动过则按原样写回；它声明核实不到的引用改成
        文字标注；agent 没跑成则什么都不动。"""
        import contextlib
        import io
        from topic_pipeline import cli
        tid = self._package()
        tdir = self._tdir(tid)
        scheme = tdir / "03_scheme" / "scheme.md"
        bib = tdir / "04_references" / "references.bib"
        scheme.write_text(scheme.read_text(encoding="utf-8")
                          + "\n近邻工作：[ref:Wachter2012RescatteringNanotip] 与 [ref:Unknown2020NoPage]。\n", encoding="utf-8")
        assemble.assemble_report(tid)
        self.assertEqual(sorted(gap_repair.dangling_keys(tdir)), ["Unknown2020NoPage", "Wachter2012RescatteringNanotip"])
        before, scheme_before = bib.read_text(encoding="utf-8"), scheme.read_text(encoding="utf-8")
        entry = ("@article{Wachter2012RescatteringNanotip,\n  title = {Rescattering at the nanotip}, author = {Wachter, G.},"
                 " year = {2012},\n  source = {knowledge/raw/papers/wachter2012.md}\n}\n")
        self._write_verdict(tid, [("A4", "正文引用了 bib 中不存在的键: Wachter2012RescatteringNanotip")])

        # 没跑成：什么都不动，下次再修
        seen = []

        def failing(profile, prompt, timeout=900, note=""):
            seen.append((profile, note, "[ref:Wachter2012RescatteringNanotip]：" in prompt))
            return {"success": False, "error": "API 错误特征命中: HTTP 429"}

        with contextlib.redirect_stdout(io.StringIO()):
            rep = gap_repair.auto_repair(tid, force=True, runner=failing, verdict=None)
        self.assertEqual(seen, [("researcher", "修复 缺失条目", True)], "提示词带着悬空的键与引用上下文，用途标记入账")
        self.assertEqual((rep["missing_entries"]["added"], rep["missing_entries"]["error"][:10]), ([], "API 错误特征命中"))
        self.assertEqual(bib.read_text(encoding="utf-8"), before)
        self.assertIn("[ref:Wachter2012RescatteringNanotip]", scheme.read_text(encoding="utf-8"))
        self.assertIn("【写入边界】只允许往上述 references.bib 追加条目", gap_repair.MISSING_PROMPT)

        # 跑成：追加一条合规的、一条缺溯源行的、一条顺手加的；还动了既有条目 → 既有条目写回，只收合规的那条；核实不到的改成文字标注
        first = citations._bib_entries(before)[0][1]

        def ok_runner(profile, prompt, timeout=900, note=""):
            touched = first.rstrip()[:-1] + "  note = {被 agent 改了},\n}\n"
            bib.write_text(before.replace(first, touched, 1) + entry
                           + "@article{NoSource2021,\n  title = {缺溯源行}, year = {2021}\n}\n", encoding="utf-8")
            return {"success": True, "output": "核实不到：Unknown2020NoPage"}

        with contextlib.redirect_stdout(io.StringIO()) as buf:
            rep2 = gap_repair.auto_repair(tid, force=True, runner=ok_runner)
        self.assertEqual(rep2["missing_entries"]["added"], ["Wachter2012RescatteringNanotip"])
        self.assertIn("既有条目已按原样写回", rep2["missing_entries"]["error"])
        self.assertEqual(bib.read_text(encoding="utf-8"), before.rstrip("\n") + "\n\n" + entry, "既有条目原样；只收键名对得上、带溯源行的新条目")
        text = scheme.read_text(encoding="utf-8")
        self.assertIn("[ref:Wachter2012RescatteringNanotip]", text, "补上了条目的引用保留")
        self.assertIn("（Unknown 等，2020；库内暂无条目）", text, "核实不到的引用改成文字标注")
        self.assertNotIn("[ref:Unknown2020NoPage]", text)
        assemble.assemble_report(tid)
        self.assertTrue(acceptance.check_topic(tid, dry_run=True)["verdict"]["passed"], acceptance.check_topic(tid, dry_run=True)["verdict"])
        card = (tdir / "topic-card.md").read_text(encoding="utf-8")
        self.assertIn("补缺失条目 1 个", card)
        self.assertIn("改为文字标注", card)
        self.assertEqual(gap_repair.dangling_keys(tdir), [])
        self.assertEqual(gap_repair._attribution("Wachter2012RescatteringNanotip"), "（Wachter 等，2012；库内暂无条目）")

        # agent 写完条目、收尾时才遇到 API 错误（2026-11-28 实测 keldysh）：写进来的条目照常把关；不改文字标注
        scheme.write_text(scheme.read_text(encoding="utf-8") + "\n又一条：[ref:Extra2020Nothing]。\n", encoding="utf-8")
        scheme_before = scheme.read_text(encoding="utf-8")
        bib_before = bib.read_text(encoding="utf-8")

        def wrote_then_failed(profile, prompt, timeout=900, note=""):
            bib.write_text(bib_before + "@article{Wachter2012RescatteringNanotip,\n  title = {x}, year = {2012}, source = {x}\n}\n"
                           + "@article{Extra2020Nothing,\n  title = {T}, author = {A.}, year = {2020},\n  source = {knowledge/raw/papers/e.md}\n}\n",
                           encoding="utf-8")
            return {"success": False, "error": "API 错误特征命中: API call failed"}
        fill = gap_repair.fill_missing_entries(tdir, runner=wrote_then_failed)
        self.assertEqual(fill["added"], ["Extra2020Nothing"], fill)
        self.assertIn("中途出错", fill["error"])
        self.assertIn("[ref:Extra2020Nothing]", scheme.read_text(encoding="utf-8"), "没跑成：不改文字标注")
        self.assertEqual(bib.read_text(encoding="utf-8").count("@article{Wachter2012RescatteringNanotip,"), 1, "已有的条目不重复")
        self.assertEqual(gap_repair.dangling_keys(tdir), [])
        self.assertEqual(gap_repair._attribution("ref15"), "")

    def test_bibliography_is_never_archived(self):
        for targets in gap_repair.RESEARCH_TARGETS.values():
            self.assertFalse(any("references.bib" in rel for rel in targets),
                             "文献库是 B1/B3 累积写入的，归档掉会让正文引用悬空")

    # ------------------------------------------------ 定向重研
    def test_content_gap_reresearches_only_the_failing_step(self):
        tid = self._package()
        tdir = self._tdir(tid)
        untouched = {rel: (tdir / rel).read_text(encoding="utf-8") for rel in
                     ("01_background/literature-map.md", "03_scheme/scheme.md", "04_references/references.bib")}
        (tdir / "02_problem" / "problem.md").write_text(BAD_PROBLEM, encoding="utf-8")
        self._write_verdict(tid, [("A2", "问题一句话陈述不是可判定的问句")])
        self._set(tid, gap_repair_counts={"A2": 1}, check_gaps=["问题一句话陈述不是可判定的问句"])
        prompts = []
        base = self._mock_runner(tid)

        def runner(profile, prompt, timeout=900):
            prompts.append((profile, prompt))
            r = base(profile, prompt, timeout)
            self._touch_scheme(tid, profile, len(prompts))
            return r

        res = gap_repair.auto_repair(tid, runner=runner)
        self.assertTrue(res["acted"], res)
        self.assertEqual([(r["step"], r["ok"]) for r in res["research"]], [("problem", True)], res)
        self.assertEqual([p[0] for p in prompts], ["analyst"], "只重跑 B2")
        self.assertIn("上次验收未通过的缺口", prompts[0][1])
        self.assertIn("不是可判定的问句", prompts[0][1], "缺口原因须进 prompt")
        self.assertIn("能否在实验上分离贝里曲率偶极贡献",
                      (tdir / "02_problem" / "problem.md").read_text(encoding="utf-8"), "产物已被重研结果替换")
        archived = list((tdir / "_attempts").glob("*/02_problem/problem.md"))
        self.assertEqual(len(archived), 1, res)
        self.assertEqual(archived[0].read_text(encoding="utf-8"), BAD_PROBLEM, "原稿归档不删除")
        for rel, text in untouched.items():
            self.assertEqual((tdir / rel).read_text(encoding="utf-8"), text, f"{rel} 不得改动")
        self.assertIn("缺口自动修复：A2 → 定向重研 B2 问题定位（✓",
                      (tdir / "topic-card.md").read_text(encoding="utf-8"))
        self.assertFalse(res["legacy_violation"])
        # 归档稿不计入正文口径：重组装 + 复检应通过并晋级 ready
        assemble_ok = assemble.assemble_report(tid)
        self.assertTrue(assemble_ok.get("success"), assemble_ok)
        self.assertTrue(acceptance.check_topic(tid)["verdict"]["passed"])
        self.assertEqual(self._rec(tid)["stage"], "ready")

    def test_reresearch_without_output_restores_original(self):
        tid = self._package()
        tdir = self._tdir(tid)
        (tdir / "02_problem" / "problem.md").write_text(BAD_PROBLEM, encoding="utf-8")
        self._write_verdict(tid, [("A2", "陈述不是问句")])
        res = gap_repair.auto_repair(
            tid, runner=lambda profile, prompt, timeout=900: {"success": False, "error": "hermes 超时", "elapsed_s": 1})
        self.assertFalse(res["acted"], res)
        r = res["research"][0]
        self.assertEqual((r["step"], r["ok"]), ("problem", False))
        self.assertIn("超时", r["error"])
        self.assertEqual(r["restored"], ["02_problem/problem.md"])
        self.assertEqual((tdir / "02_problem" / "problem.md").read_text(encoding="utf-8"), BAD_PROBLEM, "没产出须移回原稿")
        self.assertFalse(any((tdir / "_attempts").rglob("problem.md")), "移回后不留残稿")
        self.assertNotIn("problem", self._rec(tid).get("deep_dive_gaps") or [], "原稿已移回，不再算深研缺口")
        self.assertIn("✗ 重研未产出，原稿已移回", (tdir / "topic-card.md").read_text(encoding="utf-8"))

    def test_reresearch_without_output_but_with_a_draft_reports_it_honestly(self):
        """agent 写到一半断了：原位留着草稿、原稿在 _attempts/——不许再说「原稿已移回」（v8.0.209）。"""
        tid = self._package()
        tdir = self._tdir(tid)
        (tdir / "02_problem" / "problem.md").write_text(BAD_PROBLEM, encoding="utf-8")
        self._write_verdict(tid, [("A2", "陈述不是问句")])

        def runner(profile, prompt, timeout=900):
            (tdir / "02_problem" / "problem.md").write_text("写到一半的草稿", encoding="utf-8")
            return {"success": False, "error": "API call failed", "elapsed_s": 1}

        res = gap_repair.auto_repair(tid, runner=runner)
        self.assertFalse(res["acted"], res)
        r = res["research"][0]
        self.assertEqual((r["ok"], r["restored"], r["left_draft"]), (False, [], ["02_problem/problem.md"]))
        self.assertEqual((tdir / "02_problem" / "problem.md").read_text(encoding="utf-8"), "写到一半的草稿", "草稿留着，下次从它续做")
        self.assertEqual((tdir / r["archived"][0]["to"]).read_text(encoding="utf-8"), BAD_PROBLEM, "原稿在归档里")
        card_text = (tdir / "topic-card.md").read_text(encoding="utf-8")
        self.assertIn("原位留下未完成的草稿", card_text)
        self.assertNotIn("✗ 重研未产出，原稿已移回", card_text)

    def test_exhausted_and_needs_human_gaps_are_left_to_human(self):
        tid = self._package()
        self._write_verdict(tid, [("A2", "陈述不是问句")])
        self._set(tid, needs_human=True)
        res = gap_repair.auto_repair(tid, runner=self._mock_runner(tid))
        self.assertTrue(res["skipped"].startswith("needs_human"), res["skipped"])
        self.assertFalse(res["acted"])
        self._set(tid, needs_human=False, gap_repair_counts={"A2": gap_repair.GAP_REPAIR_LIMIT + 1})
        res = gap_repair.auto_repair(tid, runner=self._mock_runner(tid))
        self.assertFalse(res["acted"])
        self.assertIn("已补 2 次仍不过", res["skipped"])
        self.assertFalse((self._tdir(tid) / "_attempts").exists(), "留给人工的缺口不动产物")

    # ------------------------------------------------ 零 LLM 修复链
    def test_citation_and_link_gaps_run_the_zero_llm_chain_without_reresearch(self):
        tid = self._package()
        self._write_verdict(tid, [("A4", "正文引用覆盖率 0.30 < 0.60"), ("G2", "正文 wikilink 2 < 5")])
        fake = {"after": {"cited_ratio": 0.9, "wikilinks": 6}, "steps": [{"step": "R1_ref_normalize"}]}
        with mock.patch.object(repair, "repair_topic", return_value=fake) as rt:
            res = gap_repair.auto_repair(tid, runner=self._mock_runner(tid))
        self.assertTrue(res["acted"], res)
        self.assertEqual(res["research"], [], "引用 / 链接缺口不触发 LLM 重研")
        self.assertEqual(rt.call_count, 1)
        kw = rt.call_args.kwargs
        self.assertEqual(Path(kw["project_root"]), self.root.parent, "项目根取当前数据域的上一级")
        self.assertTrue(kw["do_reassemble"], "修复链内含重组装，使报告与正文一致")
        self.assertEqual(res["zero_llm"]["after"]["wikilinks"], 6)
        self.assertIn("缺口自动修复：A4/G2 → 零 LLM 修复链", (self._tdir(tid) / "topic-card.md").read_text(encoding="utf-8"))

    def test_dry_run_reports_plan_and_changes_nothing(self):
        tid = self._package()
        tdir = self._tdir(tid)
        self._write_verdict(tid, [("A2", "陈述不是问句"), ("G2", "正文 wikilink 2 < 5")])
        before = {str(p.relative_to(tdir)): p.read_text(encoding="utf-8") for p in tdir.rglob("*") if p.is_file()}
        res = gap_repair.auto_repair(tid, dry_run=True, runner=self._mock_runner(tid))
        self.assertTrue(res["dry_run"])
        self.assertFalse(res["acted"])
        self.assertEqual(res["plan"]["research"], ["problem"])
        self.assertTrue(res["plan"]["zero_llm"])
        after = {str(p.relative_to(tdir)): p.read_text(encoding="utf-8") for p in tdir.rglob("*") if p.is_file()}
        self.assertEqual(after, before, "dry-run 零落盘")

    # ------------------------------------------------ 写入边界
    def test_legacy_domain_write_during_reresearch_is_rolled_back(self):
        tid = self._package()
        self._write_verdict(tid, [("A2", "陈述不是问句")])
        legacy = self.root.parent / repair.LEGACY_DIRNAME
        legacy.mkdir()
        victim = legacy / "archived" / "old-draft.md"
        victim.parent.mkdir()
        victim.write_text("v7 原稿", encoding="utf-8")
        base = self._mock_runner(tid)

        def runner(profile, prompt, timeout=900):
            victim.write_text("被 agent 改写", encoding="utf-8")   # 2026-11-23 实测的越界写入
            return base(profile, prompt, timeout)

        res = gap_repair.auto_repair(tid, runner=runner)
        self.assertTrue(res["acted"], res)
        self.assertTrue(res["legacy_violation"])
        self.assertEqual(victim.read_text(encoding="utf-8"), "v7 原稿", "越界写入须内容级回滚")
        self.assertIn("越界写入，已内容级回滚", (self._tdir(tid) / "topic-card.md").read_text(encoding="utf-8"))


class TestDailyAutoRepair(_FixtureBase):
    """每日流程接线：自检不过 → 自动修复 → 重新组装 → 复检。"""

    def _flaky_runner(self, tid: str):
        """首轮 B2 产出不合格的问题定位（陈述不是问句、无新颖性对照），重研时产出合格版本。"""
        base = self._mock_runner(tid)
        seen = []

        def runner(profile, prompt, timeout=900):
            seen.append(profile)
            res = base(profile, prompt, timeout)
            if profile == "analyst" and seen.count("analyst") == 1:
                (Path(tstate.topic_dir(tid)) / "02_problem" / "problem.md").write_text(BAD_PROBLEM, encoding="utf-8")
            return res

        runner.profiles = seen
        return runner

    def test_daily_repairs_after_failed_check_then_rechecks(self):
        tid = self._register()["topic_id"]
        runner = self._flaky_runner(tid)
        out = daily.run_daily(runner=runner)
        self.assertEqual(out["processed"], 1, out)
        r = out["results"][0]
        self.assertTrue(r["check"]["passed"], r)
        rep = r.get("repair")
        self.assertTrue(rep and rep["acted"], rep)
        self.assertIn(("problem", True), [(x["step"], x["ok"]) for x in rep["research"]], rep)
        self.assertEqual(runner.profiles, ["researcher", "analyst", "writer", "writer", "writer", "analyst"],
                         "首轮三步 + 只重研失败的那一步")
        self.assertEqual(tstate.get_topic(tstate.load_state(), tid)["stage"], "ready", "复检全过须晋级")
        report = (Path(tstate.topic_dir(tid)) / "topic-report.md").read_text(encoding="utf-8")
        self.assertIn("能否在实验上分离贝里曲率偶极贡献", report, "复检前须重新组装，报告与正文一致")
        self.assertNotIn("本课题研究贝里曲率偶极的贡献", report, "归档稿不得进报告")

    def test_daily_does_not_repair_when_first_check_passes(self):
        tid = self._register()["topic_id"]
        out = daily.run_daily(runner=self._mock_runner(tid))
        r = out["results"][0]
        self.assertTrue(r["check"]["passed"], r)
        self.assertIsNone(r.get("repair"))
        self.assertFalse((Path(tstate.topic_dir(tid)) / "_attempts").exists())

    def test_switch_off_disables_repair(self):
        tid = self._register()["topic_id"]
        cfg = dict(daily._config())
        cfg["auto_repair_enabled"] = False
        with mock.patch.object(daily, "_config", return_value=cfg):
            runner = self._flaky_runner(tid)
            out = daily.run_daily(runner=runner)
        r = out["results"][0]
        self.assertFalse(r["check"]["passed"])
        self.assertEqual(runner.profiles, ["researcher", "analyst", "writer", "writer", "writer"], "开关关闭时不重研")

    def test_repair_exception_never_breaks_the_daily_run(self):
        tid = self._register()["topic_id"]
        with mock.patch.object(gap_repair, "auto_repair", side_effect=RuntimeError("boom")):
            out = daily.run_daily(runner=self._flaky_runner(tid))
        self.assertEqual(out["processed"], 1, out)
        rep = out["results"][0].get("repair")
        self.assertTrue(rep is not None, "异常须如实记录在 repair 字段")
        self.assertIn("boom", rep.get("error", ""), rep)
        self.assertEqual(tstate.get_topic(tstate.load_state(), tid)["stage"], "kickoff", "产物保留，等下一次")

    def test_dry_run_daily_does_not_repair(self):
        tid = self._register()["topic_id"]
        runner = self._flaky_runner(tid)
        out = daily.run_daily(dry_run=True, runner=runner)
        self.assertEqual(runner.profiles, [], "dry-run 不调 runner")
        self.assertFalse((Path(tstate.topic_dir(tid)) / "_attempts").exists())


# ===========================================================================
# 引用解析：认得真实产物的写法（v8.0.167）
# ===========================================================================

BIB = """@article{Liu2024EuTe4Optical,
  title = {Room-temperature non-volatile optical manipulation of polar order in a charge density wave},
  author = {Liu, Qiaomei and Wu, Dong},
  journal = {Nature Communications},
  volume = {15},
  pages = {8937},
  year = {2024},
  doi = {10.1038/s41467-024-53323-0},
  eprint = {2310.10293},
  source = {knowledge/wiki/papers/x.md}
}
@article{Dong2026EuTe4LayerSelective,
  title = {Multiple layer-selective polar charge density waves in EuTe4},
  author = {Dong, X. and Duan, Y.},
  journal = {Physical Review Letters},
  volume = {137},
  pages = {046401},
  year = {2026},
  doi = {10.1103/PhysRevLett.137.046401},
  source = {knowledge/wiki/papers/y.md}
}
@article{Wang2024PolarCDWChirality,
  title = {Polar charge density wave in a superconductor with crystallographic chirality},
  author = {authors unknown},
  journal = {Nature Communications},
  volume = {15},
  pages = {9276},
  year = {2024},
  doi = {10.1038/s41467-024-53627-1},
  source = {2602.09855 参考文献 [63] 引用}
}
@article{Lv2026MultistageMetastability,
  title = {Multistage metastability of a charge density wave},
  author = {Lv, X. and He, R.},
  journal = {Nature Communications},
  volume = {17},
  pages = {7123},
  year = {2026},
  source = {检索池}
}
@article{Lv2026LargeMoire,
  title = {Large moire superstructure in a charge density wave},
  author = {Lv, X. and He, R.},
  journal = {Nature},
  volume = {18},
  pages = {056001},
  year = {2026},
  source = {检索池}
}
@misc{KBMethodsArpes,
  title = {arpes (库内方法页)},
  year = {2026},
  source = {knowledge/wiki/methods/arpes.md}
}
"""


class TestCitationFormats(_FixtureBase):
    """[ref:N] / [R1] 标签 / 直接写出键名 / 知识库链接——各自须能确定性地对到 bib 条目。"""

    def _topic_with(self, files: Dict[str, str], bib: str = BIB) -> Path:
        tid = self._register()["topic_id"]
        tdir = Path(tstate.topic_dir(tid))
        for rel, text in files.items():
            (tdir / rel).parent.mkdir(parents=True, exist_ok=True)
            (tdir / rel).write_text(text, encoding="utf-8")
        (tdir / "04_references").mkdir(exist_ok=True)
        (tdir / "04_references" / "references.bib").write_text(bib, encoding="utf-8")
        return tdir

    def _resolve(self, tdir: Path) -> Dict:
        bib = tdir / "04_references" / "references.bib"
        keys = citations.read_bib_keys(bib)
        entries = citations._bib_entries(bib.read_text(encoding="utf-8"))
        body = citations.body_text(tdir, include_report=False)
        return citations.resolve_citations(
            body, keys, citations.build_number_map(tdir, keys),
            extra_cited=citations.other_cited_keys(body, entries))

    def test_definition_lines_map_by_arxiv_doi_and_volume_page(self):
        tdir = self._topic_with({"01_background/literature-map.md": (
            "## 核心文献组\n\n"
            "### [ref:1] Liu et al., Nat Commun 15, 8937 (2024) — arXiv:2310.10293\n"
            "### [ref:2] Dong et al., PRL 137, 046401 (2026), DOI: 10.1103/PhysRevLett.137.046401\n"
            "### [ref:3] Wang et al., Nat Commun 15, 9276 (2024) — 极性 CDW 与晶体学手性共存\n\n"
            "## 领域地图\n\n态的存在已确立 [ref:1][ref:3]；理论预言见 [ref:2]。\n")})
        keys = citations.read_bib_keys(tdir / "04_references" / "references.bib")
        nmap = citations.build_number_map(tdir, keys)
        self.assertEqual(nmap, {"1": "Liu2024EuTe4Optical", "2": "Dong2026EuTe4LayerSelective",
                                "3": "Wang2024PolarCDWChirality"}, nmap)
        res = self._resolve(tdir)
        self.assertEqual(res["cited_count"], 3, res)
        self.assertEqual(res["dangling"], [])

    def test_same_author_same_year_needs_volume_page_to_disambiguate(self):
        tdir = self._topic_with({"01_background/literature-map.md": (
            "### [ref:5] Lv et al., Nat Commun 17, 7123 (2026)\n"
            "### [ref:6] Lv et al., Nature (2026)\n"
            "### [ref:7] Lv et al., Nature 18, 056001 (2026)\n"
            "体材料多步亚稳态 [ref:5][ref:6][ref:7]。\n")})
        keys = citations.read_bib_keys(tdir / "04_references" / "references.bib")
        nmap = citations.build_number_map(tdir, keys)
        self.assertEqual(nmap.get("5"), "Lv2026MultistageMetastability", "卷+页唯一确定")
        self.assertEqual(nmap.get("7"), "Lv2026LargeMoire", "卷+页唯一确定")
        self.assertNotIn("6", nmap, "同姓同年又没有卷页 → 宁可不映射，也不猜")
        res = self._resolve(tdir)
        self.assertIn("6", res["dangling"], "未映射的序号如实报悬空")

    def test_wrapped_sentence_starting_with_marker_is_not_a_definition(self):
        tdir = self._topic_with({"01_background/literature-map.md": (
            "态的可切换性已确立 [ref:1]。\n[2] 的实验事实是直接反证。\n")})
        keys = citations.read_bib_keys(tdir / "04_references" / "references.bib")
        nmap = citations.build_number_map(tdir, keys)
        self.assertNotIn("2", nmap, "正文换行后恰以角标开头的句子不是文献定义行")
        self.assertNotIn("1", nmap, "没有定义行就没有映射依据")

    def test_label_table_and_inline_pairs_declare_labels(self):
        tdir = self._topic_with({
            "02_problem/problem.md": (
                "## 问题定位\n\n[R1] 证明光能写入非易失态；[R3] 给出极性 CDW 与手性共存的对照。\n\n"
                "## 引用索引\n\n| 编号 | 文献 | bib 键 | 要点 |\n|---|---|---|---|\n"
                "| [R1] | Liu et al., Nat Commun 15, 8937 (2024) | Liu2024EuTe4Optical | 室温全光操控 |\n"
                "| [R9] | 未登记的文献 | — | — |\n"),
            "03_scheme/scheme.md": (
                "## 方法学素材与参数溯源\n\n| 来源 | 用于 | 参数 |\n|---|---|---|\n"
                "| R3（Wang2024PolarCDWChirality） | S5 | G_chi |\n"),
        })
        keys = citations.read_bib_keys(tdir / "04_references" / "references.bib")
        nmap = citations.build_number_map(tdir, keys)
        self.assertEqual(nmap.get("R1"), "Liu2024EuTe4Optical", "表格里的「标签格 + bib 键格」")
        self.assertEqual(nmap.get("R3"), "Wang2024PolarCDWChirality", "行内「标签（bib 键）」")
        self.assertNotIn("R9", nmap, "键格不是实存 bib 键 → 不映射")
        res = self._resolve(tdir)
        self.assertEqual(res["cited_keys"], ["Liu2024EuTe4Optical", "Wang2024PolarCDWChirality"], res)
        self.assertEqual(res["dangling"], [], "未声明的 [R9] 不当作引用，也不算悬空")

    def test_step_ids_are_not_citation_labels(self):
        tdir = self._topic_with({"03_scheme/scheme.md": (
            "## S1 态标签标定\n\n| 步骤 | 说明 | 来源 |\n|---|---|---|\n"
            "| S1 | 方法 | KBMethodsArpes |\n\n后续见 [S1]。\n")})
        keys = citations.read_bib_keys(tdir / "04_references" / "references.bib")
        nmap = citations.build_number_map(tdir, keys)
        self.assertNotIn("S1", nmap, "「步骤 → 来源」的对应不是引用标签")

    def test_verbatim_key_and_kb_link_count_as_citations(self):
        tdir = self._topic_with({"03_scheme/scheme.md": (
            "参数出自 Liu2024EuTe4Optical 的表 2；方法见 [[methods/arpes]]；"
            "另见 [[methods/arpes|arpes 方法页]]。\n")})
        res = self._resolve(tdir)
        self.assertIn("Liu2024EuTe4Optical", res["cited_keys"], "正文直接写出条目键")
        self.assertIn("KBMethodsArpes", res["cited_keys"], "条目 source 指向的知识库页被 [[链接]] 引用")
        self.assertNotIn("Dong2026EuTe4LayerSelective", res["cited_keys"], "没出现、没链接的不算")
        self.assertIn("Lv2026LargeMoire", res["uncited_bib"])

    def test_short_or_partial_key_mentions_do_not_count(self):
        tdir = self._topic_with({"03_scheme/scheme.md": "前缀 XLiu2024EuTe4OpticalY 与短键 Lv 都不算。\n"})
        res = self._resolve(tdir)
        self.assertNotIn("Liu2024EuTe4Optical", res["cited_keys"], "键名须整词出现")


class TestAcceptanceNativeFormats(_FixtureBase):
    """验收三判据认得真实产物的写法，同时不重新放开 v8.0.164 堵上的占位漏洞。"""

    def _package(self) -> str:
        tid = self._register()["topic_id"]
        res = _legacy_dive(tid, runner=self._mock_runner(tid))
        self.assertFalse(res["gaps"], res)
        return tid

    @staticmethod
    def _tdir(tid: str) -> Path:
        return Path(tstate.topic_dir(tid))

    def test_source_bib_field_counts_as_traceability(self):
        tid = self._package()
        bib = self._tdir(tid) / "04_references" / "references.bib"
        text = bib.read_text(encoding="utf-8")
        # 旧检测只认「source: …」；agent 自然写的是标准 bib 字段
        bib.write_text(text.replace("source: [[知识页0]]", "source = {knowledge/wiki/papers/a.md}")
                              .replace("source: raw/papers/demo-b.md", 'source = "raw/papers/demo-b.md"'),
                       encoding="utf-8")
        a4 = acceptance.check_a4(self._tdir(tid), "")
        self.assertEqual(a4["evidence"]["with_source"], a4["evidence"]["entries"], a4)
        self.assertTrue(a4["passed"], a4)

    NESTED_NOVELTY = (
        "## 问题一句话陈述\n\n能否在实验上分离贝里曲率偶极贡献？\n\n"
        "**判定性说明**：三值答案（能分离 / 仅热效应 / 无差异）互斥且可由同一组偏振分辨"
        "谐波测量区分，因此可判定。\n\n"
        "## 为什么是这个问题（现状与空白）\n\n"
        + "静态偶极已被输运测量证实，非平衡光学的可分离性仍无定论：既有工作要么把光场当作只带热学效应的标量源，"
        "要么只在平衡态线性响应区讨论几何贡献。强场驱动下载流子分布完全脱离费米-狄拉克统计，几何与分布两类贡献"
        "在这一区间如何交织，是当前文献没有覆盖的空白；偏振分辨谐波谱恰好是唯一能把两者分开的实验通道。"
        "若能分离，将为二维材料的几何光学响应建立第一个非平衡标尺；若不能分离，则说明现行几何光学框架"
        "在强场区间需要修正——两个方向的答案都有明确的科学价值，且所需样品、装置与测量链路均属成熟配置。"
        "同时，这一分离也是后续方法路线选择与装置参数定标的依据：只有在非平衡区间完成分离，谐波谱的反演"
        "才有唯一解，相关样品生长与泵浦-探测装置在本领域实验室均属成熟配置，不存在不可逾越的工程门槛。\n\n"
        "## 三、新颖性对照（与既有工作、既有课题的实质差异）\n\n"
        "### 3.1 与最近邻外部工作的差异\n\n"
        "**差异 1 — 对 [R2]：从「放弃光场结构」到「检验光场结构」。**\n"
        "[R2] 做了什么：以第一性原理给出多种低能构型，把光当作只带热学效应的标量源。\n"
        "本课题不同在哪：本课题把光当作携带螺旋度手性符号的矢量源，并用通量对照检验之。\n\n"
        "**差异 2 — 对 [R1]：从「单脉冲 → 统计结果」到「重复命中率的定量标定」。**\n"
        "[R1] 做了什么：实现室温全光非易失极性操控，数据是发次平均后的终态。\n"
        "本课题不同在哪：本课题量化光能否写入指定的态，给出单态命中率。\n\n"
        "### 3.2 与本库既有课题的差异\n\n"
        "**差异 3 — 对瞬态量子相课题：一般性隐藏相框架 → 具体材料的多稳态势能面。**\n"
        "对方讨论瞬态相捕获的一般框架，本课题追问光场螺旋度能否在多个近简并构型间做确定性选择。\n\n"
        "## 四、可检验判据\n\n- [V] 单态命中率\n")

    def test_novelty_section_with_subheadings_passes(self):
        tid = self._package()
        (self._tdir(tid) / "02_problem" / "problem.md").write_text(self.NESTED_NOVELTY, encoding="utf-8")
        a2 = acceptance.check_a2(self._tdir(tid), tid, tstate.get_topic(tstate.load_state(), tid) or {})
        self.assertTrue(a2["passed"], a2)
        self.assertGreaterEqual(a2["evidence"]["novelty_items"], 3, a2)

    def test_placeholder_novelty_still_fails(self):
        """v8.0.164 堵的漏洞不能重新放开：只有迁移说明 / 空子标题的节不算对照。"""
        tid = self._package()
        placeholder = (
            "## 问题一句话陈述\n\n能否在实验上分离贝里曲率偶极贡献？\n\n"
            "## 三、新颖性对照\n\n> 迁移说明：新颖性对照待深研补齐。\n\n"
            "### 3.1 与既有工作的差异\n\n### 3.2 与本库课题的差异\n\n"
            "## 四、可检验判据\n\n- [V] x\n")
        (self._tdir(tid) / "02_problem" / "problem.md").write_text(placeholder, encoding="utf-8")
        a2 = acceptance.check_a2(self._tdir(tid), tid, {})
        self.assertFalse(a2["passed"], a2)
        self.assertFalse(a2["evidence"]["novelty_section"], a2)

    def test_a1_counts_papers_only(self):
        tid = self._package()
        tdir = self._tdir(tid)
        bib = tdir / "04_references" / "references.bib"
        bib.write_text(bib.read_text(encoding="utf-8") + (
            "@misc{KBMethodsArpes,\n  title = {arpes (库内方法页)},\n  year = {2026},\n"
            "  source = {knowledge/wiki/methods/arpes.md}\n}\n"), encoding="utf-8")
        (tdir / "03_scheme" / "scheme.md").write_text(
            (tdir / "03_scheme" / "scheme.md").read_text(encoding="utf-8") + "\n方法见 [[methods/arpes]]。\n",
            encoding="utf-8")
        cited, recent = acceptance._cited_refs(tdir)
        self.assertNotIn("KBMethodsArpes", cited, "知识库页条目是方法素材，不计入「文献」数")
        body = citations.body_text(tdir, include_report=False)
        entries = citations._bib_entries(bib.read_text(encoding="utf-8"))
        self.assertIn("KBMethodsArpes", citations.other_cited_keys(body, entries), "但它在 A4 口径下算被引用")

    def test_kb_paper_page_sources_count_as_papers(self):
        """溯源指向知识库**论文页**的条目也是论文（v8.0.167 初版把它们误排除，keldysh 包 12 条文献被算成 0）。"""
        tid = self._package()
        tdir = self._tdir(tid)
        bib = tdir / "04_references" / "references.bib"
        bib.write_text(bib.read_text(encoding="utf-8") + (
            "@article{Liu2024EuTe4Optical,\n  title = {Room-temperature non-volatile optical manipulation of polar order},\n"
            "  author = {Liu, Q.}, year = {2024},\n  source = {knowledge/wiki/papers/2023-2310_10293-room-temperature.md}\n}\n"
            "@misc{KBConceptCDW,\n  title = {cdw (库内概念页)}, year = {2026},\n"
            "  source = {knowledge/wiki/concepts/cdw.md}\n}\n"), encoding="utf-8")
        (tdir / "02_problem" / "problem.md").write_text(
            (tdir / "02_problem" / "problem.md").read_text(encoding="utf-8") + "\n见 [ref:Liu2024EuTe4Optical]。\n", encoding="utf-8")
        cited, _recent = acceptance._cited_refs(tdir)
        self.assertIn("Liu2024EuTe4Optical", cited, "溯源是知识库论文页：计入论文")
        self.assertTrue(acceptance._is_kb_entry("KBMethodsArpes", "source = {x}"), "键名以 KB 开头：非论文")
        self.assertTrue(acceptance._is_kb_entry("AnyKey", "  source = {knowledge/wiki/methods/x.md}\n}"))
        self.assertTrue(acceptance._is_kb_entry("AnyKey", "  source = {knowledge/wiki/concepts/y.md}\n}"))
        self.assertFalse(acceptance._is_kb_entry("AnyKey", "  source = {knowledge/wiki/papers/z.md}\n}"))
        self.assertFalse(acceptance._is_kb_entry("AnyKey", "  source = {检索池}\n}"))

    def test_scheme_with_numbered_step_headings_counts_as_steps(self):
        """「## 一、S1 …」这种带中文序号的步骤标题也算步骤节（2026-11-28：首版 Floquet 方案五步齐全，
        因标题带序号被判 0 步，白做了一次 7 分钟的方案重研；同一正则还把它误判成迁移稿）。"""
        tid = self._package()
        tdir = self._tdir(tid)
        p = tdir / "03_scheme" / "scheme.md"
        text = p.read_text(encoding="utf-8")
        numbered = text
        for i, (num, step) in enumerate(zip("一二三四五六七八九十", ["S1", "S2", "S3", "S4", "S5", "S6"])):
            numbered = numbered.replace(f"## {step} ", f"## {num}、{step} ")
        p.write_text(numbered, encoding="utf-8")
        self.assertIn("## 一、S1 ", numbered)
        self.assertIn("## 四、S4 ", numbered)
        self.assertEqual(acceptance.step_heading_count(numbered), 4)
        self.assertFalse(deep_research._scheme_is_migration_draft(tdir), "带序号的标题不是迁移稿")
        assemble.assemble_report(tid)                       # 方法素材包在组装时挂载
        a3 = acceptance.check_a3(tdir, None)
        self.assertTrue(a3["passed"], a3)
        self.assertEqual(a3["evidence"]["steps"], 4)

    def test_subsection_headings_inside_a_step_are_not_steps(self):
        """「### S1.1 方法 / S1.3 判据」是步骤 S1 里的小节，不是步骤（2026-11-28：完善阿秒条纹包时，一份五步齐全、
        每步带判据小节的方案被切成 35 个「步骤」，判「存在缺判据的步骤」，又白重研了一遍）。"""
        import re
        tid = self._package()
        tdir = self._tdir(tid)
        p = tdir / "03_scheme" / "scheme.md"
        text = p.read_text(encoding="utf-8")
        subbed = re.sub(r"^(## S(\d) .*)$",
                        lambda m: m.group(1) + f"\n\n### S{m.group(2)}.1 方法\n按手册执行。\n### S{m.group(2)}.2 输入\n见上。\n"
                                               f"### S{m.group(2)}.3 输出\n一张表。", text, flags=re.M)
        # 文末的方法页索引小节（writer 的自然写法）：标题以 S 号开头，但不是步骤
        subbed += "\n## 九、方法学素材与参数溯源\n\n### S1 引用的方法页\n- [[methods/a]]\n\n### S2 引用的方法页与参数\n- [[methods/b]]\n"
        p.write_text(subbed, encoding="utf-8")
        self.assertIn("### S1.1 方法", subbed)
        self.assertEqual(acceptance.step_heading_count(subbed), 4, "小节标题、方法页索引不是步骤")
        self.assertEqual(sorted(acceptance.step_blocks(subbed)), ["1", "2", "3", "4"])
        self.assertFalse(deep_research._scheme_is_migration_draft(tdir))
        assemble.assemble_report(tid)                       # 方法素材包在组装时挂载
        a3 = acceptance.check_a3(tdir, None)
        self.assertTrue(a3["passed"], a3)
        self.assertEqual(a3["evidence"]["steps"], 4)

    def test_numeric_brackets_quoted_from_sources_do_not_block_a4(self):
        tid = self._package()
        tdir = self._tdir(tid)
        p = tdir / "03_scheme" / "scheme.md"
        p.write_text(p.read_text(encoding="utf-8") + "\n> 原句：「polarization and coherence [29]」\n",
                     encoding="utf-8")
        a4 = acceptance.check_a4(tdir, "")
        self.assertTrue(a4["passed"], a4)
        self.assertTrue(any("未能对应到文献库的数字角标" in g and "不阻塞" in g for g in a4["gaps"]), a4)
        self.assertFalse(any("迁移期角标" in g for g in a4["gaps"]), "不对 v8 原生包断言「迁移期残留」")


class TestOperationalAcceptance(_FixtureBase):
    """v8.0.191 收紧：意义节 / 研究对象锁定 / 步骤要素与量化判据 / 方法文献锚点（A5）。

    用户裁决「达标 = 具备开始做的完整信息」：问题准确清晰、意义明确、研究对象具体、
    方案可操作、方法完整可复现且有文献支撑。阈值守记见 constants.py v8.0.191 注释块。
    """

    def _package(self) -> str:
        tid = self._register()["topic_id"]
        res = _legacy_dive(tid, runner=self._mock_runner(tid))
        self.assertFalse(res["gaps"], res)
        return tid

    @staticmethod
    def _tdir(tid: str) -> Path:
        return Path(tstate.topic_dir(tid))

    def test_a2_fails_without_meaning_section(self):
        tid = self._package()
        prob = self._tdir(tid) / "02_problem" / "problem.md"
        text = prob.read_text(encoding="utf-8")
        prob.write_text(re.sub(r"## 为什么是这个问题.*?(?=## 新颖性对照)", "", text, flags=re.S),
                        encoding="utf-8")
        a2 = acceptance.check_a2(self._tdir(tid), tid, {})
        self.assertFalse(a2["passed"], a2)
        self.assertTrue(any("意义节" in g for g in a2["gaps"]), a2["gaps"])

    def test_a2_fails_when_object_not_locked(self):
        """陈述无判定路径、又无「研究对象与范围」节 → 研究对象未锁定。"""
        tid = self._package()
        prob = self._tdir(tid) / "02_problem" / "problem.md"
        prob.write_text(re.sub(r"\*\*判定性说明\*\*.*?(?=\n## )", "", prob.read_text(encoding="utf-8"),
                               flags=re.S), encoding="utf-8")
        a2 = acceptance.check_a2(self._tdir(tid), tid, {})
        self.assertFalse(a2["passed"], a2)
        self.assertTrue(any("研究对象" in g for g in a2["gaps"]), a2["gaps"])

    def test_a2_passes_with_verdict_note_only(self):
        """判定路径即可锁定研究对象——不强制显式「研究对象与范围」节（既有自然写法）。"""
        tid = self._package()
        prob = self._tdir(tid) / "02_problem" / "problem.md"
        text = prob.read_text(encoding="utf-8")
        text = re.sub(r"## 为什么是这个问题（现状与空白）", "## 研究意义", text)
        prob.write_text(text, encoding="utf-8")
        a2 = acceptance.check_a2(self._tdir(tid), tid, {})
        self.assertTrue(a2["passed"], a2["gaps"])

    def test_numbered_prefix_steps_and_heading_fields_recognized(self):
        """v8.0.192：`## 2. S1 …` 阿拉伯数字节前缀 + `### 2.1 方法` 小节标题式字段（phonon-hhg 实稿）。

        2026-11-29 phonon-hhg 重研稿 95KB、六步齐全、字段全部写成小节标题，被判 0 步——
        与 v8.0.171 的「## 一、S1」同族的认写法问题，修识别器而不是白烧重研。
        """
        tid = self._package()
        sch = self._tdir(tid) / "03_scheme" / "scheme.md"
        steps = "".join(
            f"## {i}. S{i} 步骤{i}\n### {i}.1 方法\n做法见 [ref:refA2026]。\n"
            f"### {i}.2 输入\n样品。\n### {i}.3 输出\n数据。\n"
            f"### {i}.4 判据\n信噪比大于 3。\n### {i}.5 预计工作量\n{i} 周。\n\n"
            for i in range(1, 4))
        sch.write_text(steps + "## 4. 风险与首月路线\n先做 S1。\n", encoding="utf-8")
        assemble.assemble_report(tid)
        a3 = acceptance.check_a3(self._tdir(tid), None)
        self.assertTrue(a3["evidence"]["steps"] >= 3, a3)
        self.assertTrue(a3["evidence"]["all_steps_fields"], a3)
        self.assertTrue(a3["evidence"]["criteria_quantified"], a3)
        self.assertTrue(a3["passed"], a3)
        a5 = acceptance.check_a5(self._tdir(tid))
        self.assertTrue(a5["passed"], a5)
        self.assertEqual(a5["evidence"]["unanchored_steps"], [], a5)

    def test_a3_fails_when_step_misses_fields(self):
        tid = self._package()
        sch = self._tdir(tid) / "03_scheme" / "scheme.md"
        sch.write_text(sch.read_text(encoding="utf-8").replace("输入：样本。\n输出：数据。\n", "", 1),
                       encoding="utf-8")
        a3 = acceptance.check_a3(self._tdir(tid), None)
        self.assertFalse(a3["passed"], a3)
        self.assertTrue(any("方法 / 输入 / 输出" in g for g in a3["gaps"]), a3["gaps"])

    def test_a3_quantified_via_calib_table(self):
        """步骤把判据委托给含量化行的判据口径表也算量化（eute4 式单一真相源）。"""
        tid = self._package()
        sch = self._tdir(tid) / "03_scheme" / "scheme.md"
        text = sch.read_text(encoding="utf-8").replace("判据：信噪比 > 3。", "判据：见判据口径表。")
        text += ("\n## 判据口径表（单一真相源）\n\n"
                 "| 口径号 | 判据 | 定义与适用条件 | 数值 | 来源 |\n"
                 "|---|---|---|---|---|\n"
                 "| K1 | 信噪比 | 峰底比 | ≥ 3 | [P] |\n"
                 "| K2 | 保真度 | 同参数重复收敛比例 | ≥ 90% | [P] |\n"
                 "| K3 | 显著性 | Welch t 检验 | p < 0.05 | [P] |\n")
        sch.write_text(text, encoding="utf-8")
        assemble.assemble_report(tid)                       # 方法素材包由 B4 组装挂载
        a3 = acceptance.check_a3(self._tdir(tid), None)
        self.assertTrue(a3["evidence"]["criteria_quantified"], a3)
        self.assertTrue(a3["passed"], a3)

    def test_a3_unquantified_criteria_without_calib_table_fails(self):
        tid = self._package()
        sch = self._tdir(tid) / "03_scheme" / "scheme.md"
        sch.write_text(sch.read_text(encoding="utf-8").replace("判据：信噪比 > 3。", "判据：应有明显信号。"),
                       encoding="utf-8")
        a3 = acceptance.check_a3(self._tdir(tid), None)
        self.assertFalse(a3["passed"], a3)
        self.assertTrue(any("判据未量化" in g for g in a3["gaps"]), a3["gaps"])

    def test_a5_fails_when_method_unanchored(self):
        tid = self._package()
        sch = self._tdir(tid) / "03_scheme" / "scheme.md"
        sch.write_text(sch.read_text(encoding="utf-8").replace("（[ref:refA2026]）", "", 1),
                       encoding="utf-8")
        a5 = acceptance.check_a5(self._tdir(tid))
        self.assertFalse(a5["passed"], a5)
        self.assertEqual(a5["evidence"]["unanchored_steps"], ["1"], a5)

    def test_a5_kb_page_counts_as_anchor(self):
        """知识库方法页也是「完整描述」的载体：[[实存页]] 算锚点（页名集合打桩，自包含）。"""
        tid = self._package()
        sch = self._tdir(tid) / "03_scheme" / "scheme.md"
        sch.write_text(sch.read_text(encoding="utf-8").replace(
            "方法：样品表征（[ref:refA2026]）。", "方法：样品表征 [[floquet-engineering]]。", 1),
            encoding="utf-8")
        with mock.patch.object(acceptance, "_wiki_page_names", return_value={"floquet-engineering"}):
            a5 = acceptance.check_a5(self._tdir(tid))
        self.assertTrue(a5["passed"], a5)
        self.assertGreaterEqual(a5["evidence"]["kb_method_links"], 1, a5)

    def test_a5_dangling_kb_link_does_not_count(self):
        """指向不存在页的 [[链接]] 不是锚点——「完整描述」必须真实可达。"""
        tid = self._package()
        sch = self._tdir(tid) / "03_scheme" / "scheme.md"
        sch.write_text(sch.read_text(encoding="utf-8").replace(
            "方法：样品表征（[ref:refA2026]）。", "方法：样品表征 [[不存在的方法页]]。", 1),
            encoding="utf-8")
        a5 = acceptance.check_a5(self._tdir(tid))
        self.assertFalse(a5["passed"], a5)

class TestSemDedup(_FixtureBase):
    """v8.0.193 输入端语义判重：机械预筛（≥0.50 硬拒）+ agent 仲裁（措辞不同的同一问题）。

    用户裁决 2026-11-29：每个课题聚焦一个具体问题，重复问题不进流程；关键判断不能只靠
    机械指标，引入对应 agent 执行。仲裁失败 fail-open；回归进程 LINSAI_NO_LLM 零 LLM。
    """

    _NOV_OK = {"max_score": 0.08, "threshold": 0.5, "passed": True, "competitor": "", "competitors": []}

    def test_hard_band_rejects_without_llm(self):
        calls = []
        dd = sem_dedup.check_duplicate(
            "重复课题", "问题陈述", novelty={"max_score": 0.9, "threshold": 0.5, "passed": False,
                                            "competitor": "x", "competitors": []},
            llm_fn=lambda *a: calls.append(1) or {}, dry_run=True)
        self.assertEqual((dd["verdict"], dd["band"]), ("duplicate", "hard"))
        self.assertEqual(calls, [], "机械硬拒不调 LLM")

    def test_arbiter_duplicate_verdict(self):
        self._register()                     # 仲裁需要有既有课题可对照
        dd = sem_dedup.check_duplicate(
            "换措辞的同一问题", "能否用偏振分辨谐波谱反演 Berry 曲率偶极贡献",
            novelty=dict(self._NOV_OK),
            llm_fn=lambda s, u: {"duplicate": True, "duplicate_of": "general-x", "reason": "同一可判定问题"},
            source="test", dry_run=True)
        self.assertEqual(dd["verdict"], "duplicate")
        self.assertEqual(dd["duplicate_of"], "general-x")
        self.assertEqual(dd["band"], "arbiter")

    def test_arbiter_distinct_passes(self):
        self._register()                     # 仲裁需要有既有课题可对照
        dd = sem_dedup.check_duplicate(
            "不同的问题", "另一个可判定问题", novelty=dict(self._NOV_OK),
            llm_fn=lambda s, u: {"duplicate": False, "reason": "观测通道与判据不同"},
            source="test", dry_run=True)
        self.assertEqual((dd["verdict"], dd["band"]), ("distinct", "arbiter"))

    def test_llm_failure_fails_open(self):
        """仲裁失败放行——接口抖动不吞候选（误放行由 ready 前的 A2 对照与人工审阅兜底）。"""
        self._register()
        dd = sem_dedup.check_duplicate(
            "t", "p", novelty=dict(self._NOV_OK),
            llm_fn=lambda s, u: (_ for _ in ()).throw(RuntimeError("接口抖动")),
            source="test", dry_run=True)
        self.assertEqual((dd["verdict"], dd["band"]), ("distinct", "fail_open"))
        self.assertIn("fail-open", dd["reason"])

    def test_registration_rejects_semantic_duplicate(self):
        """端到端：register_question 里 agent 判重复 → 不注册，理由带「语义判重」，台账留痕。"""
        tid = self._register()["topic_id"]
        with mock.patch.object(sem_dedup, "_llm_available", return_value=True), \
             mock.patch.object(sem_dedup, "_default_llm",
                               return_value={"duplicate": True, "duplicate_of": tid,
                                             "reason": "同一可判定问题换措辞"}):
            res = registration.register_question(
                title="换措辞的同一问题", problem="能否用另一种测量把贝里曲率偶极贡献分离出来",
                source="test", slug="dedup-probe")
        self.assertFalse(res["registered"], res)
        self.assertIn("语义判重", res["reason"])
        self.assertEqual(res["dedup"]["duplicate_of"], tid)
        ledgers = list(constants.TOPICS_ROOT.glob("_audit/dedup-*.jsonl"))
        self.assertEqual(len(ledgers), 1, "判重台账应落盘（非 dry-run）")
        rec = json.loads(ledgers[0].read_text(encoding="utf-8").splitlines()[-1])
        self.assertEqual((rec["band"], rec["verdict"]), ("arbiter", "duplicate"))

    def test_registration_passes_distinct_and_fuse(self):
        """agent 判「不同」→ 正常注册；保险丝下（LINSAI_NO_LLM，夹具缺省）跳过仲裁直接注册。"""
        with mock.patch.object(sem_dedup, "_llm_available", return_value=True), \
             mock.patch.object(sem_dedup, "_default_llm",
                               return_value={"duplicate": False, "reason": "观测通道不同"}):
            res = registration.register_question(
                title="不同的新问题", problem="全新方向的可判定问题陈述，与库内课题对象不同",
                source="test", slug="dedup-pass")
        self.assertTrue(res["registered"], res)
        res2 = registration.register_question(
            title="保险丝下的新候选", problem="另一个全新问题的陈述", source="test", slug="dedup-fuse")
        self.assertTrue(res2["registered"], res2)


class TestArbiter(_FixtureBase):
    """v8.0.195 ready 包 agent 语义仲裁：证据组装 / 裁决透传 / 失败不阻塞 / dry-run 不落盘。"""

    def _pkg(self) -> str:
        tid = self._register()["topic_id"]
        res = _legacy_dive(tid, runner=self._mock_runner(tid))
        self.assertFalse(res["gaps"], res)
        return tid

    @staticmethod
    def _tdir(tid: str) -> Path:
        return Path(tstate.topic_dir(tid))

    def test_evidence_contains_problem_steps_and_criteria(self):
        tid = self._pkg()
        ev = arbiter.build_evidence(self._tdir(tid))
        self.assertIn("【问题一句话陈述】", ev)
        self.assertIn("【为什么是这个问题（意义）】", ev)
        self.assertIn("S1", ev)
        self.assertIn("判据", ev)
        self.assertLessEqual(len(ev), arbiter._EVIDENCE_MAX)

    def test_verdict_passes_through(self):
        tid = self._pkg()
        r = arbiter.arbitrate_topic(tid, llm_fn=lambda s, u: {
            "verdict": "pass", "scores": {"问题清晰": 5, "意义明确": 4, "对象具体": 4,
                                          "方案可操作": 4, "方法可复现": 5},
            "gaps": [], "reason": "五维达标"}, dry_run=True)
        self.assertEqual(r["verdict"], "pass")
        self.assertEqual(r["scores"]["方法可复现"], 5)

    def test_bad_verdict_fails_unjudged(self):
        tid = self._pkg()
        r = arbiter.arbitrate_topic(tid, llm_fn=lambda s, u: {"verdict": "不知道"},
                                    dry_run=True)
        self.assertEqual(r["verdict"], "unjudged")

    def test_llm_failure_unjudged_not_blocking(self):
        tid = self._pkg()
        r = arbiter.arbitrate_topic(tid, llm_fn=lambda s, u: (_ for _ in ()).throw(RuntimeError("接口抖动")),
                                    dry_run=True)
        self.assertEqual(r["verdict"], "unjudged")
        self.assertIn("仲裁失败", r["reason"])

    def test_arbitrate_all_dry_run_writes_nothing(self):
        tid = self._pkg()
        res = arbiter.arbitrate_all(topic_ids=[tid],
                                    llm_fn=lambda s, u: {"verdict": "weak", "scores": {}, "gaps": ["x"], "reason": "r"},
                                    dry_run=True)
        self.assertEqual((res["ran"], res["weak"]), (1, 1))
        self.assertIsNone(res["report"])
        self.assertEqual(list(constants.TOPICS_ROOT.glob("_audit/arbiter-*")), [], "dry-run 不落盘")


class TestHandoffDocs(_FixtureBase):
    """v8.0.197 交付件：00_README（说明/前置要求/文件地图）与 agent-brief（逐步指令）。

    用户核心需求：产出可被学生/辅助 agent 继续推进的课题——说明文档与 agent 指令由
    B4 组装零 LLM 生成，存量包重组装即得。
    """

    def _pkg(self) -> str:
        tid = self._register()["topic_id"]
        res = _legacy_dive(tid, runner=self._mock_runner(tid))
        self.assertFalse(res["gaps"], res)
        return tid

    @staticmethod
    def _tdir(tid: str) -> Path:
        return Path(tstate.topic_dir(tid))

    def test_readme_and_agent_brief_generated_on_assemble(self):
        tid = self._pkg()
        assemble.assemble_report(tid)
        readme = (self._tdir(tid) / "00_README.md").read_text(encoding="utf-8")
        self.assertIn("阅读顺序", readme)
        self.assertIn("前置要求", readme)
        self.assertIn("文件地图", readme)
        self.assertIn("topic-report.md", readme, "文件地图应列入口报告")
        brief = (self._tdir(tid) / "agent-brief.md").read_text(encoding="utf-8")
        self.assertIn("执行指令", brief)
        self.assertIn("完成标准", brief)
        self.assertIn("理论/数值模拟为主", brief, "理论为主、实验仅后续计划的口径要写明")
        self.assertGreaterEqual(len(set(re.findall(r"^### (S\d+)", brief, re.M))), 3, brief)

    def test_a6_a7_pass_on_report(self):
        """报告含预期结果（≥300 字量化）与启动阅读路线（三组、实引 ≥3）→ A6/A7 过。"""
        tid = self._pkg()
        assemble.assemble_report(tid)
        rep = (self._tdir(tid) / "topic-report.md").read_text(encoding="utf-8")
        a6 = acceptance.check_a6(self._tdir(tid), rep)
        self.assertTrue(a6["passed"], a6)
        a7 = acceptance.check_a7(self._tdir(tid), rep)
        self.assertTrue(a7["passed"], a7)

    def test_a6_fails_when_scheme_has_no_expected_section(self):
        """scheme 源头没有预期结果节 → 组装节选不到 → 报告缺 → A6 挂（须 B3 重研补）。"""
        tid = self._pkg()
        sch = self._tdir(tid) / "03_scheme" / "scheme.md"
        sch.write_text(re.sub(r"## 预期结果与成功图景[\s\S]*?(?=\n## )", "",
                              sch.read_text(encoding="utf-8")), encoding="utf-8")
        assemble.assemble_report(tid)
        rep = (self._tdir(tid) / "topic-report.md").read_text(encoding="utf-8")
        a6 = acceptance.check_a6(self._tdir(tid), rep)
        self.assertFalse(a6["passed"])
        self.assertTrue(any("预期结果" in g for g in a6["gaps"]))

    def test_a6_reports_a_gap_when_expected_is_long_but_not_quantified(self):
        """预期结果够长但没有量化：报 A6 缺口，不许崩（v8.0.209 修 NameError——自 v8.0.197 起一直漏导常量）。"""
        tid = self._pkg()
        tdir = self._tdir(tid)
        long_plain = "预期能分离出两个通道的贡献，并给出可重复的判读流程，供后续实验对照。" * 12
        self.assertGreaterEqual(len(re.sub(r"\s", "", long_plain)), 300)
        report = "# 课题报告\n\n## 二、背景调研摘要\n\n摘要。\n\n## 四、方案分解\n\n### 预期结果与成功图景\n\n" + long_plain + "\n"
        a6 = acceptance.check_a6(tdir, report)
        self.assertFalse(a6["passed"], a6)
        self.assertEqual((a6["evidence"]["quantified"], a6["gaps"]), (False, ["「预期结果」缺量化预期（数字与比较/显著性标记）"]))
        # 整个验收自检也照常跑完：A6 是一条缺口，不是异常
        (tdir / "topic-report.md").write_text(report, encoding="utf-8")
        chk = acceptance.check_topic(tid, gate=False, count_failures=False)
        self.assertFalse(chk["verdict"]["passed"])
        self.assertTrue(any("缺量化预期" in g for g in chk["verdict"]["gaps"]), chk["verdict"]["gaps"])


class TestArbiterMemory(_FixtureBase):
    """v8.0.200 仲裁带记忆 + 报告不覆盖 + 仲裁缺口接进修复链。

    2026-11-30 实测：23 包全判 pass，但 key-transient 被点名「S7 循环验证」的段落一个字没改
    （diff 修复前后的归档稿相同）。成因三处——每轮从零打分、同日报告互相覆盖、仲裁缺口没有
    回到重研。这里逐条锁住。

    报告与课题目录共用 TOPICS_ROOT，所以不打桩常量：报告落进夹具的临时数据域
    （research_topics/_audit/），每个用例各注册一个新课题，互不串记忆。
    """

    def _pkg(self, slug: str) -> str:
        tid = self._register(slug=slug)["topic_id"]
        res = _legacy_dive(tid, runner=self._mock_runner(tid))
        self.assertFalse(res["gaps"], res)
        return tid

    @staticmethod
    def _tdir(tid: str) -> Path:
        return Path(tstate.topic_dir(tid))

    @staticmethod
    def _round(tid: str, reply):
        """跑一轮仲裁：读上轮报告、写本轮报告都在夹具数据域的 _audit/ 里。"""
        return arbiter.arbitrate_all(topic_ids=[tid], llm_fn=reply)["results"][0]

    def test_prior_gaps_are_carried_into_prompt_and_capped(self):
        """上轮 fail 的缺口原样未改：判官即便回 pass，裁决也被压回 fail。"""
        tid = self._pkg("arb-cap")
        gap = "S7 以 S6 前向引擎构造似然再与 S6 比较，属循环验证"
        self._round(tid, lambda s, u: {"verdict": "fail", "scores": {k: 2 for k in arbiter._DIMS},
                                       "gaps": [gap], "reason": "循环验证"})
        seen = {}
        def judge(system, user):
            seen["carried"] = gap in user and "必查项" in user
            seen["schema"] = '"resolved"' in system
            return {"verdict": "pass", "scores": {k: 5 for k in arbiter._DIMS},
                    "gaps": [], "reason": "看着挺好",
                    "resolved": [{"gap": gap, "status": "open", "note": "原段落未改"}]}
        r = self._round(tid, judge)
        self.assertTrue(seen["carried"], "上轮缺口须作为必查项进证据")
        self.assertTrue(seen["schema"], "输出格式须要求逐条裁定")
        self.assertEqual(r["verdict"], "fail", "有未解决旧缺口时裁决不得高于上一轮")
        self.assertEqual(r["resolved"][0]["status"], "open")
        self.assertTrue(r["prior_report"] and r["digest"])

    def test_unjudged_prior_gap_counts_as_open(self):
        """判官没有逐条裁定上轮缺口：不许悄悄漏掉，按仍存在计，pass 压到上一轮等级。"""
        tid = self._pkg("arb-skip")
        self._round(tid, lambda s, u: {"verdict": "weak", "scores": {k: 3 for k in arbiter._DIMS},
                                       "gaps": ["α 未定义物理含义"], "reason": "对象不清"})
        r = self._round(tid, lambda s, u: {"verdict": "pass", "scores": {k: 5 for k in arbiter._DIMS},
                                           "gaps": [], "reason": "全好"})
        self.assertEqual(r["verdict"], "weak")
        self.assertEqual(r["resolved"][0]["status"], "open")

    def test_judged_gap_matched_despite_rewording(self):
        """判官回写缺口时改了标点 / 只摘半句 / 只写序号：都要对得上。

        2026-11-30 首轮 v2 实跑：55 条裁定全被记成「判官未裁定」，因为判官把
        「K9复位保真度与K10」写成「K9复位保真度与、K10」，精确匹配对不上。
        """
        tid = self._pkg("arb-match")
        g1, g2, g3 = ("S7 以 S6 前向引擎构造似然再与 S6 比较，属循环验证",
                      "恰为4点时无残差自由度，不能稳健检验唯一分解",
                      "α 被用作扫描变量但未定义物理含义、单位与独立调控方式")
        self._round(tid, lambda s, u: {"verdict": "fail", "scores": {k: 2 for k in arbiter._DIMS},
                                       "gaps": [g1, g2, g3], "reason": "多处缺口"})
        r = self._round(tid, lambda s, u: {
            "verdict": "pass", "scores": {k: 5 for k in arbiter._DIMS}, "gaps": [], "reason": "已改",
            "resolved": [
                {"gap": "S7以S6前向引擎构造似然再与S6比较、属循环验证", "status": "resolved", "note": "标点不同"},   # 改标点
                {"gap": "恰为4点时无残差自由度", "status": "resolved", "note": "只摘半句"},                           # 子串
                {"gap": "缺口 3", "status": "unverifiable", "note": "只写序号"},                                    # 序号
            ]})
        self.assertEqual([x["status"] for x in r["resolved"]], ["resolved", "resolved", "unverifiable"], r["resolved"])
        # 上一轮 fail：只要还有一条未解决（含「看不清」），裁决就停在 fail——看不清不等于没问题
        self.assertEqual(r["verdict"], "fail", "仍有未解决条目：裁决不高于上一轮")
        # 过短的片段不许当匹配：一条缺口写着「S7」，判官回「S2」不能算裁了它
        table = arbiter._resolve_table({"gaps": ["S7 的方法缺闭环规则与参数来源"]},
                                       [{"gap": "S2", "status": "resolved", "note": "x"}])
        self.assertEqual(table[0]["status"], "open")

    def test_numbered_rewritten_judgements_are_matched(self):
        """判官写「1. <自己改写的摘要>」——文字对不上原文，但序号明确。

        2026-11-30 两次真实调用的原文：key-transient 三条基线缺口都被这样回写，
        文字全是改写的；初版把序号与摘录写进同一个循环、循环体末尾直接 return，
        第一条没对上就退出，三条全记成「未裁定」。
        """
        prior = {"gaps": [
            "S7以S6前向引擎构造似然并反演C、ν，再与同一S6结果比较，存在核心循环验证",
            "ν(t)缺少可观测映射、适用材料、逐点误差阈值及整数性判据",
            "需明确强场驱动下瞬时Berry积分、含时Wilson圈与Floquet–Magnus三者的定义对应关系"]}
        for raw in (
            [{"gap": "1. S7反演似然依赖S6前向引擎再对标S6，闭环未破", "status": "open", "note": "a"},
             {"gap": "2. ν(t)全链条缺失", "status": "open", "note": "b"},
             {"gap": "3. 三种不变量定义对应、占据态与取整规则未见", "status": "open", "note": "c"}],
            [{"gap": "1. S7反演似然依赖S6前向引擎再对标S6，闭环未破，不变量非实测独立给出", "status": "open", "note": "a"},
             {"gap": "2. ν(t)全链条缺失", "status": "open", "note": "b"},
             {"gap": "3. 瞬时Berry积分/Wilson圈/Floquet-Magnus对应及占据态、取整规则未见", "status": "open", "note": "c"}]):
            table = arbiter._resolve_table(prior, raw)
            self.assertEqual([(x["status"], x["note"]) for x in table],
                             [("open", "a"), ("open", "b"), ("open", "c")], raw)
        # 只裁了第 2 条：其余按未裁定计，不许把第 2 条的裁定挪给别的缺口
        table = arbiter._resolve_table(prior, [{"gap": "第2条：ν(t) 全链条缺失", "status": "resolved", "note": "b"}])
        self.assertEqual([x["status"] for x in table], ["open", "resolved", "open"])
        self.assertEqual(table[0]["note"], "判官未裁定这条，按仍存在计")

    # 2026-11-30 的真实文字：key-transient 三条基线缺口原文，与判官对它们的三句改写
    _B = ("S7以S6前向引擎构造似然并反演C、ν，再与同一S6结果比较，存在核心循环验证，无法证明不变量由实测谱独立给出；需建立独立于S6的观测前向模型或留出验证闭环",
          "ν(t)缺少可观测映射、适用材料、逐点误差阈值及整数性判据；K1、K3和整数性规则均只约束C(t)，因此无法判定双不变量目标。",
          "需明确强场驱动下瞬时Berry积分、含时Wilson圈与Floquet–Magnus三者的定义对应关系，并规定带隙闭合、占据态选择、整数取整及低频回退规则")
    _R = ("S7似然由S6前向引擎给出再对标S6，实测不变量非独立，核心问题'实测独立给出'不可判",
          "ν(t)无任何可观测量映射与量化阈值，Z₂通道全链条缺失",
          "瞬时陈数三种定义的对应关系、占据态指定、取整规则未见")
    _OTHER = ("恰为4点时无残差自由度，不能稳健检验唯一分解",
              "热霍尔跳变载体在 MnPS₃ 的量级不可解释",
              "α 被用作扫描变量但未定义物理含义、单位与独立调控方式")

    def test_same_gap_threshold_table(self):
        """判别线的依据：同一缺口的改写须判「同一件事」，不同缺口须判「不同」。改阈值必须过这张表。"""
        for b, r in zip(self._B, self._R):
            self.assertTrue(arbiter._same_gap(r, b), f"改写应认出是同一缺口: {r[:20]}")
            self.assertGreaterEqual(arbiter._containment(r, b), arbiter._SAME_GAP_CONTAIN + 0.05,
                                    "距判别线不足 0.05，阈值需重审")
        for o in self._OTHER:
            for b in self._B:
                self.assertFalse(arbiter._same_gap(o, b), f"不同缺口不应判同一件事: {o[:16]}")
        for i in range(3):
            for j in range(i + 1, 3):
                self.assertFalse(arbiter._same_gap(self._B[i], self._B[j]), "基线缺口彼此是不同的缺口")

    def test_carried_gaps_stay_verbatim_across_rounds(self):
        """未解决的旧缺口进下一轮时沿用原文，不被判官的重述替换；真的新缺口照收。

        判官每轮用自己的话重说一遍，几轮下来一条具体、带出处的批评会被稀释成泛话。
        """
        tid = self._pkg("arb-verbatim")
        self._round(tid, lambda s, u: {"verdict": "fail", "scores": {k: 2 for k in arbiter._DIMS},
                                       "gaps": list(self._B), "reason": "三处实质缺失"})
        extra = "判据口径表 K9 的合成数据回测没有规定噪声注入幅度"
        r = self._round(tid, lambda s, u: {
            "verdict": "fail", "scores": {k: 2 for k in arbiter._DIMS},
            "gaps": list(self._R) + [extra], "reason": "旧缺口仍在，另有一处新的",
            "resolved": [{"gap": "1. x", "status": "open", "note": "a"},
                         {"gap": "2. y", "status": "open", "note": "b"},
                         {"gap": "3. z", "status": "open", "note": "c"}]})
        self.assertEqual(r["gaps"], list(self._B) + [extra], "三条原文照搬 + 一条新缺口，不含判官的重述")
        self.assertEqual(r["verdict"], "fail")

    def test_pass_package_suggestions_are_not_memory(self):
        """pass 包的「补强建议」不是缺口：下一轮不带着它复审，也不封顶。

        2026-11-30 首轮 v2 实跑：11 个基线 pass 包因为带建议，全被压成 weak。
        """
        tid = self._pkg("arb-pass")
        r1 = self._round(tid, lambda s, u: {
            "verdict": "pass", "scores": {k: 5 for k in arbiter._DIMS},
            "gaps": [], "suggestions": ["K9 复位保真度待标定，属开工前例行补测"], "reason": "可开工"})
        self.assertEqual(r1["verdict"], "pass")
        seen = {}
        def judge(system, user):
            seen["carried"] = "必查项" in user
            seen["schema"] = '"resolved"' in system
            return {"verdict": "pass", "scores": {k: 5 for k in arbiter._DIMS}, "gaps": [], "reason": "仍好"}
        r2 = self._round(tid, judge)
        self.assertFalse(seen["carried"], "pass 的建议不该成为下一轮的必查项")
        self.assertFalse(seen["schema"])
        self.assertEqual(r2["verdict"], "pass")
        self.assertEqual(r2["resolved"], [])

    def test_gap_after_pass_does_not_cap_either(self):
        """包先 pass、之后被判出缺口再 later 修好：记忆从最近一次非 pass 判定起算。"""
        tid = self._pkg("arb-later")
        self._round(tid, lambda s, u: {"verdict": "pass", "scores": {k: 5 for k in arbiter._DIMS},
                                       "gaps": [], "suggestions": ["早期建议"], "reason": "可开工"})
        self._round(tid, lambda s, u: {"verdict": "weak", "scores": {k: 3 for k in arbiter._DIMS},
                                       "gaps": ["新出的实质缺口：ν(t) 无独立闭环"], "reason": "退步"})
        r = self._round(tid, lambda s, u: {
            "verdict": "pass", "scores": {k: 5 for k in arbiter._DIMS}, "gaps": [], "reason": "已修",
            "resolved": [{"gap": "ν(t) 无独立闭环", "status": "resolved", "note": "S7 已重构"}]})
        self.assertEqual(r["verdict"], "pass")
        self.assertEqual(len(r["resolved"]), 1, "只带最近一次非 pass 判定的缺口")

    def test_unverifiable_prior_gap_also_caps(self):
        """判官说「节选里看不清」：不算解决，裁决不升（上一轮 weak → 仍是 weak）。"""
        tid = self._pkg("arb-unv")
        self._round(tid, lambda s, u: {"verdict": "weak", "scores": {k: 3 for k in arbiter._DIMS},
                                       "gaps": ["α 未定义物理含义"], "reason": "对象不清"})
        r = self._round(tid, lambda s, u: {
            "verdict": "pass", "scores": {k: 5 for k in arbiter._DIMS}, "gaps": [], "reason": "全好",
            "resolved": [{"gap": "α 未定义物理含义", "status": "unverifiable", "note": "节选没看到"}]})
        self.assertEqual(r["verdict"], "weak")

    def test_resolved_prior_gap_lets_verdict_through(self):
        """逐条判已解决：裁决放行，resolved 表留痕。"""
        tid = self._pkg("arb-ok")
        self._round(tid, lambda s, u: {"verdict": "weak", "scores": {k: 3 for k in arbiter._DIMS},
                                       "gaps": ["α 未定义物理含义"], "reason": "对象不清"})
        r = self._round(tid, lambda s, u: {
            "verdict": "pass", "scores": {k: 5 for k in arbiter._DIMS}, "gaps": [], "reason": "已补定义",
            "resolved": [{"gap": "α 未定义物理含义", "status": "resolved", "note": "S2 已定义"}]})
        self.assertEqual(r["verdict"], "pass")
        self.assertEqual(r["resolved"][0]["status"], "resolved")

    def test_report_order_is_by_recorded_time_not_filename(self):
        """报告先后只看记录里的 at / seq，不看文件名。

        v8.0.200 实做时先后踩了两次：同一秒多轮报告用「-02」「.02」做序号，在字典序上
        都排到无序号那份的前面，「最新一份」取成了更早的一轮。
        """
        tid = self._pkg("arb-order")
        audit = constants.TOPICS_ROOT / "_audit"
        audit.mkdir(parents=True, exist_ok=True)
        rows = [("arbiter-z9.json", "2026-11-29T00:57:20Z", None, "g-old"),
                ("arbiter-m5.json", "2026-11-30T00:00:00Z", 1, "g-r1"),
                ("arbiter-a1.json", "2026-11-30T00:00:00Z", 2, "g-r2"),
                ("arbiter-c3.json", "2026-11-30T00:05:00Z", 4, "g-later")]
        for name, at, seq, g in rows:
            d = {"at": at, "results": [{"topic_id": tid, "verdict": "weak", "gaps": [g]}]}
            if seq:
                d["seq"] = seq
            (audit / name).write_text(json.dumps(d, ensure_ascii=False), encoding="utf-8")
        order = [json.loads(q.read_text(encoding="utf-8"))["results"][0]["gaps"][0]
                 for q in arbiter._report_paths()]
        self.assertEqual(order, ["g-old", "g-r1", "g-r2", "g-later"], "文件名乱序不影响先后")
        self.assertEqual(arbiter.prior_findings(tid, self._tdir(tid))["gaps"], ["g-later"])

    def test_same_second_runs_get_increasing_seq(self):
        """同一秒连跑两轮：两份都留下，seq 递增，后一轮是最新。"""
        tid = self._pkg("arb-seq")
        def mk(g, resolved=None):
            return lambda s, u: {"verdict": "weak", "scores": {k: 3 for k in arbiter._DIMS},
                                 "gaps": [g], "reason": "r", "resolved": resolved or []}
        a = arbiter.arbitrate_all(topic_ids=[tid], llm_fn=mk("第一轮缺口"))
        # 第二轮判官须对第一轮缺口表态；未表态的旧缺口按仍存在计，会与新缺口一起带下去
        b = arbiter.arbitrate_all(topic_ids=[tid], llm_fn=mk(
            "第二轮缺口", [{"gap": "1. 第一轮缺口已补", "status": "resolved", "note": "已改"}]))
        self.assertEqual((a["report"]["seq"], b["report"]["seq"]), (1, 2))
        self.assertEqual(len(arbiter._report_paths()), 2, "不得覆盖")
        self.assertEqual(arbiter.prior_findings(tid, self._tdir(tid))["gaps"], ["第二轮缺口"])

    def test_voided_report_is_not_memory(self):
        """作废的报告不当记忆：给分与内容脱节的那一轮不能把缺口「洗掉」。

        2026-11-30：23 全 pass 那轮作废后若仍被当 prior，key-transient 的基线缺口就没了。
        """
        tid = self._pkg("arb-void")
        gap = "S7 以 S6 前向引擎构造似然再与 S6 比较，属循环验证"
        self._round(tid, lambda s, u: {"verdict": "fail", "scores": {k: 2 for k in arbiter._DIMS},
                                       "gaps": [gap], "reason": "循环验证"})
        # 一轮「全 pass、无缺口」的报告——事后作废
        self._round(tid, lambda s, u: {"verdict": "pass", "scores": {k: 5 for k in arbiter._DIMS},
                                       "gaps": [], "reason": "看着挺好"})
        prior = arbiter.prior_findings(tid, self._tdir(tid))
        # pass 记录不进记忆——所以起点仍是更早的 fail：被刷出一次 pass 不能把之前的缺口洗白
        self.assertEqual(prior.get("gaps"), [gap], "一轮 pass 不清除更早的 fail 缺口")
        last = arbiter._report_paths()[-1]
        d = json.loads(last.read_text(encoding="utf-8"))
        d["voided"] = True
        last.write_text(json.dumps(d, ensure_ascii=False), encoding="utf-8")
        # 再补一轮 weak（判官认定基线缺口已解决、另指出一个新缺口），之后把它作废
        self._round(tid, lambda s, u: {"verdict": "weak", "scores": {k: 3 for k in arbiter._DIMS},
                                       "gaps": ["另一个实质缺口：ν(t) 无独立闭环"], "reason": "退步",
                                       "resolved": [{"gap": "1. S7 循环验证已重构成独立前向模型",
                                                     "status": "resolved", "note": "已改"}]})
        bad = arbiter._report_paths()[-1]
        d = json.loads(bad.read_text(encoding="utf-8"))
        d["voided"] = True
        bad.write_text(json.dumps(d, ensure_ascii=False), encoding="utf-8")
        prior = arbiter.prior_findings(tid, self._tdir(tid))
        self.assertEqual(prior.get("gaps"), [gap], "作废的 weak 报告须跳过，回到基线 fail 的缺口")
        # 对照：不作废时，最近的 weak 记录才是起点
        d["voided"] = False
        bad.write_text(json.dumps(d, ensure_ascii=False), encoding="utf-8")
        prior = arbiter.prior_findings(tid, self._tdir(tid))
        self.assertEqual(prior.get("gaps"), ["另一个实质缺口：ν(t) 无独立闭环"], "不作废时起点是最近这轮 weak")
        # 「判官没对旧缺口表态时原文仍带下去」由 test_carried_gaps_stay_verbatim_across_rounds
        # 走真实的结果组装来验；这里不手写报告里的 gaps 去模拟——那验的不是被测代码。

    def test_reports_do_not_overwrite_and_record_digest(self):
        """同一秒内两轮报告并存（文件名带时间戳），各带方案内容哈希。"""
        tid = self._pkg("arb-files")
        reply = lambda s, u: {"verdict": "pass", "scores": {k: 4 for k in arbiter._DIMS},  # noqa: E731
                              "gaps": [], "reason": "ok"}
        a = arbiter.arbitrate_all(topic_ids=[tid], llm_fn=reply)
        b = arbiter.arbitrate_all(topic_ids=[tid], llm_fn=reply)
        files = sorted(p.name for p in (constants.TOPICS_ROOT / "_audit").glob("arbiter-*.json"))
        self.assertEqual(len(files), 2, f"重跑不得覆盖: {files}")
        self.assertEqual(a["results"][0]["digest"], b["results"][0]["digest"])
        self.assertEqual(len(a["results"][0]["digest"]), 16)
        self.assertEqual(a["report"]["arbiter_version"], "v3")

    def test_resolve_table_matches_paraphrased_rulings(self):
        """v8.0.206：判官不带序号、用自己的话改写缺口——按词组重合度对回去。

        文字取自 2026-12-03 的真实返回：判官的 reason 写着三条均已闭环，三条裁定却全被记成
        「判官未裁定、按仍存在计」。
        """
        old = ["S5判据显式标注「（缺）」：迁移到rt-TDDFT的稳定性退化判定（K4b阈值见§六）在证据中未落地",
               "具体体系/初态/哈密顿量与训练数据生成细节在证据中不可见（可能是节选截断，但需确认）",
               "K2a参考基线斜率仍为[D-M]，依赖S2实验中标定，非开工前锁定"]
        table = arbiter._resolve_table({"gaps": old}, [
            {"gap": "S5判据显式标注（缺）：K4b稳定性退化判定阈值未落地", "status": "resolved", "note": "阈值已写"},
            {"gap": "K2a参考基线斜率为[D-M]，未在开工前锁定", "status": "open", "note": "仍标待标定"},
            {"gap": "具体体系/初态/哈密顿量与训练数据生成细节不可见", "status": "unverifiable", "note": "看不到"},
            {"gap": "方案步骤为0步、判据口径表为空：需重研方案设计", "status": "open", "note": "新问题"}])
        self.assertEqual([(x["status"], x["note"]) for x in table],
                         [("resolved", "阈值已写"), ("unverifiable", "看不到"), ("open", "仍标待标定")])
        # 与任何旧缺口都不相干的裁定不许硬对
        lone = arbiter._resolve_table({"gaps": ["S7 以 S6 前向引擎构造似然再与 S6 比较，属循环验证"]},
                                      [{"gap": "方案步骤为0步、判据口径表为空：需重研方案设计",
                                        "status": "resolved", "note": "x"}])
        self.assertEqual((lone[0]["status"], "判官未裁定" in lone[0]["note"]), ("open", True))

    def test_fresh_gaps_reach_the_repair_prompt_after_old_ones_resolve(self):
        """v8.0.206：旧缺口全解决、判官另点新缺口——新缺口必须进修复链。

        新缺口只写在报告的 gaps 里、不在 resolved 表里；此前只取表里仍 open 的项，取出来是空的。
        """
        tid = self._pkg("arb-fresh")
        old = "S7 以 S6 前向引擎构造似然再与 S6 比较，属循环验证"
        self._round(tid, lambda s, u: {"verdict": "fail", "scores": {k: 2 for k in arbiter._DIMS},
                                       "gaps": [old], "reason": "循环验证"})
        fresh = "K2a 参考基线斜率标 [D-M]，依赖 S2 实验中标定，非开工前锁定"
        second = self._round(tid, lambda s, u: {
            "verdict": "weak", "scores": {k: 4 for k in arbiter._DIMS}, "gaps": [fresh],
            "resolved": [{"gap": "1", "status": "resolved", "note": "已改为独立验证"}], "reason": "旧缺口已闭环"})
        self.assertEqual((second["verdict"], second["gaps"]), ("weak", [fresh]))
        self.assertEqual([x["status"] for x in second["resolved"]], ["resolved"])
        self.assertEqual(gap_repair.arbitral_gaps(tid)["open"], [fresh], "新缺口只在 gaps 里，此前被漏掉")
        self.assertIn(fresh, gap_repair.arbitral_note(tid, "scheme"))

    def test_repair_carries_arbitral_gap_into_scheme_prompt(self):
        """机械验收全过的包：--repair --arbitral 仍重研 B3，仲裁缺口原文进提示词。"""
        from topic_pipeline import cli
        tid = self._pkg("arb-fix")
        assemble.assemble_report(tid)
        self.assertTrue(acceptance.check_topic(tid, dry_run=True)["verdict"]["passed"], "前提：机械验收已过")
        gap = "S7 以 S6 前向引擎构造似然再与 S6 比较，属循环验证"
        self._round(tid, lambda s, u: {"verdict": "fail", "scores": {k: 2 for k in arbiter._DIMS},
                                       "gaps": [gap], "reason": "循环验证"})
        note = gap_repair.arbitral_note(tid, "scheme")
        self.assertIn(gap, note, "仲裁缺口须进重研说明")
        self.assertIn("到被点名的步骤正文里改", note)
        self.assertIn("时间预算", note, "v8.0.204：定向修补要交代时间预算，不许拿整段时限去跑自写模拟")
        self.assertEqual(gap_repair.arbitral_note(tid, "problem"), "", "仲裁缺口只随方案步骤走")
        # v9.0.2：带意见重研必须交代篇幅——各节预算表 + 硬上限 + 去处
        # （2026-12-04 夜里实测：不带这两样，writer 改完从 11,224 字变成 12,386 字，G3 照样不过）
        # v9.0.8：writer 要在原稿上改——原稿被归档后得告诉它在哪（houston 连修 6 轮冗余没关的根因）
        note2 = gap_repair.arbitral_note(tid, "scheme",
                                          archived_scheme=Path("/tmp/_attempts/20260101T000000Z/03_scheme/scheme.md"))
        self.assertIn("【上一稿在这里】", note2)
        self.assertIn("/tmp/_attempts/20260101T000000Z/03_scheme/scheme.md", note2, "原稿路径要写全")
        self.assertIn("不要重写", note2)
        self.assertIn("【现状——按这张表删】", note, "附各节字数 / 预算 / 超出多少")
        self.assertIn("判据口径表", note, "表里逐节列出字数与预算")
        self.assertIn("【硬上限】", note)
        self.assertIn(str(constants.G3_SCHEME_MAX_CHARS), note, "写明主报告硬上限")
        self.assertIn("scheme-supplement.md", note, "细节的去处：补充材料")
        self.assertIn("不删步骤、判据、阈值与出处", note)

        prompts = []
        base = self._mock_runner(tid)
        def runner(profile, prompt, timeout=900):
            prompts.append(prompt)
            r = base(profile, prompt, timeout)
            self._touch_scheme(tid, profile, len(prompts))
            return r
        buf = io.StringIO()
        with mock.patch.object(deep_research, "run_hermes", side_effect=runner), \
             mock.patch.object(snapshot, "commit_topics", return_value={"ok": True, "files": []}), \
             contextlib.redirect_stdout(buf):
            rc = cli._repair_one(tid, dry_run=False, arbitral=True)
        self.assertEqual(rc, 0, buf.getvalue())
        self.assertEqual([p for p in prompts if "出口仲裁未通过" in p], prompts[-1:] and [prompts[-1]])
        self.assertIn("≤ 8000 字", prompts[-1], "v8.0.208：退回重研也要守方案篇幅上限")
        self.assertIn("✓ 带意见重研方案（第 1 次）", buf.getvalue())
        self.assertTrue(list((self._tdir(tid) / "_attempts").glob("*/03_scheme/scheme.md")), "原稿归档")
        self.assertTrue(acceptance.check_topic(tid, dry_run=True)["verdict"]["passed"], "修完仍须机械验收全过")

    def test_repair_without_arbitral_flag_is_untouched(self):
        """不带 --arbitral：机械验收全过照旧直接返回，不发 agent 调用。"""
        from topic_pipeline import cli
        tid = self._pkg("arb-noop")
        assemble.assemble_report(tid)
        buf = io.StringIO()
        with mock.patch.object(deep_research, "run_hermes",
                               side_effect=AssertionError("不应调用 hermes")), \
             contextlib.redirect_stdout(buf):
            rc = cli._repair_one(tid, dry_run=False, arbitral=False)
        self.assertEqual(rc, 0)
        self.assertIn("无需修复", buf.getvalue())


class TestArbiterEvidence(_FixtureBase):
    """v8.0.205 仲裁证据：认得没单列「判据」字段的写法；上一轮点名的缺口附相关原文。

    2026-12-02 实测 tdse-tddft：S5 的判据写成「**K4b：稳定性退化阈值**。……」没有「判据」字段，
    证据里给了判官一行「S5 判据：（缺）」，判官照着判了缺口；另两条「证据里不可见」是节选截断。
    三条都进了下一轮必查项——不改证据，这个包永远过不了。
    """

    SCHEME = (
        "# 方案\n\n"
        "> 课题 ID：general-x ｜ 阶段：B3 方案分解 ｜ 本文件只写 `03_scheme/scheme.md`\n"
        "> 本轮按仲裁意见修补了 K4b 稳定性退化阈值的定义\n\n"
        "## 一、S1：建模\n\n"
        "**方法**。用紧束缚模型构造哈密顿量 [ref:Demo2026ref1]。\n\n"
        "**输入**。晶格常数 a = 4.0 Å。\n\n"
        "**输出**。能带表。\n\n"
        "**判据**。带隙数值与文献相差 ≤ 5%。\n\n"
        "## 二、S5：向 rt-TDDFT 层级的迁移\n\n"
        "**方法**。迁移对象是约束结构，不是网络权重 [ref:Demo2026ref1]。\n\n"
        "**输入**。S1 的参数化族。\n\n"
        "**输出**。两层级 K1 验收对照表。\n\n"
        "**K4b：稳定性退化阈值（本轮锁定的判定闭环）**。迁移成立的判据不能只说「两层级均出现"
        "可量化稳定性退化」——必须写成数字。阈值：**Δ_degrad ≥ 0.5 且 bootstrap 95% 置信区间不包含 0** "
        "方计为出现稳定性退化。\n\n"
        "## 三、S7：收尾\n\n"
        "**方法**。汇总前两步的结论，写成一份总结报告。\n\n"
        "**输入**。S1 与 S5 的输出。\n\n"
        "**输出**。一页总结报告。\n\n"
        "## 九、里程碑\n\n"
        "**首月路线**。第 1 周做 S1 定型；第 2 周跑 S5 的消融对照。\n\n"
        "## 十、遗留项\n\n"
        "- **缺口 1**：已在 S5 第 2 段解决，K4b 阈值写成 Δ_degrad ≥ 0.5。这是 writer 的自述，不能当证据。\n"
    )
    GAP = "S5判据显式标注「（缺）」：迁移到rt-TDDFT的稳定性退化判定（K4b阈值）在证据中未落地"

    def _pkg(self, slug: str) -> str:
        tid = self._register(slug=slug)["topic_id"]
        d = Path(tstate.topic_dir(tid))
        # v8.0.208：篇幅上限内的方案走全文形态；本类的用例验的是超限存量稿的节选形态，锁在节选
        patcher = mock.patch.object(arbiter, "full_scheme_mode", return_value=False)
        patcher.start()
        self.addCleanup(patcher.stop)
        (d / "03_scheme").mkdir(parents=True, exist_ok=True)
        (d / "03_scheme" / "scheme.md").write_text(self.SCHEME, encoding="utf-8")
        (d / "02_problem").mkdir(parents=True, exist_ok=True)
        (d / "02_problem" / "problem.md").write_text("# 问题定位\n\n## 一句话陈述\n\nX 是否成立？\n", encoding="utf-8")
        return tid

    @staticmethod
    def _tdir(tid: str) -> Path:
        return Path(tstate.topic_dir(tid))

    @staticmethod
    def _line(text: str, head: str) -> str:
        hits = [ln for ln in text.splitlines() if ln.strip().startswith(head)]
        return hits[0] if hits else ""

    def test_step_without_criteria_field_shows_sentences_not_missing(self):
        """没单列「判据」字段但正文里有判据：给出句子并说明来源，不再写「（缺）」。"""
        tid = self._pkg("arb-ev-fallback")
        ev = arbiter.build_evidence(self._tdir(tid))
        s5 = self._line(ev, "S5 判据")
        self.assertIn("本步未单列「判据」字段", s5)
        self.assertIn("Δ_degrad ≥ 0.5", s5)
        self.assertNotIn("（缺）", s5)
        s1 = self._line(ev, "S1 判据")
        self.assertIn("≤ 5%", s1)
        self.assertNotIn("本步未单列", s1, "有「判据」字段的步骤写法不变")
        # 连判定 / 阈值字样都没有的步骤，仍然如实写「（缺）」
        self.assertTrue(self._line(ev, "S7 判据").strip().endswith("（缺）"))

    def test_gap_context_retrieves_step_text_and_skips_self_report(self):
        """必查缺口附上 S5 里写 K4b 的那段；修改说明与「遗留项」里的自述不附。"""
        tid = self._pkg("arb-ev-ctx")
        ctx = arbiter.gap_context(self._tdir(tid), [self.GAP])
        body = ctx.split("\n", 1)[1]
        self.assertIn("K4b：稳定性退化阈值", body, body)
        self.assertIn("【缺口 1 相关原文｜方案 S5】", body)
        self.assertNotIn("本轮按仲裁意见修补", body, "方案开头的修改说明只是 writer 的改动清单")
        self.assertNotIn("已在 S5 第 2 段解决", body, "遗留项里的自述不是证据")

    def test_gap_context_is_empty_without_related_text_or_gaps(self):
        tid = self._pkg("arb-ev-empty")
        self.assertEqual(arbiter.gap_context(self._tdir(tid), []), "")
        self.assertEqual(arbiter.gap_context(self._tdir(tid), ["zzz 完全无关的词句 qqq"]), "",
                         "没有够相关的段落就不附，不拿无关段落充数")

    def test_evidence_budget_holds_with_many_gaps(self):
        tid = self._pkg("arb-ev-budget")
        base = arbiter.build_evidence(self._tdir(tid))
        full = arbiter.build_evidence(self._tdir(tid), [f"S5 稳定性退化阈值 K4b 第 {i} 条" for i in range(8)])
        self.assertEqual(arbiter.build_evidence(self._tdir(tid), None), base, "没有缺口时不附相关原文")
        self.assertLessEqual(len(full), arbiter._EVIDENCE_MAX + arbiter._GAP_CTX_MAX + 200)
        self.assertGreater(len(full), len(base))

    def test_arbitrate_prompt_carries_context_for_prior_gaps(self):
        """带记忆复审：上轮点名的缺口，本轮提示词里能看到针对它的原文。"""
        tid = self._pkg("arb-ev-prompt")
        first = arbiter.arbitrate_all(
            topic_ids=[tid],
            llm_fn=lambda s, u: {"verdict": "fail", "scores": {k: 2 for k in arbiter._DIMS},
                                 "gaps": [self.GAP], "reason": "判据缺"})["results"][0]
        self.assertEqual(first["verdict"], "fail")
        seen = {}

        def judge(system, user):
            seen["ctx"] = "【缺口 1 相关原文｜方案 S5】" in user and "Δ_degrad ≥ 0.5" in user
            return {"verdict": "pass", "scores": {k: 5 for k in arbiter._DIMS}, "gaps": [],
                    "resolved": [{"gap": "1", "status": "resolved", "note": "S5 已写阈值"}],
                    "reason": "已补"}

        second = arbiter.arbitrate_all(topic_ids=[tid], llm_fn=judge)["results"][0]
        self.assertTrue(seen["ctx"], "必查缺口的相关原文须进提示词")
        self.assertEqual(second["verdict"], "pass", second)
        self.assertEqual([x["status"] for x in second["resolved"]], ["resolved"])


class TestRouteExcerpt(_FixtureBase):
    """v8.0.203 阅读路线节选与 G1 收缩。2026-12-01 事故的回归。

    事故经过：阅读路线源文 1700–6700 字、报告一律硬切到 1600，tdse-tddft 的「结果分析与对照」
    排在后面被切掉 → A7 挂缺口（内容本来齐全）。修的时候连错三版、而且没先干跑就批量重组装，
    22 份生产报告被改、达标 22 → 10。三版的错各不相同：
      ① 按组切，只认「组名在段首」——23 个包里只有 8 个这么写，其余三组全丢；
      ② 从头按句切——「结果分析」多在 60–77% 处，够不着；
      ③ 节选对了，但 G1 收缩的紧凑版不带组名，凡被收缩的包一律 A7 挂。
    结论写进 _route_excerpt 的 docstring：不解析结构，只认组名；改组装必须先在隔离副本上干跑。
    """

    @staticmethod
    def _tdir(tid: str) -> Path:
        return Path(tstate.topic_dir(tid))

    def _pkg(self, slug: str, route_body: str, expected_body: str = "预期在 S2 观察到信号翻转，p < 0.05。" * 12) -> str:
        # 同一用例里会注册多个课题：标题带上 slug，否则被注册门的去重拦下
        tid = self._register(title=f"阅读路线夹具 {slug}", slug=slug)["topic_id"]
        _legacy_dive(tid, runner=self._mock_runner(tid))
        sch = self._tdir(tid) / "03_scheme" / "scheme.md"
        text = sch.read_text(encoding="utf-8")
        # 换掉夹具自带的两个节
        text = re.sub(r"## 预期结果与成功图景[\s\S]*?(?=\n## )", "## 预期结果与成功图景\n\n" + expected_body + "\n", text, count=1)
        text = re.sub(r"## 启动阅读路线[\s\S]*?(?=\n## )", "## 启动阅读路线\n\n" + route_body + "\n", text, count=1)
        sch.write_text(text, encoding="utf-8")
        assemble.assemble_report(tid)
        return tid

    @staticmethod
    def _three_groups(sec: str) -> bool:
        return all(re.search(g, sec) for g in acceptance.A7_GROUPS)

    def _route_in_report(self, tid: str) -> str:
        rep = (self._tdir(tid) / "topic-report.md").read_text(encoding="utf-8")
        return acceptance._section_body(rep, re.compile(r"^#{1,4}\s[^\n]*启动阅读路线[^\n]*\n", re.M))

    # 今天实测到的三种写法，各造一个长节（> _ROUTE_LIMIT），组名分布在不同位置
    def test_inline_overview_style_keeps_all_groups(self):
        """「**三组速览**：**背景入门**——…」内联 + 说明段占前半（ati-holography 式）。"""
        body = ("先说明读法。" * 60 + "\n\n**三组速览**：**背景入门**——[ref:refA2026]；**方法与实现**——[ref:refB2026]；"
                "**结果分析与对照**——[ref:refC2026]。\n\n" + "逐条展开。" * 200 + "\n\n**方法与实现**。详见 [ref:refB2026]。" + "细节。" * 80)
        tid = self._pkg("route-inline", body)
        sec = self._route_in_report(tid)
        self.assertTrue(self._three_groups(sec), sec[:300])
        self.assertIn("[ref:refC2026]", sec, "结果分析组的文献要在")

    def test_subheading_style_keeps_all_groups(self):
        """`#### 背景入门` 小节标题（floquet-quantum-geometry / houston 式），三组靠后。"""
        body = ("导言。" * 80 + "\n\n#### 背景入门\n" + "背景。" * 100 + "[ref:refA2026]\n\n"
                "#### 方法与实现\n" + "方法。" * 100 + "[ref:refB2026]\n\n#### 结果分析与对照\n" + "结果。" * 100 + "[ref:refC2026]")
        tid = self._pkg("route-head", body)
        self.assertTrue(self._three_groups(self._route_in_report(tid)))

    def test_table_style_keeps_all_groups(self):
        """`| 组别 |` 表格（attosecond-streaking 式）。"""
        body = ("| 组别 | 启动文献 |\n|---|---|\n| 背景入门 | [ref:refA2026] |\n| 方法与实现 | [ref:refB2026] |\n"
                "| 结果分析与对照 | [ref:refC2026] |\n\n" + "表后说明。" * 200)
        tid = self._pkg("route-table", body)
        self.assertTrue(self._three_groups(self._route_in_report(tid)))

    def test_compact_form_under_g1_pressure_keeps_group_names(self):
        """报告逼近 G1、必须收缩时：首月路线 / 预期结果 / 阅读路线一起缩，阅读路线的保底形态仍带组名。

        2026-12-01：紧凑版初版不带组名，凡被收缩的包一律 A7 挂；首月路线与预期结果不参与收缩，
        阅读路线预算一加大就把最大的包顶出上限。
        """
        big = "很长的首月路线内容，逐周排期。" * 120                 # 约 1800 字
        body = "导言。" * 40 + "\n\n背景入门：" + "甲。" * 90 + "[ref:refA2026]\n\n方法与实现：" + "乙。" * 90 + \
               "[ref:refB2026]\n\n结果分析与对照：" + "丙。" * 90 + "[ref:refC2026]"
        tid = self._pkg("route-compact", body, expected_body="预期结果。" * 100)
        sch = self._tdir(tid) / "03_scheme" / "scheme.md"
        text = sch.read_text(encoding="utf-8")
        text = re.sub(r"## 首月路线[\s\S]*?(?=\n## )", "## 首月路线\n\n" + big + "\n", text, count=1)
        sch.write_text(text, encoding="utf-8")
        assemble.assemble_report(tid)
        rep = (self._tdir(tid) / "topic-report.md").read_text(encoding="utf-8")
        chars = len(re.sub(r"\s", "", rep))
        self.assertLessEqual(chars, acceptance.G1_REPORT_MAX_CHARS, f"报告 {chars} 字超 G1")
        self.assertIn("首月路线", rep, "收缩后报告仍须含首月路线（A3）")
        sec = self._route_in_report(tid)
        self.assertTrue(self._three_groups(sec), "收缩后的阅读路线仍须带三个组名（A7）")
        self.assertTrue(acceptance.check_a6(self._tdir(tid), rep)["passed"])
        self.assertTrue(acceptance.check_a7(self._tdir(tid), rep)["passed"])

    def test_source_with_all_groups_never_fails_a7_after_assembly(self):
        """源文三组齐全的包，组装后 A7 必过——这是今天事故的直接形态（源文齐、报告缺）。"""
        for slug, body in (
            ("route-a", "说明。" * 90 + "\n\n背景入门 [ref:refA2026]\n\n" + "方法。" * 60 + "方法与实现 [ref:refB2026]\n\n" + "结果。" * 60 + "结果分析与对照 [ref:refC2026]"),
            ("route-b", "背景入门 [ref:refA2026]\n\n" + "展开。" * 150 + "\n\n方法与实现 [ref:refB2026]\n\n结果分析 [ref:refC2026]"),
        ):
            tid = self._pkg(slug, body)
            rep = (self._tdir(tid) / "topic-report.md").read_text(encoding="utf-8")
            self.assertTrue(acceptance.check_a7(self._tdir(tid), rep)["passed"], slug)


class TestManualRecheck(_FixtureBase):
    """人工复检（工作台按钮 / --check）不计补齐次数；自动复检照常升级到 needs_human。"""

    def _broken(self) -> str:
        tid = self._register()["topic_id"]
        _legacy_dive(tid, runner=self._mock_runner(tid))
        tdir = Path(tstate.topic_dir(tid))
        (tdir / "02_problem" / "problem.md").write_text(BAD_PROBLEM, encoding="utf-8")
        assemble.assemble_report(tid)
        return tid

    def test_manual_recheck_neither_counts_nor_suspends(self):
        tid = self._broken()
        for _ in range(5):                      # 深研进行中被连点数次（2026-11-27 实况）
            out = acceptance.check_topic(tid, count_failures=False)
            self.assertFalse(out["verdict"]["passed"])
        rec = tstate.get_topic(tstate.load_state(), tid)
        self.assertEqual(rec.get("gap_repair_counts") or {}, {}, "人工复检不累计补齐次数")
        self.assertFalse(rec.get("needs_human"), "人工复检不挂起")
        self.assertTrue(rec.get("check_gaps"), "缺口清单照常回写供人看")
        self.assertIn("人工复检，不计补齐次数", (Path(tstate.topic_dir(tid)) / "topic-card.md").read_text(encoding="utf-8"))

    def test_automatic_recheck_still_escalates_after_limit(self):
        tid = self._broken()
        for _ in range(3):
            acceptance.check_topic(tid)
        self.assertTrue(tstate.get_topic(tstate.load_state(), tid)["needs_human"])

    def test_manual_recheck_that_passes_still_promotes(self):
        tid = self._register()["topic_id"]
        _legacy_dive(tid, runner=self._mock_runner(tid))
        assemble.assemble_report(tid)                # 与每日流程一致：先组装再自检
        out = acceptance.check_topic(tid, count_failures=False)
        self.assertTrue(out["verdict"]["passed"], out)
        self.assertEqual(tstate.get_topic(tstate.load_state(), tid)["stage"], "ready")


class TestHermesFuse(unittest.TestCase):
    """回归进程保险丝：环境变量置位后，任何路径都启动不了真实 hermes agent。"""

    def test_env_fuse_blocks_without_launching(self):
        with mock.patch.dict(os.environ, {"LINSAI_NO_HERMES": "1"}), \
                mock.patch.object(hermes_runner.subprocess, "run") as run:
            res = hermes_runner.run_hermes("researcher", "x", timeout=5)
        self.assertFalse(res["success"])
        self.assertEqual(res.get("blocked_by"), "LINSAI_NO_HERMES")
        self.assertIn("不得启动真实 hermes", res["error"])
        run.assert_not_called()

    def test_fuse_is_off_by_default(self):
        with mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop("LINSAI_NO_HERMES", None)
            self.assertFalse(hermes_runner.hermes_disabled_by_env())
        with mock.patch.dict(os.environ, {"LINSAI_NO_HERMES": " "}), \
                mock.patch.object(hermes_runner.subprocess, "run") as run:
            self.assertFalse(hermes_runner.hermes_disabled_by_env(), "空白视同未置位")
            run.assert_not_called()

    def test_regression_entry_sets_the_fuses(self):
        src = (SCRIPTS / "self_test.py").read_text(encoding="utf-8")
        self.assertIn('os.environ["LINSAI_NO_HERMES"] = "1"', src, "self_test --module 须置位 hermes 保险丝")
        self.assertIn('os.environ["LINSAI_NO_LLM"] = "1"', src, "self_test --module 须置位 LLM 保险丝")

    def test_module_load_failure_is_counted_as_failed(self):
        import self_test
        suite = self_test._load_failure_suite("test_broken", RuntimeError("boom"))
        self.assertEqual(suite.summary()["failed"], 1)
        self.assertIn("boom", suite.summary()["results"][0].msg)


class TestHermesStallNotice(unittest.TestCase):
    """v8.0.204：hermes 流式中断时以 returncode=0 回一句「流卡死」提示，不得当成功。

    提示原文取自 2026-12-02 的真实会话（writer 修 berry-mnps3，深研途中合盖休眠）。
    """

    STALL = ("\n\n⚠ Stream stalled mid tool-call (execute_code); the action was not executed. "
             "Ask me to retry if you want to continue.")

    def _run_with_stdout(self, text, returncode=0):
        def fake_deadlines(cmd, env, cwd, timeout, hard_wall_s=None, poll_s=5.0):
            return returncode, text, "", ""

        # v9.0.27：桩必须打在 _run_with_deadlines 上。执行器已从 subprocess.run 换成 Popen
        # （双时钟超时 + 进程组清理），打在 subprocess.run 上拦不住任何东西——而本用例为了测
        # 包装层又故意摘掉了 LINSAI_NO_HERMES 保险丝，等于放真实 agent 进回归进程
        # （2026-12-17 实测：两个用例各跑了一次真实 hermes，60s 与 828s）。
        with mock.patch.dict(os.environ, {}, clear=False), \
                mock.patch("topic_pipeline.write_guard.write_guard") as guard, \
                mock.patch.object(hermes_runner, "_record") as record, \
                mock.patch.object(hermes_runner, "_run_with_deadlines", side_effect=fake_deadlines) as run:
            os.environ.pop("LINSAI_NO_HERMES", None)
            res = hermes_runner.run_hermes("writer", "改方案", timeout=60, note="仲裁修复 scheme")
        return res, record, run, guard

    def test_stall_notice_is_failure_even_with_exit_zero(self):
        res, record, run, guard = self._run_with_stdout(self.STALL)
        run.assert_called_once()
        guard.assert_called_once()
        self.assertFalse(res["success"], "流卡死提示不是产物")
        self.assertIn("Stream stalled mid tool-call", res["error"])
        # _record(profile, elapsed, success, out_chars, in_chars, error, note=…)
        self.assertIs(record.call_args.args[2], False, "账本须记失败")
        self.assertIn("Stream stalled", record.call_args.args[5])

    def test_normal_final_message_still_succeeds(self):
        res, record, _, _ = self._run_with_stdout("✓ 已改写 03_scheme/scheme.md，三条缺口均在正文解决。")
        self.assertTrue(res["success"])
        self.assertIs(record.call_args.args[2], True)

    def test_detect_signature_scope_unchanged(self):
        self.assertEqual(hermes_runner.detect_api_error(self.STALL), "Stream stalled mid tool-call")
        self.assertEqual(hermes_runner.detect_api_error(""), "")
        self.assertEqual(hermes_runner.detect_api_error("✓ 方案已写完"), "")
        # 既有口径不变：超过 2000 字符的输出不判错（防长文里引用错误信息误判）
        self.assertEqual(hermes_runner.detect_api_error("方案全文" * 600 + self.STALL), "")


class TestSnapshotExtraPaths(_GitRepoFixtureBase):
    """快照提交可带附加路径（每日问题发现的审计记录）。"""

    def test_extra_path_is_committed_and_outside_repo_is_rejected(self):
        tid = self._register()["topic_id"]
        base = self._track_root()
        audit = self.root / "_audit" / "discovery-2026-11-27.json"
        audit.parent.mkdir(parents=True, exist_ok=True)
        audit.write_text(json.dumps({"registered": [], "rejected": [{"title": "x"}]}), encoding="utf-8")
        res = snapshot.commit_topics([tid], "topics: 测试", extra_paths=[str(audit)])
        self.assertTrue(res["ok"], res)
        committed = self._committed_since(base)
        self.assertIn("research_topics/_audit/discovery-2026-11-27.json", committed)
        self.assertTrue(self._git("ls-files", "--", "research_topics/_topics.json").stdout.strip(),
                        "状态文件已在初始化提交里（未变更，不重复出现）")

    def test_missing_extra_path_is_ignored_and_outside_is_error(self):
        tid = self._register()["topic_id"]
        self._track_root()
        res = snapshot.commit_topics([tid], "topics: 测试", dry_run=True,
                                     extra_paths=[str(self.root / "_audit" / "nope.json")])
        self.assertTrue(res["ok"], res)
        self.assertNotIn("research_topics/_audit/nope.json", res["paths"])
        bad = snapshot.commit_topics([tid], "topics: 测试",
                                     extra_paths=["/tmp/definitely-outside-lc-repo/x.json"])
        self.assertFalse(bad["ok"])
        self.assertIn("不在仓库内", bad["error"])

    def test_discovery_commits_its_audit_even_without_registrations(self):
        """被拒候选的记录是次日回流的依据——零注册也要入库，不能悬在快照外。"""
        import datetime as _dt
        from topic_pipeline import discovery
        self._register()["topic_id"]                 # 状态文件须在初始化提交里（快照提交的前提）
        inp = Path(self._tmp.name) / "memory" / "weekend-input"
        inp.mkdir(parents=True, exist_ok=True)
        (inp / "summaries-2026-11-26-r1.json").write_text(json.dumps({"summaries": [
            {"source_id": f"paper:on{i}", "title": f"Solid-state high harmonic generation in a moire superlattice {i}",
             "core": "Attosecond strong-field dynamics of high harmonic generation.",
             "summary": "Attosecond strong-field dynamics of high harmonic generation.", "keywords": ["HHG"]}
            for i in range(3)]}), encoding="utf-8")
        self._track_root()
        bad = {"title": "被拒的综述式候选", "question": "莫尔超晶格强场高次谐波研究的综述",
               "evidence": ["paper:on1", "paper:on2", "paper:on3"], "closest_topic_id": "none", "difference": "无"}
        out = discovery.run(runner=lambda s, u, timeout=240: {"candidates": [bad]},
                            now=_dt.datetime(2026, 11, 27, 1, 5, tzinfo=_dt.timezone.utc), input_dir=inp)
        self.assertEqual(out["registered"], [], out)
        self.assertTrue(out["snapshot_commit"]["ok"], out)
        # 审计记录与启动包总览随同一次提交入库（只留一个提交）
        files = self._git("show", "--name-only", "--format=", "HEAD").stdout.split()
        self.assertIn("research_topics/_audit/discovery-2026-11-27.json", files, files)
        self.assertIn("research_topics/_audit/启动包总览.md", files, files)
        self.assertEqual(self._git("rev-list", "--count", "HEAD").stdout.strip(), "2", "init + 这一次")
        self.assertIn("审计记录", self._git("log", "-1", "--format=%s").stdout)


class TestDeepDiveConcurrency(_FixtureBase):
    """深研进行中的标记：目录被中途搬走时优雅收尾；人工复检撞上深研只预览；每日流程跨进程互斥。"""

    def test_relocation_mid_dive_ends_gracefully(self):
        """2026-11-27 实况：B3 还在跑，课题被（工作台复检）晋级到 ready/，目录搬走。
        旧实现回到旧路径写运行记录 → FileNotFoundError，worker 崩溃，快照提交随之丢失。"""
        tid = self._register()["topic_id"]
        base = self._mock_runner(tid)

        def runner(profile, prompt, timeout=900):
            res = base(profile, prompt, timeout)              # 第一步（B1）正常落盘
            tstate.transition(tid, "ready", "测试：深研进行中被搬走")
            return res                                         # 返回时目录已不在原处

        out = _legacy_dive(tid, runner=runner)
        self.assertTrue(out["success"], out)
        self.assertEqual(out["gaps"], [], "目录被搬走不是深研缺口")
        self.assertIn("relocated", out, out)
        self.assertTrue(out["relocated"].endswith(f"ready/{tid}"), out["relocated"])
        self.assertIn("本次深研到此为止", out["steps_run"][-1]["note"])
        rec = tstate.get_topic(tstate.load_state(), tid)
        self.assertEqual(rec["stage"], "ready", "搬走后的状态不被改写")
        self.assertFalse(rec.get("deep_dive_gaps"), "不得把后续步骤记成缺口")
        self.assertFalse(rec.get("deep_dive_running"), "进行中标记在收尾时清除（异常路径也一样）")

    def test_running_marker_set_during_dive_and_cleared_after(self):
        tid = self._register()["topic_id"]
        seen = {}

        def runner(profile, prompt, timeout=900):
            seen[profile] = deep_research.deep_dive_in_progress(tid)
            return self._mock_runner(tid)(profile, prompt, timeout)

        _legacy_dive(tid, runner=runner)
        self.assertEqual(seen, {"researcher": True, "analyst": True, "writer": True}, "三步期间都算进行中")
        self.assertFalse(deep_research.deep_dive_in_progress(tid), "结束后不再算进行中")
        self.assertFalse(tstate.get_topic(tstate.load_state(), tid).get("deep_dive_running"))

    def _passing_package(self) -> str:
        tid = self._register()["topic_id"]
        _legacy_dive(tid, runner=self._mock_runner(tid))
        assemble.assemble_report(tid)
        return tid

    def test_manual_check_during_dive_is_preview_only(self):
        tid = self._passing_package()
        with tstate.state_lock():
            d = tstate.load_state()
            tstate.upsert_topic(d, tid, {"deep_dive_running": {"at": "2026-11-27T01:50:00Z", "pid": os.getpid()}})
            tstate.save_state(d)
        out = acceptance.check_topic(tid, count_failures=False)
        self.assertTrue(out.get("deep_dive_running") and out.get("preview_only"), out)
        self.assertTrue(out["verdict"]["passed"], "预览照常给出判据结果")
        self.assertEqual(tstate.get_topic(tstate.load_state(), tid)["stage"], "kickoff", "深研进行中不晋级")
        self.assertFalse((Path(tstate.topic_dir(tid)) / "kickoff-check.json").exists(), "预览不落盘")

    def test_stale_running_marker_is_ignored(self):
        """worker 崩溃后标记会残留——pid 已不在就不算进行中（否则课题永远只能在预览里看）。"""
        tid = self._passing_package()
        dead = 4_000_000 + 7                                   # macOS pid 上限远低于此
        with tstate.state_lock():
            d = tstate.load_state()
            tstate.upsert_topic(d, tid, {"deep_dive_running": {"at": "2026-11-27T01:50:00Z", "pid": dead}})
            tstate.save_state(d)
        self.assertFalse(deep_research.deep_dive_in_progress(tid))
        out = acceptance.check_topic(tid, count_failures=False)
        self.assertNotIn("deep_dive_running", out, out)
        self.assertEqual(tstate.get_topic(tstate.load_state(), tid)["stage"], "ready")

    def test_automatic_check_is_never_blocked_by_marker(self):
        """每日 worker 自己的复检走 count_failures=True，不受标记影响。"""
        tid = self._passing_package()
        with tstate.state_lock():
            d = tstate.load_state()
            tstate.upsert_topic(d, tid, {"deep_dive_running": {"at": "x", "pid": os.getpid()}})
            tstate.save_state(d)
        out = acceptance.check_topic(tid)
        self.assertTrue(out["verdict"]["passed"], out)
        self.assertEqual(tstate.get_topic(tstate.load_state(), tid)["stage"], "ready")

    def test_daily_run_is_mutually_exclusive_across_processes(self):
        """cron worker 与工作台「运行深研」分属两个进程：锁被占时后者跳过，不对同一课题各跑一遍。"""
        from common import file_lock
        tid = self._register()["topic_id"]
        calls = []

        def runner(profile, prompt, timeout=900):
            calls.append(profile)
            return self._mock_runner(tid)(profile, prompt, timeout)

        with file_lock("topic-daily"):                         # 模拟另一个进程正在跑
            out = daily.run_daily(runner=runner)
        self.assertIn("已在运行", out.get("skipped", ""), out)
        self.assertEqual(calls, [], "拿不到锁不得派活")
        self.assertEqual(tstate.get_topic(tstate.load_state(), tid)["stage"], "questions")
        out2 = daily.run_daily(runner=runner)                  # 锁释放后照常运行
        self.assertEqual(out2.get("processed"), 1, out2)
        self.assertEqual(calls[:3], ["researcher", "analyst", "writer"])

    def test_dry_run_does_not_take_the_lock(self):
        tid = self._register()["topic_id"]
        from common import file_lock
        with mock.patch.object(daily, "file_lock", side_effect=AssertionError("dry-run 不得加锁")):
            with file_lock("topic-daily"):                     # 即便锁被占，预览也能跑
                out = daily.run_daily(dry_run=True, runner=self._mock_runner(tid))
        self.assertTrue(out.get("success"), out)


class TestDailyPhysicsReview(_FixtureBase):
    """v9.0.35：达标后顺带做物理审读（只记录不拦截）。worker 在每课题锁里调它，而 flock 不可重入——
    审读必须复用调用方的锁。2026-12-23 实测：首版让审读自己再拿一次锁，这条路径永远「锁忙」，
    生产上一次都不会审（队列空时的补审在锁外，不受影响，所以只看干跑发现不了）。"""

    def setUp(self):
        super().setUp()
        for name, fn in _ORIG_REVIEW_HOOKS.items():          # 换回真挂点
            hook = mock.patch.object(daily, name, fn)
            hook.start()
            self.addCleanup(hook.stop)

    def test_after_pass_review_reuses_the_topic_lock_held_by_the_worker(self):
        tid = self._register(slug="daily-review")["topic_id"]
        seen = []
        base = self._mock_runner(tid)

        def runner(profile, prompt, timeout=900):
            seen.append(profile)
            if profile == "critic":
                target = Path(tstate.topic_dir(tid)) / "05_review" / "physics-review.md"
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_text("审读结论：需核对 1 处（严重 0、一般 1）\n\n## 逐条发现\n" + "位置与依据。" * 40,
                                  encoding="utf-8")
                return {"success": True, "output": "", "error": "", "elapsed_s": 0.1}
            return base(profile, prompt, timeout)

        def judge(system, user):
            return {"verdict": "pass", "scores": {k: 5 for k in arbiter._DIMS}, "gaps": [], "suggestions": [],
                    "reason": "可开工"}

        cfg = {**daily._config(), "physics_review_enabled": True, "physics_review_fill": False,
               "daily_fill_budget": False}
        with mock.patch.object(daily, "_config", return_value=cfg):
            out = daily.run_daily(runner=runner, llm_fn=judge, gate=True)
        r = out["results"][0]
        self.assertTrue(r["check"]["exit_passed"], r)
        self.assertEqual(seen[-1], "critic", "达标之后接着审读")
        self.assertIn("需核对 1 处", r["physics_review"], r)
        rec = tstate.get_topic(tstate.load_state(), tid)
        self.assertEqual((rec["physics_review"]["status"], rec["physics_review"]["total"]), ("ok", 1), rec)
        self.assertEqual(rec["stage"], "ready", "审读有意见也不影响晋级")


class TestForcedRepair(_FixtureBase):
    """人工触发的修复（--repair）：不受挂起标记与补齐次数限制；目录冲突仍然拦。"""

    def _broken_with_counts(self, **flags) -> str:
        tid = self._register()["topic_id"]
        _legacy_dive(tid, runner=self._mock_runner(tid))
        tdir = Path(tstate.topic_dir(tid))
        (tdir / "02_problem" / "problem.md").write_text(BAD_PROBLEM, encoding="utf-8")
        assemble.assemble_report(tid)
        with tstate.state_lock():
            d = tstate.load_state()
            tstate.upsert_topic(d, tid, flags)
            tstate.save_state(d)
        return tid

    def test_force_repairs_even_when_suspended_and_exhausted(self):
        tid = self._broken_with_counts(needs_human=True, gap_repair_counts={"新颖性对照": 99})
        v = acceptance.check_topic(tid, dry_run=True)["verdict"]
        self.assertFalse(v["passed"])
        res = gap_repair.auto_repair(tid, runner=self._mock_runner(tid), force=True, verdict=v)
        self.assertTrue(res["acted"], res)
        self.assertEqual([r["step"] for r in res["research"]], ["problem"], "直接用传入的复判结果定计划")
        assemble.assemble_report(tid)
        self.assertTrue(acceptance.check_topic(tid, count_failures=False)["verdict"]["passed"])

    def test_without_force_suspended_topic_is_left_alone(self):
        tid = self._broken_with_counts(needs_human=True)
        v = acceptance.check_topic(tid, dry_run=True)["verdict"]
        res = gap_repair.auto_repair(tid, runner=self._mock_runner(tid), verdict=v)
        self.assertFalse(res["acted"])
        self.assertTrue(res["skipped"].startswith("needs_human"), res)
        self.assertFalse((Path(tstate.topic_dir(tid)) / "_attempts").exists())

    def test_force_still_refuses_on_stage_dir_conflict(self):
        tid = self._broken_with_counts(needs_human=True, stage_dir_conflict=["目标阶段目录已存在"])
        v = acceptance.check_topic(tid, dry_run=True)["verdict"]
        res = gap_repair.auto_repair(tid, runner=self._mock_runner(tid), force=True, verdict=v)
        self.assertFalse(res["acted"])
        self.assertIn("阶段目录冲突", res["skipped"])

    def test_deep_dive_never_clears_a_suspension_set_for_other_reasons(self):
        """深研收尾曾按缺口计数重算 needs_human——会把因目录冲突挂起的课题悄悄解除。"""
        tid = self._register()["topic_id"]
        with tstate.state_lock():
            d = tstate.load_state()
            tstate.upsert_topic(d, tid, {"needs_human": True, "stage_dir_conflict": ["x"], "check_gaps": ["x"]})
            tstate.save_state(d)
        _legacy_dive(tid, runner=self._mock_runner(tid))
        rec = tstate.get_topic(tstate.load_state(), tid)
        self.assertTrue(rec["needs_human"], "目录冲突的挂起不得被深研解除")

    def test_cli_repair_end_to_end_with_mock_hermes(self):
        import contextlib
        import io
        from topic_pipeline import cli
        tid = self._broken_with_counts(needs_human=True, gap_repair_counts={"新颖性对照": 99})
        buf = io.StringIO()
        with mock.patch.object(deep_research, "run_hermes", self._mock_runner(tid)), contextlib.redirect_stdout(buf):
            rc_dry = cli.main(["--repair", tid, "--dry-run"])
        self.assertEqual(rc_dry, 0, buf.getvalue())
        self.assertIn("(预览)", buf.getvalue())
        self.assertIn("将定向重研: problem", buf.getvalue())
        self.assertFalse((Path(tstate.topic_dir(tid)) / "_attempts").exists(), "dry-run 不动产物")

        buf = io.StringIO()
        with mock.patch.object(deep_research, "run_hermes", self._mock_runner(tid)), contextlib.redirect_stdout(buf):
            rc = cli.main(["--repair", tid])
        out = buf.getvalue()
        self.assertEqual(rc, 0, out)
        self.assertIn("十三项全过", out)
        rec = tstate.get_topic(tstate.load_state(), tid)
        self.assertFalse(rec.get("needs_human"), "达标后挂起标记清掉")
        self.assertEqual(rec.get("check_gaps"), [])
        self.assertIn("启动包总览", (self.root / "_audit" / "启动包总览.md").read_text(encoding="utf-8"), "修复后刷新总览")

        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc_again = cli.main(["--repair", tid])
        self.assertEqual(rc_again, 0)
        self.assertIn("已达标", buf.getvalue(), "已达标的不重复修")


class TestOverview(_FixtureBase):
    """启动包总览：一页看清达标 / 不达标 / 在途；只读复判；落盘并随快照提交。"""

    def test_arbitration_grade_column(self):
        """v8.0.207：达标表带最新一次 agent 仲裁的等级；v8.0.208：机械全过而仲裁非 pass 的算不达标，
        列在「不达标」表里并写清怎么修；文本改过的 pass 不再算达标；作废的报告不算。"""
        from topic_pipeline import overview
        ids = []
        for slug in ("arb-a", "arb-b"):
            tid = self._register(title=f"课题{slug}", problem="甲课题能否做成", slug=slug)["topic_id"]
            _legacy_dive(tid, runner=self._mock_runner(tid))
            assemble.assemble_report(tid)
            acceptance.check_topic(tid, count_failures=False)          # 晋级 ready
            ids.append(tid)
        ids.sort()
        weak_fn = lambda s, u: {"verdict": "weak", "scores": {k: 4 for k in arbiter._DIMS},  # noqa: E731
                                "gaps": ["S2 判据的分母未写明"], "reason": "补强"}
        self._arb_pass(ids[0])
        self._arb_pass(ids[1], weak_fn)
        d = overview.collect()
        self.assertEqual([r["topic_id"] for r in d["ready"] if r["passed"]], [ids[0]], "机械全过 + 仲裁 pass 才算达标")
        self.assertEqual([r["topic_id"] for r in d["ready"] if not r["passed"]], [ids[1]])
        text = overview.render(d)
        table = text.split("## 一、达标可用", 1)[1].split("## 二、", 1)[0]
        bad = text.split("## 二、已产出、不达标", 1)[1].split("## 三、", 1)[0]
        self.assertIn(f"`{ids[0]}`", table)
        self.assertIn("| 方案 | 文献核实 | 仲裁 | 审读 | 排行 | 精修 | 报告 |", text)
        self.assertIn("✓ pass", table)
        self.assertIn(f"`{ids[1]}`", bad, "仲裁 weak 的列在不达标表里")
        self.assertIn("出口仲裁 weak（1 条缺口）", bad)
        self.assertIn("带意见重研方案（--repair，约 10 分钟）", bad)
        self.assertIn("**达标可用 1 个**", text)
        self.assertIn("已产出、不达标 1 个", text)
        self.assertIn("仲裁：pass 1 / weak 1 / fail 0", text)
        self.assertIn("A1–A7 + G1–G4 + H1–H2", text, "表头写现行验收规则")
        # 作废 weak 那份报告 → 回到「未仲裁」：仍不算达标，修法变成复仲裁
        audit = constants.TOPICS_ROOT / "_audit"
        hit = [p for p in audit.glob("arbiter-*.json")
               if (json.loads(p.read_text(encoding="utf-8")).get("results") or [{}])[0].get("topic_id") == ids[1]]
        self.assertEqual(len(hit), 1, hit)
        rep = json.loads(hit[0].read_text(encoding="utf-8"))
        rep.update(voided=True, voided_reason="测试作废")
        hit[0].write_text(json.dumps(rep, ensure_ascii=False, indent=2), encoding="utf-8")
        text2 = overview.render(overview.collect())
        self.assertIn("还没过出口仲裁", text2, "没有有效仲裁记录的不算达标，写明还没过出口仲裁")
        self.assertIn("复仲裁（--arbitrate，约 10 秒）", text2)
        self.assertIn("仲裁：pass 1 / weak 0 / fail 0　（未仲裁 1）", text2)
        # 此后文本改过 → pass 的结论过期，不再算达标
        sch = Path(tstate.topic_dir(ids[0])) / "03_scheme" / "scheme.md"
        sch.write_text(sch.read_text(encoding="utf-8") + "\n## 遗留项\n\n- 无。\n", encoding="utf-8")
        text3 = overview.render(overview.collect())
        self.assertIn("**达标可用 0 个**", text3)
        self.assertIn("仲裁结论已过期", text3)
        self.assertEqual(overview._arb_cell({"arbitral": {"verdict": "pass", "fresh": False}}),
                         "◐ pass（文本已改，待复仲裁）")

    def test_render_counts_and_sections(self):
        from topic_pipeline import overview
        good = self._register(title="达标的课题甲", problem="甲课题能否做成", slug="ok-a")["topic_id"]
        _legacy_dive(good, runner=self._mock_runner(good))
        assemble.assemble_report(good)
        acceptance.check_topic(good, count_failures=False)                 # 晋级 ready
        self._arb_pass(good)                                                 # v8.0.208：达标 = 机械全过 + 仲裁 pass
        bad = self._register(title="带缺口的课题乙", problem="乙课题能否做成", slug="gap-b")["topic_id"]
        _legacy_dive(bad, runner=self._mock_runner(bad))
        # ≥200 字节才被当作存在的文件；陈述不是问句、且没有新颖性对照
        Path(tstate.topic_dir(bad), "02_problem", "problem.md").write_text(
            BAD_PROBLEM + "\n" + "本课题综述贝里曲率偶极在非线性霍尔效应中的作用与现有结果。" * 4, encoding="utf-8")
        assemble.assemble_report(bad)
        acceptance.check_topic(bad, count_failures=False)                  # 不计次地判出缺口
        tstate.transition(bad, "ready", "测试：放进已产出")                 # 让它算作「已产出」
        self._register(title="排队中的候选丙", problem="丙课题能否做成", slug="q-c")

        d = overview.collect()
        self.assertEqual([r["topic_id"] for r in d["ready"] if r["passed"]], [good])
        self.assertEqual([r["topic_id"] for r in d["ready"] if not r["passed"]], [bad])
        self.assertTrue(d["questions"][0]["topic_id"].startswith("general-q-c-"), d["questions"])   # 后缀是注册日期
        text = overview.render(d)
        self.assertIn("**达标可用 1 个**", text)
        self.assertIn("已产出、不达标 1 个", text)
        self.assertIn("能否在实验上分离贝里曲率偶极贡献", text,
                      "达标包的一句话问题取自报告（B2 之后已同步为问题定位的陈述）")
        self.assertIn("陈述不是可判定的问句", text)
        self.assertIn("重做问题定位（约 13 分钟）", text)
        self.assertIn("候选待深研 1 个", text)
        self.assertEqual([r["code"] for r in d["ready"][1]["failed"]], ["A2"])

    def test_write_is_read_only_for_topics_and_dry_run_writes_nothing(self):
        from topic_pipeline import overview
        tid = self._register()["topic_id"]
        before = tstate.load_state()
        dry = overview.write(dry_run=True)
        self.assertNotIn("path", dry)
        self.assertFalse((self.root / "_audit").exists(), "dry-run 不落盘")
        res = overview.write(commit=False)
        self.assertTrue(Path(res["path"]).exists())
        self.assertEqual(res["counts"]["bad"], 0, "还在候选队列的不算已产出")
        self.assertEqual(tstate.load_state(), before, "生成总览不改动任何课题状态")
        with mock.patch.object(overview, "write", side_effect=RuntimeError("x")):
            self.assertIsNone(overview.refresh_path(), "刷新失败不影响主流程")

    def test_daily_and_discovery_refresh_the_overview(self):
        from topic_pipeline import discovery, overview
        calls = []
        tid = self._register()["topic_id"]
        fake = lambda *a, **k: calls.append("daily") or {"path": "/nonexistent/启动包总览.md"}   # noqa: E731
        with mock.patch.object(overview, "write", side_effect=fake):
            out = daily.run_daily(runner=self._mock_runner(tid))
        self.assertEqual(calls, ["daily"], "每日流程收尾刷新总览；dry-run 不刷")
        self.assertTrue(out["snapshot_commit"]["ok"], out["snapshot_commit"])
        calls.clear()
        with mock.patch.object(overview, "write", side_effect=fake):
            daily.run_daily(dry_run=True, runner=self._mock_runner(tid))
        self.assertEqual(calls, [])
        import datetime as _dt
        inp = Path(self._tmp.name) / "memory" / "weekend-input"
        inp.mkdir(parents=True, exist_ok=True)
        (inp / "summaries-2026-11-26-r1.json").write_text(json.dumps({"summaries": [
            {"source_id": f"paper:on{i}", "title": f"Solid-state high harmonic generation in a moire superlattice {i}",
             "core": "Attosecond strong-field dynamics of high harmonic generation.",
             "summary": "Attosecond strong-field dynamics of high harmonic generation.", "keywords": ["HHG"]}
            for i in range(3)]}), encoding="utf-8")
        cand = {"title": "莫尔超晶格中强场高次谐波的阿秒动力学", "question": "莫尔超晶格能否用高次谐波读出强场下的阿秒动力学？",
                "evidence": ["paper:on1", "paper:on2", "paper:on3"], "closest_topic_id": "none", "difference": "无"}
        fake = lambda *a, **k: calls.append("discovery") or {"path": "/nonexistent/启动包总览.md"}   # noqa: E731
        with mock.patch.object(overview, "write", side_effect=fake):
            out = discovery.run(runner=lambda s, u, timeout=240: {"candidates": [cand]},
                                now=_dt.datetime(2026, 11, 27, 1, 5, tzinfo=_dt.timezone.utc), input_dir=inp)
        self.assertTrue(out["success"], out)
        self.assertEqual(calls, ["discovery"], "问题发现之后刷新总览，且随同一次提交入库")

    def test_cli_overview_prints_and_writes(self):
        import contextlib
        import io
        from topic_pipeline import cli
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc = cli.main(["--overview"])
        self.assertEqual(rc, 0, buf.getvalue())
        self.assertIn("启动包总览已刷新", buf.getvalue())
        self.assertTrue((self.root / "_audit" / "启动包总览.md").exists())


class TestProblemSync(_FixtureBase):
    """B2 之后课题卡与状态的「一句话问题」同步为问题定位的陈述。"""

    def test_b2_syncs_card_and_state_problem(self):
        tid = self._register(title="同步测试课题", problem="注册时写下的旧问题文本，能否做成", slug="sync-a")["topic_id"]
        res = _legacy_dive(tid, runner=self._mock_runner(tid))
        self.assertFalse(res["gaps"], res)
        rec = tstate.get_topic(tstate.load_state(), tid)
        card = (Path(tstate.topic_dir(tid)) / "topic-card.md").read_text(encoding="utf-8")
        self.assertEqual(rec["problem"], "能否在实验上分离贝里曲率偶极贡献。")
        self.assertIn("- 一句话问题: 能否在实验上分离贝里曲率偶极贡献。", card)
        self.assertNotIn("注册时写下的旧问题文本", card)
        self.assertIn("一句话问题同步为问题定位的陈述", card)

    def test_missing_statement_section_leaves_card_untouched(self):
        tid = self._register(title="无陈述节", problem="旧问题文本能否做成", slug="sync-b")["topic_id"]
        tdir = Path(tstate.topic_dir(tid))
        (tdir / "02_problem").mkdir(parents=True, exist_ok=True)
        (tdir / "02_problem" / "problem.md").write_text("## 别的标题\n\n没有问题一句话陈述这一节。\n", encoding="utf-8")
        self.assertEqual(deep_research.sync_problem_statement(tdir, tid), "")
        self.assertEqual(tstate.get_topic(tstate.load_state(), tid)["problem"], "旧问题文本能否做成")
        self.assertIn("- 一句话问题: 旧问题文本能否做成", (tdir / "topic-card.md").read_text(encoding="utf-8"))

    def test_existing_topics_hint_lists_other_topics_with_their_problem(self):
        tid = self._register(title="甲课题", problem="甲课题：能否用固体高次谐波读出拓扑不变量", slug="hint-a")["topic_id"]
        other = self._register(title="乙课题", problem="乙课题：二维材料声子谱的第一性原理计算流程", slug="hint-b")
        self.assertTrue(other["registered"], other)                  # 文本足够不同，过新颖性硬门
        tdir = Path(tstate.topic_dir(tid))
        prompt = deep_research._prompt("problem", tdir, {"title": "甲课题", "problem": "x"})
        self.assertIn("【本库既有课题清单】", prompt)
        self.assertIn("乙课题：二维材料声子谱的第一性原理计算流程", prompt)
        self.assertNotIn("甲课题：能否用固体高次谐波读出拓扑不变量", prompt, "不列自己")
        self.assertIn("先读背景材料（绝对路径）", prompt)


class TestRepairBatchAndHeal(_FixtureBase):
    """--repair all（可重复执行的批处理）与「修复被打断」后的自愈。"""

    def _broken(self, slug: str) -> str:
        tid = self._register(title=f"待修课题 {slug}", problem=f"{slug} 课题：能否用圆偏振太赫兹调控反铁磁畴", slug=slug)["topic_id"]
        _legacy_dive(tid, runner=self._mock_runner(tid))
        tdir = Path(tstate.topic_dir(tid))
        (tdir / "02_problem" / "problem.md").write_text(
            BAD_PROBLEM + "\n" + "本课题综述贝里曲率偶极在非线性霍尔效应中的作用与现有结果。" * 4, encoding="utf-8")
        assemble.assemble_report(tid)
        tstate.transition(tid, "ready", "测试：放进已产出")
        return tid

    def _valid(self, slug: str) -> str:
        tid = self._register(title=f"达标课题 {slug}", problem=f"{slug} 课题：二维材料声子谱的第一性原理计算流程", slug=slug)["topic_id"]
        _legacy_dive(tid, runner=self._mock_runner(tid))
        assemble.assemble_report(tid)
        acceptance.check_topic(tid, count_failures=False)
        return tid

    def test_repair_all_skips_valid_and_is_repeatable(self):
        import contextlib
        import io
        from topic_pipeline import cli
        good = self._valid("batch-ok")
        bad = self._broken("batch-gap")
        buf = io.StringIO()
        with mock.patch.object(deep_research, "run_hermes", self._mock_runner(bad)), contextlib.redirect_stdout(buf):
            rc = cli.main(["--repair", "all"])
        out = buf.getvalue()
        self.assertEqual(rc, 0, out)
        self.assertIn("待修复的启动包 1 个", out)
        self.assertIn(bad, out)
        self.assertNotIn(f"定向重研", out.split(good)[0].split("\n", 1)[1] if good in out else "", "已达标的不会被重研")
        self.assertIn("十三项全过", out)
        self.assertFalse(tstate.get_topic(tstate.load_state(), bad)["needs_human"])
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc2 = cli.main(["--repair", "all"])
        self.assertEqual(rc2, 0)
        self.assertIn("待修复的启动包 0 个", buf.getvalue(), "可重复执行：已修好的不再出现")

    def test_repair_batch_stops_after_two_consecutive_failures(self):
        import contextlib
        import io
        from topic_pipeline import cli
        tids = [self._broken(f"batch-f{i}") for i in range(3)]
        fail = lambda profile, prompt, timeout=900: {"success": False, "error": "模拟 API 故障", "elapsed_s": 0}   # noqa: E731
        buf = io.StringIO()
        with mock.patch.object(deep_research, "run_hermes", fail), contextlib.redirect_stdout(buf):
            rc = cli.main(["--repair", "all"])
        out = buf.getvalue()
        self.assertEqual(rc, 1)
        self.assertIn("待修复的启动包 3 个", out)
        self.assertIn("[1/3]", out)
        self.assertIn("[2/3]", out)
        self.assertNotIn("[3/3]", out, "连续 2 个失败即停")
        self.assertIn("连续 2 个修复失败", out)
        for tid in tids:
            self.assertTrue((Path(tstate.topic_dir(tid)) / "02_problem" / "problem.md").exists(), "失败的原稿已移回")

    def test_background_rerun_keeps_bib_entries_still_cited_by_other_files(self):
        """重研 B1 的 agent 若把文献库整库换成自己的一套键，别的文件（旧方案分解）引用的旧条目会悬空
        （2026-11-28 实测 keldysh：7 个键悬空）。修复前给文献库留底，修复后把仍被引用的旧条目合并回来。"""
        tid = self._register()["topic_id"]
        base = self._mock_runner(tid)
        _legacy_dive(tid, runner=base)
        tdir = Path(tstate.topic_dir(tid))
        bib = tdir / "04_references" / "references.bib"
        bib.write_text(bib.read_text(encoding="utf-8") + (
            "@article{OldRef2020,\n  title = {An older paper still cited by the scheme},\n  author = {Old, A.},\n"
            "  year = {2020},\n  source = {knowledge/wiki/papers/old.md}\n}\n"), encoding="utf-8")
        scheme = tdir / "03_scheme" / "scheme.md"
        scheme.write_text(scheme.read_text(encoding="utf-8") + "\n依据旧文献 [ref:OldRef2020]。\n", encoding="utf-8")
        assemble.assemble_report(tid)

        def replacing_runner(profile, prompt, timeout=900):
            res = base(profile, prompt, timeout)
            if profile == "researcher":       # 模拟整库重写：新文献库只剩一条、不含旧条目
                bib.write_text("@article{refA2026,\n  title = {Demo A},\n  year = {2026},\n  source = {knowledge/wiki/papers/a.md}\n}\n", encoding="utf-8")
            return res

        v = acceptance.check_topic(tid, dry_run=True)["verdict"]
        v["results"] = [dict(r, passed=False) if r["code"] == "A1" else r for r in v["results"]]
        res = gap_repair.auto_repair(tid, runner=replacing_runner, force=True, verdict=v)
        item = next(r for r in res["research"] if r["step"] == "background")
        self.assertTrue(item["ok"], res)
        self.assertEqual(sorted(item["bib_merged"]), ["OldRef2020", "refB2026", "refC2026"], "旧方案引用的旧条目、新文献地图与启动阅读路线引用的条目都要在")
        text = bib.read_text(encoding="utf-8")
        self.assertIn("{OldRef2020,", text)
        self.assertIn("{refA2026,", text)
        self.assertEqual(item["bib_pruned"], [], "只重研 B1 时旧方案还在引用，不移出")
        self.assertTrue(list((tdir / "_attempts").glob("*/04_references/references.bib")), "重研前的文献库留底")
        assemble.assemble_report(tid)
        self.assertTrue(acceptance.check_topic(tid, count_failures=False)["verdict"]["passed"], "合并后 A4 不再悬空")

    def test_refine_prunes_old_entries_nobody_cites_after_scheme_rewrite(self):
        """完善（B1 + B3 都重做）：B1 之后为保护旧方案合并回的旧条目，在 B3 重写、旧方案不再引用之后移出，
        否则 A4 的被引用比例会被拉低。新文献地图 / 新方案仍引用的条目保留。"""
        tid = self._register()["topic_id"]
        base = self._mock_runner(tid)
        _legacy_dive(tid, runner=base)
        tdir = Path(tstate.topic_dir(tid))
        bib = tdir / "04_references" / "references.bib"
        bib.write_text(bib.read_text(encoding="utf-8") + (
            "@article{OldRef2020,\n  title = {An older paper still cited by the scheme},\n  author = {Old, A.},\n"
            "  year = {2020},\n  source = {knowledge/wiki/papers/old.md}\n}\n"), encoding="utf-8")
        scheme = tdir / "03_scheme" / "scheme.md"
        scheme.write_text(scheme.read_text(encoding="utf-8") + "\n依据旧文献 [ref:OldRef2020]。\n", encoding="utf-8")
        assemble.assemble_report(tid)

        old_entry = ("@article{OldRef2020,\n  title = {An older paper still cited by the scheme},\n  author = {Old, A.},\n"
                     "  year = {2020},\n  source = {knowledge/wiki/papers/old.md}\n}\n")

        def replacing_runner(profile, prompt, timeout=900):
            res = base(profile, prompt, timeout)
            if profile == "researcher":       # 整库重写：只剩一条
                bib.write_text("@article{refA2026,\n  title = {Demo A},\n  year = {2026},\n  source = {knowledge/wiki/papers/a.md}\n}\n", encoding="utf-8")
            elif profile == "writer":         # writer 重写方案与文献库时保留了旧条目（但新方案不再引用它）
                bib.write_text(bib.read_text(encoding="utf-8") + old_entry, encoding="utf-8")
            return res

        v = acceptance.check_topic(tid, dry_run=True)["verdict"]
        v["results"] = [dict(r, passed=False) if r["code"] in ("A1", "A3") else r for r in v["results"]]
        res = gap_repair.auto_repair(tid, runner=replacing_runner, force=True, verdict=v)
        items = {r["step"]: r for r in res["research"]}
        self.assertEqual(sorted(items["background"]["bib_merged"]), ["OldRef2020", "refB2026", "refC2026"])
        self.assertEqual(items["background"]["bib_pruned"], [], "B1 完成时旧方案还在引用")
        self.assertEqual(sorted(items["scheme"]["bib_pruned"]), ["OldRef2020"], "B3 重写后旧方案不再引用 → 移出")
        text = bib.read_text(encoding="utf-8")
        self.assertNotIn("{OldRef2020,", text)
        self.assertIn("{refB2026,", text, "新文献地图仍在引用的保留")
        assemble.assemble_report(tid)
        self.assertTrue(acceptance.check_topic(tid, count_failures=False)["verdict"]["passed"])

    def test_heal_restores_archived_draft_left_by_interrupted_repair(self):
        tid = self._valid("heal-a")
        tdir = Path(tstate.topic_dir(tid))
        moved = gap_repair._archive(tdir, "problem", "20261128T000000Z")     # 模拟：归档之后进程被杀
        self.assertEqual(len(moved), 1)
        self.assertFalse((tdir / "02_problem" / "problem.md").exists())
        self.assertEqual(gap_repair.heal_orphan_archive(tdir), ["02_problem/problem.md"])
        self.assertTrue((tdir / "02_problem" / "problem.md").exists(), "归档稿已移回原位")
        self.assertEqual(gap_repair.heal_orphan_archive(tdir), [], "无空位时什么都不做")
        self.assertFalse(list((tdir / "_attempts").rglob("problem.md")))

    def test_auto_repair_heals_before_rerunning(self):
        tid = self._broken("heal-b")
        tdir = Path(tstate.topic_dir(tid))
        gap_repair._archive(tdir, "problem", "20261128T000000Z")
        v = acceptance.check_topic(tid, dry_run=True)["verdict"]
        res = gap_repair.auto_repair(tid, runner=self._mock_runner(tid), force=True, verdict=v)
        self.assertTrue(res["acted"], res)
        self.assertIn("自愈", (tdir / "topic-card.md").read_text(encoding="utf-8"))
        assemble.assemble_report(tid)
        self.assertTrue(acceptance.check_topic(tid, count_failures=False)["verdict"]["passed"])


class TestOverviewEfficiency(_FixtureBase):
    """总览的「近 7 天产出效率」：读计量账本的窗口内记录，统计新候选与首检即过。"""

    def test_efficiency_reads_ledger_window_only(self):
        import datetime as _dt
        from topic_pipeline import overview
        ledger = Path(self._tmp.name) / "step-usage-2026-11.jsonl"
        now = _dt.datetime.now(_dt.timezone.utc)

        def row(ts, kind, name, sec, ok=True, note=""):
            return json.dumps({"ts": ts.strftime("%Y-%m-%dT%H:%M:%SZ"), "kind": kind, "name": name,
                               "elapsed_s": sec, "success": ok, "note": note})

        ledger.write_text("\n".join([
            row(now - _dt.timedelta(hours=1), "hermes_agent", "researcher", 600),
            row(now - _dt.timedelta(hours=2), "hermes_agent", "analyst", 780),
            row(now - _dt.timedelta(hours=3), "hermes_agent", "analyst", 60, ok=False),
            row(now - _dt.timedelta(hours=4), "llm_router", "glm", 12),
            row(now - _dt.timedelta(hours=5), "hermes_agent", "writer", 480, note="深研 scheme"),
            row(now - _dt.timedelta(hours=6), "hermes_agent", "analyst", 300, note="修复 problem"),
            row(now - _dt.timedelta(hours=7), "hermes_agent", "researcher", 900, note="完善 background"),
            row(now - _dt.timedelta(days=9), "hermes_agent", "writer", 9999, note="深研 scheme"),   # 窗口外
            "not json",
        ]) + "\n", encoding="utf-8")
        eff = overview.efficiency(ledger_files=[ledger, Path("/nope/lc-missing.jsonl")])
        self.assertEqual((eff["agent_calls"], eff["agent_fail"]), (6, 1))
        self.assertAlmostEqual(eff["agent_minutes"], (600 + 780 + 60 + 480 + 300 + 900) / 60)
        self.assertEqual(eff["steps"]["analyst"], {"n": 3, "min": 19.0, "fail": 1}, "按角色：总数（含带标记的）")
        self.assertEqual(eff["steps"]["researcher"], {"n": 2, "min": 25.0, "fail": 0})
        self.assertEqual(eff["steps"]["writer"], {"n": 1, "min": 8.0, "fail": 0}, "窗口外的不计")
        self.assertEqual(eff["tagged"], {"深研": {"scheme": {"n": 1, "min": 8.0}}, "修复": {"problem": {"n": 1, "min": 5.0}},
                                         "完善": {"background": {"n": 1, "min": 15.0}}},
                         "带用途标记的按「深研 / 修复 / 完善 + 步骤」分组")
        self.assertEqual(eff["untagged"], {"n": 3, "min": 24.0}, "没标记的单列，不冒充日常深研")
        self.assertEqual(eff["llm_calls"], 1)
        self.assertAlmostEqual(eff["llm_minutes"], 0.2)

    def test_render_lists_refine_time_apart_from_repair(self):
        """完善（--refine）的模型时间单列，不混进「修复」（v8.0.188：2026-11-28 完善 16 个旧课题的约 7 小时被记成了修复）。"""
        from topic_pipeline import overview
        fake = {"days": 7, "since": "2000-01-01T00:00:00Z", "steps": {}, "untagged": {"n": 0, "min": 0.0},
                "tagged": {"完善": {"scheme": {"n": 2, "min": 20.0}}, "修复": {"scheme": {"n": 1, "min": 10.0}}},
                "agent_minutes": 30.0, "agent_fail": 0, "llm_calls": 0, "llm_minutes": 0.0, "new_candidates": 0}
        with mock.patch.object(overview, "efficiency", return_value=dict(fake)):
            text = overview.render(overview.collect())
        self.assertIn("修复：10 分钟（方案分解 1 次 10 分）；完善：20 分钟（方案分解 2 次 20 分）", text)

    def test_render_reports_new_candidates_and_first_pass(self):
        from topic_pipeline import overview
        tid = self._register(title="本周新候选", problem="本周新候选：能否用太赫兹脉冲切换手性畴", slug="eff-new")["topic_id"]
        with tstate.state_lock():
            d = tstate.load_state()
            tstate.upsert_topic(d, tid, {"source": "daily-discovery"})
            tstate.save_state(d)
        _legacy_dive(tid, runner=self._mock_runner(tid))
        assemble.assemble_report(tid)
        acceptance.check_topic(tid, count_failures=False)
        self._arb_pass(tid)                       # v8.0.208：达标 = 机械全过 + 出口仲裁 pass
        # 问题发现的统计取自审计记录（collect 会读 _audit/discovery-<日期>.json），所以放一份真实的
        import datetime as _dt
        audit = self.root / "_audit"
        audit.mkdir(parents=True, exist_ok=True)
        (audit / f"discovery-{_dt.datetime.now(_dt.timezone.utc).strftime('%Y-%m-%d')}.json").write_text(json.dumps({
            "proposed": 4, "registered": [{"title": "a"}, {"title": "b"}, {"title": "c"}],
            "rejected": [{"title": "x"}], "deferred": []}), encoding="utf-8")
        fake = {"days": 7, "since": "2000-01-01T00:00:00Z", "steps": {"researcher": {"n": 3, "min": 30.0, "fail": 0}},
                "tagged": {"深研": {"background": {"n": 3, "min": 30.0}}}, "untagged": {"n": 0, "min": 0.0},
                "agent_minutes": 30.0, "agent_fail": 0, "llm_calls": 4, "llm_minutes": 2.0, "new_candidates": 1}
        with mock.patch.object(overview, "efficiency", return_value=dict(fake)):
            text = overview.render(overview.collect())
        self.assertIn("**新候选**注册 1 个 → 其中已达标 1 个（首检即过 1 个，自动修复后达标 0 个）", text)
        self.assertIn("提议 4 个 → 注册 3 个（通过率 75%）", text)
        self.assertIn("深研：30 分钟（背景调研 3 次 30 分）", text)
        self.assertIn("直接 LLM 调用 4 次 2 分钟", text)
        with mock.patch.object(overview, "efficiency", return_value=dict(
                fake, tagged={"深研": {"scheme": {"n": 2, "min": 16.0}}, "修复": {"problem": {"n": 1, "min": 5.0}}},
                untagged={"n": 213, "min": 319.0})):
            text3 = overview.render(overview.collect())
        self.assertIn("深研：16 分钟（方案分解 2 次 16 分）；修复：5 分钟（问题定位 1 次 5 分）", text3)
        self.assertIn("未标记用途的 agent 调用 213 次 319 分", text3)
        # 再登记两个仍在候选队列的新候选（只有状态记录、没有目录）→ 3 个新候选里 1 个达标，其余 2 个在途
        with tstate.state_lock():
            d = tstate.load_state()
            for i in range(2):
                tstate.upsert_topic(d, f"general-queued-{i}-20261128",
                                    {"title": f"排队候选 {i}", "stage": "questions", "source": "daily-discovery",
                                     "problem": f"排队候选 {i}：能否用飞秒脉冲探测莫尔超晶格的能带重构", "related": []})
            tstate.save_state(d)
        with mock.patch.object(overview, "efficiency", return_value=dict(fake)):
            text2 = overview.render(overview.collect())
        self.assertIn("**新候选**注册 3 个 → 其中已达标 1 个", text2)
        self.assertIn("其余 2 个在队列 / 深研中 / 不达标", text2)


BIB_REF = """@article{Good2026,
  title = {Room-temperature non-volatile optical manipulation of polar order in a charge density wave},
  author = {Liu, Q.},
  year = {2026},
  eprint = {2310.10293},
  journal = {Nature Communications},
  source = {knowledge/wiki/papers/x.md}
}
@article{WrongId2018,
  title = {Attosecond time-resolved photoelectron holography},
  author = {Porat, G.},
  year = {2018},
  eprint = {1808.04690},
  source = {检索池}
}
@article{Paraphrased2015,
  title = {Attosecond photoemission from surfaces},
  author = {Locher, R.},
  year = {2015},
  doi = {10.1364/optica.2.000405},
  source = {检索池}
}
@misc{NoIdentifier,
  title = {Some note without any identifier},
  year = {2024},
  source = {检索池}
}
"""


class TestRefcheck(_FixtureBase):
    """参考文献核实：标识符是否存在、标题是否对得上；只写报告与缓存，不改 bib；不打网络。"""

    @staticmethod
    def _fetchers():
        calls = []

        def fa(ax):
            calls.append(("arxiv", ax))
            return {"2310.10293": ("ok", "Room-temperature non-volatile optical manipulation of polar order in a charge density wave"),
                    "1808.04690": ("ok", "Algorithms and image formation in orbital tomography")}.get(ax, ("not_found", ""))

        def fc(doi):
            calls.append(("doi", doi))
            return ("ok", "Energy-dependent photoemission delays from noble metal surfaces by attosecond interferometry")

        return fa, fc, calls

    def test_statuses_report_cache_and_pacing(self):
        from topic_pipeline import refcheck
        tid = self._register()["topic_id"]
        tdir = Path(tstate.topic_dir(tid))
        (tdir / "04_references").mkdir(parents=True, exist_ok=True)
        (tdir / "04_references" / "references.bib").write_text(BIB_REF, encoding="utf-8")
        bib_before = BIB_REF
        fa, fc, calls = self._fetchers()
        sleeps = []
        cache = Path(self._tmp.name) / "refcheck-cache.json"
        res = refcheck.check_topic(tid, cache_file=cache, fetchers=(fa, fc), sleep=sleeps.append)
        self.assertTrue(res["success"], res)
        report = json.loads((tdir / refcheck.REPORT_REL).read_text(encoding="utf-8"))
        st = {r["key"]: r["status"] for r in report["entries"]}
        self.assertEqual(st, {"Good2026": refcheck.ST_OK, "WrongId2018": refcheck.ST_MISMATCH,
                              "Paraphrased2015": refcheck.ST_MISMATCH, "NoIdentifier": refcheck.ST_NO_ID})
        self.assertEqual([m["key"] for m in res["mismatches"]], ["WrongId2018", "Paraphrased2015"])
        self.assertIn("Algorithms and image formation", res["mismatches"][0]["official_title"])
        self.assertEqual(res["queried"], 3)
        self.assertEqual(sleeps, [refcheck.QUERY_INTERVAL_S] * 2, "相邻两次查询之间等待")
        self.assertEqual((tdir / "04_references" / "references.bib").read_text(encoding="utf-8"), bib_before, "只查不改")
        line = refcheck.summary_line(res["summary"])
        self.assertIn("一致 1/3", line)
        self.assertIn("不一致 2", line)
        fa2, fc2, calls2 = self._fetchers()
        res2 = refcheck.check_topic(tid, cache_file=cache, fetchers=(fa2, fc2), sleep=sleeps.append)
        self.assertEqual((res2["queried"], calls2), (0, []), "第二次全部命中缓存")
        self.assertEqual(res2["summary"][refcheck.ST_MISMATCH], 2)

    def test_dry_run_writes_nothing_budget_and_lookup_failures(self):
        from topic_pipeline import refcheck
        tid = self._register()["topic_id"]
        tdir = Path(tstate.topic_dir(tid))
        (tdir / "04_references").mkdir(parents=True, exist_ok=True)
        (tdir / "04_references" / "references.bib").write_text(BIB_REF, encoding="utf-8")
        fa, fc, _ = self._fetchers()
        cache = Path(self._tmp.name) / "dry.json"
        res = refcheck.check_topic(tid, dry_run=True, cache_file=cache, fetchers=(fa, fc), sleep=lambda s: None)
        self.assertEqual(res["summary"][refcheck.ST_OK], 1)
        self.assertFalse(cache.exists(), "dry-run 不写缓存")
        self.assertFalse((tdir / refcheck.REPORT_REL).exists(), "dry-run 不写报告")

        fa, fc, calls = self._fetchers()
        res0 = refcheck.check_topic(tid, cache_file=Path(self._tmp.name) / "b.json", budget_s=0,
                                    fetchers=(fa, fc), sleep=lambda s: None)
        self.assertEqual((res0["queried"], calls), (0, []), "到时间预算即停，不发请求")
        self.assertEqual(res0["summary"][refcheck.ST_SKIPPED], 3)

        res3 = refcheck.check_topic(tid, cache_file=Path(self._tmp.name) / "c.json",
                                    fetchers=(lambda ax: ("not_found", ""), lambda doi: ("error", "")), sleep=lambda s: None)
        s = res3["summary"]
        self.assertEqual((s[refcheck.ST_NOT_FOUND], s[refcheck.ST_ERROR]), (2, 1))
        self.assertIn("查无 2", refcheck.summary_line(s))
        self.assertIn("部分未核实", refcheck.summary_line(s))

    def test_cli_refcheck_single_all_and_overview_column(self):
        """达标的包：文献库与报告一致（保留被引用的两个键，并带上标识符），再加一条错引用。"""
        import contextlib
        import io
        from topic_pipeline import cli, overview, refcheck
        tid = self._register()["topic_id"]
        _legacy_dive(tid, runner=self._mock_runner(tid))
        assemble.assemble_report(tid)
        self.assertTrue(acceptance.check_topic(tid, count_failures=False)["verdict"]["passed"])
        tdir = Path(tstate.topic_dir(tid))
        (tdir / "04_references" / "references.bib").write_text(
            "@article{refA2026,\n  title = {Demo A}, year = {2026}, eprint = {2310.10293},\n  source = {knowledge/wiki/papers/x.md}\n}\n"
            "@article{refB2026,\n  title = {Demo B}, year = {2026}, doi = {10.1364/optica.2.000405},\n  source = {raw/papers/demo-b.md}\n}\n"
            "@article{refC2026,\n  title = {Demo C}, year = {2026}, doi = {10.1364/demo.2.000406},\n  source = {raw/papers/demo-c.md}\n}\n"
            "@article{WrongId2018,\n  title = {Attosecond time-resolved photoelectron holography}, year = {2018}, eprint = {1808.04690},\n  source = {检索池}\n}\n",
            encoding="utf-8")
        self.assertTrue(acceptance.check_topic(tid, dry_run=True)["verdict"]["passed"], "换文献库后仍然达标")
        fa = lambda ax: ("ok", {"2310.10293": "Demo A"}.get(ax, "Algorithms and image formation in orbital tomography"))   # noqa: E731
        fc = lambda doi: ("ok", "Energy-dependent photoemission delays from noble metal surfaces by attosecond interferometry")   # noqa: E731
        patches = (mock.patch.object(refcheck, "fetch_arxiv_title", fa), mock.patch.object(refcheck, "fetch_crossref_title", fc),
                   mock.patch.object(refcheck.time, "sleep", lambda s: None),
                   mock.patch.object(refcheck, "cache_path", return_value=Path(self._tmp.name) / "cache.json"))
        buf = io.StringIO()
        with patches[0], patches[1], patches[2], patches[3], contextlib.redirect_stdout(buf):
            rc = cli.main(["--refcheck", tid, "--dry-run"])
        self.assertEqual(rc, 0, buf.getvalue())
        self.assertIn("文献核实：一致 1/4", buf.getvalue())
        self.assertIn("不一致 3", buf.getvalue())
        self.assertIn("WrongId2018", buf.getvalue(), "不一致的条目要列出来")
        self.assertFalse((tdir / refcheck.REPORT_REL).exists())
        buf = io.StringIO()
        with patches[0], patches[1], patches[2], patches[3], contextlib.redirect_stdout(buf):
            rc = cli.main(["--refcheck", "all"])
        self.assertEqual(rc, 0, buf.getvalue())
        self.assertTrue((tdir / refcheck.REPORT_REL).exists(), "all 覆盖全部已产出的启动包")
        self._arb_pass(tid)                       # v8.0.208：达标 = 机械全过 + 出口仲裁 pass
        text = overview.render(overview.collect())
        self.assertIn("一致 1/4（不一致 3）", text, "总览的达标表带文献核实")

    def test_plan_fixes_title_search_first_then_author_year(self):
        """判定顺序：先按标题检索（同题且标识符不同 → 改标识符），再看作者年份（吻合 → 用官方标题），其余留给人。"""
        from topic_pipeline import refcheck
        rows = [{"key": "WrongId2018", "status": refcheck.ST_MISMATCH, "id": "arxiv:1808.04690"},
                {"key": "Paraphrased2015", "status": refcheck.ST_MISMATCH, "id": "doi:10.1364/optica.2.000405"},
                {"key": "Good2026", "status": refcheck.ST_OK, "id": "arxiv:2310.10293"},
                {"key": "NoIdentifier", "status": refcheck.ST_NO_ID, "id": ""}]
        entries = refcheck.citations._bib_entries(BIB_REF)
        hits = {"arxiv:1808.04690": [{"id": "1901.00001v2", "title": "Attosecond time-resolved photoelectron holography",
                                      "authors": ["porat", "lewenstein"], "year": "2018"}],
                "doi:10.1364/optica.2.000405": []}
        meta = {"doi:10.1364/optica.2.000405": {"title": "Energy-dependent photoemission delays from noble metal surfaces",
                                                "authors": ["locher", "keller"], "year": "2015"}}
        plan = refcheck.plan_fixes(rows, entries, meta=meta, hits=hits)
        self.assertEqual([(f["key"], f["kind"]) for f in plan],
                         [("WrongId2018", "id"), ("Paraphrased2015", "title")])
        self.assertEqual(plan[0]["new_id"], "arxiv:1901.00001v2")
        # 作者年份不吻合、也检索不到同题文献 → 留给人
        meta2 = {"doi:10.1364/optica.2.000405": {"title": "Other", "authors": ["someoneelse"], "year": "1999"}}
        plan2 = refcheck.plan_fixes(rows, entries, meta=meta2, hits=hits)
        self.assertEqual([(f["key"], f["kind"]) for f in plan2],
                         [("WrongId2018", "id"), ("Paraphrased2015", "unresolved")])
        # 同作者同年、但 bib 标题与官方标题的实义词不重叠：标识符指向的是另一篇论文，不自动改标题
        # （2026-11-28 实测 ati 包的 Vampa2015：标题对、arXiv 号是同作者同年的另一篇）
        meta3 = {"arxiv:1808.04690": {"title": "Ultrafast control of strong-field electron dynamics in solids",
                                      "authors": ["porat"], "year": "2018"}}
        plan3 = refcheck.plan_fixes([rows[0]], entries, meta=meta3, hits={"arxiv:1808.04690": []})
        self.assertEqual([(f["key"], f["kind"]) for f in plan3], [("WrongId2018", "unresolved")])
        self.assertIn("另一篇", plan3[0]["note"])
        # 标题只差一个停用词也算同题（按标题检索修正标识符）
        near = [{"id": "1902.00002", "title": "Attosecond time-resolved photoelectron holography",
                 "authors": ["porat"], "year": "2018"}]
        plan4 = refcheck.plan_fixes([rows[0]], entries, meta=meta3, hits={"arxiv:1808.04690": near})
        self.assertEqual([(f["key"], f["kind"]) for f in plan4], [("WrongId2018", "id")])

    def test_fix_topic_rewrites_with_backup_and_rechecks(self):
        import contextlib
        import io
        from topic_pipeline import cli, refcheck
        tid = self._register()["topic_id"]
        tdir = Path(tstate.topic_dir(tid))
        (tdir / "04_references").mkdir(parents=True, exist_ok=True)
        bib = tdir / "04_references" / "references.bib"
        bib.write_text(BIB_REF, encoding="utf-8")
        cache = Path(self._tmp.name) / "cache.json"
        titles = {"2310.10293": "Room-temperature non-volatile optical manipulation of polar order in a charge density wave",
                  "1901.00001v2": "Attosecond time-resolved photoelectron holography"}
        fa = lambda ax: ("ok", titles.get(ax, "Algorithms and image formation in orbital tomography"))   # noqa: E731
        fc = lambda doi: ("ok", "Energy-dependent photoemission delays from noble metal surfaces by attosecond interferometry")   # noqa: E731
        with mock.patch.object(refcheck, "fetch_arxiv_title", fa), mock.patch.object(refcheck, "fetch_crossref_title", fc), \
                mock.patch.object(refcheck.time, "sleep", lambda s: None), \
                mock.patch.object(refcheck, "cache_path", return_value=cache):
            res = refcheck.check_topic(tid)
            self.assertEqual(len(res["mismatches"]), 2, res)
            hits = {"arxiv:1808.04690": [{"id": "1901.00001v2", "title": "Attosecond time-resolved photoelectron holography",
                                          "authors": ["porat", "lewenstein"], "year": "2018"}]}
            meta = {"doi:10.1364/optica.2.000405": {"title": "Energy-dependent photoemission delays from noble metal surfaces by attosecond interferometry",
                                                    "authors": ["locher", "keller"], "year": "2015"}}
            no_hits = {"arxiv": lambda t: [], "doi": lambda t: []}        # 检索成功、没有同题文献
            # dry-run：给出计划但不改
            plan = refcheck.fix_topic(tid, dry_run=True, hits=hits, meta=meta, sleep=lambda s: None, searchers=no_hits)
            self.assertTrue(plan["dry_run"])
            self.assertEqual(sorted(f["kind"] for f in plan["plan"]), ["id", "title", "unresolved"],
                             "没有标识符的条目按标题检索不到同题文献 → 须人工核对（v8.0.179）")
            self.assertEqual(bib.read_text(encoding="utf-8"), BIB_REF)
            self.assertFalse((tdir / "_attempts").exists())
            # 真修：标识符与标题各改一处，原稿留底，报告更新
            fx = refcheck.fix_topic(tid, hits=hits, meta=meta, sleep=lambda s: None, searchers=no_hits)
            self.assertEqual([f["kind"] for f in fx["changed"]], ["id", "title"], fx)
            self.assertEqual([(f["kind"], f["key"]) for f in fx["unresolved"]], [("unresolved", "NoIdentifier")])
            new_bib = bib.read_text(encoding="utf-8")
            self.assertIn("eprint = {1901.00001v2}", new_bib)
            self.assertIn("title = {Energy-dependent photoemission delays from noble metal surfaces by attosecond interferometry}", new_bib)
            self.assertNotIn("1808.04690", new_bib)
            backups = list((tdir / "_attempts").glob("*/04_references/references.bib"))
            self.assertEqual(len(backups), 1)
            self.assertEqual(backups[0].read_text(encoding="utf-8"), BIB_REF, "原稿留底")
            self.assertEqual(fx["summary"][refcheck.ST_MISMATCH], 0, "修正后复检无不一致")
            report = json.loads((tdir / refcheck.REPORT_REL).read_text(encoding="utf-8"))
            self.assertEqual(len(report["fixes"]["changed"]), 2)
            # 再跑一次：没有不一致，什么都不做
            again = refcheck.fix_topic(tid, hits=hits, meta=meta, sleep=lambda s: None, searchers=no_hits)
            self.assertEqual((again["changed"], again["plan"], again["queried"]), ([], [], 0),
                             "上次确认补不下的条目在有效期内不再查")
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                rc = cli.main(["--refcheck", tid, "--fix"])
            self.assertEqual(rc, 0, buf.getvalue())
            self.assertIn("一致 3/4", buf.getvalue())          # 4 条里 1 条没有标识符

    def test_title_less_entries_get_official_title_with_cross_check(self):
        """v7 批量回填的条目普遍没有 title 字段（标题没能从编号行解析出来，原文留在 note 里）：
        标为「缺标题」，按标识符补官方标题，并与 note 里的原文交叉核对；对不上的留给人。"""
        from topic_pipeline import refcheck
        tid = self._register()["topic_id"]
        tdir = Path(tstate.topic_dir(tid))
        (tdir / "04_references").mkdir(parents=True, exist_ok=True)
        bib = tdir / "04_references" / "references.bib"
        original = (
            "@article{Smejkal2022ref1,\n  author = {Šmejkal et al.},\n  year = {2022},\n  doi = {10.1103/PhysRevX.12.040501},\n"
            "  note = {needs_review: 编号行原文: Šmejkal L, Sinova J, Jungwirth T. Emerging research landscape of altermagnetism. Phys Rev X, 2022, 12: 040501.},\n"
            "  source: references-source.md [1]\n}\n\n"
            "@article{Doe2020ref2,\n  author = {Doe et al.},\n  year = {2020},\n  doi = {10.1000/xyz},\n"
            "  note = {编号行原文: Doe J. A completely different paper. 2020.},\n  source: references-source.md [2]\n}\n")
        bib.write_text(original, encoding="utf-8")
        fc = lambda doi: ("ok", "Emerging <i>Research</i> Landscape of Altermagnetism") if "physrevx" in doi else ("ok", "Some Unrelated Official Title")   # noqa: E731（DOI 传入时已小写）
        with mock.patch.object(refcheck, "fetch_crossref_title", fc), \
                mock.patch.object(refcheck, "fetch_arxiv_title", lambda ax: ("ok", "x")), \
                mock.patch.object(refcheck.time, "sleep", lambda s: None), \
                mock.patch.object(refcheck, "cache_path", return_value=Path(self._tmp.name) / "cache.json"):
            res = refcheck.check_topic(tid)
            st = {r["key"]: r["status"] for r in json.loads((tdir / refcheck.REPORT_REL).read_text(encoding="utf-8"))["entries"]}
            self.assertEqual(st, {"Smejkal2022ref1": refcheck.ST_NO_TITLE, "Doe2020ref2": refcheck.ST_NO_TITLE})
            self.assertEqual(res["mismatches"], [], "缺标题不算不一致")
            self.assertIn("缺标题 2", refcheck.summary_line(res["summary"]))
            fx = refcheck.fix_topic(tid, sleep=lambda s: None)
            self.assertEqual([f["kind"] for f in fx["plan"]], ["add_title", "unresolved"], fx)
            text = bib.read_text(encoding="utf-8")
            self.assertIn("  title = {Emerging Research Landscape of Altermagnetism},", text, "补的是清理过的官方标题（去标签）")
            self.assertNotIn("title = {Some Unrelated", text, "note 原文对不上的不补")
            self.assertIn("Doe J. A completely different paper.", text, "原 note 不动")
            self.assertEqual(list((tdir / "_attempts").glob("*/04_references/references.bib"))[0].read_text(encoding="utf-8"), original)
            self.assertEqual((fx["summary"][refcheck.ST_OK], fx["summary"][refcheck.ST_NO_TITLE]), (1, 1), "补上标题后复检转为一致")
            entries = dict(refcheck.citations._bib_entries(text))
            self.assertEqual(refcheck.citations._entry_field(entries["Smejkal2022ref1"], "title"), "Emerging Research Landscape of Altermagnetism")

    def test_topic_id_written_as_reference_is_unwrapped_by_zero_llm_chain(self):
        """B2 对照既有课题时把课题 ID 写成 `[ref:<课题 ID>]`——不是文献引用，不该被 A4 判成悬空键
        （2026-11-28 实测 keldysh）。零 LLM 修复链把它还原成纯课题 ID。"""
        from topic_pipeline import repair as rp
        other = self._register(title="被对照的既有课题", problem="被对照课题：能否用圆偏振太赫兹读出反铁磁畴", slug="cmp-other")["topic_id"]
        tid = self._register()["topic_id"]
        _legacy_dive(tid, runner=self._mock_runner(tid))
        tdir = Path(tstate.topic_dir(tid))
        prob = tdir / "02_problem" / "problem.md"
        prob.write_text(prob.read_text(encoding="utf-8") + f"\n与本库课题对照 [ref:{other}]，另见不存在的键 [ref:GhostKey2020]。\n", encoding="utf-8")
        assemble.assemble_report(tid)
        v = acceptance.check_topic(tid, dry_run=True)["verdict"]
        a4 = next(r for r in v["results"] if r["code"] == "A4")
        self.assertEqual(sorted(a4["evidence"]["dangling_recoverable"]), sorted([other, "GhostKey2020"]))
        changed = citations.unwrap_topic_id_refs(tdir)
        self.assertEqual(changed, ["02_problem/problem.md"])       # 报告由修复链的 R4 重新组装，不在这里改
        text = prob.read_text(encoding="utf-8")
        self.assertIn(f"与本库课题对照 {other}，", text)
        self.assertIn("[ref:GhostKey2020]", text, "不是课题 ID 的键原样保留，如实报悬空")
        # 修复链里也带这一步
        self.assertTrue(any(st.get("step") == "R1.5_unwrap_topic_id_refs" for st in rp.repair_topic(tdir, do_reassemble=False)["steps"]))

    def test_criterion_ids_and_symbols_written_as_reference_are_unwrapped(self):
        """writer 把判据编号与符号包成引用标记（`[ref:K6]`、`[ref:U]`）——不是文献，A4 却判悬空引用。
        数字序号归一链修不了这种写法，零 LLM 链要专门还原（2026-12-05 实测 attosecond-light-field）。"""
        from topic_pipeline import repair as rp
        tid = self._register()["topic_id"]
        _legacy_dive(tid, runner=self._mock_runner(tid))
        tdir = Path(tstate.topic_dir(tid))
        sch = tdir / "03_scheme" / "scheme.md"
        sch.write_text(
            "## 判据口径表\n\n| K6 | 判据六 | ≤10% | [V] |\n\n## S1 步骤\n\n"
            "耦合强度为 [ref:U]，判据见 [ref:K6]，文献 [ref:refA2026]，编号 [ref:26]。\n",
            encoding="utf-8")
        changed = citations.unwrap_nonref_markers(tdir)
        self.assertIn("03_scheme/scheme.md", changed)
        text = sch.read_text(encoding="utf-8")
        self.assertIn("耦合强度为 U，", text, "单字母是符号，还原成裸文本")
        self.assertIn("判据见 K6，", text, "口径表里定义过的编号，还原成裸文本")
        self.assertIn("[ref:refA2026]", text, "真引用不动")
        self.assertIn("[ref:26]", text, "数字序号归 R1 处理，不在这里动")
        self.assertTrue(any(st.get("step") == "R1.6_unwrap_nonref_markers" for st in rp.repair_topic(tdir, do_reassemble=False)["steps"]))

    def test_orphan_closing_brackets_are_removed_by_zero_llm_chain(self):
        """LLM 写坏括号留下的残片（`[[A]]谐波产生]]生：……]]`）由零 LLM 修复链删掉孤立的 `]]`
        （2026-11-28 实测 keldysh：B2 引用课题标题时写坏，报告节选边界一移就被 G2 判成坏链接）。"""
        from topic_pipeline import wikilinks
        clean, n = wikilinks.fix_malformed_links("（[[固体高次谐波]]谐波产生]]生：带内/带间/反常电流机制分解与多尺度全光学探测]]\n- x")
        self.assertEqual(n, 2)
        self.assertEqual(clean, "（[[固体高次谐波]]谐波产生生：带内/带间/反常电流机制分解与多尺度全光学探测\n- x")
        self.assertEqual(acceptance.malformed_wikilinks(clean), [])
        same, n0 = wikilinks.fix_malformed_links("正常 [[A]] 与 [[B|别名]] 相邻 [[C]][[D]] 不动")
        self.assertEqual((same, n0), ("正常 [[A]] 与 [[B|别名]] 相邻 [[C]][[D]] 不动", 0))
        unclosed, n1 = wikilinks.fix_malformed_links("没闭合的 [[A 不是它的错：不猜边界")
        self.assertEqual((unclosed, n1), ("没闭合的 [[A 不是它的错：不猜边界", 0))
        tid = self._register()["topic_id"]
        _legacy_dive(tid, runner=self._mock_runner(tid))
        tdir = Path(tstate.topic_dir(tid))
        prob = tdir / "02_problem" / "problem.md"
        prob.write_text(prob.read_text(encoding="utf-8") + "\n残片 [[知识页0]]谐波产生]]生：……探测]]\n", encoding="utf-8")
        self.assertEqual(wikilinks.fix_malformed_links_from_files(tdir), ["02_problem/problem.md"])
        self.assertEqual(acceptance.malformed_wikilinks(prob.read_text(encoding="utf-8")), [])

    def test_title_fill_accepts_identifier_or_author_evidence_in_note(self):
        """v7 批量回填的条目，备注原文里常常**没有标题**、只有作者和 DOI / arXiv 号（tmd-bic 包 25 条皆如此）。
        凭据三选一：原文里写着这个标识符 / 原文里找得到官方标题 / 原文第一作者与年份同官方元数据吻合。"""
        from topic_pipeline import refcheck
        entries = refcheck.citations._bib_entries(
            "@article{Zograf2024ref5,\n  author = {Zograf et al.},\n  year = {2024},\n  doi = {10.1038/s41566-024-01444-9},\n"
            "  note = {编号行原文: G. Zograf, A. Yu. Polyakov, et al., Nat. Photonics 18, 751 (2024), doi:10.1038/s41566-024-01444-9.},\n"
            "  source: references-source.md [5]\n}\n\n"
            "@article{Tang2025ref12,\n  author = {Tang et al.},\n  year = {2025},\n  eprint = {2503.20161},\n"
            "  note = {编号行原文: Y. Tang, H. Qin, et al., arXiv:2503.20161 (2025).},\n  source: references-source.md [12]\n}\n\n"
            "@article{AuthorOnly2020ref7,\n  author = {Locher et al.},\n  year = {2015},\n  doi = {10.1364/optica.2.000405},\n"
            "  note = {编号行原文: R. Locher, L. Gallmann, et al.},\n  source: references-source.md [7]\n}\n")
        rows = [{"key": "Zograf2024ref5", "status": refcheck.ST_NO_TITLE, "id": "doi:10.1038/s41566-024-01444-9",
                 "title": "", "official_title": "Combining ultrahigh index with exceptional nonlinearity"},
                {"key": "Tang2025ref12", "status": refcheck.ST_NO_TITLE, "id": "arxiv:2503.20161",
                 "title": "", "official_title": "Giant Second Harmonic Generation from 3R-MoS2 Metasurfaces"},
                {"key": "AuthorOnly2020ref7", "status": refcheck.ST_NO_TITLE, "id": "doi:10.1364/optica.2.000405",
                 "title": "", "official_title": "Energy-dependent photoemission delays from noble metal surfaces"}]
        plan = refcheck.plan_fixes(rows, entries)
        kinds = [(f["key"], f["kind"]) for f in plan]
        self.assertEqual(kinds, [("Zograf2024ref5", "add_title"), ("Tang2025ref12", "add_title"),
                                 ("AuthorOnly2020ref7", "unresolved")], plan)
        self.assertIn("写着这个标识符", plan[0]["note"])
        meta = {"doi:10.1364/optica.2.000405": {"title": "Energy-dependent photoemission delays", "authors": ["locher", "gallmann"], "year": "2015"}}
        plan2 = refcheck.plan_fixes(rows, entries, meta=meta)
        self.assertEqual([f["kind"] for f in plan2], ["add_title", "add_title", "add_title"], "第一作者、年份吻合也可作凭据")
        self.assertIn("第一作者", plan2[2]["note"])
        wrong = {"doi:10.1364/optica.2.000405": {"title": "Energy-dependent photoemission delays", "authors": ["someoneelse"], "year": "2015"}}
        self.assertEqual(refcheck.plan_fixes(rows, entries, meta=wrong)[2]["kind"], "unresolved", "作者对不上不补")

    def test_dirty_identifier_cleaned_and_missing_identifier_added(self):
        """v8.0.179：doi 字段里混进了中文批注 → 取出标识符、经官方元数据确认后改回；
        没有标识符的条目从备注里写着的号 / 按标题检索到的唯一同题文献补上；对不上的留给人。"""
        import contextlib
        import io
        from topic_pipeline import cli, refcheck
        tid = self._register()["topic_id"]
        tdir = Path(tstate.topic_dir(tid))
        (tdir / "04_references").mkdir(parents=True, exist_ok=True)
        bib = tdir / "04_references" / "references.bib"
        bib.write_text(
            # ① 写坏的 doi，没有别的标识符：此前直接判「查无此号」；标题粘着期刊缩写
            "@article{Dirty2026,\n  title = {Nonlinear circular dichroism reveals the local Berry curvature. *Nat},\n"
            "  author = {Tornow et al.},\n  year = {2026},\n"
            "  doi = {10.1038/s41566-026-02025-8（单层},\n  source = {检索池}\n}\n"
            # ② 写坏的 doi + 没有标题：改回标识符，并补官方标题（同一条目连改两处）
            "@article{DirtyNoTitle2015,\n  author = {Cireasa et al.},\n  year = {2015},\n"
            "  doi = {10.1038/nphys3369（该文为高次谐波对映体甄别方法的首篇实验工作},\n"
            "  note = {编号行原文: R. Cireasa, A. E. Boguslavskiy, B. Pons, et al., Probing molecular chirality on a "
            "sub-femtosecond timescale, Nat. Phys. 11, 654–658 (2015). DOI: 10.1038/nphys3369.},\n"
            "  source = {检索池}\n}\n"
            # ③ 没有标识符，号写在备注里（知识库论文页名的写法）
            "@article{FromNote2023,\n  title = {Evaluating the accuracy of attosecond streaking time-delay measurements},\n"
            "  author = {Kasmi and others},\n  year = {2023},\n"
            "  note = {待核验：既有检索池著录为 Kasmi et al. 2023；知识库对应页 wiki/papers/2023-2312_14174-evaluating-the-accuracy.md},\n"
            "  source = {检索池}\n}\n"
            # ④ 没有标识符、备注里也没有号：按标题检索；arXiv 预印本与期刊版同时命中，有 DOI 的优先
            "@article{FromSearch2024,\n  title = {Two-dimensional Keldysh theory for non-resonant strong-field ionization of monolayer 2D materials},\n"
            "  author = {Her, Tsing-Hua},\n  year = {2024},\n  source = {检索池}\n}\n"
            # ⑤ 备注里的号指向另一篇（标题对不上）：不补
            "@article{NoteMismatch2020,\n  title = {Light-induced anomalous Hall effect in graphene},\n  author = {McIver, J. W.},\n  year = {2020},\n"
            "  note = {DOI 10.1038/x-other-paper},\n  source = {检索池}\n}\n"
            # ⑥ 标题检索无同题：留给人
            "@article{SearchMiss2024,\n  title = {Some note without any identifier},\n  year = {2024},\n  source = {检索池}\n}\n",
            encoding="utf-8")
        titles = {"2312.14174": "Evaluating the accuracy of attosecond streaking time-delay measurements",
                  "2408.02569": "Two-dimensional Keldysh theory for non-resonant strong-field ionization of monolayer 2D materials",
                  "10.1038/s41566-026-02025-8": "Nonlinear circular dichroism reveals the local Berry curvature",
                  "10.1038/nphys3369": "Probing molecular chirality on a sub-femtosecond timescale",
                  "10.1021/acs.nanolett.4c00001": "Two-dimensional Keldysh theory for non-resonant strong-field ionization of monolayer 2D materials",
                  "10.1038/x-other-paper": "Somebody else's paper"}
        authors = {"2312.14174": ["kasmi"], "2408.02569": ["her"], "10.1038/s41566-026-02025-8": ["tornow"],
                   "10.1038/nphys3369": ["cireasa"], "10.1021/acs.nanolett.4c00001": ["her"], "10.1038/x-other-paper": ["other"]}
        meta_of = lambda ident: {"title": titles[ident], "authors": authors[ident], "year": "2024"}   # noqa: E731
        keldysh = [{"id": "2408.02569", "title": titles["2408.02569"], "authors": ["her"], "year": "2024"},
                   {"id": "10.1021/acs.nanolett.4c00001", "title": titles["10.1021/acs.nanolett.4c00001"], "authors": ["her", "chang"], "year": "2024"}]
        searchers = {"arxiv": lambda t: keldysh if t.startswith("Two-dimensional Keldysh") else [],
                     "doi": lambda t: keldysh if t.startswith("Two-dimensional Keldysh") else []}
        metas = {"arxiv": lambda ax: meta_of(ax) if ax in titles else None, "doi": lambda doi: meta_of(doi) if doi in titles else None}
        fa = lambda ax: ("ok", titles[ax]) if ax in titles else ("not_found", "")   # noqa: E731
        fc = lambda doi: ("ok", titles[doi]) if doi in titles else ("not_found", "")   # noqa: E731
        sleep = lambda s: None   # noqa: E731
        for patcher in (mock.patch.object(refcheck, "fetch_arxiv_title", fa), mock.patch.object(refcheck, "fetch_crossref_title", fc),
                        mock.patch.object(refcheck, "fetch_meta_arxiv", metas["arxiv"]), mock.patch.object(refcheck, "fetch_meta_crossref", metas["doi"]),
                        mock.patch.object(refcheck, "search_arxiv", searchers["arxiv"]), mock.patch.object(refcheck, "search_crossref", searchers["doi"]),
                        mock.patch.object(refcheck.time, "sleep", sleep)):
            patcher.start()
            self.addCleanup(patcher.stop)

        res = refcheck.check_topic(tid, sleep=sleep)
        self.assertEqual(res["dirty"], 2, "两个条目的 doi 字段里混有批注")
        rows = {r["key"]: r for r in json.loads((tdir / refcheck.REPORT_REL).read_text(encoding="utf-8"))["entries"]}
        self.assertEqual((rows["Dirty2026"]["status"], rows["Dirty2026"]["id"], rows["Dirty2026"]["id_dirty"]),
                         (refcheck.ST_OK, "doi:10.1038/s41566-026-02025-8", True), "按取出的标识符去查：此前是「查无此号」")
        self.assertEqual(rows["DirtyNoTitle2015"]["status"], refcheck.ST_NO_TITLE)
        self.assertEqual({k: rows[k]["status"] for k in ("FromNote2023", "FromSearch2024", "NoteMismatch2020", "SearchMiss2024")},
                         {k: refcheck.ST_NO_ID for k in ("FromNote2023", "FromSearch2024", "NoteMismatch2020", "SearchMiss2024")})
        before = bib.read_text(encoding="utf-8")

        dry = refcheck.fix_topic(tid, dry_run=True, rows=res["entries"])
        self.assertEqual(bib.read_text(encoding="utf-8"), before, "dry-run 不改文献库")
        kinds = {(f["key"], f["kind"]) for f in dry["plan"]}
        self.assertEqual(kinds, {("Dirty2026", "clean_id"), ("DirtyNoTitle2015", "clean_id"), ("DirtyNoTitle2015", "add_title"),
                                 ("FromNote2023", "add_id"), ("FromSearch2024", "add_id"),
                                 ("NoteMismatch2020", "unresolved"), ("SearchMiss2024", "unresolved")}, dry["plan"])
        pick = next(f for f in dry["plan"] if f["key"] == "FromSearch2024")
        self.assertEqual(pick["new_id"], "doi:10.1021/acs.nanolett.4c00001", "预印本与期刊版同题：有 DOI 的优先")
        self.assertEqual(next(f for f in dry["plan"] if f["key"] == "FromNote2023")["new_id"], "arxiv:2312.14174")

        fx = refcheck.fix_topic(tid)
        self.assertEqual(sorted(f["key"] for f in fx["changed"]),
                         ["Dirty2026", "DirtyNoTitle2015", "DirtyNoTitle2015", "FromNote2023", "FromSearch2024"])
        text = bib.read_text(encoding="utf-8")
        self.assertIn("doi = {10.1038/s41566-026-02025-8},", text)
        self.assertNotIn("（单层", text)
        self.assertIn("title = {Probing molecular chirality on a sub-femtosecond timescale},", text, "同一条目连改两处都要落地")
        self.assertIn("doi = {10.1038/nphys3369},", text)
        self.assertIn("eprint = {2312.14174},\n  archivePrefix = {arXiv},", text)
        self.assertNotRegex(dict(citations._bib_entries(text))["NoteMismatch2020"], r"\bdoi\s*=", "对不上的号不写进字段")
        backups = list((tdir / "_attempts").glob("*/04_references/references.bib"))
        self.assertEqual(len(backups), 1, "原稿留底")
        self.assertEqual(backups[0].read_text(encoding="utf-8"), before)
        self.assertEqual((fx["summary"][refcheck.ST_OK], fx["summary"][refcheck.ST_NO_ID]), (4, 2))
        self.assertEqual(fx["summary"][refcheck.ST_NOT_FOUND], 0, "写坏的 doi 改回之后不再「查无此号」")
        again = refcheck.fix_topic(tid)
        self.assertEqual((again["changed"], again["plan"], again["queried"]), ([], [], 0),
                         "可重复执行；上次确认补不下的条目在有效期内不再查")

        # CLI：--fix 把三类都打印出来（预览不改文件）
        patches = (mock.patch.object(refcheck, "fetch_arxiv_title", fa), mock.patch.object(refcheck, "fetch_crossref_title", fc),
                   mock.patch.object(refcheck, "fetch_meta_arxiv", metas["arxiv"]), mock.patch.object(refcheck, "fetch_meta_crossref", metas["doi"]),
                   mock.patch.object(refcheck, "search_arxiv", searchers["arxiv"]), mock.patch.object(refcheck, "search_crossref", searchers["doi"]),
                   mock.patch.object(refcheck.time, "sleep", sleep),
                   mock.patch.object(refcheck, "cache_path", return_value=Path(self._tmp.name) / "cache2.json"))
        bib.write_text(before, encoding="utf-8")
        (tdir / refcheck.REPORT_REL).unlink()              # 不沿用上次的修正记录：这次要把确认不了的也列出来
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc = cli.main(["--refcheck", tid, "--fix", "--dry-run"])
        self.assertEqual(rc, 0, buf.getvalue())
        for needle in ("清理标识符 Dirty2026", "补标识符 FromNote2023: arxiv:2312.14174", "须人工核对 NoteMismatch2020"):
            self.assertIn(needle, buf.getvalue())
        self.assertEqual(bib.read_text(encoding="utf-8"), before)

    def test_garbage_title_wrong_arxiv_and_identifiers_from_key_or_page_name(self):
        """v8.0.181，都拿 2026-11-28 的真实条目当样本：
        ① 标题字段里是作者名 / 截断的公式 / 中文概述（回填时解析坏了），而标识符对应的官方标题就在备注的编号行原文里 → 改用官方标题；
        ② arXiv 号与标题不符的四种情形：arXiv 记录登记的 DOI 正是条目的 DOI → 同一篇的预印本，不动（same_work）；
           知识库页名里有对的号 → 改正；arXiv 记录登记的是别的 DOI → 删去（DOI 保留）；作者「X et al.」又没有登记 DOI → 留给人
           （第一作者姓氏不能取成 al——凭那个 al 曾把 4 条正确的 arXiv 号判成另一篇论文）；
        ③ 标题粘了「*et al.* … *Phys. Rev. B* 109」的不算不一致；
        ④ 条目键 / source 里的知识库页名也能给出候选号；⑤ 查询失败记「下次再查」，不记「确认补不下」；⑥ 查过的元数据走缓存。"""
        from topic_pipeline import refcheck
        tid = self._register()["topic_id"]
        tdir = Path(tstate.topic_dir(tid))
        (tdir / "04_references").mkdir(parents=True, exist_ok=True)
        bib = tdir / "04_references" / "references.bib"
        bib.write_text(
            "@article{GarbageTitle2025,\n  title = {Han, J.-B. Ji, A}, author = {Han et al.}, year = {2025},\n"
            "  doi = {10.1038/s41586-025-09455-4},\n"
            "  note = {编号行原文: M. Han, J.-B. Ji, A. Blech, et al., Attosecond control and measurement of chiral "
            "photoionization dynamics, Nature 645, 95–100 (2025). DOI: 10.1038/s41586-025-09455-4},\n"
            "  source = {references-source.md [3] }\n}\n"
            "@article{WrongArxivUrl2015,\n  title = {All-optical reconstruction of a crystal band structure},\n"
            "  author = {Vampa, S.}, year = {2015},\n  doi = {10.1103/PhysRevLett.114.173902},\n"
            "  url = {https://arxiv.org/abs/1502.02180},\n"
            "  source: KB wiki/papers/2015-1505_06275-all-optical-reconstruction-of-crystal-band-structu\n}\n"
            "@article{WrongArxivOtherPaper2016,\n  title = {Eliminating the dipole phase in attosecond pulse characterization using Rydberg wave packets},\n"
            "  author = {Pabst, S.}, year = {2016},\n  doi = {10.1103/PhysRevA.94.013411}, eprint = {1602.08144},\n"
            "  archivePrefix = {arXiv}, url = {https://arxiv.org/abs/1602.08144}\n}\n"
            "@article{AmbiguousPreprint2018,\n  title = {Attosecond time-resolved photoelectron holography},\n"
            "  author = {Porat, G.}, year = {2018},\n  doi = {10.1038/s41467-018-05185-6},\n"
            "  eprint = {1808.04690}\n}\n"
            "@article{EtalAmbiguous2019,\n  title = {Nonlinear photoresponse of type-II Weyl semimetals},\n"
            "  author = {Ma et al.}, year = {2019},\n  doi = {10.1038/s41563-019-0300-1},\n"
            "  eprint = {1806.08508}\n}\n"
            "@article{RetitledPreprint2017,\n  title = {Crystallographic defects and optical properties of 2D materials},\n"
            "  author = {Zhang, Q.}, year = {2017},\n  doi = {10.1021/acs.nanolett.7b04932},\n"
            "  eprint = {1701.02869}\n}\n"
            "@article{JunkTitleSamePaper2024,\n  title = {*et al.* Observation of a giant band splitting in altermagnetic MnTe. *Phys. Rev. B* **109**, no},\n"
            "  author = {Osumi et al.}, year = {2024},\n  doi = {10.1103/PhysRevB.109.115102}, eprint = {2308.10117},\n"
            "  note = {编号行原文: Osumi, T., Souma, S., Aoyama, T. *et al.* Observation of a giant band splitting in altermagnetic MnTe. "
            "*Phys. Rev. B* **109**, no. 11, 115102 (2024). DOI: 10.1103/PhysRevB.109.115102; arXiv:2308.10117 (v2, 2024-02-10). 【正式发表】}\n}\n"
            "@article{GarbageTitleRetitled2026,\n  title = {+ 1.6\\hbar\\Omega_{R,0}}, author = {Tamaya et al.}, year = {2026},\n"
            "  doi = {10.1021/acs.jpclett.6b00001}, eprint = {2601.02869},\n"
            "  note = {编号行原文: Y. Tamaya, et al., Diabatic Mechanisms of Higher-Order Harmonic Generation in Solids. "
            "J. Phys. Chem. Lett. (2026). DOI: 10.1021/acs.jpclett.6b00001; arXiv:2601.02869}\n}\n"
            "@article{FromKeyName2025,\n  title = {Energy-embedded neural solvers for one-dimensional quantum systems},\n"
            "  author = {{KB 蒸馏页题录}}, year = {2025},\n"
            "  source = {knowledge/wiki/papers/2025-2405_24194-energy-embedded-neural-solvers-for-one-dimensional-quantum-s.md }\n}\n"
            "@article{FromJournalPage2026,\n  title = {Optical control of a metastable phase in the charge density wave system 1T-TaS2},\n"
            "  author = {Saha, K. and others}, journal = {Phys. Rev. B}, volume = {113}, pages = {035113}, year = {2026},\n"
            "  source = {knowledge/wiki/papers/2026-PhysRevB_113_035113-optical-control-of-a-metastable-phase-in-the-charge-density.md }\n}\n"
            "@book{NoIdBook2020, title = {Some book without identifiers}, author = {Cohen, Jacob}, year = {1988}, source = {x} }\n",
            encoding="utf-8")
        before = bib.read_text(encoding="utf-8")
        # arXiv 记录：(标题, 作者, 年份, 该版本登记的正式发表 DOI)
        ax = {"1502.02180": ("Ultrafast control of strong-field electron dynamics in solids", ["yakovlev", "kruchinin"], "2015", "10.1007/978-3-319-20173-3_12"),
              "1505.06275": ("All-optical reconstruction of a crystal band structure", ["vampa"], "2015", ""),
              "1602.08144": ("Attosecond pulse characterization with coherent Rydberg wavepackets", ["someoneelse"], "2016", "10.1103/physreva.93.053411"),
              "1808.04690": ("Algorithms and image formation in orbital tomography", ["kliuiev", "porat"], "2018", ""),   # 没登记 DOI
              "1806.08508": ("Berry Curvature Enhanced Nonlinear Photogalvanic Response of Type-II Weyl Cone", ["ma", "gu", "liu"], "2019", ""),
              "1701.02869": ("Defects and optical properties of 2D semiconductors", ["zhang"], "2017", "10.1021/acs.nanolett.7b04932"),
              "2308.10117": ("Observation of Giant Band Splitting in Altermagnetic MnTe", ["osumi", "souma"], "2024", "10.1103/physrevb.109.115102"),
              "2405.24194": ("Energy-embedded neural solvers for one-dimensional quantum systems", ["wang"], "2025", ""),
              "2601.02869": ("Light-induced dynamical Bloch oscillations", ["tamaya", "ishii"], "2026", "10.1021/acs.jpclett.6b00001")}
        doi = {"10.1038/s41586-025-09455-4": ("Attosecond control and measurement of chiral photoionization dynamics", ["han"], "2025"),
               "10.1103/physrevlett.114.173902": ("All-optical reconstruction of a crystal band structure", ["vampa"], "2015"),
               "10.1103/physreva.94.013411": ("Eliminating the dipole phase in attosecond pulse characterization using Rydberg wave packets", ["pabst"], "2016"),
               "10.1038/s41467-018-05185-6": ("Attosecond time-resolved photoelectron holography", ["porat"], "2018"),
               "10.1038/s41563-019-0300-1": ("Nonlinear photoresponse of type-II Weyl semimetals", ["ma"], "2019"),
               "10.1021/acs.nanolett.7b04932": ("Crystallographic defects and optical properties of 2D materials", ["zhang"], "2017"),   # 正题；arXiv 版改过标题
               "10.1103/physrevb.109.115102": ("Observation of a giant band splitting in altermagnetic MnTe", ["osumi"], "2024"),
               "10.1103/physrevb.113.035113": ("Optical control of a metastable phase in the charge density wave system 1T-TaS2", ["saha"], "2026"),
               "10.1021/acs.jpclett.6b00001": ("Diabatic Mechanisms of Higher-Order Harmonic Generation in Solids", ["tamaya"], "2026")}
        meta_of = lambda table, val: ({"title": table[val][0], "authors": table[val][1], "year": table[val][2],   # noqa: E731
                                       "doi": table[val][3] if len(table[val]) > 3 else ""} if val in table else None)
        fail = {"arxiv": lambda t: None, "doi": lambda t: None}            # 查询失败
        no_hits = {"arxiv": lambda t: [], "doi": lambda t: []}             # 检索成功、没有同题文献
        for patcher in (mock.patch.object(refcheck, "fetch_arxiv_title", lambda v: (("ok",) + ax[v][:1] + ax[v][3:]) if v in ax else ("not_found", "")),
                        mock.patch.object(refcheck, "fetch_crossref_title", lambda v: ("ok", doi[v][0]) if v in doi else ("not_found", "")),
                        mock.patch.object(refcheck, "fetch_meta_arxiv", lambda v: meta_of(ax, v)),
                        mock.patch.object(refcheck, "fetch_meta_crossref", lambda v: meta_of(doi, v.lower())),   # DOI 不分大小写
                        mock.patch.object(refcheck, "search_arxiv", lambda t: []),
                        mock.patch.object(refcheck, "search_crossref", lambda t: []),
                        mock.patch.object(refcheck.time, "sleep", lambda s: None)):
            patcher.start()
            self.addCleanup(patcher.stop)
        self.assertEqual(refcheck._first_surname("Osumi et al."), "osumi")
        self.assertEqual(refcheck._first_surname("KB 蒸馏页题录"), "蒸馏页题录", "拿不准的作者不算可靠")
        res = refcheck.check_topic(tid, sleep=lambda s: None)
        rows = {r["key"]: r for r in res["entries"]}
        st = lambda k: rows[k]["status"]   # noqa: E731
        self.assertEqual([st(k) for k in ("GarbageTitle2025", "WrongArxivUrl2015", "WrongArxivOtherPaper2016",
                                          "AmbiguousPreprint2018", "EtalAmbiguous2019")], [refcheck.ST_MISMATCH] * 5)
        self.assertEqual([st("RetitledPreprint2017"), st("JunkTitleSamePaper2024")], [refcheck.ST_OK] * 2,
                         "arXiv 记录登记的 DOI 正是条目的 DOI（预印本改了标题）、标题粘了期刊缩写：都算一致")
        self.assertEqual([st(k) for k in ("FromKeyName2025", "FromJournalPage2026", "NoIdBook2020")], [refcheck.ST_NO_ID] * 3)
        self.assertEqual(st("GarbageTitleRetitled2026"), refcheck.ST_OK, "arXiv 记录登记的 DOI 正是条目的 DOI：预印本改了标题也算一致")

        # 检索失败的那次：确认不了的条目记「下次再查」，不进「确认补不下」的名单
        fx = refcheck.fix_topic(tid, rows=res["entries"], searchers=fail)
        plan = {(f["key"], f["kind"]): f for f in fx["plan"]}
        self.assertEqual(
            {k for k in plan},
            {("GarbageTitle2025", "title"), ("WrongArxivUrl2015", "fix_arxiv"), ("WrongArxivOtherPaper2016", "unresolved"),
             ("FromKeyName2025", "add_id"), ("FromJournalPage2026", "add_id"), ("NoIdBook2020", "unresolved"),
             ("AmbiguousPreprint2018", "unresolved"), ("EtalAmbiguous2019", "unresolved")}, fx["plan"])
        self.assertEqual(plan[("GarbageTitle2025", "title")]["official_title"], "Attosecond control and measurement of chiral photoionization dynamics")
        self.assertEqual(plan[("WrongArxivUrl2015", "fix_arxiv")]["new_id"], "arxiv:1505.06275", "DOI 认定论文后，用知识库页名里的号改正")
        for k in ("WrongArxivOtherPaper2016", "NoIdBook2020", "AmbiguousPreprint2018", "EtalAmbiguous2019"):
            self.assertTrue(plan[(k, "unresolved")].get("retry"), f"{k}：标题检索失败 → 不下结论")
        self.assertEqual(plan[("FromKeyName2025", "add_id")]["new_id"], "arxiv:2405.24194", "source 里的知识库 arXiv 页名")
        self.assertEqual(plan[("FromJournalPage2026", "add_id")]["new_id"], "doi:10.1103/PhysRevB.113.035113", "source 里的 APS 期刊页名")
        self.assertEqual(sorted(f["key"] for f in fx["changed"]),
                         ["FromJournalPage2026", "FromKeyName2025", "GarbageTitle2025", "WrongArxivUrl2015"])

        # 换成检索成功（没有同题文献）：登记了别的 DOI 的那条删去错误的 arXiv 号；作者重叠的两条、书，都留给人
        stale2 = [dict(r) for r in res["entries"]]
        next(r for r in stale2 if r["key"] == "GarbageTitleRetitled2026")["status"] = refcheck.ST_MISMATCH   # 旧缓存没有 DOI 链接
        fx2 = refcheck.fix_topic(tid, rows=stale2, searchers=no_hits)
        self.assertEqual(sorted((f["key"], f["kind"]) for f in fx2["changed"]),
                         [("GarbageTitleRetitled2026", "title"), ("WrongArxivOtherPaper2016", "drop_arxiv")])
        self.assertEqual([(f["key"], f["kind"]) for f in fx2["plan"] if f["key"] == "GarbageTitleRetitled2026"],
                         [("GarbageTitleRetitled2026", "title"), ("GarbageTitleRetitled2026", "same_work")],
                         "预印本改过标题：arXiv 号不动，只把坏掉的标题字段换成正式发表版的标题")
        left = {f["key"]: f for f in fx2["unresolved"]}
        self.assertEqual({k for k in left}, {"AmbiguousPreprint2018", "EtalAmbiguous2019", "NoIdBook2020"})
        for k in ("AmbiguousPreprint2018", "EtalAmbiguous2019"):
            self.assertIn("改了标题的预印本", left[k]["note"], k)
        self.assertEqual([left[k].get("retry") for k in ("AmbiguousPreprint2018", "EtalAmbiguous2019", "NoIdBook2020")], [False] * 3)
        text = bib.read_text(encoding="utf-8")
        self.assertIn("title = {Attosecond control and measurement of chiral photoionization dynamics}", text)
        self.assertIn("url = {https://arxiv.org/abs/1505.06275}", text)
        self.assertNotIn("1502.02180", text)
        entries = dict(citations._bib_entries(text))
        gone = entries["WrongArxivOtherPaper2016"]
        self.assertEqual(len(re.findall(r"\b\w+\s*=", gone)), 4, gone)   # 只剩 title / author / year / doi
        self.assertIn("doi = {10.1103/PhysRevA.94.013411}", gone, "DOI 保留")
        self.assertNotRegex(gone, r"\beprint\s*=|archivePrefix\s*=|arxiv\.org", gone)
        self.assertIn("eprint = {1808.04690}", entries["AmbiguousPreprint2018"], "拿不准的不动")
        self.assertIn("eprint = {1806.08508}", entries["EtalAmbiguous2019"], "「X et al.」的第一作者不是 al：拿不准的不动")
        self.assertIn("title = {Diabatic Mechanisms of Higher-Order Harmonic Generation in Solids}", entries["GarbageTitleRetitled2026"])
        self.assertIn("eprint = {2601.02869}", entries["GarbageTitleRetitled2026"])
        self.assertIn("eprint = {2405.24194},\n  archivePrefix = {arXiv},", entries["FromKeyName2025"])
        self.assertIn("doi = {10.1103/PhysRevB.113.035113},", entries["FromJournalPage2026"])
        backups = [b.read_text(encoding="utf-8") for b in (tdir / "_attempts").glob("*/04_references/references*.bib")]
        self.assertEqual(len(backups), 2, "两次修正各留一份底；同一秒内也不互相覆盖")
        self.assertIn(before, backups, "原稿留底")
        again = refcheck.fix_topic(tid, searchers=fail)
        self.assertEqual((again["changed"], again["queried"]), ([], 0), "确认不了的条目在有效期内不再查；其余已改好")
        self.assertEqual(sorted((f["key"], f["kind"]) for f in again["plan"]),
                         [("AmbiguousPreprint2018", "unresolved"), ("EtalAmbiguous2019", "unresolved")])

        # 查过的官方元数据缓存在共享缓存里：之后不再为同一个号发请求
        cached = json.loads((Path(self._tmp.name) / "refcheck-cache.json").read_text(encoding="utf-8"))
        self.assertIn("meta:doi:10.1103/physreva.94.013411", cached)
        rep = json.loads((tdir / refcheck.REPORT_REL).read_text(encoding="utf-8"))
        rep.pop("fixes", None)                                         # 不沿用「确认不了」的记录，让它重判一次
        (tdir / refcheck.REPORT_REL).write_text(json.dumps(rep, ensure_ascii=False), encoding="utf-8")
        calls = []
        with mock.patch.object(refcheck, "fetch_meta_crossref", lambda v: calls.append(v) or None):
            rejudge = refcheck.fix_topic(tid, searchers=no_hits)
        self.assertEqual((calls, rejudge["changed"]), ([], []), "DOI 的元数据走缓存，不再查 Crossref")
        self.assertIn("改了标题的预印本", {f["key"]: f for f in rejudge["plan"]}["EtalAmbiguous2019"]["note"])

        # 核实缓存里还没有 DOI 链接的旧记录（状态仍是「不一致」）：修正流程认出是同一篇论文的预印本，不动 bib，把链接补进缓存
        stale = [dict(r) for r in res["entries"] if r["key"] == "RetitledPreprint2017"]
        stale[0]["status"] = refcheck.ST_MISMATCH
        same = refcheck.fix_topic(tid, rows=stale, searchers=no_hits)      # 这条的 DOI 元数据第一次查，查完进缓存
        self.assertEqual(([(f["key"], f["kind"]) for f in same["plan"]], same["changed"]),
                         ([("RetitledPreprint2017", "same_work")], []))
        self.assertEqual(refcheck._norm_ident(cached["arxiv:1701.02869"].get("linked_doi", "")),
                         "10.1021/acs.nanolett.7b04932", "DOI 链接补进核实缓存")
        final = refcheck.check_topic(tid, sleep=lambda s: None)
        summ = final["summary"]
        self.assertEqual((summ[refcheck.ST_OK], summ[refcheck.ST_MISMATCH], summ[refcheck.ST_NO_ID]), (8, 2, 1), summ)
        self.assertEqual({r["id"] for r in final["entries"] if r["key"] == "WrongArxivOtherPaper2016"},
                         {"doi:10.1103/physreva.94.013411"}, "删去错误的 arXiv 号之后按 DOI 核实")

    def test_cited_duplicate_entries_are_merged(self):
        """v8.0.184：同一篇文献在文献库里有两条、正文都在引用（完善后旧键与新键并存）→ 合并到信息最全的那个键。
        判「同一篇」须标识符相同且标题相同；没被引用的重复、标题不同的（标识符错了）都不动。"""
        from topic_pipeline import cli, dedupe, refcheck
        tid = self._register()["topic_id"]
        _legacy_dive(tid, runner=self._mock_runner(tid))
        assemble.assemble_report(tid)
        tdir = Path(tstate.topic_dir(tid))
        bib = tdir / "04_references" / "references.bib"
        entries = dict(citations._bib_entries(bib.read_text(encoding="utf-8")))
        keep = sorted(entries)[0]
        orig = entries[keep]
        if not citations._entry_doi(orig) and not citations._entry_arxiv(orig):     # 夹具条目不带标识符：补一个
            head = orig.rstrip()
            assert head.endswith("}"), head
            head = head[:-1].rstrip()
            orig = head + ("" if head.endswith(",") else ",") + "\n  doi = {10.1000/demo.1},\n}\n"
        # 复制一条：换个键（带 ref<N> 后缀，正文里的 [7] 会解析到它）、去掉 year 字段（信息更少）、正文引用它
        dup = keep + "ref7"
        body = re.sub(r"^@\w+\{[^,]+,", "@article{" + dup + ",", orig, count=1)
        body = re.sub(r"\n\s*year\s*=\s*\{[^}]*\},?", "", body)
        problem = tdir / "02_problem" / "problem.md"
        problem.write_text(problem.read_text(encoding="utf-8") + (
            f"\n另见 [ref:{keep}] 与 [7] 与 [ref:7]。另见 [R2]。\n\n"
            f"| 引用 | 文献 | bib 键 |\n|---|---|---|\n| [R2] | Demo A | {dup} |\n"), encoding="utf-8")
        bib.write_text(bib.read_text(encoding="utf-8").replace(entries[keep], orig, 1) + body, encoding="utf-8")
        self.assertEqual([(m["keep"], m["drop"]) for m in dedupe.planned(tid)], [(keep, dup)])
        assemble.assemble_report(tid)
        self.assertTrue(acceptance.check_topic(tid, dry_run=True)["verdict"]["passed"])

        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc = cli.main(["--refcheck", tid, "--fix", "--dry-run"])
        self.assertEqual(rc, 0, buf.getvalue())
        self.assertIn(f"(预览) 合并重复条目 {dup} → {keep}", buf.getvalue())
        self.assertIn("article{" + dup + ",", bib.read_text(encoding="utf-8"), "dry-run 不动文献库")

        refcheck.check_topic(tid, sleep=lambda s: None)            # 先有核实报告（CLI 的非预览路径也是这个顺序）
        fx = refcheck.fix_topic(tid, searchers={"arxiv": lambda t: [], "doi": lambda t: []})
        self.assertTrue(fx.get("success"), fx)
        self.assertEqual(fx["deduped"], [(keep, dup)], fx)
        self.assertNotIn("article{" + dup + ",", bib.read_text(encoding="utf-8"))
        after = problem.read_text(encoding="utf-8")
        self.assertIn(f"另见 [ref:{keep}] 与 [ref:{keep}] 与 [ref:{keep}]。另见 [ref:{keep}]。", after,
                      "按编号、按标签的引用都改成保留键的实键引用")
        self.assertIn(f"| [R2] | Demo A | {keep} |", after, "索引表里写出的键名换成保留键")
        self.assertEqual(dedupe.planned(tid), [], "可重复执行")
        self.assertFalse(refcheck._has_duplicates(tid))
        self.assertTrue(acceptance.check_topic(tid, dry_run=True)["verdict"]["passed"], "合并后仍然达标")
        self.assertNotIn(dup, (tdir / "topic-report.md").read_text(encoding="utf-8"), "报告里的参考文献表按合并后的文献库重写")
        self.assertEqual(len(list((tdir / "_attempts").glob("*/04_references/references*.bib"))), 1, "原稿留底")

        # 纯函数：标识符相同、标题不同（是标识符错了）不合并；没被引用的不动
        def e(key, title, doi):
            return key, f"@article{{{key},\n  title = {{{title}}}, author = {{A.}}, year = {{2020}}, doi = {{{doi}}}\n}}\n"
        rows = [e("Hu2023", "Phonon-driven HHG in quartz", "10.1103/x.1"), e("Hu2024", "Phonon-driven HHG in silica", "10.1103/x.1"),
                e("B2020", "A paper", "10.1103/y.2"), e("ref2-B2020", "A paper", "10.1103/Y.2")]
        self.assertEqual(dedupe.plan_dedupe(rows, {"Hu2023", "Hu2024", "B2020"}), [], "标题不同不合并；没被引用的不动")
        self.assertEqual(dedupe.plan_dedupe(rows, {"B2020", "ref2-B2020"}), [{"keep": "B2020", "drop": "ref2-B2020"}])

    def test_latex_and_unicode_accents_do_not_cause_false_mismatches(self):
        r"""标题里的重音：LaTeX 写法 {\'e}、\ss、\v{s} 与 Unicode é ß š 视为同一个字母
        （2026-11-28 实测 bichromatic 包 3 条「不一致」只是 é 写成了 {\'e}）。"""
        from topic_pipeline import refcheck
        self.assertEqual(refcheck.fold_text("N{\\'e}el Order Swi"), "neel order swi")
        self.assertEqual([refcheck.fold_text(x) for x in ("Néel", "Gro{\\ss}e", "{\\v{s}}mejkal", "Pu{\\v{r}}{\\v{z}}")],
                         ["neel", "grosse", "smejkal", "purz"])
        title = "Nonlinear Spin Polarization Enables {N\\'e}el Order Switching"
        official = "Nonlinear Spin Polarization Enables Néel Order Switching"
        self.assertTrue(refcheck.titles_match(title, official))
        self.assertTrue(refcheck.same_title_tokens(title, official))
        self.assertFalse(refcheck.titles_match("Néel order switching in MnTe", "Néel order switching in CrSb"), "去重音不等于不比对")

    def test_refine_redoes_background_and_scheme_for_migrated_package(self):
        """--refine：对已达标的 v7 迁移课题重做背景调研与方案分解，对准已重写的问题定位；
        完善后必须仍然达标；dry-run 不动任何东西；未达标的包拒绝完善（先 --repair）。"""
        import contextlib
        import io
        from topic_pipeline import cli
        tid = self._register()["topic_id"]
        base = self._mock_runner(tid)
        calls = []

        def runner(profile, prompt, timeout=900):
            calls.append((profile, prompt))
            return base(profile, prompt, timeout)

        with mock.patch.object(deep_research, "run_hermes", runner):
            _legacy_dive(tid, runner=runner)
            tdir = Path(tstate.topic_dir(tid))
            (tdir / "03_scheme" / "scheme-source.md").write_text("v7 原稿留存", encoding="utf-8")   # 标记为迁移稿
            self.assertTrue(deep_research._scheme_is_migration_draft(tdir))
            assemble.assemble_report(tid)
            self.assertTrue(acceptance.check_topic(tid, count_failures=False)["verdict"]["passed"])
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                rc = cli.main(["--refine", tid, "--dry-run"])
            self.assertEqual(rc, 0, buf.getvalue())
            self.assertIn("将重研: background,scheme", buf.getvalue())
            self.assertFalse((tdir / "_attempts").exists(), "dry-run 不动产物")
            n_before = len(calls)
            buf = io.StringIO()
            with mock.patch.object(gap_repair, "auto_repair", wraps=gap_repair.auto_repair) as spy, \
                    contextlib.redirect_stdout(buf):
                rc = cli.main(["--refine", tid])
        out = buf.getvalue()
        self.assertEqual(rc, 0, out)
        self.assertIn("完善后复检：十三项全过", out)
        tdir = Path(tstate.topic_dir(tid))              # 复检全过 → 已从 kickoff 晋级 ready，重新定位目录
        self.assertEqual([c[0] for c in calls[n_before:]], ["researcher", "writer"], "只重做 B1 与 B3，不动问题定位")
        self.assertIn("对准它", calls[n_before][1], "重研 B1 带对准新问题的说明")
        self.assertIn("对准它", calls[n_before + 1][1])
        self.assertFalse(deep_research._scheme_is_migration_draft(tdir), "方案不再是迁移稿")
        archived = sorted(str(p.relative_to(tdir)) for p in (tdir / "_attempts").rglob("*.md"))
        self.assertTrue(any(a.endswith("03_scheme/scheme.md") for a in archived), "旧方案留底")
        self.assertTrue(any(a.endswith("01_background/literature-map.md") for a in archived), "旧领域地图留底")
        self.assertTrue(acceptance.check_topic(tid, dry_run=True)["verdict"]["passed"])
        self.assertEqual(spy.call_args.kwargs.get("usage_tag"), "完善", "完善的 agent 调用在计量账本里标「完善」，不标「修复」")
        # 已完善过的（方案已是 v8 原生稿、有领域地图）不重做；深研进行中的跳过——多路并行时同一课题不会被做两遍
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc = cli.main(["--refine", tid])
        self.assertEqual((rc, len(calls[n_before:])), (0, 2), buf.getvalue())
        self.assertIn("已完善过", buf.getvalue())
        deep_research._set_running(tid, os.getpid())
        try:
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                rc = cli.main(["--refine", tid])
            self.assertEqual((rc, len(calls[n_before:])), (0, 2), buf.getvalue())
            self.assertIn("深研进行中", buf.getvalue())
        finally:
            deep_research._clear_running(tid)
        # 重研没产出（如 API 限流）、原稿移回：验收照样能过（旧稿结构上仍达标），但完善不算完成——返回 1 并说明补哪一步
        (tdir / "03_scheme" / "scheme-source.md").write_text("v7 原稿留存", encoding="utf-8")
        scheme_ok = (tdir / "03_scheme" / "scheme.md").read_text(encoding="utf-8")
        old_draft = "# 方案分解（v7 迁移稿）\n" + "\n".join(scheme_ok.splitlines()[1:]) + "\n"   # 结构上仍达标的旧稿
        (tdir / "03_scheme" / "scheme.md").write_text(old_draft, encoding="utf-8")

        def flaky(profile, prompt, timeout=900, **kw):
            calls.append((profile, prompt))
            if profile == "writer":
                return {"success": False, "output": "", "error": "API 错误特征命中: HTTP 429"}
            return base(profile, prompt, timeout)
        with mock.patch.object(deep_research, "run_hermes", flaky):
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                rc3 = cli.main(["--refine", tid, "--steps", "background,scheme"])
        self.assertEqual(rc3, 1, buf.getvalue())
        self.assertIn("完善未完成：scheme 重研未产出", buf.getvalue())
        self.assertIn(f"--refine {tid} --steps scheme", buf.getvalue())
        self.assertEqual((tdir / "03_scheme" / "scheme.md").read_text(encoding="utf-8"), old_draft, "没产出的那步：原稿移回")
        self.assertTrue(cli.needs_refine(tdir, ["scheme"]), "没做完的步骤下次还会被挑出来")
        (tdir / "03_scheme" / "scheme.md").write_text(scheme_ok, encoding="utf-8")
        # 迁移稿的判定认的是文件头的「迁移声明」，不是顺带提到（重写稿的引言常交代「旧稿是项目书式迁移稿」）
        self.assertFalse(deep_research._declares_migration_draft(
            "# 方案分解（v8 深研重写稿）\n\n> 本文件只重写 03_scheme/scheme.md。\n> 旧稿是双范式的**项目书式迁移稿**，三条主线。\n"))
        self.assertTrue(deep_research._declares_migration_draft("# 方案分解（v7 迁移稿）\n"))
        self.assertTrue(deep_research._declares_migration_draft("本文件为迁移稿，待补判据。"))
        self.assertTrue(deep_research._declares_migration_draft("步骤编号待深研改写。"))
        n3 = len(calls)
        # 未达标的包拒绝完善
        (tdir / "02_problem" / "problem.md").write_text(BAD_PROBLEM + "\n" + "综述贝里曲率偶极在非线性霍尔效应中的作用。" * 6, encoding="utf-8")
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc2 = cli.main(["--refine", tid])
        self.assertEqual(rc2, 1)
        self.assertIn("先 --repair 再完善", buf.getvalue())
        # --refine all 只挑仍是 v7 旧稿的达标包：这里不应再发起任何 agent 调用
        self.assertEqual(len(calls[n3:]), 0)

    def test_daily_and_repair_verify_references_after_pass(self):
        """每日流程在验收全过后顺带核实文献；夹具文献库没有标识符，所以不打网络也能跑完。"""
        from topic_pipeline import refcheck
        tid = self._register()["topic_id"]
        calls = []
        no_net = (mock.patch.object(refcheck, "fetch_arxiv_title", lambda ax: calls.append(ax) or ("ok", "x")),
                  mock.patch.object(refcheck, "fetch_crossref_title", lambda doi: calls.append(doi) or ("ok", "x")),
                  mock.patch.object(refcheck, "cache_path", return_value=Path(self._tmp.name) / "cache.json"))
        with no_net[0], no_net[1], no_net[2]:
            out = daily.run_daily(runner=self._mock_runner(tid))
        self.assertEqual(calls, [], "夹具文献库无标识符：不发请求")
        self.assertTrue(out["results"][0]["check"]["passed"], out)
        self.assertTrue((Path(tstate.topic_dir(tid)) / refcheck.REPORT_REL).exists(), "验收全过后顺带核实文献")
        # 达标后手动复检不受影响
        self.assertTrue(acceptance.check_topic(tid, count_failures=False)["verdict"]["passed"])


class TestCardStageSync(_FixtureBase):
    """课题卡头域的「状态」行随阶段流转同步（v8.0.179）；存量卡头落后的可单独补齐。"""

    def test_transition_syncs_card_header_and_backfill(self):
        from topic_pipeline import card
        tid = self._register()["topic_id"]
        card_path = lambda: Path(tstate.topic_dir(tid)) / "topic-card.md"   # noqa: E731
        read = lambda: card_path().read_text(encoding="utf-8")   # noqa: E731
        self.assertIn("- 状态: questions（问题候选）", read())
        tstate.transition(tid, "kickoff")
        self.assertIn("- 状态: kickoff（深研中）", read(), "流转后卡头跟着改")
        self.assertIn("- 课题 ID: " + tid, read(), "其余头域不动")
        tstate.transition(tid, "ready")
        self.assertIn("- 状态: ready（启动包就绪，待人工启动）", read())
        self.assertNotIn("（启动包就绪（", read(), "不套两层括号")
        # 存量补齐：卡头落后于所在目录时单独调用；已一致则不改
        card_path().write_text(read().replace("- 状态: ready（启动包就绪，待人工启动）", "- 状态: kickoff（深研中）"), encoding="utf-8")
        self.assertTrue(tstate.sync_card_stage(tstate.topic_dir(tid), "ready"))
        self.assertFalse(tstate.sync_card_stage(tstate.topic_dir(tid), "ready"))
        self.assertIn("- 状态: ready（启动包就绪，待人工启动）", read())
        # 迁移稿的写法（阶段名后面不带说明）、没有卡片：前者能同步，后者不算改动
        card_path().write_text("# 课题卡：x\n- 课题 ID: a\n- 状态: kickoff\n", encoding="utf-8")
        self.assertTrue(card.set_card_stage(card_path(), "ready"))
        self.assertIn("- 状态: ready（启动包就绪，待人工启动）", read())
        self.assertFalse(card.set_card_stage(card_path(), "unknown-stage"))
        card_path().unlink()
        self.assertFalse(card.set_card_stage(card_path(), "ready"))


class TestWriteGuard(_FixtureBase):
    """agent 越界写入护栏（v8.0.182）：agent 运行期间改了课题目录以外的代码 / 配置 → 留底后回滚。
    2026-11-28 每日深研的方案 agent 顺手改了 assemble.py 与 kb_methods_pack.py，未经审查即被之后的全部管线进程加载。"""

    def _repo(self):
        import subprocess
        root = Path(self._tmp.name) / "proj"
        (root / "scripts").mkdir(parents=True)
        (root / "scripts" / "a.py").write_text("x = 1\n", encoding="utf-8")
        (root / "AGENTS.md").write_text("# 规范\n", encoding="utf-8")
        for args in (("init", "-q"), ("config", "user.email", "t@t"), ("config", "user.name", "t"),
                     ("add", "-A"), ("commit", "-q", "-m", "init")):
            subprocess.run(["git", "-C", str(root), *args], capture_output=True, check=True)
        return root

    def _manifests(self):
        return [json.loads(p.read_text(encoding="utf-8"))
                for p in sorted((self.root / "_audit" / "overflow-writes").glob("*/manifest.json"))]

    def test_overflow_writes_are_backed_up_and_rolled_back(self):
        import contextlib
        import io
        from topic_pipeline import constants as c, write_guard
        root = self._repo()
        mine = "# 规范（开发会话先于 agent 改的）\n"
        (root / "AGENTS.md").write_text(mine, encoding="utf-8")            # 之前就有的改动：不归 agent
        buf = io.StringIO()
        with mock.patch.object(c, "PROJECT_ROOT", root), contextlib.redirect_stdout(buf):
            with write_guard.write_guard("writer", "深研 scheme"):
                (root / "scripts" / "a.py").write_text("x = 2\n", encoding="utf-8")     # 改代码
                (root / "scripts" / "new.py").write_text("y = 1\n", encoding="utf-8")   # 新建文件
        self.assertEqual((root / "scripts" / "a.py").read_text(encoding="utf-8"), "x = 1\n", "被改的代码写回 HEAD")
        self.assertFalse((root / "scripts" / "new.py").exists(), "新建的文件移走")
        self.assertEqual((root / "AGENTS.md").read_text(encoding="utf-8"), mine, "先于 agent 的改动不动")
        (manifest,) = self._manifests()
        self.assertEqual((manifest["profile"], manifest["note"], manifest["dev_hold"]), ("writer", "深研 scheme", False))
        self.assertEqual(sorted((f["path"], f["action"]) for f in manifest["files"]),
                         [("scripts/a.py", "已按 HEAD 还原"), ("scripts/new.py", "已移走")])
        base = self.root / "_audit" / "overflow-writes" / manifest["at"].replace("-", "").replace(":", "")
        self.assertEqual((base / "scripts" / "a.py").read_text(encoding="utf-8"), "x = 2\n", "agent 的版本留底")
        self.assertEqual((base / "scripts" / "new.py").read_text(encoding="utf-8"), "y = 1\n")
        self.assertIn("越界改写了 2 个受保护文件", buf.getvalue())

    def test_dev_hold_keeps_changes_but_still_backs_up(self):
        import contextlib
        import io
        from topic_pipeline import constants as c, write_guard
        root = self._repo()
        (self.root / "_audit").mkdir(parents=True)
        (self.root / "_audit" / write_guard.HOLD_NAME).write_text("", encoding="utf-8")
        with mock.patch.object(c, "PROJECT_ROOT", root), contextlib.redirect_stdout(io.StringIO()):
            with write_guard.write_guard("researcher"):
                (root / "scripts" / "a.py").write_text("x = 3\n", encoding="utf-8")
        self.assertEqual((root / "scripts" / "a.py").read_text(encoding="utf-8"), "x = 3\n", "开发会话保留期间不回滚")
        (manifest,) = self._manifests()
        self.assertTrue(manifest["dev_hold"])
        self.assertTrue(manifest["files"][0]["action"].startswith("留底"))

    def test_run_hermes_wraps_the_agent_with_the_guard(self):
        import contextlib
        import io
        from topic_pipeline import constants as c, hermes_runner
        root = self._repo()

        def fake_deadlines(cmd, env, cwd, timeout, hard_wall_s=None, poll_s=5.0):
            # 假 agent：做产物的同时改了一行代码（v9.0.27：桩打在 _run_with_deadlines 上——
            # 执行器已换成 Popen，打 subprocess.run 拦不住；保险丝又被本用例摘掉，
            # 2026-12-17 实测那样会放一次真实 hermes 进回归进程）
            (root / "scripts" / "a.py").write_text("x = 9\n", encoding="utf-8")
            return 0, "做完了", "", ""
        with mock.patch.object(c, "PROJECT_ROOT", root), \
                mock.patch.dict(os.environ, {hermes_runner.NO_HERMES_ENV: ""}), \
                mock.patch.object(hermes_runner, "_run_with_deadlines", side_effect=fake_deadlines), \
                contextlib.redirect_stdout(io.StringIO()):
            res = hermes_runner.run_hermes("writer", "写方案", note="深研 scheme")
        self.assertTrue(res["success"], res)
        self.assertEqual((root / "scripts" / "a.py").read_text(encoding="utf-8"), "x = 1\n", "agent 的越界改动被回滚")
        (manifest,) = self._manifests()
        self.assertEqual((manifest["profile"], manifest["note"]), ("writer", "深研 scheme"))

    def test_agent_prompts_state_the_write_boundary(self):
        """提示词先把话说清楚：只写课题目录；觉得管线不对，写进课题目录的 pipeline-notes.md（不进方案），不动手改。"""
        from topic_pipeline import card, deep_research, gap_repair
        tid = self._register()["topic_id"]
        tdir = Path(tstate.topic_dir(tid))
        prompt = deep_research._prompt("scheme", tdir, card.parse_card(tdir / "topic-card.md"))
        self.assertIn("【写入边界】只写课题目录", prompt)
        self.assertIn("不要动手改", prompt)
        self.assertIn("临时脚本写到系统临时目录", prompt)
        self.assertIn(f"/tmp/{tid}-trim.py", prompt, "临时脚本名带课题 ID 前缀：并发时不撞车")
        self.assertIn("不要用 `trim.py` 这类通用名", prompt)
        gn = gap_repair.gap_note("scheme", {"evidence": {"A3": "存在缺判据的步骤"}}, tdir)
        self.assertIn("也不得改项目代码、脚本与配置", gn)
        self.assertIn(f"/tmp/{tid}-trim.py", gn, "修复附言同样交代")
        self.assertIn("pipeline-notes.md", gn)
        self.assertIn("pipeline-notes.md", prompt, "管线观察有专门的去处，不占方案的篇幅")
        self.assertNotIn("「遗留项」里写明", prompt)
        # v9.0.5：[ref:…] 只给文献——判据编号与符号包成引用标记会被判悬空引用
        self.assertIn("【引用只给文献】", prompt)
        self.assertIn("不要写成 [ref:K6]", prompt)
        self.assertIn("判据编号", prompt)


class TestExitGate(_FixtureBase):
    """v8.0.208 出口前仲裁门 + 优化队列 + 方案主报告篇幅上限 + 撰写规范。

    用户裁决 2026-12-03：「agent 仲裁作为出口前的审核，不达标则随意见退回，由自动优化继续修改。
    方案整体不超过 8 千字。」此前仲裁只在人工 `--arbitrate` 时跑、不进每日流程；方案 2.8–6.7 万字（不含空白），
    判官只看得到节选；`--repair --arbitral` 会拿早已解决的旧缺口去重研。
    """

    GAP = "S7 以 S6 前向引擎构造似然再与 S6 比较，属循环验证；改成独立于 S6 的观测模型 + 留出验证"

    @staticmethod
    def _pass(system, user, gaps=None, resolved=None):
        out = {"verdict": "pass", "scores": {k: 5 for k in arbiter._DIMS}, "gaps": gaps or [],
               "suggestions": [], "reason": "可开工"}
        if resolved is not None:
            out["resolved"] = resolved
        return out

    @staticmethod
    def _weak(gap, resolved=None):
        def fn(system, user):
            out = {"verdict": "weak", "scores": {k: 3 if k == "方案可操作" else 5 for k in arbiter._DIMS},
                   "gaps": [gap], "reason": "方案可操作有一处不满足"}
            if resolved is not None:
                out["resolved"] = resolved
            return out
        return fn

    def _resolved(self, gap):
        return [{"gap": gap, "status": "resolved", "note": "S7 已改成独立验证"}]

    def _pkg(self, slug: str) -> str:
        """机械全过、还在 kickoff 的包（每个 slug 一份，问题文本各不相同，过新颖性硬门）。"""
        tid = self._register(title=f"出口门课题 {slug}", problem=f"{slug} 课题：能否用圆偏振太赫兹调控反铁磁畴",
                             slug=slug)["topic_id"]
        res = _legacy_dive(tid, runner=self._mock_runner(tid))
        self.assertFalse(res["gaps"], res)
        assemble.assemble_report(tid)
        return tid

    def _scheme(self, tid: str) -> Path:
        return Path(tstate.topic_dir(tid)) / "03_scheme" / "scheme.md"

    # ---------------------------------------------------------------- 出口门
    def test_gate_pass_promotes_and_records_a_report(self):
        tid = self._pkg("gate-pass")
        seen = []

        def judge(system, user):
            seen.append((system, user))
            return self._pass(system, user)
        chk = acceptance.check_topic(tid, gate=True, llm_fn=judge)
        self.assertTrue(chk["verdict"]["passed"] and chk["verdict"]["exit_passed"], chk)
        self.assertEqual(chk["verdict"]["arbitration"]["verdict"], "pass")
        self.assertNotIn("returned", chk)
        rec = tstate.get_topic(tstate.load_state(), tid)
        self.assertEqual(rec["stage"], "ready")
        self.assertEqual((rec["arbitral_gaps"], rec["arbitration"]["verdict"]), ([], "pass"))
        self.assertIn("出口仲裁 pass", (Path(tstate.topic_dir(tid)) / "topic-card.md").read_text(encoding="utf-8"))
        reports = list((self.root / "_audit").glob("arbiter-*.json"))
        self.assertEqual(len(reports), 1, "出口仲裁落报告——带记忆复审以它为准")
        self.assertEqual(json.loads(reports[0].read_text(encoding="utf-8"))["arbiter_version"], "v3")
        system, user = seen[0]
        self.assertIn("出口验收 agent（唯一评判 agent）", system)
        self.assertIn("【方案全文】", user, "限内的方案给判官看全文")
        self.assertIn("【评分口径】", system)
        self.assertIn("pass 才放行", system)

    def test_gate_weak_returns_the_package_with_opinions(self):
        tid = self._pkg("gate-weak")
        chk = acceptance.check_topic(tid, gate=True, llm_fn=self._weak(self.GAP))
        self.assertTrue(chk["returned"] and not chk.get("held"), chk)
        self.assertTrue(chk["verdict"]["passed"], "机械验收是过的")
        self.assertFalse(chk["verdict"]["exit_passed"])
        rec = tstate.get_topic(tstate.load_state(), tid)
        self.assertEqual(rec["stage"], "kickoff", "不过仲裁不晋级")
        self.assertEqual(rec["arbitral_gaps"], [self.GAP], "意见原样落状态")
        self.assertEqual(rec["arbitration"]["verdict"], "weak")
        self.assertFalse(rec.get("needs_human"))
        card = (Path(tstate.topic_dir(tid)) / "topic-card.md").read_text(encoding="utf-8")
        self.assertIn("出口仲裁 weak：退回修改（1 条意见）→ 进入优化队列", card)
        self.assertTrue(rec.get("optimize_queued_at") and acceptance.in_opt_queue(tid), "退回 = 入优化队列")
        kc = json.loads((Path(tstate.topic_dir(tid)) / "kickoff-check.json").read_text(encoding="utf-8"))
        self.assertEqual(kc["arbitration"]["verdict"], "weak")
        # 稿子没改过：再查一次沿用记录在案的退回结论，不重复调判官
        seen2 = []
        chk1 = acceptance.check_topic(tid, gate=True, llm_fn=lambda s, u: seen2.append(1) or self._pass(s, u))
        self.assertEqual((seen2, chk1["returned"], chk1["verdict"]["arbitration"].get("recorded")), ([], True, True))
        q = daily.queue_head(2)
        self.assertEqual((q[0]["topic_id"], q[0]["why"]), (tid, "仲裁退回待修"), "被退回的包次日续修")
        # 干跑：同样调判官，但不落盘、不写状态
        tid2 = self._pkg("gate-dry")
        chk2 = acceptance.check_topic(tid2, dry_run=True, gate=True, llm_fn=self._weak(self.GAP))
        self.assertTrue(chk2["returned"] and chk2["dry_run"])
        self.assertEqual(tstate.get_topic(tstate.load_state(), tid2).get("arbitral_gaps"), None, "dry-run 不写状态")

    def test_recorded_pass_is_reused_so_a_transient_judge_failure_cannot_downgrade_it(self):
        """已 pass 且文本未改：不重审；接口偶发失败也不许把「达标」写成「未判」（v8.0.209）。"""
        tid = self._pkg("gate-pass-reuse")
        seen = []
        first = acceptance.arbitrate_for_exit(tid, gate=True, llm_fn=lambda s, u: seen.append(1) or self._pass(s, u))
        acceptance.record_arbitration(tid, first)
        self.assertEqual((seen, first["verdict"], first.get("recorded")), ([1], "pass", None))
        second = acceptance.arbitrate_for_exit(tid, gate=True, llm_fn=lambda s, u: seen.append(1) or self._weak(self.GAP)(s, u))
        self.assertEqual((seen, second["verdict"], second.get("recorded")), ([1], "pass", True), "稿子没改过 → 不调判官，沿用 pass")
        # 状态被一次「未判」覆盖之后（2026-12-03 夜里限流的情形），沿用的仍是记录在案的 pass
        acceptance.record_arbitration(tid, {"verdict": "unjudged", "reason": "所有 Provider 均失败"})
        rec = tstate.get_topic(tstate.load_state(), tid)
        self.assertEqual(rec["arbitration"]["verdict"], "pass", "未判不得覆盖已确认 pass")
        self.assertEqual(rec["last_arbitration_attempt"]["verdict"], "unjudged")
        third = acceptance.arbitrate_for_exit(tid, gate=True, llm_fn=lambda s, u: seen.append(1) or self._weak(self.GAP)(s, u))
        self.assertEqual((seen, third["verdict"]), ([1], "pass"))
        # 文本改了 → digest 变了 → 照常送审
        self._touch_scheme(tid, "writer", 1)
        fourth = acceptance.arbitrate_for_exit(tid, gate=True, llm_fn=lambda s, u: seen.append(1) or self._weak(self.GAP)(s, u))
        self.assertEqual((seen, fourth["verdict"]), ([1, 1], "weak"))

    def test_gate_unjudged_holds_and_gate_off_keeps_old_behavior(self):
        tid = self._pkg("gate-unj")
        boom = lambda s, u: (_ for _ in ()).throw(RuntimeError("接口抖动"))   # noqa: E731
        chk = acceptance.check_topic(tid, gate=True, llm_fn=boom)
        self.assertTrue(chk["held"] and not chk.get("returned"), chk)
        rec = tstate.get_topic(tstate.load_state(), tid)
        self.assertEqual(rec["stage"], "kickoff", "未判不许带着没审的包晋级")
        self.assertNotIn("arbitration", rec, "未判只记尝试，不覆盖已确认语义结论")
        self.assertEqual(rec.get("arbitral_gaps", []), [], "未判没有意见可修")
        self.assertEqual(rec["last_arbitration_attempt"]["verdict"], "unjudged")
        q = daily.queue_head(2)
        self.assertEqual((q[0]["topic_id"], q[0]["why"]), (tid, "待出口仲裁"), "下次运行重试仲裁")
        # 门关着：不调判官，机械全过即晋级（回归保险丝下的原行为）
        tid2 = self._pkg("gate-off")
        chk2 = acceptance.check_topic(tid2, gate=False, llm_fn=boom)
        self.assertEqual(tstate.get_topic(tstate.load_state(), tid2)["stage"], "ready")
        self.assertNotIn("arbitration", chk2["verdict"])
        self.assertTrue(chk2["verdict"]["exit_passed"])
        tid3 = self._pkg("gate-fuse")
        acceptance.check_topic(tid3, llm_fn=boom)                    # 夹具置位了 LINSAI_NO_LLM：缺省跳过
        self.assertEqual(tstate.get_topic(tstate.load_state(), tid3)["stage"], "ready")
        self.assertFalse(arbiter.exit_gate_on(None), "保险丝置位 → 门关")
        self.assertTrue(arbiter.exit_gate_on(True), "显式打开优先")
        with mock.patch.dict(os.environ, {"LINSAI_NO_LLM": "", "LINSAI_NO_HERMES": ""}), \
                mock.patch("common.load_json", return_value={"arbitral_gate": True}):
            self.assertTrue(arbiter.exit_gate_on(None), "生产进程按配置，缺省开")
        with mock.patch.dict(os.environ, {"LINSAI_NO_LLM": "", "LINSAI_NO_HERMES": ""}), \
                mock.patch("common.load_json", return_value={"arbitral_gate": False}):
            self.assertFalse(arbiter.exit_gate_on(None), "配置可一键关")

    def test_unjudged_preserves_existing_weak_state_and_queue(self):
        tid = self._pkg("gate-unj-preserve")
        acceptance.check_topic(tid, gate=True, llm_fn=self._weak(self.GAP))
        with tstate.state_lock():
            data = tstate.load_state()
            tstate.upsert_topic(data, tid, {"arbitral_repair_counts": 2})
            tstate.save_state(data)
        before = tstate.get_topic(tstate.load_state(), tid)
        acceptance.record_arbitration(tid, {"verdict": "unjudged", "reason": "HTTP 429"})
        after = tstate.get_topic(tstate.load_state(), tid)
        self.assertEqual(after["arbitration"], before["arbitration"])
        self.assertEqual(after["arbitral_gaps"], before["arbitral_gaps"])
        self.assertEqual(after["optimize_queued_at"], before["optimize_queued_at"])
        self.assertEqual(after["arbitral_repair_counts"], 2)
        self.assertEqual(after["last_arbitration_attempt"]["verdict"], "unjudged")
        self.assertEqual(daily.queue_head(1)[0]["why"], "仲裁退回待修")

    def test_unjudged_streak_escalates_to_needs_human(self):
        """v9.0.4 用户裁决「挂起等人」：连续 N 次未判 → needs_human，不再空耗配额。

        v9.0.27（用户要求「不要有阻塞」）：只对**非暂时性**的未判计次——判官没启用 / 输出不可解析 /
        课题目录不存在这类要人处理的情况照旧挂起；接口抖动（HTTP 429、超时、断网）不算，包留在
        队列里下一跑重试，不再因为 provider 抖了一天就被挂给人。
        """
        tid = self._pkg("gate-unj-streak")
        with tstate.state_lock():
            d = tstate.load_state()
            tstate.upsert_topic(d, tid, {"unjudged_streak": 2})
            tstate.save_state(d)
        acceptance.record_arbitration(tid, {"verdict": "unjudged", "reason": "判官输出不可解析"})
        rec = tstate.get_topic(tstate.load_state(), tid)
        self.assertEqual(rec["unjudged_streak"], 3)
        self.assertTrue(rec["needs_human"], "连续 3 次未判须挂起等人")
        self.assertTrue(rec.get("unjudged_exhausted"))

    def test_transient_unjudged_does_not_escalate(self):
        tid = self._pkg("gate-unj-transient")
        with tstate.state_lock():
            d = tstate.load_state()
            tstate.upsert_topic(d, tid, {"unjudged_streak": 2})
            tstate.save_state(d)
        for reason in ("HTTP 429", "仲裁失败: LLM 调用失败: 网络错误: <urlopen error [Errno 8]>",
                       "仲裁失败: 接口超时"):
            acceptance.record_arbitration(tid, {"verdict": "unjudged", "reason": reason})
        rec = tstate.get_topic(tstate.load_state(), tid)
        self.assertEqual(rec.get("unjudged_streak"), 2, "暂时性未判不累计")
        self.assertFalse(rec.get("needs_human"), "接口抖动不得把包挂给人")
        self.assertEqual(rec.get("unjudged_transient"), 3)

    def test_unjudged_streak_resets_on_real_verdict(self):
        tid = self._pkg("gate-unj-reset")
        with tstate.state_lock():
            d = tstate.load_state()
            tstate.upsert_topic(d, tid, {"unjudged_streak": 2, "needs_human": True})
            tstate.save_state(d)
        acceptance.record_arbitration(tid, {"verdict": "pass", "digest": "x"})
        rec = tstate.get_topic(tstate.load_state(), tid)
        self.assertEqual(rec["unjudged_streak"], 0)
        self.assertNotIn("unjudged_exhausted", rec)

    def test_transient_repair_failure_does_not_consume_a_round(self):
        tid = self._pkg("gate-transient")
        acceptance.check_topic(tid, gate=True, llm_fn=self._weak(self.GAP))
        scheme = self._scheme(tid)
        original = scheme.read_text(encoding="utf-8")
        calls = []
        def runner(profile, prompt, timeout=900):
            calls.append(profile)
            return {"success": False, "error": "API 错误特征命中: HTTP 429", "elapsed_s": 0.1}
        res = gap_repair.arbitral_repair(tid, runner=runner)
        self.assertFalse(res["ok"])
        self.assertTrue(res["transient"] and not res["counted"], res)
        self.assertEqual(calls, ["writer"])
        self.assertEqual(scheme.read_text(encoding="utf-8"), original, "原稿移回")
        rec = tstate.get_topic(tstate.load_state(), tid)
        self.assertEqual(rec["arbitral_repair_counts"], 0)
        self.assertEqual(rec["arbitral_gaps"], [self.GAP])
        self.assertTrue(rec.get("optimize_queued_at"))

    def test_unchanged_repair_is_not_counted_or_repeated(self):
        tid = self._pkg("gate-unchanged")
        acceptance.check_topic(tid, gate=True, llm_fn=self._weak(self.GAP))
        scheme = self._scheme(tid)
        original = scheme.read_text(encoding="utf-8")
        def runner(profile, prompt, timeout=900):
            scheme.write_text(original, encoding="utf-8")
            return {"success": True, "output": "ok", "error": "", "elapsed_s": 0.1}
        first = gap_repair.arbitral_repair(tid, runner=runner)
        self.assertTrue(first["unchanged"] and not first["counted"], first)
        self.assertEqual(tstate.get_topic(tstate.load_state(), tid)["arbitral_repair_counts"], 0)
        calls = []
        def must_not_run(profile, prompt, timeout=900):
            calls.append(profile)
            raise AssertionError("同一文本不应重复调用 agent")
        second = gap_repair.arbitral_repair(tid, runner=must_not_run)
        self.assertTrue(second["unchanged"] and second["nothing"], second)
        self.assertEqual(calls, [])

    def test_exit_review_stops_when_repair_leaves_digest_unchanged(self):
        from topic_pipeline import exit_review
        tid = self._pkg("gate-exit-unchanged")
        chk = acceptance.check_topic(tid, gate=True, llm_fn=self._weak(self.GAP))
        judge = mock.Mock(side_effect=AssertionError("文本未变化不得重复送审"))
        with mock.patch.object(gap_repair, "arbitral_repair", return_value={"ok": True, "counted": True}):
            chk, log = exit_review.fix_until_pass(tid, chk, gate=True, llm_fn=judge)
        self.assertTrue(log["arbitral"][0]["unchanged"], log)
        judge.assert_not_called()
        self.assertTrue(chk["returned"])

    # ---------------------------------------------------------------- 优化队列
    def test_returned_package_is_queued_and_one_optimization_round_passes(self):
        from topic_pipeline import exit_review
        tid = self._pkg("loop-ok")
        seen, prompts = [], []
        base = self._mock_runner(tid)

        def runner(profile, prompt, timeout=900):
            prompts.append((profile, prompt))
            r = base(profile, prompt, timeout)
            self._touch_scheme(tid, profile, len(prompts))
            return r

        def judge(system, user):
            seen.append(user)
            if len(seen) == 1:
                return self._weak(self.GAP)(system, user)
            return self._pass(system, user, resolved=self._resolved(self.GAP))
        chk = acceptance.check_topic(tid, gate=True, llm_fn=judge)
        self.assertTrue(chk["returned"] and acceptance.in_opt_queue(tid))
        chk, log = exit_review.fix_until_pass(tid, chk, runner=runner, gate=True, llm_fn=judge, count_failures=True)
        self.assertTrue(chk["verdict"]["exit_passed"], chk)
        self.assertFalse(chk["fix"]["queued"] or acceptance.in_opt_queue(tid), "放行 = 出队")
        self.assertNotIn("optimize_queued_at", tstate.get_topic(tstate.load_state(), tid))
        self.assertEqual(tstate.get_topic(tstate.load_state(), tid)["stage"], "ready")
        self.assertEqual([p for p, _ in prompts], ["writer"], "只重研方案分解，不动背景与问题定位")
        note = prompts[0][1]
        self.assertIn(self.GAP, note, "意见原文进重研提示词")
        self.assertIn("出口仲裁未通过", note)
        self.assertIn("≤ 8000 字", note, "退回重研也要守方案篇幅上限")
        self.assertIn("最小必要修改", note)
        self.assertEqual(len(log["arbitral"]), 1)
        self.assertEqual(tstate.get_topic(tstate.load_state(), tid)["arbitral_repair_counts"], 1)
        self.assertTrue(list((Path(tstate.topic_dir(tid)) / "_attempts").glob("*/03_scheme/scheme.md")), "原稿归档")
        self.assertIn("必查项", seen[1], "第二轮带着上一轮的意见逐条裁定")
        self.assertEqual(tstate.get_topic(tstate.load_state(), tid)["arbitral_gaps"], [], "放行后没有待修意见")

    def test_loop_parks_the_package_when_opinions_survive_the_limit(self):
        from topic_pipeline import exit_review
        tid = self._pkg("loop-cap")
        still = self._weak(self.GAP, resolved=[{"gap": self.GAP, "status": "open", "note": "原段落未改"}])
        chk = acceptance.check_topic(tid, gate=True, llm_fn=still)
        prompts = []
        base = self._mock_runner(tid)

        def runner(profile, prompt, timeout=900):
            prompts.append(profile)
            r = base(profile, prompt, timeout)
            self._touch_scheme(tid, profile, len(prompts))
            return r
        with mock.patch.object(gap_repair, "arbitral_repair_limit", return_value=1):
            chk, log = exit_review.fix_until_pass(tid, chk, runner=runner, gate=True, llm_fn=still, count_failures=True)
            self.assertTrue(chk["returned"] and chk["fix"]["queued"], "本次 1 轮没过：留在优化队列")
            self.assertFalse(log["exhausted"] or tstate.get_topic(tstate.load_state(), tid).get("needs_human"))
            self.assertEqual(len(log["arbitral"]), 1, "自动流程每个包每次至多 1 轮")
            chk, log = exit_review.fix_until_pass(tid, chk, runner=runner, gate=True, llm_fn=still, count_failures=True)
        self.assertTrue(log["exhausted"] and chk["returned"])
        self.assertEqual(prompts, ["writer"], "计次上限 1：只重研一次；下一次运行发现计满，不再重研")
        rec = tstate.get_topic(tstate.load_state(), tid)
        self.assertEqual(rec["stage"], "kickoff")
        self.assertTrue(rec["needs_human"] and rec["arbitral_exhausted"], "修满仍不过 → 出队、等人裁决")
        self.assertEqual(rec["arbitral_repair_counts"], 1)
        self.assertFalse(acceptance.in_opt_queue(tid), "计满出队（意见仍留在状态里供人看）")
        self.assertNotIn("optimize_queued_at", rec)
        self.assertIn("needs_human", (Path(tstate.topic_dir(tid)) / "topic-card.md").read_text(encoding="utf-8"))
        self.assertEqual([i for i in daily.queue_head(5) if i["topic_id"] == tid], [], "挂起后不再进每日队列")
        # 一次机械缺口不许把「仲裁计次用满」的挂起清掉（needs_human 只置不清）
        (Path(tstate.topic_dir(tid)) / "03_scheme" / "kb-methods-pack.md").unlink()
        acceptance.check_topic(tid, count_failures=True)
        self.assertTrue(tstate.get_topic(tstate.load_state(), tid)["needs_human"])
        # 人要修的：--repair 不受计次约束，放行后清挂起
        import contextlib
        import io
        from topic_pipeline import cli
        gap_repair.heal_orphan_archive(Path(tstate.topic_dir(tid)))
        good = self._pass
        with mock.patch.object(deep_research, "run_hermes", self._mock_runner(tid)), \
                mock.patch.object(acceptance, "arbitrate_for_exit", side_effect=lambda topic_id, gate=None, llm_fn=None, dry_run=False: self._fake_arbitration(topic_id, good, self.GAP)), \
                mock.patch.object(exit_review, "gate_on", return_value=True), \
                mock.patch.object(snapshot, "commit_topics", return_value={"ok": True, "files": []}), \
                contextlib.redirect_stdout(io.StringIO()):
            rc = cli._repair_one(tid, dry_run=False)
        self.assertEqual(rc, 0)
        rec = tstate.get_topic(tstate.load_state(), tid)
        self.assertEqual(rec["stage"], "ready")
        self.assertFalse(rec["needs_human"] or rec.get("arbitral_exhausted"))

    def _fake_arbitration(self, topic_id, reply, prior_gap):
        """在保险丝置位的测试进程里跑一次「真」仲裁：落报告，第二轮起对旧缺口裁定已解决。"""
        def judge(system, user):
            out = reply(system, user)
            if "必查项" in system + user and "resolved" not in out:
                out["resolved"] = self._resolved(prior_gap)
            return out
        run = arbiter.arbitrate_all([topic_id], llm_fn=judge)
        r = run["results"][0]
        return {"verdict": r["verdict"], "scores": r["scores"], "gaps": r["gaps"], "reason": r["reason"],
                "digest": r["digest"], "report": run["report_file"]}

    def test_daily_runs_the_gate_and_the_loop(self):
        tid = self._register(slug="daily-gate")["topic_id"]
        seen, prompts = [], []
        base = self._mock_runner(tid)

        def runner(profile, prompt, timeout=900):
            prompts.append(profile)
            r = base(profile, prompt, timeout)
            self._touch_scheme(tid, profile, len(prompts))
            return r

        def judge(system, user):
            seen.append(1)
            if len(seen) == 1:
                return self._weak(self.GAP)(system, user)
            return self._pass(system, user, resolved=self._resolved(self.GAP))
        out = daily.run_daily(runner=runner, llm_fn=judge, gate=True)
        r = out["results"][0]
        self.assertTrue(r["check"]["passed"] and r["check"]["exit_passed"], r)
        self.assertEqual(r["check"]["arbitration"]["verdict"], "pass")
        self.assertIn("✓ 全过（仲裁退回 → 带意见重研 1 次 → 仲裁 pass）", out["summary"])
        self.assertEqual(prompts, ["researcher", "analyst", "writer", "writer", "writer", "writer"])
        self.assertEqual(tstate.get_topic(tstate.load_state(), tid)["stage"], "ready")
        self.assertEqual(tstate.get_topic(tstate.load_state(), tid)["arbitral_repair_counts"], 1)

    def test_daily_continues_a_returned_package_before_new_candidates(self):
        tid = self._pkg("cont-pending")
        acceptance.check_topic(tid, gate=True, llm_fn=self._weak(self.GAP))
        other = self._register(title="另一个课题", problem="另一个课题：二维材料声子谱的第一性原理计算流程", slug="cont-new")
        self.assertTrue(other["registered"], other)
        prompts, seen = [], []
        base = self._mock_runner(tid)

        def runner(profile, prompt, timeout=900):
            prompts.append(profile)
            r = base(profile, prompt, timeout)
            self._touch_scheme(tid, profile, len(prompts))
            return r

        def judge(system, user):
            seen.append(1)
            return self._pass(system, user, resolved=self._resolved(self.GAP))
        # v9.0.27：关掉「墙时还够就继续取下一个」（daily_fill_budget）——本用例单测「在途优先」，
        # 补位会把新候选也拉进同一跑，prompts 里多出 researcher。
        with mock.patch.object(daily, "_config", return_value={"daily_fill_budget": False}):
            out = daily.run_daily(runner=runner, llm_fn=judge, gate=True)
        self.assertEqual(out["results"][0]["topic_id"], tid, "在途的排在新候选前面")
        self.assertEqual(out["results"][0]["why"], "仲裁退回待修")
        self.assertEqual(prompts, ["writer"], "三步产物齐全：不空跑深研")
        self.assertEqual(len(seen), 1, "不对没改过的文本先仲裁一次")
        self.assertEqual(tstate.get_topic(tstate.load_state(), tid)["stage"], "ready")

    def test_ready_rework_queue_does_not_crash(self):
        """v9.0.19：ready 返工分支漏 import Path → NameError，--daily 一跑到返工列就崩。

        2026-12-07 实测：12-04 10:10 之后 cron 停摆，v9.0.7（12-05）引入的这段代码一直没跑到；
        12-06 恢复 cron 后 `--daily` 的第一步 queue_head 就炸（NameError: name 'Path' is not defined），
        而当天 09:30 的每日 worker 即将触发。修复：daily.py 补 `from pathlib import Path`。
        本用例守住这条：ready 里有被判 weak 的包时，queue_head(limit, ready_limit>0) 必须能选出它。
        """
        tid = self._pkg("ready-rework")
        # 把它推到 ready 并留一条 weak 的仲裁记录（内容不改 → 判官结论应过期）
        acceptance.check_topic(tid, gate=True, llm_fn=self._weak(self.GAP))
        with tstate.state_lock():
            d = tstate.load_state()
            tstate.upsert_topic(d, tid, {"stage": "ready", "arbitral_gaps": [self.GAP]})
            tstate.save_state(d)
        q = daily.queue_head(1, ready_limit=1)          # 这一行此前抛 NameError
        ids = [x["topic_id"] for x in q]
        self.assertTrue(tid in ids, f"ready 返工包应进每日队列：{ids}")
        why = [x["why"] for x in q if x["topic_id"] == tid][0]
        self.assertTrue(why.startswith("返工"), why)

    def test_queue_continues_in_flight_packages_first(self):
        tid = self._pkg("queue-pend")
        with tstate.state_lock():
            d = tstate.load_state()
            tstate.upsert_topic(d, tid, {"arbitral_gaps": ["意见"]})
            tstate.save_state(d)
        other = self._register(title="排队候选", problem="排队候选：能否用飞秒脉冲探测莫尔超晶格的能带重构", slug="queue-new")
        q = daily.queue_head(2)
        self.assertEqual([x["topic_id"] for x in q], [tid, other["topic_id"]])
        self.assertEqual(q[0]["why"], "仲裁退回待修")
        with tstate.state_lock():
            d = tstate.load_state()
            tstate.upsert_topic(d, tid, {"arbitral_gaps": [], "deep_dive_gaps": ["background"]})
            tstate.save_state(d)
        self.assertEqual(daily.queue_head(1)[0]["why"], "深研缺口 background", "API 错误断在半路的包同样优先续研")

    def test_daily_reports_agent_failure_instead_of_ok(self):
        import contextlib
        import io
        from topic_pipeline import cli
        tid = self._register(slug="api-dead")["topic_id"]

        def runner(profile, prompt, timeout=900):
            return {"success": False, "error": "API 错误特征命中: API call failed", "elapsed_s": 1.0}
        out = daily.run_daily(runner=runner)
        self.assertEqual(out["run_failed"][0]["topic_id"], tid)
        self.assertIn("✗ 深研未产出: background", out["summary"])
        buf = io.StringIO()
        with mock.patch.object(daily, "run_daily", return_value=out), contextlib.redirect_stdout(buf):
            rc = cli.main(["--daily"])
        self.assertEqual(rc, 1, "agent 运行出错不得以 0 退出——此前 cron 状态显示 ok，产出是零")
        self.assertIn("agent 运行出错", buf.getvalue())
        self.assertEqual(daily.queue_head(3)[0]["topic_id"], tid, "失败的包第二天排在最前面续研")

    # ---------------------------------------------------------------- 旧缺口漏洞
    def test_arbitral_gaps_follow_the_latest_record_not_the_last_failure(self):
        tid = self._pkg("latest")
        self._arb_pass(tid, self._weak(self.GAP))
        self.assertEqual(gap_repair.arbitral_gaps(tid)["open"], [self.GAP])
        self._arb_pass(tid, lambda s, u: self._pass(s, u, resolved=self._resolved(self.GAP)))
        self.assertEqual(gap_repair.arbitral_gaps(tid)["open"], [], "已 pass 的包没有待修意见")
        self.assertEqual(gap_repair.arbitral_note(tid, "scheme"), "")

    # ---------------------------------------------------------------- 方案篇幅上限
    def test_g3_is_a_hard_limit_with_a_shrink_path(self):
        from topic_pipeline import overview
        tid = self._pkg("g3")
        v = acceptance.check_topic(tid, dry_run=True)["verdict"]
        self.assertEqual(len(v["results"]), 13, "A1–A7 + G1–G4 + H1–H2（v9.0.19 加 G4 阈值不重抄）")
        self.assertEqual([r["code"] for r in v["results"] if not r["passed"]], [])
        sch = self._scheme(tid)
        sch.write_text(sch.read_text(encoding="utf-8") + "\n" + "推导细节。" * 2000, encoding="utf-8")   # 一万字
        v = acceptance.check_topic(tid, dry_run=True)["verdict"]
        g3 = next(r for r in v["results"] if r["code"] == "G3")
        self.assertFalse(g3["passed"])
        self.assertIn("字 > 8000 字上限", g3["gaps"][0])
        self.assertFalse(v["passed"])
        tdir = Path(tstate.topic_dir(tid))
        p = gap_repair.plan(tdir, {}, verdict={"results": v["results"]})
        self.assertEqual(p["research"], ["scheme"], "超限 → 整理成主报告 + 补充材料")
        arch = Path("/x/_attempts/T/03_scheme/scheme.md")
        note = gap_repair.gap_note("scheme", p, tdir, archived_scheme=arch)
        self.assertIn("去冗余，不是压字数", note)
        self.assertIn(str(arch), note)
        self.assertIn("不合并步骤、不删步骤、不删判据", note)
        # 机械不过的包留在 kickoff；放进已产出后总览把它列进「不达标」并写清怎么修
        tstate.transition(tid, "ready", "测试：放进已产出")
        self._arb_pass(tid)
        text = overview.render(overview.collect())
        self.assertIn("字，超出 8000 字上限", text)
        self.assertIn("整理成主报告 + 补充材料", text, "总览写清怎么修")
        self.assertIn("细节移入补充材料", text)
        self.assertEqual([r["code"] for r in overview.collect()["ready"][0]["failed"]], ["G3"])

    def test_shrink_repair_brings_the_scheme_back_within_the_limit(self):
        tid = self._pkg("g3-fix")
        sch = self._scheme(tid)
        sch.write_text(sch.read_text(encoding="utf-8") + "\n" + "推导细节。" * 2000, encoding="utf-8")
        assemble.assemble_report(tid)
        prompts = []
        base = self._mock_runner(tid)

        def runner(profile, prompt, timeout=900):
            prompts.append(prompt)
            return base(profile, prompt, timeout)
        v = acceptance.check_topic(tid, dry_run=True)["verdict"]
        res = gap_repair.auto_repair(tid, runner=runner, force=True, verdict=v)
        self.assertTrue(res["acted"], res)
        self.assertEqual([(x["step"], x["codes"]) for x in res["research"]], [("scheme", "G3")])
        self.assertIn("去冗余，不是压字数", prompts[0])
        self.assertIn("_attempts/", prompts[0], "提示词指出归档的原稿")
        supp = Path(tstate.topic_dir(tid)) / "03_scheme" / "scheme-supplement.md"
        self.assertTrue(supp.exists(), "原稿全文转入补充材料（复制不删除）")
        self.assertIn("推导细节。" * 50, supp.read_text(encoding="utf-8"), "补充材料保留原稿细节")
        self.assertIn(str(supp), prompts[0], "提示词指出补充材料的位置")
        self.assertIn("只做下面三件事", prompts[0])
        self.assertIn("先把主报告的全部节写齐", prompts[0], "整理：先写齐，再按清单删")
        self.assertIn("限时 40 分钟", prompts[0], "整理长方案比常规重研多 15 分钟")
        self.assertIn("【现状——按这张表删】", prompts[0], "列出各节字数 / 预算，删起来有抓手")
        table = prompts[0].split("按这张表删", 1)[1]
        self.assertIn("前置要求 100", table[:900], "追加的推导细节落在最后一节（前置要求），清单点得到")
        self.assertIn("（超 ", table, "写明超了多少")
        assemble.assemble_report(tid)
        self.assertTrue(acceptance.check_topic(tid, dry_run=True, gate=False)["verdict"]["passed"])
        self.assertTrue(list((Path(tstate.topic_dir(tid)) / "_attempts").glob("*/03_scheme/scheme.md")), "超限的原稿归档，不删除")
        self.assertIn("03_scheme/scheme-supplement.md", (Path(tstate.topic_dir(tid)) / "00_README.md").read_text(encoding="utf-8"), "README 的文件地图列出补充材料")
        # 第二次整理：补充材料已在 → 不重写，只做修补（按清单删 / 补缺的节）
        sch.write_text(sch.read_text(encoding="utf-8") + "\n" + "推导细节。" * 2000, encoding="utf-8")
        assemble.assemble_report(tid)
        prompts2 = []
        v2 = acceptance.check_topic(tid, dry_run=True, gate=False)["verdict"]
        res2 = gap_repair.auto_repair(tid, runner=lambda p, q, t=900: prompts2.append(q) or base(p, q, t),
                                      force=True, verdict=v2)
        self.assertTrue(res2["acted"], res2)
        self.assertIn("只做修补", prompts2[0])
        self.assertIn("【现状——按这张表删】", prompts2[0])
        self.assertNotIn("只做下面三件事", prompts2[0])
        assemble.assemble_report(tid)
        self.assertTrue(acceptance.check_topic(tid, dry_run=True, gate=False)["verdict"]["passed"])
        self.assertTrue(arbiter.full_scheme_mode(Path(tstate.topic_dir(tid))), "压到限内 → 判官审全文")

    # ---------------------------------------------------------------- 判官：全文 + 评分口径
    def test_evidence_gives_the_judge_the_whole_scheme_within_the_limit(self):
        tid = self._pkg("ev-full")
        tdir = Path(tstate.topic_dir(tid))
        ev = arbiter.build_evidence(tdir)
        self.assertIn("【方案全文】", ev)
        self.assertIn("【问题定位全文】", ev)
        self.assertIn("## 前置要求", ev, "方案末尾的小节也在——节选形态下看不到")
        self.assertNotIn("【方案步骤】", ev)
        self.assertNotIn("（节选）", ev.split("【方案全文】", 1)[1])
        self.assertEqual(arbiter.arbitrate_topic(tid, llm_fn=self._pass, dry_run=True)["mode"], "full")
        self._scheme(tid).write_text(self._scheme(tid).read_text(encoding="utf-8") + "\n" + "推导细节。" * 2000, encoding="utf-8")
        assemble.assemble_report(tid)
        ev2 = arbiter.build_evidence(tdir)
        self.assertIn("【方案步骤】", ev2, "超限的存量稿仍走节选形态")
        self.assertLessEqual(len(ev2), arbiter._EVIDENCE_MAX + 200)
        self.assertEqual(arbiter.arbitrate_topic(tid, llm_fn=self._pass, dry_run=True)["mode"], "excerpt")

    def test_judge_sees_the_supplement_outline_not_its_full_text(self):
        tid = self._pkg("ev-supp")
        tdir = Path(tstate.topic_dir(tid))
        self.assertNotIn("【补充材料目录】", arbiter.build_evidence(tdir), "没有补充材料就不附目录")
        seen = []

        def judge(system, user):
            seen.append((system, user))
            return self._pass(system, user)
        supp = tdir / arbiter.SUPPLEMENT_REL
        supp.write_text(
            "# 方案补充材料\n\n## 七、参数溯源说明\n\nK11 的定义式。\n\n### S1 样品与基线参数表\n\n"
            "| 参数 | 值 |\n\n```text\n## 代码块里的井号不是标题\n```\n\n## " + "很长的节名\n\n" + "细节。" * 50,
            encoding="utf-8")
        ev = arbiter.build_evidence(tdir)
        self.assertIn("【补充材料目录】", ev)
        self.assertIn("- 七、参数溯源说明 · 8 字", ev)
        self.assertIn("  - S1 样品与基线参数表 · 19 字", ev, "子节缩进一级（代码块里的内容也计入字数）")
        self.assertNotIn("不是标题", ev, "代码块里的井号不算标题")
        self.assertNotIn("K11 的定义式", ev.split("【补充材料目录】", 1)[1], "只给目录，不给补充材料全文")
        out = arbiter.arbitrate_topic(tid, llm_fn=judge, dry_run=True)
        self.assertEqual((out["verdict"], out["mode"]), ("pass", "full"))
        system, user = seen[0]
        self.assertIn("【补充材料目录】", user)
        self.assertIn("补充材料只给目录", system, "交代判官：细节指向补充材料不算缺失")
        self.assertIn(arbiter.SUPPLEMENT_REL, ev)

    def test_digest_covers_the_supplement(self):
        tid = self._pkg("digest-supp")
        tdir = Path(tstate.topic_dir(tid))
        d0 = arbiter._scheme_digest(tdir)
        supp = tdir / arbiter.SUPPLEMENT_REL
        supp.write_text("# 方案补充材料\n\n## 七、参数溯源说明\n\nK11 的定义式。\n", encoding="utf-8")
        d1 = arbiter._scheme_digest(tdir)
        self.assertNotEqual(d0, d1, "有了补充材料：哈希要变")
        supp.write_text(supp.read_text(encoding="utf-8") + "\n补充一行。\n", encoding="utf-8")
        self.assertNotEqual(arbiter._scheme_digest(tdir), d1, "只改补充材料也算稿子改过——要重新送审")
        supp.unlink()
        self.assertEqual(arbiter._scheme_digest(tdir), d0, "没有补充材料时算法与此前一致")

    def test_verdict_cannot_exceed_the_judges_own_scores(self):
        tid = self._pkg("scores")
        full = {k: 5 for k in arbiter._DIMS}
        three = lambda s, u: {"verdict": "pass", "scores": {**full, "方法可复现": 3}, "gaps": [], "reason": "x"}   # noqa: E731
        two = lambda s, u: {"verdict": "pass", "scores": {**full, "方案可操作": 2}, "gaps": [], "reason": "x"}   # noqa: E731
        weak5 = lambda s, u: {"verdict": "weak", "scores": full, "gaps": ["建议"], "reason": "x"}   # noqa: E731
        pass4 = lambda s, u: {"verdict": "pass", "scores": {k: 4 for k in arbiter._DIMS}, "gaps": [], "reason": "x"}   # noqa: E731
        noscore = lambda s, u: {"verdict": "weak", "scores": {}, "gaps": ["x"], "reason": "x"}   # noqa: E731
        run = lambda fn: arbiter.arbitrate_topic(tid, llm_fn=fn, dry_run=True)["verdict"]   # noqa: E731
        self.assertEqual(run(three), "weak", "pass 的定义是五维均 ≥4")
        self.assertEqual(run(two), "fail")
        self.assertEqual(run(weak5), "weak", "只往下压，不往上抬")
        self.assertEqual(run(pass4), "pass")
        self.assertEqual(run(noscore), "weak", "分数缺失时不动 verdict")
        long_gap = "意见" * 300
        r = arbiter.arbitrate_topic(tid, llm_fn=self._weak(long_gap), dry_run=True)
        self.assertGreater(len(r["gaps"][0]), 160, "意见要写清位置 / 缺什么 / 怎么算解决，160 字不够")
        self.assertLessEqual(len(r["gaps"][0]), arbiter._GAP_MAX)

    def test_writer_and_judge_share_the_writing_standard(self):
        tid = self._register(slug="standard")["topic_id"]
        tdir = Path(tstate.topic_dir(tid))
        p = deep_research._prompt("scheme", tdir, {"title": "t", "problem": "p"})
        for s in ("【启动包撰写规范", "≤ 8000 字", "## 判据口径表", "闭环不循环", "【篇幅是结果，不是目标】",
                  "方案字数(不含空白)", "## 预期结果与成功图景", "### 结果分析与对照"):
            self.assertIn(s, p, s)
        self.assertNotIn("质量递进链", p, "v7 多轮优化环的技能节不再注入")
        p2 = deep_research._prompt("problem", tdir, {"title": "t", "problem": "p"})
        self.assertIn("【问题定位撰写规范", p2)
        self.assertIn("≤ 3000 字", p2)
        self.assertIn("先读背景材料", p2)
        seen = []
        arbiter.arbitrate_topic(tid, llm_fn=lambda s, u: seen.append(s) or self._pass(s, u), dry_run=True)
        system = seen[0]
        for s in ("出口验收 agent（唯一评判 agent）", "【评分口径】", "【不算缺陷", "【算缺陷】", "【意见的写法】", "suggestions", "循环验证"):
            self.assertIn(s, system, s)
        # 字数不是目的：判官有「规范简洁」一维，审的是冗余内容与写作风格
        self.assertIn("规范简洁", system)
        self.assertIn("推导过程与公式细节", system, "冗余清单进判官口径")
        self.assertIn("不是字数", system)
        self.assertIn('"规范简洁": n', system, "输出格式的分数含第六维")
        self.assertEqual(len(arbiter._DIMS), 6)
        self.assertIn("篇幅是结果", p)
        self.assertIn("不写什么：冗余内容", p)


class TestG4ThresholdRepetition(unittest.TestCase):
    """v9.0.19 G4 阈值不重抄（零 LLM）：同一判据阈值在受限节被反复抄写 → 不过。

    口径是量出来的：门槛放到「受限节出现 ≥1 次」会误伤 15/25 个包（前置要求的 ≥16GB、
    启动阅读路线每组 ≥2 条文献都是合法内容）；≥2 次拦 4/25、≥3 次只拦 1/25——
    所以阻塞线定 ≥3 次（不把已达标的包打成不达标），≥2 次的只给提示。
    """

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.tdir = Path(self._tmp.name)
        (self.tdir / "03_scheme").mkdir(parents=True)
        self.addCleanup(self._tmp.cleanup)

    def _scheme(self, body: str) -> None:
        (self.tdir / "03_scheme" / "scheme.md").write_text(body, encoding="utf-8")

    def test_threshold_repeated_three_times_in_restricted_section_fails(self):
        self._scheme(
            "# 方案主报告：某课题\n\n"
            "## 判据口径表\n\n| 编号 | 定义 | 阈值 | 出处 |\n| K1 | 残差 | ≤5% | [ref:x] |\n\n"
            "## S1 做某事\n\n**判据**：引 K1，残差须 ≤5% 方通过。\n\n"
            "## 里程碑与首月路线\n\n- M1：残差 ≤5% 视为达成。\n"
            "- M2：残差 ≤5% 复核。\n- M3：残差 ≤5% 归档。\n")
        r = acceptance.check_g4(self.tdir)
        self.assertFalse(r["passed"], r)
        self.assertTrue(any("<=5%" in g for g in r["gaps"]), r["gaps"])
        self.assertIn("里程碑", r["gaps"][0])

    def test_threshold_repeated_twice_is_hint_not_block(self):
        self._scheme(
            "# 方案主报告：某课题\n\n"
            "## 判据口径表\n\n| 编号 | 定义 | 阈值 | 出处 |\n| K1 | 残差 | ≤5% | [ref:x] |\n\n"
            "## S1 做某事\n\n**判据**：引 K1，残差须 ≤5% 方通过。\n\n"
            "## 里程碑与首月路线\n\n- M1：残差 ≤5% 视为达成。\n- M2：残差 ≤5% 复核。\n")
        r = acceptance.check_g4(self.tdir)
        self.assertTrue(r["passed"], r)
        self.assertEqual(r["evidence"]["hint_count"], 1, r["evidence"])

    def test_threshold_in_canonical_places_only_passes(self):
        """口径表 + 自己的步骤各引一次是合法的——规范要求步骤的判据行带一句量化通过条件。"""
        self._scheme(
            "# 方案主报告：某课题\n\n"
            "## 判据口径表\n\n| 编号 | 定义 | 阈值 | 出处 |\n| K1 | 残差 | ≤5% | [ref:x] |\n\n"
            "## S1 做某事\n\n**判据**：引 K1，残差须 ≤5% 方通过。\n\n"
            "## 里程碑与首月路线\n\n- M1：完成 S1。\n- M2：复核 K1。\n")
        r = acceptance.check_g4(self.tdir)
        self.assertTrue(r["passed"], r)
        self.assertEqual(r["gaps"], [])
        self.assertEqual(r["evidence"]["hint_count"], 0)

    def test_tooling_numbers_in_restricted_sections_are_not_thresholds(self):
        """前置要求里的算力 / 样品条件不是判据阈值，出现一次不该被记。"""
        self._scheme(
            "# 方案主报告：某课题\n\n"
            "## 判据口径表\n\n| 编号 | 定义 | 阈值 | 出处 |\n| K1 | 残差 | ≤5% | [ref:x] |\n\n"
            "## 前置要求\n\n- 内存 ≥16GB，磁盘 ≥2TB。\n")
        r = acceptance.check_g4(self.tdir)
        self.assertTrue(r["passed"], r)
        self.assertEqual(r["evidence"]["hint_count"], 0)


class TestG4DeliveryRepair(_FixtureBase):
    """v9.0.33：G4 点名 research-report.md 且是唯一缺口时，自动修复要走交付侧重研。

    背景（2026-12-23 实测 orbital-angular-momentum-20261222）：主报告「研究内容与目标」「特色与创新」
    里把同一阈值抄了 3 次，验收只挂 G4。gap_repair.plan 算出了 delivery_gaps，但 auto_repair 的
    「没有可自动修复的缺口」早退只看 research / zero_llm / missing_entries——交付侧那一支永远走不到。
    每日 worker 记下缺口即收尾，人工 --repair 走同一函数也修不了，再查两次就挂 needs_human。
    """

    def _g4_package(self, slug: str):
        """十三项只挂 G4 的包：新交付主报告的受限节里同一阈值出现 3 次。返回 (topic_id, 自检结果)。"""
        tid = self._register(title=f"交付侧重研课题 {slug}",
                             problem=f"{slug} 课题：涡旋光纵向场修正能否被谷圆二色直接分辨",
                             slug=slug)["topic_id"]
        res = _legacy_dive(tid, runner=self._mock_runner(tid))
        self.assertFalse(res["gaps"], res)
        tdir = Path(tstate.topic_dir(tid))
        (tdir / "research-report.md").write_text(
            "# 课题主报告\n\n"
            "## （一）立项依据与研究意义\n\n圆二色噪声本底要求修正幅度 ≤ 0.05 才可见。\n\n"
            "## （二）研究内容与目标\n\n修正幅度 ≤ 0.05 时进入可分辨区。\n\n"
            "## （三）研究方案与可行性\n\n按 K1 的判据执行。\n\n"
            "## （四）特色与创新点\n\n首次给出 ≤ 0.05 量级的修正。\n\n"
            "## （五）预期研究结果\n\n预期信号幅度约 0.1。\n", encoding="utf-8")
        (tdir / "research-report-supplement.md").write_text(
            "# 补充材料\n\n## 理论基座\n\n纵向场分量的定义式与数值实现。\n", encoding="utf-8")
        assemble.assemble_report(tid)
        v = acceptance.check_topic(tid, dry_run=True, gate=False)["verdict"]
        self.assertEqual([r["code"] for r in v["results"] if not r.get("passed")], ["G4"], v)
        return tid, v

    def test_g4_only_gap_reaches_the_delivery_side_repair(self):
        tid, v = self._g4_package("g4-only")
        # 干跑：不再报「没有可自动修复的缺口」
        res = gap_repair.auto_repair(tid, dry_run=True, verdict=v)
        self.assertNotIn("skipped", res, res)
        self.assertTrue(res.get("dry_run"), res)
        # 实修：旧稿归档 → 带意见重做主报告与补充材料；方案侧不动
        prompts = []
        base = self._mock_runner(tid)

        def runner(profile, prompt, timeout=900):
            prompts.append(prompt)
            return base(profile, prompt, timeout)
        tdir = Path(tstate.topic_dir(tid))
        res = gap_repair.auto_repair(tid, runner=runner, verdict=v)
        self.assertTrue(res["acted"], res)
        self.assertTrue(res["delivery"]["ok"], res)
        self.assertEqual(res["research"], [], "方案侧不动")
        self.assertIn("阈值 <=0.05", prompts[0], "缺口原文进提示词")
        self.assertIn("_attempts/", prompts[0], "交代上一稿在哪")
        self.assertTrue(list((tdir / "_attempts").glob("*/research-report.md")), "旧稿归档，不删除")
        self.assertTrue(list((tdir / "_attempts").glob("*/research-report-supplement.md")), "补充材料同样归档")
        assemble.assemble_report(tid)
        self.assertTrue(acceptance.check_topic(tid, dry_run=True, gate=False)["verdict"]["passed"])


class TestDedupeGuard(_FixtureBase):
    """v9.0.37：文献去重改写引用键之后，复检要看全部机械判据，不只 A4。

    2026-12-24 实况：solid-state-hhg-20261130 修复后标「达标」，全库复判却是 G3 不过——去重保留更长的键名
    （…-2026 → …-2026-dataset），方案主报告里的引用标记随之变长，从上限内涨到 8030 字；那一步只复检 A4。
    """

    def _pkg_with_duplicates(self, slug="dedupe-guard"):
        from topic_pipeline import dedupe
        tid = self._register(title="去重复检课题", slug=slug,
                             problem="去重复检课题：同号异名的两条文献能否并入一条")["topic_id"]
        _legacy_dive(tid, runner=self._mock_runner(tid))
        tdir = Path(tstate.topic_dir(tid))
        bib = tdir / "04_references" / "references.bib"
        bib.write_text(bib.read_text(encoding="utf-8")
                       + "@article{ai-topo-2026,\n  title={Demo D},\n  year={2026},\n  doi = {10.1000/demo-d},\n"
                         "  source = {KB页}\n}\n"
                       + "@article{ai-topo-2026-dataset,\n  title={Demo D},\n  year={2026},\n  doi = {10.1000/demo-d},\n"
                         "  source = {KB页}\n}\n", encoding="utf-8")
        sc = tdir / "03_scheme" / "scheme.md"
        sc.write_text(sc.read_text(encoding="utf-8")
                      + "\n\n## 附注\n\n训练集见 [ref:ai-topo-2026]，数据集见 [ref:ai-topo-2026-dataset]。\n",
                      encoding="utf-8")
        assemble.assemble_report(tid)
        self.assertTrue(acceptance.check_topic(tid, dry_run=True, gate=False)["verdict"]["passed"])
        self.assertEqual([m["keep"] for m in dedupe.dedupe_topic(tdir, dry_run=True, topic_id=tid)["plan"]],
                         ["ai-topo-2026-dataset"], "确实有一对要合并，保留的是更长的键")
        return tid, dedupe

    def test_dedupe_keeps_the_merge_when_nothing_new_fails(self):
        tid, dedupe = self._pkg_with_duplicates()
        tdir = Path(tstate.topic_dir(tid))
        res = dedupe.dedupe_topic(tdir, topic_id=tid)
        self.assertEqual([(m["keep"], m["drop"]) for m in res["merged"]], [("ai-topo-2026-dataset", "ai-topo-2026")])
        self.assertNotIn("rolled_back", res)
        text = (tdir / "03_scheme" / "scheme.md").read_text(encoding="utf-8")
        self.assertIn("训练集见 [ref:ai-topo-2026-dataset]，数据集见 [ref:ai-topo-2026-dataset]。", text)
        self.assertTrue(acceptance.check_topic(tid, dry_run=True, gate=False)["verdict"]["passed"], "合并后仍全过")

    def test_dedupe_rolls_back_when_another_check_breaks(self):
        tid, dedupe = self._pkg_with_duplicates(slug="dedupe-guard-b")
        tdir = Path(tstate.topic_dir(tid))
        bib = tdir / "04_references" / "references.bib"
        scheme = tdir / "03_scheme" / "scheme.md"
        before_scheme, before_bib = scheme.read_text(encoding="utf-8"), bib.read_text(encoding="utf-8")

        def g3_breaks_after_merge(topic_id, dry_run=False, **kw):
            # 被并入的那条还在文献库里 = 合并前，G3 过；不在了 = 合并后，G3 不过（模拟篇幅被变长的引用键撑过上限）
            gone = "@article{ai-topo-2026,\n" not in bib.read_text(encoding="utf-8")
            return {"success": True, "verdict": {"passed": not gone, "results": [{"code": "G3", "passed": not gone}]}}
        with mock.patch.object(acceptance, "check_topic", side_effect=g3_breaks_after_merge):
            res = dedupe.dedupe_topic(tdir, topic_id=tid)
        self.assertIn("G3 由过变不过", res.get("rolled_back", ""), res)
        self.assertEqual(res["merged"], [])
        self.assertEqual(scheme.read_text(encoding="utf-8"), before_scheme, "正文逐字放回")
        self.assertEqual(bib.read_text(encoding="utf-8"), before_bib, "文献库逐字放回")
        self.assertTrue(list((tdir / "_attempts").glob("*/04_references/references.bib")), "留底仍在")

    def test_without_topic_id_only_a4_is_guarded(self):
        tid, dedupe = self._pkg_with_duplicates(slug="dedupe-guard-c")
        with mock.patch.object(acceptance, "check_topic") as ct:      # 没给课题 ID：不做全量复判，只守 A4
            res = dedupe.dedupe_topic(Path(tstate.topic_dir(tid)))
        ct.assert_not_called()
        # 没给课题 ID 就不重组装报告：报告里还引着被并入的键，A4 由过变不过——走原有的 A4 回滚
        self.assertIn("A4 由过变不过", res.get("rolled_back", ""), res)


class TestRepairResumesInterrupted(_FixtureBase):
    """v9.0.38：人工修复（--repair）先续完被墙时掐断、标记「待续」的步骤。

    2026-12-24 实况：general-high-harmonic-generation-20261222 的补充材料步被墙时掐断，当晚 --repair all
    只修机械缺口就把它放行到 ready——十三项不查两份交付，包缺着补充材料（监控报「新交付不齐」）。
    """

    def _interrupted_pkg(self, slug="resume-a"):
        """四步产物齐全、补充材料被墙时掐断（标记待续）的包。"""
        tid = self._register(title="续研测试课题", slug=slug,
                             problem="续研测试课题：补充材料被墙时掐断后能否续完再放行")["topic_id"]
        runner = self._mock_runner(tid)

        def through_report(profile, prompt, timeout=900):
            return "B5 补充材料撰写" in prompt and {"success": True, "output": "", "error": "", "elapsed_s": 0.1} \
                or runner(profile, prompt, timeout)
        _legacy_dive(tid, runner=through_report)
        deep_research.deep_dive(tid, steps=["report"], runner=through_report)
        tdir = Path(tstate.topic_dir(tid))
        self.assertTrue((tdir / "research-report.md").exists())
        self.assertFalse((tdir / "research-report-supplement.md").exists())
        assemble.assemble_report(tid)
        with tstate.state_lock():
            data = tstate.load_state()
            tstate.upsert_topic(data, tid, {"deep_dive_interrupted": {
                "at": "2026-12-23T08:21:37Z", "reason": "墙内预算用尽", "pid": os.getpid(),
                "pending": ["supplement"], "ran": 4}})
            tstate.save_state(data)
        return tid

    def test_repair_resumes_the_pending_step_before_judging(self):
        tid = self._interrupted_pkg()
        seen = []
        base = self._mock_runner(tid)

        def runner(profile, prompt, timeout=900):
            seen.append(prompt)
            return base(profile, prompt, timeout)
        import io
        from topic_pipeline import cli
        with mock.patch.object(deep_research, "run_hermes", runner), \
                mock.patch.object(snapshot, "commit_topics", return_value={"ok": True, "files": []}), \
                contextlib.redirect_stdout(io.StringIO()) as buf:
            rc = cli._repair_one(tid, dry_run=False)
        self.assertEqual(rc, 0, buf.getvalue())
        self.assertEqual(len(seen), 1, "只续做缺的那一步")
        self.assertIn("B5 补充材料撰写", seen[0])
        tdir = Path(tstate.topic_dir(tid))
        self.assertTrue((tdir / "research-report-supplement.md").exists(), "补充材料补上了")
        rec = tstate.get_topic(tstate.load_state(), tid)
        self.assertEqual((rec["stage"], rec.get("deep_dive_interrupted")), ("ready", None), "中断标记清掉")
        self.assertIn("续研被墙时掐断的步骤: supplement", buf.getvalue())

    def test_dry_run_only_previews(self):
        tid = self._interrupted_pkg(slug="resume-b")
        import io
        from topic_pipeline import cli
        with mock.patch.object(deep_research, "run_hermes", side_effect=AssertionError("干跑不得派活")), \
                contextlib.redirect_stdout(io.StringIO()) as buf:
            rc = cli._repair_one(tid, dry_run=True)
        self.assertEqual(rc, 0)
        self.assertIn("将续研被墙时掐断的步骤: supplement", buf.getvalue())
        # 不先续这一步的话，干跑只会说「无需修复」——十三项不查交付件，这正是漏洞所在
        self.assertIn("无需修复", buf.getvalue())
        self.assertFalse((Path(tstate.topic_dir(tid)) / "research-report-supplement.md").exists())


if __name__ == "__main__":
    unittest.main()

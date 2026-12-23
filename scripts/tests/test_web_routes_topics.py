# -*- coding: utf-8 -*-
"""web_routes_topics（/api/topics/* 课题工作台路由）单元测试。

隔离策略：patch topic_pipeline.constants.TOPICS_ROOT 到临时目录（state/
registration/migration 均经 _C 动态读取），handler 用 stub self 捕获 _send_json，
不经 HTTP 子进程。覆盖：看板/详情/自检/启动/否决/归档 + 阶段即目录不变量 +
参数校验（否决缺 reason 400、未知课题 404、非法阶段流转 400）。
"""
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock
from types import SimpleNamespace

SCRIPTS = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SCRIPTS))

from topic_pipeline import (  # noqa: E402
    acceptance,
    assemble,
    constants,
    deep_research,
    registration,
    state as tstate,
)
from topic_pipeline.card import render_card  # noqa: E402
import web_routes_topics  # noqa: E402


class _StubHandler:
    """捕获 _send_json 的最小 stub（MixIn 方法只依赖该接口）。"""

    def __init__(self):
        self.responses = []

    def _send_json(self, payload, status=200):
        self.responses.append((status, payload))

    @property
    def last(self):
        return self.responses[-1] if self.responses else (0, {})


def _parsed(path: str) -> SimpleNamespace:
    return SimpleNamespace(path=path)


class TestWebRoutesTopics(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name) / "research_topics"
        self.root.mkdir(parents=True)
        self._orig = constants.TOPICS_ROOT
        constants.TOPICS_ROOT = self.root
        self.h = _StubHandler()
        self.addCleanup(self._teardown)
        # v8.0.208：验收自检带出口仲裁门（LLM）。回归进程零 LLM——直接 python -m unittest 跑时
        # self_test 入口的保险丝不生效，夹具自己隔离。
        env = mock.patch.dict(os.environ, {"LINSAI_NO_LLM": "1", "LINSAI_NO_HERMES": "1"})
        env.start()
        self.addCleanup(env.stop)

    def _teardown(self):
        constants.TOPICS_ROOT = self._orig
        self._tmp.cleanup()

    def _call(self, method, path, body=None):
        """经 Mixin 类绑定调用 handler（stub self 不继承 Mixin）。"""
        return getattr(web_routes_topics.TopicsRoutesMixin, method)(self.h, _parsed(path), body=body)

    def _register(self, title="工作台路由测试课题", slug="wb-route-test"):
        res = registration.register_question(
            title=title, problem="路由层测试问题陈述", source="test",
            slug=slug, knowledge_card="k", related=[])
        self.assertTrue(res["registered"], res.get("reason"))
        return res["topic_id"]

    def _to_ready(self, tid):
        # 直接在 kickoff 阶段铺设满足验收的材料（不经 hermes）
        tdir = Path(tstate.topic_dir(tid))
        bg = tdir / "01_background"
        bg.mkdir(parents=True, exist_ok=True)
        # v9.0.34：文献下限 8 → 15，夹具的笔记数随之 8 → 16
        for i in range(16):
            (bg / f"note-{i}.md").write_text(f"笔记 {i}（2026-01）[[知识页{i}]] 关键数值 1.2 eV 带出处说明。" * 6, encoding="utf-8")
        (bg / "literature-map.md").write_text(
            "# 领域地图\n\n[[贝里曲率]] 偶极驱动的非线性霍尔效应已有三族理论解释 [ref:a2026]。\n", encoding="utf-8")
        pr = tdir / "02_problem"
        pr.mkdir(parents=True, exist_ok=True)
        # v8.0.164：一句话陈述须是可判定的问题；新颖性对照须有 ≥2 条实质条目
        # v8.0.191：陈述节须带判定性说明（研究对象锁定）；意义节 ≥300 字
        (pr / "problem.md").write_text(
            "## 问题一句话陈述\n\n在隔离环境中，贝里曲率偶极贡献能否与带内电流贡献在实验上分离开来？\n\n"
            "**判定性说明**：三值答案——能分离（谐波圆二色符号随隔离条件翻转）/ 不能（符号不翻转）/"
            "混杂（符号翻转但与温度共变）；三支互斥且由同一组偏振分辨谐波测量区分，因此可判定。\n\n"
            "## 为什么是这个问题（现状与空白）\n\n"
            "贝里曲率偶极的非平衡光学分离在既有文献中没有定论：静态输运测量只给出几何与分布两类贡献的混合读数，"
            "平衡态线性响应区讨论的几何贡献无法外推到强场区间。强场驱动下载流子分布完全脱离费米-狄拉克统计，"
            "两类贡献如何交织是当前空白；偏振分辨谐波谱是唯一能分开两者的实验通道。若能分离，将建立二维材料"
            "几何光学响应的第一个非平衡标尺；若不能，则说明现行几何光学框架在强场区间需要修正——两个方向的"
            "答案都有明确价值，所需样品、装置与测量链路在本领域实验室均属成熟配置，不存在不可逾越的工程门槛。"
            "同时，分离几何与分布两类贡献也是谐波谱反演唯一解的前提——这一前提在既有文献的实验参数区间内"
            "从未被检验，正是本课题要补的一环，也是后续方法路线选择与装置参数定标的依据。\n\n"
            "## 新颖性对照（差异点）\n\n1. 与既有工作差异一：既有工作只做静态输运测量，对象不同。"
            "\n2. 差异二：本课题改用偏振分辨谐波谱，方法路径不同。\n"
            "3. 差异三：以谐波圆二色性的符号翻转作判据，判据口径不同。\n\n## 可检验判据\n\n- [V] 谐波圆二色性符号翻转（文献已核实）\n"
            "- [P] 判据阈值 0.1（自设阈值，理由：信噪比经验）\n- [D] 响应幅度待预研标定\n", encoding="utf-8")
        sc = tdir / "03_scheme"
        sc.mkdir(parents=True, exist_ok=True)
        (sc / "scheme.md").write_text(
            "".join(f"## S{i} 步骤{i}\n方法：{m}（[ref:a2026]）。\n输入：样品与激光。\n输出：谐波谱数据。\n"
                    f"判据：信噪比大于 3 且重复三次一致。\n预计工作量：{i} 周。\n\n"
                    for i, m in enumerate(["样品表征", "光路搭建", "谐波采集"], 1))
            + "## 里程碑\nM1 完成表征。\n\n## 首月路线\n先做 S1 样品表征，随后 S2 光路搭建。\n"
              "\n## 风险与备选\n样品退化则更换衬底。\n\n"
              "## 预期结果与成功图景\n\n预期在 S2 起观察到谐波圆二色符号随入射螺旋度翻转，符号翻转幅度 ≥ 0.1 且 "
              "Welch t 检验 p < 0.05；S3 三次重复测量的翻转曲线彼此一致（相关系数 ≥ 0.9）。成功图景：得到可重复的 "
              "符号翻转曲线并据此反演偶极贡献大小（相对误差 ≤ 15%）。失败情形：无显著翻转（p ≥ 0.05）或信噪比 < 3 "
              "被噪声淹没——此时降级为产额比值判据并复核光路稳定性。\n\n"
              "## 启动阅读路线\n\n### 背景入门\n- 贝里曲率偶极的非平衡光学基础 [ref:a2026]\n"
              "### 方法与实现\n- 偏振分辨谐波谱计算方法 [ref:b2026]\n- 圆二色信号提取与统计检验 [ref:c2026]\n"
              "### 结果分析与对照\n- 既有静态输运测量对照 [ref:a2026]\n\n"
              "## 前置要求\n- 知识背景：贝里曲率与高次谐波产生基础（先读背景入门组文献）\n"
              "- 工具与环境：Python 数值计算环境、DFT 计算套件\n", encoding="utf-8")
        (sc / "kb-methods-pack.md").write_text("# 素材包\n", encoding="utf-8")
        rf = tdir / "04_references"
        rf.mkdir(parents=True, exist_ok=True)
        (rf / "references.bib").write_text(
            "@article{a2026,\n  title={A},\n  source: [[知识页0]]\n}\n"
            "@article{b2026,\n  title={B},\n  source: raw/papers/demo-b.md\n}\n"
            "@article{c2026,\n  title={C},\n  source: raw/papers/demo-c.md\n}\n", encoding="utf-8")
        # 正文须实际引用 bib 条目（A4 双向硬门：bib 须被正文引用）
        (bg / "note-0.md").write_text(
            "笔记 0（2026-01）[[知识页0]] 关键数值 1.2 eV 带出处说明。[ref:a2026]\n" * 6,
            encoding="utf-8")
        # check 只从 kickoff 晋级 ready——先模拟深研进入 kickoff
        tstate.transition(tid, "kickoff", "测试进入深研")
        # v8.0.164：报告由 B4 组装（背景节非占位、含首月路线；手写的最小报告过不了验收）
        assemble.assemble_report(tid)
        chk = acceptance.check_topic(tid)
        self.assertTrue(chk["verdict"]["passed"], chk["verdict"]["gaps"])

    # -------------------------------------------------- GET

    def test_board_lists_stages(self):
        tid = self._register()
        self._call("_topics_board", "/api/topics")
        status, payload = self.h.last
        self.assertEqual(status, 200)
        self.assertTrue(payload["success"])
        self.assertEqual(payload["stages"]["questions"]["count"], 1)
        self.assertEqual(payload["stages"]["questions"]["items"][0]["id"], tid)

    def test_detail_returns_report_and_check(self):
        tid = self._register()
        self._call("_topics_detail", f"/api/topics/{tid}")
        status, payload = self.h.last
        self.assertEqual(status, 200)
        self.assertEqual(payload["id"], tid)
        self.assertIn("problem", payload["card"])
        self.assertEqual(payload["report"], "")

    def test_detail_unknown_topic_404(self):
        self._call("_topics_detail", "/api/topics/general-nope-20260101")
        status, payload = self.h.last
        self.assertEqual(status, 404)
        self.assertFalse(payload["success"])

    # -------------------------------------------------- POST

    def test_activate_moves_dir_and_stage(self):
        tid = self._register()
        self._call("_topics_activate", f"/api/topics/{tid}/activate")
        status, payload = self.h.last
        self.assertEqual(status, 200, payload)
        self.assertEqual(payload["stage"], "active")
        self.assertTrue((self.root / "active" / tid).exists())
        self.assertFalse((self.root / "questions" / tid).exists())

    def test_activate_rejects_archive_stage_400(self):
        tid = self._register()
        tstate.transition(tid, "archive", "测试")
        self._call("_topics_activate", f"/api/topics/{tid}/activate")
        status, payload = self.h.last
        self.assertEqual(status, 400)
        self.assertFalse(payload["success"])

    def test_reject_requires_reason_400(self):
        tid = self._register()
        self._call("_topics_reject", f"/api/topics/{tid}/reject", body={})
        status, payload = self.h.last
        self.assertEqual(status, 400)
        # 课题未被否决
        data = tstate.load_state()
        self.assertIn(tid, data["topics"])

    def test_reject_moves_any_stage_dir(self):
        tid = self._register()
        self._call("_topics_reject", f"/api/topics/{tid}/reject", body={"reason": "重复"})
        status, payload = self.h.last
        self.assertEqual(status, 200)
        self.assertTrue((self.root / "_rejected-questions" / tid).exists())
        self.assertFalse((self.root / "questions" / tid).exists())
        data = tstate.load_state()
        self.assertNotIn(tid, data["topics"])
        self.assertEqual(data["rejected"][tid]["reason"], "重复")

    def test_reject_unknown_topic_404(self):
        self._call("_topics_reject", "/api/topics/general-nope-20260101/reject",
                              body={"reason": "x"})
        status, payload = self.h.last
        self.assertEqual(status, 404)

    def test_archive_moves_dir_from_active(self):
        tid = self._register()
        tstate.transition(tid, "active", "测试")
        self._call("_topics_archive", f"/api/topics/{tid}/archive")
        status, payload = self.h.last
        self.assertEqual(status, 200)
        self.assertTrue((self.root / "archive" / tid).exists())
        self.assertFalse((self.root / "active" / tid).exists())
        data = tstate.load_state()
        self.assertEqual(data["topics"][tid]["stage"], "archive")

    def test_activate_and_archive_abort_on_dir_conflict_409(self):
        # v8.0.161：别处另有同 ID 副本 → 409，状态与目录都不动
        tid = self._register()
        (self.root / "ready" / tid).mkdir(parents=True)
        for method, action in (("_topics_activate", "activate"), ("_topics_archive", "archive")):
            self._call(method, f"/api/topics/{tid}/{action}")
            status, payload = self.h.last
            self.assertEqual(status, 409, payload)
            self.assertTrue(payload["stage_dir_conflict"])
            self.assertIn("阶段目录冲突", payload["error"])
        self.assertEqual(tstate.load_state()["topics"][tid]["stage"], "questions")
        self.assertTrue((self.root / "questions" / tid).exists())
        self.assertFalse((self.root / "active" / tid).exists())
        self.assertFalse((self.root / "archive" / tid).exists())

    def test_check_promotes_to_ready(self):
        tid = self._register()
        self._to_ready(tid)
        # check 前课题应在 ready（_to_ready 内 check 已触发晋级）
        data = tstate.load_state()
        self.assertEqual(data["topics"][tid]["stage"], "ready")
        self.assertTrue((self.root / "ready" / tid).exists())
        # 再次经 API 自检（幂等）
        self._call("_topics_check", f"/api/topics/{tid}/check")
        status, payload = self.h.last
        self.assertEqual(status, 200)
        self.assertTrue(payload["verdict"]["passed"])


if __name__ == "__main__":
    unittest.main()

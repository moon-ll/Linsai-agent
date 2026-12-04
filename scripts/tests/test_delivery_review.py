"""新交付验收 agent（delivery_review）的回归测试。

覆盖：验收对象与 digest 口径、六维打分与 verdict 压分、pass 不带缺口、
带记忆复审、dry-run 不烧 LLM、全文证据不节选、定向重研归档/恢复。
"""
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

from topic_pipeline import delivery_review as DR, gap_repair as GR, state  # noqa: E402
from topic_pipeline.writing_standard import (  # noqa: E402
    DELIVERY_DIMS, MAIN_REPORT_REL, MAIN_SUPPLEMENT_REL, delivery_rubric,
    unified_review_addendum,
)
from topic_pipeline import arbiter as AR  # noqa: E402


def _mk_delivery(tdir: Path, rep: str = None, sup: str = None) -> None:
    (tdir / MAIN_REPORT_REL).parent.mkdir(parents=True, exist_ok=True)
    (tdir / MAIN_REPORT_REL).write_text(
        rep or ("# 立项依据\n" + "主报告论证内容。" * 40), encoding="utf-8")
    (tdir / MAIN_SUPPLEMENT_REL).write_text(
        sup or ("# 理论基座\n" + "Volkov 态：ψ=V(p,t)。SBE：密度矩阵演化。" * 40), encoding="utf-8")


class TestDeliveryReview(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.tdir = self.root / "tid"
        self.tdir.mkdir()
        self.old_root = DR._C.TOPICS_ROOT
        DR._C.TOPICS_ROOT = self.root

    def tearDown(self):
        DR._C.TOPICS_ROOT = self.old_root
        self.tmp.cleanup()

    def test_digest_covers_both_deliverables_not_old_files(self):
        # v9：唯一 agent 联审老对象+新交付，统一 digest 覆盖老文件与两份交付——
        # 任一改动都使上次结论过期、触发重审。无新交付的存量包保持老哈希算法（零迁移）。
        self.assertFalse(DR.has_delivery(self.tdir))
        self.assertEqual(DR.delivery_digest(self.tdir), "")
        _mk_delivery(self.tdir)
        self.assertTrue(DR.has_delivery(self.tdir))
        d1 = DR.delivery_digest(self.tdir)
        (self.tdir / "02_problem").mkdir(exist_ok=True)
        (self.tdir / "02_problem" / "problem.md").write_text("改老文件", encoding="utf-8")
        self.assertNotEqual(DR.delivery_digest(self.tdir), d1, "统一联审：老文件改动也应触发重审")
        d2 = DR.delivery_digest(self.tdir)
        (self.tdir / MAIN_SUPPLEMENT_REL).write_text("改补充" * 40, encoding="utf-8")
        self.assertNotEqual(DR.delivery_digest(self.tdir), d2, "改补充材料必须使 digest 变化")
        d3 = DR.delivery_digest(self.tdir)
        (self.tdir / MAIN_REPORT_REL).write_text("改主报告" * 40, encoding="utf-8")
        self.assertNotEqual(DR.delivery_digest(self.tdir), d3, "改主报告必须使 digest 变化")

    def test_stock_package_digest_unchanged(self):
        # 存量包（无新交付）的哈希算法逐字节不变——零迁移，旧的 pass 记录仍新鲜。
        (self.tdir / "02_problem").mkdir(exist_ok=True)
        (self.tdir / "03_scheme").mkdir(exist_ok=True)
        (self.tdir / "02_problem" / "problem.md").write_text("问题", encoding="utf-8")
        (self.tdir / "03_scheme" / "scheme.md").write_text("方案", encoding="utf-8")
        import hashlib
        h = hashlib.sha256()
        for rel in ("02_problem/problem.md", "03_scheme/scheme.md"):
            f = self.tdir / rel
            h.update(rel.encode("utf-8"))
            h.update(f.read_bytes())
        self.assertEqual(AR._scheme_digest(self.tdir), h.hexdigest()[:16])

    def test_evidence_is_full_text_no_excerpt(self):
        _mk_delivery(self.tdir)
        ev = DR.build_evidence(self.tdir)
        self.assertIn("全文未节选", ev)
        self.assertIn("主报告论证内容", ev)
        self.assertIn("Volkov 态", ev)
        self.assertNotIn("中段节选", ev, "节选会漏判藏在在段中的『只给名字』缺陷")

    def test_verdict_scoring_guard(self):
        # v9：唯一 agent 仍按老六维打分（存量 verdict 键兼容），新交付关注点由 addendum 映射进对应维。
        _mk_delivery(self.tdir)
        mk = lambda v, s, g: {"verdict": v, "scores": s, "gaps": g, "reason": "x"}
        full = {k: 5 for k in AR._DIMS}
        self.assertEqual(DR.arbitrate_delivery(
            "t", llm_fn=lambda s, u: mk("pass", full, []), tdir=self.tdir)["verdict"], "pass")
        low2 = {**full, "方法可复现": 2}  # 补充材料理论只给名字 → 方法可复现维
        self.assertEqual(DR.arbitrate_delivery(
            "t", llm_fn=lambda s, u: mk("pass", low2, []), tdir=self.tdir)["verdict"], "fail")
        low3 = {**full, "规范简洁": 3}  # 主报告申请书体缺陷 → 规范简洁维
        self.assertEqual(DR.arbitrate_delivery(
            "t", llm_fn=lambda s, u: mk("pass", low3, []), tdir=self.tdir)["verdict"], "weak")
        self.assertEqual(DR.arbitrate_delivery(
            "t", llm_fn=lambda s, u: mk("pass", full, ["某节缺公式"]), tdir=self.tdir)["verdict"],
            "weak", "pass 不允许带未解决缺口")

    def test_unified_addendum_has_no_name_only_iron_rule(self):
        # 评判口径收敛到 arbiter 的联审 addendum：理论只给名字仍是点名的严重缺陷。
        r = unified_review_addendum()
        self.assertIn("只写", r)
        self.assertIn("Volkov", r)
        self.assertIn("逐项点名", r)
        self.assertIn("方法可复现", r)
        self.assertIn("规范简洁", r)
        self.assertEqual(len(DELIVERY_DIMS), 6)  # 常量保留供文档/测试引用

    def test_joint_prompt_is_single_agent(self):
        # 联审提示词证明:新交付关注点映射进老六维,JSON schema 仍是老六维(单一 agent、单一评分口径)。
        _mk_delivery(self.tdir)
        seen = {}
        def spy(s, u):
            seen["system"], seen["user"] = s, u
            return {"verdict": "pass", "scores": {k: 5 for k in AR._DIMS}, "gaps": []}
        DR.arbitrate_delivery("t", llm_fn=spy, tdir=self.tdir)
        self.assertIn("唯一评判 agent", seen["system"])
        self.assertIn("联审模式", seen["system"])
        self.assertIn("Volkov 态", seen["system"])
        self.assertIn("主报告论证内容", seen["user"])
        self.assertIn("Volkov 态", seen["user"])
        for k in AR._DIMS:
            self.assertIn(f'"{k}"', seen["system"])

    def test_dry_run_never_calls_llm(self):
        _mk_delivery(self.tdir)
        called = []

        def boom(s, u):
            called.append(1)
            return {"verdict": "pass", "scores": {k: 5 for k in DELIVERY_DIMS}, "gaps": []}

        r = DR.arbitrate_delivery("t", llm_fn=boom, tdir=self.tdir, dry_run=True)
        self.assertEqual(r["verdict"], "unjudged")
        self.assertEqual(r["mode"], "dry-run")
        self.assertEqual(called, [], "dry-run 不得调用判官")

    def test_review_all_skips_packages_without_delivery(self):
        from topic_pipeline import state
        (self.root / "old").mkdir()
        (self.root / "new").mkdir()
        _mk_delivery(self.root / "new")
        orig = state.topic_dir
        state.topic_dir = lambda tid, stage=None: self.root / tid
        called = []
        def boom(s, u):
            called.append(1)
            return {"verdict": "pass", "scores": {k: 5 for k in AR._DIMS}, "gaps": []}
        try:
            r = DR.review_all(topic_ids=["old", "new"], llm_fn=boom, dry_run=True)
        finally:
            state.topic_dir = orig
        self.assertEqual(r["ran"], 1)
        self.assertEqual(r["results"][0]["topic_id"], "new")
        self.assertEqual(called, [], "review_all 的 dry-run 不得调用判官")

    def test_report_persist_and_latest_record(self):
        _mk_delivery(self.tdir)
        rec = {"topic_id": "t", "verdict": "weak", "scores": {k: 4 for k in AR._DIMS},
               "gaps": ["补充 §1 只有名词"], "digest": DR.delivery_digest(self.tdir)}
        (DR._audit_dir()).mkdir(parents=True, exist_ok=True)
        report = {"at": DR._now(), "seq": 1, "results": [rec]}
        # 新落盘统一用 arbiter-*.json；历史 delivery-*.json 仍被 _report_paths 兼容读取。
        (DR._audit_dir() / "arbiter-20261204T000000Z-0001.json").write_text(
            json.dumps(report, ensure_ascii=False), encoding="utf-8")
        latest = DR.latest_record("t")
        self.assertEqual(latest["verdict"], "weak")
        self.assertEqual(latest["gaps"], ["补充 §1 只有名词"])
        self.assertEqual(DR.prior_findings("t", self.tdir)["gaps"], ["补充 §1 只有名词"])


class TestDeliveryRepair(unittest.TestCase):
    def test_targets_include_new_deliverables(self):
        self.assertIn(MAIN_REPORT_REL, GR.RESEARCH_TARGETS["report"])
        self.assertIn(MAIN_SUPPLEMENT_REL, GR.RESEARCH_TARGETS["supplement"])
        self.assertTrue(all("references.bib" not in r
                            for rels in GR.RESEARCH_TARGETS.values() for r in rels))

    def test_archive_restore_roundtrip(self):
        with tempfile.TemporaryDirectory() as td:
            tdir = Path(td)
            _mk_delivery(tdir)
            moved = []
            for step in ("report", "supplement"):
                moved.extend(GR._archive(tdir, step, "20261204T000000Z"))
            self.assertEqual(len(moved), 2)
            self.assertFalse((tdir / MAIN_REPORT_REL).exists())
            self.assertFalse((tdir / MAIN_SUPPLEMENT_REL).exists())
            GR._restore(tdir, moved)
            self.assertTrue((tdir / MAIN_REPORT_REL).exists())
            self.assertTrue((tdir / MAIN_SUPPLEMENT_REL).exists())


if __name__ == "__main__":
    unittest.main(verbosity=2)

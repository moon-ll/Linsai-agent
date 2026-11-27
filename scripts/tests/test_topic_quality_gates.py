# -*- coding: utf-8 -*-
"""v8 课题启动包 A4/G2 加严判据与自动修复链回归测试（v8.0.159）。

覆盖：
  - citations：正文口径（排除 references-source / *-source.md / 素材包 /
    课题卡）、引用标记抽取（排除表格编号、晶向、占位符）、引用解析
    （ref实键 / ref序号 / 数字角标）、序号→bib 键四级映射、附录段剥离
  - acceptance：A4 双向硬门（悬空 + 覆盖率）、G2 只认正文 wikilink
  - wikilinks：正文内联链接注入、实存页核实、无死链
  - repair：R1 归一 → R2 附录剥离 → R3 内联 → R4 重组装 全链
  - cite_integrate：LLM 产出零 LLM 校验（悬空拒收、增益判定）

零 LLM / 零 hermes：runner 用 mock；数据域重定向到临时目录。
"""
import json
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SCRIPTS))

from topic_pipeline import (  # noqa: E402
    acceptance,
    citations,
    cite_integrate,
    constants,
    repair,
    wikilinks,
)


BIB_TWO = """@article{Xiao2010ref39,
  title = {Geometric Origin of Berry Curvature},
  year = {2010},
  note = {arXiv:1001.1234；Berry 曲率与反常霍尔},
  source: knowledge/wiki/papers/xiao2010.md
}

@article{Haldane2004ref38,
  title = {Topological Insulators and Dirac Semimetals},
  year = {2004},
  note = {arXiv:0404.1234；拓扑绝缘体与狄拉克半金属},
  source: knowledge/wiki/papers/haldane2004.md
}
"""


class CitationsScopeTest(unittest.TestCase):
    """正文口径与标记抽取。"""

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        self.tdir = self.root / "topic"
        (self.tdir / "01_background" / "notes").mkdir(parents=True)
        (self.tdir / "02_problem").mkdir(parents=True)
        (self.tdir / "03_scheme").mkdir(parents=True)
        (self.tdir / "04_references").mkdir(parents=True)
        self.addCleanup(self._tmp.cleanup)

    def _write(self, rel, text):
        p = self.tdir / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8")
        return p

    def test_body_scope_excludes_source_and_target_files(self):
        """正文口径：排除 references-source.md、*-source.md、课题卡。"""
        self._write("01_background/reading-notes.md", "正文内容 [ref:Xiao2010ref39]")
        self._write("01_background/idea-source.md", "v7 原稿 [ref:Xiao2010ref39]")
        self._write("04_references/references-source.md", "| [1] | x |")
        self._write("topic-card.md", "卡片 [ref:Xiao2010ref39]")
        files = [f.name for f in citations.body_files(self.tdir)]
        self.assertIn("reading-notes.md", files)
        self.assertNotIn("idea-source.md", files)
        self.assertNotIn("topic-card.md", files)

    def test_body_text_excludes_source_files(self):
        """正文文本不含 v7 原稿的引用。"""
        self._write("01_background/reading-notes.md", "正文 [ref:Xiao2010ref39]")
        self._write("01_background/idea-source.md", "原稿 [ref:Haldane2004ref38]")
        text = citations.body_text(self.tdir)
        self.assertIn("Xiao2010ref39", text)
        self.assertNotIn("Haldane2004ref38", text)

    def test_extract_markers_excludes_table_numbers(self):
        """表格行内的 [N] 是编号表条目，不是引用方。"""
        self.assertEqual(citations.extract_markers("| [1] | 作者 |"), [])

    def test_extract_markers_excludes_crystallographic(self):
        """晶向 [111] 不是文献角标。"""
        self.assertEqual(citations.extract_markers("沿 [111] 方向生长"), [])

    def test_extract_markers_excludes_placeholder(self):
        """格式说明占位符 [ref:N] 不计入。"""
        self.assertEqual(citations.extract_markers("约定写作 [ref:N]"), [])

    def test_extract_markers_keeps_real_markers(self):
        """真实引用标记（实键 / 序号）应保留。"""
        marks = citations.extract_markers("见 [ref:Xiao2010ref39] 与 [3] 和 [ref:1, ref:2]")
        self.assertIn("Xiao2010ref39", marks)
        self.assertIn("3", marks)
        self.assertIn("1", marks)
        self.assertIn("2", marks)

    def test_resolve_citations_reports_dangling(self):
        """bib 中不存在的引用键应判为悬空。"""
        res = citations.resolve_citations("见 [ref:NotInBib]", ["Xiao2010ref39"])
        self.assertEqual(res["cited_count"], 0)
        self.assertEqual(res["dangling"], ["NotInBib"])

    def test_resolve_citations_counts_ratio(self):
        """覆盖率 = 被引 bib 条目 / bib 总条目。"""
        res = citations.resolve_citations("见 [ref:A] 与 [ref:B]", ["A", "B", "C", "D"])
        self.assertEqual(res["cited_count"], 2)
        self.assertAlmostEqual(res["cited_ratio"], 0.5)

    def test_number_map_from_note_field(self):
        """序号→bib 键：note 字段首个 [ref:N] 为权威依据。"""
        (self.tdir / "04_references" / "references.bib").write_text(
            BIB_TWO, encoding="utf-8")
        keys = citations.read_bib_keys(self.tdir / "04_references" / "references.bib")
        nm = citations.build_number_map(self.tdir, keys)
        self.assertEqual(nm.get("39"), "Xiao2010ref39")
        self.assertEqual(nm.get("38"), "Haldane2004ref38")

    def test_number_map_fallback_to_key_suffix(self):
        """无 note 字段时，键名 refN 后缀为次级依据。"""
        (self.tdir / "04_references" / "references.bib").write_text(
            "@article{Only2020ref7,\n title={T},\n source: s\n}\n", encoding="utf-8")
        keys = citations.read_bib_keys(self.tdir / "04_references" / "references.bib")
        nm = citations.build_number_map(self.tdir, keys)
        self.assertEqual(nm.get("7"), "Only2020ref7")

    def test_normalize_ref_markers_replaces_placeholders(self):
        """[ref:N] 序号占位应被替换为 bib 实键。"""
        text = "见 [ref:39] 与 [ref:38]。"
        nm = {"39": "Xiao2010ref39", "38": "Haldane2004ref38"}
        new, unmapped = citations.normalize_ref_markers(text, nm)
        self.assertIn("[ref:Xiao2010ref39]", new)
        self.assertIn("[ref:Haldane2004ref38]", new)
        self.assertEqual(unmapped, [])

    def test_normalize_ref_markers_keeps_unmapped(self):
        """无法映射的序号保持原样并如实报告。"""
        new, unmapped = citations.normalize_ref_markers("见 [ref:99]", {})
        self.assertIn("[ref:99]", new)
        self.assertEqual(unmapped, ["99"])

    def test_strip_appendix_blocks(self):
        """G2 凑数附录段应被剔除，且不误删后续节。"""
        txt = ("正文\n\n## 知识库关联（v8.0.9 G2 补齐）\n- [[a]]\n- [[b]]\n\n"
               "## 四、方案分解\n内容\n")
        clean = citations.strip_appendix_blocks(txt)
        self.assertNotIn("[[a]]", clean)
        self.assertNotIn("G2 补齐", clean)
        self.assertIn("四、方案分解", clean)
        self.assertIn("正文", clean)

    def test_body_wikilinks_excludes_appendix(self):
        """正文 wikilink 不计附录贡献。"""
        txt = "正文 [[inline]]\n\n## 知识库关联（v8.0.9 G2 补齐）\n- [[pad1]]\n- [[pad2]]\n"
        links = citations.body_wikilinks(txt)
        self.assertIn("inline", links)
        self.assertNotIn("pad1", links)
        self.assertNotIn("pad2", links)


class AcceptanceGateTest(unittest.TestCase):
    """A4 / G2 判据。"""

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        self.tdir = self.root / "topic"
        (self.tdir / "01_background").mkdir(parents=True)
        (self.tdir / "02_problem").mkdir(parents=True)
        (self.tdir / "03_scheme").mkdir(parents=True)
        (self.tdir / "04_references").mkdir(parents=True)
        self.addCleanup(self._tmp.cleanup)

    def _bib(self, text=BIB_TWO):
        (self.tdir / "04_references" / "references.bib").write_text(text, encoding="utf-8")

    def test_a4_fails_when_no_citations(self):
        """无引用的包（原「无引用则不卡」漏洞）必须判不过。"""
        self._bib()
        (self.tdir / "01_background" / "reading-notes.md").write_text(
            "正文论断但没有任何引用标记。", encoding="utf-8")
        res = acceptance.check_a4(self.tdir, "")
        self.assertFalse(res["passed"])
        self.assertTrue(any("覆盖率" in g for g in res["gaps"]))

    def test_a4_passes_when_all_bib_cited(self):
        """bib 全部被正文引用时应通过。"""
        self._bib()
        (self.tdir / "01_background" / "reading-notes.md").write_text(
            "见 [ref:Xiao2010ref39] 与 [ref:Haldane2004ref38]。", encoding="utf-8")
        res = acceptance.check_a4(self.tdir, "")
        self.assertTrue(res["passed"], res["gaps"])

    def test_a4_fails_on_dangling_key(self):
        """正文引用了 bib 中不存在的键必须判不过。"""
        self._bib()
        (self.tdir / "01_background" / "reading-notes.md").write_text(
            "见 [ref:Xiao2010ref39] 与 [ref:Haldane2004ref38] 和 [ref:GhostKey]。",
            encoding="utf-8")
        res = acceptance.check_a4(self.tdir, "")
        self.assertFalse(res["passed"])
        self.assertIn("GhostKey", res["evidence"]["dangling"])

    def test_a4_ignores_v7_source_citations(self):
        """v7 原稿里的引用不计入学启动包正文。"""
        self._bib()
        (self.tdir / "01_background" / "reading-notes.md").write_text(
            "启动包正文没有引用。", encoding="utf-8")
        (self.tdir / "01_background" / "idea-source.md").write_text(
            "原稿引用 [ref:Xiao2010ref39] [ref:Haldane2004ref38]", encoding="utf-8")
        res = acceptance.check_a4(self.tdir, "")
        self.assertFalse(res["passed"])
        self.assertEqual(res["evidence"]["cited"], 0)

    def test_a4_unrecoverable_numeric_dangling_does_not_block(self):
        """迁移期残留的序号角标（编号表已丢失）如实报告但不阻塞判据。

        回归用例：tdse 包的 [20]/[29]/[30] 指向 v7 期已丢失的编号表
        （references-source.md 为空文件），不可修复；A4 不应因此永久挂起。
        """
        self._bib()
        (self.tdir / "01_background" / "reading-notes.md").write_text(
            "正文见 [ref:Xiao2010ref39] 与 [ref:Haldane2004ref38]，"
            "另见迁移期角标 [20] 与 [29]。", encoding="utf-8")
        res = acceptance.check_a4(self.tdir, "")
        self.assertTrue(res["passed"], res["gaps"])
        self.assertEqual(res["evidence"]["dangling_unrecoverable"], ["20", "29"])
        self.assertEqual(res["evidence"]["dangling_recoverable"], [])
        # 但必须如实报告（v8.0.167 文案改中性：不再断言「迁移期」，但须点明是数字角标且不阻塞）
        self.assertTrue(any("数字角标" in g and "不阻塞" in g for g in res["gaps"]), res["gaps"])

    def test_a4_recoverable_key_dangling_blocks(self):
        """实键形式的悬空（键名写错）仍必须阻塞判据。"""
        self._bib()
        (self.tdir / "01_background" / "reading-notes.md").write_text(
            "正文见 [ref:Xiao2010ref39] 与 [ref:Haldane2004ref38] 与 [ref:TypoKey]。",
            encoding="utf-8")
        res = acceptance.check_a4(self.tdir, "")
        self.assertFalse(res["passed"])
        self.assertEqual(res["evidence"]["dangling_recoverable"], ["TypoKey"])

    def test_g2_fails_when_only_appendix_links(self):
        """仅靠附录凑数的 wikilink 不应过 G2。"""
        rep = ("正文\n\n## 知识库关联（v8.0.9 G2 补齐）\n"
               "- [[a]]\n- [[b]]\n- [[c]]\n- [[d]]\n- [[e]]\n")
        (self.tdir / "01_background" / "reading-notes.md").write_text(rep, encoding="utf-8")
        res = acceptance.check_g2({"related": []}, rep, self.tdir)
        self.assertFalse(res["passed"])
        self.assertEqual(res["evidence"]["wikilinks"], 0)

    def test_g2_passes_with_body_links(self):
        """正文内联 wikilink 达数应过 G2。"""
        body = "正文 " + " ".join(f"[[link{i}]]" for i in range(5)) + "\n"
        (self.tdir / "01_background" / "reading-notes.md").write_text(body, encoding="utf-8")
        res = acceptance.check_g2({"related": []}, body, self.tdir)
        self.assertTrue(res["passed"], res["gaps"])


class WikilinkInjectTest(unittest.TestCase):
    """正文内联 KB 链接注入。"""

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        self.tdir = self.root / "topic"
        (self.tdir / "01_background").mkdir(parents=True)
        wiki = self.root / "knowledge" / "wiki" / "concepts"
        wiki.mkdir(parents=True)
        (wiki / "Berry曲率.md").write_text(
            '---\ntitle: "Berry曲率"\n---\n\n# Berry曲率\n\n内容\n', encoding="utf-8")
        (wiki / "量子度规.md").write_text(
            '---\ntitle: "量子度规"\n---\n\n# 量子度规\n\n内容\n', encoding="utf-8")
        self.addCleanup(self._tmp.cleanup)

    def test_injects_links_at_occurrence(self):
        """正文出现的概念应被就地链接。"""
        p = self.tdir / "01_background" / "reading-notes.md"
        p.write_text("Berry曲率是核心观测量，量子度规与之相关。", encoding="utf-8")
        res = wikilinks.inject_inline_links(self.tdir, project_root=self.root)
        self.assertGreater(res["injected"], 0)
        text = p.read_text(encoding="utf-8")
        self.assertIn("[[Berry曲率]]", text)
        self.assertIn("[[量子度规]]", text)

    def test_no_dead_links(self):
        """只链实存页，不得产生死链。"""
        p = self.tdir / "01_background" / "reading-notes.md"
        p.write_text("Berry曲率与量子度规。", encoding="utf-8")
        wikilinks.inject_inline_links(self.tdir, project_root=self.root)
        text = p.read_text(encoding="utf-8")
        import re
        for link in re.findall(r"\[\[([^\]]+)\]\]", text):
            self.assertTrue((self.root / "knowledge" / "wiki" / "concepts"
                             / f"{link}.md").exists(), f"死链: {link}")

    def test_skips_file_with_existing_links(self):
        """已有链接的文件不再重复注入。"""
        p = self.tdir / "01_background" / "reading-notes.md"
        p.write_text("已有 [[Berry曲率]] 链接的正文。", encoding="utf-8")
        res = wikilinks.inject_inline_links(self.tdir, project_root=self.root)
        self.assertEqual(res["injected"], 0)

    def test_strip_dead_links_keeps_text(self):
        """指向不存在页的 wikilink 应去除链接语法但保留文字。"""
        wiki = self.root / "knowledge" / "wiki"
        clean, dead = wikilinks.strip_dead_links(
            "正文 [[不存在页]] 与 [[Berry曲率]]。", wiki)
        self.assertIn("不存在页", clean)
        self.assertNotIn("[[不存在页]]", clean)
        self.assertIn("[[Berry曲率]]", clean)
        self.assertEqual(dead, ["不存在页"])

    def test_strip_dead_links_accepts_stem_reference(self):
        """按文件名（stem）引用的链接应视为有效链接。"""
        wiki = self.root / "knowledge" / "wiki" / "concepts"
        (wiki / "keldysh.md").write_text(
            '---\ntitle: "Keldysh 参数判据"\n---\n\n内容\n', encoding="utf-8")
        clean, dead = wikilinks.strip_dead_links("见 [[keldysh]]。", wiki)
        self.assertIn("[[keldysh]]", clean)
        self.assertEqual(dead, [])


class RepairChainTest(unittest.TestCase):
    """R1→R4 自动修复链。"""

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        self.tdir = self.root / "research_topics" / "ready" / "topic-a"
        (self.tdir / "01_background").mkdir(parents=True)
        (self.tdir / "02_problem").mkdir(parents=True)
        (self.tdir / "03_scheme").mkdir(parents=True)
        (self.tdir / "04_references").mkdir(parents=True)
        (self.tdir / "04_references" / "references.bib").write_text(
            BIB_TWO, encoding="utf-8")
        wiki = self.root / "knowledge" / "wiki" / "concepts"
        wiki.mkdir(parents=True)
        (wiki / "Berry曲率.md").write_text(
            '---\ntitle: "Berry曲率"\n---\n\n内容\n', encoding="utf-8")
        self.addCleanup(self._tmp.cleanup)

    def test_repair_normalizes_and_inlines(self):
        """修复链应完成序号归一与内联链接。"""
        (self.tdir / "01_background" / "reading-notes.md").write_text(
            "见 [ref:39] 与 [ref:38]，Berry曲率是核心。\n\n"
            "## 知识库关联（v8.0.9 G2 补齐）\n- [[pad1]]\n", encoding="utf-8")
        rep = repair.repair_topic(self.tdir, project_root=self.root,
                                   do_reassemble=False)
        steps = {s["step"]: s for s in rep["steps"]}
        self.assertEqual(steps["R1_ref_normalize"]["unmapped"], [])
        text = (self.tdir / "01_background" / "reading-notes.md").read_text(encoding="utf-8")
        self.assertIn("[ref:Xiao2010ref39]", text)
        self.assertNotIn("G2 补齐", text)
        self.assertIn("[[Berry曲率]]", text)
        self.assertEqual(rep["after"]["cited"], 2)
        self.assertEqual(rep["after"]["dangling"], [])

    def test_repair_strip_appendix_removes_padding(self):
        """附录凑数段应被移除，正文 wikilink 只计内联。"""
        (self.tdir / "01_background" / "reading-notes.md").write_text(
            "正文 Berry曲率。\n\n## 知识库关联（v8.0.9 G2 补齐）\n"
            "- [[p1]]\n- [[p2]]\n- [[p3]]\n- [[p4]]\n- [[p5]]\n", encoding="utf-8")
        rep = repair.repair_topic(self.tdir, project_root=self.root,
                                   do_reassemble=False)
        self.assertEqual(rep["after"]["wikilinks"], 1)

    def test_repair_isolated_from_global_state(self):
        """隔离目录的修复不得写入状态库登记的生产课题。

        回归用例：v8.0.159 首次实现时 repair_topic 调用 assemble_report
        未传 tdir，assemble 从全局状态库解析目录，导致临时目录的测试
        实际重组装了生产课题（生产报告被误改）。
        """
        from topic_pipeline import assemble as asm, state as tstate

        # 造一个「生产课题」：状态库里登记的目录 + 可校验的文件
        prod = self.root / "research_topics" / "ready" / "prod-topic"
        (prod / "03_scheme").mkdir(parents=True, exist_ok=True)
        (prod / "01_background").mkdir(parents=True, exist_ok=True)
        (prod / "topic-card.md").write_text(
            "- 课题 ID: prod-topic\n- 标题: 生产课题\n- 状态: ready\n", encoding="utf-8")
        (prod / "03_scheme" / "scheme.md").write_text(
            "## S1 步骤一\n方法：x。\n", encoding="utf-8")
        prod_report = prod / "topic-report.md"
        prod_report.write_text("# 生产报告\n\n原始内容\n", encoding="utf-8")
        before = prod_report.read_text(encoding="utf-8")

        # 隔离目录（同名不同路径）
        iso = self.root / "isolated" / "prod-topic"
        (iso / "01_background").mkdir(parents=True, exist_ok=True)
        (iso / "03_scheme").mkdir(parents=True, exist_ok=True)
        (iso / "topic-card.md").write_text(
            "- 课题 ID: prod-topic\n- 标题: 隔离课题\n- 状态: ready\n", encoding="utf-8")
        (iso / "03_scheme" / "scheme.md").write_text(
            "## S1 步骤一\n方法：x。\n", encoding="utf-8")

        # 状态库指向生产目录
        orig_root = constants.TOPICS_ROOT
        constants.TOPICS_ROOT = self.root / "research_topics"
        self.addCleanup(lambda: setattr(constants, "TOPICS_ROOT", orig_root))
        with tstate.state_lock():
            data = tstate.load_state()
            tstate.upsert_topic(data, "prod-topic", {"stage": "ready",
                                                      "dir": str(prod)})
            tstate.save_state(data)

        # 对隔离目录执行重组装——不得影响生产目录
        asm.assemble_report("prod-topic", dry_run=False, tdir=iso)

        self.assertEqual(prod_report.read_text(encoding="utf-8"), before,
                         "隔离目录的重组装污染了生产课题报告")
        self.assertTrue((iso / "topic-report.md").exists(),
                        "隔离目录未被组装")


class CiteIntegrateTest(unittest.TestCase):
    """B3.5 正文引用接入的零 LLM 校验。"""

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        self.tdir = self.root / "topic"
        (self.tdir / "01_background").mkdir(parents=True)
        (self.tdir / "04_references").mkdir(parents=True)
        (self.tdir / "04_references" / "references.bib").write_text(
            BIB_TWO, encoding="utf-8")
        self.addCleanup(self._tmp.cleanup)

    def test_validation_rejects_dangling(self):
        """输出含 bib 外键时必须拒收。"""
        check = cite_integrate._validate(
            "正文 [ref:Xiao2010ref39] [ref:Ghost]", ["Xiao2010ref39", "Haldane2004ref38"], 0)
        self.assertFalse(check["ok"])
        self.assertIn("Ghost", check["dangling"])

    def test_validation_accepts_gain(self):
        """引用数提升且无悬空时通过。"""
        check = cite_integrate._validate(
            "正文 [ref:Xiao2010ref39]", ["Xiao2010ref39", "Haldane2004ref38"], 0)
        self.assertTrue(check["ok"])
        self.assertEqual(check["gains"], 1)

    def test_validation_rejects_no_gain(self):
        """无增益（未接入新引用）时不改盘。"""
        check = cite_integrate._validate(
            "正文没有引用", ["Xiao2010ref39"], 0)
        self.assertFalse(check["ok"])

    def test_extract_body_strips_fence(self):
        """LLM 输出可能带代码块围栏，应剥离。"""
        out = cite_integrate._extract_body("```markdown\n正文内容\n```")
        self.assertEqual(out, "正文内容")

    def test_extract_body_strips_lead_in_and_fence_and_tail(self):
        """解说前缀 + 4 反引号围栏 + 尾部说明的输出只留正文。

        回归用例：v8.0.160 moire 包实测，hermes agent 输出形如
        「验证完成……\n\n新增标记：20 个插入。以下是完整的重写后正文：\n
        ````markdown\n{正文}\n````\n\n接入说明（简）：……」，
        旧 _extract_body 整段落盘污染了正文。
        """
        raw = (
            "验证完成。已通过参考文献列表确认了每个关键词对应的具体论文。\n\n"
            "新增标记：20 个插入。以下是完整的重写后正文：\n\n"
            "````markdown\n"
            "## 2609.20085\n\n正文论断 [ref:Key1]。\n"
            "````\n\n"
            "接入说明（简）：新增 20 处标记；未写入任何文件。\n"
        )
        out = cite_integrate._extract_body(raw)
        self.assertEqual(out, "## 2609.20085\n\n正文论断 [ref:Key1]。")
        self.assertNotIn("验证完成", out)
        self.assertNotIn("接入说明", out)
        self.assertNotIn("````", out)

    def test_integrate_rejects_residual_commentary(self):
        """剥离后仍残留解说/篇幅异常的输出不得落盘。"""
        p = self.tdir / "01_background" / "reading-notes.md"
        p.write_text("Berry曲率是本课题的核心观测量。\n" * 20, encoding="utf-8")

        def mock(profile, prompt, timeout=0):
            body = prompt.split("【待接入正文】\n", 1)[-1]
            # 模拟：正文 + 大段无标志解说（不匹配围栏/前缀/接入说明模式，
            # 只有篇幅异常分支能拦住）
            return {"success": True,
                    "output": body + " [ref:Xiao2010ref39]\n\n"
                    "Additional verification notes: " + "x" * 400,
                    "error": ""}

        res = cite_integrate.integrate_citations("topic", self.tdir, runner=mock,
                                                 dry_run=False)
        self.assertEqual(res["gains"], 0)
        self.assertTrue(any("残留" in e or "长度异常" in e for e in res["errors"]),
                        res["errors"])

    def test_integrate_with_mock_runner(self):
        """mock runner 接入引用后应计增益。"""
        p = self.tdir / "01_background" / "reading-notes.md"
        # 正文体量须达阈值（_pick_targets 的 min_len=200）
        p.write_text("Berry曲率是本课题的核心观测量。\n" * 20, encoding="utf-8")

        def mock(profile, prompt, timeout=0):
            body = prompt.split("【待接入正文】\n", 1)[-1]
            return {"success": True, "output": body + " [ref:Xiao2010ref39]",
                    "error": ""}

        res = cite_integrate.integrate_citations("topic", self.tdir, runner=mock,
                                                 dry_run=True)
        self.assertGreater(res["gains"], 0)
        self.assertEqual(res["files"][0]["dangling"], [])

    def test_integrate_skips_tiny_files(self):
        """过短的正文不进入 LLM 流程（无实质内容可接入）。"""
        p = self.tdir / "01_background" / "tiny.md"
        p.write_text("很短。\n", encoding="utf-8")

        def mock(profile, prompt, timeout=0):  # 不应被调用
            raise AssertionError("不应调用 runner")

        res = cite_integrate.integrate_citations("topic", self.tdir, runner=mock,
                                                 dry_run=True)
        self.assertEqual(res["gains"], 0)

    def test_prompt_contains_absolute_path(self):
        """prompt 必须给出绝对路径。

        回归用例：v8.0.159 实现只传文件名（reading-notes.md），hermes agent
        收到后在仓库内自行搜索同名文件，命中 v7 遗留域
        （research_proposals/optimizing/<id>/02_literature/reading-notes.md）
        并把改写结果写进 legacy 目录——v8 正文反而没被改到
        （2026-11-23 实测三例）。
        """
        p = self.tdir / "01_background" / "reading-notes.md"
        p.write_text("Berry曲率是本课题的核心观测量。\n" * 20, encoding="utf-8")

        seen = {}

        def mock(profile, prompt, timeout=0):
            seen["prompt"] = prompt
            body = prompt.split("【待接入正文】\n", 1)[-1]
            return {"success": True, "output": body + " [ref:Xiao2010ref39]",
                    "error": ""}

        cite_integrate.integrate_citations("topic", self.tdir, runner=mock,
                                           dry_run=True)
        self.assertIn(str(p.resolve()), seen["prompt"],
                      "prompt 未包含正文绝对路径")
        self.assertNotIn("【正文文件】reading-notes.md", seen["prompt"],
                         "prompt 仍只给文件名")


class LegacyWriteGuardTest(unittest.TestCase):
    """R3.6 legacy 域写入护栏。"""

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        self.tdir = self.root / "research_topics" / "ready" / "topic-a"
        (self.tdir / "01_background").mkdir(parents=True)
        (self.tdir / "04_references").mkdir(parents=True)
        (self.tdir / "04_references" / "references.bib").write_text(
            BIB_TWO, encoding="utf-8")
        legacy = self.root / "research_proposals" / "optimizing" / "topic-a" / "02_literature"
        legacy.mkdir(parents=True)
        self.legacy_file = legacy / "reading-notes.md"
        self.legacy_file.write_text("v7 遗留旧稿：不应被改写。\n", encoding="utf-8")
        wiki = self.root / "knowledge" / "wiki" / "concepts"
        wiki.mkdir(parents=True)
        (wiki / "Berry曲率.md").write_text(
            '---\ntitle: "Berry曲率"\n---\n\n# Berry曲率\n\n内容\n', encoding="utf-8")
        self.addCleanup(self._tmp.cleanup)

    def test_guard_rolls_back_legacy_write(self):
        """LLM 步骤写进 legacy 域时必须检出并内容级回滚。"""
        original = self.legacy_file.read_text(encoding="utf-8")

        def rogue(profile, prompt, timeout=0):
            # 模拟 hermes agent 自行改写仓库内同名文件
            self.legacy_file.write_text(
                "v7 遗留旧稿：不应被改写。\n被 agent 覆写 [ref:Xiao2010ref39]\n",
                encoding="utf-8")
            body = prompt.split("【待接入正文】\n", 1)[-1]
            return {"success": True, "output": body + " [ref:Xiao2010ref39]",
                    "error": ""}

        (self.tdir / "01_background" / "reading-notes.md").write_text(
            "Berry曲率是本课题的核心观测量。\n" * 20, encoding="utf-8")

        rep = repair.repair_topic(self.tdir, project_root=self.root,
                                   do_reassemble=False, llm_integrate=True,
                                   runner=rogue)
        steps = {s["step"]: s for s in rep["steps"]}
        guard = steps["R3.6_legacy_write_guard"]
        self.assertTrue(guard["violation"], "越界写入未检出")
        self.assertEqual(guard["restored"],
                         ["research_proposals/optimizing/topic-a/02_literature/reading-notes.md"])
        self.assertEqual(self.legacy_file.read_text(encoding="utf-8"), original,
                         "legacy 域文件未回滚")

    def test_guard_clean_when_no_legacy_write(self):
        """无越界写入时护栏不报违规。"""
        def clean(profile, prompt, timeout=0):
            body = prompt.split("【待接入正文】\n", 1)[-1]
            return {"success": True, "output": body + " [ref:Xiao2010ref39]",
                    "error": ""}

        (self.tdir / "01_background" / "reading-notes.md").write_text(
            "Berry曲率是本课题的核心观测量。\n" * 20, encoding="utf-8")

        rep = repair.repair_topic(self.tdir, project_root=self.root,
                                   do_reassemble=False, llm_integrate=True,
                                   runner=clean)
        steps = {s["step"]: s for s in rep["steps"]}
        self.assertFalse(steps["R3.6_legacy_write_guard"]["violation"])


if __name__ == "__main__":
    unittest.main(verbosity=2)

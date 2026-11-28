# -*- coding: utf-8 -*-
"""课题启动包管线（v8）——验收自检（A1-A4 + G1-G2，零 LLM）。

六项判据逐项取证（docs/WORKBENCH-ARCHITECTURE.md §4）：全过 → 自动晋级
ready；不过 → 缺口清单写回课题卡与状态，同缺口补 2 次仍不过 → needs_human
挂起等人裁决。

用法示例：
    python3 scripts/topic_pipeline.py --check general-mos2-hhg-20261116
"""
from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from . import citations, state
from .card import append_card_event
from .constants import (
    A1_MIN_RECENT,
    A1_MIN_SOURCES,
    A1_RECENT_MONTHS,
    A2_NOVELTY_THRESHOLD,
    A3_MIN_STEPS,
    A4_MIN_CITED_RATIO,
    GAP_REPAIR_LIMIT,
    G1_REPORT_MAX_CHARS,
    G2_MIN_WIKILINKS,
    STAGES,
)

# 近 24 个月判定：文件名/锚点中的年份 >= 当前年 - 2
import datetime as _dt
_RECENT_YEAR = _dt.date.today().year - 2


def _year_of(name: str) -> int:
    m = re.search(r"(20\d{2})", name or "")
    return int(m.group(1)) if m else 0


def _iter_md(tdir: Path, rel: str) -> List[Path]:
    d = tdir / rel
    if not d.exists():
        return []
    return [p for p in sorted(d.rglob("*.md")) if p.stat().st_size >= 200 and p.name != "topic-card.md"]


def _kb_wikilinks(tdir: Path) -> List[str]:
    """收集课题目录下所有 [[wikilink]]（去重）。"""
    links: set = set()
    for p in tdir.rglob("*.md"):
        try:
            links.update(re.findall(r"\[\[([^\]]+)\]\]", p.read_text(encoding="utf-8")))
        except Exception:
            continue
    return sorted(links)


def _is_kb_entry(key: str, entry: str) -> bool:
    """非论文条目：键名以 KB 开头，或 source 指向知识库的**非论文页**（方法 / 概念 / 综述 / 项目页）。

    知识库里的论文页（knowledge/wiki/papers/…）是一篇真实论文的蒸馏笔记——溯源指向它的条目
    仍是论文，要计入文献数。v8.0.167 初版把所有指向 knowledge/wiki/ 的条目都排除了，
    2026-11-28 实测 keldysh 包 12 条文献全部因此被算成 0（A1 误判），总览的实引论文数也偏低。
    """
    if key.startswith("KB"):
        return True
    m = re.search(r"knowledge[/\\]wiki[/\\]([^/\\}\s;]+)", citations._entry_field(entry, "source") + " " + entry)
    return bool(m) and m.group(1).lower() != "papers"


def _cited_refs(tdir: Path) -> Tuple[List[str], int]:
    """正文实际引用到的 bib 条目键 + 其中出版年落在近 24 个月的篇数。

    v8.0.164：「背景调研充分」的文献量按这个口径计——不依赖笔记文件的目录布局
    （v8 原生包是每篇一个 note-*.md，NSDR 是核心文献组 + 文献地图，v7 迁移包是
    汇总的 reading-notes.md），也不再被 gap-report / README / 校准说明这类过程
    文档凑数（旧实现 18 个就绪包里 16 个靠它过 A1，真实论文笔记只有 4–6 篇）。
    """
    bib = tdir / "04_references" / "references.bib"
    if not bib.exists():
        return [], 0
    entries = citations._bib_entries(bib.read_text(encoding="utf-8"))
    keys = [k for k, _ in entries]
    try:
        body = citations.body_text(tdir, include_report=False)
        res = citations.resolve_citations(
            body, keys, citations.build_number_map(tdir, keys),
            # v8.0.167：正文直接写出条目键、或以 [[链接]] 引用条目 source 所指的知识库页，同样算实引
            extra_cited=citations.other_cited_keys(body, entries))
    except Exception:  # noqa: BLE001
        return [], 0
    # 「文献」= 论文条目。writer 会把用到的知识库方法页 / 概念页登记成 @misc 条目
    # （2026-11-27 首个真实深研包：36 条里 15 条是知识库页），它们是方法素材，不计入文献数。
    year_of = {k: _year_of(citations._entry_field(e, "year")) for k, e in entries if not _is_kb_entry(k, e)}
    cited = [k for k in res["cited_keys"] if k in year_of]
    return cited, sum(1 for k in cited if year_of.get(k) and year_of[k] >= _RECENT_YEAR)


def _paper_notes(tdir: Path) -> Tuple[List[Path], int]:
    """每篇论文一个的笔记文件（note-*.md）及其出版年落在近 24 个月的篇数。"""
    notes = [p for p in _iter_md(tdir, "01_background") if p.name.startswith("note-")]
    years = []
    for p in notes:
        y = _year_of(p.name)
        if not y:
            try:
                y = _year_of(p.read_text(encoding="utf-8")[:2000])
            except Exception:  # noqa: BLE001
                y = 0
        years.append(y)
    return notes, sum(1 for y in years if y and y >= _RECENT_YEAR)


#: 报告的一级分节标题（B4 模板：## 一、… / ## 二、…）；节选内容里的 ## 标题不带序号
_REPORT_SECTION_HEAD = re.compile(r"^##\s[一二三四五六七八九十]+、", re.M)


def _report_section(report_text: str, title: str) -> str:
    """报告里标题含 title 的分节正文（找不到返回空串）。

    截止于下一个带序号的分节标题——节选进来的正文自带 ## 标题（如文献地图的
    「## 领域地图」），不能当成分节边界。
    """
    m = re.search(r"^##\s[^\n]*" + re.escape(title) + r"[^\n]*\n", report_text or "", re.M)
    if not m:
        return ""
    rest = report_text[m.end():]
    n = _REPORT_SECTION_HEAD.search(rest)
    return rest[:n.start()] if n else rest


def check_a1(tdir: Path, report_text: Optional[str] = None) -> Dict[str, Any]:
    """A1 背景调研充分：文献 ≥8 篇（近 24 个月 ≥3）+ KB 页 wikilink ≥3 + 报告背景节非占位。

    v8.0.164 起文献量 = max(正文实际引用的参考文献, 每篇论文一个的笔记文件)，
    两种证据形态任一满足即可；近 24 个月的篇数同口径取大。
    """
    notes, recent_notes = _paper_notes(tdir)
    cited, recent_cited = _cited_refs(tdir)
    n_sources = max(len(notes), len(cited))
    recent = max(recent_notes, recent_cited)
    kb_links = [l for l in _kb_wikilinks(tdir) if "wiki" in l or "/" not in l]
    bg_section = _report_section(report_text, "背景调研摘要") if report_text is not None else None
    bg_ok = True if bg_section is None else (bool(bg_section.strip()) and not bg_section.strip().startswith("（产物缺失"))
    passed = (n_sources >= A1_MIN_SOURCES and recent >= A1_MIN_RECENT
              and len(kb_links) >= 3 and bg_ok)
    return {
        "code": "A1", "name": "背景调研充分", "passed": passed,
        "evidence": {
            "note_files": n_sources, "recent_count": recent,
            "paper_notes": len(notes), "cited_refs": len(cited), "recent_cited": recent_cited,
            "recent_year_floor": _RECENT_YEAR, "kb_wikilinks": len(kb_links),
            "report_background": bg_ok,
        },
        "gaps": [g for g, bad in (
            (f"文献 {n_sources} < {A1_MIN_SOURCES}（论文笔记 {len(notes)} 篇 / 正文实引参考文献 {len(cited)} 篇，取大）",
             n_sources < A1_MIN_SOURCES),
            (f"近 24 个月文献 {recent} < {A1_MIN_RECENT}", recent < A1_MIN_RECENT),
            ("报告「背景调研摘要」为占位（缺 literature-map.md，亦无可用的文献阅读笔记）", not bg_ok),
        ) if bad],
    }


_STATEMENT_HEAD = re.compile(r"^#{1,4}\s[^\n]*问题一句话陈述[^\n]*\n", re.M)
_NOVELTY_HEAD = re.compile(r"^#{1,4}\s[^\n]*(?:新颖性对照|差异点)[^\n]*\n", re.M)
_QUESTION_RE = re.compile(r"[？?]|能否|能不能|可否|是否|有无|如何|怎样|为何|为什么|何以|什么|哪些|哪种|多大|多长|多少")
_NOVELTY_MIN_CHARS = 30    # 新颖性对照正文（去空白、去引用说明行）的最小字数
_NOVELTY_MIN_ITEMS = 2     # 新颖性对照至少列出的对照条目数


def _section_body(text: str, head: "re.Pattern[str]") -> str:
    """标题下的节内容：取到**同级或更高级**的下一个标题为止。

    v8.0.167：此前取到「任意级别的下一个标题」为止——新颖性对照节若用 ### 子标题
    分组（2026-11-27 首个真实深研包：「3.1 与最近邻外部工作的差异 / 3.2 与本库既有
    课题的差异」），节内容在第一个子标题处就被截成空，实质内容全被漏读。
    """
    m = head.search(text)
    if not m:
        return ""
    level = len(re.match(r"#+", m.group(0)).group(0))
    rest = text[m.end():]
    n = re.search(r"^#{1,%d}\s" % level, rest, re.M)
    return rest[:n.start()] if n else rest


#: 新颖性对照条目的行首形态：编号项 / 列表项 / N1 / 「差异 N」「对照 N」引导的条目
_NOVELTY_ITEM_RE = re.compile(r"^(?:\d+[.、)）]|[-*•]|[Nn]\d+\b|(?:差异|对照|不同点?|区别)\s*\d)")


def _novelty_items(body: str) -> int:
    """新颖性对照里的条目数：列表项 / 编号项 / 「差异 N」条目 / 带编号且点明是对照的子标题 / 表格行。"""
    items = 0
    for l in body.splitlines():
        raw = l.strip()
        if not raw or raw.startswith(">"):
            continue
        s = re.sub(r"^(?:\*\*|__)+\s*", "", raw)        # 去掉加粗装饰（「**差异 1 — …**」）
        if _NOVELTY_ITEM_RE.match(s):
            items += 1
        elif re.match(r"^#{3,6}\s*\d+[.．、-]\d*", s) and re.search(r"差异|对照|不同|区别", s):
            items += 1
        elif re.match(r"^\|.*\|\s*$", raw) and not re.match(r"^\|[\s:\-|]+\|\s*$", raw):
            items += 1
    return items


def check_a2(tdir: Path, topic_id: str, rec: Dict[str, Any]) -> Dict[str, Any]:
    """A2 问题定位清晰（v8.0.164 做实）。

    problem.md 存在 + 「问题一句话陈述」是一句可判定的问题 + 「新颖性对照」节有
    实质内容（≥2 条对照条目）+ 与库内课题相似度 <0.50。

    旧实现只做关键词匹配：迁移包第 3 行的迁移说明「新颖性对照…待深研补齐」
    本身就含这四个字，于是 16/18 个就绪包在没有任何对照的情况下通过了 A2；
    一句话陈述也不检查是不是问题——多数迁移包写的是「知识簇综合：…」领域综述。
    """
    prob = tdir / "02_problem" / "problem.md"
    exists = prob.exists() and prob.stat().st_size >= 200
    has_statement = is_question = has_novelty = False
    statement_chars = novelty_chars = novelty_items = 0
    if exists:
        text = prob.read_text(encoding="utf-8")
        statement = ""
        for line in _section_body(text, _STATEMENT_HEAD).splitlines():
            # 剥掉行首装饰（引用符、加粗、列表符、表格线）——原生包把陈述写成
            # 「> **…是否存在…能否…？**」一条引用加粗行，不能因引用符而漏读
            s = re.sub(r"^[\s>*\-–—|`#]+", "", line)
            s = re.sub(r"\[\[([^\]|]+)\]\]", r"\1", s).strip()
            if s and not s.startswith(("迁移自", "注：", "注:")):
                statement = s
                break
        statement_chars = len(re.sub(r"\s", "", statement))
        has_statement = statement_chars >= 15
        is_question = bool(statement) and bool(_QUESTION_RE.search(statement))
        novelty = _section_body(text, _NOVELTY_HEAD)
        # 引用说明行（> 开头，如迁移说明「待深研补齐」）不算对照内容
        substantive = "\n".join(l for l in novelty.splitlines() if not l.lstrip().startswith(">"))
        novelty_chars = len(re.sub(r"\s", "", substantive))
        novelty_items = _novelty_items(novelty)
        has_novelty = novelty_chars >= _NOVELTY_MIN_CHARS and novelty_items >= _NOVELTY_MIN_ITEMS
    nov_score = (rec.get("novelty") or {}).get("max_score", 0.0)
    passed = exists and has_statement and is_question and has_novelty and nov_score < A2_NOVELTY_THRESHOLD
    gaps = []
    if not exists:
        gaps.append("02_problem/problem.md 缺失")
    else:
        if not has_statement:
            gaps.append("problem.md 缺「问题一句话陈述」节（或陈述为空）")
        elif not is_question:
            gaps.append("一句话陈述不是可判定的问题（未见疑问/判定形式，疑似领域综述）")
        if not has_novelty:
            gaps.append(f"缺有实质内容的「新颖性对照」节（须 ≥{_NOVELTY_MIN_ITEMS} 条对照条目；"
                        "仅写「待深研补齐」的迁移说明不算）")
    return {
        "code": "A2", "name": "问题定位清晰", "passed": passed,
        "evidence": {"problem_md": exists, "statement": has_statement,
                     "statement_chars": statement_chars, "is_question": is_question,
                     "novelty_section": has_novelty, "novelty_chars": novelty_chars,
                     "novelty_items": novelty_items, "novelty_score": nov_score},
        "gaps": gaps,
    }


#: 方案步骤节的标题（v8.0.171）：`## S1 …` / `## 一、S1 …` / `### S2：…`——S 号之前允许中文序号前缀。
#: 此前只认「标题以 S 加数字开头」：2026-11-28 首版 Floquet 方案写的是「## 一、S1 基准层…」（五步齐全、
#: 每步含判据），被判 0 步，白做了一次 7 分钟的方案重研。deep_research._scheme_is_migration_draft 同用此式。
STEP_HEAD_RE = re.compile(r"^#{1,3}\s*(?:[一二三四五六七八九十百]+[、.．:：]\s*)?S\d+(?!\d|\.\d)", re.M)
#: 步骤标题全行，带步骤号（v8.0.179）。步骤**内**的小节标题（`### S1.4 判据`）与文末的索引小节
#: （`### S1 引用的方法页与参数`）不是步骤，归入所属步骤——2026-11-28 完善头两个旧课题时实测：五步齐全、每步
#: 带判据小节的方案被切成 35 个「步骤」（24 个没有判据），另一份六步方案因文末的方法页索引被判「缺判据」，
#: 两份都白重研了一遍。
_STEP_LINE_RE = re.compile(r"^#{1,3}\s*(?:[一二三四五六七八九十百]+[、.．:：]\s*)?S(\d+)(?:\.\d+)?(?!\d|\.\d)[^\n]*", re.M)


def step_blocks(text: str) -> Dict[str, str]:
    """方案里每个步骤（S1..Sn）的正文合集 {步骤号: 文本}（按出现顺序；小节与索引小节并入所属步骤）。"""
    src = text or ""
    heads = list(_STEP_LINE_RE.finditer(src))
    out: Dict[str, List[str]] = {}
    for i, m in enumerate(heads):
        end = heads[i + 1].start() if i + 1 < len(heads) else len(src)
        out.setdefault(m.group(1), []).append(src[m.end():end])
    return {k: "\n".join(v) for k, v in out.items()}


def step_heading_count(text: str) -> int:
    """方案里步骤（S1..Sn）的个数（按步骤号计，小节标题不单算）。"""
    return len(step_blocks(text))


def check_a3(tdir: Path, report_text: Optional[str] = None) -> Dict[str, Any]:
    """A3 方案分解明确：scheme.md ≥3 步骤节 + 每步判据 + 首月路线 + 方法素材包。

    v8.0.164：传入报告文本时另查报告本身含「首月路线」——报告是启动包的入口，
    方案节只是节选，旧实现里 11/18 个就绪包的报告因截断而不含首月路线。
    """
    scheme = tdir / "03_scheme" / "scheme.md"
    exists = scheme.exists() and scheme.stat().st_size >= 200
    steps = 0
    all_have_criteria = False
    has_first_month = False
    if exists:
        text = scheme.read_text(encoding="utf-8")
        blocks = step_blocks(text)
        steps = len(blocks)
        has_first_month = bool(re.search(r"首月路线", text))
        all_have_criteria = bool(blocks) and all("判据" in b for b in blocks.values())
    pack = (tdir / "03_scheme" / "kb-methods-pack.md").exists()
    report_has_first_month = report_text is None or "首月路线" in (report_text or "")
    passed = exists and steps >= A3_MIN_STEPS and all_have_criteria and has_first_month and pack \
        and report_has_first_month
    gaps = []
    if not exists:
        gaps.append("03_scheme/scheme.md 缺失")
    else:
        if steps < A3_MIN_STEPS:
            gaps.append(f"步骤数 {steps} < {A3_MIN_STEPS}")
        if not all_have_criteria:
            gaps.append("存在缺「判据」的步骤")
        if not has_first_month:
            gaps.append("缺「首月路线」节")
        if not pack:
            gaps.append("03_scheme/kb-methods-pack.md 缺失（方法素材包未挂载）")
    if exists and has_first_month and not report_has_first_month:
        gaps.append("报告未含「首月路线」（方案节被截断，须重组装）")
    return {
        "code": "A3", "name": "方案分解明确", "passed": passed,
        "evidence": {"scheme_md": exists, "steps": steps,
                     "all_steps_criteria": all_have_criteria,
                     "first_month": has_first_month, "methods_pack": pack,
                     "report_first_month": report_has_first_month},
        "gaps": gaps,
    }


#: bib 条目的 source 溯源行：`source: <…>`（提示词写法）或标准 bib 字段
#: `source = {…}` / `source = "…"`（v8.0.167：2026-11-27 首个真实深研包 36 条全写成了
#: bib 字段——对 bib 解析器而言这才是合法写法——旧检测只认冒号，判「36 条缺溯源行」）
_SOURCE_TRACE_RE = re.compile(
    r"""^\s*source\s*(?:=\s*(?:\{[^}]+\}|"[^"]+"|'[^']+'|\S+)|:\s*\S)""", re.M | re.I)


def check_a4(tdir: Path, report_text: str) -> Dict[str, Any]:
    """A4 参考文献真实（v8.0.159 双向硬门）。

    ① 结构：bib 非空 + 每条带 source 溯源行（`source: …` 或 `source = {…}` 均可）
    ② 正向：正文引用标记必须全部解析到 bib 条目（无悬空）
    ③ 反向：bib 条目须被正文实际引用，覆盖率 ≥ A4_MIN_CITED_RATIO

    「正文」口径见 topic_pipeline.citations.body_text：只统计课题自身产物，
    排除 references-source.md（待引目标表）、*-source.md（v7 原稿留存）、
    kb-methods-pack.md 与 topic-card.md。
    """
    bib = tdir / "04_references" / "references.bib"
    exists = bib.exists()
    n_entries = n_source = 0
    keys: List[str] = []
    entries: List[str] = []
    if exists:
        text = bib.read_text(encoding="utf-8")
        entries = re.split(r"(?=^@\w+\{)", text, flags=re.M)
        entries = [e for e in entries if e.strip().startswith("@")]
        n_entries = len(entries)
        for e in entries:
            m = re.match(r"@\w+\{([^,]+),", e.strip())
            if m:
                keys.append(m.group(1).strip())
            if _SOURCE_TRACE_RE.search(e):
                n_source += 1

    # 正文口径文本 + 引用解析
    body = citations.body_text(tdir)
    num_map = citations.build_number_map(tdir, keys)
    res = citations.resolve_citations(body, keys, num_map,
                                      extra_cited=citations.other_cited_keys(body, list(zip(keys, entries))))
    dangling = res["dangling"]
    ratio = res["cited_ratio"]

    # 悬空分级（v8.0.159）：
    #   可修悬空 = 实键形式（[ref:Key]）——键名写错或引用了不存在的条目，
    #                属实质缺陷，必须修，且可由 R1/人工修复。
    #   不可修悬空 = 序号形式（[20]）——v7 迁移包正文的角标指向该包
    #                已丢失的编号表（references-source.md 为空文件），
    #                属迁移遗留、不可恢复；如实报告，不阻塞判据。
    recoverable = [d for d in dangling if not d.isdigit()]
    unrecoverable = [d for d in dangling if d.isdigit()]

    passed = (exists and n_entries > 0 and n_source == n_entries
              and not recoverable and ratio >= A4_MIN_CITED_RATIO)
    gaps = []
    if not exists:
        gaps.append("04_references/references.bib 缺失")
    else:
        if n_entries == 0:
            gaps.append("bib 无条目")
        if n_source < n_entries:
            gaps.append(f"{n_entries - n_source} 条 bib 缺 source 溯源行")
        if recoverable:
            gaps.append(f"正文引用了 bib 中不存在的键: {','.join(recoverable[:5])}")
        if unrecoverable:
            # 不阻塞判据（v8.0.159 起如此）。v8.0.167 改中性表述：v7 迁移包里是随迁移丢失的
            # 编号表角标；v8 原生包里多为转引原文句子自带的来源编号（2026-11-27 实测）。
            gaps.append(
                f"正文有 {len(unrecoverable)} 个未能对应到文献库的数字角标"
                f"（{','.join(unrecoverable[:5])}；v7 迁移包为编号表随迁移丢失，v8 原生包多为"
                f"转引原文自带的来源编号；不阻塞判据，可在定稿时清理）")
        if ratio < A4_MIN_CITED_RATIO:
            gaps.append(
                f"正文引用覆盖率 {ratio * 100:.0f}% < {A4_MIN_CITED_RATIO * 100:.0f}%"
                f"（{res['cited_count']}/{n_entries} 条 bib 被正文实际引用）")
    return {
        "code": "A4", "name": "参考文献真实", "passed": passed,
        "evidence": {"bib": exists, "entries": n_entries, "with_source": n_source,
                     "cited": res["cited_count"], "cited_ratio": round(ratio, 3),
                     "min_ratio": A4_MIN_CITED_RATIO,
                     "uncited": len(res["uncited_bib"]),
                     "dangling": dangling[:5],
                     "dangling_recoverable": recoverable[:5],
                     "dangling_unrecoverable": unrecoverable[:5]},
        "gaps": gaps,
    }


def check_g1(report_chars: int) -> Dict[str, Any]:
    passed = report_chars <= G1_REPORT_MAX_CHARS
    return {
        "code": "G1", "name": "篇幅约束", "passed": passed,
        "evidence": {"report_chars": report_chars, "limit": G1_REPORT_MAX_CHARS},
        "gaps": [f"报告 {report_chars} 字符 > {G1_REPORT_MAX_CHARS} 上限"] if not passed else [],
    }


def malformed_wikilinks(text: str) -> List[str]:
    """找出切坏的 wikilink（形如 ``[[X]]YY]]``，v8.0.164）。

    成因：内联链接注入在归一化文本上匹配、却按页面标题的原始长度切原文，
    原文写法与标题长度不同时吃字/留字（实测 8 个包 13 处，如 ``[[RABBIT]]ITT]]``）。
    合法的相邻链接之间必有 ``[[``，故「]] 后 1–12 个非括号字符再接 ]]」即坏链接。
    """
    return re.findall(r"\[\[[^\[\]\n]+\]\][^\[\]\n]{1,12}\]\]", text or "")


def check_g2(rec: Dict[str, Any], report_text: str, tdir: Path = None) -> Dict[str, Any]:
    """G2 关联明确（v8.0.159 加严；v8.0.164 查坏链接）：related 字段存在 + 正文 wikilink ≥5 + 无切坏的链接。

    v8.0.159 起 wikilink 只认**课题正文**内联的链接，剔除 v8.0.9
    「知识库关联（G2 补齐）」附录段的贡献——该附录是为过门而贴的独立段落，
    其链接与正文无因果关系，计入即失去把关意义。

    正文口径见 topic_pipeline.citations.body_text。
    """
    has_related_field = "related" in (rec or {})
    broken: List[str] = []
    if tdir is not None:
        body = citations.body_text(tdir)
        broken = malformed_wikilinks(body)
        links = citations.body_wikilinks(body)
        n_links = len(links)
        # 附录贡献 = 报告全文 wikilink 数 − 剔除附录段后的 wikilink 数
        report_links = set(re.findall(r"\[\[([^\]]+)\]\]", report_text or ""))
        kept_links = set(citations.body_wikilinks(report_text or ""))
        appendix = len(report_links - kept_links)
    else:
        # 兼容旧调用：仅报告文本时，至少剔除附录段
        links = citations.body_wikilinks(report_text or "")
        n_links = len(links)
        report_links = set(re.findall(r"\[\[([^\]]+)\]\]", report_text or ""))
        appendix = len(report_links - set(links))
    passed = has_related_field and n_links >= G2_MIN_WIKILINKS and not broken
    gaps = []
    if not has_related_field:
        gaps.append("课题状态缺 related 字段（空关联也须显式声明 []）")
    if n_links < G2_MIN_WIKILINKS:
        gaps.append(f"正文 wikilink {n_links} < {G2_MIN_WIKILINKS}"
                    + ("（附录补齐段不计入）" if appendix else ""))
    if broken:
        gaps.append(f"正文存在 {len(broken)} 处切坏的 wikilink（如 {broken[0][:40]}）")
    return {
        "code": "G2", "name": "关联明确", "passed": passed,
        "evidence": {"related_field": has_related_field, "wikilinks": n_links,
                     "appendix_excluded": appendix, "min_wikilinks": G2_MIN_WIKILINKS,
                     "malformed_links": len(broken), "related_topics": len((rec or {}).get("related") or [])},
        "gaps": gaps,
    }


def check_topic(topic_id: str, dry_run: bool = False, count_failures: bool = True) -> Dict[str, Any]:
    """对单个课题执行六项验收自检；全过自动晋级 ready。

    v8.0.167：人工复检（count_failures=False）撞上正在进行的深研时只做预览——不落盘、不晋级、
    不搬目录。2026-11-27 实况：B3 还在跑，工作台上的「组装 + 验收自检」把课题晋级到 ready/，
    目录被搬走，worker 回到旧路径收尾时崩溃，最后的快照提交也随之丢失。
    """
    if not dry_run and not count_failures:
        from . import deep_research
        if deep_research.deep_dive_in_progress(topic_id):
            out = check_topic(topic_id, dry_run=True, count_failures=False)
            out["deep_dive_running"] = True
            out["preview_only"] = "深研进行中：人工复检仅预览，不晋级、不落盘"
            return out
    tdir_path = state.topic_dir(topic_id)
    if tdir_path is None:
        return {"success": False, "error": f"课题不存在或目录缺失: {topic_id}"}
    tdir = Path(tdir_path)
    data = state.load_state()
    rec = state.get_topic(data, topic_id) or {}

    report_path = tdir / "topic-report.md"
    report_text = report_path.read_text(encoding="utf-8") if report_path.exists() else ""
    report_chars = len(re.sub(r"\s", "", report_text))

    # v8.0.164：课题间关联先于验收落盘（related + related_auto），G2 取其结果为证；
    # dry-run 只计算不写。失败不阻塞验收（关联是取证项，不是硬门）。
    try:
        from . import related
        related.link([topic_id], apply=not dry_run)
        rec = state.get_topic(state.load_state(), topic_id) or rec
    except Exception:  # noqa: BLE001 —— 关联失败不影响六项判据
        pass

    results = [
        check_a1(tdir, report_text),
        check_a2(tdir, topic_id, rec),
        check_a3(tdir, report_text),
        check_a4(tdir, report_text),
        check_g1(report_chars),
        check_g2(rec, report_text, tdir),
    ]
    failed = [r for r in results if not r["passed"]]
    all_gaps = sorted({g for r in failed for g in r["gaps"]})
    stage = rec.get("stage", "")
    verdict = {
        "topic_id": topic_id,
        "stage": stage,
        "passed": not failed,
        "results": results,
        "gaps": all_gaps,
    }
    # v8.0.161：阶段目录一致性——目录位置须与状态一致、无跨阶段副本、启动包须有
    # 报告。不一致时即使六项全过也不晋级、不清缺口（挂 needs_human 等人合并）。
    dir_issues = state.stage_dir_issues(topic_id, stage, require_report=stage in ("ready", "active"))
    if dir_issues:
        verdict["dir_issues"] = dir_issues

    if dry_run:
        return {"success": True, "dry_run": True, "verdict": verdict}

    # 自检结果落盘
    (tdir / "kickoff-check.json").write_text(
        json.dumps(verdict, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    if verdict["passed"] and dir_issues:
        state.flag_dir_conflict(topic_id, dir_issues)
        append_card_event(tdir / "topic-card.md",
                          f"{state._now()} 阶段目录不一致，已挂 needs_human（须人工合并）: {'；'.join(dir_issues)}")
        return {"success": False, "topic_id": topic_id, "error": "；".join(dir_issues),
                "stage_dir_conflict": True, "verdict": verdict}
    if verdict["passed"]:
        # v8.0.15：过检清零缺口标记对任意阶段生效——ready/active 课题复检全过时
        # 同样清残留（bsv 实例：晋级前已 in ready，旧 check_gaps 长期残留与
        # kickoff-check.json passed=true 矛盾）；目录搬移仍仅 kickoff→ready。
        with state.state_lock():
            data = state.load_state()
            state.upsert_topic(data, topic_id,
                               {"deep_dive_gaps": [], "check_gaps": [], "needs_human": False,
                                "stage_dir_conflict": []})
            state.save_state(data)
    if verdict["passed"] and stage in ("kickoff",):
        # v8.0.1：transition 统一入口（状态 + 目录搬移一致；check 文件已落盘随目录走）
        try:
            moved = state.transition(topic_id, "ready", "验收自检全过，启动包就绪")
        except state.StageDirConflict as e:
            # v8.0.161：目标 ready/ 已有残留目录——状态未动，挂起等人合并
            state.flag_dir_conflict(topic_id, [str(e)])
            append_card_event(tdir / "topic-card.md", f"{state._now()} 晋级受阻 → needs_human: {e}")
            return {"success": False, "topic_id": topic_id, "error": str(e),
                    "stage_dir_conflict": True, "verdict": verdict}
        new_tdir = Path(moved["dir"]) if moved.get("dir") else tdir
        append_card_event(new_tdir / "topic-card.md",
                          f"{state._now()} 验收自检全过 → ready（启动包就绪，待人工启动）")
    elif failed:
        # count_failures=False：人工复检（工作台「验收自检」按钮 / 命令行 --check）。只回写缺口
        # 清单供人看，不累计「补齐次数」、不改挂起标记——那个上限约束的是自动修复的尝试次数。
        # v8.0.167 背景：2026-11-27 深研进行中，工作台按钮被点了数次，每次都对一个做了一半的包
        # 计一次失败，几秒钟内就把课题挂成 needs_human，次日的 worker 随即跳过它。
        if not count_failures:
            with state.state_lock():
                data = state.load_state()
                state.upsert_topic(data, topic_id, {"check_gaps": all_gaps})
                state.save_state(data)
            append_card_event(tdir / "topic-card.md",
                              f"{state._now()} 验收自检 {len(failed)} 项不过（人工复检，不计补齐次数）")
            return {"success": True, "topic_id": topic_id, "verdict": verdict}
        counters = rec.get("gap_repair_counts", {}) or {}
        bumped = dict(counters)
        for g in all_gaps:
            bumped[g] = bumped.get(g, 0) + 1
        needs_human = any(c > GAP_REPAIR_LIMIT for c in bumped.values())
        with state.state_lock():
            data = state.load_state()
            state.upsert_topic(data, topic_id, {
                "gap_repair_counts": bumped,
                "needs_human": needs_human,
                "check_gaps": all_gaps,
            })
            state.save_state(data)
        append_card_event(tdir / "topic-card.md",
                          f"{state._now()} 验收自检 {len(failed)} 项不过"
                          + ("，多次补齐未果 → needs_human（等人裁决）" if needs_human else "（缺口清单已写回）"))
    return {"success": True, "topic_id": topic_id, "verdict": verdict}

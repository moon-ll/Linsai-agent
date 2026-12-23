# -*- coding: utf-8 -*-
"""课题启动包管线（v8）——验收自检（A1-A7 + G1-G3 + H1-H2，零 LLM）。

十三项判据逐项取证（docs/WORKBENCH-ARCHITECTURE.md §4）：全过 → 出口仲裁 →
晋级 ready；机械不过 → 缺口清单写回课题卡与状态，同缺口补 2 次仍不过 →
needs_human 挂起等人裁决。

出口前仲裁门（v8.0.208，用户裁决 2026-12-03「agent 仲裁作为出口前的审核，不达标则随意见
退回，由自动优化继续修改」）：机械全过、目录一致、还在 kickoff 的包，晋级前过一次 agent
仲裁（arbiter）；pass 才晋级，weak / fail 退回——意见落状态 arbitral_gaps，由
exit_review.fix_until_pass 带意见重研方案；未判（接口不可用）暂不晋级，下次运行重试。
门在 workbench.json 的 arbitral_gate（缺省开）；回归保险丝（LINSAI_NO_LLM / LINSAI_NO_HERMES）
置位时跳过，回归用例保持「机械全过即晋级」。

v8.0.191 收紧（用户裁决：达标 = 具备开始做的完整信息）：A2 增查意义节与
研究对象锁定；A3 增查每步方法/输入/输出要素与判据量化；新增 A5 方法完整
可复现——每步「方法」须带文献锚点（[ref:bib 键] 或 [[实存知识库页]]）。
阈值按 2026-11-29 对 22 个达标包的实证普查校准。

用法示例：
    python3 scripts/topic_pipeline.py --check general-mos2-hhg-20261116
"""
from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

from . import citations, state, wikilinks
from .card import append_card_event
from .constants import (
    A1_MIN_RECENT,
    A1_MIN_SOURCES,
    A1_RECENT_MONTHS,
    A2_MEANING_MIN_CHARS,
    A2_NOVELTY_THRESHOLD,
    A2_OBJECT_MIN_CHARS,
    A3_CALIB_MIN_ROWS,
    A6_EXPECTED_MIN_CHARS,
    A6_QUANT_REQUIRED,
    A7_MIN_ROUTE_REFS,
    A7_GROUPS,
    A3_MIN_STEPS,
    A4_MIN_CITED_RATIO,
    G3_SCHEME_MAX_CHARS,
    GAP_REPAIR_LIMIT,
    G1_REPORT_MAX_CHARS,
    G2_MIN_WIKILINKS,
    PROJECT_ROOT,
    STAGES,
    UNJUDGED_STREAK_LIMIT,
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
    """A1 背景调研充分：文献 ≥15 篇（近 24 个月 ≥5；v9.0.34 由 8 / 3 提高）+ KB 页 wikilink ≥3 + 报告背景节非占位。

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

#: 阈值串（v9.0.19 G4）：比较符 + 数字 + 可选单位。只认比较形式——≈ 之类近似值不算
#: （预期结果节的量化预期信号允许写近似值；前置要求里的 ≥16GB 一类工具条件也不算判据阈值，
#: 但若同一串在受限节反复出现仍会被 G4 记为提示）。
_THRESHOLD_RE = re.compile(
    r"(?:≥|≤|≳|≲|>=|<=|>|<|不低于|不超过|至少|不多于|大于|小于)"
    r"\s*\d+(?:\.\d+)?(?:[×x]\s*10\s*[\^]?\s*[⁻⁺-]?\s*\d+)?"
    r"(?:\s*(?:%|‰|°|[A-Za-zμΩÅ][A-Za-zμΩÅ/^⁻⁺\-\.]{0,10}))?"
)

# ---------------------------------------------------------------------------
# v8.0.191 收紧：意义节 / 研究对象锁定（A2）、步骤要素与量化判据（A3）、
# 方法文献锚点（A5）。节标题式沿用 _STATEMENT_HEAD 的「标题行匹配 + 节体截取」。
# ---------------------------------------------------------------------------
#: 意义节：B2 提示词的自然写法是「为什么是这个问题（现状与空白）」；兼容研究意义/动机/价值。
_MEANING_HEAD = re.compile(r"^#{1,4}\s[^\n]*(?:为什么是这个问题|研究意义|意义与动机|动机与意义|动机|价值)[^\n]*\n", re.M)
#: 研究对象与范围节（显式写法；陈述节带判定路径时可不设节）。
_OBJECT_HEAD = re.compile(r"^#{1,4}\s[^\n]*(?:研究对象|对象与范围|体系与范围|材料体系|对象体系)[^\n]*\n", re.M)
#: 判定路径：陈述节把问题钉到具体对象与观测量上的自然形态——判定性说明（eute4 三值答案表）、
#: 判定路径、答案分支等。有它即视作「研究对象具体」（可判定的问题必然点名了对象）。
_VERDICT_RE = re.compile(r"判定性说明|判定路径|三值答案|答案分支|可判定")
#: 量化标记：判据须落到数字与比较/显著性上（p<0.05、≥90%、3σ、±…），或委托给含量化行的口径表。
#: 中文比较词（大于/小于/不低于/…）同样算——「信噪比大于 3」是量化判据，不能因符号写法被卡。
_QUANT_RE = re.compile(r"[≥≤<>±%]|σ|倍|p\s*[<＜]|显著|大于|小于|不低于|不超过|至少|以上")
#: 步骤内要素标题：兼容原生包的「- **方法**：…」加粗列表与夹具/迁移稿的「方法：…」裸写法。
#: 括注（如「判据（可复算）：」）并入标题匹配，不计入要素名。
_FIELD_HEAD_RE = re.compile(
    r"(?:\*\*(?P<b>方法|输入|输出|判据|预计工作量|工作量)[^*\n]*\*\*"
    r"|(?<![一-龥])(?P<p>方法|输入|输出|判据|预计工作量|工作量)\s*[（(][^）\n]{0,14}[）)]?[：:]"
    r"|(?<![一-龥])(?P<p2>方法|输入|输出|判据|预计工作量|工作量)\s*[：:]"
    r"|(?:^|\n)#{1,6}\s*(?:\d+(?:\.\d+)?\s*)?(?P<h>方法|输入|输出|判据|预计工作量)(?:[（(][^）\n]{0,20}[）)])?\s*(?=\n|$))")


def _field_segment(block: str, field: str) -> str:
    """步骤块里某个要素（方法/输入/输出/判据…）的正文段（到下一个要素标题止）。

    找不到该要素标题时返回空串——要素是否齐全由调用方另行判断，这里只负责
    在要素存在时切出它的正文。
    """
    matches = list(_FIELD_HEAD_RE.finditer(block))
    for i, m in enumerate(matches):
        name = m.group("b") or m.group("p") or m.group("p2") or m.group("h")
        if name != field:
            continue
        end = len(block)
        for m2 in matches[i + 1:]:
            n2 = m2.group("b") or m2.group("p") or m2.group("p2") or m2.group("h")
            if n2 != field:
                end = m2.start()
                break
        return block[m.end():end]
    return ""


def _field_names(block: str) -> set:
    """步骤块里出现的要素名集合（方法/输入/输出/判据/工作量…）。"""
    return {(m.group("b") or m.group("p") or m.group("p2") or m.group("h"))
            for m in _FIELD_HEAD_RE.finditer(block)}


def _wiki_page_names() -> set:
    """knowledge/wiki/ 下实存页名集合（文件名主干）。[[链接]] 解析用。"""
    root = PROJECT_ROOT.joinpath(*wikilinks.WIKI_DIRNAME)
    if not root.exists():
        return set()
    return {p.stem for p in root.rglob("*.md")}


def _criteria_quantified(text: str, blocks: Dict[str, str]) -> Tuple[bool, List[str]]:
    """每步判据须量化（v8.0.191，A3）：行内「数字 + 比较/显著性标记」，
    或步骤把判据委托给共享的「判据口径表」且表内含量化行（eute4 式单一真相源——
    表行 ≥A3_CALIB_MIN_ROWS 行同时含数字与量化标记即视为覆盖全部步骤）。

    Returns: (全部步骤达标, 未量化步骤号列表)
    """
    if not blocks:
        return False, []
    missing = []
    for num, body in blocks.items():
        seg = _field_segment(body, "判据")
        if not seg:
            m = _CRIT_SEG_FALLBACK_RE.search(body)
            seg = m.group(1) if m else ""
        if re.search(r"\d", seg) and _QUANT_RE.search(seg):
            continue
        missing.append(num)
    if not missing:
        return True, []
    calib = _section_body(text, re.compile(r"^#{1,4}\s[^\n]*判据口径[^\n]*\n", re.M))
    rows = [ln for ln in calib.splitlines() if ln.strip().startswith("|")]
    n_quant = sum(1 for ln in rows if re.search(r"\d", ln) and _QUANT_RE.search(ln))
    if n_quant >= A3_CALIB_MIN_ROWS:
        return True, []
    return False, missing


#: 旧式判据段兜底（**判据**… 到下一个加粗字段）：_field_segment 认不出裸写法时使用
_CRIT_SEG_FALLBACK_RE = re.compile(r"\*\*判据[^*\n]*\*\*([^#]*?)(?=-\s*\*\*|\Z)", re.S)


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
    has_statement = is_question = has_novelty = has_meaning = has_object = False
    statement_chars = novelty_chars = novelty_items = meaning_chars = object_chars = 0
    if exists:
        text = prob.read_text(encoding="utf-8")
        # v8.0.191 收紧：意义明确 + 研究对象锁定（用户裁决「具备开始做的完整信息」）
        meaning_chars = len(re.sub(r"\s", "", _section_body(text, _MEANING_HEAD)))
        has_meaning = meaning_chars >= A2_MEANING_MIN_CHARS
        object_chars = len(re.sub(r"\s", "", _section_body(text, _OBJECT_HEAD)))
        statement_body = _section_body(text, _STATEMENT_HEAD)
        # 研究对象具体的两种自然形态：陈述节带判定路径（判定性说明/三值答案——
        # 可判定的问题必然点名了对象与观测量），或显式「研究对象与范围」节
        has_object = bool(_VERDICT_RE.search(statement_body)) or object_chars >= A2_OBJECT_MIN_CHARS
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
    passed = (exists and has_statement and is_question and has_novelty
              and has_meaning and has_object and nov_score < A2_NOVELTY_THRESHOLD)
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
        if not has_meaning:
            gaps.append(f"缺「为什么是这个问题」意义节（或体量 {meaning_chars} < {A2_MEANING_MIN_CHARS} 字）"
                        "——课题意义须明确")
        if not has_object:
            gaps.append("研究对象未锁定：一句话陈述缺判定路径（判定性说明/三值答案），"
                        "也无「研究对象与范围」节")
    return {
        "code": "A2", "name": "问题定位清晰", "passed": passed,
        "evidence": {"problem_md": exists, "statement": has_statement,
                     "statement_chars": statement_chars, "is_question": is_question,
                     "novelty_section": has_novelty, "novelty_chars": novelty_chars,
                     "novelty_items": novelty_items, "novelty_score": nov_score,
                     "meaning_chars": meaning_chars, "meaning_section": has_meaning,
                     "object_locked": has_object, "object_chars": object_chars},
        "gaps": gaps,
    }


#: 方案步骤节的标题（v8.0.171）：`## S1 …` / `## 一、S1 …` / `### S2：…`——S 号之前允许中文序号前缀；
#: v8.0.192 再认阿拉伯数字节前缀（`## 2. S1 …`——2026-11-29 phonon-hhg 重研稿七步齐全、95KB，
#: 步骤全部写成「数字. S1」被判 0 步）。deep_research._scheme_is_migration_draft 同用此式。
STEP_HEAD_RE = re.compile(r"^#{1,3}\s*(?:[一二三四五六七八九十百]+[、.．:：]\s*|\d{1,2}[、.．]\s*)?S\d+(?!\d|\.\d)", re.M)
#: 步骤标题全行，带步骤号（v8.0.179）。步骤**内**的小节标题（`### S1.4 判据`）与文末的索引小节
#: （`### S1 引用的方法页与参数`）不是步骤，归入所属步骤——2026-11-28 完善头两个旧课题时实测：五步齐全、每步
#: 带判据小节的方案被切成 35 个「步骤」（24 个没有判据），另一份六步方案因文末的方法页索引被判「缺判据」，
#: 两份都白重研了一遍。
_STEP_LINE_RE = re.compile(r"^#{1,3}\s*(?:[一二三四五六七八九十百]+[、.．:：]\s*|\d{1,2}[、.．]\s*)?S(\d+)(?:\.\d+)?(?!\d|\.\d)[^\n]*", re.M)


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
    all_have_fields = False
    criteria_quantified = False
    unquant_steps: List[str] = []
    has_first_month = False
    if exists:
        text = scheme.read_text(encoding="utf-8")
        blocks = step_blocks(text)
        steps = len(blocks)
        has_first_month = bool(re.search(r"首月路线", text))
        all_have_criteria = bool(blocks) and all("判据" in b for b in blocks.values())
        # v8.0.191 收紧（方案可操作性）：每步须写明方法/输入/输出，判据须量化
        all_have_fields = bool(blocks) and all(
            {"方法", "输入", "输出"} <= _field_names(b) for b in blocks.values())
        criteria_quantified, unquant_steps = _criteria_quantified(text, blocks)
    pack = (tdir / "03_scheme" / "kb-methods-pack.md").exists()
    report_has_first_month = report_text is None or "首月路线" in (report_text or "")
    passed = (exists and steps >= A3_MIN_STEPS and all_have_criteria and all_have_fields
              and criteria_quantified and has_first_month and pack and report_has_first_month)
    gaps = []
    if not exists:
        gaps.append("03_scheme/scheme.md 缺失")
    else:
        if steps < A3_MIN_STEPS:
            gaps.append(f"步骤数 {steps} < {A3_MIN_STEPS}")
        if not all_have_criteria:
            gaps.append("存在缺「判据」的步骤")
        if not all_have_fields:
            gaps.append("存在缺「方法 / 输入 / 输出」要素的步骤（每步须写明方法、输入、输出，方案才可操作）")
        if not criteria_quantified:
            gaps.append(f"判据未量化（步骤 {'、'.join(unquant_steps) or '全部'}）：行内须有数值与比较/显著性"
                        "标记（如 p<0.05、≥90%），或引用含量化行的「判据口径表」")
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
                     "all_steps_fields": all_have_fields,
                     "criteria_quantified": criteria_quantified,
                     "unquantified_steps": unquant_steps,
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


def check_a5(tdir: Path) -> Dict[str, Any]:
    """A5 方法完整可复现（v8.0.191 新增）：每步「方法」须带文献锚点。

    用户裁决「方法应该有对应参考文献作为启动参考，参考文献需要包含方法的完整
    描述」的零 LLM 形态：每步的方法要素须能追到一处**可查证的描述载体**——
    ① bib 论文条目（[ref:键]；标识符经 refcheck 核实，原文含方法描述）；
    ② 知识库方法卡（[[实存方法页]]；参数表 + 代表作 = 蒸馏的完整描述）。
    kb-methods-pack 素材包的存在性由 A3 把关；本判据把「方法 → 文献」逐步钉死，
    防止方案里的方法是无出处的空壳。

    「完整描述」不逐字读原文（零 LLM 不可能），链路是：锚点 → bib/方法卡 →
    refcheck 核实过的真实文献 / KB 蒸馏页。锚点悬空（键不在 bib、页不存在）
    不算锚点。
    """
    scheme = tdir / "03_scheme" / "scheme.md"
    if not scheme.exists() or scheme.stat().st_size < 200:
        return {
            "code": "A5", "name": "方法完整可复现", "passed": False,
            "evidence": {"scheme_md": False, "steps": 0, "anchored_steps": 0},
            "gaps": ["03_scheme/scheme.md 缺失，方法文献锚点无从检查"],
        }
    text = scheme.read_text(encoding="utf-8")
    blocks = step_blocks(text)
    bib = tdir / "04_references" / "references.bib"
    bib_keys: List[str] = []
    if bib.exists():
        bib_keys = [k for k, _ in citations._bib_entries(bib.read_text(encoding="utf-8"))]
    num_map = citations.build_number_map(tdir, bib_keys) if bib_keys else {}
    wiki_names = _wiki_page_names()

    unanchored: List[str] = []
    n_links = 0
    for num, body in blocks.items():
        seg = _field_segment(body, "方法") or body  # 方法要素缺失时退回整步（A3 已另行报要素缺口）
        # ① bib 锚点：[ref:键]（编号式 [ref:N] 走 build_number_map）或裸键
        ref_hit = False
        for token in re.findall(r"\[ref:([^\]\|#]+)\]", seg):
            key = token.strip()
            if key in bib_keys or (key.isdigit() and num_map.get(key) in bib_keys):
                ref_hit = True
                break
        # ② 知识库锚点：[[实存页]]
        wl_hit = False
        for wl in re.findall(r"\[\[([^\]|#]+)", seg):
            page = wl.strip()
            if page in wiki_names:
                wl_hit = True
                n_links += 1
                break
        if not (ref_hit or wl_hit):
            unanchored.append(num)
    passed = bool(blocks) and not unanchored
    gaps = []
    if not blocks:
        gaps.append("scheme.md 无步骤节，方法文献锚点无从检查")
    elif unanchored:
        gaps.append(f"步骤 {'、'.join(unanchored)} 的「方法」无文献锚点"
                    "（须 [ref:bib 键] 或 [[实存知识库方法页]]——方法要有可查证的出处才能复现）")
    return {
        "code": "A5", "name": "方法完整可复现", "passed": passed,
        "evidence": {"scheme_md": True, "steps": len(blocks),
                     "anchored_steps": len(blocks) - len(unanchored),
                     "unanchored_steps": unanchored, "kb_method_links": n_links},
        "gaps": gaps,
    }


def check_a6(tdir: Path, report_text: str) -> Dict[str, Any]:
    """A6 预期结果与成功图景（v8.0.197 新增）。

    学生要能对照「预期看哪些结果、达到什么效果」核自己的进展：报告须含「预期结果」节
    （B3 产出、B4 组装节选进报告），节体 ≥A6_EXPECTED_MIN_CHARS 且含量化预期
    （数字+比较/显著性标记）。缺失 = 整段缺席（scheme 没写 → 组装节选不到）。
    """
    sec = _report_section(report_text, "预期结果") or _section_body(report_text, re.compile(r"^#{1,4}\s[^\n]*预期结果[^\n]*\n", re.M))
    chars = len(re.sub(r"\s", "", sec))
    quant = bool(re.search(r"\d", sec) and _QUANT_RE.search(sec))
    passed = chars >= A6_EXPECTED_MIN_CHARS and (quant or not A6_QUANT_REQUIRED)
    gaps = []
    if chars < A6_EXPECTED_MIN_CHARS:
        gaps.append(f"报告缺「预期结果」节（或体量 {chars} < {A6_EXPECTED_MIN_CHARS} 字）"
                    "——预期看哪些结果、成功/失败分别什么样，须写清")
    elif not quant:
        gaps.append("「预期结果」缺量化预期（数字与比较/显著性标记）")
    return {
        "code": "A6", "name": "预期结果", "passed": passed,
        "evidence": {"expected_chars": chars, "quantified": quant},
        "gaps": gaps,
    }


def check_a7(tdir: Path, report_text: str) -> Dict[str, Any]:
    """A7 启动阅读路线（v8.0.197 新增）：背景看什么、方法看什么、结果分析看谁。

    报告含「启动阅读路线」节（B3 产出、B4 节选），节内三组标题齐（背景入门 /
    方法与实现 / 结果分析与对照），合计实引 ≥A7_MIN_ROUTE_REFS。理论课题的
    方法组以数值模拟文献为主，实验仅作后续计划（组内注明）。
    """
    sec = _report_section(report_text, "启动阅读路线") or _section_body(report_text, re.compile(r"^#{1,4}\s[^\n]*启动阅读路线[^\n]*\n", re.M))
    chars = len(re.sub(r"\s", "", sec))
    refs = len(set(re.findall(r"\[ref:([^\]|#]+)\]", sec)))
    missing_groups = [g.split("|")[0] for g in A7_GROUPS if not re.search(g, sec)]
    passed = (chars >= 100 and refs >= A7_MIN_ROUTE_REFS and not missing_groups)
    gaps = []
    if chars < 100:
        gaps.append("报告缺「启动阅读路线」节——背景看什么 / 方法看什么 / 结果分析看谁，三组各列文献")
    else:
        if missing_groups:
            gaps.append(f"启动阅读路线缺分组: {'、'.join(missing_groups)}")
        if refs < A7_MIN_ROUTE_REFS:
            gaps.append(f"启动阅读路线实引仅 {refs} 条 < {A7_MIN_ROUTE_REFS}（用 [ref:bib 键] 列出）")
    return {
        "code": "A7", "name": "启动阅读路线", "passed": passed,
        "evidence": {"route_chars": chars, "route_refs": refs,
                     "missing_groups": missing_groups},
        "gaps": gaps,
    }


def check_h1(tdir: Path) -> Dict[str, Any]:
    """H1 说明文档与前置要求（v8.0.197 新增）：00_README.md 由 B4 组装生成。

    学生打开包先读 README：阅读顺序 + 前置要求（知识/工具/环境）+ 包内文件地图。
    组装自动生成——缺失说明包没被（重新）组装过，走零 LLM 修复链重组装即可。
    """
    p = tdir / "00_README.md"
    exists = p.exists() and p.stat().st_size >= 200
    text = p.read_text(encoding="utf-8") if exists else ""
    has_order = bool(re.search(r"阅读顺序", text))
    has_prereq = bool(re.search(r"前置要求", text))
    passed = exists and has_order and has_prereq
    gaps = []
    if not exists:
        gaps.append("缺 00_README.md 说明文档（B4 组装生成——重新组装即可）")
    else:
        if not has_order:
            gaps.append("README 缺「阅读顺序」")
        if not has_prereq:
            gaps.append("README 缺「前置要求」")
    return {"code": "H1", "name": "说明文档与前置要求", "passed": passed,
            "evidence": {"readme": exists, "has_order": has_order, "has_prereq": has_prereq},
            "gaps": gaps}


def check_h2(tdir: Path) -> Dict[str, Any]:
    """H2 给辅助 agent 的指令（v8.0.197 新增）：agent-brief.md 由 B4 组装生成。

    每个方案步骤一条指令（目标/输入/完成标准/依据锚点/完成后输出）——agent 按序执行、
    逐步核对完成标准。组装自动生成（从 scheme 机械抽取）。
    """
    p = tdir / "agent-brief.md"
    exists = p.exists() and p.stat().st_size >= 200
    text = p.read_text(encoding="utf-8") if exists else ""
    n_steps = len(set(re.findall(r"^### (S\d+)", text, re.M)))
    has_criteria = "完成标准" in text
    passed = exists and n_steps >= A3_MIN_STEPS and has_criteria
    gaps = []
    if not exists:
        gaps.append("缺 agent-brief.md（给辅助 agent 的执行指令；B4 组装生成——重新组装即可）")
    else:
        if n_steps < A3_MIN_STEPS:
            gaps.append(f"agent-brief 仅覆盖 {n_steps} 步 < {A3_MIN_STEPS}（方案步骤变更后须重组装）")
        if not has_criteria:
            gaps.append("agent-brief 缺「完成标准」条目")
    return {"code": "H2", "name": "辅助 agent 指令", "passed": passed,
            "evidence": {"brief": exists, "steps_covered": n_steps, "has_criteria": has_criteria},
            "gaps": gaps}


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


def check_g3(tdir: Path) -> Dict[str, Any]:
    """G3 方案篇幅（v8.0.208）：03_scheme/scheme.md（方案主报告，不含空白）≤ G3_SCHEME_MAX_CHARS。

    用户裁决 2026-12-03「方案整体不超过 8 千字」，并明确「字数压缩不是目的，目的是去掉冗余内容，
    规范内容和写作风格」「整体结构可以由主报告 + 补充材料构成」——scheme.md 是主报告，放不下的细节
    进补充材料（03_scheme/scheme-supplement.md），冗余内容删除；去冗余由撰写规范（writing_standard）
    与出口仲裁的「规范简洁」一维负责，这里只兜底。口径与 G1 一致（去空白后的字符数）。
    方案缺失由 A3 报缺口，这里不重复报。
    """
    scheme = tdir / "03_scheme" / "scheme.md"
    if not scheme.exists():
        return {"code": "G3", "name": "方案篇幅", "passed": True,
                "evidence": {"scheme_md": False, "scheme_chars": 0, "limit": G3_SCHEME_MAX_CHARS},
                "gaps": []}
    chars = len(re.sub(r"\s", "", scheme.read_text(encoding="utf-8")))
    passed = chars <= G3_SCHEME_MAX_CHARS
    return {
        "code": "G3", "name": "方案篇幅", "passed": passed,
        "evidence": {"scheme_md": True, "scheme_chars": chars, "limit": G3_SCHEME_MAX_CHARS},
        "gaps": [f"方案主报告 {chars} 字 > {G3_SCHEME_MAX_CHARS} 字上限（03_scheme/scheme.md，不含空白）："
                 "整理成主报告 + 补充材料——细节移入 03_scheme/scheme-supplement.md，冗余内容删除"
                 ] if not passed else [],
    }


def _threshold_tokens(text: str) -> List[Tuple[str, str]]:
    """抽出「比较符 + 数字 + 可选单位」的阈值串，返回 [(归一化串, 原文)]。

    v9.0.19：用于 G4「阈值不重抄」。只认比较形式（≥10% / ≤ 0.3 / 不超过 5%），
    不认 ≈ 之类近似值——预期结果节的量化预期信号允许写近似值。
    """
    out: List[Tuple[str, str]] = []
    for m in _THRESHOLD_RE.finditer(text or ""):
        raw = m.group(0)
        norm = re.sub(r"\s+", "", raw)
        for a, b in (("≥", ">="), ("≤", "<="), ("≳", ">="), ("≲", "<="),
                     ("不低于", ">="), ("不超过", "<="), ("至少", ">="),
                     ("不多于", "<="), ("大于", ">"), ("小于", "<")):
            norm = norm.replace(a, b)
        out.append((norm, raw.strip()))
    return out


def _restricted_sections(text: str, keys: Sequence[str]) -> List[Tuple[str, str]]:
    """按 markdown 标题切节，返回 [(标题, 正文)]（标题含 keys 之一的才算受限节）。"""
    out: List[Tuple[str, str]] = []
    title, buf = "", []
    for line in (text or "").splitlines():
        if re.match(r"^#{1,4}\s", line):
            out.append((title, "\n".join(buf)))
            title, buf = line.strip(), []
        else:
            buf.append(line)
    out.append((title, "\n".join(buf)))
    return [(t, b) for t, b in out if any(k in t for k in keys)]


#: 受限节（不得出现判据阈值，只引 K 编号）——方案主报告与新交付主报告各一套
G4_RESTRICTED_SCHEME = ("里程碑", "首月路线", "启动阅读路线", "前置要求", "遗留项")
G4_RESTRICTED_REPORT = ("立项依据", "研究内容与目标", "特色与创新")
#: 同一阈值串在受限节出现 ≥G4_BLOCK_REPEAT 次 = 不过；≥2 次 = 提示（不阻塞）
G4_BLOCK_REPEAT = 3


def check_g4(tdir: Path) -> Dict[str, Any]:
    """G4 阈值不重抄（v9.0.19，零 LLM）：同一判据阈值不该在受限节里被反复抄写。

    背景：出口仲裁的「规范简洁」一维反复抓「同一阈值在多处重抄」，但逐条由 agent 判官点名，
    一轮重研才能关一条。改成机械可查：把方案主报告与新交付主报告按节切开，
    在**受限节**（里程碑 / 首月路线 / 启动阅读路线 / 前置要求 / 遗留项；立项依据 / 研究内容与目标 /
    特色与创新）里找「比较符 + 数字」的阈值串；同一串出现 ≥G4_BLOCK_REPEAT 次 = 不过，
    ≥2 次 = 提示（写进 evidence，不阻塞）。

    口径为什么这样收窄（2026-12-06 全库实测 25 个包）：门槛放到「受限节出现 ≥1 次」会误伤 15/25
    （前置要求的 ≥16GB、启动阅读路线每组 ≥2 条文献、里程碑的工时数量都是合法内容）；
    ≥2 次拦 4/25、≥3 次只拦 1/25（ssh-weyl，已不达标）——所以阻塞线定在 ≥3 次，
    不会把已达标的包打成不达标，≥2 次的作为提示随报告给出精确位置。
    """
    hits: List[Dict[str, Any]] = []
    sources = [
        (tdir / "03_scheme" / "scheme.md", G4_RESTRICTED_SCHEME, "scheme.md"),
        (tdir / "research-report.md", G4_RESTRICTED_REPORT, "research-report.md"),
    ]
    for path, keys, label in sources:
        if not path.exists():
            continue
        by_token: Dict[str, List[str]] = {}
        for title, body in _restricted_sections(path.read_text(encoding="utf-8"), keys):
            for norm, raw in _threshold_tokens(body):
                by_token.setdefault(norm, []).append(title or "(正文)")
        for norm, titles in by_token.items():
            if len(titles) >= 2:
                hits.append({"file": label, "token": norm, "count": len(titles),
                             "sections": titles})
    hits.sort(key=lambda h: (-h["count"], h["file"], h["token"]))
    blocking = [h for h in hits if h["count"] >= G4_BLOCK_REPEAT]
    hints = [h for h in hits if 2 <= h["count"] < G4_BLOCK_REPEAT]
    gaps = []
    for h in blocking:
        gaps.append(
            f"阈值 {h['token']} 在 {h['file']} 的受限节出现 {h['count']} 次"
            f"（{'、'.join(h['sections'][:4])}）——判据阈值只定义一处，其余位置只引 K 编号："
            "里程碑 / 首月路线 / 启动阅读路线 / 前置要求 / 遗留项（方案主报告）与"
            "立项依据 / 研究内容与目标 / 特色与创新（新交付主报告）里不得重抄阈值")
    return {
        "code": "G4", "name": "阈值不重抄",
        "passed": not blocking,
        "evidence": {"block_repeat": G4_BLOCK_REPEAT,
                     "hits": hits[:12], "hint_count": len(hints)},
        "gaps": gaps,
        "hints": [f"阈值 {h['token']} 在 {h['file']} 的受限节出现 {h['count']} 次"
                  f"（{'、'.join(h['sections'][:4])}）——建议只引 K 编号" for h in hints],
    }


def recorded_arbitration(topic_id: str) -> Optional[Dict[str, Any]]:
    """记录在案的结论（判官只判改过的稿子）：最新一次有效仲裁是 pass / weak / fail、且方案（主报告 +
    补充材料）与问题定位此后没改过（digest 一致）时，沿用它，不再调判官。要重新审，用 `--arbitrate <id>`。

    v8.0.209：pass 也沿用——2026-12-03 夜里接口限流，一个已 pass、文本未改的包被重新送审，
    判官调用失败后状态被写成「未判」，已达标变成了不达标。判官看到的东西与上次一样，结论就不该变。
    """
    from . import arbiter
    try:
        rec = arbiter.latest_record(topic_id)
        tdir = state.topic_dir(topic_id)
        if not rec or rec.get("verdict") not in ("pass", "weak", "fail") or not tdir:
            return None
        if not rec.get("digest") or rec.get("digest") != arbiter._scheme_digest(Path(tdir)):
            return None
    except Exception:  # noqa: BLE001 —— 读不到记录就照常送审
        return None
    return {"verdict": str(rec["verdict"]), "scores": rec.get("scores") or {},
            "gaps": [str(g) for g in (rec.get("gaps") or [])], "reason": str(rec.get("reason") or "")[:120],
            "digest": rec.get("digest"), "report": rec.get("report", ""), "recorded": True}


def arbitrate_for_exit(topic_id: str, gate: Optional[bool] = None, llm_fn: Optional[Any] = None,
                       dry_run: bool = False) -> Optional[Dict[str, Any]]:
    """跑一次出口仲裁（v8.0.208）。门关着——显式 gate=False、回归保险丝置位、配置关闭——返回 None。

    仲裁自身出错按「未判」处理：不许带着没审的包晋级。结论随 arbitrate_all 落报告
    （_audit/arbiter-*.json，带记忆复审以它为准）。稿子没改过时沿用记录在案的结论（pass / weak / fail）。
    """
    from . import arbiter
    if not arbiter.exit_gate_on(gate):
        return None
    if not dry_run:
        cached = recorded_arbitration(topic_id)
        if cached is not None:
            return cached
    report_file = ""
    try:
        run = arbiter.arbitrate_all([topic_id], llm_fn=llm_fn, dry_run=dry_run)
        r = (run.get("results") or [{}])[0]
        report_file = str(run.get("report_file") or "")
    except Exception as e:  # noqa: BLE001
        r = {"verdict": "unjudged", "reason": f"仲裁失败: {type(e).__name__}: {e}"}
    return {"verdict": str(r.get("verdict") or "unjudged"), "scores": r.get("scores") or {},
            "gaps": [str(g) for g in (r.get("gaps") or [])], "reason": str(r.get("reason") or "")[:120],
            "digest": r.get("digest"), "report": report_file}


def _mark_arbitration(chk: Dict[str, Any], verdict: Dict[str, Any],
                      arbitration: Optional[Dict[str, Any]]) -> None:
    """把仲裁结论挂到自检结果上。

    exit_passed：出口放行（机械全过且仲裁 pass；门关着时等于机械全过）。
    returned：仲裁 weak / fail，退回修改。held：未判，暂不晋级。
    """
    if arbitration is None:
        chk.pop("returned", None)
        chk.pop("held", None)
        verdict["exit_passed"] = bool(verdict.get("passed"))
        return
    verdict["arbitration"] = arbitration
    ok = arbitration.get("verdict") == "pass"
    verdict["exit_passed"] = bool(verdict.get("passed")) and ok
    chk["returned"] = bool(verdict.get("passed")) and not ok and arbitration.get("verdict") in ("weak", "fail")
    chk["held"] = bool(verdict.get("passed")) and not ok and not chk["returned"]


def in_opt_queue(topic_id: str) -> bool:
    """该包是否在优化队列里：判官退回、意见还没改，且没有因计次用满而出队（arbitral_exhausted）。"""
    from . import gap_repair
    if not gap_repair.arbitral_gaps(topic_id).get("open"):
        return False
    rec = state.get_topic(state.load_state(), topic_id) or {}
    return not rec.get("arbitral_exhausted")


def record_arbitration(topic_id: str, arbitration: Dict[str, Any]) -> None:
    """出口仲裁结论落状态（v8.0.208）。判官只判：退回 = 入优化队列，pass = 出队。

    队列成员 = 状态里有待处理的意见（arbitral_gaps）；optimize_queued_at 记入队时间。
    优化环节（exit_review.fix_until_pass）带意见重研后再送审。课题卡记一行事件
    （沿用记录在案的结论且已在队列里的，不重复记）。
    """
    v = arbitration.get("verdict")
    gaps = [str(g) for g in (arbitration.get("gaps") or [])]
    returned = v in ("weak", "fail")
    attempt = {"verdict": v, "at": state._now(), "reason": arbitration.get("reason", ""),
               "report": arbitration.get("report", ""), "digest": arbitration.get("digest")}
    already = False
    exhausted_unjudged = False
    with state.state_lock():
        data = state.load_state()
        rec = state.upsert_topic(data, topic_id, {"last_arbitration_attempt": attempt})
        # v9.0.4（用户裁决「挂起等人」）：连续未判累计到上限即 needs_human，判出真实结论即清零
        if v == "unjudged":
            from .hermes_runner import is_transient_error
            reason = str(arbitration.get("reason") or "")
            if is_transient_error(reason):
                # v9.0.27（用户要求「不要有阻塞」）：接口抖动 / 超时 / 断网导致的未判不算
                # 「连续未判」——那是基础设施问题，包照常留在队列里下一跑重试，不挂给人。
                # 非暂时性的未判（判官没启用、输出不可解析、课题目录不存在）照旧计次。
                rec["unjudged_transient"] = int(rec.get("unjudged_transient") or 0) + 1
            else:
                streak = int(rec.get("unjudged_streak") or 0) + 1
                rec["unjudged_streak"] = streak
                limit = int(UNJUDGED_STREAK_LIMIT)
                try:
                    from .daily import _config as _daily_config
                    limit = int(_daily_config().get("unjudged_streak_limit") or limit)
                except Exception:  # noqa: BLE001
                    pass
                if streak >= limit:
                    rec["needs_human"] = True
                    rec["unjudged_exhausted"] = True
                    exhausted_unjudged = True
        else:
            rec["unjudged_streak"] = 0
            rec.pop("unjudged_exhausted", None)
            rec.pop("unjudged_transient", None)
        if v != "unjudged":
            rec["arbitration"] = attempt
            if returned:
                rec["arbitral_gaps"] = gaps
            else:
                rec["arbitral_gaps"] = []
        if returned:
            already = bool(rec.get("optimize_queued_at")) and bool(arbitration.get("recorded"))
            rec.setdefault("optimize_queued_at", state._now())
        elif v != "unjudged":
            rec.pop("optimize_queued_at", None)
        state.save_state(data)
    tdir = state.topic_dir(topic_id)
    if not tdir or already:
        return
    if v == "pass":
        msg = "出口仲裁 pass"
    elif returned:
        msg = f"出口仲裁 {v}：退回修改（{len(gaps)} 条意见）→ 进入优化队列"
    else:
        msg = f"出口仲裁未判（{str(arbitration.get('reason', ''))[:60]}）：暂不晋级，下次运行重试"
        if exhausted_unjudged:
            msg = (f"出口仲裁连续 {int(rec.get('unjudged_streak') or 0)} 次未判"
                   f"（{str(arbitration.get('reason', ''))[:60]}）→ needs_human（等人裁决；"
                   f"配额恢复后人工 --repair {topic_id}）")
    append_card_event(Path(tdir) / "topic-card.md", f"{state._now()} {msg}")


def check_topic(topic_id: str, dry_run: bool = False, count_failures: bool = True,
                gate: Optional[bool] = None, llm_fn: Optional[Any] = None) -> Dict[str, Any]:
    """对单个课题执行十三项验收自检；机械全过 → 出口仲裁 → pass 晋级 ready。

    Args:
        gate: 出口仲裁门。缺省按配置与保险丝（arbiter.exit_gate_on）；显式 True / False 用于测试与
            需要确定行为的调用方。门开着时机械全过的 kickoff 包要过 arbiter 才晋级。
        llm_fn: 仲裁判官的注入点（测试用）；缺省走 llm_gateway。

    返回值在 verdict 之外带：returned（仲裁退回，意见在 verdict.arbitration.gaps）、
    held（未判，暂不晋级）；verdict.exit_passed = 出口放行。

    v8.0.167：人工复检（count_failures=False）撞上正在进行的深研时只做预览——不落盘、不晋级、
    不搬目录。2026-11-27 实况：B3 还在跑，工作台上的「组装 + 验收自检」把课题晋级到 ready/，
    目录被搬走，worker 回到旧路径收尾时崩溃，最后的快照提交也随之丢失。
    """
    if not dry_run and not count_failures:
        from . import deep_research
        if deep_research.deep_dive_in_progress(topic_id):
            out = check_topic(topic_id, dry_run=True, count_failures=False, gate=gate, llm_fn=llm_fn)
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
    except Exception:  # noqa: BLE001 —— 关联失败不影响验收判据
        pass

    results = [
        check_a1(tdir, report_text),
        check_a2(tdir, topic_id, rec),
        check_a3(tdir, report_text),
        check_a4(tdir, report_text),
        check_a5(tdir),
        check_a6(tdir, report_text),
        check_a7(tdir, report_text),
        check_g1(report_chars),
        check_g2(rec, report_text, tdir),
        check_g3(tdir),
        check_g4(tdir),
        check_h1(tdir),
        check_h2(tdir),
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
    # 报告。不一致时即使全项通过也不晋级、不清缺口（挂 needs_human 等人合并）。
    dir_issues = state.stage_dir_issues(topic_id, stage, require_report=stage in ("ready", "active"))
    if dir_issues:
        verdict["dir_issues"] = dir_issues

    # v8.0.208 出口前仲裁门：机械全过、目录一致、还在 kickoff 的包，晋级前过一次 agent 仲裁
    arbitration = None
    if verdict["passed"] and not dir_issues and stage == "kickoff":
        arbitration = arbitrate_for_exit(topic_id, gate=gate, llm_fn=llm_fn, dry_run=dry_run)
    out: Dict[str, Any] = {"success": True, "topic_id": topic_id, "verdict": verdict}
    _mark_arbitration(out, verdict, arbitration)

    if dry_run:
        out["dry_run"] = True
        return out

    # 自检结果落盘
    (tdir / "kickoff-check.json").write_text(
        json.dumps(verdict, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    if verdict["passed"] and dir_issues:
        state.flag_dir_conflict(topic_id, dir_issues)
        append_card_event(tdir / "topic-card.md",
                          f"{state._now()} 阶段目录不一致，已挂 needs_human（须人工合并）: {'；'.join(dir_issues)}")
        return {"success": False, "topic_id": topic_id, "error": "；".join(dir_issues),
                "stage_dir_conflict": True, "verdict": verdict}
    if out.get("returned") or out.get("held"):
        # v8.0.208：仲裁没放行——不晋级、不清挂起标记。意见落状态 arbitral_gaps，等自动优化回路
        # （exit_review.fix_until_pass）或下一次运行；未判的没有意见可修，只等重试。
        record_arbitration(topic_id, arbitration)
        return out
    if verdict["passed"]:
        # v8.0.15：过检清零缺口标记对任意阶段生效——ready/active 课题复检全过时
        # 同样清残留（bsv 实例：晋级前已 in ready，旧 check_gaps 长期残留与
        # kickoff-check.json passed=true 矛盾）；目录搬移仍仅 kickoff→ready。
        with state.state_lock():
            data = state.load_state()
            state.upsert_topic(data, topic_id,
                               {"deep_dive_gaps": [], "check_gaps": [], "needs_human": False,
                                "arbitral_exhausted": False, "stage_dir_conflict": []})
            state.save_state(data)
    if verdict["passed"] and stage in ("kickoff",):
        if arbitration is not None:
            record_arbitration(topic_id, arbitration)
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
        # 计一次失败，几秒钟就把课题挂成 needs_human，次日的 worker 随即跳过它。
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
        # needs_human 在这里只置不清（v8.0.208，与 deep_research 同一口径）：此前按计数重算，
        # 一次机械缺口会把因仲裁退回计次用满、阶段目录冲突等原因挂起的课题悄悄解除挂起。
        needs_human = bool(rec.get("needs_human")) or any(c > GAP_REPAIR_LIMIT for c in bumped.values())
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

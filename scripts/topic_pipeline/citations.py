# -*- coding: utf-8 -*-
"""课题启动包管线（v8）——引用解析与正文口径（零 LLM）。

背景（v8.0.159 实测取证）：A4「参考文献真实」判据对 15 个 v7 迁移启动包
全部失效——报告正文没有任何可解析的引用标记，判据以「无引用则不卡」放行，
644 条 bib 条目实际零引用。同批包的 G2 判据亦靠独立追加的「知识库关联
（v8.0.9 G2 补齐）」段落凑够 5 条 wikilink 通过，而正文 wikilink 实际为 0。

本模块提供统一口径，供 A4/G2 判据与 B4 组装共用：

1. 正文口径（body scope）：判定「引用是否真的接入正文」时，只统计
   课题自身的实质产物（01_background / 02_problem / 03_scheme 下的
   正文与笔记），**排除**：
     - references-source.md（参考文献编号表本身，是待引用的目标而非引用方）
     - references.bib（bib 目标表）
     - kb-methods-pack.md（B4 挂载的素材包，非课题正文）
     - topic-card.md（课题卡）
     - 以 -source.md 结尾的 v7 原始素材（idea-source / scheme-source /
       method-manual-source：这些是 v7 迁移留存原稿，引用密度不代表
       v8 启动包正文的引用密度，计入会造成虚假高覆盖率）

2. 引用解析（resolve）：把正文中三种引用形态解析为 bib 键：
     - [ref:键名]      → 键名本身（v8 原生实键格式）
     - [ref:N]         → 序号占位（v8 B1 写作期占位，须映射到 bib 键）
     - [N]             → 纯数字角标（v7 迁移稿格式，对应 references-source.md
                        的编号表 / bib 键尾 refN）
   序号 → 键的映射按以下优先级（全部可查证，零猜测）：
     ① bib 键名以 ref<N> 结尾 → 直接命中
     ② bib 条目 note 字段含 [ref:N] → 直接命中
     ③ references-source.md 的编号条目与 bib 条目按 DOI/arXiv/标题匹配
     ④ 01_background/ 下回录表的「| [N] | DOI |」行
     ⑤ 正文里的显式对照表：表格某格是标签 [R1] / [1]，另一格恰为 bib 键
        （agent 自己写的「引用索引」表）
     ⑥ 正文里的编号文献定义行：「[ref:N] 第一作者 et al., 期刊 卷, 页 (年份) — arXiv:ID」
        与 bib 条目按 arXiv → DOI → 第一作者+年份（卷/页消歧）匹配
   ⑤⑥ 是 v8.0.167 补的。2026-11-27 首个真实深研包实测：B1 按提示词写了 163 个
   [ref:N]，文末也有逐条带 arXiv 号的定义行，但 bib 键是 Liu2024EuTe4Optical 这种，
   ①–④ 四种来源一个都对不上 → A1/A4 判「0 篇实引」。标签（非数字，如 R1）只在 ⑤
   显式给出时才被当作引用标记。

用法示例：
    from topic_pipeline.citations import body_text, resolve_citations
"""

from __future__ import annotations

import os
import re
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Sequence, Set, Tuple

# ---------------------------------------------------------------------------
# 正文口径
# ---------------------------------------------------------------------------

#: 不计入「正文引用密度」的文件名（精确匹配）
_EXCLUDED_NAMES = frozenset({
    "references-source.md",
    "references.bib",
    "kb-methods-pack.md",
    "topic-card.md",
})

#: v7 迁移留存原稿后缀（引用密度不代表 v8 启动包正文）
_SOURCE_SUFFIX = "-source.md"

#: 计入正文统计的子目录
_BODY_SUBDIRS = ("01_background", "02_problem", "03_scheme")


def _is_excluded(path: Path) -> bool:
    name = path.name
    if name in _EXCLUDED_NAMES:
        return True
    if name.endswith(_SOURCE_SUFFIX):
        return True
    return False


def body_files(tdir: Path) -> List[Path]:
    """课题目录下的正文文件列表（按正文口径过滤）。

    Args:
        tdir: 课题目录
    Returns:
        排序后的 .md 路径列表
    """
    out: List[Path] = []
    for sub in _BODY_SUBDIRS:
        d = tdir / sub
        if not d.exists():
            continue
        for p in sorted(d.rglob("*.md")):
            if _is_excluded(p):
                continue
            out.append(p)
    return out


def body_text(tdir: Path, include_report: bool = True) -> str:
    """拼接课题正文文本（正文口径）。

    Args:
        tdir: 课题目录
        include_report: 是否并入 topic-report.md（报告是正文视图，应计入）
    Returns:
        正文拼接文本
    """
    parts: List[str] = []
    for p in body_files(tdir):
        try:
            parts.append(p.read_text(encoding="utf-8"))
        except Exception:  # noqa: BLE001
            continue
    if include_report:
        rp = tdir / "topic-report.md"
        if rp.exists():
            try:
                parts.append(rp.read_text(encoding="utf-8"))
            except Exception:  # noqa: BLE001
                pass
    return "\n".join(parts)


# ---------------------------------------------------------------------------
# bib 读取与序号映射
# ---------------------------------------------------------------------------

_KEY_RE = re.compile(r"^@\w+\{([^,]+),", re.M)
_REF_SUFFIX_RE = re.compile(r"ref(\d+)$", re.I)


def read_bib_keys(bib_path: Path) -> List[str]:
    """读取 bib 键名列表（保持文件内顺序）。"""
    if not bib_path.exists():
        return []
    text = bib_path.read_text(encoding="utf-8")
    return [m.group(1).strip() for m in _KEY_RE.finditer(text)]


def _bib_entries(bib_text: str) -> List[Tuple[str, str]]:
    """切分 bib 条目 → [(键名, 条目原文)]。"""
    out: List[Tuple[str, str]] = []
    for chunk in re.split(r"(?=^@\w+\{)", bib_text, flags=re.M):
        chunk = chunk.strip()
        if not chunk.startswith("@"):
            continue
        m = _KEY_RE.match(chunk)
        if m:
            out.append((m.group(1).strip(), chunk))
    return out


def _norm_doi(v: str) -> str:
    return (v or "").strip().lower().rstrip(".")


def _norm_title(v: str) -> str:
    s = re.sub(r"\s+", " ", (v or "").lower())
    s = re.sub(r"[^\w一-鿿]+", "", s)
    return s


def _entry_field(entry: str, field: str) -> str:
    m = re.search(rf"\b{field}\s*=\s*\{{([^}}]*)\}}", entry, re.I | re.S)
    return m.group(1).strip() if m else ""


def _entry_doi(entry: str) -> str:
    for pat in (r"\bdoi\s*=\s*\{([^}]*)\}", r"\bDOI:\s*([^\s,]+)"):
        m = re.search(pat, entry, re.I)
        if m:
            return _norm_doi(m.group(1))
    return ""


def _entry_arxiv(entry: str) -> str:
    for pat in (r"\beprint\s*=\s*\{([^}]*)\}", r"\barxiv\s*=\s*\{([^}]*)\}",
                r"arxiv\.org/abs/([0-9]{4}\.[0-9]{4,5})"):
        m = re.search(pat, entry, re.I)
        if m:
            return m.group(1).strip().rstrip(". ")
    return ""


def _entry_first_author(entry: str) -> str:
    """第一作者姓氏（author 字段首个作者：'Liu, Qiaomei' → 'liu'；'Q. Liu' → 'liu'）。"""
    authors = _entry_field(entry, "author")
    if not authors:
        return ""
    first = re.split(r"\s+and\s+", authors, maxsplit=1, flags=re.I)[0].strip()
    surname = first.split(",")[0] if "," in first else (first.split() or [""])[-1]
    return re.sub(r"[^a-z一-鿿]", "", surname.lower())


#: author 字段不可用的写法（agent 按「无法核实的元数据不填充」纪律如实标注）
_UNUSABLE_AUTHOR_RE = re.compile(r"unknown|未知|待核实|^\{\s*\}$|^$", re.I)


def _author_unusable(entry: str) -> bool:
    a = _entry_field(entry, "author").strip()
    return not a or bool(_UNUSABLE_AUTHOR_RE.search(a))


def _key_prefix(entry_key: str) -> Tuple[str, str]:
    """条目键的「姓氏+年份」前缀（Wang2024PolarCDWChirality → ('wang', '2024')）。"""
    m = re.match(r"^([A-Z][a-z]{1,15})((?:19|20)\d{2})[A-Z_]", entry_key)
    return (m.group(1).lower(), m.group(2)) if m else ("", "")


def _entry_year(entry: str) -> str:
    m = re.search(r"(20\d{2}|19\d{2})", _entry_field(entry, "year") or "")
    return m.group(1) if m else ""


#: 正文内的编号文献定义行：行首（可带标题符 / 列表符 / 加粗）是 [ref:N] 或 [N]，其后是文献描述
_DEF_LINE_RE = re.compile(r"^\s*(?:#{1,6}\s*|[-*•]\s+|\d+[.、)]\s+)?\**\s*\[ref:(\d{1,3})\]\**\s*(.*)$")
_DEF_LINE_NUM_RE = re.compile(r"^\s*(?:#{1,6}\s*|[-*•]\s+)?\**\s*\[(\d{1,3})\]\**\s+(.*)$")
#: 文献标签的形态：R1 / ref:1 / 1 ——不认 S1、T2 这类步骤或表格编号（免得把「步骤 → 来源」
#: 的对应当成引用标签）
_LABEL_BODY = r"(?:[Rr][eE][fF]:?)?[Rr]?\d{1,3}"
#: 表格单元格里的引用标签：整格只是一个 [R1] / [1] / [ref:1]
_LABEL_CELL_RE = re.compile(r"^\**\s*\[(" + _LABEL_BODY + r")\]\s*\**$")


def _match_def(text: str, by_arxiv: Dict[str, str], by_doi: Dict[str, str],
               by_author_year: Dict[Tuple[str, str], List[Dict[str, str]]],
               by_volpage: Optional[Dict[Tuple[str, str], List[Tuple[str, str]]]] = None) -> str:
    """把一行文献描述对到 bib 条目：arXiv → DOI → 卷+页+年份 → 第一作者+年份（卷/页消歧）。对不上返回空串。"""
    if by_volpage:
        # 「Nat Commun 15, 9276 (2024)」：卷、首页、年份三者同时吻合才算
        m_vp = re.search(r"(?<!\d)(\d{1,4})\s*[,，]\s*(\d{1,6})(?!\d)", text)
        y_vp = re.search(r"(20\d{2}|19\d{2})", text)
        if m_vp and y_vp:
            cands = [k for k, y in by_volpage.get((m_vp.group(1), m_vp.group(2)), []) if y == y_vp.group(0)]
            if len(cands) == 1:
                return cands[0]
    m = re.search(r"arxiv[:\s]*([0-9]{4}\.[0-9]{4,5})", text, re.I)
    if m and m.group(1) in by_arxiv:
        return by_arxiv[m.group(1)]
    m = re.search(r"(10\.\d{4,9}/[^\s,;)\]}]+)", text)
    if m and _norm_doi(m.group(1)) in by_doi:
        return by_doi[_norm_doi(m.group(1))]
    # 姓氏须是标签后的第一个词，且紧跟 et al / 逗号 / and（正文换行后恰以角标开头的句子对不上）
    m = re.match(r"\s*([A-Z][A-Za-zÀ-ÿ'\-]+)\s*(?:et\s+al|[,.]|and\b)", text)
    y = re.search(r"(20\d{2}|19\d{2})", text)
    if not (m and y):
        return ""
    cands = by_author_year.get((m.group(1).lower(), y.group(0))) or []
    if not cands:
        return ""
    if len(cands) == 1:
        return cands[0]["key"]
    nums = set(re.findall(r"\d+", text))
    best, best_score = "", 0
    for c in cands:
        score = sum(1 for f in ("volume", "pages")
                    if c.get(f) and any(tok and tok in nums for tok in re.split(r"[-–,]", c[f])))
        if score > best_score:
            best, best_score = c["key"], score
    return best


def build_number_map(tdir: Path, bib_keys: Sequence[str]) -> Dict[str, str]:
    """构建「序号 → bib 键」映射（仅用可查证依据，逐级降级）。

    优先级：
      ① bib 键名以 ref<N> 结尾
      ② bib 条目 note 字段含 [ref:N]
      ③ references-source.md 编号条目与 bib 条目按 DOI / arXiv / 标题匹配
      ④ 01_background/ 下回录表的「| [N] | DOI |」行
      ⑤ 正文里的显式对照表（标签格 + bib 键格）
      ⑥ 正文里的编号文献定义行（arXiv → DOI → 第一作者+年份）

    Returns:
        {"1": "Porta2020ItIsAllAboutPhases", "R1": "Liu2024EuTe4Optical", ...}（仅含成功映射项；
        数字键是序号，非数字键是 ⑤ 显式给出的标签）
    """
    bib_path = tdir / "04_references" / "references.bib"
    if not bib_path.exists():
        return {}
    bib_text = bib_path.read_text(encoding="utf-8")
    entries = _bib_entries(bib_text)

    num_map: Dict[str, str] = {}
    _by_doi: Dict[str, str] = {}
    for _k, _e in entries:
        _d = _entry_doi(_e)
        if _d:
            _by_doi.setdefault(_d, _k)

    # ① 键名 ref<N> 后缀
    for k in bib_keys:
        m = _REF_SUFFIX_RE.search(k)
        if m:
            num_map.setdefault(str(int(m.group(1))), k)

    # ② note 字段首个 [ref:N] —— 权威归属依据。
    #    实测校准（ATI 包 20 条正文标题逐条比对）：note 字段 20/20 正确，
    #    而 bib 内节注释标记（% ===== [ref:N] =====）只对 9/20 正确
    #    （B3 续写时补条目未回插标记，标记序号与正文编号已漂移）。
    #    note 字段常含两个编号（自身 + 下一条目，如 "[ref:1] … [ref:2]"），
    #    故只取**首个**编号作为本条目归属。
    for key, entry in entries:
        note = _entry_field(entry, "note")
        if not note:
            note = entry
        m = re.search(r"\[ref:(\d+)\]", note)
        if m:
            num_map.setdefault(str(int(m.group(1))), key)

    # ②' bib 内节注释标记（% ===== [ref:N] =====）——次级依据，
    #     仅在 note 字段缺失时补位。
    pending = ""
    for line in bib_text.splitlines():
        m_mark = re.match(r"^\s*%\s*=+\s*\[ref:(\d+)\]\s*=+\s*$", line)
        if m_mark:
            pending = str(int(m_mark.group(1)))
            continue
        if pending:
            m_entry = re.match(r"^@\w+\{([^,]+),", line.strip())
            if m_entry:
                num_map.setdefault(pending, m_entry.group(1).strip())
                pending = ""

    # ③ references-source.md 编号表 ↔ bib 条目（DOI / arXiv / 标题）
    src = tdir / "04_references" / "references-source.md"
    if src.exists() and src.stat().st_size > 0:
        src_text = src.read_text(encoding="utf-8")
        # 编号条目： [N] 作者. 题名. ...
        items: List[Tuple[int, str]] = []
        for m in re.finditer(r"^\[(\d+)\]\s*(.+?)(?=\n\s*\n|\n\[|\Z)", src_text,
                             flags=re.M | re.S):
            items.append((int(m.group(1)), m.group(2)))
        # bib 侧索引
        by_doi: Dict[str, str] = {}
        by_arxiv: Dict[str, str] = {}
        by_title: Dict[str, str] = {}
        for key, entry in entries:
            doi = _entry_doi(entry)
            if doi:
                by_doi.setdefault(doi, key)
            ax = _entry_arxiv(entry)
            if ax:
                by_arxiv.setdefault(ax, key)
            ti = _norm_title(_entry_field(entry, "title"))
            if ti:
                by_title.setdefault(ti, key)
        for n, item in items:
            nk = str(n)
            if nk in num_map:
                continue
            doi = ""
            m_doi = re.search(r"DOI:\s*([^\s]+)", item, re.I)
            if m_doi:
                doi = _norm_doi(m_doi.group(1))
            if doi and doi in by_doi:
                num_map[nk] = by_doi[doi]
                continue
            ax = ""
            m_ax = re.search(r"arXiv[:\s]+([0-9]{4}\.[0-9]{4,5})", item, re.I)
            if m_ax:
                ax = m_ax.group(1)
            if ax and ax in by_arxiv:
                num_map[nk] = by_arxiv[ax]
                continue
            # 标题匹配：取编号条目中首个句号前的题名片段
            title = _norm_title(re.split(r"[.,]", item.strip())[0])
            if len(title) >= 12 and title in by_title:
                num_map[nk] = by_title[title]

    # ④ 元数据回录表（Markdown 表格）| 编号 | DOI | ... |
    #    v8 原生包把编号 ↔ DOI 的权威对照放在 01_background/ 下的回录文件里，
    #    比 references-source.md 更结构化，优先采用。
    for meta_file in sorted((tdir / "01_background").glob("*.md")) if \
            (tdir / "01_background").exists() else []:
        if meta_file.name.endswith("-source.md"):
            continue
        try:
            meta_text = meta_file.read_text(encoding="utf-8")
        except Exception:  # noqa: BLE001
            continue
        rows = re.findall(r"^\|\s*\[(\d+)\]\s*\|\s*([^|]+?)\s*\|", meta_text, re.M)
        if not rows:
            continue
        for n, doi_raw in rows:
            nk = str(int(n))
            if nk in num_map:
                continue
            doi = _norm_doi(doi_raw)
            if not doi or doi in ("—", "-", "无"):
                continue
            key = _by_doi.get(doi)
            if key:
                num_map[nk] = key

    # ⑤⑥ 正文自身给出的对应关系（零 LLM，只用可核对的标识）
    if entries:
        by_arxiv: Dict[str, str] = {}
        by_doi: Dict[str, str] = {}
        by_author_year: Dict[Tuple[str, str], List[Dict[str, str]]] = {}
        by_volpage: Dict[Tuple[str, str], List[Tuple[str, str]]] = {}
        for key, entry in entries:
            ax = _entry_arxiv(entry)
            if ax:
                by_arxiv.setdefault(ax, key)
            doi = _entry_doi(entry)
            if doi:
                by_doi.setdefault(doi, key)
            yr = _entry_year(entry)
            # 第一作者姓氏：author 字段可用取字段，否则回退到条目键的「姓氏+年份」前缀
            fa = "" if _author_unusable(entry) else _entry_first_author(entry)
            if not fa:
                kp = _key_prefix(key)
                fa = kp[0] if (kp[1] and (not yr or kp[1] == yr)) else ""
            if fa and yr:
                by_author_year.setdefault((fa, yr), []).append(
                    {"key": key, "volume": _entry_field(entry, "volume"),
                     "pages": _entry_field(entry, "pages")})
            vol, pg = _entry_field(entry, "volume").strip(), _entry_field(entry, "pages").strip()
            if vol and pg and yr:
                head = re.split(r"[-–,]", pg)[0].strip()
                if vol.isdigit() and head.isdigit():
                    by_volpage.setdefault((vol, head), []).append((key, yr))
        keyset = {k for k, _ in entries}
        #: 行内「标签（键）」/「标签 = 键」/「标签: 键」（R1（Liu2024EuTe4Optical）、R13 = Kim2022…）
        inline_pair = None
        if keyset:
            inline_pair = re.compile(
                r"\[?(" + _LABEL_BODY + r")\]?\s*[（(=＝:：]\s*[`\"“'『]?(" + "|".join(re.escape(k) for k in sorted(keyset, key=len, reverse=True)) + r")(?![A-Za-z0-9_])")
        for p in body_files(tdir):
            try:
                text = p.read_text(encoding="utf-8")
            except Exception:  # noqa: BLE001
                continue
            if inline_pair:
                for m in inline_pair.finditer(text):
                    lab = m.group(1)
                    num_map.setdefault(str(int(lab)) if lab.isdigit() else lab, m.group(2))
            for line in text.splitlines():
                if line.lstrip().startswith("|"):
                    cells = [c.strip() for c in line.strip().strip("|").split("|")]
                    labels = [m.group(1) for c in cells for m in [_LABEL_CELL_RE.match(c)] if m]
                    keys = [k for k in (c.strip("`* ") for c in cells) if k in keyset]
                    if labels and len(keys) == 1:
                        for lab in labels:
                            num_map.setdefault(str(int(lab)) if lab.isdigit() else lab, keys[0])
                    continue
                m = _DEF_LINE_RE.match(line) or _DEF_LINE_NUM_RE.match(line)
                if not m:
                    continue
                label = str(int(m.group(1)))
                if label in num_map:
                    continue
                hit = _match_def(m.group(2), by_arxiv, by_doi, by_author_year, by_volpage)
                if hit:
                    num_map[label] = hit

    return num_map


def other_cited_keys(text: str, entries: Sequence[Tuple[str, str]]) -> Set[str]:
    """不经引用记号、但同样可核对的「正文实引」：

    · 正文直接写出了条目键（整词出现，长度 ≥6）——与 [ref:键] 只差一层方括号；
    · 条目 source 指向知识库页（knowledge/wiki/<域>/<页>.md），正文以 [[<域>/<页>]] 或 [[<页>]]
      链接到该页——方法 / 概念类条目在正文里的引用方式就是链接（2026-11-27 首个真实深研包：
      writer 把 15 个知识库页登记成 @misc 条目，正文用 [[methods/…]] 引用，旧口径判它们全部
      「未被引用」，文献库 36 条的覆盖率被压到 39%）。
    """
    out: Set[str] = set()
    if not text:
        return out
    for key, entry in entries:
        if len(key) >= 6 and re.search(r"(?<![A-Za-z0-9_])" + re.escape(key) + r"(?![A-Za-z0-9_])", text):
            out.add(key)
    for key, entry in entries:
        m = re.search(r"knowledge[/\\]wiki[/\\]([^/\\}\s;]+)[/\\]([^/\\}\s;]+?)\.md", _entry_field(entry, "source") + " " + entry,
                      re.I)
        if not m:
            continue
        ns, page = m.group(1), m.group(2)
        targets = {ns + "/" + page, page}
        for link in re.findall(r"\[\[([^\]|#]+)(?:[|#][^\]]*)?\]\]", text):
            name = link.strip().replace("\\", "/")
            name = name[2:] if name.startswith("./") else name
            if name in targets or name.split("/")[-1] == page and name.startswith(ns):
                out.add(key)
                break
    return out


# ---------------------------------------------------------------------------
# 引用解析
# ---------------------------------------------------------------------------

#: [ref:xxx] —— 键名可含字母/数字/下划线/连字符/点
_REF_MARK_RE = re.compile(r"\[ref:([^\]\s]+)\]")
#: [ref:1, ref:2] / [ref:1,KB:xxx] —— 组合写法
_REF_GROUP_RE = re.compile(r"\[ref:([^\]]+)\]")
#: 纯数字角标 [12]
_NUM_MARK_RE = re.compile(r"\[(\d{1,3})\]")

#: 合法 bib 键形态（用于判定 [ref:xxx] 是否为真实引用）
_REF_KEY_RE = re.compile(r"^[A-Za-z0-9_.\-]{1,}$")
#: 引用编号上限——超过此值视为晶向/物理量（如 [111]、[001]），不是文献角标
_MAX_REF_NUMBER = 99


def _is_ref_key_token(v: str) -> bool:
    """判断 [ref:X] 中的 X 是否为可解析的键/序号标记。

    `[ref:` 前缀已是明确的引用意图，故此处只排除三类非引用：
      - 格式说明占位符 "N"（正文里描述 `[ref:N]` 约定时出现）
      - 含冒号的 KB 标注（如 "KB:截止定律"）
      - 区间写法（如 "21–28"）
    """
    if not _REF_KEY_RE.match(v):
        return False
    if v == "N":
        return False
    return True


def _split_ref_group(payload: str) -> List[str]:
    """把 [ref:1, ref:2] / [ref:4, ref:5] 拆成单个标记。"""
    out: List[str] = []
    for part in re.split(r"[,;、]", payload):
        p = part.strip()
        if not p:
            continue
        if p.lower().startswith("ref:"):
            p = p[4:].strip()
        if p:
            out.append(p)
    return out


_LABEL_PATTERN_CACHE: Dict[Tuple[str, ...], "re.Pattern[str]"] = {}


def _label_pattern(labels: Sequence[str]) -> "re.Pattern[str]":
    key = tuple(labels)
    pat = _LABEL_PATTERN_CACHE.get(key)
    if pat is None:
        if len(_LABEL_PATTERN_CACHE) > 64:
            _LABEL_PATTERN_CACHE.clear()
        pat = re.compile(r"\[(?:" + "|".join(re.escape(l) for l in labels) + r")\]")
        _LABEL_PATTERN_CACHE[key] = pat
    return pat


def extract_markers(text: str, labels: Optional[Sequence[str]] = None) -> List[str]:
    """抽取正文中的全部引用标记（统一为标记值字符串）。

    返回值含四类：
      - 实键名（形如 Porta2020ItIsAllAboutPhases）
      - 序号（形如 "12"，来自 [ref:12] 或 [12]）
      - 组合标记被拆成的多个单值
      - 标签（形如 "R1"，来自 [R1]）——仅当 labels 里给出了该标签（正文里的显式
        对照表声明过它指向哪个 bib 键）才抽取；没有声明的方括号词不当作引用

    排除的非引用形态：
      - Markdown 表格行内的 [N]（编号表本身，是引用目标而非引用方）
      - ≥100 的数字方括号（晶向 [111] / 面指数 [001]）
      - 格式说明占位符与 KB 标注（见 _is_ref_key_token）
    """
    marks: List[str] = []
    covered = set()
    for m in _REF_GROUP_RE.finditer(text):
        covered.update(range(m.start(), m.end()))
        for v in _split_ref_group(m.group(1)):
            if _is_ref_key_token(v):
                marks.append(v)

    for m in _NUM_MARK_RE.finditer(text):
        if m.start() in covered:
            continue
        num = int(m.group(1))
        if num > _MAX_REF_NUMBER:
            continue  # 晶向 / 面指数等，非文献角标
        # 表格行内的 [N] 是编号表条目，不是引用方
        line_start = text.rfind("\n", 0, m.start()) + 1
        line = text[line_start:m.start()]
        if line.lstrip().startswith("|"):
            continue
        marks.append(m.group(1))
    labels = [l for l in dict.fromkeys(labels or []) if l and not l.isdigit()]
    if labels:
        labels.sort(key=len, reverse=True)
        for m in _label_pattern(labels).finditer(text):
            if m.start() not in covered:
                marks.append(m.group(0)[1:-1])
    return marks


def resolve_citations(text: str, bib_keys: Sequence[str],
                      num_map: Optional[Dict[str, str]] = None,
                      extra_cited: Optional[Set[str]] = None) -> Dict[str, Any]:
    """解析正文引用标记，产出可查证的对齐结果。

    Returns:
        {
          "cited_keys": [bib 键,...]        成功解析到 bib 的引用键
          "dangling": [标记,...]            无法解析到 bib 的标记
          "cited_count": int                成功解析数（去重）
          "dangling_count": int             悬空标记数
          "uncited_bib": [bib 键,...]       bib 中未被正文引用的条目
          "cited_ratio": float              引用覆盖率（0-1）
          "total_markers": int              正文引用标记总数
          extra_cited 由调用方经 other_cited_keys 给出（直接写出键名 / 知识库链接等价）
        }
    """
    bibset = set(bib_keys)
    num_map = num_map or {}
    marks = extract_markers(text, [k for k in num_map if not k.isdigit()])

    cited: Set[str] = set()
    dangling: Set[str] = set()
    for mk in marks:
        if mk in bibset:
            cited.add(mk)
            continue
        mapped = num_map.get(mk)
        if mapped is None and mk.isdigit():
            mapped = num_map.get(str(int(mk)))
        if mapped and mapped in bibset:
            cited.add(mapped)
            continue
        dangling.add(mk)

    cited |= {k for k in (extra_cited or set()) if k in bibset}
    n_bib = len(bibset)
    uncited = sorted(bibset - cited) if n_bib else []
    return {
        "cited_keys": sorted(cited),
        "dangling": sorted(dangling),
        "cited_count": len(cited),
        "dangling_count": len(dangling),
        "uncited_bib": uncited,
        "cited_ratio": (len(cited) / n_bib) if n_bib else 0.0,
        "total_markers": len(marks),
    }


def unwrap_topic_id_refs(tdir: Path, topic_ids: Optional[Sequence[str]] = None) -> List[str]:
    """把正文里 `[ref:<本库课题 ID>]` 还原成纯课题 ID（零 LLM，落盘）。

    B2 写「与本库既有课题的对照」时，可能把课题 ID 当成文献键加上 `[ref:]`——它不是文献引用，
    却会被 A4 判成「引用了 bib 中不存在的键」（2026-11-28 实测 keldysh）。Returns 被改动的文件。
    """
    if topic_ids is None:
        from . import state as _state
        topic_ids = set((_state.load_state().get("topics") or {}).keys())
    ids = {str(t) for t in topic_ids if t}
    if not ids:
        return []
    changed: List[str] = []
    for p in body_files(tdir):
        try:
            old = p.read_text(encoding="utf-8")
        except Exception:  # noqa: BLE001
            continue
        if "[ref:" not in old:
            continue

        def _sub(m: "re.Match[str]") -> str:
            return m.group(1) if m.group(1) in ids else m.group(0)

        new = re.sub(r"\[ref:([^\]\s]+)\]", _sub, old)
        if new != old:
            p.write_text(new, encoding="utf-8")
            changed.append(str(p.relative_to(tdir)) if p.is_relative_to(tdir) else str(p))
    return changed


def unwrap_nonref_markers(tdir: Path, bib_keys: Optional[Sequence[str]] = None) -> List[str]:
    """把正文里「明显不是文献」的 `[ref:X]` 还原成裸文本（零 LLM，落盘）。

    2026-12-05 实测（attosecond-light-field）：writer 把判据编号与符号也包成引用标记——
    `[ref:K6]`、`[ref:U]`。它们不是文献，A4 却按「引用了 bib 中不存在的键」判不过，
    而零 LLM 的引用归一链只认数字序号 `[ref:N]`，修不了这种写法 → 那一轮重研白跑。

    判「不是文献」的两条依据（都可核对，不猜）：
    ① X 在本包的判据口径表 / 步骤标题里被定义过（如 `| K6 |`、`## S3`）→ 它是本包内部的编号；
    ② X 是单字母或短符号（U、E、ξ、Δω_n 这类）且不在 bib 键表里 → 它是符号。
    两条都不满足就原样保留（宁可留着悬空，也别误删真引用）。
    """
    if bib_keys is None:
        bib_keys = bib_keys_in_topic(tdir)
    keys = {str(k) for k in (bib_keys or [])}
    defined = _internal_ids(tdir)
    changed: List[str] = []
    for p in body_files(tdir):
        try:
            old = p.read_text(encoding="utf-8")
        except Exception:  # noqa: BLE001
            continue
        if "[ref:" not in old:
            continue

        def _sub(m: "re.Match[str]") -> str:
            x = m.group(1)
            if x in keys:                      # 真引用，不动
                return m.group(0)
            if x in defined:                    # 本包内部编号（判据 / 步骤）
                return x
            if len(x) <= 3 and not x.isdigit():  # 短符号（U、E、ξ…）
                return x
            return m.group(0)

        new = re.sub(r"\[ref:([^\]\s]+)\]", _sub, old)
        if new != old:
            p.write_text(new, encoding="utf-8")
            changed.append(str(p.relative_to(tdir)) if p.is_relative_to(tdir) else str(p))
    return changed


def _internal_ids(tdir: Path) -> set:
    """本包内部定义的编号：判据口径表里的编号（K6 / C3 …）与步骤号（S1 …）。"""
    ids = set()
    for p in body_files(tdir):
        try:
            text = p.read_text(encoding="utf-8")
        except Exception:  # noqa: BLE001
            continue
        for m in re.finditer(r"^\|\s*([A-Z]\d{1,3})\s*\|", text, re.M):   # | K6 | …
            ids.add(m.group(1))
        for m in re.finditer(r"^#{2,4}\s*(?:[一二三四五六七八九十]+、)?\s*([A-Z]\d{1,3})\b", text, re.M):
            ids.add(m.group(1))
    return ids


def bib_keys_in_topic(tdir: Path) -> List[str]:
    """本包文献库的条目键（references.bib）。"""
    bib = tdir / "04_references" / "references.bib"
    keys: List[str] = []
    if not bib.exists():
        return keys
    try:
        text = bib.read_text(encoding="utf-8")
    except Exception:  # noqa: BLE001
        return keys
    for m in re.finditer(r"@\w+\s*\{\s*([^,\s]+)\s*,", text):
        keys.append(m.group(1))
    return keys


# ---------------------------------------------------------------------------
# 引用键归一（B4 组装期）
# ---------------------------------------------------------------------------

#: [ref:N] —— 序号占位（需映射到 bib 实键）
_REF_PLACEHOLDER_RE = re.compile(r"\[ref:(\d+)\]")


def normalize_ref_markers(text: str, num_map: Dict[str, str]) -> Tuple[str, List[str]]:
    """把正文中的 [ref:N] 序号占位替换为 [ref:<bib实键>]。

    v8 契约（B1 写作期以序号占位、组装期映射为实际键名）在 v8 原生包已生效，
    但 ATI 包实测仍残留 [ref:1]…[ref:20] 占位，导致 A4 判全部判为悬空引用。
    本函数在 B4 组装前对正文产物做归一，使报告与正文一致。

    Args:
        text: 正文文本
        num_map: 序号 → bib 键映射（见 build_number_map）
    Returns:
        (归一后文本, 未被映射的序号列表)
    """
    unmapped: List[str] = []

    def _sub(m: "re.Match[str]") -> str:
        n = m.group(1)
        key = num_map.get(n) or num_map.get(str(int(n)))
        if not key:
            unmapped.append(n)
            return m.group(0)
        return f"[ref:{key}]"

    return _REF_PLACEHOLDER_RE.sub(_sub, text), unmapped


def normalize_topic_refs(tdir: Path, files: Optional[Iterable[Path]] = None) -> Dict[str, Any]:
    """把课题正文产物中的 [ref:N] 占位归一为 bib 实键（零 LLM，落盘）。

    Args:
        tdir: 课题目录
        files: 待归一文件（默认 body_files(tdir)）
    Returns:
        {"changed": [...], "unmapped": [...], "files": N}
    """
    bib_path = tdir / "04_references" / "references.bib"
    keys = read_bib_keys(bib_path)
    num_map = build_number_map(tdir, keys)
    targets = list(files) if files is not None else body_files(tdir)
    changed: List[str] = []
    unmapped: List[str] = []
    for p in targets:
        try:
            old = p.read_text(encoding="utf-8")
        except Exception:  # noqa: BLE001
            continue
        if "[ref:" not in old:
            continue
        new, un = normalize_ref_markers(old, num_map)
        unmapped.extend(un)
        if new != old:
            p.write_text(new, encoding="utf-8")
            changed.append(str(p.relative_to(tdir)) if p.is_relative_to(tdir) else str(p))
    return {"changed": changed, "unmapped": sorted(set(unmapped)), "files": len(targets),
            "num_map_size": len(num_map)}


# ---------------------------------------------------------------------------
# KB wikilink 正文口径
# ---------------------------------------------------------------------------

#: 附录段标题（G2 补齐块）——不计入正文 wikilink
_APPENDIX_HEAD_RE = re.compile(
    r"^#{1,3}\s*知识库关联（v8\.0\.9[^\n]*$", re.M)
#: 附录段后续小节（该块内的小标题一并排除）
_APPENDIX_SUB_RE = re.compile(
    r"^#{1,3}\s*(?:知识库关联（v8\.0\.9[^\n]*|物理链条总述)[^\n]*$", re.M)


def strip_appendix_blocks(text: str) -> str:
    """剔除 G2 补齐附录段（及配套小节），返回纯正文文本。

    依据：v8.0.9 wikilink 补齐块是「为过门而贴」的独立附录段，
    其链接与课题正文无因果关系；G2 判据必须只认正文内联链接。
    """
    out = text
    for _ in range(3):
        m = _APPENDIX_HEAD_RE.search(out)
        if not m:
            break
        start = m.start()
        nxt = re.search(r"^#{1,2}\s+\S", out[m.end():], re.M)
        end = m.end() + (nxt.start() if nxt else len(out) - m.end())
        out = out[:start] + out[end:]
    return out


def body_wikilinks(text: str) -> List[str]:
    """正文 wikilink 列表（去重，剔除附录段贡献）。"""
    clean = strip_appendix_blocks(text)
    return sorted(set(re.findall(r"\[\[([^\]]+)\]\]", clean)))

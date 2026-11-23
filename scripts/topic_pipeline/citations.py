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


def build_number_map(tdir: Path, bib_keys: Sequence[str]) -> Dict[str, str]:
    """构建「序号 → bib 键」映射（仅用可查证依据，逐级降级）。

    优先级：
      ① bib 键名以 ref<N> 结尾
      ② bib 条目 note 字段含 [ref:N]
      ③ references-source.md 编号条目与 bib 条目按 DOI / arXiv / 标题匹配

    Returns:
        {"1": "Porta2020ItIsAllAboutPhases", ...}（仅含成功映射项）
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

    return num_map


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


def extract_markers(text: str) -> List[str]:
    """抽取正文中的全部引用标记（统一为标记值字符串）。

    返回值含三类：
      - 实键名（形如 Porta2020ItIsAllAboutPhases）
      - 序号（形如 "12"，来自 [ref:12] 或 [12]）
      - 组合标记被拆成的多个单值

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
    return marks


def resolve_citations(text: str, bib_keys: Sequence[str],
                      num_map: Optional[Dict[str, str]] = None) -> Dict[str, Any]:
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
        }
    """
    bibset = set(bib_keys)
    num_map = num_map or {}
    marks = extract_markers(text)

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

# -*- coding: utf-8 -*-
"""课题启动包管线（v8）——正文内联 KB wikilink 注入（零 LLM）。

背景（v8.0.159 实测取证）：v7 迁移启动包的正文 wikilink 实际为 0，G2（≥5）
是靠独立追加的「知识库关联（v8.0.9 G2 补齐）」段落贴 5–6 条链接过门的——
该段落与课题正文无因果关系，计入即失去把关意义。

本模块把 KB 关联改为**正文内联**：在正文真实出现概念/方法/材料名的位置，
就地补上 `[[页名]]` 链接（首次出现处），使 G2 的 wikilink 计数反映
「正文与知识库的真实关联」，而非附录凑数。

红线：
  - 只链 knowledge/wiki/ 下**实存**页（插入前逐条 os.path 级核实存在性），
    绝不写入死链。
  - 首次出现处链接，同一概念不重复链接；不改写正文语义，只加链接标记。
  - 找不到足够实存页时如实报「KB 覆盖不足」，不凑数。
"""

from __future__ import annotations

import re
import unicodedata
from pathlib import Path
from typing import Dict, List, Optional, Set, Tuple

#: KB wiki 根目录（相对项目根）
WIKI_DIRNAME = ("knowledge", "wiki")


def _norm(s: str) -> str:
    """归一化：去重音、只留字母数字与汉字、小写。"""
    s = unicodedata.normalize("NFKD", s or "")
    s = "".join(ch for ch in s if not unicodedata.combining(ch))
    s = re.sub(r"[*_`\[\]]", "", s)
    return re.sub(r"[^0-9a-z一-鿿]+", "", s.lower())


def _wiki_pages(wiki_root: Path) -> List[Tuple[str, str]]:
    """扫描 KB 实存页 → [(相对路径无后缀, 页面标题)]。"""
    out: List[Tuple[str, str]] = []
    if not wiki_root.exists():
        return out
    for f in sorted(wiki_root.rglob("*.md")):
        try:
            text = f.read_text(encoding="utf-8")
        except Exception:  # noqa: BLE001
            continue
        if "merged_into:" in text[:1200]:
            continue  # 合并 stub，非实存页
        rel = f.relative_to(wiki_root).with_suffix("")
        stem = "/".join(rel.parts)
        title = ""
        m = re.search(r'^title:\s*["\']?([^"\'\n]+)', text, re.M)
        if m:
            title = m.group(1).strip()
        if not title:
            m = re.search(r"^#\s+(.+)$", text, re.M)
            title = m.group(1).strip() if m else f.stem
        # 论文页的文件名常含被截断的残词（如 "...-of-solids-using-high-harm"），
        # 其 title 若以常见停用词结尾则为截断产物，不宜作为内联链接文本。
        if _is_truncated_title(title):
            continue
        out.append((stem, title))
    return out


#: 截断残词黑名单（标题末尾出现即视为截断产物，不可作链接文本）
_TRUNC_TAIL = (
    "the", "of", "and", "for", "in", "on", "with", "a", "an", "to",
)


def _is_truncated_title(title: str) -> bool:
    """判断标题是否为文件名截断产物。"""
    t = (title or "").strip()
    if not t:
        return True
    last = re.split(r"[\s\-_]+", t)[-1].strip().lower()
    if last in _TRUNC_TAIL:
        return True
    # 过短且含空格的词组（如 "The"）
    if len(t) <= 3:
        return True
    return False


def _candidate_terms(pages: List[Tuple[str, str]]) -> List[Tuple[str, str, str]]:
    """构造候选（页面相对路径, 页面标题, 归一化标题）三元组。"""
    cands: List[Tuple[str, str, str]] = []
    for stem, title in pages:
        n = _norm(title)
        if len(n) < 3:
            continue
        cands.append((stem, title, n))
    # 长标题优先（更具体的概念先匹配）
    cands.sort(key=lambda c: -len(c[2]))
    return cands


def find_inline_targets(body: str, pages: List[Tuple[str, str]],
                        min_len: int = 3,
                        limit: int = 12) -> List[Dict[str, str]]:
    """在正文中找出可内联链接的概念位置。

    匹配口径：页面标题的归一化形式作为子串，出现在正文某段落中。
    为避免把长句误判为概念，只接受长度 ≥ min_len 的标题，
    且正文出现处前一个字符不是字母/汉字（词边界）。

    实现：先对正文归一化并建立「归一化子串 → 原文位置」索引，
    再对 KB 标题做前缀查找，避免对每个标题逐行扫描（实测 22s → <1s）。

    Returns:
        [{"stem":..., "title":..., "term":..., "pos":..., "line":...}, ...]
    """
    cands = _candidate_terms(pages)
    # 正文归一化 + 每行归一化前缀映射（只做一次）
    norm_index = _index_normalized(body)
    found: List[Dict[str, str]] = []
    used_terms: Set[str] = set()
    for stem, title, ntitle in cands:
        if len(ntitle) < min_len:
            continue
        if ntitle in used_terms:
            continue
        hit = _locate_fast(body, ntitle, norm_index)
        if hit is None:
            continue
        used_terms.add(ntitle)
        found.append({"stem": stem, "title": title, **hit})
        if len(found) >= limit:
            break
    found.sort(key=lambda h: h["pos"])
    return found


def _index_normalized(body: str) -> List[Tuple[str, int]]:
    """正文逐行归一化 → [(归一化行, 行起始偏移)]。"""
    out: List[Tuple[str, int]] = []
    pos = 0
    for line in body.splitlines(keepends=True):
        stripped = line.rstrip("\n")
        out.append((_norm(stripped), pos))
        pos += len(line)
    return out


def _locate_fast(body: str, ntitle: str,
                 norm_index: List[Tuple[str, int]]) -> Optional[Dict[str, int]]:
    """在预索引的正文里定位归一化标题首次出现处。"""
    for nline, line_start in norm_index:
        idx = nline.find(ntitle)
        if idx < 0:
            continue
        # 归一化索引 → 原文索引（逐行重算，仅命中行才付出代价）
        line_end = body.find("\n", line_start)
        line_end = line_end if line_end > 0 else len(body)
        raw = _map_back(body[line_start:line_end], idx)
        if raw is None:
            continue
        abs_pos = line_start + raw
        if abs_pos > 0:
            prev = body[abs_pos - 1]
            if re.match(r"[0-9A-Za-z一-鿿]", prev):
                continue
        if body[max(0, abs_pos - 2):abs_pos] == "[[":
            continue
        if "[[" in body[line_start:line_end]:
            continue
        # v8.0.164：结束位置按归一化索引映射回原文。旧实现由调用方按 len(title)
        # 切，而匹配是在归一化文本（去空格/标点）上做的——原文写法与页面标题
        # 长度不同时会吃字或留字，产出 [[X]]YY]] 这类坏链接（实测 8 个包 13 处）。
        raw_end = _map_back(body[line_start:line_end], idx + len(ntitle))
        abs_end = line_start + (raw_end if raw_end is not None else line_end - line_start)
        # 拉丁词尾边界：不把更长单词的一部分当成概念（RABBITT 里的 RABBIT）
        if ntitle[-1].isascii() and ntitle[-1].isalnum() and abs_end < len(body) \
                and re.match(r"[0-9A-Za-z]", body[abs_end]):
            continue
        return {"pos": abs_pos, "end": abs_end, "line": body.count("\n", 0, abs_pos) + 1}
    return None


def _map_back(line: str, n_idx: int) -> Optional[int]:
    """把归一化串的索引映射回原文索引（归一化会剔除部分字符）。"""
    cnt = 0
    for i, ch in enumerate(line):
        nc = _norm(ch)
        if not nc:
            continue
        if cnt >= n_idx:
            return i
        cnt += len(nc)
    return None


def resolve_existing_pages(wiki_root: Path) -> Dict[str, str]:
    """KB 实存页索引：归一化标题/文件名 → 真实页面标题。"""
    index: Dict[str, str] = {}
    for stem, title in _wiki_pages(wiki_root):
        index.setdefault(_norm(title), title)
        index.setdefault(_norm(Path(stem).name), title)
    return index


def strip_dead_links(text: str, wiki_root: Path) -> Tuple[str, List[str]]:
    """移除指向不存在 KB 页的 wikilink（保留链接文字，去掉链接语法）。

    v8 原生包与 v7 迁移包正文里存在 LLM 自造的 wikilink（如 [[贝里曲率]]、
    [[知识库页]]），指向 KB 中并不存在的页——这类链接是「假关联」，
    会让 G2 的关联计数虚高。

    Args:
        text: 正文文本
        wiki_root: KB wiki 根目录
    Returns:
        (清理后文本, 被移除的死链列表)
    """
    index = resolve_existing_pages(wiki_root)
    if not index:
        return text, []
    dead: List[str] = []

    def _sub(m: "re.Match[str]") -> str:
        label = m.group(1)
        if _norm(label) in index:
            return m.group(0)
        dead.append(label)
        return label

    return re.sub(r"\[\[([^\]\n]+)\]\]", _sub, text), dead


#: wikilink 的开 / 闭定界符
_LINK_OPEN, _LINK_CLOSE = "[[", "]]"


def fix_malformed_links(text: str) -> Tuple[str, int]:
    """删掉没有配对的孤立 `]]`（零 LLM）。

    LLM 引用课题标题 / 概念时会写坏括号，形如 `[[A]]谐波产生]]生：……]]`——第一个 `[[A]]` 是完整链接，
    后面两个 `]]` 是残片。孤立的闭括号会被 G2 判成「切坏的链接」（v8.0.164 实测 13 处，当时手工处理）。
    逐个扫描、按配对计数：遇到没有未闭合 `[[` 的 `]]` 就删。只删「多出来的闭括号」；没闭合的 `[[`
    原样保留（不猜它的边界）。Returns (修复后文本, 删掉的残片数)。
    """
    out: List[str] = []
    i, depth, fixed = 0, 0, 0
    n = len(text)
    while i < n:
        if text.startswith(_LINK_OPEN, i):
            depth += 1
            out.append(_LINK_OPEN)
            i += 2
        elif text.startswith(_LINK_CLOSE, i):
            if depth > 0:
                depth -= 1
                out.append(_LINK_CLOSE)
            else:
                fixed += 1                 # 孤立闭括号：残片，删
            i += 2
        else:
            out.append(text[i])
            i += 1
    return "".join(out), fixed


def fix_malformed_links_from_files(tdir: Path) -> List[str]:
    """清理课题正文产物里的孤立闭括号，返回被修复的文件列表。"""
    from .citations import body_files
    changed: List[str] = []
    for p in body_files(tdir):
        try:
            text = p.read_text(encoding="utf-8")
        except Exception:  # noqa: BLE001
            continue
        if _LINK_CLOSE not in text:
            continue
        clean, fixed = fix_malformed_links(text)
        if fixed and clean != text:
            p.write_text(clean, encoding="utf-8")
            changed.append(str(p.relative_to(tdir)) if p.is_relative_to(tdir) else str(p))
    return changed


def strip_dead_links_from_files(tdir: Path, project_root: Path) -> List[str]:
    """清理课题正文产物中的死链，返回被清理的文件列表。"""
    from .citations import body_files
    wiki_root = project_root.joinpath(*WIKI_DIRNAME)
    changed: List[str] = []
    for p in body_files(tdir):
        try:
            text = p.read_text(encoding="utf-8")
        except Exception:  # noqa: BLE001
            continue
        if "[[" not in text:
            continue
        clean, dead = strip_dead_links(text, wiki_root)
        if dead and clean != text:
            p.write_text(clean, encoding="utf-8")
            changed.append(str(p.relative_to(tdir)) if p.is_relative_to(tdir) else str(p))
    return changed


def inject_inline_links(tdir: Path, files: Optional[List[Path]] = None,
                        project_root: Optional[Path] = None,
                        min_len: int = 3, limit: int = 12) -> Dict[str, object]:
    """在课题正文产物中就地注入 KB wikilink（零 LLM，落盘）。

    Args:
        tdir: 课题目录
        files: 目标文件（默认 01_background/02_problem/03_scheme 下的正文）
        project_root: 项目根（默认相对 tdir 上溯两级）
        min_len: 标题归一化后最小长度
        limit: 单文件最多注入链接数
    Returns:
        {"changed": [...], "injected": N, "linked_pages": [...], "verified": [...]}
    """
    root = project_root or (tdir.parent.parent)
    wiki_root = root.joinpath(*WIKI_DIRNAME)
    pages = _wiki_pages(wiki_root)
    if not pages:
        return {"changed": [], "injected": 0, "linked_pages": [],
                "error": f"KB wiki 目录不存在或无实存页: {wiki_root}"}

    # 只保留实存页（再核实一次，杜绝死链）
    existing_stems = {stem for stem, _ in pages}
    pages = [(s, t) for s, t in pages if s in existing_stems
             and (wiki_root / f"{s}.md").exists()]

    if files is None:
        from .citations import body_files
        files = body_files(tdir)

    changed: List[str] = []
    injected = 0
    linked: List[str] = []
    for p in files:
        try:
            text = p.read_text(encoding="utf-8")
        except Exception:  # noqa: BLE001
            continue
        if "[[" in text:
            continue  # 已有链接的正文不再注入（避免重复/嵌套）
        targets = find_inline_targets(text, pages, min_len=min_len, limit=limit)
        if not targets:
            continue
        # 从后往前替换，避免偏移失效。结束位置取定位结果（见 _locate_fast），
        # 标签用实存页标题——其归一化形式与原文命中段相同，可被死链检查解析。
        out = text
        for t in sorted(targets, key=lambda x: -x["pos"]):
            pos, end, title = t["pos"], t["end"], t["title"]
            out = out[:pos] + f"[[{title}]]" + out[end:]
            injected += 1
            linked.append(t["stem"])
        p.write_text(out, encoding="utf-8")
        changed.append(str(p.relative_to(tdir)) if p.is_relative_to(tdir) else str(p))

    return {"changed": changed, "injected": injected,
            "linked_pages": sorted(set(linked)), "verified": True}

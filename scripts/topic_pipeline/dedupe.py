# -*- coding: utf-8 -*-
"""课题启动包管线（v8）——参考文献去重（v8.0.184，零 LLM）。

同一篇文献在文献库里有两个条目、正文两处都在引用，报告的参考文献表里就会出现两行。
2026-11-28 完善（v8.0.178）头几个旧课题后实测：新写的领域地图 / 方案引用新键，问题定位引用旧键，
为保护旧稿而合并回来的旧条目与新条目并存——5 个包里共 48 条这样的可见重复。

判定「同一篇」要两条同时成立：标识符字段（eprint / doi，清洗后）相同，**且**两条都写了标题、标题也相同。只凭
标识符相同不够——v7 批量回填的条目里，同一个 DOI 被安到两篇不同论文上的情况是有的（phonon-hhg 包：
SQ2024ref24 与 ref2_Hu2024 共用一个 DOI，却是两篇不同的论文）。标题不同的属于「标识符错了」，归文献核实那一步
处理；缺标题的不合并，等核实那一步补上官方标题后再合并。并入的条目若带着保留条目没有的标识符（如 arXiv 号），补进去。

只合并**被正文引用**的重复条目：保留信息最全的那个（字段数 → 键名不带 refN- 前缀 → 被引用得多 → 键更长），
正文引用标记里对其余键的引用改成保留键，再从文献库里移除它们（改写后仍被引用的——比如被显式索引表引用——
留着不动）。未被引用的重复条目不出现在报告里，不动。原稿留底到 _attempts/<时间戳>/（复制不删除）；
合并后 A4 若由过变不过，整份回滚。

用法示例：
    python3 scripts/topic_pipeline.py --refcheck <topic_id> --fix      # 核实并修正之后顺带去重
    cd scripts && python3 -m topic_pipeline.dedupe                     # 自检
"""
from __future__ import annotations

import os
import re
import shutil
from pathlib import Path
from typing import Any, Dict, List, Optional, Set, Tuple

from common import now_utc

from . import citations

_FIELDS = ("title", "author", "year", "journal", "volume", "pages", "doi", "eprint")


def _write_atomic(path: Path, text: str) -> None:
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(text, encoding="utf-8")
    os.replace(tmp, path)


def entry_idents(entry: str) -> Set[str]:
    """条目的标识符字段（清洗后）：'a:<arXiv 号去版本>' / 'd:<小写 DOI>'。"""
    from . import refcheck
    out: Set[str] = set()
    ax = refcheck.clean_ident(citations._entry_arxiv(entry))
    doi = refcheck.clean_ident(citations._entry_doi(entry))
    if ax:
        out.add("a:" + refcheck._base_id(ax))
    if doi:
        out.add("d:" + doi.lower())
    return out


def _completeness(entry: str) -> int:
    return sum(1 for f in _FIELDS if citations._entry_field(entry, f).strip())


def _same_title(a: str, b: str) -> bool:
    """两条都写了标题、且是同一个标题才算同一篇。缺标题的不合并——v7 批量回填的条目里标识符安错的情形是有的
    （phonon-hhg 包：SQ2024ref24 与 ref2_Hu2024 共用一个 DOI，却是两篇不同的论文），没有标题就无从分辨。
    缺标题的条目先由文献核实那一步补官方标题，下一次再来合并。"""
    from . import refcheck
    ta, tb = citations._entry_field(a, "title").strip(), citations._entry_field(b, "title").strip()
    if not ta or not tb:
        return False
    # 标题一模一样（归一后）直接算；否则按实义词比（很短的标题实义词不足两个，逐词比会判否）
    return refcheck.norm_title(ta) == refcheck.norm_title(tb) or refcheck.same_title_tokens(ta, tb)


def _absorb_idents(kept: str, dropped: str) -> str:
    """并入的条目带着保留条目没有的标识符（如 arXiv 号）时，补到保留条目里——信息不丢。"""
    head = re.compile(r"^(@\w+\s*\{\s*[^,\n]+,\s*\n)", re.M)
    extra = ""
    for field, line in (("eprint", "  eprint = {%s},\n  archivePrefix = {arXiv},\n"), ("doi", "  doi = {%s},\n")):
        val = citations._entry_field(dropped, field).strip()
        if val and not citations._entry_field(kept, field).strip():
            extra += line % val
    if not extra or not head.search(kept):
        return kept
    return head.sub(lambda m: m.group(1) + extra, kept, count=1)


def plan_dedupe(entries: List[Tuple[str, str]], cited: Set[str]) -> List[Dict[str, str]]:
    """给出合并计划 [{"keep": 保留键, "drop": 并入的键}]（纯函数）。

    只看被引用的条目：标识符相同且标题相同的归为一簇（并查集，传递合并），簇内保留一个，其余并入。
    """
    text = {k: e for k, e in entries if k in cited and k}
    keys = list(text)
    idents = {k: entry_idents(text[k]) for k in keys}
    parent = {k: k for k in keys}

    def find(x: str) -> str:
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for i, a in enumerate(keys):
        for b in keys[i + 1:]:
            if idents[a] & idents[b] and _same_title(text[a], text[b]):
                parent[find(a)] = find(b)
    clusters: Dict[str, List[str]] = {}
    for k in keys:
        clusters.setdefault(find(k), []).append(k)

    def rank(key: str) -> Tuple[int, int, int]:
        return (_completeness(text[key]),                            # 字段最全
                0 if re.match(r"^ref\d+-", key) else 1,               # 键名不带 refN- 前缀
                len(key))                                            # 键更长（信息更多）

    plan: List[Dict[str, str]] = []
    for group in clusters.values():
        if len(group) < 2:
            continue
        group.sort(key=rank, reverse=True)
        keep = group[0]
        plan.extend({"keep": keep, "drop": k} for k in group[1:])
    return plan


_DIRECT_KEY_RE = r"(?<![A-Za-z0-9_\-]){}(?![A-Za-z0-9_\-])"


def cited_keys(tdir: Path, page_equivalence: bool = True) -> Set[str]:
    """按 A4 的口径，正文实际引用到的 bib 键。

    page_equivalence=False 时不认「条目 source 指向的知识库页被正文 [[链接]] 引用」这一路：
    去重判断「并入的键改写后是否还有自己的引用」时用——保留键与它是同一篇文献、同一个知识库页，
    那条链接引用由保留键继承，不能算并入的键仍被引用。
    """
    bib = tdir / "04_references" / "references.bib"
    entries = citations._bib_entries(bib.read_text(encoding="utf-8"))
    keys = [k for k, _ in entries]
    body = citations.body_text(tdir, include_report=False)
    num_map = citations.build_number_map(tdir, keys)
    if page_equivalence:
        extra = citations.other_cited_keys(body, entries)
    else:
        extra = {k for k in keys if len(k) >= 6 and re.search(_DIRECT_KEY_RE.format(re.escape(k)), body)}
    res = citations.resolve_citations(body, keys, num_map, extra_cited=extra)
    uncited = set(res["uncited_bib"])
    return {k for k in keys if k not in uncited}


def _rewrite(text: str, item: Dict[str, str], tokens: Optional[List[str]] = None) -> str:
    """把对 drop 键的引用改成 keep 键。三类写法都认（键 / 记号须独占一个词位）：
    `[ref:键]`、`[ref:键;键2]`；按编号 / 标签引用的 `[3]`、`[ref:3]`、`[R1]`（记号当前解析到 drop 键时；
    表格行里的编号是编号表本身、不是引用，不动）；以及行内与「引用索引」表里直接写出的键名。"""
    drop = re.escape(item["drop"])
    # 词位边界只看 ASCII：`\w` 在 Python 3 里连汉字也算，键紧挨着汉字写（「见Sodemann2015ref3所示」）就替换不到
    text = re.sub(r"(\[ref:[^\]]*?)(?<![A-Za-z0-9_\-])" + drop + r"(?![A-Za-z0-9_\-])",
                  lambda m: m.group(1) + item["keep"], text)
    text = re.sub(r"(?<![A-Za-z0-9_\-])" + drop + r"(?![A-Za-z0-9_\-])", item["keep"], text)
    for tok in tokens or []:
        alt = r"\[(?:ref:)?" + re.escape(tok) + r"\]"
        text = "\n".join(
            line if line.lstrip().startswith("|") else re.sub(alt, "[" + "ref:" + item["keep"] + "]", line)
            for line in text.split("\n"))
    return text


def apply_dedupe(tdir: Path, plan: List[Dict[str, str]], stamp: Optional[str] = None) -> Dict[str, Any]:
    """按计划改写正文引用并移除并入的条目；原稿留底。Returns {merged: [{keep, drop}], files: [...]}。"""
    out: Dict[str, Any] = {"merged": [], "files": []}
    bib = tdir / "04_references" / "references.bib"
    if not plan or not bib.exists():
        return out
    text = bib.read_text(encoding="utf-8")
    entries = dict(citations._bib_entries(text))
    stamp = stamp or now_utc().replace("-", "").replace(":", "")
    root = tdir / "_attempts" / stamp
    backup = root / "04_references" / "references.bib"
    n = 2
    while backup.exists():                       # 同一秒内改两次：另存一份，不覆盖上一份留底
        backup = backup.with_name(f"references-{n}.bib")
        n += 1
    for item in plan:
        if item["drop"] not in entries or item["keep"] not in entries:
            return out                            # 计划与文献库对不上：什么都不动
    backup.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(bib, backup)
    # 哪些编号 / 标签记号当前解析到要并入的键（旧稿常按编号或 [R1] 这类标签引用旧条目）
    num_map = citations.build_number_map(tdir, list(entries))
    tokens = {it["drop"]: sorted(t for t, k in num_map.items() if k == it["drop"] and t != it["drop"]) for it in plan}
    for p in citations.body_files(tdir):
        try:
            src = p.read_text(encoding="utf-8")
        except OSError:
            continue
        new = src
        for item in plan:
            new = _rewrite(new, item, tokens.get(item["drop"]))
        if new != src:
            dst = root / p.relative_to(tdir)
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(p, dst)
            _write_atomic(p, new)
            out["files"].append(str(p.relative_to(tdir)))
    still = cited_keys(tdir, page_equivalence=False)   # 改写后仍被引用的（如被显式索引表引用）留着不动
    for item in plan:
        if item["drop"] in still:
            continue
        text = text.replace(entries[item["drop"]], "", 1)
        kept = _absorb_idents(entries[item["keep"]], entries[item["drop"]])
        if kept != entries[item["keep"]]:
            text = text.replace(entries[item["keep"]], kept, 1)
            entries[item["keep"]] = kept
        out["merged"].append(item)
    if out["merged"]:
        _write_atomic(bib, re.sub(r"\n{3,}", "\n\n", text))
    return out


def planned(topic_id: str) -> List[Dict[str, str]]:
    """一个课题的合并计划（只读；给调用方判断「有没有重复要合并」用）。课题不存在返回空列表。"""
    from . import state
    where = state.topic_dir(topic_id)
    if not where:
        return []
    bib = Path(where) / "04_references" / "references.bib"
    if not bib.exists():
        return []
    return plan_dedupe(citations._bib_entries(bib.read_text(encoding="utf-8")), cited_keys(Path(where)))


def _failing_codes(topic_id: str) -> set:
    """十三项里没过的判据编号（只读复判；算不出来返回空集——那时只守 A4）。"""
    from . import acceptance
    try:
        v = acceptance.check_topic(topic_id, dry_run=True).get("verdict") or {}
        return {str(r.get("code")) for r in v.get("results", []) if not r.get("passed")}
    except Exception:  # noqa: BLE001
        return set()


def dedupe_topic(tdir: Path, dry_run: bool = False, topic_id: Optional[str] = None) -> Dict[str, Any]:
    """对一个启动包做去重。Returns {plan, merged, files, rolled_back?}；有判据由过变不过则整份回滚。

    A4 的正文口径含报告，所以合并后要先重组装报告（给了 topic_id 就在这里做）再复检。
    v9.0.37：复检从「只看 A4」扩到**全部机械判据**。合并时保留更长的键名（信息更多），正文里的引用标记
    随之变长——2026-12-24 实况：solid-state-hhg-20261130 的方案主报告因此从上限内涨到 8030 字（G3 上限
    8000），修复提交写着「达标」，全库复判却不过。此前只守 A4，篇幅变了没人看。
    """
    from . import acceptance
    tdir = Path(tdir)
    bib = tdir / "04_references" / "references.bib"
    if not bib.exists():
        return {"plan": [], "merged": [], "files": []}
    plan = plan_dedupe(citations._bib_entries(bib.read_text(encoding="utf-8")), cited_keys(tdir))
    out: Dict[str, Any] = {"plan": plan, "merged": [], "files": []}
    if not plan or dry_run:
        return out
    before_files = {p: p.read_text(encoding="utf-8") for p in citations.body_files(tdir)}
    before_bib = bib.read_text(encoding="utf-8")
    full = bool(topic_id)
    codes_before = _failing_codes(topic_id) if full else set()
    a4_before = acceptance.check_a4(tdir, None)["passed"]
    res = apply_dedupe(tdir, plan)

    def reassemble() -> None:
        if topic_id:
            from . import assemble
            assemble.assemble_report(topic_id)

    reassemble()
    a4_broke = a4_before and not acceptance.check_a4(tdir, None)["passed"]
    broke = sorted((_failing_codes(topic_id) if full else set()) - codes_before)
    if a4_broke or broke:
        for p, src in before_files.items():
            _write_atomic(p, src)
        _write_atomic(bib, before_bib)
        reassemble()
        what = "A4" if a4_broke else "、".join(broke)
        out.update(merged=[], files=[],
                   rolled_back=f"合并后 {what} 由过变不过，已整份回滚（留底仍在 _attempts/）")
        return out
    out.update(merged=res["merged"], files=res["files"])
    return out


def _self_check() -> None:
    """自检：保留哪个键、没被引用的不动、标题不同不合并、引用标记改写（纯函数，不读写文件）。"""
    def e(key, title, doi, extra=""):
        return (key, f"@article{{{key},\n  title = {{{title}}}, author = {{A, B.}}, year = {{2020}}, doi = {{{doi}}}{extra}\n}}\n")
    entries = [e("ref1-Sodemann2015", "Quantum nonlinear Hall effect induced by Berry curvature dipole", "10.1103/PhysRevLett.115.216806"),
               e("Sodemann2015ref3", "Quantum nonlinear Hall effect induced by Berry curvature dipole", "10.1103/physrevlett.115.216806",
                 ",\n  eprint = {1508.00571}"),
               e("Hu2023", "Phonon-driven HHG in quartz", "10.1103/x.1"),
               e("Hu2024", "Phonon-driven HHG in silica", "10.1103/x.1"),
               e("Only2024", "A different paper", "10.1103/y.2")]
    everything = {k for k, _ in entries}
    assert plan_dedupe(entries, everything) == [{"keep": "Sodemann2015ref3", "drop": "ref1-Sodemann2015"}], plan_dedupe(entries, everything)
    assert plan_dedupe(entries, {"Hu2023", "Only2024"}) == [], "没被引用的重复不动"
    assert plan_dedupe(entries, {"Hu2023", "Hu2024"}) == [], "标识符相同、标题不同：是标识符错了，不合并"
    no_title = [e("A2020", "A paper", "10.1103/z.3"), ("B2020", "@article{B2020,\n  year = {2020}, doi = {10.1103/z.3}\n}\n")]
    assert plan_dedupe(no_title, {"A2020", "B2020"}) == [], "缺标题的不合并：无从分辨是不是标识符安错了"
    kept = _absorb_idents(no_title[0][1], "@article{X,\n  eprint = {2001.12345}\n}\n")
    assert "eprint = {2001.12345}" in kept and "archivePrefix = {arXiv}" in kept, kept
    item = {"keep": "Sodemann2015ref3", "drop": "ref1-Sodemann2015"}
    rewrote = [_rewrite("见 [ref:ref1-Sodemann2015]。", item), _rewrite("[ref:ref1-Sodemann2015; Sur2026]", item),
               _rewrite("[ref:Xref1-Sodemann2015]", item)]
    assert rewrote == ["见 [ref:Sodemann2015ref3]。", "[ref:Sodemann2015ref3; Sur2026]", "[ref:Xref1-Sodemann2015]"], rewrote
    table = "| [R1] | 文献 | ref1-Sodemann2015 |\n正文 [R1]、[3] 与 [ref:3]；表格外。\n| 3 | 编号表的一行 |"
    out = _rewrite(table, item, ["R1", "3"])
    assert out == ("| [R1] | 文献 | Sodemann2015ref3 |\n正文 [ref:Sodemann2015ref3]、[ref:Sodemann2015ref3] 与 [ref:Sodemann2015ref3]；表格外。\n"
                   "| 3 | 编号表的一行 |"), out
    print("✓ topic_pipeline.dedupe 自检通过")


if __name__ == "__main__":
    _self_check()

# -*- coding: utf-8 -*-
"""课题启动包管线（v8）——课题间关联（v8.0.164，零 LLM）。

v8 需求：不同课题报告可形成关联。此前只有注册/深研会话手工写 related 字段，
18 个就绪包里 16 个的 related 为空、报告正文不提任何其它课题。

关联口径（确定性、可解释）：两个课题**共享参考文献 ≥2 篇，或共享知识库页 ≥5 个**。
- 参考文献：按 bib 条目的 DOI / arXiv 号 / 归一化标题去重后取交集（不靠 citekey）；
- 知识库页：正文内联 [[wikilink]] 的目标集合交集（口径同 A4/G2 的「正文」）。
阈值按 18 个就绪包实测校准：15 个包有 1–10 个邻居，最强几对在物理上成立
（如固体 HHG 机制分解 ↔ 拓扑材料 HHG 探测，共享 9 篇文献）；3 个包确实孤立。

落点：
- _topics.json：related = 人工声明（保留）+ 自动关联；related_auto 记录依据；
- topic-report.md：受管区块「关联课题」（<!-- related:auto:start/end --> 之间），
  重组装后由 attach 重新写入，受 G1 篇幅上限约束。

用法示例：
    from topic_pipeline import related
    related.attach("general-xxx-20261125")       # 单课题：写 related + 报告区块
    python3 scripts/topic_pipeline.py --relate    # 全库：刷新关联并更新报告
"""
from __future__ import annotations

import re
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Set, Tuple

from . import citations, state
from .constants import G1_REPORT_MAX_CHARS

MIN_SHARED_REFS = 2      # 共享参考文献篇数阈值
MIN_SHARED_KB = 5        # 共享知识库页个数阈值
TOP_K = 6                # 每个课题最多列出的自动关联数
MAX_SECTION_CHARS = 900  # 报告「关联课题」区块的篇幅预算（非空白字符）

_SECTION_START = "<!-- related:auto:start -->"
_SECTION_END = "<!-- related:auto:end -->"
_REF_HEAD = re.compile(r"^##\s*[^\n]*参考文献[^\n]*\s*$", re.M)
_KB_LINK = re.compile(r"\[\[([^\]|#]+)")


def signals(tdir: Path) -> Tuple[Set[str], Set[str]]:
    """课题的两个关联信号：(正文链接的知识库页, 参考文献标识集合)。"""
    try:
        body = citations.body_text(tdir, include_report=False)
    except Exception:  # noqa: BLE001
        body = ""
    kb = {m.strip().lower() for m in _KB_LINK.findall(body)}
    refs: Set[str] = set()
    bib = tdir / "04_references" / "references.bib"
    if bib.exists():
        for _key, entry in citations._bib_entries(bib.read_text(encoding="utf-8")):
            ident = citations._entry_doi(entry) or citations._entry_arxiv(entry) \
                or citations._norm_title(citations._entry_field(entry, "title"))
            if ident:
                refs.add(ident)
    return kb, refs


def collect(data: Optional[Dict[str, Any]] = None,
            skip: Iterable[str] = ("questions",)) -> Dict[str, Tuple[Set[str], Set[str]]]:
    """全库信号（跳过 questions 阶段与目录缺失的课题）。"""
    data = data if data is not None else state.load_state()
    out: Dict[str, Tuple[Set[str], Set[str]]] = {}
    for tid, rec in (data.get("topics") or {}).items():
        if not isinstance(rec, dict) or rec.get("stage") in tuple(skip):
            continue
        p = state.topic_dir(tid)
        if p is not None:
            out[tid] = signals(Path(p))
    return out


def neighbors(topic_id: str, pool: Dict[str, Tuple[Set[str], Set[str]]],
              titles: Optional[Dict[str, str]] = None, top_k: int = TOP_K) -> List[Dict[str, Any]]:
    """纯函数：按共享信号给出 topic_id 的关联课题（分数降序，至多 top_k 个）。"""
    if topic_id not in pool:
        return []
    kb_a, ref_a = pool[topic_id]
    out: List[Dict[str, Any]] = []
    for tid, (kb_b, ref_b) in pool.items():
        if tid == topic_id:
            continue
        n_ref, n_kb = len(ref_a & ref_b), len(kb_a & kb_b)
        if n_ref >= MIN_SHARED_REFS or n_kb >= MIN_SHARED_KB:
            out.append({"id": tid, "refs": n_ref, "kb": n_kb, "score": 2 * n_ref + n_kb})
    out.sort(key=lambda x: (-x["score"], x["id"]))
    out = out[:top_k]
    titles = titles or {}
    for x in out:
        x["title"] = titles.get(x["id"], x["id"])
    return out


def _same(a: List[Dict[str, Any]], b: List[Dict[str, Any]]) -> bool:
    return [(x["id"], x["refs"], x["kb"]) for x in a] == [(x["id"], x["refs"], x["kb"]) for x in b]


def link(topic_ids: Optional[List[str]] = None, apply: bool = True) -> Dict[str, List[Dict[str, Any]]]:
    """计算（并可落盘）课题间关联：related = 人工声明（保留）+ 自动关联。

    Args:
        topic_ids: 待刷新的课题；None 表示全库
        apply: False 只计算不写状态
    Returns:
        {topic_id: [自动关联,...]}（apply=False 或无变化时同样返回计算结果）
    """
    with state.state_lock():
        data = state.load_state()
        topics = data.get("topics") or {}
        pool = collect(data)
        titles = {t: (r.get("title") or t) for t, r in topics.items() if isinstance(r, dict)}
        tids = [t for t in (topic_ids or sorted(pool)) if t in topics and t in pool]
        result: Dict[str, List[Dict[str, Any]]] = {t: neighbors(t, pool, titles) for t in tids}
        if not apply:
            return result
        dirty = False
        for tid, links in result.items():
            rec = topics[tid]
            prev_auto_rec = rec.get("related_auto") or {}
            prev_auto = prev_auto_rec.get("links") or {}
            prev_manual = [m for m in (prev_auto_rec.get("manual") or []) if m in topics and m != tid]
            auto_ids = [x["id"] for x in links]
            # 人工声明 = 既往登记的人工声明 + 现 related 里不属于上一轮自动关联的条目
            # （来源单独记录：人工声明过的课题即使日后不再满足自动阈值也不丢）
            manual = prev_manual + [r for r in (rec.get("related") or [])
                                    if r != tid and r in topics and r not in prev_auto and r not in prev_manual]
            merged = manual + [a for a in auto_ids if a not in manual]
            auto = {x["id"]: {"refs": x["refs"], "kb": x["kb"]} for x in links}
            # 已跑过且结果未变 → 不写。首次必须落盘（哪怕零邻居）：
            # 「跑过、确认无邻居」与「从没跑过」要能区分。
            if "related_auto" in rec and merged == (rec.get("related") or []) \
                    and auto == prev_auto and manual == prev_manual:
                continue
            state.upsert_topic(data, tid, {
                "related": merged,
                "related_auto": {"at": state._now(), "threshold": {"refs": MIN_SHARED_REFS, "kb": MIN_SHARED_KB},
                                 "manual": manual, "links": auto},
            })
            dirty = True
        if dirty:
            state.save_state(data)
    return result


def _compact_len(text: str) -> int:
    return len(re.sub(r"\s", "", text))


def render(topic_id: str, links: List[Dict[str, Any]], titles: Optional[Dict[str, str]] = None,
           manual: Optional[List[str]] = None) -> str:
    """渲染报告的「关联课题」受管区块。"""
    lines = ["## 六、关联课题", "",
             f"自动关联口径：与本课题共享参考文献 ≥{MIN_SHARED_REFS} 篇，或共享知识库页 ≥{MIN_SHARED_KB} 个。", ""]
    titles = titles or {}
    for x in links:
        lines.append(f"- **{x['title']}**（`{x['id']}`）：共享文献 {x['refs']} 篇、共享知识库页 {x['kb']} 个")
    for m in manual or []:
        if m not in {x["id"] for x in links}:
            lines.append(f"- **{titles.get(m, m)}**（`{m}`）：人工声明关联（未达自动阈值）")
    if len(lines) == 4:
        lines.append("（无达到阈值的关联课题：本课题与库内其它课题暂无足够的共享文献或知识库页）")
    return "\n".join([_SECTION_START, *lines, _SECTION_END]) + "\n"


def upsert_report(tdir: Path, topic_id: str, block: str) -> bool:
    """把受管区块写入/替换进 topic-report.md（幂等；超 G1 上限则放弃并返回 False）。"""
    path = tdir / "topic-report.md"
    if not path.exists():
        return False
    text = path.read_text(encoding="utf-8")
    if _SECTION_START in text and _SECTION_END in text:
        head, rest = text.split(_SECTION_START, 1)
        _, tail = rest.split(_SECTION_END, 1)
        new = head.rstrip("\n") + "\n\n" + block + tail.lstrip("\n")
    else:
        m = _REF_HEAD.search(text)
        cut = m.start() if m else len(text)
        new = text[:cut].rstrip("\n") + "\n\n" + block + "\n" + text[cut:]
    if _compact_len(new) > G1_REPORT_MAX_CHARS:
        # 先去掉空行与口径说明行再试；仍超限则不动报告（G1 优先）
        slim = "\n".join(l for l in new.splitlines() if l.strip() and not l.startswith("自动关联口径")) + "\n"
        if _compact_len(slim) > G1_REPORT_MAX_CHARS:
            return False
        new = slim
    if new != text:
        path.write_text(new, encoding="utf-8")
    return True


def attach(topic_id: str, tdir: Optional[Path] = None) -> Dict[str, Any]:
    """单课题落点：刷新关联（写状态）+ 更新报告区块。组装（B4）与 --relate 调用。"""
    links = link([topic_id], apply=True).get(topic_id, [])
    tdir = Path(tdir) if tdir is not None else state.topic_dir(topic_id)
    if tdir is None or not (tdir / "topic-report.md").exists():
        return {"links": links, "report_updated": False}
    data = state.load_state()
    topics = data.get("topics") or {}
    titles = {t: (r.get("title") or t) for t, r in topics.items() if isinstance(r, dict)}
    auto_ids = {x["id"] for x in links}
    manual = [r for r in ((topics.get(topic_id) or {}).get("related") or []) if r not in auto_ids]
    ok = upsert_report(Path(tdir), topic_id, render(topic_id, links, titles, manual))
    return {"links": links, "report_updated": ok}


def relate_all(apply: bool = True) -> Dict[str, Any]:
    """全库刷新：所有课题双向重算关联；关联集合有变化的课题更新报告区块。

    Returns:
        {changed: [topic_id,...], isolated: [无邻居的 topic_id,...], report_skipped: [...]}
    """
    # 注意：不在此处持状态锁——link() 内部自行取锁，同进程嵌套 flock 会自死锁。
    data = state.load_state()
    topics = data.get("topics") or {}
    pool = collect(data)
    before = {t: set(((r.get("related_auto") or {}).get("links") or {}).keys())
              for t, r in topics.items() if isinstance(r, dict)}
    links = link(sorted(pool), apply=apply)
    changed = [t for t, xs in links.items() if {x["id"] for x in xs} != before.get(t, set())]
    skipped: List[str] = []
    if apply:
        for tid in changed:
            p = state.topic_dir(tid)
            if p is None or not (Path(p) / "topic-report.md").exists():
                continue
            if not attach(tid, Path(p))["report_updated"]:
                skipped.append(tid)
    return {"changed": sorted(changed), "isolated": sorted(t for t, xs in links.items() if not xs),
            "report_skipped": skipped, "total": len(links)}

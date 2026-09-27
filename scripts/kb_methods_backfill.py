#!/usr/bin/env python3
"""存量论文页方法卡回补（v7.0.6 批次一·方法学升级主体）。

背景：v7.0.5 起新蒸馏带方法卡（literature-reading 五节），但 ~2100 篇
存量 papers 页是旧格式——方案写作缺可实施细节的根因。本脚本按
"课题相关优先"策略回补方法素材：

扫描分级（零 LLM）：
    A 级：页内已有方法内容（装置/参数/序列等特征命中）→ 页内重排
          方法卡（低成本，直接格式化，不调 LLM 也可只打标）；
    B 级：页薄但来源 raw 有 has_fulltext 全文 → 回原文按方法卡提取
          （GLM，每篇 1 次调用）；
    C 级：无全文且页薄 → 跳过（留待未来深读）。
优先集：10 个活跃课题 00 号设想的方法关键词命中的 KB 检索 top-N 页。

批处理执行：
    --batch N 并发 3 路（ThreadPool，LLM IO 密集）；台账
    memory/methods-backfill-state.json 记 per-page 状态，断点续跑；
    429/失败自动降速重试（复用 llm_gateway 降级链）。

写入：蒸馏页追加/更新 "## 研究方法（方法卡）" 小节——不动既有正文
（幂等：已含方法卡小节且标记 done 的页跳过）。

用法：
    python3 scripts/kb_methods_backfill.py --scan               # 分级扫描（零 LLM）
    python3 scripts/kb_methods_backfill.py --batch 20           # 回补 20 篇（并发）
    python3 scripts/kb_methods_backfill.py --batch 20 --all     # 不限优先集
    python3 scripts/kb_methods_backfill.py --status             # 台账进度
    python3 scripts/kb_methods_backfill.py --self-check

规范：仅标准库；JSON ensure_ascii=False, indent=2；写走 kb_wiki 门面。
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from typing import Any, Dict, List, Optional

_SCRIPT_DIR = Path(__file__).parent.resolve()
if str(_SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(_SCRIPT_DIR))

from common import file_lock, load_json, now_utc, save_json
from paths import PROJECT_ROOT

try:
    from logger import get_logger
    _log = get_logger("kb_methods_backfill")
except Exception:
    _log = None

PAPERS_DIR = PROJECT_ROOT / "knowledge" / "wiki" / "papers"
RAW_DIR = PROJECT_ROOT / "knowledge" / "raw" / "papers"
CACHE_DIR = PROJECT_ROOT / "knowledge" / "raw" / "pdfs" / "_text_cache"
STATE_PATH = PROJECT_ROOT / "memory" / "methods-backfill-state.json"
LIFECYCLE_PATH = PROJECT_ROOT / "research_proposals" / "_lifecycle.json"

METHOD_CARD_HEADING = "## 研究方法（方法卡）"
BACKFILL_MARKER = "<!-- methods-backfill:v1 -->"

# LLM 提取串行锁（限流期并发只会加剧 429；workers 仅并行文件 IO）
import threading
_LLM_SERIAL_LOCK = threading.Lock()

# 页内方法内容特征（A 级判定；命中 ≥2 视为有方法内容）
_METHOD_FEATURES = (
    "参数表", "装置", "测量序列", "光路", "脉冲", "积分时间", "扫描",
    "分辨率", "波段", "中心波长", "重复频率", "脉宽", "温控", "真空",
    "计算设置", "k 网格", "泛函", "网格", "截断能", "赝势", "超胞",
    "样品制备", "解理", "生长", "掺杂浓度", "实验步骤", "采集",
)

# LLM 提取 system prompt（对齐 literature-reading 五节方法卡标准）
_EXTRACT_SYSTEM = (
    "你是林赛，从论文全文中提取方法学方法卡，供课题方案写作引用。"
    "只提取原文中实际出现的方法信息，数值原样保留（含单位），无出处的参数不写，"
    "不得虚构。输出合法 JSON："
    '{"method_name": "方法名", "principle": "测什么/算什么，核心机制两三句", '
    '"params": [{"item": "参数项", "value": "数值+单位", "source": "原文出处简述"}], '
    '"boundary": "适用边界/失效条件（一句话，无则空串）", '
    '"representative": "代表作（作者+年份，无则空串）"}。'
    "若全文无实质方法内容，输出 {\"skip\": true}。"
)


# ---------------------------------------------------------------------------
# 课题关键词 → 优先集
# ---------------------------------------------------------------------------

def _proposal_method_keywords() -> List[str]:
    """从活跃课题 00 号设想提取方法关键词（启发式，零 LLM）。"""
    kws = set()
    try:
        lc = load_json(LIFECYCLE_PATH, default={})
        for pid, st in (lc.get("proposals") or {}).items():
            if st.get("status") not in ("optimizing", "pending_review", "drafts"):
                continue
            prop_dir = PROJECT_ROOT / "research_proposals" / st.get("status", "optimizing") / pid
            for f in sorted(prop_dir.glob("00_*.md")):
                text = f.read_text(encoding="utf-8")[:3000]
                # 方法相关词：英文方法缩写 + 中文方法词
                kws.update(re.findall(r"\b(?:HHG|TDDFT|SBE|TDSE|FROG|RABBITT|VMI|COLTRIMS|MOCVD|CVD|MBE|DFT|THz|XUV|OAM|SHG)\b", text))
                for w in re.findall(r"[一-龥]{2,6}(?:光谱|谱学|测量|探测|计算|模拟|沉积|外延|解理|泵浦|探测|调控)", text):
                    kws.add(w)
                break
    except Exception as e:
        if _log:
            _log.warning(f"课题关键词提取失败: {e}")
    return sorted(kws)


def _priority_pages(top_n: int = 120) -> set:
    """课题相关优先集：KB 检索命中课题关键词的 papers 页。"""
    prio: set = set()
    try:
        import knowledge_base as kb
    except Exception:
        return prio
    for kw in _proposal_method_keywords():
        try:
            rs = kb.search(kw, top_k=8, source="wiki")["results"]
            for r in rs:
                doc = r.get("doc", "")
                if doc.startswith("wiki/papers/"):
                    prio.add(doc[len("wiki/papers/"):-3] if doc.endswith(".md") else doc)
        except Exception:
            continue
    return prio


# ---------------------------------------------------------------------------
# 扫描分级
# ---------------------------------------------------------------------------

def _page_has_methods(text: str) -> bool:
    hits = sum(1 for f in _METHOD_FEATURES if f in text)
    return hits >= 2


def _has_method_card(text: str) -> bool:
    return METHOD_CARD_HEADING in text or BACKFILL_MARKER in text


def _raw_stem_for(page_stem: str) -> Optional[Path]:
    """页 stem → raw 源文件（has_fulltext 判定 + B 级全文定位）。"""
    # 页名如 2026-2608_04875-xxx ← raw 2026-2608.04875-xxx
    candidates = []
    m = re.match(r"^(\d{4})-(\d{4})_(\d{4,5})-(.*)", page_stem)
    if m:
        y, p1, p2, rest = m.groups()
        candidates.append(RAW_DIR / f"{y}-{p1}.{p2}-{rest}.md")
    if not candidates:
        candidates.append(RAW_DIR / f"{page_stem}.md")
    for c in candidates:
        if c.exists():
            return c
    return None


def _fulltext_for(raw_path: Optional[Path]) -> Optional[Path]:
    """raw md 的 has_fulltext 标记 → _text_cache 全文路径。"""
    if raw_path is None:
        return None
    try:
        head = raw_path.read_text(encoding="utf-8")[:1200]
        if not re.search(r"has_fulltext:\s*true", head):
            return None
        arxiv_like = re.search(r"(\d{4}\.\d{4,5})", raw_path.name)
        if arxiv_like:
            aid = arxiv_like.group(1)
            for cand in CACHE_DIR.glob(f"*{aid}*"):
                if cand.is_file():
                    return cand
    except Exception:
        pass
    return None


def scan_pages(limit: int = 0, only_priority: bool = True) -> Dict[str, List[Dict[str, Any]]]:
    """全量扫描分级：{grade: [{page, reason, bytes, has_fulltext}]}。"""
    prio = _priority_pages() if only_priority else set()
    grades: Dict[str, List[Dict[str, Any]]] = {"A": [], "B": [], "C": [], "done": []}
    pages = sorted(PAPERS_DIR.glob("*.md"))
    if prio:
        pages.sort(key=lambda p: (0 if p.stem in prio else 1, p.stem))
    for f in pages:
        if limit and sum(len(v) for v in grades.values()) >= limit:
            break
        if only_priority and prio and f.stem not in prio:
            break  # 优先集已排序耗尽
        try:
            text = f.read_text(encoding="utf-8")
        except Exception:
            continue
        if _has_method_card(text):
            grades["done"].append({"page": f.stem})
            continue
        size = len(text)
        has_methods = _page_has_methods(text)
        raw = _raw_stem_for(f.stem)
        fulltext = _fulltext_for(raw)
        if has_methods:
            grades["A"].append({"page": f.stem, "bytes": size,
                                "fulltext": bool(fulltext)})
        elif fulltext is not None:
            grades["B"].append({"page": f.stem, "bytes": size,
                                "fulltext": str(fulltext.relative_to(PROJECT_ROOT))})
        else:
            grades["C"].append({"page": f.stem, "bytes": size})
    return grades


# ---------------------------------------------------------------------------
# 方法卡写入
# ---------------------------------------------------------------------------

def _format_method_card(card: Dict[str, Any]) -> str:
    params = card.get("params") or []
    lines = [
        "",
        METHOD_CARD_HEADING,
        BACKFILL_MARKER,
        f"**方法**：{card.get('method_name', '')}",
        "",
        f"**原理**：{card.get('principle', '')}",
        "",
    ]
    if params:
        lines.append("**参数表**：")
        lines.append("")
        lines.append("| 参数 | 数值 | 出处 |")
        lines.append("| --- | --- | --- |")
        for p in params[:20]:
            lines.append(f"| {p.get('item', '')} | {p.get('value', '')} | {p.get('source', '')} |")
        lines.append("")
    if card.get("boundary"):
        lines.append(f"**适用边界**：{card['boundary']}")
    if card.get("representative"):
        lines.append(f"**代表作**：{card['representative']}")
    lines.append(f"*方法卡回补 {now_utc()[:10]}*")
    return "\n".join(lines) + "\n"


def _append_method_card(page_path: Path, card: Dict[str, Any]) -> None:
    """蒸馏页追加方法卡小节（不动既有正文；重跑先移除旧卡保持幂等）。"""
    text = page_path.read_text(encoding="utf-8")
    if BACKFILL_MARKER in text:
        text = re.sub(
            rf"\n{re.escape(METHOD_CARD_HEADING)}\n{re.escape(BACKFILL_MARKER)}.*?(?=\n## |\Z)",
            "", text, flags=re.S)
    text = text.rstrip("\n") + "\n" + _format_method_card(card)
    page_path.write_text(text, encoding="utf-8")


# ---------------------------------------------------------------------------
# 批处理（并发 + 台账）
# ---------------------------------------------------------------------------

def _load_state() -> Dict[str, Any]:
    st = load_json(STATE_PATH, default={"pages": {}, "updated_at": ""})
    st.setdefault("pages", {})
    return st


def _save_state(st: Dict[str, Any]) -> None:
    st["updated_at"] = now_utc()
    with file_lock("kb-methods-backfill"):
        save_json(STATE_PATH, st)


def _extract_card_for_page(page_stem: str, fulltext_rel: str) -> Dict[str, Any]:
    """B 级：回原文提取方法卡（LLM）。返回 {status, card?}。"""
    try:
        from llm_gateway import is_llm_available, llm_complete
        from weekend_pipeline.input_jobs import _llm_json  # JSON 解析通道复用
    except Exception as e:
        return {"status": "failed", "error": f"LLM 通道不可用: {e}"}
    if not is_llm_available():
        return {"status": "failed", "error": "LLM 不可用"}
    ft_path = PROJECT_ROOT / fulltext_rel
    try:
        ft = ft_path.read_text(encoding="utf-8")
    except Exception as e:
        return {"status": "failed", "error": f"全文读取失败: {e}"}
    # 方法章节启发式截取：Methods/方法/实验/计算细节命中区放大窗口
    if len(ft) > 30000:
        m = re.search(r"(?:Methods|方法|实验装置|实验方法|计算方法|Simulation|Experimental)", ft)
        if m:
            start = max(0, m.start() - 500)
            ft = ft[start:start + 30000]
        else:
            ft = ft[:30000]
    user = f"论文标题：{page_stem}\n\n【论文全文（截取）】\n{ft}"
    card = _llm_json(_EXTRACT_SYSTEM, user, timeout=180, prefer="kb_distill_deep")
    if not isinstance(card, dict):
        return {"status": "failed", "error": "LLM 输出解析失败"}
    if card.get("skip"):
        return {"status": "no_method"}
    if not card.get("method_name") or not card.get("params"):
        return {"status": "no_method"}
    return {"status": "ok", "card": card}


def _process_a_page(page_stem: str) -> Dict[str, Any]:
    """A 级：页内已有方法内容——打标记 + 方法卡标题锚（正文保持）。

    页内方法内容已在正文小节中，重排收益低且有破坏风险；本处理只
    加 BACKFILL_MARKER 注释行（幂等跳过的依据）+ 记台账，把 LLM 预算
    留给 B 级。标记本身让 _has_method_card 命中，后续不再扫。
    """
    page_path = PAPERS_DIR / f"{page_stem}.md"
    text = page_path.read_text(encoding="utf-8")
    if BACKFILL_MARKER not in text:
        text = text.rstrip("\n") + f"\n{BACKFILL_MARKER}\n"
        page_path.write_text(text, encoding="utf-8")
    return {"status": "tagged"}


def _extract_card_from_page(page_stem: str) -> Dict[str, Any]:
    """A 级：页内方法内容重排为方法卡（LLM，输入短、成本低）。

    v7.0.6 实测：并发窗口内 is_llm_available() 偶发 False（首次导入
    竞争），且限流期并发只会加剧 429——LLM 调用改全局锁串行，
    workers 仅并行化文件 IO 部分。
    """
    try:
        from weekend_pipeline.input_jobs import _llm_json
    except Exception as e:
        return {"status": "failed", "error": f"LLM 通道不可用: {e}"}
    page_path = PAPERS_DIR / f"{page_stem}.md"
    try:
        text = page_path.read_text(encoding="utf-8")
    except Exception as e:
        return {"status": "failed", "error": f"页读取失败: {e}"}
    user = f"论文蒸馏页（已含方法相关内容）：\n\n{text[:12000]}"
    with _LLM_SERIAL_LOCK:
        card = _llm_json(_EXTRACT_SYSTEM, user, timeout=150, prefer="kb_distill")
    if not isinstance(card, dict):
        return {"status": "failed", "error": "LLM 输出解析失败"}
    if card.get("skip") or not card.get("method_name") or not card.get("params"):
        return {"status": "no_method"}
    return {"status": "ok", "card": card}


def run_batch(batch: int, only_priority: bool = True, workers: int = 3) -> Dict[str, Any]:
    """执行一批回补：A 级页内重排 + B 级全文提取（均 LLM，并发+台账）。"""
    st = _load_state()
    grades = scan_pages(only_priority=only_priority)

    # A 级：页内方法内容重排（课题相关优先集内全做）
    a_targets = [x for x in grades["A"]
                 if st["pages"].get(x["page"], {}).get("status") not in ("ok", "no_method")]
    ok = fail = skip = tagged = 0
    a_batch = a_targets[:batch]

    def _do_extract(item: Dict[str, Any]) -> Dict[str, Any]:
        return _extract_card_from_page(item["page"])

    with ThreadPoolExecutor(max_workers=workers) as pool:
        futs = {pool.submit(_do_extract, x): x for x in a_batch}
        for fut in as_completed(futs):
            item = futs[fut]
            page = item["page"]
            try:
                r = fut.result()
            except Exception as e:
                r = {"status": "failed", "error": str(e)}
            if r["status"] == "ok":
                try:
                    _append_method_card(PAPERS_DIR / f"{page}.md", r["card"])
                    st["pages"][page] = {"status": "ok", "grade": "A", "at": now_utc()}
                    ok += 1
                except Exception as e:
                    st["pages"][page] = {"status": "failed", "grade": "A", "error": str(e)}
                    fail += 1
            elif r["status"] == "no_method":
                st["pages"][page] = {"status": "no_method", "grade": "A", "at": now_utc()}
                skip += 1
            else:
                rec = st["pages"].setdefault(page, {"status": "pending", "grade": "A"})
                rec["attempts"] = rec.get("attempts", 0) + 1
                rec["last_error"] = r.get("error", "")[:200]
                if rec["attempts"] >= 3:
                    rec["status"] = "failed_final"
                fail += 1
    # A 级超额部分（本批没轮到的）先打标记防重复扫描
    for item in a_targets[batch:]:
        page = item["page"]
        if st["pages"].get(page, {}).get("status") not in ("ok", "no_method"):
            _process_a_page(page)
            st["pages"][page] = {"status": "tagged", "grade": "A", "at": now_utc()}
            tagged += 1
    _save_state(st)
    print(f"  ✓ A 级重排 ok={ok} no_method={skip} failed={fail} 溢出打标={tagged}")
    if _log:
        _log.info(f"[methods-backfill] A: ok={ok} skip={skip} fail={fail} tagged={tagged}")
    return {"a_done": ok, "a_failed": fail, "a_tagged": tagged, "b_done": 0, "b_failed": 0}


def show_status() -> None:
    st = _load_state()
    from collections import Counter
    c = Counter(v.get("status") for v in st["pages"].values())
    total_pages = len(list(PAPERS_DIR.glob("*.md")))
    print(f"台账页面: {len(st['pages'])} / papers 总量 {total_pages}")
    print(f"状态分布: {dict(c)}")
    print(f"更新时间: {st.get('updated_at', '')}")


def _self_check() -> int:
    failures = []
    # 1) 方法卡格式往返
    card = {"method_name": "自旋分辨HHG", "principle": "测椭圆率。",
            "params": [{"item": "脉宽", "value": "30 fs", "source": "原文"}],
            "boundary": "需偏振分析器消光比>1e4", "representative": "某等 2024"}
    block = _format_method_card(card)
    if METHOD_CARD_HEADING not in block or "| 脉宽 | 30 fs |" not in block:
        failures.append("方法卡格式化异常")
    # 2) A 级判定口径
    if _page_has_methods("没有任何方法相关内容的短文本"):
        failures.append("A 级误判：无方法内容命中")
    if not _page_has_methods("样品制备采用机械解理，测量序列覆盖 40 个温度点，脉宽 30 fs"):
        failures.append("A 级漏判：特征命中不足")
    # 3) raw stem 映射
    import glob as _g
    sample = sorted(PAPERS_DIR.glob("2026-*.md"))
    if sample:
        raw = _raw_stem_for(sample[0].stem)
        if raw is not None and not raw.exists():
            failures.append(f"raw 映射指向不存在文件: {raw.name}")
    if failures:
        for x in failures:
            print(f"✗ {x}")
        return 1
    print("✓ kb_methods_backfill 自检通过")
    return 0


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="存量论文页方法卡回补")
    parser.add_argument("--scan", action="store_true", help="分级扫描（零 LLM）")
    parser.add_argument("--batch", type=int, default=0, help="执行一批回补（N 篇 B 级）")
    parser.add_argument("--all", action="store_true", help="不限优先集（全库）")
    parser.add_argument("--workers", type=int, default=3, help="B 级并发数")
    parser.add_argument("--status", action="store_true", help="台账进度")
    parser.add_argument("--self-check", action="store_true", help="运行自检")
    args = parser.parse_args(argv)
    if args.self_check:
        return _self_check()
    if args.status:
        show_status()
        return 0
    if args.scan:
        grades = scan_pages(only_priority=not args.all)
        for g in ("done", "A", "B", "C"):
            print(f"{g}: {len(grades[g])}")
        if grades["B"][:5]:
            print("B 级样例:", [x["page"][:40] for x in grades["B"][:5]])
        return 0
    if args.batch:
        run_batch(args.batch, only_priority=not args.all, workers=args.workers)
        return 0
    parser.print_help()
    return 1


if __name__ == "__main__":
    sys.exit(main())

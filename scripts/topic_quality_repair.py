#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""topic_quality_repair — v8 启动包 A4/G2 缺口自动修复（零 LLM）。

背景（v8.0.159）：A4（引用双向硬门）与 G2（正文 wikilink）加严后，v7 迁移
启动包普遍不过检。本脚本提供确定性修复链：引用归一 → 附录剥离 → 正文内联
KB 链接 → 重组装 → 复检，全程零 LLM，不新增任何事实性内容。

红线：
  - 只链 knowledge/wiki/ 下实存页，逐条核实存在性，绝不写死链。
  - 不为凑覆盖率编造引用或文献；映射依据必须可查证（note/键名/节注释/
    references-source 编号表）。
  - KB 覆盖不足时如实报「覆盖不足」，不凑数。

用法示例：
    python3 scripts/topic_quality_repair.py --plan
    python3 scripts/topic_quality_repair.py --apply
    python3 scripts/topic_quality_repair.py --topic general-berry-berry-20261107 --apply
    python3 scripts/topic_quality_repair.py --self-check
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Dict, List

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT / "scripts"))

from common import now_utc, save_json  # noqa: E402

TOPICS_ROOT = PROJECT_ROOT / "research_topics"
AUDIT_PATH = PROJECT_ROOT / "research_topics" / "_audit" / "quality-repair.json"

_STAGES = ("questions", "kickoff", "ready", "active")


def _topic_dirs(stage_filter: List[str]) -> List[Path]:
    out: List[Path] = []
    for stage in stage_filter:
        d = TOPICS_ROOT / stage
        if not d.exists():
            continue
        for sub in sorted(d.iterdir()):
            if not sub.is_dir() or sub.name.startswith("_"):
                continue
            if (sub / "04_references").exists() or (sub / "01_background").exists():
                out.append(sub)
    return out


def _evaluate(tdir: Path) -> Dict[str, Any]:
    """评估单课题当前 A4/G2 状态。"""
    from topic_pipeline import acceptance as A, citations
    rp = tdir / "topic-report.md"
    rt = rp.read_text(encoding="utf-8") if rp.exists() else ""
    a4 = A.check_a4(tdir, rt)
    g2 = A.check_g2({"related": []}, rt, tdir)
    keys = citations.read_bib_keys(tdir / "04_references" / "references.bib")
    return {
        "topic": tdir.name,
        "stage": tdir.parent.name,
        "a4_pass": a4["passed"],
        "a4_ratio": a4["evidence"].get("cited_ratio", 0.0),
        "a4_dangling": a4["evidence"].get("dangling", []),
        "a4_gaps": a4["gaps"],
        "g2_pass": g2["passed"],
        "g2_wikilinks": g2["evidence"].get("wikilinks", 0),
        "g2_gaps": g2["gaps"],
        "bib_entries": len(keys),
        "needs_repair": not (a4["passed"] and g2["passed"]),
    }


def _plan(stage_filter: List[str]) -> Dict[str, Any]:
    rows = [_evaluate(d) for d in _topic_dirs(stage_filter)]
    need = [r for r in rows if r["needs_repair"]]
    return {
        "generated_at": now_utc(),
        "total": len(rows),
        "needs_repair": len(need),
        "rows": rows,
    }


def _apply(stage_filter: List[str], topic_filter: str = "",
           llm_integrate: bool = False,
           dead_link_only: bool = False) -> Dict[str, Any]:
    from topic_pipeline.repair import repair_topic
    from topic_pipeline.wikilinks import strip_dead_links_from_files
    results: List[Dict[str, Any]] = []
    for d in _topic_dirs(stage_filter):
        if topic_filter and d.name != topic_filter:
            continue
        if dead_link_only:
            # 死链清理独立于验收门：即便 A4/G2 全过，LLM 自造的 wikilink
            # 仍须清理（假关联会虚高 G2 关联计数）。
            changed = strip_dead_links_from_files(d, PROJECT_ROOT)
            if changed:
                results.append({"before": _evaluate(d), "repair": {"steps": [
                    {"step": "R2.5_dead_link_strip", "changed": changed}]},
                    "after": _evaluate(d)})
            continue
        before = _evaluate(d)
        if not before["needs_repair"] and not topic_filter:
            continue
        rep = repair_topic(d, project_root=PROJECT_ROOT,
                           llm_integrate=llm_integrate)
        after = _evaluate(d)
        results.append({"before": before, "repair": rep, "after": after})
    return {"generated_at": now_utc(), "applied": len(results), "results": results}


def _self_check() -> int:
    """零依赖自检：核心函数可导入且口径正确。"""
    from topic_pipeline import citations, wikilinks
    from topic_pipeline.citations import extract_markers, strip_appendix_blocks

    # 引用标记抽取
    assert extract_markers("见 [ref:Key1] 与 [3]") == ["Key1", "3"], "标记抽取异常"
    # 表格行内 [N] 不计入
    assert extract_markers("| [1] | 作者 |") == [], "表格编号应排除"
    # 晶向 [111] 不计入
    assert extract_markers("沿 [111] 方向") == [], "晶向应排除"
    # 占位符 [ref:N] 不计入
    assert extract_markers("格式约定 [ref:N]") == [], "占位符应排除"
    # 附录剥离
    txt = "正文\n\n## 知识库关联（v8.0.9 G2 补齐）\n- [[a]]\n\n## 后续节\n内容"
    clean = strip_appendix_blocks(txt)
    assert "[[a]]" not in clean, "附录未剥离"
    assert "后续节" in clean, "后续节被误删"
    # KB 页扫描
    pages = wikilinks._wiki_pages(PROJECT_ROOT / "knowledge" / "wiki")
    assert pages, "KB wiki 无实存页"
    print(f"self-check OK：KB 实存页 {len(pages)}，"
          f"标记抽取/附录剥离/表格与晶向排除 均通过")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="v8 启动包 A4/G2 缺口自动修复")
    ap.add_argument("--plan", action="store_true", help="预览待修复清单（不写盘）")
    ap.add_argument("--apply", action="store_true", help="执行修复")
    ap.add_argument("--topic", default="", help="仅处理指定课题")
    ap.add_argument("--stage", default="", help="限定阶段（逗号分隔）")
    ap.add_argument("--self-check", action="store_true", help="零依赖自检")
    ap.add_argument("--llm", action="store_true",
                    help="额外执行 B3.5 正文引用接入（LLM，质量优先档，耗 token）")
    ap.add_argument("--dead-links-only", action="store_true",
                    help="只清理死链（独立于验收门，适用于已过检课题）")
    args = ap.parse_args()

    if args.self_check:
        return _self_check()

    stages = ([s.strip() for s in args.stage.split(",") if s.strip()]
              or list(_STAGES))

    if args.plan:
        plan = _plan(stages)
        print(f"共 {plan['total']} 个课题，待修复 {plan['needs_repair']} 个")
        for r in plan["rows"]:
            if not r["needs_repair"]:
                continue
            print(f"  {r['stage']:9} {r['topic'][:44]:46} "
                  f"A4{'✓' if r['a4_pass'] else '✗'}({r['a4_ratio'] * 100:.0f}%) "
                  f"G2{'✓' if r['g2_pass'] else '✗'}({r['g2_wikilinks']})")
        save_json(AUDIT_PATH, plan)
        return 0

    if args.apply:
        out = _apply(stages, args.topic, llm_integrate=args.llm,
                     dead_link_only=args.dead_links_only)
        print(f"已处理 {out['applied']} 个课题")
        for r in out["results"]:
            b, a = r["before"], r["after"]
            print(f"  {b['topic'][:44]:46} "
                  f"A4 {b['a4_ratio'] * 100:.0f}%→{a['a4_ratio'] * 100:.0f}% "
                  f"G2 {b['g2_wikilinks']}→{a['g2_wikilinks']} "
                  f"{'通过' if a['a4_pass'] and a['g2_pass'] else '未全过'}")
        save_json(AUDIT_PATH, out)
        return 0

    ap.print_help()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

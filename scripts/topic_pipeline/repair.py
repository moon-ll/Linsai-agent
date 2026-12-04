# -*- coding: utf-8 -*-
"""课题启动包管线（v8）——A4/G2 缺口自动修复（零 LLM）。

背景（v8.0.159 实测取证）：A4/G2 加严后，v7 迁移启动包普遍不过检（正文引用
覆盖率 5%–48%、正文 wikilink 0）。若只加严判据而不补修复路径，缺口会直接
堆积到 needs_human，等于把质量问题转成人工负担。

本模块提供**零 LLM 的确定性修复链**，按序执行：

  R1 引用归一：把正文里的 [ref:N] 序号占位映射为 bib 实键
                （映射依据：bib note 字段 / 键名 refN 后缀 / 节注释标记 /
                  references-source.md 编号表，逐级降级，全部可查证）
  R2 附录剥离：移除「知识库关联（v8.0.9 G2 补齐）」凑数附录段
  R1.5 课题 ID 还原：`[ref:<本库课题 ID>]` 不是文献引用，还原成纯课题 ID（v8.0.176）
  R2.7 坏链接修复：删掉没有配对的孤立 `]]`（v8.0.176）
  R3 内联链接：在正文真实出现概念处注入 [[KB 页]] 链接（只链实存页）
  R3.5 引用接入：LLM 把 bib 库存文献挂到正文论断上（质量优先档）
  R4 重组装：B4 重新生成报告，使正文与报告一致
  R5 复检：跑验收自检，回写 check_gaps

修复不新增任何事实性内容：R1/R2 只改写引用标记形式，R3 只加链接标记，
三者均不引入正文未出现的论断，也不为凑条数编造文献。

写入边界（v8.0.160 教训）：LLM 步骤的产物必须只落在课题目录内。
2026-11-23 实测发现 hermes agent 收到文件名后会自行在仓库中搜索同名文件，
把 v7 遗留域（research_proposals/）的同名旧稿改写——v8 正文反而没被改到。
故 R3.5 外围加 legacy 写入护栏：执行前后比对 legacy 域文件指纹，检出
越界写入即回滚，并在修复报告里留证据。
"""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from . import citations, wikilinks
from .constants import G2_MIN_WIKILINKS

#: G2 凑数附录段的起始标记（与 citations.strip_appendix_blocks 对应）
_APPENDIX_BLOCK_RE = re.compile(
    r"^#{1,3}\s*知识库关联（v8\.0\.9[^\n]*$", re.M)

#: v7 遗留域目录名（相对项目根）：只读对照区，禁止被 v8 流程写入
LEGACY_DIRNAME = "research_proposals"


def _snapshot_legacy(root: Path) -> Tuple[Dict[str, tuple], Dict[str, bytes]]:
    """记录 legacy 域指纹与内容快照。

    Returns:
        (指纹表 {相对路径: (mtime_ns, size, sha1)}, 内容快照 {相对路径: bytes})
    """
    import hashlib

    legacy_root = root / LEGACY_DIRNAME
    prints_: Dict[str, tuple] = {}
    snaps: Dict[str, bytes] = {}
    if not legacy_root.exists():
        return prints_, snaps
    for p in legacy_root.rglob("*.md"):
        try:
            st = p.stat()
            data = p.read_bytes()
        except Exception:  # noqa: BLE001
            continue
        rel = str(p.relative_to(root))
        prints_[rel] = (st.st_mtime_ns, st.st_size,
                        hashlib.sha1(data).hexdigest())
        snaps[rel] = data
    return prints_, snaps


def _legacy_diff(before: Dict[str, tuple], root: Path) -> Dict[str, List[str]]:
    """比对 legacy 域前后指纹 → {"changed": [...], "added": [...]}。"""
    after, _ = _snapshot_legacy(root)
    changed = [rel for rel, fp in before.items()
               if rel not in after or after[rel] != fp]
    added = [rel for rel in after if rel not in before]
    return {"changed": sorted(changed), "added": sorted(added)}


def _legacy_rollback(root: Path, rels: List[str],
                     snaps: Dict[str, bytes]) -> List[str]:
    """把 legacy 域被改动的文件回滚到执行前状态（内容级回滚）。

    无法恢复的（如执行前不存在的新增文件）只报告，不擅自删除。
    """
    restored: List[str] = []
    for rel in rels:
        p = root / rel
        snap = snaps.get(rel)
        if snap is None or not p.exists():
            continue
        p.write_bytes(snap)
        restored.append(rel)
    return restored


def strip_appendix_from_files(tdir: Path) -> List[str]:
    """从课题正文产物中移除 G2 凑数附录段（R2）。

    Returns:
        被改动的文件相对路径列表
    """
    from .citations import body_files
    changed: List[str] = []
    for p in body_files(tdir):
        try:
            text = p.read_text(encoding="utf-8")
        except Exception:  # noqa: BLE001
            continue
        if not _APPENDIX_BLOCK_RE.search(text):
            continue
        clean = citations.strip_appendix_blocks(text)
        if clean != text:
            p.write_text(clean, encoding="utf-8")
            changed.append(str(p.relative_to(tdir)) if p.is_relative_to(tdir) else str(p))
    return changed


def repair_topic(tdir: Path, project_root: Optional[Path] = None,
                 do_reassemble: bool = True,
                 min_wikilinks: int = G2_MIN_WIKILINKS,
                 llm_integrate: bool = False,
                 runner=None) -> Dict[str, Any]:
    """对单个课题执行 A4/G2 自动修复链（R1→R4）。

    Args:
        tdir: 课题目录
        project_root: 项目根（默认由 tdir 上溯两级）
        do_reassemble: 是否执行 B4 重组装（使报告与正文一致）
        min_wikilinks: 目标内联 wikilink 数（用于判定 KB 覆盖是否足够）
        llm_integrate: 是否执行 B3.5 正文引用接入（LLM，质量优先档）
        runner: hermes 执行函数（llm_integrate 用；测试可注入 mock）
    Returns:
        修复摘要 dict
    """
    root = project_root or (tdir.parent.parent)
    report: Dict[str, Any] = {"topic": tdir.name, "steps": []}

    # 写入边界护栏：legacy 域（research_proposals/）是 v7 遗留只读对照区，
    # v8 流程不得写入。LLM 步骤（hermes agent）可能自行改写仓库内同名文件，
    # 故执行前后比对 legacy 域指纹，检出越界写入即内容级回滚并留证据。
    legacy_before, legacy_snaps = _snapshot_legacy(root)

    # R1 引用归一
    norm = citations.normalize_topic_refs(tdir)
    report["steps"].append({"step": "R1_ref_normalize",
                            "changed": norm["changed"],
                            "unmapped": norm["unmapped"],
                            "num_map_size": norm["num_map_size"]})

    # R1.5 课题 ID 不是文献键：`[ref:<本库课题 ID>]` → 纯课题 ID（B2 对照既有课题时的误写）
    unwrapped = citations.unwrap_topic_id_refs(tdir)
    report["steps"].append({"step": "R1.5_unwrap_topic_id_refs", "changed": unwrapped})

    # R1.6 判据编号 / 符号不是文献：`[ref:K6]`、`[ref:U]` → 裸文本
    # （2026-12-05 实测：writer 把内部编号与符号包成引用标记，A4 判悬空引用；数字序号归一修不了这种写法）
    nonref = citations.unwrap_nonref_markers(tdir)
    report["steps"].append({"step": "R1.6_unwrap_nonref_markers", "changed": nonref})

    # R2 附录剥离
    stripped = strip_appendix_from_files(tdir)
    report["steps"].append({"step": "R2_appendix_strip", "changed": stripped})

    # R2.5 死链清理：移除指向不存在 KB 页的自造 wikilink（保留文字）
    dead_fixed = wikilinks.strip_dead_links_from_files(tdir, root)
    report["steps"].append({"step": "R2.5_dead_link_strip", "changed": dead_fixed})

    # R2.6 报告死链清理：topic-report.md 由 B4 组装，不在 body_files 口径内，
    #        需单独清理，否则报告与正文不一致（假关联仍留在报告里）。
    report_path = tdir / "topic-report.md"
    if report_path.exists():
        try:
            rtext = report_path.read_text(encoding="utf-8")
        except Exception:  # noqa: BLE001
            rtext = ""
        if "[[" in rtext:
            rclean, rdead = wikilinks.strip_dead_links(
                rtext, root.joinpath(*wikilinks.WIKI_DIRNAME))
            if rdead and rclean != rtext:
                report_path.write_text(rclean, encoding="utf-8")
                report["steps"].append({"step": "R2.6_report_dead_link_strip",
                                        "dead": rdead[:10]})

    # R2.7 坏链接修复：删掉没有配对的孤立 `]]`（LLM 写坏括号留下的残片）
    malformed = wikilinks.fix_malformed_links_from_files(tdir)
    report["steps"].append({"step": "R2.7_malformed_link_fix", "changed": malformed})

    # R3 内联链接
    inj = wikilinks.inject_inline_links(tdir, project_root=root)
    report["steps"].append({"step": "R3_inline_wikilink",
                            "injected": inj.get("injected", 0),
                            "changed": inj.get("changed", []),
                            "pages": inj.get("linked_pages", []),
                            "error": inj.get("error", "")})

    # R3.5 正文引用接入（LLM，质量优先档）
    if llm_integrate:
        from .cite_integrate import integrate_citations
        ci = integrate_citations(tdir.name, tdir, runner=runner)
        report["steps"].append({"step": "R3.5_cite_integrate",
                                "success": ci.get("success"),
                                "gains": ci.get("gains", 0),
                                "files": ci.get("files", []),
                                "errors": ci.get("errors", [])})

    # R3.6 legacy 域写入护栏：检出 LLM 步骤的越界写入并内容级回滚
    legacy_diff = _legacy_diff(legacy_before, root)
    if legacy_diff["changed"] or legacy_diff["added"]:
        restored = _legacy_rollback(root, legacy_diff["changed"], legacy_snaps)
        report["steps"].append({
            "step": "R3.6_legacy_write_guard",
            "violation": True,
            "changed": legacy_diff["changed"],
            "added": legacy_diff["added"],
            "restored": restored,
            "note": "LLM 步骤写入了 v7 遗留域，已内容级回滚；"
                    "新增文件不自动删除，需人工确认",
        })
    else:
        report["steps"].append({"step": "R3.6_legacy_write_guard",
                                "violation": False})

    # 修复后正文状态
    keys = citations.read_bib_keys(tdir / "04_references" / "references.bib")
    num_map = citations.build_number_map(tdir, keys)
    body = citations.body_text(tdir)
    res = citations.resolve_citations(body, keys, num_map)
    links = citations.body_wikilinks(body)
    report["after"] = {
        "cited": res["cited_count"],
        "entries": len(keys),
        "cited_ratio": round(res["cited_ratio"], 3),
        "dangling": res["dangling"][:5],
        "wikilinks": len(links),
        "wikilinks_ok": len(links) >= min_wikilinks,
    }

    # R4 重组装
    if do_reassemble:
        from .assemble import assemble_report
        # 显式传 tdir：避免 assemble 从全局状态库解析目录，
        # 导致隔离目录的修复误写生产课题。
        ar = assemble_report(tdir.name, dry_run=False, tdir=tdir)
        report["steps"].append({"step": "R4_reassemble",
                                "success": ar.get("success"),
                                "error": ar.get("error", "")})
        # 重组装后正文（含新报告）再统计一次
        body2 = citations.body_text(tdir)
        res2 = citations.resolve_citations(body2, keys, num_map)
        links2 = citations.body_wikilinks(body2)
        report["after"] = {
            "cited": res2["cited_count"],
            "entries": len(keys),
            "cited_ratio": round(res2["cited_ratio"], 3),
            "dangling": res2["dangling"][:5],
            "wikilinks": len(links2),
            "wikilinks_ok": len(links2) >= min_wikilinks,
        }

    return report

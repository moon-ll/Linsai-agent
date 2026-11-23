# -*- coding: utf-8 -*-
"""课题启动包管线（v8）——B3.5 正文引用接入（LLM，单遍，有质量校验）。

背景（v8.0.159 实测取证）：A4 加严为「引用双向硬门」后，v7 迁移启动包的
正文引用覆盖率实测 5%–48%——bib 里有 8–63 条文献，但正文几乎没有把文献
「接入」到论断上（bib 是库存，不是引用网络）。纯零 LLM 的修复只能做形式
归一，无法提升「论断 ↔ 文献」的实质连接。

本模块用 LLM 做**单遍**的正文引用接入：
  输入：课题正文（背景/问题/方案）+ 该包自己的 references.bib 条目
  输出：把正文改写为带真实引用的版本，引用键取自 bib 实键

纪律（与 v8 单遍纪律一致）：
  - 只用**该包 bib 里已存在**的文献；不得引入新文献、不得杜撰。
  - 不得改写论断的实质内容与数值；只做「为已有论断挂上已有文献」。
  - 不引入新的事实性断言；输出中不得出现 bib 里不存在的引用键。
  - 产出经零 LLM 校验（键存在性 + 覆盖率 + 悬空数），不达标即判失败，
    不落盘（宁缺毋滥）。

成本取向：本步按「质量优先」使用 LLM——把库存文献转为实质引用是产出质量
的实质提升，不是可省的 token 开销。
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Tuple

from . import citations

#: 单次调用的字符预算（正文 + bib 摘要）
_BODY_BUDGET = 24000
_BIB_BUDGET = 12000

#: 单文件最大改写字符数（超出则截断保护，避免超长上下文）
_MAX_FILE_CHARS = 12000


def _brief_bib(tdir: Path, limit: int = 60) -> List[Dict[str, str]]:
    """bib 条目摘要（键 + 标题 + 年份 + 来源），供 LLM 选取引用。"""
    bib_path = tdir / "04_references" / "references.bib"
    if not bib_path.exists():
        return []
    text = bib_path.read_text(encoding="utf-8")
    out: List[Dict[str, str]] = []
    for chunk in re.split(r"(?=^@\w+\{)", text, flags=re.M):
        chunk = chunk.strip()
        if not chunk.startswith("@"):
            continue
        m = re.match(r"^@\w+\{([^,]+),", chunk)
        if not m:
            continue
        key = m.group(1).strip()
        ti = re.search(r"\btitle\s*=\s*\{([^}]*)\}", chunk, re.I)
        yr = re.search(r"\byear\s*=\s*\{?(\d{4})", chunk, re.I)
        out.append({
            "key": key,
            "title": (ti.group(1).strip() if ti else "")[:160],
            "year": yr.group(1) if yr else "",
        })
        if len(out) >= limit:
            break
    return out


def _pick_targets(tdir: Path, min_len: int = 200) -> List[Path]:
    """挑选待接入引用的正文文件（按体量从大到小，优先实质正文）。"""
    from .citations import body_files
    cands: List[Tuple[int, Path]] = []
    for p in body_files(tdir):
        try:
            n = p.stat().st_size
        except Exception:  # noqa: BLE001
            continue
        if n < min_len:
            continue
        cands.append((n, p))
    cands.sort(key=lambda x: -x[0])
    return [p for _, p in cands]


def _build_prompt(body_text: str, bib: List[Dict[str, str]],
                  abs_path: str) -> str:
    """构造 B3.5 prompt。

    abs_path 必须是**绝对路径**：早期实现只传文件名（如 reading-notes.md），
    hermes agent 会在仓库里自行搜索同名文件——v7 遗留目录
    （research_proposals/optimizing/<id>/02_literature/reading-notes.md）与
    v8 启动包正文同名，agent 命中 v7 那份并把改写结果写进 legacy 域，
    导致「正文引用接入」的实际产物落在错误目录（2026-11-23 实测三例）。
    传绝对路径 + 明确禁写其他路径可根治。
    """
    bib_lines = "\n".join(
        f"- [{b['key']}] ({b['year']}) {b['title']}" for b in bib)
    return (
        "你是林赛研究工作台的引用接入执行者。任务：为课题正文接入真实文献引用。\n\n"
        f"【正文文件（绝对路径，唯一允许写入的目标）】{abs_path}\n"
        f"【可用文献（只能引用下列键，不得引入新文献或杜撰）】\n{bib_lines}\n\n"
        "【硬性要求】\n"
        "① 只在**已有论断**后挂引用标记，标记格式为 [ref:键名]，键名必须逐字取自上表；\n"
        "② 不得改写论断的实质内容、不得增删数值、不得添加新事实；\n"
        "③ 不得引入上表以外的任何引用键；\n"
        "④ 原文已有的 [ref:...] 标记保持不变；\n"
        "⑤ 只输出改写后的完整正文，**不要写任何文件**——由调用方落盘；\n"
        "⑥ 若正文已在上述绝对路径中读到，勿在仓库其他位置寻找同名文件"
        "（legacy 目录存在同名旧稿，属禁止改动区）。\n\n"
        "【待接入正文】\n" + body_text
    )


def _validate(new_text: str, keys: List[str], before_cited: int,
              baseline_dangling: Optional[Iterable[str]] = None) -> Dict[str, Any]:
    """零 LLM 校验：键存在性 + 覆盖率提升 + 悬空数。

    悬空判据采用**增量口径**：LLM 不得引入**新的**悬空标记。
    原因：v7 迁移包正文常含指向「本包 bib 中不存在的文献表」的既存悬空角标
    （如 tdse 的 [20]/[29]/[30]，其编号表 references-source.md 为空文件），
    这类既存问题不是 LLM 造成的，也不该因为本次接入新增了有效引用而
    把整份文件拒收（误伤）。既存悬空另行报告，由 bib 回填/人工处理。
    """
    res = citations.resolve_citations(new_text, keys)
    gains = res["cited_count"] - before_cited
    base = set(baseline_dangling or [])
    new_dangling = sorted(set(res["dangling"]) - base)
    ok = (not new_dangling) and res["cited_count"] > before_cited
    return {
        "ok": ok,
        "cited_before": before_cited,
        "cited_after": res["cited_count"],
        "gains": gains,
        "dangling": res["dangling"][:8],
        "new_dangling": new_dangling[:8],
        "residual_dangling": sorted(set(res["dangling"]) & base)[:8],
        "ratio": round(res["cited_ratio"], 3),
    }


def integrate_citations(topic_id: str, tdir: Path,
                        runner=None, dry_run: bool = False,
                        timeout: int = 1200,
                        max_files: int = 6) -> Dict[str, Any]:
    """对单个课题执行正文引用接入（B3.5，LLM 单遍）。

    Args:
        topic_id: 课题 id
        tdir: 课题目录
        runner: hermes 执行函数（默认 run_hermes）；测试可注入 mock
        dry_run: 只预览不改文件
        timeout: 单文件 LLM 超时
        max_files: 最多处理多少个正文文件
    Returns:
        {"success": bool, "files": [...], "gains": N, "errors": [...]}
    """
    if runner is None:
        from .hermes_runner import run_hermes
        runner = run_hermes

    keys = citations.read_bib_keys(tdir / "04_references" / "references.bib")
    if not keys:
        return {"success": False, "files": [], "gains": 0,
                "errors": ["references.bib 缺失或无条目"]}

    bib = _brief_bib(tdir)
    if not bib:
        return {"success": False, "files": [], "gains": 0,
                "errors": ["bib 无可用条目"]}

    targets = _pick_targets(tdir)[:max_files]
    results: List[Dict[str, Any]] = []
    errors: List[str] = []
    total_gain = 0

    for p in targets:
        try:
            old = p.read_text(encoding="utf-8")
        except Exception as e:  # noqa: BLE001
            errors.append(f"{p.name}: 读取失败 {e}")
            continue
        if len(old) > _MAX_FILE_CHARS:
            old = old[:_MAX_FILE_CHARS]
        # 注：不按「已有引用标记」过滤——零引用的正文恰恰是引用接入的首要目标。
        # 质量由落盘前的零 LLM 校验把关（悬空拒收 + 无增益拒收）。
        before_res = citations.resolve_citations(old, keys)
        before = before_res["cited_count"]
        baseline_dangling = before_res["dangling"]
        prompt = _build_prompt(old, bib, str(p.resolve()))

        res = runner("writer", prompt, timeout=timeout)
        if not res.get("success"):
            errors.append(f"{p.name}: LLM 失败 {res.get('error', '')}")
            continue
        new_text = _extract_body(res.get("output") or res.get("text") or "")
        if not new_text or len(new_text) < len(old) * 0.5:
            errors.append(f"{p.name}: 输出过短或为空")
            continue
        # v8.0.160：解说残留拒收——剥离后仍含围栏/解说标志，或篇幅膨胀超
        # 常态（挂引用标记的增长通常 <10%，混入解说会长出数百到上千字符），
        # 一律不落盘（moire 包实测：解说前后缀整段落盘污染正文）。
        if "````" in new_text or _LEADIN_RE.search(new_text):
            errors.append(f"{p.name}: LLM 解说文字残留，拒收")
            continue
        if len(new_text) > len(old) * 1.25 + 200:
            errors.append(f"{p.name}: 输出长度异常"
                          f"（{len(old)}→{len(new_text)}），疑似混入非正文内容")
            continue

        check = _validate(new_text, keys, before, baseline_dangling)
        if not check["ok"]:
            errors.append(f"{p.name}: 校验未过（新悬空 {check['new_dangling'][:3]}，"
                          f"增益 {check['gains']}）")
            continue
        if not dry_run:
            p.write_text(new_text, encoding="utf-8")
        total_gain += check["gains"]
        results.append({"file": p.name, **check})

    return {
        "success": bool(results) and not errors,
        "files": results,
        "gains": total_gain,
        "errors": errors,
        "dry_run": dry_run,
    }


_FENCE_RE = re.compile(r"^```[a-zA-Z]*\s*\n|\n```\s*$")

#: LLM 解说混入的典型标志（出现在产出正文即拒收/剥离）
_LEADIN_RE = re.compile(
    r"^(验证完成|已验证|新增标记|接入说明|以下为|以下是|改写后|输出|正文)[^\n]{0,200}[：:]\s*$",
    re.M)
#: 解说性后缀段（如「接入说明（简）：……未写入任何文件。」）
_TAILNOTE_RE = re.compile(
    r"\n(接入说明|说明)[^\n]{0,60}[：:][\s\S]*$")


def _extract_body(text: str) -> str:
    """从 LLM 输出中提取正文（去代码块围栏与前后缀说明）。

    v8.0.160 实测：hermes agent 常在正文前加「验证完成……新增标记：N 个插入。
    以下是完整的重写后正文：」并在正文外包 ````markdown 围栏、尾部追加
    「接入说明（简）：……」。旧实现只认输出**整体**以 ``` 开头的情形，
    解说开头 + 围栏居中的输出会整段落盘（moire 包实测污染）。
    剥离顺序：4+ 反引号围栏内提取 → 3 反引号围栏剥离 → 前缀行剥离 →
    尾部解说段剥离。
    """
    t = (text or "").strip()
    # 1) 4+ 反引号围栏（解说在前、围栏居中）：取首末围栏之间的内容
    fence_lines = [i for i, l in enumerate(t.splitlines())
                   if l.strip().startswith("````")]
    if len(fence_lines) >= 2:
        lines = t.splitlines()
        t = "\n".join(lines[fence_lines[0] + 1:fence_lines[-1]]).strip()
    # 2) 整体 3 反引号围栏
    elif t.startswith("```"):
        t = _FENCE_RE.sub("", t).strip()
    # 3) 前缀解说行（「以下是完整的重写后正文：」等）
    t = _LEADIN_RE.sub("", t).strip()
    # 4) 尾部解说段（「接入说明（简）：……」到文末）
    t = _TAILNOTE_RE.sub("", t).strip()
    return t.strip()

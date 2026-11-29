# -*- coding: utf-8 -*-
"""课题启动包管线（v8）——ready 包的 agent 语义仲裁（v8.0.195）。

定位：验收七项（A1-A5 + G1-G2）是零 LLM 可查证的**形式门**；本模块把「达标 = 具备
开始做的完整信息」的**语义维度**交给 agent 复审——问题准确清晰、意义明确、研究对象
具体、方案可操作、方法完整可复现（用户裁决 2026-11-29：关键判断不能只靠机械指标，
引入对应 agent 执行）。每轮标准升级后可对存量 ready 包重跑。

仲裁是**建议性的**：只写报告（`research_topics/_audit/arbiter-<日期>.json`），不改课题
状态、不晋级、不挂起、不触发修复——处置（--repair / --refine / 放行）由人决定。

证据组装（每包 ≤~4KB，方案全文不进 prompt）：一句话陈述、意义节、对象/范围、步骤
标题清单、每步判据行、方法锚点计数、判据口径表行数、验收 A4/A5 证据、文献核实状态。

verdict：pass（五维达标）/ weak（有补强建议但不阻塞）/ fail（语义维度实质缺失，
建议 --repair）；LLM 失败记「未判」，不阻塞整轮。回归保险丝 LINSAI_NO_LLM。

用法示例：
    python3 scripts/topic_pipeline.py --arbitrate all            # 全部 ready 包
    python3 scripts/topic_pipeline.py --arbitrate <topic_id>     # 单包
    cd scripts && python3 -m topic_pipeline.arbiter              # 自检
"""
from __future__ import annotations

import json
import os
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

from . import acceptance, constants as _C, state

#: 证据里每段的截断长度（字符）
_CUT = {"statement": 400, "meaning": 450, "object": 300, "criterion": 700, "method": 220, "calib": 1600}
#: 单包证据总上限（字符）——防长方案撑爆 prompt。判据段是可操作性的核心，给足预算；
#: 2026-11-29 首轮实跑教训：判据 220 字句中硬切被 agent 当成「关键参数未钉死」（节选伪影）。
_EVIDENCE_MAX = 8000

_DIMS = ("问题清晰", "意义明确", "对象具体", "方案可操作", "方法可复现")


def _now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _section(text: str, head_re: "re.Pattern[str]", limit: int) -> str:
    body = acceptance._section_body(text, head_re)
    body = re.sub(r"\s+", " ", body).strip()
    return _sentence_cut(body, limit)


def _sentence_cut(text: str, limit: int) -> str:
    """截断到句边界（。；！?），避免句中硬切被 agent 误读成「内容缺失」."""
    if len(text) <= limit:
        return text
    cut = text[:limit]
    for i in range(len(cut) - 1, max(len(cut) - 120, 0), -1):
        if cut[i] in "。；！?":
            return cut[: i + 1] + "……（节选）"
    return cut.rstrip("，、") + "……（节选）"


def _llm_enabled() -> bool:
    if os.environ.get("LINSAI_NO_LLM") or os.environ.get("LINSAI_NO_HERMES"):
        return False
    try:
        from llm_gateway import is_llm_available
        return bool(is_llm_available())
    except Exception:  # noqa: BLE001
        return False


def _refcheck_status(tdir: Path) -> str:
    p = tdir / "04_references" / "refcheck.json"
    if not p.exists():
        return "未核实"
    try:
        data = json.loads(p.read_text(encoding="utf-8"))
        entries = data.get("entries") or data.get("results") or []
        if not isinstance(entries, list) or not entries:
            return "未核实"
        n = len(entries)
        ok = sum(1 for e in entries if isinstance(e, dict) and str(e.get("status", "")).startswith("一致"))
        return f"一致 {ok}/{n}"
    except Exception:  # noqa: BLE001
        return "未核实"


def build_evidence(tdir: Path) -> str:
    """组装单包仲裁证据（≤_EVIDENCE_MAX 字符）。"""
    prob = tdir / "02_problem" / "problem.md"
    sch = tdir / "03_scheme" / "scheme.md"
    ptext = prob.read_text(encoding="utf-8") if prob.exists() else ""
    stext = sch.read_text(encoding="utf-8") if sch.exists() else ""

    parts: List[str] = []
    stmt = _section(ptext, acceptance._STATEMENT_HEAD, _CUT["statement"])
    parts.append(f"【问题一句话陈述】{stmt or '（缺）'}")
    meaning = _section(ptext, acceptance._MEANING_HEAD, _CUT["meaning"])
    parts.append(f"【为什么是这个问题（意义）】{meaning or '（缺）'}")
    obj = _section(ptext, acceptance._OBJECT_HEAD, _CUT["object"])
    if not obj:
        obj = _section(ptext, acceptance._STATEMENT_HEAD, _CUT["object"])
    parts.append(f"【研究对象/判定路径】{obj or '（缺）'}")

    blocks = acceptance.step_blocks(stext) if stext else {}
    lines = [f"【方案步骤】共 {len(blocks)} 步：" + "；".join(f"S{k}" for k in blocks)]
    for k, body in blocks.items():
        crit = acceptance._field_segment(body, "判据")
        crit = _sentence_cut(re.sub(r"\s+", " ", crit).strip(), _CUT["criterion"])
        method = acceptance._field_segment(body, "方法")
        anchors = len(re.findall(r"\[ref:[^\]]+\]", method)) + len(re.findall(r"\[\[", method))
        method_head = _sentence_cut(re.sub(r"\s+", " ", method).strip(), _CUT["method"])
        lines.append(f"- S{k} 方法：{method_head or '（缺）'}（锚点 {anchors} 处）")
        lines.append(f"  S{k} 判据：{crit or '（缺）'}")
    calib = acceptance._section_body(stext, re.compile(r"^#{1,4}\s[^\n]*判据口径[^\n]*\n", re.M))
    calib_rows = [ln.strip() for ln in calib.splitlines()
                  if ln.strip().startswith("|") and re.search(r"\d", ln)]
    if calib_rows:
        lines.append(f"【判据口径表】量化行 {len(calib_rows)} 行（共享判据源，步骤可引用）：")
        lines.append(_sentence_cut("\n  ".join(calib_rows), _CUT["calib"]))
    else:
        lines.append("【判据口径表】无")
    parts.append("\n".join(lines))

    chk = tdir / "kickoff-check.json"
    if chk.exists():
        try:
            v = json.loads(chk.read_text(encoding="utf-8"))
            ev = {r.get("code"): r.get("evidence", {}) for r in v.get("results", []) if isinstance(r, dict)}
            a4 = ev.get("A4", {})
            a5 = ev.get("A5", {})
            parts.append(f"【验收证据】A4 引用覆盖率 {a4.get('cited_ratio')}｜A5 已锚定步骤 "
                         f"{a5.get('anchored_steps')}/{a5.get('steps')}｜文献核实 {_refcheck_status(tdir)}")
        except Exception:  # noqa: BLE001
            pass

    text = "\n\n".join(parts)
    return text[:_EVIDENCE_MAX]


def arbitrate_topic(topic_id: str, llm_fn: Optional[Any] = None, dry_run: bool = False,
                    tdir: Optional[Path] = None) -> Dict[str, Any]:
    """对单个 ready 包执行 agent 语义仲裁。

    Args:
        tdir: 直接指定课题目录（自检/测试用）；缺省从状态总线定位。

    Returns:
        {topic_id, verdict: pass|weak|fail|unjudged, scores, gaps, reason}
    """
    if tdir is None:
        tdir_path = state.topic_dir(topic_id)
        if tdir_path is None:
            return {"topic_id": topic_id, "verdict": "unjudged", "reason": "课题目录不存在"}
        tdir = Path(tdir_path)
    evidence = build_evidence(tdir)

    system = (
        "你是课题库的启动审阅 agent。对下面这份课题启动包的证据做语义复审，"
        "判定它是否「具备开始做的完整信息」。五维标准各 1-5 分："
        "问题清晰（可判定、单一具体）、意义明确（现状空白与价值说清了）、对象具体"
        "（体系/材料/观测量钉死了）、方案可操作（步骤能开工、判据可判定）、方法可复现"
        "（方法有出处、参数有依据）。机械验收（文献量/引用可解析等）已另行通过，"
        "你只判语义质量。注意：证据是节选——长段可能在句中截断（以「……（节选）」标记），"
        "截断本身不算缺陷；只判证据里可见的实质缺失（缺定义、缺参数来源、缺闭环规则）。"
        "verdict：pass（五维均 ≥4）/ weak（有 3 分项，给出补强建议，不阻塞）/ "
        "fail（有 ≤2 分的实质缺失，建议重研对应步骤）。"
        '只输出 JSON：{"verdict": "pass|weak|fail", "scores": {"问题清晰": n, "意义明确": n, '
        '"对象具体": n, "方案可操作": n, "方法可复现": n}, "gaps": ["≤3条，每条说清缺什么"], '
        '"reason": "≤80字"}'
    )
    user = f"【课题】{topic_id}\n\n{evidence}"
    try:
        if llm_fn is not None:
            verdict = llm_fn(system, user)
        else:
            if not _llm_enabled():
                return {"topic_id": topic_id, "verdict": "unjudged",
                        "reason": "仲裁未启用（回归保险丝 / LLM 不可用）"}
            from llm_gateway import llm_complete
            ok, text, _meta = llm_complete(system, user, timeout=120, prefer="weekend_input")
            if not ok:
                raise RuntimeError(f"LLM 调用失败: {str(_meta)[:80]}")
            try:
                verdict = json.loads(text)
            except Exception:
                m = re.search(r"\{.*\}", text, re.S)
                if not m:
                    raise RuntimeError("LLM 未返回可解析 JSON")
                verdict = json.loads(m.group(0))
        v = str(verdict.get("verdict", "")).lower()
        if v not in ("pass", "weak", "fail"):
            raise RuntimeError(f"未知 verdict: {v!r}")
        scores = {k: int(verdict.get("scores", {}).get(k, 0)) for k in _DIMS}
        gaps = [str(g)[:120] for g in (verdict.get("gaps") or [])][:3]
        return {"topic_id": topic_id, "verdict": v, "scores": scores,
                "gaps": gaps, "reason": str(verdict.get("reason", ""))[:120]}
    except Exception as exc:  # noqa: BLE001 —— 单包失败不阻塞整轮
        return {"topic_id": topic_id, "verdict": "unjudged", "reason": f"仲裁失败: {str(exc)[:80]}"}


def arbitrate_all(topic_ids: Optional[List[str]] = None, llm_fn: Optional[Any] = None,
                  dry_run: bool = False, limit: Optional[int] = None) -> Dict[str, Any]:
    """对 ready 包执行一轮仲裁；落盘 `_audit/arbiter-<日期>.json`（dry-run 不写）。

    Returns:
        {ran, pass, weak, fail, unjudged, results: [...], report}
    """
    if topic_ids is None:
        root = _C.TOPICS_ROOT / "ready"
        topic_ids = sorted(d.name for d in root.iterdir() if d.is_dir()) if root.exists() else []
    if limit:
        topic_ids = topic_ids[:limit]
    results = [arbitrate_topic(tid, llm_fn=llm_fn, dry_run=dry_run) for tid in topic_ids]
    summary = {"ran": len(results),
               "pass": sum(1 for r in results if r["verdict"] == "pass"),
               "weak": sum(1 for r in results if r["verdict"] == "weak"),
               "fail": sum(1 for r in results if r["verdict"] == "fail"),
               "unjudged": sum(1 for r in results if r["verdict"] == "unjudged")}
    report = {"at": _now(), "standard": "v8.0.191 具备开始做的完整信息（agent 语义复审）",
              **summary, "results": results}
    if not dry_run and results:
        path = _C.TOPICS_ROOT / "_audit" / f"arbiter-{datetime.now(timezone.utc).strftime('%Y-%m-%d')}.json"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return {**summary, "results": results, "report": report if not dry_run else None}


def _self_check() -> None:
    """自检：证据组装截断 + 裁决解析 + 失败不阻塞。"""
    import tempfile
    with tempfile.TemporaryDirectory() as tmp:
        tdir = Path(tmp) / "t1"
        (tdir / "02_problem").mkdir(parents=True)
        (tdir / "03_scheme").mkdir(parents=True)
        (tdir / "02_problem" / "problem.md").write_text(
            "## 问题一句话陈述\n\n能否分离贝里曲率偶极贡献？\n\n"
            "## 为什么是这个问题（现状与空白）\n\n" + "意义论证。" * 100 + "\n\n"
            "## 新颖性对照\n\n1. 差异。\n", encoding="utf-8")
        (tdir / "03_scheme" / "scheme.md").write_text(
            "## S1 第一步\n- **方法**：做法 [ref:refA]。\n- **判据**：信噪比大于 3。\n\n"
            "## 首月路线\n先做 S1。\n", encoding="utf-8")
        ev = build_evidence(tdir)
        assert "能否分离贝里曲率偶极贡献" in ev and "S1" in ev and len(ev) <= _EVIDENCE_MAX
        def _llm(system, user):
            assert "S1" in user, "证据须进 prompt"
            return {"verdict": "weak", "scores": {"问题清晰": 5, "意义明确": 4, "对象具体": 4,
                                                  "方案可操作": 3, "方法可复现": 4},
                    "gaps": ["S2 判据未量化"], "reason": "整体达标，个别判据待量化"}
        r = arbitrate_topic("t1", llm_fn=_llm, dry_run=True, tdir=tdir)
        assert r["verdict"] == "weak" and r["scores"]["问题清晰"] == 5, r
        r2 = arbitrate_topic("t1", llm_fn=lambda s, u: (_ for _ in ()).throw(RuntimeError("接口抖动")),
                             dry_run=True, tdir=tdir)
        assert r2["verdict"] == "unjudged" and "仲裁失败" in r2["reason"]
    print("✓ arbiter 自检通过")


if __name__ == "__main__":
    _self_check()

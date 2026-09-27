#!/usr/bin/env python3
"""panel_review — 评审团模式深度修改（v6.10.46）。

背景（v6.10.14 平台期转评审团的下游缺口）：0.70-0.85 主平台带课题
"逃生阀晋级→reject_lean→人工退回"循环的主体，自动优化边际收益趋零，
需要**脱离常规 writer-critic 循环**的多角色深度修改后才能定稿。

评审团模式演进（v6.10.55 用户指令）：评审团由协作引擎**直接亲审**——
不调 hermes agent、不调外部 LLM。五步流程与纪律见
`.hermes/skills/quality-review/SKILL.md` 第五节。本脚本保留为：
    - --status/--finalize/--dry-run 仍可用；
    - --run 的 agent 编排路径保留但默认不使用（引擎亲审在会话内完成，
      产物同落 06_panel/，下游 clear_panel_request 兼容）。

用法示例：
    python3 scripts/panel_review.py --status                    # 查看队列
    python3 scripts/panel_review.py --run PID                   # 跑一个课题
    python3 scripts/panel_review.py --run-all                   # 跑全部
    python3 scripts/panel_review.py --finalize PID              # 人工复核后收尾

规范：仅标准库；中文 docstring；路径经 paths 推导。
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import time
from pathlib import Path
from typing import Any, Dict, List, Optional

_SCRIPTS_DIR = Path(__file__).resolve().parent
if str(_SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(_SCRIPTS_DIR))

from common import file_lock, now_utc  # noqa: E402
from paths import PROJECT_ROOT  # noqa: E402

try:
    from logger import get_logger
    _log = get_logger("panel_review")
except Exception:  # pragma: no cover
    _log = None

PANEL_DIRNAME = "06_panel"
"""评审团产物目录（proposal 内，与 05_review 常规评审分离）。"""

PANEL_TIMEOUT = 600
"""单个评审角色的 hermes 超时（秒）。"""

ROLES = ["researcher", "critic", "reviewer"]
"""评审团角色：科学内容 / 红线表达 / 整体一致性。"""


# ─────────────────────────────────────────────
# 队列
# ─────────────────────────────────────────────

def panel_queue() -> List[Dict[str, Any]]:
    """返回需要评审团处理的课题清单。

    v7.1.8: 同时覆盖 pending_review（旧路径，已完成一轮后人工提交）和
    optimizing+panel_review_requested（v7.1.8 r3 触发路径，未进入
    pending_review 但调度已让位）。两类按 panel_flag + critical/high
    排序：pending_review 优先（已脱圈定稿级），其次 optimizing 触发
    的（评审团路径但还在循环内）。
    """
    lc_path = PROJECT_ROOT / "research_proposals" / "_lifecycle.json"
    data = json.loads(lc_path.read_text(encoding="utf-8"))
    out = []
    for pid, p in data.get("proposals", {}).items():
        status = p.get("status")
        # 路径 1：pending_review（人工已收尾，评审团做最终复核/补修改）
        # 路径 2：optimizing + panel_review_requested（v7.1.8 r3 自动触发）
        in_pending = status == "pending_review"
        in_panel_trigger = (
            status == "optimizing"
            and p.get("panel_review_requested")
        )
        if not (in_pending or in_panel_trigger):
            continue
        issues = [
            e for e in (p.get("open_critical_issues") or [])
            if isinstance(e, dict) and e.get("round_resolved") is None and not e.get("stale")
        ]
        # v7.1.8: 路径 2 即使无历史未解决问题也要入队（r3 触发本身就是
        # 评审信号），允许评审团主动做质量提升型深度修改；路径 1 必须有
        # 未解决问题才入队（避免对已干净的课题重复跑）。
        if not issues and not in_panel_trigger:
            continue
        # v7.1.8: 区分触发原因（report 字段）
        trigger_reason = p.get("panel_review_reason", "")
        if in_panel_trigger and "r3 触发" in trigger_reason:
            trigger = "r3_auto"
        elif in_panel_trigger:
            trigger = "platform_band"
        else:
            trigger = "manual_submit"
        out.append({
            "proposal_id": pid,
            "status": status,
            "last_score": p.get("last_score"),
            "open_issues": len(issues),
            "critical": sum(1 for e in issues if (e.get("severity") or "").lower() == "critical"),
            "high": sum(1 for e in issues if (e.get("severity") or "").lower() == "high"),
            "panel_flag": bool(p.get("panel_review_requested")),
            "trigger": trigger,
            "trigger_reason": trigger_reason[:200],
            "panel_requested_at": p.get("panel_requested_at", ""),
            "rounds": p.get("optimization_rounds", 0),
        })
    # 排序：pending_review 优先（status="pending_review" 排前），其次
    # panel_flag=True 的 optimizing，再按 critical/high 倒序
    def _sort_key(x):
        status_priority = 0 if x["status"] == "pending_review" else 1
        panel_priority = 0 if x["panel_flag"] else 1
        return (status_priority, panel_priority, -x["critical"], -x["high"])
    out.sort(key=_sort_key)
    return out


def _proposal_dir(proposal_id: str) -> Optional[Path]:
    for stage in ("pending_review", "optimizing", "drafts"):
        d = PROJECT_ROOT / "research_proposals" / stage / proposal_id
        if d.exists():
            return d
    return None


# ─────────────────────────────────────────────
# 问题清单构建（评审团的靶子）
# ─────────────────────────────────────────────

def _load_open_issues(proposal_id: str) -> List[Dict[str, Any]]:
    lc_path = PROJECT_ROOT / "research_proposals" / "_lifecycle.json"
    data = json.loads(lc_path.read_text(encoding="utf-8"))
    p = data.get("proposals", {}).get(proposal_id, {})
    return [
        e for e in (p.get("open_critical_issues") or [])
        if isinstance(e, dict) and e.get("round_resolved") is None and not e.get("stale")
    ]


def _build_issue_block(issues: List[Dict[str, Any]]) -> str:
    lines = []
    for i, e in enumerate(issues, 1):
        sev = (e.get("severity") or "high").upper()
        desc = str(e.get("description", ""))[:400]
        lines.append(f"{i}. [{sev}] {desc}")
    return "\n".join(lines)


# ─────────────────────────────────────────────
# hermes 调用
# ─────────────────────────────────────────────

def _run_hermes(role: str, prompt: str, timeout: int = PANEL_TIMEOUT) -> Optional[str]:
    """调 hermes profile；429/失败时降级 llm_gateway 直连（v6.10.46）。

    hermes agent loop 的 MiniMax 每周配额耗尽时（实测 429），复核类任务
    降级走 llm_gateway（kimi/glm 链），保证评审团流程不被配额卡死。
    """
    try:
        from hermes_memory import _run_hermes_agent
        r = _run_hermes_agent(role, prompt, timeout=timeout)
        if r.get("success") and (r.get("output") or "").strip():
            return r["output"]
        err = str(r.get("error", ""))
        if _log and err:
            _log.warning("[panel] hermes %s 失败: %s", role, err[:80])
    except Exception as e:
        if _log:
            _log.warning("[panel] hermes %s 调用失败: %s", role, e)
    # 降级：llm_gateway 直连（kimi 优先，避开 MiniMax 配额）
    try:
        from llm_gateway import llm_complete
        system = f"你是评审团成员（{role} 角色）。严格按用户指令输出。"
        ok, text, meta = llm_complete(system, prompt, timeout=timeout, prefer="panel")
        if ok and text.strip():
            if _log:
                _log.info("[panel] %s 降级 llm_gateway 成功 provider=%s", role, meta.get("provider"))
            return text
    except Exception as e:
        if _log:
            _log.warning("[panel] llm_gateway 降级也失败: %s", e)
    return None


# ─────────────────────────────────────────────
# 三阶段执行
# ─────────────────────────────────────────────

def _role_skill_block(role: str) -> str:
    """v7.0.4: 按角色注入 skill 标准（评审团与常规链路共用真相源）。

    reviewer → quality-review 一节（四维锚点）+ 四节（评审纪律）；
    critic → nsfc-writing 十节（critic 检查项，风格维度扣分依据）；
    researcher 不注入（科学内容核查无对应 skill 节）。fail-open。
    """
    try:
        from skill_loader import inject_block
        if role == "reviewer":
            return inject_block(
                "quality-review", ["一、四维锚点评审法", "四、评审纪律"],
                note="评审标准")
        if role == "critic":
            return inject_block(
                "nsfc-writing", ["十、critic 检查项"],
                note="风格红线扣分依据")
    except Exception:
        pass
    return ""


def _role_review_prompt(role: str, proposal_id: str, prop_dir: Path,
                        issue_block: str) -> str:
    sections = ["rationale", "content", "scheme", "full_review", "references"]
    sec_files = "\n".join(
        f"- {prop_dir}/04_proposal/sections/{s}.md" for s in sections)
    role_brief = {
        "researcher": "科学内容审稿人：核查科学论证的准确性、文献引用真实性（抽查 DOI/arXiv 元数据）、方法与结论的支撑度。不要评论文风。",
        "critic": "表达红线审稿人：核查超长句、自引用、模板句式、冗余修饰等 AI 写作模式与叙事红线。不重复科学性判断。",
        "reviewer": "评审标准审稿人：对照 NSFC 面上项目评审要点（科学问题聚焦、指标口径一致、方案-指标闭环、国内现状表述），给出修改优先级。",
    }[role]
    out_file = f"{prop_dir}/{PANEL_DIRNAME}/panel-{role}-findings.md"
    return (
        f"你是评审团成员，对申请书做**定点核查**（不是全量重评审）。\n\n"
        f"【你的角色】{role_brief}\n\n"
        f"{_role_skill_block(role)}\n"
        f"【课题】{proposal_id}\n"
        f"【章节文件】\n{sec_files}\n\n"
        f"【历史遗留问题清单（核查靶子，逐条核对当前文本是否仍存在）】\n{issue_block}\n\n"
        f"【任务】\n"
        f"1. 逐条核对上述问题：仍存在（引用当前文本行）→ 已解决（说明依据）。\n"
        f"2. 核查过程中发现的**同类新问题**一并列出（不超过 5 条，避免范围膨胀）。\n"
        f"3. 每条给出可执行的修改建议（含归属章节）。\n\n"
        f"【输出】写入 {out_file}，格式：\n"
        f"# 评审团定点核查（{role}）\n\n"
        f"## 遗留问题核对\n| # | 状态 | 当前文本证据 | 修改建议 |\n\n"
        f"## 新发现问题\n（无则写'无'）\n\n"
        f"## 汇总\n待修/已解决条数按核对结果填写"
    )


def run_panel(proposal_id: str, dry_run: bool = False) -> Dict[str, Any]:
    """对一个课题执行完整评审团流程。"""
    prop_dir = _proposal_dir(proposal_id)
    if not prop_dir:
        return {"success": False, "error": f"课题目录不存在: {proposal_id}"}
    panel_dir = prop_dir / PANEL_DIRNAME
    panel_dir.mkdir(parents=True, exist_ok=True)

    issues = _load_open_issues(proposal_id)
    if not issues:
        return {"success": True, "message": "无未解决问题，无需评审团", "proposal_id": proposal_id}
    issue_block = _build_issue_block(issues)
    result: Dict[str, Any] = {"proposal_id": proposal_id, "issues": len(issues),
                              "stages": {}}

    # ── 阶段 A：三角色独立评审 ──
    findings = {}
    for role in ROLES:
        out_file = panel_dir / f"panel-{role}-findings.md"
        if out_file.exists() and out_file.stat().st_size > 500:
            findings[role] = out_file.read_text(encoding="utf-8")
            result["stages"][f"review_{role}"] = "cached"
            continue
        if dry_run:
            result["stages"][f"review_{role}"] = "dry_run"
            continue
        t0 = time.time()
        out = _run_hermes(role, _role_review_prompt(role, proposal_id, prop_dir, issue_block),
                          timeout=PANEL_TIMEOUT)
        if out:
            out_file.write_text(out, encoding="utf-8")
            findings[role] = out
            result["stages"][f"review_{role}"] = f"ok({time.time()-t0:.0f}s)"
        else:
            result["stages"][f"review_{role}"] = "failed"
    if not dry_run and len(findings) < 2:
        result["success"] = False
        result["error"] = "独立评审完成数 <2，中止（避免单角色偏见）"
        return result

    if dry_run:
        result["success"] = True
        return result

    # ── 阶段 B：writer 一次性深度修改 ──
    combined = "\n\n---\n\n".join(
        f"## {role} 核查发现\n{findings[role]}" for role, f in findings.items() if f)
    sections = ["rationale", "content", "scheme", "full_review", "references"]
    sec_list = "\n".join(f"- {prop_dir}/04_proposal/sections/{s}.md" for s in sections)
    mod_report = panel_dir / "panel-writer-modification-report.md"
    writer_prompt = (
        f"你是评审团修改执行者。以下是一份申请书的多角色定点核查发现，"
        f"请做**一次性深度修改**并输出修改报告。\n\n"
        f"【课题】{proposal_id}\n【章节文件】\n{sec_list}\n\n"
        f"【核查发现汇总】\n{combined[:20000]}\n\n"
        f"【修改要求】\n"
        f"1. 逐条处置：直接编辑对应章节文件修复（critical/high 必修；"
        f"medium/low 酌情；不适用的标注理由）。\n"
        f"2. 数值/引用类修改必须以核实过的来源为准，禁止凭记忆改写。\n"
        f"3. 修完后把修改报告写入 {mod_report}，格式：\n"
        f"# 评审团深度修改报告\n\n"
        f"| # | 问题 | 处置 | 修改位置 | 说明 |\n"
        f"（处置取值：已修 / 部分修改 / 不适用+理由）"
    )
    t0 = time.time()
    # v6.10.46: 产物缓存——修改报告已完整（>3KB 且非错误残留）则跳过 writer
    # （429 中断后重试时避免重复消耗 15 分钟 writer 调用）
    cached_report = (mod_report.exists() and mod_report.stat().st_size > 3000
                     and "HTTP 429" not in mod_report.read_text(encoding="utf-8", errors="ignore")[:200])
    if cached_report:
        result["stages"]["writer"] = "cached"
    else:
        wout = _run_hermes("writer", writer_prompt, timeout=900)
        if wout:
            if not mod_report.exists() or mod_report.stat().st_size < 300:
                mod_report.write_text(wout, encoding="utf-8")
            result["stages"]["writer"] = f"ok({time.time()-t0:.0f}s)"
        else:
            result["stages"]["writer"] = "failed"
            result["success"] = False
            result["error"] = "writer 深度修改失败"
            return result

    # ── 阶段 C：critic 收尾复核（只验清单） ──
    verify_file = panel_dir / "panel-verify-report.md"
    verify_prompt = (
        f"你是评审团收尾复核员。对照问题清单核查修改后的申请书（只验清单，不做全量评审）。\n\n"
        f"【章节文件】\n{sec_list}\n\n"
        f"【原问题清单】\n{issue_block[:12000]}\n\n"
        f"【修改报告】\n{(mod_report.read_text(encoding='utf-8') if mod_report.exists() else '（缺失）')[:6000]}\n\n"
        f"【输出】写入 {verify_file}：逐条判定 已解决/部分/未解决 + 文本证据；"
        f"末尾给总结行：`复核结论: 通过`（全部解决或带合理豁免）或 `复核结论: 需返工`（critical 未解决）。"
    )
    vout = _run_hermes("critic", verify_prompt, timeout=PANEL_TIMEOUT)
    if vout:
        verify_file.write_text(vout, encoding="utf-8")
    elif verify_file.exists() and "HTTP 429" in verify_file.read_text(encoding="utf-8", errors="ignore"):
        result["stages"]["verify"] = "verify_failed_429"
        result["success"] = False
        result["error"] = "收尾复核因 429 失败（writer 修改已保留，重跑将直接进入复核）"
        return result
    verdict = "通过" if (vout and "复核结论: 通过" in vout) else "需返工"
    result["stages"]["verify"] = verdict
    result["success"] = True
    result["verdict"] = verdict

    # 通过 → 清除 panel 标志恢复自动循环 + 重置评审周期
    # v7.1.8: 必须调用 reset_panel_cycle（不调的话 r3 触发条件立即又满足，
    # 评审团完成后立刻又触发一次评审团，浪费 LLM）。reset_panel_cycle
    # 标记 panel_review_completed_for_round=rounds，让下一轮 r3 再次触发
    # 需要 reset（reset 由新一轮的 lifecycle 重置或新一轮 r3 时配合清）。
    # 注意：当前 clear_panel_request 内部已记录 panel_review_completed_for_round
    # 为当前 rounds，所以新一轮 r3 触发条件已天然阻断（除非用户主动重置
    # rounds 或外部调用 reset_panel_cycle 解除标志）。这里同时调用
    # reset_panel_cycle 是为"立即重新进入下一轮评审周期"准备的接口。
    if verdict == "通过":
        try:
            from proposal_lifecycle import ProposalLifecycle
            lc = ProposalLifecycle()
            clear_r = lc.clear_panel_request(proposal_id, reason="评审团复核通过")
            result["panel_cleared"] = clear_r.get("success", False)
            # v7.1.8: 如果触发原因包含 "r3 触发"，自动调用 reset_panel_cycle
            # 允许下一轮评审周期（r6 → r9 节奏）继续触发；其它来源（平台带）
            # 保持原状态，由人工决定何时进入下一周期
            prop_state_after = lc._get_proposal_state(proposal_id)
            trigger_reason = (prop_state_after or {}).get("panel_review_clear_reason", "")
            # 注意：clear_panel_request 已把 reason 写到 panel_review_clear_reason
            # 这里改读 panel_review_reason 的历史（保存前的）
            history = (prop_state_after or {}).get("history", [])
            for h in reversed(history):
                if h.get("event") == "panel_requested":
                    trigger_reason = h.get("reason", "")
                    break
            # 简化判断：clear_panel_request 后直接调用 reset_panel_cycle（幂等，
            # 标志清除后无副作用），保证下一轮评审周期可再次触发 r3
            reset_r = lc.reset_panel_cycle(proposal_id, reason="评审团完成后自动重置评审周期")
            result["panel_cycle_reset"] = reset_r.get("success", False)
        except Exception as e:
            result["panel_cleared"] = False
            result["clear_error"] = str(e)[:100]
    return result


def _self_check() -> None:
    q = panel_queue()
    assert isinstance(q, list)
    d = _proposal_dir("nonexistent-xyz")
    assert d is None
    print("✓ panel_review 自检通过")


def main() -> None:
    parser = argparse.ArgumentParser(description="评审团模式深度修改")
    parser.add_argument("--status", action="store_true", help="查看队列")
    parser.add_argument("--run", metavar="PID", help="跑一个课题")
    parser.add_argument("--run-all", action="store_true", help="跑全部队列")
    parser.add_argument("--finalize", metavar="PID", help="人工复核后强制收尾（清标志）")
    parser.add_argument("--dry-run", action="store_true", help="预览不调 LLM")
    parser.add_argument("--reason", default="人工确认收尾", help="--finalize 理由")
    parser.add_argument("--self-check", action="store_true", help="自检")
    args = parser.parse_args()

    if args.self_check:
        _self_check()
        return
    if args.status:
        q = panel_queue()
        print(f"评审团队列 {len(q)} 个：")
        for e in q:
            print(f"  {e['proposal_id'][:48]} score={e['last_score']} "
                  f"critical={e['critical']} high={e['high']} "
                  f"panel_flag={e['panel_flag']}")
        return
    if args.finalize:
        from proposal_lifecycle import ProposalLifecycle
        lc = ProposalLifecycle()
        clear_r = lc.clear_panel_request(args.finalize, reason=args.reason)
        # v7.1.8: 人工 finalize 同步重置评审周期，允许下一轮 r3 再次触发
        reset_r = lc.reset_panel_cycle(args.finalize, reason=f"finalize: {args.reason}")
        print(json.dumps({
            "clear": clear_r,
            "reset": reset_r,
        }, ensure_ascii=False))
        return
    if args.run:
        r = run_panel(args.run, dry_run=args.dry_run)
        print(json.dumps(r, ensure_ascii=False, indent=1))
        return
    if args.run_all:
        for e in panel_queue():
            print(f"=== {e['proposal_id']} ===", flush=True)
            r = run_panel(e["proposal_id"], dry_run=args.dry_run)
            print(json.dumps(r, ensure_ascii=False), flush=True)
        return
    parser.print_help()


if __name__ == "__main__":
    main()

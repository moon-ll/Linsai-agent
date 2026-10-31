#!/usr/bin/env python3
"""panel_review — 评审团模式深度修改（v6.10.46）。

背景（v6.10.14 平台期转评审团的下游缺口）：0.70-0.85 主平台带课题
"逃生阀晋级→reject_lean→人工退回"循环的主体，自动优化边际收益趋零，
需要**脱离常规 writer-critic 循环**的多角色深度修改后才能定稿。

双通道定位（v7.2.77 用户裁决，收敛 v6.10.55 与 v7.2.57 的语义冲突）：
本脚本的 agent 编排路径是评审团**无人值守正轨**（cron lc-panel-review
每日 10:00 消费队列）；引擎亲审降为会话人工模式（硬骨头/用户明示）。
五步流程与评审标准单一真相源见
`.hermes/skills/quality-review/SKILL.md` 第五~七节——本脚本只做流程
编排，三角色职责/findings 输出契约（六节）、writer 修改纪律/verify
判定格式（七节）均经 skill_loader 注入。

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
# v7.2.0 评审团通过自动晋级 + 7 天否决窗口
# ─────────────────────────────────────────────
PANEL_AUTO_ADOPT_WINDOW_DAYS = 7
"""评审团复核通过晋级 pending_review 后，人工否决窗口（天）。

窗口期满未被否决 → 自动 archive（等价人工审查通过的推定形式：
评审团为引擎亲审模式 v6.10.55，复核通过即深度审查完成；窗口
保护期允许用户 veto 回退）。"""

PANEL_AUTO_ADOPT_CONFIG_PATH = PROJECT_ROOT / "memory" / "config" / "panel-auto-adopt.json"


def _panel_auto_adopt_config() -> Dict[str, Any]:
    """读取自动采纳配置（fail-open；文件缺失用默认值）。

    { "enabled": true, "window_days": 7 }
    """
    try:
        from common import load_json
        cfg = load_json(PANEL_AUTO_ADOPT_CONFIG_PATH, default={})
        return {
            "enabled": cfg.get("enabled", True),
            "window_days": cfg.get("window_days", PANEL_AUTO_ADOPT_WINDOW_DAYS),
        }
    except Exception:
        return {"enabled": True, "window_days": PANEL_AUTO_ADOPT_WINDOW_DAYS}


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

    v7.2.77: role_brief/findings 输出契约沉淀至 quality-review 六节、
    修改纪律沉淀至七节——脚本不再硬编码评审方法论。注入矩阵：
    researcher → 四节（评审纪律）+ 六节（职责/契约）；
    critic → 同 researcher + nsfc-writing 十节（风格红线）；
    reviewer → 一节（四维锚点）+ 一之二（v7.2.17 校准纪律，意见映射
    编号/已修复项不重复扣分同样约束评审团）+ 四节 + 六节。fail-open。
    """
    try:
        from skill_loader import inject_block
        _qr = ["四、评审纪律", "六、评审团角色与findings契约"]
        if role == "researcher":
            return inject_block("quality-review", _qr,
                                note="评审纪律与角色职责/输出契约")
        if role == "critic":
            return inject_block("quality-review", _qr,
                                note="评审纪律与角色职责/输出契约"
                                ) + inject_block(
                "nsfc-writing", ["十、critic 检查项"],
                note="风格红线扣分依据")
        if role == "reviewer":
            return inject_block(
                "quality-review",
                ["一、四维锚点评审法", "一之二、分数锚点校准纪律"] + _qr,
                note="评审标准")
    except Exception:
        pass
    return ""


def _role_review_prompt(role: str, proposal_id: str, prop_dir: Path,
                        issue_block: str) -> str:
    sections = ["rationale", "content", "scheme", "full_review", "references"]
    sec_files = "\n".join(
        f"- {prop_dir}/04_proposal/sections/{s}.md" for s in sections)
    out_file = f"{prop_dir}/{PANEL_DIRNAME}/panel-{role}-findings.md"
    return (
        f"你是评审团成员，对申请书做**定点核查**（不是全量重评审）。\n\n"
        f"【你的角色】{role}——职责边界以下方 skill 注入块·「三角色定点"
        f"核查职责」中 {role} 条目为准：只负责该条目范围，不越界"
        f"（researcher 不评文风；critic 不重复科学性判断；reviewer 给"
        f"修改优先级）；输出格式按 skill 注入块·「findings 输出契约」。\n\n"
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
        f"## 新发现问题\n（无则写'无'；有条目按 skill 注入块·findings 输出契约的表格行格式）\n\n"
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
    # v7.2.77: 修改纪律沉淀至 quality-review 七节（引用三源对照零容忍
    # 红线/口径表一致/处置取值/异源纪律），脚本只注入不再硬编码。
    writer_skill = ""
    try:
        from skill_loader import inject_block as _ib
        writer_skill = _ib("quality-review", ["七、评审团修改与复核纪律"],
                           note="修改纪律（强制执行）")
    except Exception:
        pass
    writer_prompt = (
        f"你是评审团修改执行者。以下是一份申请书的多角色定点核查发现，"
        f"请做**一次性深度修改**并输出修改报告。\n\n"
        f"【课题】{proposal_id}\n【章节文件】\n{sec_list}\n\n"
        f"{writer_skill}\n"
        f"【核查发现汇总】\n{combined[:20000]}\n\n"
        f"【执行】逐条处置核查发现（critical/high 必修），直接编辑对应"
        f"章节文件修复；修完后把修改报告写入 {mod_report}（逐条记录"
        f"格式见上方 skill 注入块·writer 深度修改纪律）。"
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
    # v7.2.77: 复核判定格式沉淀至七节；一之二（v7.2.17）的意见映射
    # 编号/已修复项不重复扣分纪律同步约束收尾复核。
    verify_skill = ""
    try:
        from skill_loader import inject_block as _vb
        verify_skill = _vb("quality-review",
                           ["一之二、分数锚点校准纪律", "七、评审团修改与复核纪律"],
                           note="收尾复核判定纪律（强制执行）")
    except Exception:
        pass
    verify_prompt = (
        f"你是评审团收尾复核员。对照问题清单核查修改后的申请书（只验清单，不做全量评审）。\n\n"
        f"【章节文件】\n{sec_list}\n\n"
        f"{verify_skill}\n"
        f"【原问题清单】\n{issue_block[:12000]}\n\n"
        f"【修改报告】\n{(mod_report.read_text(encoding='utf-8') if mod_report.exists() else '（缺失）')[:6000]}\n\n"
        f"【输出】写入 {verify_file}：逐条判定 已解决/部分/未解决 + 文本证据"
        f"（以修改后的磁盘文本为准，已修复项不重复计为未解决）；"
        f"末行给总结行：`复核结论: 通过`（全部解决或带合理豁免）或 "
        f"`复核结论: 需返工`（任一 critical 未解决，判定标准见 skill 注入块）。"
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
            reset_r = lc.reset_panel_cycle(proposal_id, reason="评审团完成后自动重置评审周期")
            result["panel_cycle_reset"] = reset_r.get("success", False)

            # v7.2.0: 评审团通过 → 自动晋级 pending_review + 决策包 + 7 天否决窗口。
            # 背景：v6.10.3 起"0.85 分数晋级"结构性不可达（monitor 实测上限 0.81），
            # 评审团通过后若无晋级通道，课题会继续在 optimizing 空转到 r8 逃生阀
            # 再被退回——3 个月仅 1 个 archived 的主因。评审团通过即深度审查完成
            # （引擎亲审 v6.10.55），晋级 pending_review 并开启否决窗口，期满自动
            # 归档。守卫：dossier 预审非 reject_lean（reject_lean = 存在未解决高危，
            # 留在 optimizing 继续改）。
            try:
                prop_state_now = lc._get_proposal_state(proposal_id) or {}
                if prop_state_now.get("status") == "optimizing":
                    cfg = _panel_auto_adopt_config()
                    if cfg.get("enabled", True):
                        # 晋级前守卫（零 LLM）——存在未解决高危不晋级
                        if _has_unresolved_critical(prop_state_now):
                            result["auto_promote"] = "skipped_unresolved_critical"
                            result["auto_promote_reason"] = "存在未解决 high/critical 问题，留在 optimizing 继续改"
                            if _log:
                                _log.info(
                                    f"[{proposal_id}] 评审团通过但存在未解决高危，"
                                    f"不自动晋级（留在 optimizing 继续改）"
                                )
                        else:
                            tr = lc.transition(
                                proposal_id, "pending_review",
                                reason="评审团复核通过自动晋级（v7.2.0 否决窗口开启）",
                            )
                            result["auto_promote"] = "pending_review" if tr.get("success") else f"failed: {tr.get('error', '')[:80]}"
                            if tr.get("success"):
                                # 晋级后生成验收决策包 + 记录窗口起点（目录已移动，
                                # find_proposal_dir 解析新位置）
                                from review_dossier import generate_review_dossier
                                gen = generate_review_dossier(proposal_id)
                                fresh = lc._get_proposal_state(proposal_id) or {}
                                fresh["panel_auto_adopt_at"] = now_utc()
                                fresh["panel_auto_adopt_window_days"] = cfg.get("window_days", PANEL_AUTO_ADOPT_WINDOW_DAYS)
                                fresh.pop("panel_adopt_vetoed", None)
                                lc._set_proposal_state(proposal_id, fresh)
                                result["dossier_generated"] = bool(gen.get("success"))
                                if _log:
                                    _log.info(
                                        f"[{proposal_id}] 评审团通过自动晋级 pending_review，"
                                        f"{cfg.get('window_days', 7)} 天否决窗口开启"
                                    )
            except Exception as e:
                result["auto_promote"] = f"error: {str(e)[:80]}"
                if _log:
                    _log.warning(f"[{proposal_id}] 自动晋级失败（不影响评审团结果）: {e}")
        except Exception as e:
            result["panel_cleared"] = False
            result["clear_error"] = str(e)[:100]
    return result


def _has_unresolved_critical(prop_state: Dict[str, Any]) -> bool:
    """v7.2.0: 评审团通道晋级守卫——存在未解决 high/critical 问题即拦截。

    不复用 compute_pre_review 的完整 verdict：其"通过模块数 <= 2 →
    reject_lean"依赖 score_history 完整性，评审团触发的课题若 history
    被重置过（人工退回归零）会被永久误挡。评审团通过本身即深度审查
    完成，只需硬伤（未解决高危）拦截。
    """
    for e in (prop_state.get("open_critical_issues") or []):
        if not isinstance(e, dict):
            continue
        if e.get("round_resolved") is None and not e.get("stale"):
            if str(e.get("severity", "")).lower() in ("critical", "high"):
                return True
    return False


def check_auto_adopt_windows(lifecycle=None) -> Dict[str, Any]:
    """v7.2.0: 扫描 pending_review 课题，评审团否决窗口期满自动归档。

    条件：panel_auto_adopt_at 存在 + 未被否决（panel_adopt_vetoed）+
    elapsed >= window_days + dossier 预审非 reject_lean。
    动作：archive_proposal（verdict=panel_auto_adopt，走既有归档链
    ——目录移动 + _archive-meta + 知识库纳入）。
    幂等：已 archived 的课题不在扫描范围。挂 lc-daily-orchestrate。
    """
    if lifecycle is None:
        from proposal_lifecycle import ProposalLifecycle
        lifecycle = ProposalLifecycle()
    cfg = _panel_auto_adopt_config()
    if not cfg.get("enabled", True):
        return {"success": True, "skipped": "disabled", "archived": []}

    archived: List[str] = []
    skipped: List[Dict[str, Any]] = []
    try:
        from datetime import datetime, timezone
        for p in lifecycle.list_by_status("pending_review"):
            pid = p["proposal_id"]
            ps = lifecycle._get_proposal_state(pid) or {}
            started = ps.get("panel_auto_adopt_at", "")
            if not started:
                continue  # 常规晋级（非评审团通道），走人工审核不变
            if ps.get("panel_adopt_vetoed"):
                skipped.append({"proposal_id": pid, "reason": "vetoed"})
                continue
            try:
                start_dt = datetime.fromisoformat(started.replace("Z", "+00:00"))
            except Exception:
                skipped.append({"proposal_id": pid, "reason": "bad_timestamp"})
                continue
            window_days = ps.get("panel_auto_adopt_window_days", cfg.get("window_days", PANEL_AUTO_ADOPT_WINDOW_DAYS))
            elapsed_days = (datetime.now(timezone.utc) - start_dt).total_seconds() / 86400.0
            if elapsed_days < window_days:
                skipped.append({
                    "proposal_id": pid,
                    "reason": "in_window",
                    "remaining_days": round(window_days - elapsed_days, 1),
                })
                continue
            # 窗口期满：终检未解决高危（窗口期内可能新增问题）
            if _has_unresolved_critical(ps):
                # 撤销窗口标记，回人工通道
                ps.pop("panel_auto_adopt_at", None)
                lifecycle._set_proposal_state(pid, ps)
                skipped.append({"proposal_id": pid, "reason": "unresolved_critical_at_expiry"})
                if _log:
                    _log.warning(f"[{pid}] 否决窗口期满但存在未解决高危，转人工审核")
                continue
            r = lifecycle.archive_proposal(
                pid,
                "评审团通过 7 天否决窗口期满自动采纳（v7.2.0）",
                "panel_auto_adopt",
            )
            if r.get("success"):
                archived.append(pid)
                # 采纳审计
                try:
                    fresh = lifecycle._get_proposal_state(pid) or {}
                    if fresh.get("review_dossier"):
                        fresh["review_dossier"]["adopted_at"] = now_utc()
                        fresh["review_dossier"]["adopted_via"] = "panel_window_expiry"
                        lifecycle._set_proposal_state(pid, fresh)
                except Exception:
                    pass
                if _log:
                    _log.info(f"[{pid}] 否决窗口期满自动归档（panel_auto_adopt）")
            else:
                skipped.append({"proposal_id": pid, "reason": f"archive_failed: {str(r.get('error', ''))[:80]}"})
    except Exception as e:
        return {"success": False, "error": str(e)[:200], "archived": archived, "skipped": skipped}
    return {"success": True, "archived": archived, "skipped": skipped}


def veto_auto_adopt(proposal_id: str, reason: str = "") -> Dict[str, Any]:
    """v7.2.0: 人工否决评审团自动采纳（窗口期内调用，阻止自动归档）。

    否决后课题留在 pending_review 走常规人工审核；再次跑评审团可通过时
    会重开新窗口。
    """
    from proposal_lifecycle import ProposalLifecycle
    lc = ProposalLifecycle()
    ps = lc._get_proposal_state(proposal_id)
    if not ps:
        return {"success": False, "error": f"proposal 未注册: {proposal_id}"}
    if ps.get("status") != "pending_review":
        return {"success": False, "error": f"课题不在 pending_review（当前 {ps.get('status')}）"}
    if not ps.get("panel_auto_adopt_at"):
        return {"success": False, "error": "该课题非评审团自动晋级通道（无窗口）"}
    with file_lock(f"proposal-{proposal_id}"):
        fresh = lc._get_proposal_state(proposal_id) or {}
        fresh["panel_adopt_vetoed"] = True
        fresh["panel_adopt_vetoed_at"] = now_utc()
        fresh["panel_adopt_veto_reason"] = reason[:200]
        fresh["updated_at"] = now_utc()
        lc._set_proposal_state(proposal_id, fresh)
    if _log:
        _log.info(f"[{proposal_id}] 评审团自动采纳被人工否决: {reason[:80]}")
    return {"success": True, "proposal_id": proposal_id, "vetoed_at": now_utc()}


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
    parser.add_argument("--auto-adopt-scan", action="store_true",
                        help="v7.2.0 扫描否决窗口期满课题自动归档（挂 lc-daily-orchestrate）")
    parser.add_argument("--veto", metavar="PID",
                        help="v7.2.0 人工否决评审团自动采纳（窗口期内阻止自动归档）")
    parser.add_argument("--self-check", action="store_true", help="自检")
    args = parser.parse_args()

    if args.self_check:
        _self_check()
        return
    if args.auto_adopt_scan:
        r = check_auto_adopt_windows()
        print(json.dumps(r, ensure_ascii=False, indent=1))
        return
    if args.veto:
        r = veto_auto_adopt(args.veto, reason=args.reason)
        print(json.dumps(r, ensure_ascii=False))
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
            # v7.2.57: 逐课题容错——单课题评审中途异常不得中断队列其余
            # 课题（cron 宿主 lc-panel-review 无人值守消费，中断即复现
            # P0-1"标志积压无消费者"形态）
            try:
                r = run_panel(e["proposal_id"], dry_run=args.dry_run)
                print(json.dumps(r, ensure_ascii=False), flush=True)
            except Exception as exc:  # noqa: BLE001
                print(json.dumps({
                    "success": False,
                    "proposal_id": e["proposal_id"],
                    "error": f"评审团运行异常（跳过继续队列）: {exc}",
                }, ensure_ascii=False), flush=True)
        return
    parser.print_help()


if __name__ == "__main__":
    main()

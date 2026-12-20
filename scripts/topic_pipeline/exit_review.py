# -*- coding: utf-8 -*-
"""课题启动包管线（v8）——出口审核与优化队列（v8.0.208）。

用户裁决 2026-12-03：「agent 仲裁作为出口前的审核，不达标则随意见退回，由自动优化继续修改。」
「仲裁 agent 只管仲裁，退回后加入优化队列。」

    机械十三项全过 → 出口仲裁（判官只判：读、打分、出意见；不改任何产物）
        pass         → 晋级 ready
        weak / fail  → 退回 = 入优化队列（意见 arbitral_gaps、入队时间 optimize_queued_at）
        未判         → 暂不晋级，下次运行重试（没有意见可改）
    优化队列（自动优化，fix_until_pass 的 ③）：每轮 = 带意见重研方案 → 重组装 → 复检 → 再送审
        pass         → 出队；仍退回 → 留在队列，计次 +1；计满 arbitral_repair_limit → needs_human

每日 worker 与 `--repair` 共用同一个函数，只是预算不同：
    daily._run_daily              → 每个包每次运行至多 1 轮优化（在每日配额内）
    cli._repair_one / _refine_one → 一次把该包的队列清空（至多 arbitral_repair_limit 轮）
机械缺口（①）仍是「修 → 重组装 → 复检」的循环，至多 MAX_CYCLES 轮——那不是仲裁的事。
稿子没改过时沿用记录在案的结论（acceptance.recorded_arbitration），不重复调判官。

门关着（回归保险丝 / workbench.json 的 arbitral_gate=false）时没有判官可依赖：只把记录在案的
未解决意见修一轮就停，不复仲裁——下一轮由人用 `--arbitrate` 复核。

用法示例：
    cd scripts && python3 -m topic_pipeline.exit_review    # 自检
"""
from __future__ import annotations

import re
from pathlib import Path
from typing import Any, Dict, Optional, Tuple

from . import acceptance, assemble, gap_repair, state
from .card import append_card_event
from .wall_budget import REPAIR_ROUND_S

#: 机械缺口「检查 → 修」每次运行至多几轮
MAX_CYCLES = 6


def gate_on(gate: Optional[bool] = None) -> bool:
    from . import arbiter
    return arbiter.exit_gate_on(gate)


def arbitrate_into(topic_id: str, chk: Dict[str, Any], gate: Optional[bool] = None,
                   llm_fn: Optional[Any] = None, dry_run: bool = False) -> Dict[str, Any]:
    """给一次自检结果补上仲裁结论。

    check_topic 只在 kickoff 包晋级前过仲裁门；已经晋级（ready）的包文本改过之后、或记录在案的
    仲裁意见没清，由这里送审并把结论挂到 chk 上（returned / held / verdict.arbitration）。
    门关着时原样返回。
    """
    if not gate_on(gate):
        return chk
    chk = dict(chk or {})
    v = dict(chk.get("verdict") or {})
    chk["verdict"] = v
    if not v.get("passed") or chk.get("stage_dir_conflict"):
        acceptance._mark_arbitration(chk, v, None)
        return chk
    arbitration = acceptance.arbitrate_for_exit(topic_id, gate=gate, llm_fn=llm_fn, dry_run=dry_run)
    acceptance._mark_arbitration(chk, v, arbitration)
    if arbitration is not None and not dry_run:
        acceptance.record_arbitration(topic_id, arbitration)
    return chk


def _mark_exhausted(topic_id: str, rounds: int) -> None:
    """优化队列里带意见重研计次用满仍被退回 → 出队、挂 needs_human 等人裁决（人工修复：--repair <id>）。"""
    with state.state_lock():
        data = state.load_state()
        rec = state.upsert_topic(data, topic_id, {"needs_human": True, "arbitral_exhausted": True})
        rec.pop("optimize_queued_at", None)
        state.save_state(data)
    tdir = state.topic_dir(topic_id)
    if tdir:
        append_card_event(Path(tdir) / "topic-card.md",
                          f"{state._now()} 优化队列：带意见重研 {rounds} 次仍未通过出口仲裁 → 出队，"
                          f"needs_human（等人裁决；人工修复：--repair {topic_id}）")


def fix_until_pass(topic_id: str, chk: Optional[Dict[str, Any]], dry_run: bool = False, runner=None,
                   llm_fn: Optional[Any] = None, gate: Optional[bool] = None, count_failures: bool = True,
                   force: bool = False, enabled: bool = True, usage_tag: Optional[str] = None,
                   optimize_rounds: Optional[int] = None,
                   wall_budget: Optional[Any] = None) -> Tuple[Dict[str, Any], Dict[str, Any]]:
    """机械缺口修到机械全过 → 送审；被退回的入优化队列，并按预算做若干轮优化。

    Args:
        chk: 最近一次自检结果（acceptance.check_topic 的返回值）；None 时先自检一次。
        count_failures: 复检是否计补齐次数（每日流程计，人工 --repair 不计）。
        force: 不受 needs_human 与次数上限约束（人要修的）。
        enabled: 是否允许自动修复机械缺口（workbench.json 的 auto_repair_enabled）。
        optimize_rounds: 本次至多几轮优化（带意见重研 → 重组装 → 送审）。缺省：人工修复（force）
            清空该包的队列（上限 arbitral_repair_limit）；自动流程 1 轮——退回的包留在队列里，
            下次运行排在最前面。
        wall_budget: 墙内时间预算（wall_budget.WallBudget，v9.0.27）。放不下一轮重研就不再起——
            缺口 / 仲裁意见原样留着，下一跑排在队首先续修；不传即不设限（人工入口的旧行为）。

    Returns:
        (最后一次自检结果, 日志)。自检结果带 returned / held / verdict.exit_passed；
        日志 {mechanical: [...], arbitral: [{ok, round, error, ...}], exhausted, cycles, queued}。
    """
    log: Dict[str, Any] = {"mechanical": [], "arbitral": [], "exhausted": False, "cycles": 0, "queued": False}
    limit = gap_repair.arbitral_repair_limit()
    if optimize_rounds is None:
        optimize_rounds = limit if force else 1
    budget = max(0, int(optimize_rounds))

    def _no_time() -> bool:
        """墙内预算放不下一轮重研（v9.0.27）：不够就干净收尾，不起注定被墙杀的 agent。"""
        if wall_budget is None:
            return False
        if wall_budget.fits(REPAIR_ROUND_S):
            return False
        log["budget_stop"] = True
        return True

    def _check() -> Dict[str, Any]:
        return acceptance.check_topic(topic_id, count_failures=count_failures, gate=gate, llm_fn=llm_fn)

    def _judge(c: Dict[str, Any]) -> Dict[str, Any]:
        """机械全过的包送审（kickoff 包已在 check_topic 里判过；已晋级的包在这里送）。"""
        v = c.get("verdict") or {}
        if not v.get("passed") or c.get("stage_dir_conflict") or "arbitration" in v:
            return c
        return arbitrate_into(topic_id, c, gate, llm_fn, dry_run)

    # ① 机械缺口：定向重研 / 零 LLM 链 → 重组装 → 复检（机械全过即停）
    for _ in range(MAX_CYCLES):
        if not isinstance(chk, dict) or not chk.get("success") or chk.get("stage_dir_conflict"):
            break
        log["cycles"] += 1
        v = chk.get("verdict") or {}
        if v.get("passed"):
            break
        if not enabled:
            break
        if _no_time():
            break
        try:
            rep = gap_repair.auto_repair(topic_id, dry_run=dry_run, runner=runner, force=force,
                                         verdict=v, usage_tag=usage_tag)
        except Exception as e:  # noqa: BLE001 —— 增益步骤：任何异常只记录
            rep = {"acted": False, "error": f"{type(e).__name__}: {e}"}
        log["mechanical"].append(rep)
        if dry_run or not rep.get("acted"):
            break
        assemble.assemble_report(topic_id)
        chk = _check()

    # ② 机械全过：送审（只判）
    if isinstance(chk, dict) and chk.get("success") and not chk.get("stage_dir_conflict"):
        v = chk.get("verdict") or {}
        if v.get("passed") and not gate_on(gate):
            # 门关着：没有判官复核，只把记录在案的意见修一轮
            if not dry_run and gap_repair.arbitral_gaps(topic_id)["open"]:
                res = gap_repair.arbitral_repair(topic_id, runner=runner)
                log["arbitral"].append(res)
                if res.get("ok"):
                    assemble.assemble_report(topic_id)
                    chk = _check()
        else:
            chk = _judge(chk)

    # ③ 退回 → 在优化队列里（record_arbitration 已记意见与入队时间）；按预算做优化轮
    chk = chk if isinstance(chk, dict) else {"success": False, "error": "没有自检结果"}
    log["queued"] = bool(chk.get("returned"))
    if chk.get("returned") and dry_run:
        log["arbitral"].append({"ok": True, "dry_run": True,
                                "opinions": (chk.get("verdict") or {}).get("arbitration", {}).get("gaps") or []})
    rounds = 0
    while chk.get("returned") and not dry_run and rounds < budget:
        n = gap_repair.arbitral_rounds(topic_id)
        if n >= limit and not force:
            log["exhausted"] = True
            _mark_exhausted(topic_id, n)
            break
        if _no_time():
            break
        from . import arbiter
        # v9.0.14：同一组意见连修不闭合 → 无进展，交人裁决（实测：houston 连修 9 轮，判官给的是同一组
        # 「重复冗余」意见；每一轮都在烧 15–25 分钟模型时间，却从来没靠近过放行）。
        prev_gaps = _gap_set(chk)
        before_digest = arbiter._scheme_digest(Path(state.topic_dir(topic_id)))
        res = gap_repair.arbitral_repair(topic_id, runner=runner)
        after_digest = arbiter._scheme_digest(Path(state.topic_dir(topic_id)))
        if res.get("ok") and before_digest == after_digest:
            res = {**res, "ok": False, "unchanged": True, "counted": False,
                   "error": res.get("error") or "重研未改变方案内容"}
        log["arbitral"].append(res)
        rounds += 1
        if not res.get("ok"):
            break                           # 未产出、暂时性接口失败或文本未变化：不重复组装/送审
        assemble.assemble_report(topic_id)
        chk = _judge(_check())              # 复检 → 再送审；仍退回则留在队列（计次已加）
        # 复审后仍是同一组意见 → 这一轮没有进展，别再自动重研了
        if chk.get("returned") and prev_gaps and _gap_set(chk) == prev_gaps:
            log["no_progress"] = True
            if rounds < budget:
                # 还有预算但改不动了 → 交人裁决，别把预算烧光
                # （实测：houston 连修 9 轮，判官给的是同一组「重复冗余」意见，每轮烧 15–25 分钟）
                _mark_no_progress(topic_id, n + 1)
            break
    log["queued"] = bool(chk.get("returned"))
    chk["fix"] = {"mechanical": len(log["mechanical"]),
                  "arbitral": [{k: r.get(k) for k in ("ok", "round", "error", "dry_run", "nothing") if r.get(k) is not None}
                               for r in log["arbitral"]],
                  "exhausted": log["exhausted"], "cycles": log["cycles"], "queued": log["queued"],
                  "no_progress": log.get("no_progress", False),
                  "budget_stop": bool(log.get("budget_stop", False))}
    return chk, log


def _gap_set(chk: Dict[str, Any]) -> set:
    """自检结果里「本轮仍未解决的意见」集合（归一化后可比）。"""
    gaps = ((chk.get("verdict") or {}).get("arbitration") or {}).get("gaps") or []
    return {re.sub(r"\s+", "", str(g))[:120] for g in gaps}


def _mark_no_progress(topic_id: str, rounds: int) -> None:
    """同一组意见连修不闭合 → 记一笔「无进展」并挂 needs_human 等人裁决。

    实测（houston 2026-12-06）：判官连 9 轮给的是同一组「重复冗余」意见，而客观上方案已清
    （阈值只剩在判据口径表、跨节重复句 1 句）——是判官锚定在上一轮的措辞上。修法在判官提示词
    （v9.0.13：改稿后必须逐条重新核对）；这里是兜底：同一组意见再修也不动，就交人。
    """
    with state.state_lock():
        data = state.load_state()
        state.upsert_topic(data, topic_id, {"needs_human": True, "no_progress_rounds": rounds})
        state.save_state(data)
    tdir = state.topic_dir(topic_id)
    if tdir:
        append_card_event(Path(tdir) / "topic-card.md",
                          f"{state._now()} 同一组仲裁意见连修 {rounds} 轮仍未闭合 → 无进展，"
                          "挂 needs_human 等人裁决（不再自动重研）")


def _self_check() -> None:
    """自检：回路在门关着、没有任何缺口时不动；纯函数部分（日志形态）。"""
    with __import__("tempfile").TemporaryDirectory() as tmp:
        import os
        from . import constants as _C
        orig = _C.TOPICS_ROOT
        _C.TOPICS_ROOT = __import__("pathlib").Path(tmp)
        try:
            chk, log = fix_until_pass("no-such-topic", {"success": False, "error": "x"})
            assert chk["fix"]["cycles"] == 0 and log["arbitral"] == [] and chk["fix"]["queued"] is False
            chk, log = fix_until_pass(
                "t", {"success": True, "verdict": {"passed": False, "gaps": ["A2"]}}, enabled=False)
            assert chk["fix"]["cycles"] == 1 and log["mechanical"] == []
        finally:
            _C.TOPICS_ROOT = orig
    assert MAX_CYCLES >= 4
    print("✓ topic_pipeline.exit_review 自检通过")


if __name__ == "__main__":
    _self_check()

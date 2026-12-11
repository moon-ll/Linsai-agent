# -*- coding: utf-8 -*-
"""课题启动包管线（v8）——每日深研调度（--daily，cron lc-topic-daily 入口）。

对队首课题执行：深研（B1→B3）→ 组装（B4）→ 验收自检 → 出口仲裁 → 提交生产数据快照。
自检不过先自动修复再复检（v8.0.167，gap_repair）：内容缺口只重研失败的那一步，引用 / 链接缺口
走零 LLM 修复链；出口仲裁只管仲裁，不过的随意见退回、进入优化队列——本次至多带意见重研 1 轮再送审，
没过的留在队列里下次排最前（v8.0.208，exit_review.fix_until_pass）。同一缺口补满次数或已挂 needs_human 的不修，留给人工节点。
配额默认 1 课题/天，`memory/config/workbench.json` 可调：
    {"daily_quota": 1, "deep_research_enabled": true, "auto_repair_enabled": true,
     "arbitral_gate": true, "arbitral_repair_limit": 3}

队列顺序（v8.0.208）：先续在途的（深研缺口 / 验收缺口 / 被出口仲裁退回 / 待仲裁的 kickoff 包），
再开新候选——把在途的做完才有达标的包；新候选只在 questions/ 里等，不会丢。
阶段内排序（v9.0.21）：同一阶段按「最久未触碰优先」（worker 开始处理课题时写 last_worker_at，
失败也算触碰——失败过的课题当天排到队尾，不再凭字母序独占每日槽位饿死其余课题）。
限流型失败（API 错误特征命中）当天回队尾、当场取下一个课题续跑（至多 2 个），不烧整天。

末尾的快照提交（topic_pipeline.snapshot）只提交 _topics.json 与本批课题目录，
结果记在返回值的 snapshot_commit；提交失败不影响深研产出，但 CLI 以非 0 退出。
agent 运行出错（API 错误 / 超时）记在返回值的 run_failed，CLI 同样以非 0 退出——
此前这种日子 cron 状态显示 ok，产出却是零（2026-12-01/02 两次深研都死在背景调研）。

用法示例：
    python3 scripts/topic_pipeline.py --daily
    python3 scripts/topic_pipeline.py --daily --dry-run
"""
from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

from common import file_lock, load_json

from . import acceptance, assemble, deep_research, exit_review, snapshot, state
from . import constants as _C
from .constants import DEFAULT_DAILY_QUOTA, PROJECT_ROOT

_CONFIG_PATH = PROJECT_ROOT / "memory" / "config" / "workbench.json"
#: 每日深研的跨进程互斥锁名（见 run_daily）
_RUN_LOCK = "topic-daily"
#: 限流型失败当日续跑的额外课题上限（v9.0.21）：防级联限流把一整天烧在重试上
_FALLBACK_MAX_EXTRA = 2


def _now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _fair_key(rec: Dict[str, Any]) -> str:
    """公平排序键（v9.0.21）：最久未被 worker 触碰的排最前。

    last_worker_at 是 worker 开始处理该课题的时间（含失败，见 _touch_worker_attempt）；
    没有则退回注册时间 created_at。2026-12-01~08 实况：kickoff 枚举按字母序，
    attosecond-light-field 因限流连败、每天被重选，独占唯一深研槽 7 天，
    chiral-hhg（12-02 起 background 缺口）被饿 6 天、5 个新候选 8 天无人开题——
    改按本键排序后，当天失败过的课题排到队尾，未被处理过的先得到槽位。
    """
    return str(rec.get("last_worker_at") or rec.get("created_at") or "")


def _touch_worker_attempt(tid: str) -> None:
    """记录 worker 本次开始处理该课题的时间（公平排序的依据，v9.0.21）。

    排序是软增益：写失败只降级为旧排序，不阻塞深研，故静默容错。
    """
    try:
        with state.state_lock():
            st = state.load_state()
            if state.get_topic(st, tid) is not None:
                state.set_flag(st, tid, "last_worker_at", _now())
                state.save_state(st)
    except Exception:  # noqa: BLE001
        pass


def _quota_type_failure(res: Dict[str, Any]) -> bool:
    """该课题的处理结果是否为限流型失败（API 错误特征命中，v9.0.21）。

    只有「深研有缺口且错误是 API 错误特征」才算——超时、阶段目录冲突、
    仲裁未判等走各自的原有路径，不触发当日续跑。
    """
    dive = res.get("deep_dive") or {}
    err = str(dive.get("error") or "")
    return bool(dive.get("gaps")) and err.startswith("API 错误特征命中")


def _config() -> Dict[str, Any]:
    return load_json(_CONFIG_PATH, default={}) or {}


def _ready_rework_why(tid: str, rec: Dict[str, Any]) -> str:
    """ready 包是否需要返工（零 LLM，只读状态与报告文件）；不需要返回空串。

    v9.0.4：只认「明确的返工信号」——机械缺口、仲裁退回、weak/fail、pass 但文本改过、
    未判待重试。不把「从未仲裁」当信号（那交给 --arbitrate all / --repair all 人工入口）。
    needs_human（含连续未判挂起）与正在深研的一律跳过。
    """
    if rec.get("needs_human"):
        return ""
    if deep_research.deep_dive_in_progress(tid):
        return ""
    if rec.get("check_gaps"):
        return "返工：验收缺口"
    if rec.get("deep_dive_gaps"):
        return "返工：深研缺口 " + ",".join(rec["deep_dive_gaps"])
    if rec.get("arbitral_gaps"):
        return "返工：仲裁退回待修"
    from . import arbiter
    record = arbiter.latest_record(tid)
    if record:
        v = record.get("verdict")
        tdir = state.topic_dir(tid)
        fresh = bool(record.get("digest")) and tdir is not None and \
            record.get("digest") == arbiter._scheme_digest(Path(tdir))
        if v in ("weak", "fail"):
            return f"返工：仲裁 {v}"
        if v == "unjudged":
            return "返工：仲裁未判待重试"
        if v == "pass" and not fresh:
            return "返工：仲裁结论过期（文本改过）"
    return ""


def queue_head(limit: int, ready_limit: int = 0) -> List[Dict[str, Any]]:
    """每日队列（needs_human 跳过）。

    v8.0.208：kickoff 在途优先、questions 新候选随后。
    v9.0.4：ready_limit > 0 时在末尾追加 ready 未放行包（返工），用单列配额、
    不占新候选的 limit。缺省 ready_limit=0，历史调用方行为不变。
    v9.0.21：三个阶段的枚举都从字母序改为「最久未触碰优先」（_fair_key）——
    当天被 worker 处理过（含失败）的课题排到同阶段队尾，防字母序靠前的
    失败课题独占每日槽位、饿死其余在途与新候选。
    v9.0.25：kickoff 带残留 running 标记（pid 已死）＝被外杀的中断包，进队列续跑
    ——worker 被 gateway 60 分钟硬顶杀死时不写缺口信号，缺这条则成队列不可见的僵尸。
    """
    data = state.load_state()
    out: List[Dict[str, Any]] = []

    def _take(tid: str, rec: Dict[str, Any], why: str, rework: bool = False) -> None:
        item: Dict[str, Any] = {"topic_id": tid, "title": rec.get("title", ""),
                                "created_at": rec.get("created_at", ""), "why": why}
        if rework:
            item["rework"] = True
        out.append(item)

    kickoff: List[Any] = []
    for tid in state.list_by_stage(data, "kickoff"):
        rec = state.get_topic(data, tid) or {}
        if rec.get("needs_human"):
            continue
        arb_pending = (rec.get("arbitral_gaps") or []) or \
            (rec.get("arbitration") or {}).get("verdict") == "unjudged" or \
            (rec.get("last_arbitration_attempt") or {}).get("verdict") == "unjudged"
        if rec.get("deep_dive_gaps"):
            why = "深研缺口 " + ",".join(rec["deep_dive_gaps"])
        elif rec.get("check_gaps"):
            why = "验收缺口"
        elif rec.get("arbitral_gaps"):
            why = "仲裁退回待修"
        elif arb_pending:
            why = "待出口仲裁"
        elif rec.get("deep_dive_running") and not deep_research.deep_dive_in_progress(tid):
            # v9.0.25：worker 进程被外杀（gateway 60 分钟硬顶，2026-12-10~11 五连杀）
            # 时没来得及写缺口信号、finally 清标记也被跳过——残留的 running 标记
            # （pid 已死）就是中断证据，进队列续跑（补齐模式只做缺的步骤）。
            # 不加这条则该包对 queue_head 永远不可见，成为无人续跑的僵尸
            # （2026-12-11 实测 4 个：快照断流 48 小时）。pid 仍存活的照旧跳过。
            why = "深研中断待续"
        else:
            continue
        kickoff.append((tid, rec, why))
    questions: List[Any] = []
    for tid in state.list_by_stage(data, "questions"):
        rec = state.get_topic(data, tid) or {}
        if rec.get("needs_human"):
            continue
        questions.append((tid, rec, "新候选"))
    kickoff.sort(key=lambda x: (_fair_key(x[1]), x[0]))
    questions.sort(key=lambda x: (_fair_key(x[1]), x[0]))
    # 阶段优先级不变（v8.0.208）：在途优先吃满 limit，余量才给新候选
    for tid, rec, why in kickoff + questions:
        _take(tid, rec, why)
        if len(out) >= limit:
            break
    if ready_limit > 0:
        rework: List[Any] = []
        for tid in state.list_by_stage(data, "ready"):
            rec = state.get_topic(data, tid) or {}
            why = _ready_rework_why(tid, rec)
            if why:
                rework.append((tid, rec, why))
        for tid, rec, why in sorted(rework, key=lambda x: (_fair_key(x[1]), x[0]))[:ready_limit]:
            _take(tid, rec, why, rework=True)
    return out

def run_daily(dry_run: bool = False, runner=None, llm_fn=None, gate: Optional[bool] = None) -> Dict[str, Any]:
    """每日入口：取队首 → 深研 → 组装 → 自检（→ 自动修复 → 复检）→ 出口仲裁
    （→ 退回则入优化队列，本次至多优化 1 轮：带意见重研 → 重组装 → 送审）。

    v8.0.167：跨进程互斥。cron worker 与工作台「运行深研」分属两个进程，同时触发会对同一个
    队首课题各跑一遍深研、互相覆写。真实运行期间持有 topic-daily 锁，拿不到就跳过本次
    （cron 下个 tick 再来）；dry-run 只读，不加锁。

    llm_fn：出口仲裁判官的注入点（测试用）；缺省走 llm_gateway。
    gate：出口仲裁门的显式开关（测试用；缺省按配置与保险丝）。
    """
    if dry_run:
        return _run_daily(dry_run=True, runner=runner, llm_fn=llm_fn, gate=gate)
    try:
        guard = file_lock(_RUN_LOCK, blocking=False)
        guard.__enter__()
    except TimeoutError:
        return {"success": True,
                "skipped": "深研 worker 已在运行（另一进程持有 topic-daily 锁，本次跳过）"}
    try:
        return _run_daily(dry_run=False, runner=runner, llm_fn=llm_fn, gate=gate)
    finally:
        guard.__exit__(None, None, None)


def _repair_view(log: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    """机械修复日志的对外形态（沿用 v8.0.167 的 repair 字段：acted / research / error）。"""
    reps = [r for r in log.get("mechanical") or [] if r]
    if not reps:
        return None
    if len(reps) == 1:
        return {k: v for k, v in reps[0].items() if k != "plan"}
    merged: Dict[str, Any] = {"acted": any(r.get("acted") for r in reps), "research": [], "rounds": len(reps)}
    for r in reps:
        merged["research"].extend(r.get("research") or [])
        if r.get("error"):
            merged["error"] = r["error"]
    return merged


def _agent_error(entry: Dict[str, Any]) -> str:
    """深研运行记录里最近一次出错的说明（没有则空串）。"""
    for e in reversed(entry.get("steps_run") or []):
        if isinstance(e, dict) and e.get("error") and e.get("success") is False:
            return str(e["error"])
    return ""


def _run_daily(dry_run: bool = False, runner=None, cfg: Optional[Dict[str, Any]] = None,
               llm_fn: Optional[Any] = None, gate: Optional[bool] = None) -> Dict[str, Any]:
    cfg = _config() if cfg is None else cfg
    if not cfg.get("deep_research_enabled", True):
        return {"success": True, "skipped": "deep_research_enabled=false（workbench.json）"}
    quota = int(cfg.get("daily_quota") or DEFAULT_DAILY_QUOTA)
    rework_quota = int(cfg.get("ready_rework_quota", _C.DEFAULT_READY_REWORK_QUOTA))
    batch = queue_head(quota, ready_limit=rework_quota)
    if not batch:
        return {"success": True, "skipped": "问题队列为空（等待每日问题发现注册候选）"}

    auto_repair_on = bool(cfg.get("auto_repair_enabled", True))
    results: List[Dict[str, Any]] = []
    run_failed: List[Dict[str, str]] = []
    extra_paths: List[str] = []
    attempted: set = set()
    n_slots_used = 0  # 已占 limit 名额的课题数（返工走单列配额，不计数）
    fallback_used: List[str] = []
    idx = 0
    while idx < len(batch):
        item = batch[idx]
        idx += 1
        tid = item["topic_id"]
        if tid in attempted:
            continue
        # v9.0.4：每课题写入锁——同课题的 cron worker 与会话外 --repair 互斥，不同课题可并行
        tguard = None
        if not dry_run:
            try:
                tguard = state.topic_lock(tid, blocking=False)
                tguard.__enter__()
            except TimeoutError:
                results.append({"topic_id": tid, "title": item["title"],
                                "skipped": f"课题 {tid} 正被另一进程修复（per-topic 锁忙），本次跳过"})
                continue
        try:
            if not dry_run:
                # v9.0.21：公平队首的排序依据（失败也算触碰 → 当天排到同阶段队尾）
                _touch_worker_attempt(tid)
            attempted.add(tid)
            if not item.get("rework"):
                n_slots_used += 1
            _process_one(item, tid, dry_run, runner, llm_fn, gate, auto_repair_on,
                         results, run_failed, extra_paths)
        finally:
            if tguard is not None:
                tguard.__exit__(None, None, None)
        # v9.0.21：限流型失败不烧天——课题已回队尾（触碰时间已更新），当场取下一个
        # 未处理课题续跑（至多 _FALLBACK_MAX_EXTRA 个）。依据：2026-12-08 09:31 限流
        # 失败、09:47 同日重试即成功——配额分钟级恢复，弃整天是纯浪费。
        if (not dry_run and len(fallback_used) < _FALLBACK_MAX_EXTRA
                and results and _quota_type_failure(results[-1])):
            nxt = _next_unattempted(n_slots_used + 1, attempted, rework_quota)
            if nxt is not None:
                fallback_used.append(nxt["topic_id"])
                batch.append(nxt)
    out = _run_daily_tail(batch, results, run_failed, extra_paths, quota, dry_run)
    out["rework_quota"] = rework_quota
    if fallback_used:
        out["fallback"] = fallback_used
    return out


def _next_unattempted(slots: int, attempted: set, rework_quota: int) -> Optional[Dict[str, Any]]:
    """当日续跑取下一个未处理课题（v9.0.21）：重查队列——刚失败的课题已被触碰、
    排到同阶段队尾，未处理过的先回来；全部处理过则返回 None。"""
    for item in queue_head(slots, ready_limit=rework_quota):
        if item["topic_id"] not in attempted:
            return item
    return None


def _process_one(item: Dict[str, Any], tid: str, dry_run: bool, runner, llm_fn, gate,
                 auto_repair_on: bool, results: List[Dict[str, Any]],
                 run_failed: List[Dict[str, str]], extra_paths: List[str]) -> None:
    """处理队列中的一个课题（深研 → 组装 → 自检 → 修复 → 仲裁）。从 _run_daily 拆出以便 per-topic 锁包裹。"""
    rec = state.get_topic(state.load_state(), tid) or {}
    # v9.0.4：ready 返工包走完整深研路径（用户裁决「允许重新深研」），不走 carried 捷径
    carried = not item.get("rework") and bool(rec.get("arbitral_gaps")) and \
        not (rec.get("deep_dive_gaps") or rec.get("check_gaps"))
    if carried:
        dive: Dict[str, Any] = {"success": True, "skipped": "仲裁退回待修", "gaps": [], "steps_run": []}
        chk: Any = {"success": True, "returned": True, "verdict": {
            "topic_id": tid, "passed": True, "gaps": [],
            "arbitration": {"verdict": (rec.get("arbitration") or {}).get("verdict"),
                            "gaps": rec.get("arbitral_gaps") or []}}}
    else:
        dive = deep_research.deep_dive(tid, dry_run=dry_run, runner=runner)
        if dive.get("stage_dir_conflict"):
            results.append({"topic_id": tid, "title": item["title"], "deep_dive": dive,
                            "assemble": {"skipped": "阶段目录冲突"},
                            "check": {"skipped": "阶段目录冲突"}})
            return
        assemble.assemble_report(tid, dry_run=dry_run)
        chk = acceptance.check_topic(tid, dry_run=dry_run, count_failures=True, llm_fn=llm_fn, gate=gate) \
            if not dive.get("gaps") else {"skipped": "深研有缺口"}
    # v8.0.167 + v8.0.208：自检不过 → 自动修复 → 复检；机械全过 → 送审（判官只判）；
    # 被退回 → 入优化队列 → 本次至多 1 轮（带意见重研 → 复检 → 送审），没过的留在队列里下次排最前
    chk, log = exit_review.fix_until_pass(tid, chk, dry_run=dry_run, runner=runner, llm_fn=llm_fn, gate=gate,
                                          count_failures=True, enabled=auto_repair_on)
    verdict = (chk.get("verdict", {}) if isinstance(chk, dict) else {}) or {}
    err = _agent_error(dive)
    if dive.get("gaps") and err:
        run_failed.append({"topic_id": tid, "error": err})
    for r in log["arbitral"]:
        if not r.get("ok") and not r.get("nothing") and r.get("error"):
            run_failed.append({"topic_id": tid, "error": f"带意见重研方案：{r['error']}"})
    for r in log["mechanical"]:
        for x in r.get("research") or []:
            if not x.get("ok") and x.get("error"):
                run_failed.append({"topic_id": tid, "error": f"重研 {x.get('step')}：{x['error']}"})
    if verdict.get("exit_passed") and not dry_run and not dive.get("gaps"):
        # v8.0.171：达标的包顺带核实参考文献（arXiv / Crossref，零 LLM，只查不改；失败不影响主流程）
        from . import refcheck
        refcheck.run_after_pass(tid)
    arb_report = str((verdict.get("arbitration") or {}).get("report") or "")
    if arb_report and not dry_run:
        # 出口仲裁的报告随本次快照一起入库（带记忆复审以 _audit/arbiter-*.json 为准）
        p = _C.TOPICS_ROOT / "_audit" / arb_report
        if p.exists() and str(p) not in extra_paths:
            extra_paths.append(str(p))
    results.append({"topic_id": tid, "title": item["title"], "why": item.get("why", ""),
                    "deep_dive": {**{k: v for k, v in dive.items() if k != "steps_run"}, "error": err},
                    "repair": _repair_view(log),
                    "fix": {k: v for k, v in (chk.get("fix") or {}).items() if k != "mechanical"},
                    "check": {**{k: v for k, v in (chk if isinstance(chk, dict) else {"skipped": chk}).items()
                                 if k not in ("verdict", "fix")},
                              "passed": bool(verdict.get("passed")), "gaps": verdict.get("gaps", []),
                              "exit_passed": bool(verdict.get("exit_passed")),
                              "arbitration": verdict.get("arbitration"),
                              "stage_dir_conflict": bool((chk if isinstance(chk, dict) else {}).get("stage_dir_conflict"))}
                    if isinstance(chk, dict) else chk})


def _run_daily_tail(batch: List[Dict[str, Any]], results: List[Dict[str, Any]],
                    run_failed: List[Dict[str, str]], extra_paths: List[str],
                    quota: int, dry_run: bool) -> Dict[str, Any]:
    """汇总 + 快照提交（从 _run_daily 拆出）。"""
    out = {
        "success": True,
        "quota": quota,
        "processed": len(batch),
        "results": results,
        "summary": "；".join(f"{r['topic_id']}: {_one_line(r)}" for r in results),
    }
    if run_failed:
        out["run_failed"] = run_failed
    if not dry_run:
        # v8.0.163：无人值守的产出写完即提交，生产数据不悬在未提交状态
        # （2026-11-23 教训：worker 产出数小时未提交，被一次 git 回退吞掉）
        tids = [item["topic_id"] for item in batch]
        # v8.0.168：刷新启动包总览（一页看清达标 / 不达标 / 在途），随本次快照一起入库
        from . import overview
        out["overview"] = overview.refresh_path()
        out["snapshot_commit"] = snapshot.commit_topics(
            tids, f"topics: 每日深研自动提交 {','.join(tids)}",
            extra_paths=([out["overview"]] if out["overview"] else []) + extra_paths)
    return out


def _auto_repair(tid: str, chk: Any, dry_run: bool, runner, enabled: bool) -> Dict[str, Any]:
    """自检不过时调用缺口自动修复（增益步骤：任何异常都只记录，不打断深研产出）。

    v8.0.208 起每日流程走 exit_review.fix_until_pass（机械修复 + 出口送审 + 优化队列，每个包每次 1 轮）；
    本函数保留给只需要机械修复一次的调用方与自检。
    """
    if not enabled:
        return {}
    if not isinstance(chk, dict) or chk.get("stage_dir_conflict"):
        return {}
    verdict = chk.get("verdict") or {}
    if verdict.get("passed") is not False:
        return {}
    from . import gap_repair
    try:
        rep = gap_repair.auto_repair(tid, dry_run=dry_run, runner=runner)
    except Exception as e:  # noqa: BLE001
        return {"error": f"{type(e).__name__}: {e}"}
    return {k: v for k, v in rep.items() if k != "plan"}


def _one_line(r: Dict[str, Any]) -> str:
    """单课题汇总行（cron 日志用）。"""
    chk = r.get("check") or {}
    if chk.get("stage_dir_conflict") or (r.get("deep_dive") or {}).get("stage_dir_conflict"):
        return "✗ 阶段目录冲突（已挂 needs_human，须人工合并）"
    rep = r.get("repair") or {}
    fix = r.get("fix") or {}
    arb = chk.get("arbitration") or {}
    n_arb = len(fix.get("arbitral") or [])
    if chk.get("returned"):
        if fix.get("exhausted"):
            return f"✗ 出口仲裁 {arb.get('verdict')}：优化队列里带意见重研 {n_arb} 次仍未通过 → 出队，needs_human（等人裁决）"
        done = f"本次带意见重研 {n_arb} 次仍被退回；" if n_arb else ""
        return f"◐ 出口仲裁 {arb.get('verdict')}：退回（{len(arb.get('gaps') or [])} 条意见；{done}留在优化队列）"
    if chk.get("held"):
        return f"◐ 出口仲裁未判（{str(arb.get('reason', ''))[:40]}）：暂不晋级，下次运行重试"
    if chk.get("passed"):
        tag = "✓ 全过"
        if rep.get("acted"):
            tag += "（自检不过 → 自动修复 → 复检）"
        if n_arb:
            tag += f"（仲裁退回 → 带意见重研 {n_arb} 次 → 仲裁 pass）"
        elif arb.get("verdict") == "pass":
            tag += "（出口仲裁 pass）"
        return tag
    dive = r.get("deep_dive") or {}
    if dive.get("gaps"):
        err = dive.get("error") or _agent_error(dive)
        if err:
            return "✗ 深研未产出: " + ",".join(dive["gaps"]) + f"（{err[:60]}）"
    return "◐ 缺口 " + ",".join(chk.get("gaps") or dive.get("gaps", [])) + \
        ("（自检不过 → 自动修复 → 复检）" if rep.get("acted") else "")


def _self_check() -> None:
    """自检：汇总行与修复日志的口径（纯函数）。"""
    assert _one_line({"check": {"passed": True}}) == "✓ 全过", "首检即过不加修复说明"
    line = _one_line({"check": {"passed": True}, "repair": {"acted": True, "research": [{"step": "problem", "ok": True}]}})
    assert line == "✓ 全过（自检不过 → 自动修复 → 复检）", line
    line2 = _one_line({"check": {"passed": False, "gaps": ["新颖性对照不足"]},
                       "repair": {"acted": False, "skipped": "没有可自动修复的缺口"}})
    assert line2.startswith("◐ 缺口 新颖性对照不足") and "自动修复" not in line2, line2
    back = _one_line({"check": {"passed": True, "returned": True, "arbitration": {"verdict": "weak", "gaps": ["a"]}},
                      "fix": {"arbitral": [{"ok": True}]}})
    assert back.startswith("◐ 出口仲裁 weak：退回（1 条意见；本次带意见重研 1 次仍被退回；留在优化队列）"), back
    back0 = _one_line({"check": {"passed": True, "returned": True, "arbitration": {"verdict": "fail", "gaps": ["a", "b"]}},
                      "fix": {"arbitral": []}})
    assert back0 == "◐ 出口仲裁 fail：退回（2 条意见；留在优化队列）", back0
    done = _one_line({"check": {"passed": True, "arbitration": {"verdict": "pass"}}, "fix": {"arbitral": [{"ok": True}]}})
    assert done == "✓ 全过（仲裁退回 → 带意见重研 1 次 → 仲裁 pass）", done
    dead = _one_line({"check": {"passed": False, "gaps": []},
                      "deep_dive": {"gaps": ["background"], "steps_run": [{"step": "background", "success": False, "error": "API 错误特征命中: API call failed"}]}})
    assert dead.startswith("✗ 深研未产出: background"), dead
    assert _auto_repair("x", {"verdict": {"passed": True}}, dry_run=False, runner=None, enabled=True) == {}, "通过的自检不触发修复"
    assert _auto_repair("x", {"verdict": {"passed": False}}, dry_run=False, runner=None, enabled=False) == {}, "开关关闭不修复"
    assert _repair_view({"mechanical": []}) is None
    one = {"acted": True, "plan": {}, "research": [{"step": "scheme", "ok": True}]}
    assert _repair_view({"mechanical": [one]}) == {"acted": True, "research": [{"step": "scheme", "ok": True}]}
    # v9.0.21：公平排序键与限流型失败判定（纯函数口径）
    assert _fair_key({"last_worker_at": "2026-12-08T01:00:00Z", "created_at": "2026-11-01T00:00:00Z"}) \
        == "2026-12-08T01:00:00Z", "触碰时间优先于注册时间"
    assert _fair_key({"created_at": "2026-11-01T00:00:00Z"}) == "2026-11-01T00:00:00Z", "未触碰退回注册时间"
    assert _fair_key({}) == "", "空记录排序键为空串（排最前，不崩溃）"
    assert _quota_type_failure({"deep_dive": {"gaps": ["background"], "error": "API 错误特征命中: API call failed"}})
    assert not _quota_type_failure({"deep_dive": {"gaps": ["background"], "error": "hermes agent 超时（1800s）"}}), "超时不触发当日续跑"
    assert not _quota_type_failure({"deep_dive": {"gaps": [], "error": "API 错误特征命中: API call failed"}}), "无缺口不触发"
    assert not _quota_type_failure({"deep_dive": {}}), "无 deep_dive（skipped/conflict）不触发"
    print("✓ topic_pipeline.daily 自检通过")


if __name__ == "__main__":
    _self_check()

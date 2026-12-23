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

墙内预算（v9.0.27）：cron 脚本墙 3600s 固定不可调，而单包完整链实测 56–75 分钟。worker 从进程
启动起记一本墙内账（wall_budget.WallBudget，daily_wall_s / daily_wall_safety_s 可调，置 0 关闭）：
放不下的步骤不再起，干净收尾并写「深研中断待续」，下一跑按 pending 续研；配额项做完后墙时还够
就继续取下一个（daily_fill_budget，缺省开，daily_max_items 兜底）。被墙杀的包仍按 v9.0.25 的
残留标记自愈，且续跑会把被打断那一步的半截产物归档重做（步级在途标记）。

末尾的快照提交（topic_pipeline.snapshot）只提交 _topics.json 与本批课题目录，
结果记在返回值的 snapshot_commit；提交失败不影响深研产出，但 CLI 以非 0 退出。
agent 运行出错（API 错误 / 超时）记在返回值的 run_failed，CLI 同样以非 0 退出——
此前这种日子 cron 状态显示 ok，产出却是零（2026-12-01/02 两次深研都死在背景调研）。

用法示例：
    python3 scripts/topic_pipeline.py --daily
    python3 scripts/topic_pipeline.py --daily --dry-run
"""
from __future__ import annotations

import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

from common import file_lock, load_json

from . import acceptance, assemble, deep_research, exit_review, physics_review, snapshot, state
from . import constants as _C
from .constants import DEFAULT_DAILY_QUOTA, PROJECT_ROOT
from .wall_budget import DEFAULT_SAFETY_S, DEFAULT_WALL_S, MIN_VIABLE_S, WallBudget

_CONFIG_PATH = PROJECT_ROOT / "memory" / "config" / "workbench.json"
#: 每日深研的跨进程互斥锁名（见 run_daily）
_RUN_LOCK = "topic-daily"
#: 限流型失败当日续跑的额外课题上限（v9.0.21）：防级联限流把一整天烧在重试上
_FALLBACK_MAX_EXTRA = 2
#: 撞到别路正在处理的课题后，最多再找几次下一个（v9.0.35）：队列里只剩别路在做的事就收工
_BUSY_REFILL_MAX = 3
#: 进程起点（v9.0.27）：墙内预算从进程启动算起，不是从 run_daily 调用算起——
#: cron 脚本的墙从脚本启动就开始走了，python 起进程加 import 也要花几秒。
_PROCESS_T0 = time.monotonic()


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


def _peek_worker_attempt(tid: str) -> Optional[str]:
    """本次触碰前的 last_worker_at（结算时用，v9.0.27）。"""
    rec = state.get_topic(state.load_state(), tid) or {}
    return rec.get("last_worker_at")


def _settle_touch(tid: str, prev: Optional[str], starved: bool) -> None:
    """结算触碰时间（v9.0.27）：一步都没跑成（墙内预算放不下）不算「被触碰」——把触碰时间
    还原，它下一跑仍排最前。

    2026-12-19 实测：补位拉进来的课题一步没跑成却记了触碰时间，排序落到刚跑完那一项后面，
    下一跑又被挤到后面——floquet-02 的 supplement 因此拖了四跑才补上。
    连续饿死超过 2 次则照常算触碰（防预算被配得比任何一步都短时永远占队首）。
    """
    try:
        with state.state_lock():
            st = state.load_state()
            rec = state.get_topic(st, tid)
            if rec is None:
                return
            if not starved:
                if rec.get("budget_starved"):
                    rec.pop("budget_starved", None)
                    state.save_state(st)
                return
            n = int(rec.get("budget_starved") or 0) + 1
            if n > 2:
                rec["budget_starved"] = 0
            else:
                rec["budget_starved"] = n
                if prev:
                    rec["last_worker_at"] = prev
                else:
                    rec.pop("last_worker_at", None)
            state.save_state(st)
    except Exception:  # noqa: BLE001 —— 排序是软增益，写失败不阻塞深研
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
    v9.0.36：达标的包若还留着判官的改进建议 → 精修（polish.why；排在真正的返工之后）。
    """
    from . import polish
    polish.heal_interrupted(tid)          # v9.0.36：上次精修中途被杀 → 先把原稿放回，再判断要不要返工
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
        if v == "pass":
            return polish.why(tid, record=record)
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
    v9.0.36：ready 返工列里「精修」排在真正的返工之后——先保达标，再求更好（item 带 polish 标记）。
    """
    data = state.load_state()
    out: List[Dict[str, Any]] = []

    def _take(tid: str, rec: Dict[str, Any], why: str, rework: bool = False,
              polish: bool = False) -> None:
        item: Dict[str, Any] = {"topic_id": tid, "title": rec.get("title", ""),
                                "created_at": rec.get("created_at", ""), "why": why}
        if rework:
            item["rework"] = True
        if polish:
            item["polish"] = True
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
        elif rec.get("deep_dive_interrupted"):
            # v9.0.27：worker 在墙到来前主动收尾（墙内预算用尽）留下的标记——待做步骤在
            # pending 里；与被墙杀同等待遇，进队列续跑（补齐模式只做缺的步骤）。
            why = "深研中断待续（墙内预算）"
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
        for tid, rec, why in sorted(rework, key=lambda x: (x[2].startswith("精修"), _fair_key(x[1]), x[0]))[:ready_limit]:
            _take(tid, rec, why, rework=True, polish=why.startswith("精修"))
    return out

def _make_budget(cfg: Dict[str, Any]) -> Optional[WallBudget]:
    """墙内预算（v9.0.27）：缺省 3600s 墙、留 300s 收尾；daily_wall_s 置 0 / false 关闭（旧行为）。

    实测单包完整链 56–75 分钟（altermagnetism 2026-12-16：3376s），已经贴着 3600s 的 cron 墙：
    链一跑完，组装 / 自检 / 修复 / 仲裁 / 快照提交就没时间了。预算让 worker 在墙到来前自己收尾。
    """
    wall = cfg.get("daily_wall_s", DEFAULT_WALL_S)
    if not wall:
        return None
    try:
        total = float(wall)
    except (TypeError, ValueError):
        return None
    if total <= 0:
        return None
    try:
        safety = float(cfg.get("daily_wall_safety_s", DEFAULT_SAFETY_S))
    except (TypeError, ValueError):
        safety = DEFAULT_SAFETY_S
    return WallBudget(total_s=total, safety_s=safety, t0=_PROCESS_T0)


def run_daily(dry_run: bool = False, runner=None, llm_fn=None, gate: Optional[bool] = None,
              budget: Optional[WallBudget] = None) -> Dict[str, Any]:
    """每日入口：取队首 → 深研 → 组装 → 自检（→ 自动修复 → 复检）→ 出口仲裁
    （→ 退回则入优化队列，本次至多优化 1 轮：带意见重研 → 重组装 → 送审）。

    v8.0.167：跨进程互斥。cron worker 与工作台「运行深研」分属两个进程，同时触发会对同一个
    队首课题各跑一遍深研、互相覆写。真实运行期间持有 topic-daily 锁，拿不到就跳过本次
    （cron 下个 tick 再来）；dry-run 只读，不加锁。

    llm_fn：出口仲裁判官的注入点（测试用）；缺省走 llm_gateway。
    gate：出口仲裁门的显式开关（测试用；缺省按配置与保险丝）。
    budget：墙内时间预算（v9.0.27）；缺省按 workbench.json 的 daily_wall_s 现造。
    """
    if dry_run:
        return _run_daily(dry_run=True, runner=runner, llm_fn=llm_fn, gate=gate, budget=budget)
    # v9.0.35：并发槽位。daily_workers（workbench.json，缺省 1 = 串行，行为与此前一致）= N 时有 N 个
    # 槽位锁，每个 cron 时刻另排一个错后 5 分钟的 b 跑来抢第二个槽。两路各自跑单线程的 _run_daily，
    # 靠每课题写入锁（v9.0.4）保证不会同时处理同一个课题：后到的一路碰到正被处理的课题就跳过、取下一个。
    # 选「多进程 + 槽位」而不是进程内开线程：状态锁 / 每课题锁 / 计量账本 / 快照提交的重试本来都是按
    # 跨进程设计的，每个 cron job 也各自有运行状态可对账。
    slots = _worker_slots(_config())
    guard = None
    for name in slots:
        try:
            candidate = file_lock(name, blocking=False)
            candidate.__enter__()
            guard = candidate
            break
        except TimeoutError:
            continue
    if guard is None:
        return {"success": True,
                "skipped": f"深研 worker 已在运行（{len(slots)} 个并发槽位都被占用，本次跳过）"}
    try:
        return _run_daily(dry_run=False, runner=runner, llm_fn=llm_fn, gate=gate, budget=budget)
    finally:
        guard.__exit__(None, None, None)


def _worker_slots(cfg: Dict[str, Any]) -> List[str]:
    """worker 并发槽位的锁名（v9.0.35）：第一个沿用 topic-daily（工作台手动触发、旧调用方都认它），
    其余为 topic-daily-2 …。daily_workers 缺省 1；写坏了按 1 处理（并发是增益，配置出错退回串行）。"""
    try:
        n = max(1, int(cfg.get("daily_workers", 1) or 1))
    except (TypeError, ValueError):
        n = 1
    return [_RUN_LOCK if i == 0 else f"{_RUN_LOCK}-{i + 1}" for i in range(n)]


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
               llm_fn: Optional[Any] = None, gate: Optional[bool] = None,
               budget: Optional[WallBudget] = None) -> Dict[str, Any]:
    cfg = _config() if cfg is None else cfg
    if not cfg.get("deep_research_enabled", True):
        return {"success": True, "skipped": "deep_research_enabled=false（workbench.json）"}
    quota = int(cfg.get("daily_quota") or DEFAULT_DAILY_QUOTA)
    rework_quota = int(cfg.get("ready_rework_quota", _C.DEFAULT_READY_REWORK_QUOTA))
    batch = queue_head(quota, ready_limit=rework_quota)
    if not batch and not dry_run:
        # v9.0.27：队列空了而顺延队列有货 → 当场补位一条（同一个每周补位配额，成本上限不变），
        # 不让这一跑空转。问题发现每天只在 07:05 跑，下午 / 凌晨队列被消化空时它等不到。
        try:
            from . import discovery
            filled_ids = discovery.backlog_fill(max_items=1)
        except Exception:  # noqa: BLE001 —— 补位是增益步骤：任何异常都不影响 worker 本次运行
            filled_ids = []
        if filled_ids:
            batch = queue_head(quota, ready_limit=rework_quota)
    if not batch:
        out: Dict[str, Any] = {"success": True, "skipped": "问题队列为空（等待每日问题发现注册候选）"}
        # v9.0.35：队列空正是最闲的时候——拿空闲补审存量（只记录不拦截），不让这一跑白空转
        if not dry_run:
            reviews = _review_fill(cfg, budget if budget is not None else _make_budget(cfg), runner=runner)
            line = _review_line(reviews)
            if line:
                out["reviews"] = reviews["results"]
                out["summary"] = f"{out['skipped']}；{line}"
        return out
    if budget is None and not dry_run:
        budget = _make_budget(cfg)
    # v9.0.27：配额项做完后墙时还够就继续取下一个（daily_fill_budget，缺省开）——
    # 一次续研常常二十分钟就收工，剩下四十分钟空转等于白扔产能；daily_max_items 兜底防跑飞。
    fill = bool(cfg.get("daily_fill_budget", True)) and not dry_run
    try:
        max_items = int(cfg.get("daily_max_items", 4) or 4)
    except (TypeError, ValueError):
        max_items = 4

    auto_repair_on = bool(cfg.get("auto_repair_enabled", True))
    results: List[Dict[str, Any]] = []
    run_failed: List[Dict[str, str]] = []
    extra_paths: List[str] = []
    attempted: set = set()
    busy: set = set()          # v9.0.35：本路碰到时正被另一路处理的课题（取下一个时跳过它们）
    busy_fills = 0
    processed_tids: List[str] = []
    n_slots_used = 0  # 已占 limit 名额的课题数（返工走单列配额，不计数）
    fallback_used: List[str] = []
    filled: List[str] = []
    idx = 0
    while idx < len(batch):
        item = batch[idx]
        idx += 1
        tid = item["topic_id"]
        if tid in attempted:
            continue
        if budget is not None and not budget.fits(MIN_VIABLE_S):
            # v9.0.27：墙时见底——剩下的课题原样留给下一跑（不触碰、不占队首、不写标记）
            for rest in batch[idx - 1:]:
                results.append({"topic_id": rest["topic_id"], "title": rest.get("title", ""),
                                "skipped": "墙内预算见底，留给下一跑"})
            break
        # v9.0.4：每课题写入锁——同课题的 cron worker 与会话外 --repair 互斥，不同课题可并行
        tguard = None
        if not dry_run:
            try:
                tguard = state.topic_lock(tid, blocking=False)
                tguard.__enter__()
            except TimeoutError:
                busy.add(tid)
                results.append({"topic_id": tid, "title": item["title"],
                                "skipped": f"课题 {tid} 正被另一进程处理（per-topic 锁忙），本次跳过"})
                # v9.0.35：两路并行时「锁忙」只说明另一路在做它，不说明没活干——接着找下一个本路
                # 没碰过、也没撞过锁的课题。至多 _BUSY_REFILL_MAX 次：队列里只剩别路在做的事就收工，别空转。
                if (budget is not None and budget.fits(MIN_VIABLE_S)
                        and len(attempted) < max_items and busy_fills < _BUSY_REFILL_MAX):
                    nxt = _next_unattempted(len(batch) + 1, attempted, rework_quota, skip=busy)
                    if nxt is not None:
                        busy_fills += 1
                        batch.append(nxt)
                continue
        try:
            prev_touch = None
            if not dry_run:
                # v9.0.21：公平队首的排序依据（失败也算触碰 → 当天排到同阶段队尾）
                prev_touch = _peek_worker_attempt(tid)
                _touch_worker_attempt(tid)
            attempted.add(tid)
            processed_tids.append(tid)
            if not item.get("rework"):
                n_slots_used += 1
            _process_one(item, tid, dry_run, runner, llm_fn, gate, auto_repair_on,
                         results, run_failed, extra_paths, budget,
                         topic_locked=tguard is not None)
        finally:
            if tguard is not None:
                tguard.__exit__(None, None, None)
        if not dry_run:
            # v9.0.27：一步都没跑成（墙内预算放不下）不算触碰——还原触碰时间，下一跑仍排最前
            _settle_touch(tid, prev_touch, _stalled(results))
        # v9.0.21：限流型失败不烧天——课题已回队尾（触碰时间已更新），当场取下一个
        # 未处理课题续跑（至多 _FALLBACK_MAX_EXTRA 个）。依据：2026-12-08 09:31 限流
        # 失败、09:47 同日重试即成功——配额分钟级恢复，弃整天是纯浪费。
        if (not dry_run and len(fallback_used) < _FALLBACK_MAX_EXTRA
                and results and _quota_type_failure(results[-1])):
            nxt = _next_unattempted(n_slots_used + 1, attempted, rework_quota, skip=busy)
            if nxt is not None:
                fallback_used.append(nxt["topic_id"])
                batch.append(nxt)
        elif (fill and budget is not None and len(attempted) < max_items
                and budget.fits(MIN_VIABLE_S) and not _stalled(results)):
            nxt = _next_unattempted(len(batch) + 1, attempted, rework_quota, skip=busy)
            if nxt is not None:
                filled.append(nxt["topic_id"])
                batch.append(nxt)
    # v9.0.35：队列做完墙时还有富余 → 补审还没审过的达标包（只记录不拦截；墙时见底时不做）
    reviews = _review_fill(cfg, budget, runner=runner) if not dry_run else {"results": []}
    out = _run_daily_tail(batch, results, run_failed, extra_paths, quota, dry_run, tids=processed_tids)
    line = _review_line(reviews)
    if line:
        out["reviews"] = reviews["results"]
        out["summary"] = (out["summary"] + "；" if out.get("summary") else "") + line
    out["rework_quota"] = rework_quota
    if budget is not None:
        out["wall_budget"] = budget.describe()
    if fallback_used:
        out["fallback"] = fallback_used
    if filled:
        out["filled"] = filled
    return out


def _stalled(results: List[Dict[str, Any]]) -> bool:
    """上一项是不是「一步都没跑成就收尾」（墙时连第一步都放不下）——是就别再轮换队列。"""
    if not results:
        return False
    if results[-1].get("budget_starved"):        # v9.0.36：精修因墙时放不下而延后，同样不算触碰
        return True
    dive = results[-1].get("deep_dive") or {}
    info = dive.get("interrupted") or {}
    return bool(info) and not int(info.get("ran") or 0)


def _next_unattempted(slots: int, attempted: set, rework_quota: int,
                      skip: Optional[set] = None) -> Optional[Dict[str, Any]]:
    """当日续跑取下一个未处理课题（v9.0.21）：重查队列——刚失败的课题已被触碰、
    排到同阶段队尾，未处理过的先回来；全部处理过则返回 None。
    skip（v9.0.35）：本路撞过锁的课题（另一路正在处理）不再取。"""
    skip = skip or set()
    for item in queue_head(slots, ready_limit=rework_quota):
        if item["topic_id"] not in attempted and item["topic_id"] not in skip:
            return item
    return None


def _process_one(item: Dict[str, Any], tid: str, dry_run: bool, runner, llm_fn, gate,
                 auto_repair_on: bool, results: List[Dict[str, Any]],
                 run_failed: List[Dict[str, str]], extra_paths: List[str],
                 budget: Optional[WallBudget] = None, topic_locked: bool = False) -> None:
    """处理队列中的一个课题（深研 → 组装 → 自检 → 修复 → 仲裁）。从 _run_daily 拆出以便 per-topic 锁包裹。

    topic_locked：调用方此刻持有这个课题的每课题锁（非干跑时恒为真）——锁内的步骤要复用它，不能再拿一次。
    """
    if item.get("polish"):                       # v9.0.36：精修项（达标的包按判官建议改进）
        _polish_one(item, tid, dry_run, runner, llm_fn, gate, results, run_failed, extra_paths,
                    budget, topic_locked=topic_locked)
        return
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
        dive = deep_research.deep_dive(tid, dry_run=dry_run, runner=runner, budget=budget)
        if dive.get("stage_dir_conflict"):
            results.append({"topic_id": tid, "title": item["title"], "deep_dive": dive,
                            "assemble": {"skipped": "阶段目录冲突"},
                            "check": {"skipped": "阶段目录冲突"}})
            return
        if dive.get("interrupted"):
            # v9.0.27：墙内预算用尽主动收尾——包还没做完，不组装、不自检、不送审
            # （拿半成品去验收只会造出一批假缺口，再触发几轮注定失败的重研）。
            results.append({"topic_id": tid, "title": item["title"], "why": item.get("why", ""),
                            "deep_dive": {k: v for k, v in dive.items() if k != "steps_run"},
                            "assemble": {"skipped": "深研未走完（墙内预算）"},
                            "check": {"skipped": "深研未走完（墙内预算）"}})
            return
        assemble.assemble_report(tid, dry_run=dry_run)
        chk = acceptance.check_topic(tid, dry_run=dry_run, count_failures=True, llm_fn=llm_fn, gate=gate) \
            if not dive.get("gaps") else {"skipped": "深研有缺口"}
    # v8.0.167 + v8.0.208：自检不过 → 自动修复 → 复检；机械全过 → 送审（判官只判）；
    # 被退回 → 入优化队列 → 本次至多 1 轮（带意见重研 → 复检 → 送审），没过的留在队列里下次排最前
    chk, log = exit_review.fix_until_pass(tid, chk, dry_run=dry_run, runner=runner, llm_fn=llm_fn, gate=gate,
                                          count_failures=True, enabled=auto_repair_on, wall_budget=budget)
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
    review_note = ""
    if verdict.get("exit_passed") and not dry_run and not dive.get("gaps"):
        # v8.0.171：达标的包顺带核实参考文献（arXiv / Crossref，零 LLM，只查不改；失败不影响主流程）
        from . import refcheck
        refcheck.run_after_pass(tid)
        # v9.0.35：达标后顺带做物理审读（只记录不拦截）——墙时够才起，不够的留给队列空时的补审
        review_note = _review_after_pass(tid, budget, runner=runner, locked=topic_locked)
    arb_report = str((verdict.get("arbitration") or {}).get("report") or "")
    if arb_report and not dry_run:
        # 出口仲裁的报告随本次快照一起入库（带记忆复审以 _audit/arbiter-*.json 为准）
        p = _C.TOPICS_ROOT / "_audit" / arb_report
        if p.exists() and str(p) not in extra_paths:
            extra_paths.append(str(p))
    results.append({"topic_id": tid, "title": item["title"], "why": item.get("why", ""),
                    "deep_dive": {**{k: v for k, v in dive.items() if k != "steps_run"}, "error": err},
                    "physics_review": review_note,
                    "repair": _repair_view(log),
                    "fix": {k: v for k, v in (chk.get("fix") or {}).items() if k != "mechanical"},
                    "check": {**{k: v for k, v in (chk if isinstance(chk, dict) else {"skipped": chk}).items()
                                 if k not in ("verdict", "fix")},
                              "passed": bool(verdict.get("passed")), "gaps": verdict.get("gaps", []),
                              "exit_passed": bool(verdict.get("exit_passed")),
                              "arbitration": verdict.get("arbitration"),
                              "stage_dir_conflict": bool((chk if isinstance(chk, dict) else {}).get("stage_dir_conflict"))}
                    if isinstance(chk, dict) else chk})


def _polish_one(item: Dict[str, Any], tid: str, dry_run: bool, runner, llm_fn, gate,
                results: List[Dict[str, Any]], run_failed: List[Dict[str, str]], extra_paths: List[str],
                budget: Optional[WallBudget] = None, topic_locked: bool = False) -> None:
    """精修一项（v9.0.36）：在每日 worker 的每课题锁里跑 polish.run，结果记进 results。

    墙时放不下 → 延后且不算触碰（下一跑仍排最前）；agent 没产出才算运行失败（回滚不算——
    那是判官说改坏了，原稿已经放回）。稿子定型后顺手做物理审读，省得再排一次队。
    """
    from . import polish
    try:
        res = polish.run(tid, runner=runner, llm_fn=llm_fn, gate=gate, budget=budget,
                         dry_run=dry_run, locked=topic_locked)
    except Exception as e:  # noqa: BLE001 —— 增益步骤：任何异常只记录
        res = {"topic_id": tid, "ok": False, "status": "failed", "error": f"{type(e).__name__}: {e}"}
    report = str(res.get("report") or "")
    if report and not dry_run:
        # 复审的报告（回滚时已作废）随本次快照一起入库
        p = _C.TOPICS_ROOT / "_audit" / report
        if p.exists() and str(p) not in extra_paths:
            extra_paths.append(str(p))
    entry: Dict[str, Any] = {"topic_id": tid, "title": item["title"], "why": item.get("why", ""),
                             "polish": res}
    if res.get("deferred"):
        entry["skipped"] = res["deferred"]
        entry["budget_starved"] = True
    elif res.get("status") == "failed":
        run_failed.append({"topic_id": tid, "error": f"精修：{str(res.get('error') or '')[:120]}"})
    elif res.get("nothing"):
        entry["skipped"] = "未精修：" + str(res.get("error") or "")
    if not dry_run and not entry.get("skipped"):
        entry["physics_review"] = _review_after_pass(tid, budget, runner=runner, locked=topic_locked)
    results.append(entry)


def _run_daily_tail(batch: List[Dict[str, Any]], results: List[Dict[str, Any]],
                    run_failed: List[Dict[str, str]], extra_paths: List[str],
                    quota: int, dry_run: bool, tids: Optional[List[str]] = None) -> Dict[str, Any]:
    """汇总 + 快照提交（从 _run_daily 拆出）。"""
    out = {
        "success": True,
        "quota": quota,
        "processed": len([r for r in results if not r.get("skipped")]),
        "results": results,
        "summary": "；".join(f"{r['topic_id']}: {_one_line(r)}" for r in results),
    }
    if run_failed:
        out["run_failed"] = run_failed
    if not dry_run:
        # v8.0.163：无人值守的产出写完即提交，生产数据不悬在未提交状态
        # （2026-11-23 教训：worker 产出数小时未提交，被一次 git 回退吞掉）
        # v9.0.27：只提交真处理过的课题——墙时见底被跳过的那些没动过，不必进快照。
        tids = [item["topic_id"] for item in batch] if tids is None else tids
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


def _review_after_pass(tid: str, budget: Optional[WallBudget], runner=None, locked: bool = False) -> str:
    """达标后顺带做一次物理审读（只记录不拦截）。返回一行摘要；没做或没产出也如实写。

    审读是增益步骤：开关、墙时、任何异常都不会影响晋级与提交。
    locked：本函数在 _run_daily 的每课题锁里被调——审读必须复用这把锁（flock 不可重入），
    自己再拿一次会永远「锁忙」，那条路径上的审读就一次都不会发生。
    """
    try:
        if not _config().get("physics_review_enabled", True):
            return ""
        from . import polish
        if polish.why(tid):
            # v9.0.36：这个包还要精修一轮，稿子会再变——审读放到精修之后，省一次重审
            return "物理审读留给精修之后"
        if budget is not None and not budget.fits(physics_review.REVIEW_ESTIMATE_S):
            return "物理审读留给后面的跑（墙时不够）"
        res = physics_review.review_topic(tid, runner=runner, locked=locked, budget=budget)
        if res.get("ok"):
            return "物理审读：" + physics_review.summary_line({"physics_review": res})
        return "物理审读未产出" if res.get("error") else ""
    except Exception as e:  # noqa: BLE001
        return f"物理审读出错（{type(e).__name__}）"


def _review_fill(cfg: Dict[str, Any], budget: Optional[WallBudget], runner=None) -> Dict[str, Any]:
    """队列做完（或本来就空）而墙时还有富余：补审还没审过的达标包。

    产线提额后一天有 6 跑 × 2 路，输入跟不上时这里有空闲；拿空闲补质量标尺，不额外占产能。
    开关 `physics_review_fill`（缺省开）、每次至多 `physics_review_fill_max` 个（缺省 3）。
    审读完自己提交（写完即提交纪律）：这些课题不在本次队列的快照路径里。
    """
    empty: Dict[str, Any] = {"results": []}
    if not (bool(cfg.get("physics_review_fill", True)) and bool(cfg.get("physics_review_enabled", True))
            and (budget is None or budget.fits(physics_review.REVIEW_ESTIMATE_S))):
        return empty
    try:
        limit = int(cfg.get("physics_review_fill_max", 3) or 3)
        out = physics_review.review_ready(limit=limit, runner=runner, budget=budget)
    except Exception as e:  # noqa: BLE001 —— 增益步骤：任何异常只记录
        return {"results": [], "error": f"{type(e).__name__}: {e}"}
    done = [r["topic_id"] for r in out["results"] if r.get("ok")]
    # v9.0.40：没出件的尝试也会在课题卡上记一笔——动过的课题一并提交（首夜两次都没出件，课题卡记录悬到了人工补提交）
    touched = [r["topic_id"] for r in out["results"] if r.get("ok") or r.get("error")]
    if touched:
        try:
            from . import overview
            snapshot.commit_topics(touched, f"topics: 物理审读（队列空闲补审）{len(done)}/{len(touched)} 个出件",
                                   extra_paths=[str(overview.refresh_path())])
        except Exception:  # noqa: BLE001 —— 提交失败不影响审读件
            pass
    return out


def _review_line(reviews: Dict[str, Any]) -> str:
    """补审结果的汇总行（cron 日志用）：个数在前，逐包结论在后。"""
    rs = reviews.get("results") or []
    if not rs:
        return ""
    ok = [r for r in rs if r.get("ok")]
    bad = [r for r in rs if r.get("error")]
    line = f"物理审读 {len(ok)} 个"
    if reviews.get("stopped_by_budget"):
        line += "（墙时用尽，其余留给下一跑）"
    if ok:
        line += "：" + "；".join(
            f"{r['topic_id']} {physics_review.summary_line({'physics_review': r})}" for r in ok)
    if bad:
        # v9.0.40：原因写进日志行——首夜只打印了「未产出 2 个」，为什么得翻 critic 的会话库才知道
        line += f"；未产出 {len(bad)} 个：" + "；".join(
            f"{r['topic_id']} {str(r.get('error') or '')[:70]}" for r in bad)
    return line


def _one_line(r: Dict[str, Any]) -> str:
    """单课题汇总行（cron 日志用）。"""
    if r.get("skipped"):
        return "○ " + str(r["skipped"])
    if r.get("polish"):                          # v9.0.36：精修项（稿子定型后可能带着一行审读结论）
        from . import polish
        return polish.one_line(r["polish"]) + ("；" + str(r["physics_review"]) if r.get("physics_review") else "")
    info = (r.get("deep_dive") or {}).get("interrupted") or {}
    if info:
        # v9.0.27：墙内预算主动收尾——不是缺口、不是失败，下一跑按 pending 续研
        return f"◐ 墙内预算收尾（{info.get('reason', '')}）：{','.join(info.get('pending') or [])} 交给下一跑续研"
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
        if r.get("physics_review"):
            tag += "；" + str(r["physics_review"])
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
    # v9.0.27：墙内预算与中断收尾的口径
    assert _one_line({"skipped": "墙内预算见底，留给下一跑"}) == "○ 墙内预算见底，留给下一跑"
    line3 = _one_line({"deep_dive": {"interrupted": {"reason": "墙内预算用尽", "pending": ["supplement"], "ran": 4}},
                       "check": {"skipped": "深研未走完（墙内预算）"}})
    assert line3 == "◐ 墙内预算收尾（墙内预算用尽）：supplement 交给下一跑续研", line3
    assert _stalled([{"deep_dive": {"interrupted": {"ran": 0}}}]) is True
    assert _stalled([{"deep_dive": {"interrupted": {"ran": 3}}}]) is False
    assert _stalled([]) is False and _stalled([{"check": {}}]) is False
    assert _make_budget({"daily_wall_s": 0}) is None, "daily_wall_s=0 关闭预算"
    assert _make_budget({"daily_wall_s": "abc"}) is None, "配置写坏不崩，退回不设预算"
    b = _make_budget({})
    assert b is not None and b.total_s == DEFAULT_WALL_S and b.safety_s == DEFAULT_SAFETY_S
    assert b.fits(MIN_VIABLE_S) and not b.expired()
    print("✓ topic_pipeline.daily 自检通过")


if __name__ == "__main__":
    _self_check()

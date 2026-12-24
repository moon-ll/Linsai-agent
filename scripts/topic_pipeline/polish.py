# -*- coding: utf-8 -*-
"""课题启动包管线——精修轮（v9.0.36）：把判官留给通过包的建议用起来。限一轮，改坏了回滚。

为什么需要：出口仲裁通过的包，判官常同时留几条「不阻塞开工的改进」（suggestions）。2026-12-23 实况：
45 个达标包全部带着建议，共 100 条——没有任何环节去用它们：pass 即出队，包就此定型。

做法（每个包至多一轮）：一次 writer 会话，**在原稿上**逐条落实建议。
    可改的文稿：03_scheme/scheme.md（方案主报告）、03_scheme/scheme-supplement.md（方案补充材料）、
    research-report.md（课题主报告）、research-report-supplement.md（方法学补充材料）。
    不许改 02_problem/problem.md（问题定位——改它等于换课题），也不许改文献库与背景材料。
    为什么是一次会话而不是按步重做：这些建议大多是跨文件的一致性问题（判据口径表的编号、主报告与补充材料
    的交叉引用、两处口径不一），拆成三步各改各的文件反而对不齐；一次会话也更省。
    改前把四份文稿备份到 _attempts/<时间戳>/pre-polish/（原稿留在原位，agent 读的就是它）。
    改完 → 重组装 → 机械十三项（不计补齐次数）→ 再送审：
        机械全过且仲裁仍 pass → **保留**（新稿生效，记 polish_rounds）；
        否则 → **回滚**：原稿放回、这一轮的仲裁报告作废（voided）、状态里的仲裁结论还原为精修前那一次
        ——包回到精修前「达标」的样子；精修稿留底 _attempts/<时间戳>/polished/，供人查看或手动采用。

「改坏了」的判据是「不再达标」，不是分数：判官逐维打分有 ±1 的抖动，拿分数当门槛会把改得不错的稿子
也回滚掉；仍达标就保留，分数变化如实记下来。

触发：每日 worker 的 ready 返工列（单列配额，排在真正的返工之后——先保达标，再求更好）；
人工 `--polish <id>|all`。开关 `workbench.json` 的 `polish_enabled`（缺省开），轮数上限 `polish_limit`
（缺省 1）。墙时：一次精修约 25 分钟 + 复审，放不下就留给下一跑。
agent 没产出 / 没改动 → 这一轮算用掉（不给达标的包留下任何缺口）；接口故障 → 不消耗轮数，连续 2 次后
不再自动重试。进程中途被杀 → 状态里留着 polish_running（pid 已死），下一次排队前自动把原稿放回。

用法示例：
    python3 scripts/topic_pipeline.py --polish general-xxx-20261221 [--dry-run]
    python3 scripts/topic_pipeline.py --polish all
"""
from __future__ import annotations

import shutil
from pathlib import Path
from typing import Any, Dict, List, Optional

from . import acceptance, arbiter, assemble, exit_review, state
from .card import append_card_event
from .writing_standard import main_report_standard, scheme_standard, supplement_standard

#: 每个包至多几轮精修（配置 polish_limit 可调，下限 1）
POLISH_LIMIT = 1
#: 一次精修的墙内估算（秒）。只用于「还够不够起这一步」；writer 的超时另按剩余墙时压。
#: v9.0.42：2100 → 900。首日实测 4 次精修 3.1–5.7 分钟（均值 4.4）；估 35 分钟等于要求 lane 还剩半小时以上
#: 才肯接活——新候选一多，忙碌的 lane 剩十几二十分钟时把精修一推再推（12-24 七次「墙内预算放不下精修」），
#: 这段时间就空转了。
POLISH_ESTIMATE_S = 900
#: writer 的标称超时（秒）；hermes 调用另有墙钟硬顶
POLISH_TIMEOUT_S = 1800
#: writer 写「处理说明」的位置（给人看，不进交付）
NOTE_REL = "05_review/polish-note.md"
#: 暂时性失败连续几次后不再自动重试
TRANSIENT_MAX = 2
#: 精修可以改的文稿（相对课题目录）；问题定位不在其中
TARGETS = ("03_scheme/scheme.md", arbiter.SUPPLEMENT_REL, arbiter.MAIN_REPORT_REL, arbiter.MAIN_SUPPLEMENT_REL)
#: 精修前后要原样保住 / 还原的状态字段：仲裁结论与队列成员身份（回滚时用）
ARB_STATE_KEYS = ("arbitration", "arbitral_gaps", "check_gaps", "optimize_queued_at",
                  "last_arbitration_attempt", "unjudged_streak", "unjudged_transient", "unjudged_exhausted")

_LABEL = {"03_scheme/scheme.md": "方案主报告", arbiter.SUPPLEMENT_REL: "方案补充材料",
          arbiter.MAIN_REPORT_REL: "课题主报告（最终交付）",
          arbiter.MAIN_SUPPLEMENT_REL: "方法学补充材料（最终交付）"}


def enabled() -> bool:
    """开关（workbench.json 的 polish_enabled，缺省开）。配置读不到按关处理——精修是增益，不该因读错配置而乱跑。"""
    try:
        from . import daily
        return bool(daily._config().get("polish_enabled", True))
    except Exception:  # noqa: BLE001
        return False


def limit() -> int:
    try:
        from . import daily
        return max(1, int(daily._config().get("polish_limit", POLISH_LIMIT) or POLISH_LIMIT))
    except Exception:  # noqa: BLE001
        return POLISH_LIMIT


def heal_interrupted(topic_id: str) -> bool:
    """上一次精修中途被杀（polish_running 的 pid 已不在）→ 把原稿放回、清标记。没这回事返回 False。

    不处理的话，包会带着「改了一半、哈希已变」的稿子去排返工队列，被判官按半成品退回。
    pid 还活着的（另一路正在精修）不动。
    """
    try:
        rec = state.get_topic(state.load_state(), topic_id) or {}
        run = rec.get("polish_running")
        if not isinstance(run, dict) or not run.get("pid"):
            return False
        import os
        try:
            os.kill(int(run["pid"]), 0)
            return False                        # 还在跑
        except ProcessLookupError:
            pass
        except (PermissionError, ValueError, TypeError):
            return False
        stamp = str(run.get("stamp") or "")
        tdir = state.topic_dir(topic_id)
        restored = _restore_backup(Path(tdir), stamp) if (tdir and stamp) else []
        _clear_running(topic_id)
        if tdir and restored:
            append_card_event(Path(tdir) / "topic-card.md",
                              f"{state._now()} 上次精修中途被打断（pid {run['pid']} 已不在），原稿已放回："
                              f"{'、'.join(restored)}")
        return bool(restored)
    except Exception:  # noqa: BLE001 —— 自愈是增益步骤
        return False


def status(topic_id: str, record: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """这个包现在能不能精修（零 LLM，只读）。Returns {eligible, reason, suggestions, record}。

    逐项排除（从便宜到贵）：不在 ready / 挂起 / 正在深研 / 有待修的缺口 / 仲裁门关着 / 最新仲裁不是 pass 或已过期 /
    判官没留建议 / 轮数用完 / 接口故障连败 / 包里没有两份交付 / 机械十三项本来就没有全过。
    最后一项是只读复判：不达标的包先走修复，不在它上面精修。
    """
    out: Dict[str, Any] = {"eligible": False, "reason": "", "suggestions": [], "record": record or {}}
    if not enabled():
        return dict(out, reason="精修未启用（polish_enabled=false）")
    heal_interrupted(topic_id)
    rec = state.get_topic(state.load_state(), topic_id) or {}
    tdir = state.topic_dir(topic_id)
    if rec.get("stage") != "ready" or not tdir:
        return dict(out, reason="不在 ready 阶段")
    if rec.get("needs_human"):
        return dict(out, reason="已挂 needs_human")
    from . import deep_research
    if deep_research.deep_dive_in_progress(topic_id):
        return dict(out, reason="深研进行中")
    if rec.get("check_gaps") or rec.get("deep_dive_gaps") or rec.get("arbitral_gaps"):
        return dict(out, reason="还有待修的缺口，先修复")
    if not arbiter.exit_gate_on():
        return dict(out, reason="出口仲裁门关着，精修后无从复核")
    record = record or arbiter.latest_record(topic_id) or {}
    out["record"] = record
    if record.get("verdict") != "pass":
        return dict(out, reason="最新一次仲裁不是 pass")
    if not record.get("digest") or record.get("digest") != arbiter._scheme_digest(Path(tdir)):
        return dict(out, reason="仲裁结论已过期（稿子改过）")
    suggestions = [str(s).strip() for s in (record.get("suggestions") or []) if str(s).strip()]
    if not suggestions:
        return dict(out, reason="判官没有留建议")
    if int(rec.get("polish_rounds") or 0) >= limit():
        return dict(out, reason="精修轮已用完")
    if int(rec.get("polish_transient") or 0) >= TRANSIENT_MAX:
        return dict(out, reason="精修连续遇接口故障，不再自动重试")
    if not arbiter.has_delivery(Path(tdir)):
        return dict(out, reason="包里没有两份交付")
    try:
        verdict = acceptance.check_topic(topic_id, dry_run=True).get("verdict") or {}
    except Exception as e:  # noqa: BLE001 —— 复判读不了就别精修
        return dict(out, reason=f"机械复判失败：{type(e).__name__}")
    if not verdict.get("passed") or verdict.get("dir_issues"):
        return dict(out, reason="机械验收本来就没有全过，先修复")
    return dict(out, eligible=True, suggestions=suggestions)


def why(topic_id: str, record: Optional[Dict[str, Any]] = None) -> str:
    """每日队列里的返工理由（不适合精修返回空串）。"""
    st = status(topic_id, record=record)
    if not st["eligible"]:
        return ""
    return f"精修：判官留了 {len(st['suggestions'])} 条建议未处理"


def candidates() -> List[str]:
    """所有可以精修的包：最久未被 worker 触碰的排最前（与每日队列同一口径）。"""
    from . import daily
    data = state.load_state()
    out = [tid for tid in state.list_by_stage(data, "ready") if status(tid)["eligible"]]
    return sorted(out, key=lambda t: (daily._fair_key(state.get_topic(data, t) or {}), t))


def build_prompt(topic_id: str, tdir: Path, suggestions: List[str], targets: List[str]) -> str:
    """精修提示词：一次 writer 会话，在原稿上逐条落实建议。"""
    listed = "\n".join(f"- `{tdir / rel}`（{_LABEL.get(rel, rel)}）" for rel in targets)
    return (
        f"你是林赛研究工作台的深度研究执行者，现在做的是**精修**。课题目录：{tdir}\n"
        f"课题：{topic_id}\n\n"
        "【精修：按出口仲裁的补强建议改进启动包——不是返工】启动包已经达标（机械十三项全过、出口仲裁 pass）。"
        "判官通过的同时留了下面几条不阻塞开工的改进建议，逐条落实：\n"
        + "\n".join(f"· 建议 {i + 1}：{g}" for i, g in enumerate(suggestions))
        + f"\n\n【可改的文稿——只在原稿上改】\n{listed}\n"
        "不许改 `02_problem/problem.md`（问题定位——改它等于换课题）、`01_background/`、`04_references/`、"
        "`topic-report.md`（由管线从正文组装）、课题卡，以及课题目录以外的任何东西（项目代码、脚本、配置、"
        "知识库——改了会被护栏回滚并留档）。\n\n"
        "【做法】\n"
        "① 先把四份文稿与建议通读一遍，再动手。建议指向哪个文件、哪一节，就改到哪里；涉及跨文件一致的"
        "（判据与口径表的编号、主报告指向补充材料的小节号、两处口径不一、同一个数两种写法），把相关文件一并改齐。\n"
        "② 最小必要修改：没被建议点名的段落原样保留，**不要整篇重写**——没被点名的地方重写一遍，会把已经"
        "达标的内容改坏。已经达标的结构不动（步骤与五要素、五个一级标题、不加二级切块、不引入内部编号）。\n"
        "③ 各守规范（见文末）：方案主报告 ≤8000 字且步骤 / 判据 / 口径表编号齐全；课题主报告是申请书体、"
        "不写申请人相关内容；补充材料每个理论对象与方法都给定义、公式、构造与物理内涵。\n"
        "④ 引用只写文献表里核得上的条目，不凭记忆补文献与 DOI；[ref:…] 只用来指 references.bib 里的条目。"
        "**不要删**正文里已有的 `[[知识库页]]` 链接与 `[ref:…]` 引用——验收要求正文有一定数量的内联链接、引用全部"
        "可解析，删了会判不过；建议里说「改成自然语言」的，保留链接、把说明补在旁边。\n"
        "⑤ 核实后认为某条建议不该采纳的，不采纳。\n"
        f"⑥ 另写一份处理说明：`{tdir / NOTE_REL}`——逐条写「建议 → 采纳：改在哪 / 不采纳：理由」，"
        "不超过 600 字；它给人看，不进任何文稿。\n"
        "【纪律】只写课题目录里的文件；临时脚本写到系统临时目录、文件名带课题 ID 前缀。\n"
        "【时间预算】本次限时 30 分钟：每改完一个文件立刻保存，先改后核，不要把时间花在核验与模拟上；"
        "改不完的留着不改，也不要为了赶时间把没把握的内容写进去。\n\n"
        "【规范 · 方案主报告】\n" + scheme_standard(tdir)
        + "\n\n【规范 · 课题主报告】\n" + main_report_standard()
        + "\n\n【规范 · 方法学补充材料】\n" + supplement_standard()
    )


def run(topic_id: str, runner=None, llm_fn=None, gate: Optional[bool] = None, budget=None,
        dry_run: bool = False, locked: bool = False) -> Dict[str, Any]:
    """对一个达标的包做一轮精修。

    Args:
        runner: hermes 执行函数的注入点（测试用）；缺省 run_hermes
        llm_fn: 复审判官的注入点（测试用）；缺省走 llm_gateway
        gate: 出口仲裁门的显式开关（测试用）
        budget: 墙内时间预算；放不下就延后（deferred），不触碰任何东西
        locked: 调用方已持有这个课题的每课题锁（每日 worker；flock 不可重入，同 physics_review）

    Returns:
        {topic_id, status: kept|rolled_back|unchanged|failed|transient, suggestions, before, after,
         report, why?, rollback?, error?, elapsed_s}；没做成时另带 nothing / deferred / skipped 之一。
    """
    st = status(topic_id)
    if not st["eligible"]:
        return {"topic_id": topic_id, "ok": False, "nothing": True, "error": st["reason"]}
    suggestions = st["suggestions"]
    if dry_run:
        return {"topic_id": topic_id, "ok": True, "dry_run": True, "opinions": suggestions}
    if budget is not None and not budget.fits(POLISH_ESTIMATE_S):
        return {"topic_id": topic_id, "ok": False, "deferred": "墙内预算放不下精修，留给下一跑"}
    if locked:
        return _run_locked(topic_id, suggestions, st["record"], runner, llm_fn, gate, budget)
    guard = None
    try:
        guard = state.topic_lock(topic_id, blocking=False)
        guard.__enter__()
    except TimeoutError:
        return {"topic_id": topic_id, "ok": False, "skipped": "课题正被另一进程处理，本次不精修"}
    try:
        return _run_locked(topic_id, suggestions, st["record"], runner, llm_fn, gate, budget)
    finally:
        guard.__exit__(None, None, None)


def _run_locked(topic_id: str, suggestions: List[str], record: Dict[str, Any], runner, llm_fn,
                gate: Optional[bool], budget=None) -> Dict[str, Any]:
    from . import deep_research
    from .hermes_runner import is_transient_error, run_hermes
    tdir = Path(state.topic_dir(topic_id))
    before_state = _snapshot_state(topic_id)
    stamp = state._now().replace("-", "").replace(":", "")
    targets = _backup(tdir, stamp)
    out: Dict[str, Any] = {
        "topic_id": topic_id, "suggestions": suggestions, "targets": targets, "stamp": stamp,
        "before": {"verdict": "pass", "scores": dict(record.get("scores") or {}),
                   "report": record.get("report"), "digest": record.get("digest")},
    }
    _set_running(topic_id, stamp)
    # v9.0.42：起步估算放低了，writer 的超时就要按剩余墙时压（此前是定值 1800 秒）——否则临近墙时起的精修
    # 会越过这一跑的收尾提交。账本没有 clamp（测试替身）就按标称值。
    clamp = getattr(budget, "clamp", None)
    timeout = int(clamp(POLISH_TIMEOUT_S)) if callable(clamp) else POLISH_TIMEOUT_S
    try:
        res = deep_research._call_runner(runner or run_hermes, "writer",
                                         build_prompt(topic_id, tdir, suggestions, targets),
                                         timeout, "精修")
    except Exception as e:  # noqa: BLE001 —— 精修是增益步骤：任何异常都要走到「原稿放回」
        res = {"success": False, "error": f"{type(e).__name__}: {e}"}
    finally:
        _clear_running(topic_id)
    out["elapsed_s"] = float(res.get("elapsed_s") or 0)
    out["error"] = str(res.get("error") or "")[:200]
    after_digest = arbiter._scheme_digest(tdir)
    if after_digest == out["before"]["digest"]:
        # 没改动。备份与原稿相同，撤掉（_attempts/ 的存在会被总览当成「修复过」）
        _drop_backup(tdir, stamp)
        failed = not res.get("success")
        transient = failed and is_transient_error(out["error"])
        kind = "transient" if transient else ("failed" if failed else "unchanged")
        _record(topic_id, tdir, kind, out, transient=transient)
        return dict(out, ok=False, status=kind)
    out["changed"] = [rel for rel in targets                 # 保持 TARGETS 的顺序：方案在前、交付在后
                      if not _same(tdir / rel, tdir / "_attempts" / stamp / "pre-polish" / rel)]

    # 改过了（以产物为准，agent 自报失败也算）：重组装 → 机械十三项（不计补齐次数）→ 再送审
    assemble.assemble_report(topic_id)
    chk = exit_review.arbitrate_into(
        topic_id, acceptance.check_topic(topic_id, count_failures=False), gate, llm_fn)
    v = chk.get("verdict") or {}
    arb = v.get("arbitration") or {}
    verdict = str(arb.get("verdict") or "")
    mechanical = bool(v.get("passed")) and not chk.get("stage_dir_conflict")
    out["after"] = {"verdict": verdict, "scores": dict(arb.get("scores") or {}), "report": arb.get("report"),
                    "gaps": [str(g) for g in (arb.get("gaps") or [])], "digest": after_digest}
    if mechanical and verdict == "pass":
        _record(topic_id, tdir, "kept", out)
        return dict(out, ok=True, status="kept", report=arb.get("report"))

    if not mechanical:
        why = "机械验收不过：" + ",".join(v.get("gaps") or ["目录冲突"])
    elif verdict in ("weak", "fail"):
        why = f"复审 {verdict}（{len(arb.get('gaps') or [])} 条意见）"
    else:
        why = f"复审未判（{str(arb.get('reason') or '')[:60]}）"
    rolled = _rollback(topic_id, tdir, stamp, before_state, arb.get("report"), why)
    _record(topic_id, tdir, "rolled_back", out, why=why, rollback=rolled)
    return dict(out, ok=False, status="rolled_back", rolled_back=True, why=why,
                rollback=rolled, report=arb.get("report"))


def _same(a: Path, b: Path) -> bool:
    try:
        return a.exists() and b.exists() and a.read_bytes() == b.read_bytes()
    except OSError:
        return False


def _backup(tdir: Path, stamp: str) -> List[str]:
    """把现有文稿复制到 _attempts/<stamp>/pre-polish/（原稿留在原位）。Returns 备份了的相对路径。

    放在 pre-polish/ 子目录：_attempts/<stamp>/03_scheme/scheme.md 这个位置被「迁移稿是否重做过」的判定
    当作证据，备份不能冒充它。
    """
    done: List[str] = []
    for rel in TARGETS:
        src = tdir / rel
        if not src.exists():
            continue
        dst = tdir / "_attempts" / stamp / "pre-polish" / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src, dst)
        done.append(rel)
    return done


def _drop_backup(tdir: Path, stamp: str) -> None:
    """没改动时撤掉这次备份：它与原稿相同，而 _attempts/ 的存在会被总览当成「修复过」。
    只删空目录——同一秒里若还有别的归档，留着。"""
    att = tdir / "_attempts"
    shutil.rmtree(att / stamp / "pre-polish", ignore_errors=True)
    for d in (att / stamp, att):                # 只删空目录：同一秒里若还有别的归档，留着
        try:
            d.rmdir()
        except OSError:
            pass


def _restore_backup(tdir: Path, stamp: str) -> List[str]:
    """把 pre-polish/ 里的原稿放回原位；与原稿不同的现行稿留底到 polished/（备份不删除）。"""
    back: List[str] = []
    base = tdir / "_attempts" / stamp
    for rel in TARGETS:
        orig = base / "pre-polish" / rel
        if not orig.exists():
            continue
        cur = tdir / rel
        if cur.exists() and not _same(cur, orig):
            keep = base / "polished" / rel
            keep.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(cur, keep)
        if not _same(cur, orig):
            cur.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(orig, cur)
            back.append(rel)
    return back


def _snapshot_state(topic_id: str) -> Dict[str, Any]:
    rec = state.get_topic(state.load_state(), topic_id) or {}
    return {k: rec[k] for k in ARB_STATE_KEYS if k in rec}


def _restore_state(topic_id: str, before_state: Dict[str, Any]) -> None:
    """把仲裁相关的状态字段还原成精修前的样子（此前没有的键删掉）。"""
    with state.state_lock():
        data = state.load_state()
        rec = state.get_topic(data, topic_id)
        if rec is None:
            return
        for k in ARB_STATE_KEYS:
            if k in before_state:
                rec[k] = before_state[k]
            else:
                rec.pop(k, None)
        state.save_state(data)


def _void_report(topic_id: str, report: Optional[str], reason: str) -> str:
    """作废这一轮复审的报告（报告只记这一个包时才动）。作废后 latest_record 回到精修前那一次 pass。"""
    if not report:
        return ""
    path = arbiter._audit_dir() / str(report)
    try:
        import json
        from common import save_json
        data = json.loads(path.read_text(encoding="utf-8"))
        results = data.get("results") or []
        if len(results) != 1 or (results[0] or {}).get("topic_id") != topic_id:
            return ""
        data["voided"] = True
        data["voided_at"] = state._now()
        data["voided_reason"] = reason
        save_json(path, data)
    except Exception:  # noqa: BLE001 —— 作废不了就留给复检去发现（verified=False 会记在精修记录里）
        return ""
    return str(report)


def _rollback(topic_id: str, tdir: Path, stamp: str, before_state: Dict[str, Any],
              report: Optional[str], why: str) -> Dict[str, Any]:
    """回滚一轮精修：原稿放回 → 这一轮的复审报告作废 → 状态里的仲裁结论还原 → 复检落盘 → 核对确实回到了达标。"""
    restored = _restore_backup(tdir, stamp)
    voided = _void_report(topic_id, report, f"精修轮回滚：{why}")
    _restore_state(topic_id, before_state)
    assemble.assemble_report(topic_id)
    acceptance.check_topic(topic_id, count_failures=False)     # 落盘的自检结果与状态回到精修前
    verified = (acceptance.recorded_arbitration(topic_id) or {}).get("verdict") == "pass"
    return {"restored": restored, "voided": voided, "verified": verified}


def _set_running(topic_id: str, stamp: str) -> None:
    import os
    try:
        with state.state_lock():
            data = state.load_state()
            if state.get_topic(data, topic_id) is not None:
                state.set_flag(data, topic_id, "polish_running",
                               {"at": state._now(), "pid": os.getpid(), "stamp": stamp})
                state.save_state(data)
    except Exception:  # noqa: BLE001 —— 标记是中断自愈用的，写不上不影响精修
        pass


def _clear_running(topic_id: str) -> None:
    try:
        with state.state_lock():
            data = state.load_state()
            rec = state.get_topic(data, topic_id)
            if rec is not None and "polish_running" in rec:
                rec.pop("polish_running", None)
                state.save_state(data)
    except Exception:  # noqa: BLE001
        pass


def _record(topic_id: str, tdir: Path, kind: str, out: Dict[str, Any], transient: bool = False,
            **extra: Any) -> None:
    """精修结论写状态 + 课题卡事件。接口故障不消耗轮数；其余结果（含回滚）都算用掉一轮。"""
    entry = {"at": state._now(), "status": kind, "n": len(out.get("suggestions") or []),
             "before": out.get("before"), "after": out.get("after"),
             "error": str(out.get("error") or "")[:200], **extra}
    try:
        with state.state_lock():
            data = state.load_state()
            rec = state.get_topic(data, topic_id)
            if rec is not None:
                rec["polish"] = entry
                if transient:
                    rec["polish_transient"] = int(rec.get("polish_transient") or 0) + 1
                else:
                    rec["polish_rounds"] = int(rec.get("polish_rounds") or 0) + 1
                    rec.pop("polish_transient", None)
                state.save_state(data)
    except Exception:  # noqa: BLE001 —— 记不上不影响已经落盘的稿子
        pass
    try:
        append_card_event(tdir / "topic-card.md",
                          f"{state._now()} 精修（判官 {entry['n']} 条建议）：{one_line({'status': kind, **out, **extra})}")
    except Exception:  # noqa: BLE001
        pass


def _total(scores: Dict[str, Any]) -> int:
    return sum(int(v or 0) for v in (scores or {}).values())


def one_line(res: Dict[str, Any]) -> str:
    """一行摘要（cron 日志与课题卡共用）。"""
    n = len(res.get("suggestions") or [])
    err = str(res.get("error") or "")[:60]
    kind = res.get("status")
    if res.get("dry_run"):
        return f"○ (预览) 将按判官 {len(res.get('opinions') or [])} 条建议精修（一次 writer 会话，在原稿上改）"
    if kind == "kept":
        changed = "、".join(Path(r).name for r in (res.get("changed") or []))
        return (f"✓ 精修保留：{n} 条建议已落实，复审 pass"
                f"（六维合计 {_total((res.get('before') or {}).get('scores'))} → "
                f"{_total((res.get('after') or {}).get('scores'))}；改了 {changed}）")
    if kind == "rolled_back":
        return f"⚠ 精修回滚：{res.get('why')}；原稿已还原，精修稿留底 _attempts/"
    if kind == "unchanged":
        return f"○ 精修未改变内容（判官 {n} 条建议）"
    if kind == "transient":
        return f"◐ 精修遇接口故障，下一跑重试（{err}）"
    if kind == "failed":
        return f"✗ 精修未产出（{err}）"
    if res.get("deferred"):
        return "○ " + str(res["deferred"])
    if res.get("skipped"):
        return "○ " + str(res["skipped"])
    return "○ " + (str(res.get("error") or "未精修"))


def cell(rec: Dict[str, Any], todo: bool = False) -> str:
    """总览「精修」列的一格。todo：判官留了建议、还没精修过（调用方按状态与建议条数估）。"""
    pol = rec.get("polish") or {}
    if not pol:
        return "○ 待精修" if todo else "—"
    tag = {"kept": "✓ 保留", "rolled_back": "⚠ 回滚", "unchanged": "○ 未改动",
           "failed": "✗ 未产出", "transient": "◐ 接口故障"}.get(str(pol.get("status")), "—")
    return tag + f"（{int(pol.get('n') or 0)} 条建议）"


def _self_check() -> None:
    """自检：摘要行、总览格（纯函数，零 LLM、零生产写入）。"""
    kept = {"status": "kept", "suggestions": ["a", "b"], "changed": ["research-report.md"],
            "before": {"scores": {"x": 5, "y": 4}}, "after": {"scores": {"x": 5, "y": 5}}}
    assert one_line(kept) == "✓ 精修保留：2 条建议已落实，复审 pass（六维合计 9 → 10；改了 research-report.md）", one_line(kept)
    assert one_line({"status": "rolled_back", "why": "复审 weak（2 条意见）"}).startswith("⚠ 精修回滚：复审 weak")
    assert "接口故障" in one_line({"status": "transient", "error": "API 错误特征命中"})
    assert one_line({"deferred": "墙内预算放不下精修，留给下一跑"}).startswith("○ 墙内预算")
    assert cell({}) == "—"
    assert cell({}, todo=True) == "○ 待精修"
    assert cell({"polish": {"status": "kept", "n": 3}}) == "✓ 保留（3 条建议）"
    assert "02_problem/problem.md" not in TARGETS and POLISH_LIMIT >= 1 and POLISH_ESTIMATE_S > 0
    print("✓ topic_pipeline.polish 自检通过")


if __name__ == "__main__":
    _self_check()

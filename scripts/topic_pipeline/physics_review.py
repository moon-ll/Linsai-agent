# -*- coding: utf-8 -*-
"""课题启动包管线——物理审读（v9.0.35，只记录、不拦截）。

为什么需要：出口前的两道门（机械十三项 + 判官六维）量的都是「信息完整、可开工」。
2026-12-23 复盘 25 个通过包：判官 22 个一审即过，六个维度里五个几乎全是满分——判官的标准本来就是
完整性，这是设计内的结果；但它意味着**没有任何环节检查方案里的物理本身对不对**：量纲是否自洽、
预期的量级是否合理、效应的符号与方向有没有依据、判据阈值在所述测量的灵敏度下够不够得着、
新颖性主张是否经得起已有文献。方案里一个错的数字会顺着判据口径表传遍整个启动包。

做法：包达标之后，由 critic profile（模型与写方案的 writer 不是同一个）独立读一遍问题定位、
方案、主报告与补充材料，把发现写进课题目录 `05_review/physics-review.md`。

**只记录、不拦截**：不影响晋级、不计补齐次数、不改任何稿件。结论进状态与总览的「审读」列，
供人决定先读哪个包、哪些数字要自己再核。先观察一段时间（开关 `physics_review_gate` 预留），
再决定要不要让严重问题参与拦截——上来就拦，误报会把好包挡在外面。

触发：
  ① 每日 worker 在包达标后顺带审读（墙时够才起，否则留给后面的跑）；
  ② 队列做完墙时还有富余 → 补审还没审过的存量包（`review_ready`，daily 末尾调用）；
  ③ 人工 `--physics-review <id>|all`。

稿子改过就重审：状态里记审读时的内容哈希（与仲裁同一口径），哈希对不上算「过期」。

用法示例：
    python3 scripts/topic_pipeline.py --physics-review general-xxx-20261221
    python3 scripts/topic_pipeline.py --physics-review all [--dry-run]
"""
from __future__ import annotations

import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

from . import arbiter, state
from .card import append_card_event

#: 审读意见在课题目录里的位置（相对课题目录）
REVIEW_REL = "05_review/physics-review.md"
#: 一次审读的标称超时与墙内估算（秒）。估算只用于「还够不够起这一步」；超时另按剩余墙时压（WallBudget.clamp）。
#: v9.0.40 首夜实况（12-24）：4 次尝试 3 次不出件——出件的那次用了 1293 秒（当时估 720），两次跑满 1500 秒
#: 被掐断时审读件还没写。超时给到提示词里的时间预算，估算按出件那次留余量。
REVIEW_TIMEOUT_S = 2400
REVIEW_ESTIMATE_S = 1500
#: 审读件至少要有这么多字节才算产出（空壳文件不算）
REVIEW_MIN_BYTES = 200
#: 审读用的 profile：critic 跑的是 GLM，写方案的 writer 跑的是 MiniMax——审读者与写作者不是同一个模型
REVIEW_PROFILE = "critic"

_SUMMARY_RE = re.compile(r"审读结论\s*[：:]\s*(.+)")
_TOTAL_RE = re.compile(r"需核对\s*(\d+)\s*处")
_CRITICAL_RE = re.compile(r"严重\s*(\d+)")
_MAJOR_RE = re.compile(r"一般\s*(\d+)")


def build_prompt(topic_id: str, tdir: Path) -> str:
    """审读派活提示词。产物契约：只写一个文件，首行是机器可读的结论行。

    v9.0.40 改成有序步骤：首夜 4 次尝试 3 次不出件——超时的那次核验（联网检索、数值复算）做了 25 分钟、
    文件留到最后才写；另一次一口气读完 85 KB（479 行）的方案补充材料（第 8 行起就是整份归档稿），上下文撑满，模型第二次调用只吐出几个字
    就以 length 收场。「先落盘」原先只是【纪律】里的一条，没人照做；现在它是有先后顺序的第 2 步，
    首行先写「进行中」——被掐断时留下的稿子不会被读成「未发现实质问题」。
    """
    core = [
        ("问题定位", tdir / "02_problem" / "problem.md"),
        ("方案主报告", tdir / "03_scheme" / "scheme.md"),
    ]
    extra = [
        ("方案补充材料", tdir / arbiter.SUPPLEMENT_REL),
        ("主报告", tdir / arbiter.MAIN_REPORT_REL),
        ("补充材料", tdir / arbiter.MAIN_SUPPLEMENT_REL),
    ]
    listed = "\n".join(f"- {label}：{path}" for label, path in core if path.exists())
    more = "\n".join(f"- {label}：{path}" for label, path in extra if path.exists())
    return (
        f"你是课题启动包的独立物理审读人。课题目录：{tdir}\n"
        f"课题：{topic_id}\n\n"
        "启动包已通过机械验收与出口仲裁——那两道门查的是信息是否完整、方案是否可操作。"
        "你要查的是它们不查的：**方案里的物理本身对不对**。\n\n"
        "【按顺序做】\n"
        f"1. 读两份核心稿：\n{listed}\n"
        f"2. 读完立刻新建审读件并落盘（路径见【产物】）：首行先写「审读结论：进行中（已核 0/6 项）」，"
        "下面把各节标题列好。**这一步排在任何查证之前。**\n"
        "3. 逐项核查（见下）。**每核完一项就改写一次审读件**：更新首行的进度，把这一项的发现写进去——"
        "不要攒到最后一起写。\n"
        "4. 六项做完后，把首行改成【产物】里两种最终结论之一，补齐「审读没覆盖到的」。\n\n"
        f"【时间预算：共 {REVIEW_TIMEOUT_S // 60} 分钟】读与写不少于 {REVIEW_TIMEOUT_S // 60 - 15} 分钟；"
        "查证（联网检索 + 数值复算）合计不超过 8 分钟——检索至多 3 次、复算至多 4 处。到点就停，"
        "没查完的如实写进「审读没覆盖到的」：一份写明范围的审读，比一份没写出来的有用。\n\n"
        "【读文件的范围】只读与你要核的数字有关的段落。\n"
        + (f"{more}\n" if more else "")
        + "- 大文件分段读，一次不超过 300 行。\n"
        "- 补充材料开头若有「原方案主报告归档」「迁移稿」一类归档段，一律跳过；`*-source.md`、文献笔记、"
        "references.bib 不通读，只在核对某个数字的出处时查。\n"
        "- 一次读进太多内容会把上下文撑满——模型随后只会截断输出，什么也写不出来。\n\n"
        "【逐项核查】\n"
        "1. 量纲与单位：关键公式两边是否自洽；文中数值的单位是否与公式一致。\n"
        "2. 量级：对预期信号、时间尺度、能量尺度、材料参数各抽几项做量级估计（背封计算或文献基准），"
        "与包里的数字对照；差出一两个数量级以上的要点名。\n"
        "3. 符号与方向：效应的正负、随控制参量的增减、对称性论证是否成立——有公式依据的给公式，"
        "没有的写「缺依据」。\n"
        "4. 判据是否够得着：每条判据阈值在所述测量手段的灵敏度、噪声本底、时间分辨率下是否可测；"
        "判据之间是否互相独立（有没有循环验证）。\n"
        "5. 前后一致：主报告、补充材料、方案里的同一个量是否给出同一个数；定义是否只出现一次且不被别处改写。\n"
        "6. 新颖性：问题定位里的「与最接近课题 / 文献的差异」是否成立——用检索工具查有没有已做过的"
        "同类工作；查不到不等于没有，如实写。\n\n"
        "【纪律】\n"
        "- 只写审读意见，**不改任何稿件、不改课题目录里的其它文件、不动项目代码与知识库**"
        "（改了会被护栏回滚并留档）。\n"
        "- 每条发现必须给出位置（文件与小节）与依据（公式 / 量级估算 / 文献）；拿不准的写「待核」，不要断言。\n"
        "- 严重 = 会改变课题可行性或主要结论的问题（量级差两个数量级以上、判据根本测不到、"
        "循环验证、与已有工作实质重复）；一般 = 需要修正但不影响能否开工的局部问题。\n"
        "- 没有发现问题就如实写没有——不要为了显得认真而凑条目。\n"
        "- 临时脚本写到系统临时目录、文件名带课题 ID 前缀。\n\n"
        f"【产物】只写一个文件：{tdir / REVIEW_REL}（目录不存在就新建）。第 1 行有三种写法：\n"
        "进行中（第 2–3 步，核完几项就更新）：\n"
        "    审读结论：进行中（已核 k/6 项）\n"
        "最终结论（第 4 步，二选一，原样，供管线读取）：\n"
        "    审读结论：未发现实质问题\n"
        "    审读结论：需核对 N 处（严重 a、一般 b）\n"
        "然后依次是：\n"
        "## 逐条发现 —— 每条一个小节：位置 ｜ 问题 ｜ 依据 ｜ 严重程度 ｜ 建议怎么核或怎么改\n"
        "## 量级与量纲抽查 —— 表：量 ｜ 包里的数值 ｜ 你的估计 ｜ 判定\n"
        "## 与已有文献的关系\n"
        "## 审读没覆盖到的\n"
    )


def parse_review(text: str) -> Dict[str, Any]:
    """从审读件里读出结论行与计数（读不到按未知处理，不抛异常）。"""
    out: Dict[str, Any] = {"verdict_line": "", "total": None, "critical": None, "major": None}
    m = _SUMMARY_RE.search(text or "")
    if not m:
        return out
    line = m.group(1).strip()
    out["verdict_line"] = line[:80]
    t = _TOTAL_RE.search(line)
    c = _CRITICAL_RE.search(line)
    j = _MAJOR_RE.search(line)
    if t:
        out["total"] = int(t.group(1))
    if c:
        out["critical"] = int(c.group(1))
    if j:
        out["major"] = int(j.group(1))
    if out["total"] is None and "未发现" in line:
        out.update(total=0, critical=0, major=0)
    return out


def review_status(topic_id: str, tdir: Optional[Path] = None) -> Dict[str, Any]:
    """该包的审读状态：{done, fresh, review}。fresh = 审读之后稿子没改过。"""
    rec = state.get_topic(state.load_state(), topic_id) or {}
    rv = rec.get("physics_review") or {}
    # v9.0.40：未完成稿也算审过（不自动重审——重来一遍又是二三十分钟；要重审用 --physics-review <id>）
    out: Dict[str, Any] = {"done": bool(rv.get("at") and rv.get("status") in ("ok", "partial")),
                           "fresh": False, "review": rv}
    if not out["done"]:
        return out
    if tdir is None:
        tdir = Path(state.topic_dir(topic_id) or "")
    try:
        out["fresh"] = bool(rv.get("digest")) and rv.get("digest") == arbiter._scheme_digest(tdir)
    except Exception:  # noqa: BLE001 —— 哈希算不出来（文件缺失）算过期
        out["fresh"] = False
    return out


def review_ready(now: Optional[datetime] = None, limit: int = 3,
                 runner=None, dry_run: bool = False, budget=None) -> Dict[str, Any]:
    """补审存量：ready 里还没审过（或审过后稿子改过）的包，先晋级先审。

    Returns {candidates: [topic_id], results: [{topic_id, ok?, skipped?, error?}], stopped_by_budget}
    """
    data = state.load_state()
    cands: List[str] = []
    for tid in state.list_by_stage(data, "ready"):
        st = review_status(tid)
        if not st["done"] or not st["fresh"]:
            cands.append(tid)
    cands.sort(key=lambda t: _ready_at(data, t))
    out: Dict[str, Any] = {"candidates": cands, "results": [], "stopped_by_budget": False}
    if dry_run:
        return out
    for tid in cands[:max(0, int(limit))]:
        if budget is not None and not budget.fits(REVIEW_ESTIMATE_S):
            out["stopped_by_budget"] = True
            break
        out["results"].append(review_topic(tid, runner=runner, budget=budget))
    return out


def _ready_at(data: Dict[str, Any], tid: str) -> str:
    rec = state.get_topic(data, tid) or {}
    for h in rec.get("stage_history") or []:
        if isinstance(h, dict) and h.get("stage") == "ready":
            return str(h.get("at") or "")
    return str(rec.get("created_at") or "")


def review_topic(topic_id: str, runner=None, dry_run: bool = False,
                 force: bool = False, locked: bool = False, budget=None) -> Dict[str, Any]:
    """对一个包做物理审读（只记录不拦截）。任何失败都不影响调用方的主流程。

    Args:
        runner: 可注入的执行函数 (profile, prompt, timeout) -> dict（测试用 mock）；缺省 run_hermes
        force: 已审且稿子未改也重审
        locked: 调用方已经持有这个课题的每课题锁（每日 worker 在锁里做「达标后顺带审读」）。
            flock 不认「同一个进程」——同一进程换一个文件描述符再拿同一把锁照样锁忙，
            所以这里必须跳过加锁，否则那条路径永远报「正被另一进程处理」、一次都不审
        budget: 调用方的墙内账本（可选）——审读超时压到剩余墙时内，不越过这一跑的收尾提交
    Returns:
        {topic_id, ok?, skipped?, error?, status, verdict_line, total, critical, major, elapsed_s}
        status = ok（首行是最终结论）/ partial（有稿子但没写完）/ failed（没出件）
    """
    rec_dir = state.topic_dir(topic_id)
    if rec_dir is None:
        return {"topic_id": topic_id, "error": "课题不存在或目录缺失"}
    tdir = Path(rec_dir)
    if not ((tdir / arbiter.MAIN_REPORT_REL).exists() or (tdir / "03_scheme" / "scheme.md").exists()):
        return {"topic_id": topic_id, "skipped": "包里还没有可审的方案"}
    st = review_status(topic_id, tdir)
    if st["done"] and st["fresh"] and not force:
        return {"topic_id": topic_id, "skipped": "已审读过，且此后稿子未改"}
    digest = arbiter._scheme_digest(tdir)
    prompt = build_prompt(topic_id, tdir)
    if dry_run:
        return {"topic_id": topic_id, "dry_run": True, "stale": st["done"] and not st["fresh"]}
    # 每课题锁（与 v9.0.4 同口径）：两路 worker / --repair 正在处理这个包时不审，免得读到改了一半的稿
    if locked:
        return _review_locked(topic_id, tdir, digest, prompt, runner, budget)
    guard = None
    try:
        guard = state.topic_lock(topic_id, blocking=False)
        guard.__enter__()
    except TimeoutError:
        return {"topic_id": topic_id, "skipped": "课题正被另一进程处理，本次不审"}
    try:
        return _review_locked(topic_id, tdir, digest, prompt, runner, budget)
    finally:
        guard.__exit__(None, None, None)


def _capped_timeout(budget) -> int:
    """审读超时压到剩余墙时内（与深研各步同口径）；账本没有 clamp（测试替身）就按标称值。"""
    clamp = getattr(budget, "clamp", None)
    return int(clamp(REVIEW_TIMEOUT_S)) if callable(clamp) else REVIEW_TIMEOUT_S


def _review_locked(topic_id: str, tdir: Path, digest: str, prompt: str, runner,
                   budget=None) -> Dict[str, Any]:
    from . import deep_research
    from .hermes_runner import run_hermes
    fn = runner or run_hermes
    target = tdir / REVIEW_REL
    # 上一份审读件先挪走：新的一份没写出来时，不能把旧意见当成这次的
    stale: Optional[Path] = None
    if target.exists():
        stale = target.with_name(f"physics-review.prev-{datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')}.md")
        target.replace(stale)
    try:
        res = deep_research._call_runner(fn, REVIEW_PROFILE, prompt, _capped_timeout(budget), "物理审读")
    except Exception as e:  # noqa: BLE001 —— 审读是增益步骤
        res = {"success": False, "output": "", "error": f"{type(e).__name__}: {e}"}
    elapsed = float(res.get("elapsed_s") or 0)
    out: Dict[str, Any] = {"topic_id": topic_id, "elapsed_s": elapsed}
    produced = target.exists() and target.stat().st_size >= REVIEW_MIN_BYTES
    if not produced:
        if stale is not None and stale.exists() and not target.exists():
            stale.replace(target)       # 旧意见放回原位（状态里的 digest 仍是旧的，照常算过期）
        out.update(error=f"审读未产出：{str(res.get('error') or '')[:160]}")
        _record(topic_id, tdir, {"at": state._now(), "status": "failed", "digest": digest,
                                 "error": out["error"][:200]})
        return out
    info = parse_review(target.read_text(encoding="utf-8", errors="replace"))
    # v9.0.40：以文件自身为准——首行是最终结论才算写完。被掐断的稿子首行还是「进行中」：
    # 如实标成未完成稿（总览写明、不自动重审），不冒充完整审读，更不能被读成「未发现实质问题」
    complete = info["total"] is not None
    rec: Dict[str, Any] = {"at": state._now(), "status": "ok" if complete else "partial",
                           "digest": digest, "elapsed_s": elapsed}
    if not complete:
        rec["note"] = (str(res.get("error") or "") or "会话已结束，但首行没改成最终结论")[:160]
    # status / fresh 与状态里的记录同形：调用方把返回值直接喂给 summary_line 就能得到总览那一格
    out.update(ok=True, status=rec["status"], fresh=True, **info)
    _record(topic_id, tdir, dict(rec, **info))
    return out


def _record(topic_id: str, tdir: Path, review: Dict[str, Any]) -> None:
    """审读结论写状态 + 课题卡事件。写状态失败不影响审读件本身。"""
    try:
        with state.state_lock():
            data = state.load_state()
            if state.get_topic(data, topic_id) is not None:
                state.set_flag(data, topic_id, "physics_review", review)
                state.save_state(data)
    except Exception:  # noqa: BLE001
        pass
    try:
        if review.get("status") in ("ok", "partial"):
            line = summary_line({"physics_review": review})
            append_card_event(tdir / "topic-card.md", f"{state._now()} 物理审读（只记录不拦截）：{line}")
        else:
            append_card_event(tdir / "topic-card.md",
                              f"{state._now()} 物理审读未产出：{str(review.get('error') or '')[:120]}")
    except Exception:  # noqa: BLE001
        pass


def summary_line(rec: Dict[str, Any]) -> str:
    """总览「审读」列的一格。"""
    rv = rec.get("physics_review") or {}
    if not rv:
        return "— 未审读"
    if rv.get("status") not in ("ok", "partial"):
        return "✗ 审读未产出"
    if rv.get("status") == "partial":
        base = ("◐ 审读未完成" if "进行中" in (rv.get("verdict_line") or "")
                else "◐ 已审读（结论行未解析）")
    elif rv.get("total") == 0 or (rv.get("verdict_line") or "").startswith("未发现"):
        base = "✓ 未发现实质问题"
    elif rv.get("total") is not None:
        base = f"⚠ 需核对 {rv['total']} 处" + (f"（严重 {rv['critical']}）" if rv.get("critical") else "")
    else:
        base = "◐ 已审读（结论行未解析）"
    return base + ("" if rv.get("fresh", True) else "（稿子已改，待重审）")


def _self_check() -> None:
    """自检：结论行解析、总览格（纯函数，零 LLM、零生产写入）。"""
    p = parse_review("审读结论：需核对 3 处（严重 1、一般 2）\n\n## 逐条发现\n")
    assert (p["total"], p["critical"], p["major"]) == (3, 1, 2), p
    p0 = parse_review("# 审读\n审读结论: 未发现实质问题\n")
    assert (p0["total"], p0["critical"]) == (0, 0), p0
    assert parse_review("没有结论行")["total"] is None
    assert parse_review("审读结论：进行中（已核 3/6 项）")["total"] is None, "进行中不是结论"
    assert summary_line({}) == "— 未审读"
    assert summary_line({"physics_review": {"status": "ok", "total": 0}}).startswith("✓ 未发现实质问题")
    assert "需核对 2 处（严重 1）" in summary_line({"physics_review": {"status": "ok", "total": 2, "critical": 1}})
    assert summary_line({"physics_review": {"status": "failed"}}) == "✗ 审读未产出"
    half = {"status": "partial", "verdict_line": "进行中（已核 3/6 项）"}
    assert summary_line({"physics_review": half}) == "◐ 审读未完成", "没写完的稿子如实标注"
    assert REVIEW_ESTIMATE_S <= REVIEW_TIMEOUT_S
    assert _capped_timeout(None) == REVIEW_TIMEOUT_S
    print("✓ topic_pipeline.physics_review 自检通过")


if __name__ == "__main__":
    _self_check()

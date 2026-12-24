# -*- coding: utf-8 -*-
"""课题启动包管线（v8）——CLI 命令行入口。

用法示例：
    python3 scripts/topic_pipeline.py --register --title "..." --problem "..." --slug "..."
    python3 scripts/topic_pipeline.py --daily                     # 每日深研 worker
    python3 scripts/topic_pipeline.py --deep-dive <topic_id>      # 手动深研
    python3 scripts/topic_pipeline.py --assemble <topic_id>       # 手动组装
    python3 scripts/topic_pipeline.py --check <topic_id>          # 验收自检（kickoff 包全过后过出口仲裁，pass 才晋级）
    python3 scripts/topic_pipeline.py --check-all                 # 全量自检（人工复检，不计补齐次数）
    python3 scripts/topic_pipeline.py --repair <topic_id>|all [--dry-run]  # 修到出口放行：机械缺口 → 定向重研；仲裁退回 → 带意见重研
    python3 scripts/topic_pipeline.py --overview [--dry-run]     # 启动包总览：达标 / 不达标 / 在途
    python3 scripts/topic_pipeline.py --refcheck <topic_id>|all   # 参考文献核实（只查不改）
    python3 scripts/topic_pipeline.py --physics-review <topic_id>|all [--dry-run]  # 物理审读（只记录不拦截）
    python3 scripts/topic_pipeline.py --rank [--dry-run]          # 课题相对排行（质量标尺，不参与晋级）
    python3 scripts/topic_pipeline.py --polish <topic_id>|all [--dry-run]  # 精修：按判官建议改进达标的包（限一轮，改坏了回滚）
    python3 scripts/topic_pipeline.py --discover [--dry-run]     # 每日问题发现（cron 入口）
    python3 scripts/topic_pipeline.py --relate [all|<topic_id>]  # 课题间关联
    python3 scripts/topic_pipeline.py --activate <topic_id>       # 人工启动（ready→active）
    python3 scripts/topic_pipeline.py --reject <topic_id> --reason "..."
    python3 scripts/topic_pipeline.py --archive <topic_id>        # 收尾归档
    python3 scripts/topic_pipeline.py --migrate-v7 [--dry-run]    # v7 存量迁移
    python3 scripts/topic_pipeline.py --list                      # 看板
    python3 scripts/topic_pipeline.py --setup-cron                # 安装 v8 cron
    python3 scripts/topic_pipeline.py --self-check                # 模块自检
"""
from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

sys.path.insert(0, str(Path(__file__).parent.parent))

from . import acceptance, assemble, deep_research, migration, registration, state  # noqa: E402
from .card import STAGE_LABELS  # noqa: E402
from .constants import STAGES, TOPICS_ROOT  # noqa: E402


def _print_board() -> int:
    data = state.load_state()
    topics = data.get("topics", {})
    if not topics:
        print("○ 课题库为空（research_topics/ 尚无登记课题）")
        return 0
    print(f"林赛研究工作台 · 课题看板（共 {len(topics)} 个，状态即目录）")
    for stage in STAGES:
        ids = [tid for tid, rec in sorted(topics.items())
               if isinstance(rec, dict) and rec.get("stage") == stage]
        if not ids:
            continue
        print(f"\n[{stage}] {STAGE_LABELS.get(stage, stage)}（{len(ids)}）")
        for tid in ids:
            rec = topics[tid]
            marks = []
            if rec.get("needs_human"):
                marks.append("⚠等人")
            if rec.get("deep_dive_gaps"):
                marks.append("◐缺口:" + ",".join(rec["deep_dive_gaps"]))
            print(f"  - {tid}  {rec.get('title', '')}  {' '.join(marks)}")
    rej = data.get("rejected", {})
    if rej:
        print(f"\n[_rejected] 否决台账（{len(rej)}）")
    return 0


def _print_arbitration(v: Dict[str, Any], indent: str = "  ") -> None:
    """打印一次出口仲裁的结论与意见。"""
    arb = v.get("arbitration") or {}
    if not arb:
        return
    mark = {"pass": "✓", "weak": "◐", "fail": "✗", "unjudged": "○"}.get(arb.get("verdict"), "○")
    scores = arb.get("scores") or {}
    line = f"{indent}{mark} 出口仲裁 {arb.get('verdict')}"
    if scores:
        line += "（" + " / ".join(f"{k} {s}" for k, s in scores.items()) + "）"
    if arb.get("reason"):
        line += f"  {str(arb['reason'])[:90]}"
    print(line)
    for g in arb.get("gaps") or []:
        print(f"{indent}    · {str(g)[:170]}")


def _print_fix_log(tid: str, log: Dict[str, Any], v: Dict[str, Any], dry_run: bool) -> None:
    """打印一次修复的日志：机械修复（定向重研 / 零 LLM 链 / 补条目）与优化队列的带意见重研方案。"""
    v = v or {}
    for rep in log["mechanical"]:
        p = rep.get("plan") or {}
        if dry_run:
            print(f"○ (预览) {tid} 机械缺口将定向重研: {','.join(p.get('research') or []) or '无'}"
                  f"｜ 零 LLM 修复链: {'是' if p.get('zero_llm') else '否'}"
                  f"｜ 补缺失条目: {'如有悬空引用' if p.get('missing_entries') else '否'}"
                  # v9.0.33：交付侧缺口（G4 点名主报告）单独存在时，预览也要露面
                  f"｜ 交付侧重研: {'是（G4）' if p.get('delivery_gaps') else '否'}")
            for r in v.get("results", []):
                if not r.get("passed"):
                    print(f"    ✗ {r['code']} {r['name']}  {r.get('evidence')}")
            if rep.get("skipped"):
                print("  ○", rep["skipped"])
        for r in rep.get("research") or []:
            print(f"  {'✓' if r['ok'] else '✗'} 定向重研 {r['step']}（{r['codes']}）"
                  + ("，原稿已归档到 _attempts/" if r["ok"] else "，未产出，原稿已移回: " + r["error"][:80]))
        dl = rep.get("delivery")
        if dl:
            print(f"  {'✓' if dl.get('ok') else '✗'} G4 → 交付侧带意见重研主报告与补充材料"
                  + ("，原稿已归档到 _attempts/" if dl.get("ok")
                     else "，未产出，原稿已移回: " + str(dl.get("error") or "")[:80]))
        if rep.get("zero_llm"):
            print("  ✓ 零 LLM 修复链（引用归一 / 死链清理 / 内联链接 / 重组装）")
        fill = rep.get("missing_entries")
        if fill:
            if fill.get("added"):
                print(f"  ✓ 补缺失条目 {len(fill['added'])} 个: {', '.join(fill['added'])[:120]}")
            if fill.get("downgraded"):
                print(f"  ◐ {len(fill['downgraded'])} 处引用核实不到，改为文字标注: {', '.join(fill['downgraded'])[:120]}")
            if fill.get("error"):
                print(f"  ✗ 补缺失条目未完成: {fill['error']}")
        if rep.get("error"):
            print("  ✗", rep["error"])
    for res in log["arbitral"]:
        if res.get("dry_run"):
            print(f"  ○ (预览) 将为 {len(res.get('opinions') or [])} 条仲裁意见重研方案")
            for g in res.get("opinions") or []:
                print(f"      · {str(g)[:150]}")
            continue
        if res.get("nothing"):
            continue
        print(f"  {'✓' if res.get('ok') else '✗'} 带意见重研方案（第 {res.get('round')} 次）"
              + ("，原稿已归档到 _attempts/" if res.get("ok") else "，未产出，原稿已移回: " + str(res.get("error", ""))[:80]))


def _repair_one(tid: str, dry_run: bool, arbitral: bool = False, optimize_rounds: Optional[int] = None) -> int:
    """把一个启动包做成达标（--repair <topic_id>）：机械缺口修到机械全过，再清空该包的优化队列。

    机械缺口 → 定向重研 / 零 LLM 链；机械全过 → 送审（判官只判）；被退回 → 入优化队列 →
    带意见重研方案 → 重组装 → 复检 → 再送审，至多 arbitral_repair_limit 轮（v8.0.208，
    exit_review.fix_until_pass）。已在 ready 的包，文本改过或仲裁不是 pass 的，也会送审并接着修。
    不受 needs_human / 补齐次数限制（是人要修的）；阶段目录冲突仍会拦下。
    返回 0 = 出口放行（机械全过 + 仲裁 pass；或预览成功）。
    optimize_rounds：本次至多几轮优化（缺省清空队列，上限 arbitral_repair_limit）；批量过一遍时设 1，
    被退回的留给下一次 --repair。

    arbitral：v8.0.200 的开关。v8.0.208 起修复一律处理仲裁退回，参数只为兼容旧调用保留。

    v9.0.4：持 per-topic 锁，与每日 worker 撞同一包时互斥；拿不到锁温和退出，不重复写稿。
    """
    if dry_run:
        return _repair_one_body(tid, dry_run, arbitral, optimize_rounds)
    try:
        guard = state.topic_lock(tid, blocking=False)
        guard.__enter__()
    except TimeoutError:
        print(f"◐ {tid} 正被另一进程修复（per-topic 锁忙），本次跳过，稍后重试")
        return 1
    try:
        return _repair_one_body(tid, dry_run, arbitral, optimize_rounds)
    finally:
        guard.__exit__(None, None, None)


def _repair_one_body(tid: str, dry_run: bool, arbitral: bool = False,
                     optimize_rounds: Optional[int] = None) -> int:
    """_repair_one 的实体（持锁由调用方负责）。"""
    from . import exit_review, gap_repair, overview, snapshot
    _resume_interrupted(tid, dry_run)          # v9.0.38：墙时掐断、标记「待续」的步骤先做完
    chk = acceptance.check_topic(tid, dry_run=dry_run, count_failures=False)
    if not chk.get("success"):
        print("✗", chk.get("error"))
        return 1
    t0 = time.time()
    chk, log = exit_review.fix_until_pass(tid, chk, dry_run=dry_run, force=True,
                                          count_failures=False, usage_tag="修复",
                                          optimize_rounds=optimize_rounds)
    v = chk.get("verdict") or {}
    _print_fix_log(tid, log, v, dry_run)
    if dry_run:
        if not log["mechanical"] and not log["arbitral"]:
            print(f"○ (预览) {tid} 无需修复" if v.get("passed") else f"○ (预览) {tid} 没有可自动修复的缺口")
        return 0
    _print_arbitration(v)
    if chk.get("returned"):
        n = len(log["arbitral"])
        extra = "　⚠ 本轮改稿后判官给出的是同一组意见（无进展），已挂 needs_human 等人裁决" \
            if (chk.get("fix") or {}).get("no_progress") else ""
        print(f"◐ {tid} 出口仲裁 {('arbitration' in v) and v['arbitration'].get('verdict')}：退回修改"
              f"（{len((v.get('arbitration') or {}).get('gaps') or [])} 条意见；本次带意见重研 {n} 次）"
              f"→ 留在优化队列（已重研 {gap_repair.arbitral_rounds(tid)} 次，自动流程上限 "
              f"{gap_repair.arbitral_repair_limit()} 次）（耗时 {round(time.time() - t0)} 秒）{extra}")
    elif chk.get("held"):
        print(f"◐ {tid} 出口仲裁未判（{str((v.get('arbitration') or {}).get('reason', ''))[:80]}）：暂不放行，稍后重试")
    elif v.get("passed") and not log["mechanical"] and not log["arbitral"]:
        print(f"✓ {tid} 已达标（十三项全过，出口仲裁 pass），无需修复")
        return 0
    elif v.get("passed"):
        if "arbitration" in v:
            from . import refcheck
            refcheck.run_after_pass(tid)        # 顺带核实文献（失败不影响修复结果）
        print(f"✓ {tid} 达标：十三项全过，出口仲裁 pass（耗时 {round(time.time() - t0)} 秒）")
    else:
        bad = [r for r in v.get("results", []) if not r.get("passed")]
        print(f"◐ {tid} 修复后复检：{len(bad)} 项仍未过（耗时 {round(time.time() - t0)} 秒）")
        for r in bad:
            print(f"    ✗ {r['code']} {r['name']}  {r.get('evidence')}")
    passed = bool(v.get("exit_passed")) and not chk.get("returned") and not chk.get("held")
    sc = snapshot.commit_topics([tid], f"topics: 缺口修复 {tid}（{'达标' if passed else '仍未放行'}）",
                                extra_paths=[q for q in (overview.refresh_path(),) if q])
    if sc.get("commit"):
        print(f"  ✓ 生产数据已提交 {sc['commit']}")
    elif sc.get("error"):
        print(f"  ✗ 生产数据未提交（须人工补提交）: {sc['error']}")
    return 0 if passed else 1


def _resume_interrupted(tid: str, dry_run: bool) -> None:
    """v9.0.38：包里还留着「墙内预算掐断、待续」的步骤 → 先按补齐模式续完（只做缺的那一步）。

    机械十三项不查两份交付。2026-12-24 实况：general-high-harmonic-generation-20261222 的补充材料步被墙时
    掐断（标记「中断待续」），当晚 `--repair all` 只修了机械缺口就把它放行到 ready——缺补充材料，监控报
    「新交付不齐」。每日 worker 走的是 deep_dive 的补齐模式所以没事，人工修复入口漏了这一步。
    """
    from . import deep_research
    rec = state.get_topic(state.load_state(), tid) or {}
    info = rec.get("deep_dive_interrupted")
    pending = ([s for s in (info.get("pending") or []) if s in deep_research.STEP_PROFILE_MAP]
               if isinstance(info, dict) else [])
    if not pending:
        return
    if dry_run:
        print(f"○ (预览) {tid} 将续研被墙时掐断的步骤: {','.join(pending)}")
        return
    print(f"◐ {tid} 续研被墙时掐断的步骤: {','.join(pending)}")
    res = deep_research.deep_dive(tid, usage_tag="修复")
    for e in res.get("steps_run") or []:
        if isinstance(e, dict) and e.get("profile"):
            err = str(e.get("error") or "")[:100]
            print(f"    {'✗' if err else '✓'} {e.get('step')}（{round(float(e.get('elapsed_s') or 0))} 秒）"
                  + (f"：{err}" if err else ""))
    left = list(res.get("gaps") or []) or list((res.get("interrupted") or {}).get("pending") or [])
    if left:
        print(f"    ◐ 仍未完成: {','.join(left)}（标记保留，留给下一跑）")


def _repair_targets() -> List[Tuple[str, List[str]]]:
    """--repair all 的对象：ready / kickoff 里还没出口放行的包，返回 [(课题, 原因…)]。

    机械有缺口的；已在 ready 而仲裁不是「未过期的 pass」的（没仲裁过 / weak / fail / 此后文本改过）。
    目标选择不调判官（check 传 gate=False，仲裁只看报告）。深研进行中的不动。
    """
    from . import arbiter, exit_review
    targets: List[Tuple[str, List[str]]] = []
    data = state.load_state()
    gate = exit_review.gate_on(None)
    for tid in state.list_by_stage(data, "ready") + state.list_by_stage(data, "kickoff"):
        if deep_research.deep_dive_in_progress(tid):
            continue
        rec_dir = state.topic_dir(tid)
        if not rec_dir:
            continue
        chk = acceptance.check_topic(tid, dry_run=True, gate=False)
        v = chk.get("verdict") or {}
        if not chk.get("success") or v.get("dir_issues"):
            continue
        why: List[str] = []
        if not v.get("passed"):
            why.append("机械缺口 " + ",".join(str(r["code"]) for r in v.get("results", []) if not r.get("passed")))
        if gate and (state.get_topic(data, tid) or {}).get("stage") == "ready":
            rec = arbiter.latest_record(tid)
            fresh_pass = bool(rec) and rec.get("verdict") == "pass" and \
                rec.get("digest") == arbiter._scheme_digest(Path(rec_dir))
            if not fresh_pass:
                why.append("仲裁 " + ("未仲裁" if not rec else
                                      ("结论已过期（文本改过）" if rec.get("verdict") == "pass" else rec.get("verdict"))))
        if why:
            targets.append((tid, why))
    return targets


def _refcheck(ids: List[str], dry_run: bool, fix: bool = False) -> int:
    """核实启动包的参考文献：标识符是否存在、标题是否对得上；fix=True 时修正能被官方元数据唯一确认的不一致条目。"""
    from . import overview, refcheck, snapshot
    rc = 0
    for tid in ids:
        res = refcheck.check_topic(tid, dry_run=dry_run)
        if not res.get("success"):
            print("✗", res.get("error"))
            rc = 1
            continue
        s = res["summary"]
        bits = []
        for key, label in ((refcheck.ST_MISMATCH, "不一致"), (refcheck.ST_NOT_FOUND, "查无此号"),
                           (refcheck.ST_ERROR, "查询失败"), (refcheck.ST_SKIPPED, "未核实"), (refcheck.ST_NO_ID, "无标识符")):
            if s.get(key):
                bits.append(f"{label} {s[key]}")
        print(f"{'○ (预览)' if dry_run else '✓'} {tid} 文献核实：一致 {s.get(refcheck.ST_OK, 0)}/{res['total']}"
              + (" ｜ " + "、".join(bits) if bits else "") + f"（本次查询 {res['queried']} 次）")
        for m in res["mismatches"]:
            print(f"    ✗ {m['key']}: 库内标题「{m['title'][:60]}」 ≠ 官方「{m['official_title'][:60]}」（{m['id']}）")
        dups = refcheck._has_duplicates(tid)
        if fix and (res.get("mismatches") or res.get("dirty") or dups
                    or any(res["summary"].get(k) for k in (refcheck.ST_NO_TITLE, refcheck.ST_NOT_FOUND, refcheck.ST_NO_ID))):
            fx = refcheck.fix_topic(tid, dry_run=dry_run, rows=res.get("entries"))
            if not fx.get("success"):
                print("    ✗", fx.get("error"))
                rc = 1
                continue
            for f in fx.get("plan") or []:
                if f["kind"] == "id":
                    print(f"    {'○ (预览)' if dry_run else '✓'} 修正标识符 {f['key']}: {f['id']} → {f['new_id']}")
                elif f["kind"] == "title":
                    print(f"    {'○ (预览)' if dry_run else '✓'} 改用官方标题 {f['key']}: 「{f['bib_title'][:40]}」 → 「{f['official_title'][:50]}」")
                elif f["kind"] == "add_title":
                    print(f"    {'○ (预览)' if dry_run else '✓'} 补标题 {f['key']}: 「{f['official_title'][:60]}」")
                elif f["kind"] == "clean_id":
                    print(f"    {'○ (预览)' if dry_run else '✓'} 清理标识符 {f['key']}: 「{f['old'][:50]}」 → {f['new_id']}")
                elif f["kind"] == "add_id":
                    print(f"    {'○ (预览)' if dry_run else '✓'} 补标识符 {f['key']}: {f['new_id']}")
                elif f["kind"] == "same_work":
                    print(f"    {'○ (预览)' if dry_run else '✓'} 同一篇论文的预印本 {f['key']}: {f['id']} 登记的 DOI 正是条目的 DOI"
                          f"（标题不同属正常，不动）")
                elif f["kind"] == "fix_arxiv":
                    print(f"    {'○ (预览)' if dry_run else '✓'} 改正 arXiv 号 {f['key']}: {f['id']} → {f['new_id']}（DOI 与标题对得上）")
                elif f["kind"] == "drop_arxiv":
                    print(f"    {'○ (预览)' if dry_run else '✓'} 删去错误的 arXiv 号 {f['key']}: {f['id']}（DOI 保留）")
                else:
                    print(f"    ✗ {'下次再查' if f.get('retry') else '须人工核对'} {f['key']}: "
                          f"{str(f.get('bib_title') or f.get('old') or '')[:50]}"
                          f"{('（' + f['id'] + '）') if f.get('id') else ''}：{f.get('note', '')}")
            for f in fx.get("dedupe_plan") or []:
                if dry_run:
                    print(f"    ○ (预览) 合并重复条目 {f['drop']} → {f['keep']}")
            for keep, drop in fx.get("deduped") or []:
                print(f"    ✓ 合并重复条目 {drop} → {keep}")
            if fx.get("rolled_back"):
                print(f"    ✗ {fx['rolled_back']}")
            for f in fx.get("skipped") or []:
                print(f"    ✗ 未能改写 {f['key']}: {f.get('why', '')}")
            if not dry_run and fx.get("summary"):
                print(f"    {'✓' if not (fx.get('summary') or {}).get(refcheck.ST_MISMATCH) else '◐'} 修正后：{refcheck.summary_line(fx.get('summary') or {})}")
    if not dry_run and ids:
        sc = snapshot.commit_topics(ids, "topics: 参考文献核实报告",
                                    extra_paths=[p for p in (overview.refresh_path(),) if p])
        if sc.get("commit"):
            print(f"  ✓ 已提交 {sc['commit']}")
        elif sc.get("error"):
            print(f"  ✗ 未提交（报告已写入）: {sc['error']}")
            rc = 1
    return rc


def needs_refine(tdir: Path, steps: List[str]) -> bool:
    """还有 v7 旧稿没换：选了 scheme 而方案仍是迁移稿，或选了 background 而没有 v8 领域地图。"""
    return bool(("scheme" in steps and deep_research._scheme_is_migration_draft(tdir))
                or ("background" in steps and not (tdir / "01_background" / "literature-map.md").exists()))


def _refine_one(tid: str, steps: List[str], dry_run: bool) -> int:
    """对一个已达标的 v7 迁移课题做「完善」（--refine）：重做背景调研（B1）与 / 或方案分解（B3），
    对准已重写的问题定位；然后重新组装、复检（必须仍然达标，否则走常规修复兜底）、核实文献、提交。

    与 --repair 的区别：repair 修的是验收不过的包，refine 是在达标基础上把仍是 v7 旧稿的部分换成 v8 原生稿。
    """
    from . import gap_repair, overview, refcheck, snapshot
    chk = acceptance.check_topic(tid, dry_run=True)
    v = chk.get("verdict") or {}
    if not chk.get("success") or not v.get("passed") or v.get("dir_issues"):
        print(f"✗ {tid} 尚未达标（或有目录冲突），先 --repair 再完善")
        return 1
    want = [s for s in steps if s in ("background", "scheme")]
    reasons = {"background": "背景调研仍是 v7 的阅读笔记，没有针对新问题定位的 v8 领域地图（literature-map.md）",
               "scheme": "方案分解仍是 v7 项目书映射的迁移稿（多方向并列），没有对准重写后的问题定位"}
    verdict = {**v, "passed": False, "results": [
        dict(r, passed=False, gaps=[reasons[gap_repair.CODE_STEP[r["code"]]]],
             evidence=reasons[gap_repair.CODE_STEP[r["code"]]])
        if r["code"] in gap_repair.CODE_STEP and gap_repair.CODE_STEP[r["code"]] in want else r
        for r in v["results"]]}
    if dry_run:
        print(f"○ (预览) {tid} 将重研: {','.join(gap_repair.CODE_STEP[c] for c in ('A1', 'A3') if gap_repair.CODE_STEP[c] in want)}")
        return 0
    if deep_research.deep_dive_in_progress(tid):
        print(f"◐ {tid} 深研进行中（另一处正在处理），本次跳过")
        return 0
    where = state.topic_dir(tid)
    if where and not needs_refine(Path(where), steps):
        print(f"✓ {tid} 已完善过（背景调研与方案已是 v8 原生稿），不重做")
        return 0
    t0 = time.time()
    rep = gap_repair.auto_repair(tid, force=True, verdict=verdict, extra_note=gap_repair.REFINE_NOTE,
                                 usage_tag="完善")
    if rep.get("error") or rep.get("skipped"):
        print("✗", rep.get("error") or rep.get("skipped"))
        return 1
    for r in rep["research"]:
        print(f"  {'✓' if r['ok'] else '✗'} 重研 {r['step']}（{r['codes']}）"
              + ("，原稿已归档到 _attempts/" if r["ok"] else "，未产出，原稿已移回: " + r["error"][:80])
              + (f"；文献库合并回 {len(r['bib_merged'])} 个仍被引用的旧条目" if r.get("bib_merged") else ""))
    if not rep.get("acted"):
        print("✗ 完善未产生任何改动")
        return 1
    assemble.assemble_report(tid)
    # v8.0.208：完善改了文本，仲裁结论随之过期——统一走回路：机械有缺口先兜底修，再复仲裁；
    # 被退回就带意见重研（force：人要修的）
    from . import exit_review
    chk = acceptance.check_topic(tid, count_failures=False)
    chk, flog = exit_review.fix_until_pass(tid, chk, force=True, count_failures=False, usage_tag="修复")
    v = chk.get("verdict") or {}
    _print_fix_log(tid, flog, v, dry_run=False)
    _print_arbitration(v)
    deep_research._clear_running(tid)
    passed = bool(v.get("exit_passed")) and not chk.get("returned") and not chk.get("held")
    if passed:
        refcheck.run_after_pass(tid)
    # 要重做的步骤里有没有没产出的（原稿已移回）：验收照过是因为旧稿结构上仍然达标，不等于完善做完了
    undone = [r["step"] for r in rep.get("research", []) if not r.get("ok")]
    arb_state = ("，出口仲裁 pass" if "arbitration" in v else "") if passed else \
        ("，出口仲裁退回" if chk.get("returned") else ("，出口仲裁未判" if chk.get("held") else ""))
    print(f"{'✓' if passed else '◐'} {tid} 完善后复检：{'十三项全过' + arb_state if v.get('passed') else str(len([r for r in v.get('results', []) if not r.get('passed')])) + ' 项仍未过'}"
          f"（耗时 {round(time.time() - t0)} 秒）")
    if undone:
        print(f"  ◐ 完善未完成：{'+'.join(undone)} 重研未产出，原稿已移回（验收能过是因为旧稿仍在）"
              f"——重新执行 --refine {tid} --steps {','.join(undone)}")
    state_text = ("达标" if passed else "未放行") + (f"，{'+'.join(undone)} 未重做" if undone else "")
    sc = snapshot.commit_topics([tid], f"topics: 完善（对准新问题定位重做 {'+'.join(want)}）{tid}（{state_text}）",
                                extra_paths=[p for p in (overview.refresh_path(),) if p])
    if sc.get("commit"):
        print(f"  ✓ 生产数据已提交 {sc['commit']}")
    elif sc.get("error"):
        print(f"  ✗ 生产数据未提交（须人工补提交）: {sc['error']}")
    return 0 if passed and not undone else 1


def _refine_batch(steps: List[str], dry_run: bool) -> int:
    """--refine all：对所有「仍有 v7 旧稿」的达标包做完善——方案是迁移稿（选了 scheme），
    或没有 v8 领域地图（选了 background）。连续失败 2 个即停。"""
    data = state.load_state()
    targets = []
    for tid in sorted(state.list_by_stage(data, "ready") + state.list_by_stage(data, "active")):
        if deep_research.deep_dive_in_progress(tid):
            continue
        rec_dir = state.topic_dir(tid)
        if not rec_dir:
            continue
        if needs_refine(Path(rec_dir), steps):
            targets.append(tid)
    print(f"{'○ (预览)' if dry_run else '✓'} 待完善的启动包 {len(targets)} 个（{'+'.join(steps)}）")
    for tid in targets:
        print(f"  - {tid}")
    streak = 0
    for i, tid in enumerate(targets, 1):
        print(f"[{i}/{len(targets)}] {tid}")
        rc = _refine_one(tid, steps, dry_run)
        streak = streak + 1 if rc != 0 else 0
        if not dry_run and streak >= 2:
            print("✗ 连续 2 个完善失败，停止（排查后重新执行 --refine all，已完善的不会重做）")
            return 1
    return 0


def _repair_batch(dry_run: bool, optimize_rounds: Optional[int] = None) -> int:
    """--repair all：把所有「还没出口放行」的包逐个修到达标。

    可重复执行：已放行的自动跳过（不出现在待修复清单里）。连续失败 2 个即停——
    多半是 API 额度 / 配置类的外部故障，继续跑只会白白耗时；排查后重新执行即可，已完成的不会重做。
    深研进行中的课题不动（人工触发，见 deep_dive_in_progress）。
    """
    targets = _repair_targets()
    print(f"{'○ (预览)' if dry_run else '✓'} 待修复的启动包 {len(targets)} 个")
    for tid, why in targets:
        print(f"  - {tid}  {'；'.join(why)}")
    streak = 0
    for i, (tid, _why) in enumerate(targets, 1):
        print(f"[{i}/{len(targets)}] {tid}")
        rc = _repair_one(tid, dry_run, optimize_rounds=optimize_rounds)
        streak = streak + 1 if rc != 0 else 0
        if not dry_run and streak >= 2:
            print("✗ 连续 2 个修复失败，停止批处理（排查后重新执行 --repair all，已完成的不会重做）")
            return 1
    return 0


def main(argv: Optional[List[str]] = None) -> int:
    ap = argparse.ArgumentParser(description="课题启动包管线（v8 工作台）")
    ap.add_argument("--register", action="store_true", help="注册问题候选")
    ap.add_argument("--title", default="")
    ap.add_argument("--problem", default="")
    ap.add_argument("--source", default="manual")
    ap.add_argument("--slug", default="")
    ap.add_argument("--card-file", default="", help="知识卡摘要文件路径")
    ap.add_argument("--related", default="", help="关联课题 ID，逗号分隔")
    ap.add_argument("--force", action="store_true", help="跳过新颖性硬门（慎用）")
    ap.add_argument("--daily", action="store_true", help="每日深研 worker")
    ap.add_argument("--deep-dive", default="", metavar="TOPIC_ID")
    ap.add_argument("--steps", default="", help="深研步骤子集，逗号分隔（background,problem,scheme,report,supplement）")
    ap.add_argument("--assemble", default="", metavar="TOPIC_ID")
    ap.add_argument("--check", default="", metavar="TOPIC_ID")
    ap.add_argument("--check-all", action="store_true")
    ap.add_argument("--discover", action="store_true",
                    help="每日问题发现：从近两周新文献里找出未覆盖方向并注册候选（LLM 单遍；--dry-run 只看不注册）")
    ap.add_argument("--relate", nargs="?", const="all", default="", metavar="TOPIC_ID",
                    help="刷新课题间关联并更新报告（缺省 all=全库；--dry-run 只看结果）")
    ap.add_argument("--fix", action="store_true",
                    help="配合 --refcheck：自动修正能被官方元数据唯一确认的不一致条目（标识符错了→改标识符；标题被改写→用官方标题），原稿留底")
    ap.add_argument("--refcheck", default="", metavar="TOPIC_ID|all",
                    help="参考文献核实：arXiv / Crossref 查标识符与标题是否对得上（零 LLM，只查不改；all=全部已产出的启动包）")
    ap.add_argument("--overview", action="store_true",
                    help="刷新启动包总览（research_topics/_audit/启动包总览.md，零 LLM；--dry-run 只打印）")
    ap.add_argument("--refine", default="", metavar="TOPIC_ID|all",
                    help="完善已达标的 v7 迁移课题：对准新问题定位重做背景调研与方案分解（all=全部仍是 v7 旧稿的达标包；"
                         "--steps background,scheme 可选，默认两步；--dry-run 只看会做什么）")
    ap.add_argument("--repair", default="", metavar="TOPIC_ID|all",
                    help="修到出口放行：机械缺口 → 定向重研 / 零 LLM 链，仲裁退回 → 带意见重研方案"
                         "（不受挂起标记 / 次数限制；all = 所有还没放行的包逐个修，可重复执行；--dry-run 只看会做什么）")
    ap.add_argument("--arbitral", action="store_true",
                    help="（兼容保留）v8.0.208 起 --repair 一律处理出口仲裁退回：带意见重研方案分解")
    ap.add_argument("--arbitrate", default="", metavar="TOPIC_ID|all",
                    help="唯一出口 agent 的语义评判（机械十三项初筛另在验收自检里自动过）："
                         "无新交付的存量包按老六维「具备开始做的完整信息」复审；有新交付的包一次联审"
                         "启动包 + 主报告 + 补充材料全文。只写报告不改状态（all=全部 ready 包；--dry-run 仍调判官但不落盘）")
    ap.add_argument("--delivery-review", default="", metavar="TOPIC_ID|all",
                    help="（兼容别名，v9 并入 --arbitrate）只看有新交付的包跑同一道出口 agent 的联审视角："
                         "主报告申请书体 + 补充材料实质理论方法映射进老六维，单一报告落盘；--dry-run 早退不烧 LLM")
    ap.add_argument("--delivery-repair", default="", metavar="TOPIC_ID",
                    help="新交付验收退回后定向重研：按 delivery-*.json 的意见重做 report/supplement 两步"
                         "（--dry-run 只看意见；配合 --optimize-rounds 限轮）")
    ap.add_argument("--activate", default="", metavar="TOPIC_ID", help="人工启动 ready→active")
    ap.add_argument("--reject", default="", metavar="TOPIC_ID")
    ap.add_argument("--reject-reason", default="")
    ap.add_argument("--archive", default="", metavar="TOPIC_ID")
    ap.add_argument("--migrate-v7", action="store_true")
    ap.add_argument("--only", default="", help="迁移限定单个课题 ID")
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--setup-cron", action="store_true")
    ap.add_argument("--teardown-cron", action="store_true")
    ap.add_argument("--optimize-rounds", type=int, default=None, metavar="N",
                    help="配合 --repair：本次每个包至多几轮优化（带意见重研 → 再送审）；缺省清空该包的队列（上限 arbitral_repair_limit）")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--self-check", action="store_true")
    # v9.0.35：质量标尺——物理审读（只记录不拦截）与相对排行
    ap.add_argument("--physics-review", default="", metavar="TOPIC_ID|all",
                    help="物理审读（只记录不拦截）：独立的 critic 读方案与两份交付，"
                         "意见写进课题目录 05_review/physics-review.md")
    ap.add_argument("--rank", action="store_true",
                    help="课题相对排行（质量标尺）：把还没排过队的达标包分批做相对比较，"
                         "结果进总览「排行」列与 _audit/课题排行.md")
    # v9.0.36：精修——达标的包按判官留下的建议改进两份交付（每个包限一轮，改坏了回滚）
    ap.add_argument("--polish", default="", metavar="TOPIC_ID|all",
                    help="精修：writer 按判官留给通过包的建议在原稿上改主报告与补充材料，改完再送审；"
                         "仍 pass 才保留，否则原稿放回。all = 所有还留着建议、没精修过的达标包")
    args = ap.parse_args(argv)

    # ------------------------------------------------ 自检
    if args.self_check:
        return _self_check()

    # ------------------------------------------------ 注册
    if args.register:
        card = ""
        if args.card_file and Path(args.card_file).exists():
            card = Path(args.card_file).read_text(encoding="utf-8")
        res = registration.register_question(
            title=args.title, problem=args.problem, source=args.source,
            slug=args.slug, knowledge_card=card,
            related=[x.strip() for x in args.related.split(",") if x.strip()],
            force=args.force, dry_run=args.dry_run,
        )
        print(("✓ " if res.get("registered") else "✗ ") + str(res.get("reason") or res.get("topic_id")))
        if res.get("registered"):
            print(f"  课题目录: {res['dir']}（新颖性 {res['novelty']['max_score']}）")
            return 0
        return 0 if res.get("dry_run") else 1

    # ------------------------------------------------ 每日 worker
    if args.daily:
        from .daily import run_daily
        res = run_daily(dry_run=args.dry_run)
        print("✓" if res.get("success") else "✗", res.get("summary") or res.get("skipped") or res.get("error", ""))
        for r in res.get("results", []):
            # v9.0.39：精修项与跳过项没有深研记录——此前直接下标，做过精修的一路收尾必崩（数据已提交，但以非 0 退出收场）
            dd = r.get("deep_dive")
            if dd:
                print(f"  ◐ {r['topic_id']} 深研gaps={dd.get('gaps', [])}")
        # v8.0.163：生产数据快照提交结果——失败则非 0 退出，让 cron 失败流看见
        sc = res.get("snapshot_commit") or {}
        if sc.get("commit"):
            print(f"  ✓ 生产数据已提交 {sc['commit']}（{len(sc['files'])} 个文件）")
        elif sc.get("error"):
            print(f"  ✗ 生产数据未提交（深研产出不受影响，须人工补提交）: {sc['error']}")
            return 1
        # v8.0.208：agent 运行出错（API 错误 / 超时）如实报失败。此前这种日子以 0 退出，cron 状态
        # 显示 ok，产出却是零（2026-12-01/02 两次深研都死在背景调研）。
        # v9.0.21：限流型失败已回队尾（当日续跑已试过下一个课题），下次运行（或下午 15:30 第二跑）再续。
        for f in res.get("run_failed") or []:
            print(f"  ✗ agent 运行出错 {f['topic_id']}: {f['error'][:100]}（已回队尾，下次运行续研）")
        return 1 if res.get("run_failed") else 0

    # ------------------------------------------------ 参考文献核实
    if args.refcheck:
        ids = [args.refcheck] if args.refcheck != "all" else sorted(
            state.list_by_stage(state.load_state(), "ready") + state.list_by_stage(state.load_state(), "active"))
        return _refcheck(ids, args.dry_run, fix=args.fix)

    # ------------------------------------------------ 启动包总览
    if args.overview:
        from . import overview
        res = overview.write(dry_run=args.dry_run)
        c = res["counts"]
        if args.dry_run:
            print(res["text"])
            return 0
        sc = res.get("commit") or {}
        print(f"✓ 启动包总览已刷新：达标可用 {c['ok']} 个 ｜ 不达标 {c['bad']} 个 ｜ 候选待深研 {c['questions']} 个"
              f" ｜ 顺延 {c['deferred']} 个 → {res['path']}")
        if sc.get("commit"):
            print(f"  ✓ 已提交 {sc['commit']}")
        elif sc.get("error"):
            print(f"  ✗ 总览未提交（文件已写入）: {sc['error']}")
            return 1
        return 0

    # ------------------------------------------------ 完善（v7 迁移课题对准新问题定位）
    if args.refine:
        steps = [s.strip() for s in args.steps.split(",") if s.strip()] or ["background", "scheme"]
        if args.refine == "all":
            return _refine_batch(steps, args.dry_run)
        return _refine_one(args.refine, steps, args.dry_run)

    # ------------------------------------------------ 人工触发的缺口修复
    if args.repair:
        # v8.0.168：把不达标的启动包做成达标的；v8.0.170：all = 批量（可重复执行）
        if args.repair == "all":
            return _repair_batch(args.dry_run, optimize_rounds=args.optimize_rounds)
        return _repair_one(args.repair, args.dry_run, arbitral=args.arbitral,
                           optimize_rounds=args.optimize_rounds)

    # ------------------------------------------------ agent 语义仲裁（ready 包复审）
    if args.arbitrate:
        from topic_pipeline import arbiter
        ids = None
        if args.arbitrate != "all":
            ids = [args.arbitrate]
        res = arbiter.arbitrate_all(topic_ids=ids, dry_run=args.dry_run)
        print(f"仲裁完成：{res['ran']} 包 ｜ pass {res['pass']} ｜ weak {res['weak']} ｜ "
              f"fail {res['fail']} ｜ 未判 {res['unjudged']}")
        for r in res["results"]:
            mark = {"pass": "✓", "weak": "◐", "fail": "✗", "unjudged": "○"}.get(r["verdict"], "○")
            print(f"  {mark} {r['topic_id']}  {r.get('reason', '')[:70]}")
        if not args.dry_run:
            print("  报告：research_topics/_audit/arbiter-<日期>.json")
        return 0

    # ------------------------------------------------ 新交付验收 agent（v9）
    if args.delivery_review:
        from topic_pipeline import delivery_review
        ids = None if args.delivery_review == "all" else [args.delivery_review]
        res = delivery_review.review_all(topic_ids=ids, dry_run=args.dry_run)
        print(f"新交付验收：{res['ran']} 包 ｜ pass {res['pass']} ｜ weak {res['weak']} ｜ "
              f"fail {res['fail']} ｜ 未判 {res['unjudged']}")
        for r in res["results"]:
            mark = {"pass": "✓", "weak": "◐", "fail": "✗", "unjudged": "○"}.get(r["verdict"], "○")
            print(f"  {mark} {r['topic_id']}  {r.get('reason', '')[:70]}")
        if not args.dry_run and res.get("report_file"):
            print(f"  报告：research_topics/_audit/{res['report_file']}")
        return 0

    # ------------------------------------------------ 物理审读（v9.0.35，只记录不拦截）
    if args.physics_review:
        from . import physics_review
        ids = ([args.physics_review] if args.physics_review != "all"
               else sorted(state.list_by_stage(state.load_state(), "ready")))
        failed = 0
        for tid in ids:
            # v9.0.43：显式点名一个包 = 强制（含重做一份已经停掉的未完成稿）；all 走自动口径（没审过的、没写完的）
            res = physics_review.review_topic(tid, dry_run=args.dry_run, force=args.physics_review != "all")
            if res.get("ok"):
                print(f"✓ {tid}: {physics_review.summary_line({'physics_review': res})}"
                      f"（{res.get('elapsed_s', 0) / 60:.1f} 分）")
            elif res.get("dry_run"):
                print(f"○ (预览) {tid}" + ("（已审过，稿子已改，将重审）" if res.get("stale") else ""))
            elif res.get("skipped"):
                print(f"· {tid}: {res['skipped']}")
            else:
                failed += 1
                print(f"✗ {tid}: {res.get('error', '审读未产出')}")
        if not args.dry_run and any(state.get_topic(state.load_state(), t) for t in ids):
            from . import overview, snapshot
            reviewed = [t for t in ids if (state.get_topic(state.load_state(), t) or {}).get("physics_review")]
            if reviewed:
                snapshot.commit_topics(reviewed, f"topics: 物理审读 {len(reviewed)} 个",
                                        extra_paths=[str(overview.refresh_path())])
        return 1 if failed else 0

    # ------------------------------------------------ 精修（v9.0.36：限一轮，改坏了回滚）
    if args.polish:
        from . import polish
        ids = [args.polish] if args.polish != "all" else polish.candidates()
        if not ids:
            print("○ 没有可以精修的达标包（判官没留建议，或都已精修过）")
            return 0
        failed, streak, done, audit_paths = 0, 0, [], []
        for tid in ids:
            res = polish.run(tid, dry_run=args.dry_run)
            print(f"{tid}: {polish.one_line(res)}")
            if res.get("dry_run"):
                continue
            if res.get("status") == "failed":
                failed += 1
                streak += 1
                if args.polish == "all" and streak >= 2:
                    print("✗ 连续 2 个精修未产出，停止（其余留给每日 worker）")
                    break
                continue
            streak = 0
            if res.get("status") in ("kept", "rolled_back", "unchanged", "transient"):
                done.append(tid)
            report = str(res.get("report") or "")
            if report:
                p = TOPICS_ROOT / "_audit" / report
                if p.exists() and str(p) not in audit_paths:
                    audit_paths.append(str(p))
        if done:
            from . import overview, snapshot
            snapshot.commit_topics(done, f"topics: 精修 {len(done)} 个",
                                   extra_paths=[str(overview.refresh_path())] + audit_paths)
            print(f"  已提交 {len(done)} 个课题的快照；总览已刷新")
        return 1 if failed else 0

    # ------------------------------------------------ 课题相对排行（v9.0.35，质量标尺）
    if args.rank:
        from . import ranking
        res = ranking.run(dry_run=args.dry_run)
        if res.get("skipped"):
            print(f"○ {res['skipped']}")
            return 0
        for c in res.get("cohorts", []):
            if c.get("dry_run"):
                print(f"○ (预览) 一批 {len(c['cohort'])} 个：{', '.join(c['cohort'])}")
            elif c.get("error"):
                print(f"✗ 一批 {len(c['cohort'])} 个排行失败：{c['error']}")
            else:
                top = next((r for r in c["results"] if r.get("rank") == 1), None)
                print(f"✓ 一批 {len(c['cohort'])} 个已排行；第 1 名：{top['topic_id'] if top else '—'}"
                      + (f"（{top['reason'][:50]}）" if top and top.get('reason') else ""))
        if res.get("ranked"):
            print(f"  汇总表：research_topics/_audit/课题排行.md")
        return 0 if res.get("success") else 1

    if args.delivery_repair:
        from topic_pipeline import delivery_review
        tid = args.delivery_repair
        d = state.topic_dir(tid)
        if d is None:
            print("✗ 课题不存在或目录缺失")
            return 1
        rec = delivery_review.latest_record(tid)
        if not rec or rec.get("verdict") == "pass":
            print(f"· {tid} 无待修的验收意见（最新为 "
                  f"{rec.get('verdict') if rec else '未验收'}）")
            return 0
        gaps = rec.get("gaps") or []
        print(f"· {tid} 验收 {rec.get('verdict')}（{rec.get('report')}），{len(gaps)} 条意见：")
        for i, g in enumerate(gaps, 1):
            print(f"    {i}. {g}")
        if args.dry_run:
            print("  --dry-run：未重研")
            return 0
        # 定向重研 report / supplement 两步（归档旧稿 → 带意见重研 → 失败移回）
        from topic_pipeline import gap_repair
        res = gap_repair.delivery_repair(tid, dry_run=False, gaps=gaps)
        outcome = "✓ 已更新" if res.get("ok") else "✗ " + (res.get("error") or "未产出")
        print(f"  重研：{outcome} ｜ 归档 {len(res.get('archived') or [])} 份 ｜ "
              f"重验：--delivery-review {tid}")
        return 0 if res.get("ok") else 1

    # ------------------------------------------------ 深研
    if args.deep_dive:
        steps = [s.strip() for s in args.steps.split(",") if s.strip()] or None
        res = deep_research.deep_dive(args.deep_dive, steps=steps, dry_run=args.dry_run)
        if not res.get("success") and res.get("error"):
            print("✗", res["error"])
            return 1
        print(("✓ " if res.get("success") else "◐ ") + f"深研完成度: {len([s for s in res['steps_run'] if s.get('success')])}/{len(res['steps_run'])}")
        for s in res["steps_run"]:
            print(f"  - {s.get('step')}: {'✓' if s.get('success') or s.get('skipped') or s.get('dry_run') else '✗ ' + str(s.get('error', ''))}")
        if res.get("gaps"):
            print("  缺口（下次深研补齐）:", ",".join(res["gaps"]))
        return 0 if res.get("success") else 1

    # ------------------------------------------------ 组装
    if args.assemble:
        res = assemble.assemble_report(args.assemble, dry_run=args.dry_run)
        if not res.get("success"):
            print("✗", res.get("error"))
            return 1
        print(f"✓ 报告 {res.get('report_chars', 0)} 字符（G1 上限 {'超出' if res.get('over_limit') else '未超'}）",
              res.get("report", ""))
        return 0

    # ------------------------------------------------ 验收自检
    if args.check:
        # 人工复检：不累计补齐次数、不改挂起标记（只有每日 worker 的自动复检才计数）
        res = acceptance.check_topic(args.check, dry_run=args.dry_run, count_failures=False)
        if not res.get("success"):
            print("✗", res.get("error"))
            return 1
        v = res["verdict"]
        icon = "✓" if v.get("exit_passed", v["passed"]) else "✗"
        print(f"{icon} {args.check} 验收自检：{'全过' if v['passed'] else str(len(v['gaps'])) + ' 项缺口'}"
              "（A1–A7 + G1–G4 + H1–H2，共十三项）")
        for r in v["results"]:
            print(f"  {'✓' if r['passed'] else '✗'} {r['code']} {r['name']}  {r['evidence']}")
        if v["gaps"]:
            print("  缺口:", "；".join(v["gaps"]))
        _print_arbitration(v)
        if res.get("returned"):
            print(f"  ◐ 机械全过，出口仲裁退回：意见已记入状态，每日 worker 或 --repair {args.check} 会带意见重研方案")
        elif res.get("held"):
            print("  ○ 出口仲裁未判：暂不晋级，下次运行重试")
        elif v["passed"] and v.get("exit_passed"):
            print("  ✓ 出口放行（机械全过" + ("，出口仲裁 pass）" if "arbitration" in v else "）"))
        return 0 if v.get("exit_passed", v["passed"]) else 1
    if args.relate:
        # v8.0.164：课题间关联（共享参考文献 / 知识库页），零 LLM
        from . import related
        apply = not args.dry_run
        data = state.load_state()
        titles = {t: (r.get("title") or t) for t, r in data.get("topics", {}).items()}
        if args.relate == "all":
            res = related.relate_all(apply=apply)
            links = related.link(sorted(titles), apply=False)
            print(("✓ " if apply else "○ ") + f"全库关联刷新：{res['total']} 个课题，"
                  f"关联有变化 {len(res['changed'])} 个，无邻居 {len(res['isolated'])} 个"
                  + (f"，报告因篇幅未挂关联节 {len(res['report_skipped'])} 个" if res["report_skipped"] else ""))
            if res["isolated"]:
                print("  无邻居:", ",".join(t.replace("general-", "")[:28] for t in res["isolated"]))
        else:
            links = related.link([args.relate], apply=apply)
            if args.relate not in links:
                print("✗ 课题不存在或无可分析的正文:", args.relate)
                return 1
        for tid, xs in sorted(links.items()):
            if args.relate != "all" and tid != args.relate:
                continue
            if not xs:
                continue
            print(f"  ◐ {tid.replace('general-', '')[:30]}")
            for x in xs:
                print(f"      - {titles.get(x['id'], x['id']).replace('general-', '')[:30]:32} 共享文献 {x['refs']} / 知识库页 {x['kb']}")
        return 0
    if args.discover:
        # v8.0.166：每日问题发现（语义发现取代已失效的字面聚类）
        from . import discovery
        res = discovery.run(dry_run=args.dry_run)
        if not res.get("success"):
            print("✗", res.get("error"))
            return 1
        if res.get("skipped"):
            print("○", res["skipped"])
            if not res.get("registered"):
                return 0
        n_drained = len(res.get("deferred_registered") or [])
        print(("○ " if args.dry_run else "✓ ") + f"每日问题发现：近 {res.get('window', 0)} 篇新文献 → 模型提议 {res.get('proposed', 0)} 个，"
              f"通过 {len(res['registered'])} 个，拒收 {len(res['rejected'])} 个"
              + (f"，顺延 {len(res['deferred'])} 个" if res.get("deferred") else "")
              + (f"，放行顺延 {n_drained} 个" if n_drained else "")
              + (f"，顺延队列余 {res.get('deferred_pending', 0)} 条" if res.get("deferred_pending") else "")
              # v9.0.42：quota_left 是周余量与今日余量取小——此前写成「本周配额余」，日配额用完时看着像整周用完了
              + f"；新候选配额余 {res['quota_left']}（周、日上限取小）")
        for r in res["registered"]:
            print(f"  {'○ (预览，未注册)' if r.get('dry_run') else '✓ ' + r.get('topic_id', '')}  {r['title']}")
            print(f"      问句: {r['question']}")
            print(f"      支撑: {len(r['evidence'])} 篇" + (f" ｜ 最接近课题: {r['closest_topic_id']}" if r.get("closest_topic_id") else ""))
        for r in res.get("deferred") or []:
            print(f"  ○ (本周配额已满，顺延留队)  {r['title']}  ← {len(r['evidence'])} 篇支撑")
        for r in res["rejected"]:
            print(f"  ✗ {r['title'] or '(无标题)'}: {r['reason']}")
        return 0
    if args.check_all:
        data = state.load_state()
        ids = state.list_by_stage(data, "kickoff") + state.list_by_stage(data, "ready")
        rc = 0
        for tid in ids:
            res = acceptance.check_topic(tid, count_failures=False)
            if res.get("returned"):
                print(f"◐ {tid} 机械全过，出口仲裁退回")
                rc = 1
            elif res.get("held"):
                print(f"○ {tid} 出口仲裁未判")
                rc = 1
            elif res.get("verdict", {}).get("passed"):
                print(f"✓ {tid}")
            else:
                print(f"◐ {tid} 有缺口")
                rc = 1
        if not ids:
            print("○ 无 kickoff/ready 课题")
        return rc

    # ------------------------------------------------ 人工节点
    if args.activate:
        data = state.load_state()
        rec = state.get_topic(data, args.activate)
        if not rec:
            print("✗ 课题不存在:", args.activate)
            return 1
        if rec.get("stage") not in ("ready", "questions", "kickoff"):
            print("✗ 仅 ready（或人工裁量 questions/kickoff）可启动，当前:", rec.get("stage"))
            return 1
        # v8.0.1：transition 统一入口（状态 + 目录搬移一致）
        try:
            moved = state.transition(args.activate, "active", "人工立项启动（工作台）")
        except state.StageDirConflict as e:  # v8.0.161：目录冲突，状态未变
            print("✗ 启动中止（状态未变）:", e)
            return 1
        tdir = moved.get("dir") or state.topic_dir(args.activate)
        if tdir:
            from .card import append_card_event
            append_card_event(Path(tdir) / "topic-card.md", f"{state._now()} → active（人工立项启动）")
        print("✓ 已启动（active）:", args.activate, "——正式研究开始")
        # v8.0.164：工作台衔接（建推进任务，经子进程调核心层脚本）
        from . import handoff
        h = handoff.notify("activated", args.activate)
        if h.get("task_id"):
            print(f"  ✓ 推进任务{'已建' if h.get('created') else '已存在'}: {h['task_id']}（任务描述内有启动包路径，可直接对林赛说）")
        elif h.get("error"):
            print(f"  ⚠ 工作台衔接失败（课题已启动，不受影响）: {h['error']}")
        return 0
    if args.reject:
        with state.state_lock():
            data = state.load_state()
            state.reject_topic(data, args.reject, args.reject_reason or "（未填写理由）")
            state.save_state(data)
        # v8.0.1：任意阶段目录 → _rejected-questions/（不再假设 questions）
        state.move_to_rejected(args.reject)
        print("✓ 已否决:", args.reject, "理由:", args.reject_reason or "（未填写）")
        return 0
    if args.archive:
        # v8.0.1：transition 统一入口（状态 + 目录搬移一致）
        try:
            state.transition(args.archive, "archive", "收尾归档（人工）")
        except state.StageDirConflict as e:  # v8.0.161：目录冲突，状态未变
            print("✗ 归档中止（状态未变）:", e)
            return 1
        print("✓ 已归档:", args.archive)
        # v8.0.164：知识回流（raw 层 + 项目索引 + 知识库页面，经子进程调核心层脚本）
        from . import handoff
        h = handoff.notify("archived", args.archive)
        if h.get("kb_path"):
            print(f"  ✓ 知识回流: {h['kb_path']}（raw 层 {len(h.get('raw_copied') or [])} 个文件"
                  + (f"；关闭推进任务 {len(h['tasks_closed'])} 个" if h.get("tasks_closed") else "") + "）")
        elif h.get("error"):
            print(f"  ⚠ 知识回流失败（课题已归档；可重跑 python3 scripts/topic_handoff.py --archived {args.archive}）: {h['error']}")
        return 0

    # ------------------------------------------------ 迁移
    if args.migrate_v7:
        res = migration.migrate_v7(dry_run=args.dry_run, only=args.only or None)
        head = "预览" if args.dry_run else "完成"
        print(f"✓ v7→v8 迁移{head}：{res['count']} 个课题"
              + (f"，否决台账 {res.get('rejected_migrated', 0)} 条" if not args.dry_run else ""))
        for r in res.get("results", []):
            if r.get("error"):
                print("  ✗", r["topic_id"], r["error"])
            elif r.get("skipped"):
                print("  ○", r["topic_id"], r["skipped"])
            else:
                print("  ✓", r["topic_id"], "→", r.get("stage_v8", "?"))
        return 0

    # ------------------------------------------------ cron
    if args.setup_cron:
        from .cron import setup_cron
        res = setup_cron()
        for j in res.get("jobs", []):
            print(("✓ " if j["success"] else "✗ ") + f"{j['name']} {j['schedule']}")
        removed = res.get("removed_legacy") or []
        if removed:
            print(f"  ✓ 已清理周末输入链遗留 job {len(removed)} 个: "
                  + ",".join(r["name"] for r in removed if r["success"]))
            bad = [r["name"] for r in removed if not r["success"]]
            if bad:
                print("  ✗ 清理失败: " + ",".join(bad))
        return 0 if res.get("success") else 1
    if args.teardown_cron:
        from .cron import teardown_cron
        res = teardown_cron()
        print("✓ 已移除:", ",".join(res.get("removed", [])))
        return 0

    # ------------------------------------------------ 看板
    if args.list:
        return _print_board()

    print("○ 未指定操作（--help 查看全部命令）")
    return 0


def _self_check() -> int:
    """模块自检：包导入 + 核心函数可调用 + 目录结构约定。"""
    from . import similarity  # noqa: F401
    from .card import parse_card, render_card  # noqa: F401
    from .constants import A2_NOVELTY_THRESHOLD, STAGES
    assert STAGES == ("questions", "kickoff", "ready", "active", "archive")
    assert similarity.jaccard_similarity("固体高次谐波", ["固体高次谐波调控"]) >= 0.3
    assert similarity.jaccard_similarity("量子计算", ["拓扑声学"]) < 0.3
    card = render_card("t", "general-t-20260101", "questions", problem="p")
    assert "课题卡" in card and "questions" in card
    print("✓ topic_pipeline 自检通过")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

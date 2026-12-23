# -*- coding: utf-8 -*-
"""课题启动包管线——相对排行（v9.0.35，质量标尺）。

为什么需要：出口仲裁的六维标准量的是「信息完整、可开工」，不是科学价值——2026-12-23 复盘
25 个通过包，判官 22 个一审即过、六个维度里五个几乎全是满分。结果是「合格」看得出，
「好」与「更好」分不出：多花的模型时间有没有变成质量，没有尺子量。

做法：把还没排过队的达标包按达标时间先后分批（每批至多 COHORT_MAX 个），每批一次 LLM 调用，
请模型在**这一批之内**做相对比较：四个维度各 1–5 分（科学价值 / 新颖性 / 可行性 / 文献基础），
加权排出先后。只在同批内可比——不同批的打分尺度不齐，所以不做跨批合并名次。

产物：
  · 状态里每个包记 `ranking`（名次 / 批内个数 / 四维分 / 理由），总览的「排行」列引用它；
  · `_audit/ranking-<时间>-<序号>.json` 每批一份原始记录；
  · `_audit/课题排行.md` 汇总表（给人读）。

都是模型意见，供人决定先读哪些包；不参与晋级、不计补齐次数。

触发：cron `lc-topic-rank`（周一、周四 08:20）；人工 `--rank`。没有未排队的包时直接退出，零成本。

用法示例：
    python3 scripts/topic_pipeline.py --rank [--dry-run]
"""
from __future__ import annotations

import json
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

from common import load_json, now_utc, save_json

from . import arbiter, snapshot, state
from . import constants as _C

#: 一批最多几个包（摘要每个约 900 字，12 个约 1.1 万字，单次调用装得下）
COHORT_MAX = 12
#: 四个维度与权重（综合分 = 加权和，满分 5）
DIMS: Tuple[str, ...] = ("科学价值", "新颖性", "可行性", "文献基础")
WEIGHTS: Dict[str, float] = {"科学价值": 0.35, "新颖性": 0.25, "可行性": 0.25, "文献基础": 0.15}
#: 每个包的摘要预算（字符）
_DOSSIER_MAX = 900


def _audit_dir() -> Path:
    return _C.TOPICS_ROOT / "_audit"


def _markdown_path() -> Path:
    return _audit_dir() / "课题排行.md"


# --------------------------------------------------------------------------- 读


def _report_paths() -> List[Path]:
    """历次排行记录，按文件里的 at / seq 升序（不靠文件名排序）。"""
    d = _audit_dir()
    if not d.exists():
        return []
    keyed: List[Tuple[str, int, Path]] = []
    for p in d.glob("ranking-*.json"):
        at, seq = "", 0
        try:
            data = json.loads(p.read_text(encoding="utf-8"))
            at, seq = str(data.get("at") or ""), int(data.get("seq") or 0)
        except Exception:  # noqa: BLE001
            pass
        keyed.append((at, seq, p))
    keyed.sort()
    return [p for _, _, p in keyed]


def all_results() -> List[Dict[str, Any]]:
    """所有批次（升序），每批 {at, seq, report, cohort, results}。损坏的记录跳过。"""
    out: List[Dict[str, Any]] = []
    for p in _report_paths():
        data = load_json(p, default={}) or {}
        if not isinstance(data, dict) or not isinstance(data.get("results"), list):
            continue
        out.append({"at": str(data.get("at") or ""), "seq": int(data.get("seq") or 0),
                    "report": p.name, "cohort": list(data.get("cohort") or []),
                    "results": [r for r in data["results"] if isinstance(r, dict)]})
    return out


def ranked_ids() -> set:
    return {str(r.get("topic_id")) for b in all_results() for r in b["results"] if r.get("topic_id")}


def _ready_at(data: Dict[str, Any], tid: str) -> str:
    rec = state.get_topic(data, tid) or {}
    for h in rec.get("stage_history") or []:
        if isinstance(h, dict) and h.get("stage") == "ready":
            return str(h.get("at") or "")
    return str(rec.get("created_at") or "")


def unranked_ready(data: Optional[Dict[str, Any]] = None) -> List[str]:
    """ready 里还没排过队的包，按达标时间先后。"""
    data = data or state.load_state()
    done = ranked_ids()
    tids = [t for t in state.list_by_stage(data, "ready") if t not in done]
    tids.sort(key=lambda t: (_ready_at(data, t), t))
    return tids


# --------------------------------------------------------------------------- 摘要


def _section(text: str, keys: Sequence[str], limit: int) -> str:
    """取标题含 keys 之一的第一个小节正文（到下一个标题为止），截到 limit 字。"""
    lines = text.splitlines()
    for i, line in enumerate(lines):
        if re.match(r"^#{1,4}\s", line) and any(k in line for k in keys):
            body: List[str] = []
            for ln in lines[i + 1:]:
                if re.match(r"^#{1,6}\s", ln):
                    break
                body.append(ln)
            s = re.sub(r"\s+", " ", "\n".join(body)).strip()
            return s[:limit] + ("…" if len(s) > limit else "")
    return ""


def _items(section: str, n: int, each: int) -> str:
    """小节里的编号条目取前 n 条。"""
    out = []
    for m in re.finditer(r"(?:^|\s)\d+[.、)]\s*([^0-9（(][^；;。]{10,})", section):
        out.append(m.group(1).strip()[:each])
        if len(out) >= n:
            break
    return "；".join(out)


def _criteria_lines(text: str, n: int = 3, each: int = 90) -> str:
    out = []
    for ln in text.splitlines():
        s = ln.strip().lstrip("-*| ").strip()
        if "判据" in s and len(s) >= 10:
            out.append(s[:each])
            if len(out) >= n:
                break
    return "；".join(out)


def dossier(topic_id: str, tdir: Path) -> str:
    """给模型看的包摘要（≤ _DOSSIER_MAX 字）：一句话问题 + 新颖性对照 + 判据 + 预期结果。"""
    data = state.load_state()
    rec = state.get_topic(data, topic_id) or {}
    parts = [f"课题 {topic_id}：{str(rec.get('title') or '')[:60]}",
             f"一句话问题：{str(rec.get('problem') or '')[:220]}"]
    prob = _read(tdir / "02_problem" / "problem.md")
    if prob:
        nov = _section(prob, ("新颖性对照", "差异点"), 400)
        picked = _items(nov, 2, 120)
        parts.append("新颖性对照：" + (picked or nov[:200] or "（缺）"))
    sch = _read(tdir / "03_scheme" / "scheme.md")
    if sch:
        parts.append("判据摘录：" + (_criteria_lines(sch) or _section(sch, ("判据口径表",), 200) or "（缺）"))
        exp = _section(sch, ("预期结果",), 220)
        if exp:
            parts.append("预期结果：" + exp)
    text = "\n".join(parts)
    return text[:_DOSSIER_MAX]


def _read(p: Path) -> str:
    try:
        return p.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return ""


# --------------------------------------------------------------------------- 排行


def build_prompt(cards: Sequence[Tuple[str, str]]) -> Tuple[str, str]:
    system = (
        "你是强场超快光学课题组的资深评审。下面是同一批课题启动包的摘要。出口验收已保证它们"
        "信息完整、可开工；请在它们**之间**做相对比较——每批必须有先后，不要给每个都打高分。\n"
        "四个维度各 1-5 分：\n"
        "· 科学价值：问题得到判定性回答后，会推动本领域什么；\n"
        "· 新颖性：与已有工作（含本库其它课题）的距离；\n"
        "· 可行性：按方案的做法与判据，一名博士生一年内能否做出判定性结果（依赖尚不存在的"
        "装置或样品的扣分）；\n"
        "· 文献基础：问题定位与参数出处是否有根。\n"
        "综合分 = 0.35×科学价值 + 0.25×新颖性 + 0.25×可行性 + 0.15×文献基础，按综合分从高到低给 rank，"
        "1 = 最值得先读。\n"
        "理由 ≤60 字，写这个包相对同批其它包的突出处或短板，不要复述课题内容。\n"
        '只输出 JSON：{"ranking": [{"topic_id": "…", "scores": {"科学价值": n, "新颖性": n, '
        '"可行性": n, "文献基础": n}, "reason": "…"}]}——按 rank 升序列出全部课题，不得遗漏、不得增补。'
    )
    user = "\n\n".join(f"【{i + 1}/{len(cards)}】\n{d}" for i, (_tid, d) in enumerate(cards))
    return system, user


def _parse(text: Any) -> Dict[str, Any]:
    if isinstance(text, dict):
        return text
    try:
        return json.loads(text)
    except Exception:  # noqa: BLE001
        m = re.search(r"\{.*\}", str(text), re.S)
        if not m:
            raise ValueError("LLM 未返回可解析 JSON")
        return json.loads(m.group(0))


def normalize(cohort: Sequence[str], raw: Any) -> List[Dict[str, Any]]:
    """把模型返回整理成完整名次表：只认本批的课题、去重、漏掉的排末位；分数截到 1–5。"""
    rows: Dict[str, Dict[str, Any]] = {}
    for entry in (raw.get("ranking") if isinstance(raw, dict) else None) or []:
        if not isinstance(entry, dict):
            continue
        tid = str(entry.get("topic_id") or "").strip()
        if tid not in cohort or tid in rows:
            continue
        sc = entry.get("scores") or {}
        scores = {}
        for k in DIMS:
            try:
                scores[k] = max(1, min(5, int(sc.get(k))))
            except (TypeError, ValueError, AttributeError):
                scores[k] = 0
        composite = (sum(WEIGHTS[k] * scores[k] for k in DIMS) if all(scores.values()) else None)
        rows[tid] = {"topic_id": tid, "scores": scores, "composite": composite,
                     "reason": str(entry.get("reason") or "")[:120]}
    ordered = sorted(rows.values(), key=lambda r: -(r["composite"] or 0))
    for tid in cohort:                      # 模型漏掉的按末位计，如实标注
        if tid not in rows:
            ordered.append({"topic_id": tid, "scores": {k: 0 for k in DIMS}, "composite": None,
                            "reason": "模型未列出（按末位计）"})
    for i, r in enumerate(ordered, 1):
        r["rank"] = i
        r["of"] = len(ordered)
    return ordered


def rank_cohort(cohort: Sequence[str], llm_fn: Optional[Any] = None, dry_run: bool = False) -> Dict[str, Any]:
    """对一批做相对排行。Returns {cohort, results, skipped?, error?}。"""
    cards = []
    for tid in cohort:
        d = state.topic_dir(tid)
        if d is not None:
            cards.append((tid, dossier(tid, Path(d))))
    system, user = build_prompt(cards)
    if dry_run:
        return {"cohort": list(cohort), "dry_run": True, "prompt_chars": len(system) + len(user)}
    try:
        if llm_fn is not None:
            raw = llm_fn(system, user)
        else:
            if not arbiter._llm_enabled():
                return {"cohort": list(cohort), "skipped": "排行未启用（回归保险丝 / LLM 不可用）"}
            from llm_gateway import llm_complete
            ok, text, meta = llm_complete(system, user, timeout=180, prefer="weekend_input")
            if not ok:
                raise RuntimeError(f"LLM 调用失败: {str(meta)[:80]}")
            raw = text
        results = normalize(cohort, _parse(raw))
    except Exception as exc:  # noqa: BLE001 —— 一批失败不拖垮整轮；这一批不落记录，下次再排
        return {"cohort": list(cohort), "error": f"{type(exc).__name__}: {str(exc)[:120]}"}
    return {"cohort": list(cohort), "results": results}


def run(llm_fn: Optional[Any] = None, dry_run: bool = False, max_cohorts: int = 4) -> Dict[str, Any]:
    """入口：把还没排过队的达标包分批排行，落记录、写汇总表、更新状态与总览并提交。

    Returns {success, skipped?, cohorts: [...], ranked: n, error?}
    """
    todo = unranked_ready()
    if not todo:
        return {"success": True, "skipped": "没有未排队的达标包"}
    cohorts = [todo[i:i + COHORT_MAX] for i in range(0, len(todo), COHORT_MAX)][:max(0, int(max_cohorts))]
    out: Dict[str, Any] = {"success": True, "cohorts": [], "ranked": 0}
    if dry_run:
        out["dry_run"] = True
        out["cohorts"] = [{"cohort": c, "dry_run": True} for c in cohorts]
        return out
    seq_base = max([b["seq"] for b in all_results()] or [0])
    written: List[Path] = []
    for n, cohort in enumerate(cohorts, 1):
        res = rank_cohort(cohort, llm_fn=llm_fn)
        out["cohorts"].append(res)
        if not res.get("results"):
            continue
        at = now_utc() or ""
        report = _audit_dir() / f"ranking-{at.replace(':', '')}-{seq_base + n:04d}.json"
        payload = {"at": at, "seq": seq_base + n, "cohort": list(cohort), "results": res["results"],
                   "dims": list(DIMS), "weights": WEIGHTS}
        _audit_dir().mkdir(parents=True, exist_ok=True)
        save_json(report, payload)
        written.append(report)
        with state.state_lock():
            data = state.load_state()
            for r in res["results"]:
                if state.get_topic(data, r["topic_id"]) is not None:
                    state.set_flag(data, r["topic_id"], "ranking", {
                        "rank": r["rank"], "of": r["of"], "at": at, "composite": r["composite"],
                        "scores": r["scores"], "reason": r["reason"], "report": report.name})
            state.save_state(data)
        out["ranked"] += len(res["results"])
    if written:
        _write_markdown()
        from . import overview
        snapshot.commit_topics([], f"topics: 课题相对排行 {len(written)} 批 {out['ranked']} 个",
                               extra_paths=[str(p) for p in written] + [str(_markdown_path()),
                                                                        str(overview.refresh_path())])
    if out["ranked"] == 0:
        out["success"] = False
    return out


# --------------------------------------------------------------------------- 汇总表


def render_markdown(batches: List[Dict[str, Any]], data: Optional[Dict[str, Any]] = None) -> str:
    data = data if data is not None else state.load_state()
    lines = ["# 课题启动包相对排行", "",
             "> 出口仲裁的六维标准量的是「信息完整、可开工」，几乎人人满分；这里量的是**同批之间**的相对高下："
             "科学价值 / 新颖性 / 可行性 / 文献基础各 1–5 分，综合 = 0.35 / 0.25 / 0.25 / 0.15 加权。",
             "> **只在同一批内可比**：每批 = 一次运行时还没排过队的达标包（按达标时间先后，每批至多 "
             f"{COHORT_MAX} 个）；不同批的打分尺度不齐，没有跨批名次。",
             "> 都是模型意见，供决定先读哪些包；不参与晋级。原始记录见 `_audit/ranking-*.json`。", ""]
    for n, b in enumerate(batches, 1):
        rows = sorted(b["results"], key=lambda r: r.get("rank") or 99)
        lines += [f"## 第 {n} 批（{b['at'][:10]}，{len(rows)} 个）", "",
                  "| 名次 | 课题 | 综合 | 科学价值 | 新颖性 | 可行性 | 文献基础 | 理由 |",
                  "|---:|---|---:|---:|---:|---:|---:|---|"]
        for r in rows:
            tid = str(r.get("topic_id"))
            rec = state.get_topic(data, tid) or {}
            sc = r.get("scores") or {}
            comp = r.get("composite")
            lines.append(
                f"| {r.get('rank')}/{r.get('of')} | {str(rec.get('title') or tid)[:34]}<br>`{tid}` | "
                f"{f'{comp:.2f}' if isinstance(comp, (int, float)) else '—'} | "
                + " | ".join((str(sc.get(k)) if sc.get(k) else "—") for k in DIMS)
                + f" | {str(r.get('reason') or '')[:90]} |")
        lines.append("")
    return "\n".join(lines) + "\n"


def _write_markdown() -> Path:
    p = _markdown_path()
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_suffix(".md.tmp")
    tmp.write_text(render_markdown(all_results()), encoding="utf-8")
    tmp.replace(p)
    return p


def rank_cell(rec: Dict[str, Any]) -> str:
    """总览「排行」列的一格。"""
    rk = rec.get("ranking") or {}
    return f"{rk.get('rank')}/{rk.get('of')}" if rk.get("rank") else "—"


def _self_check() -> None:
    """自检：名次归一（只认本批、去重、漏掉的排末位、分数截断）与摘要抽取（纯函数，零 LLM）。"""
    cohort = ["a", "b", "c"]
    rows = normalize(cohort, {"ranking": [
        {"topic_id": "b", "scores": {"科学价值": 9, "新颖性": 5, "可行性": 4, "文献基础": 4}, "reason": "b 好"},
        {"topic_id": "zzz", "scores": {"科学价值": 5, "新颖性": 5, "可行性": 5, "文献基础": 5}},
        {"topic_id": "a", "scores": {"科学价值": 3, "新颖性": 3, "可行性": 3, "文献基础": 3}, "reason": "a 平"},
        {"topic_id": "a", "scores": {"科学价值": 5, "新颖性": 5, "可行性": 5, "文献基础": 5}},
    ]})
    by = {r["topic_id"]: r for r in rows}
    assert [r["topic_id"] for r in rows] == ["b", "a", "c"], rows
    assert by["b"]["scores"]["科学价值"] == 5, "分数截到 1–5"
    assert by["c"]["reason"].startswith("模型未列出") and by["c"]["rank"] == 3
    assert "zzz" not in by, "批外课题不收"
    assert abs(by["b"]["composite"] - (0.35 * 5 + 0.25 * 5 + 0.25 * 4 + 0.15 * 4)) < 1e-9
    text = ("# t\n\n## 问题一句话陈述\n\n能否 X？\n\n## 新颖性对照\n\n1. 与甲的差异说明文字足够长了。\n"
            "2. 与乙的另一条差异说明文字也够长。\n\n## S1\n判据：信噪比 ≥3。\n\n## 预期结果与成功图景\n预期信号 0.1。\n")
    nov = _section(text, ("新颖性对照", "差异点"), 400)
    assert nov.startswith("1. 与甲") and "S1" not in nov
    assert "信噪比" in _criteria_lines(text)
    assert rank_cell({}) == "—" and rank_cell({"ranking": {"rank": 2, "of": 9}}) == "2/9"
    print("✓ topic_pipeline.ranking 自检通过")


if __name__ == "__main__":
    _self_check()

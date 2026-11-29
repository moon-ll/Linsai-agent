# -*- coding: utf-8 -*-
"""课题启动包管线（v8）——输入端语义判重（v8.0.193，agent 执行）。

用户裁决（2026-11-29）：每个课题聚焦一个具体的问题，重复问题不进入流程；
关键判断不能简单通过机械指标判断，引入对应 agent 执行。

为什么机械门不够：注册时的 A2 新颖性硬门是 2-gram Jaccard ≥0.50 拒收——它拦得住
字面高度相似的重复，拦不住「措辞不同、研究对象与判据实质相同」的同一问题
（如「能否用 HHG 分离 Berry 曲率偶极」vs「能否用偏振分辨谐波谱反演 Berry 曲率
偶极贡献」——字面几乎不重叠，是同一个可判定问题）。

判重两层：
  ① 机械预筛（零 LLM，语义不变）：相似度 ≥ A2_NOVELTY_THRESHOLD → 直接拒（注册门原有行为）；
  ② agent 语义仲裁：机械门过了的候选，与机械相似度最高的前 3 个既有课题（各取
     标题 + 一句话问题）交给 LLM 裁定——研究对象、观测通道、可判定判据实质相同
     （仅措辞/视角不同）→ 重复；同方向但问题实质不同 → 放行。提示词保守口径：
     确信重复才判 duplicate。

失败语义：仲裁失败/LLM 不可用 **fail-open**（放行 + 记「仲裁失败」入台账）——
接口抖动不该吞掉候选；误放行的重复由 ready 前的 A2 对照与人工审阅兜底。

成本有界：每次注册 ≤1 次小调用；注册频率 = 每周候选 ≤5 个 + 手动，可忽略。
开关：memory/config/workbench.json 的 dedup_agent（缺省 true）；
回归保险丝：环境变量 LINSAI_NO_LLM 置位时跳过仲裁（纯机械口径，回归进程零 LLM）。

用法示例：
    from topic_pipeline import sem_dedup
    dd = sem_dedup.check_duplicate("新课题", "问题陈述", novelty=nov)
    if dd["verdict"] == "duplicate": ...   # 重复，不注册
"""
from __future__ import annotations

import json
import os
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

from . import constants as _C
from . import similarity, state
from .constants import A2_NOVELTY_THRESHOLD

#: 与既有课题做语义对照时取机械相似度最高的前几个
TOP_COMPETITORS = 3


def _dedup_agent_enabled() -> bool:
    """开关：workbench.json 的 dedup_agent（缺省 true）。独立小读取器——不走 daily._config()，
    避免 registration → sem_dedup → daily → discovery → registration 循环导入。"""
    try:
        path = _C.PROJECT_ROOT / "memory" / "config" / "workbench.json"
        cfg = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
        return bool(cfg.get("dedup_agent", True))
    except Exception:  # noqa: BLE001 —— 配置缺失/损坏按缺省（启用）
        return True


def _audit_path() -> Path:
    stamp = datetime.now(timezone.utc).strftime("%Y-%m")
    return _C.TOPICS_ROOT / "_audit" / f"dedup-{stamp}.jsonl"


def _log(record: Dict[str, Any]) -> None:
    """判重台账（逐行 JSON）：语义仲裁与硬拒都留痕，供总览与提示词回流。"""
    try:
        path = _audit_path()
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("a", encoding="utf-8") as f:
            f.write(json.dumps(record, ensure_ascii=False) + "\n")
    except Exception:  # noqa: BLE001 —— 台账失败不阻断注册
        pass


def _llm_available() -> bool:
    if os.environ.get("LINSAI_NO_LLM") or os.environ.get("LINSAI_NO_HERMES"):
        return False  # 回归保险丝：测试进程零 LLM
    if not _dedup_agent_enabled():
        return False  # 配置开关（有成本含义的调整，见 CHANGELOG v8.0.193）
    try:
        from llm_gateway import is_llm_available
        return bool(is_llm_available())
    except Exception:  # noqa: BLE001
        return False


def _competitors(problem_text: str, k: int = TOP_COMPETITORS) -> List[Dict[str, str]]:
    """机械相似度最高的前 k 个既有课题（{id, title, text, score}）。"""
    scored: List[Dict[str, Any]] = []
    for t in state.all_topics_for_match():
        text = t.get("text", "")
        if not text.strip():
            continue
        s = similarity.jaccard_similarity(problem_text, [text])
        scored.append({"id": t.get("id", ""), "title": t.get("title", ""),
                       "text": text, "score": round(s, 3)})
    scored.sort(key=lambda x: -x["score"])
    return scored[:k]


def _default_llm(system: str, user: str) -> Dict[str, Any]:
    """经 llm_gateway 调 LLM 并解析 JSON（任务标签沿用 weekend_input：小调用、关思考）。"""
    from llm_gateway import llm_complete
    ok, text, _meta = llm_complete(system, user, timeout=90, prefer="weekend_input")
    if not ok:
        raise RuntimeError(f"LLM 调用失败: {str(_meta)[:80]}")
    try:
        return json.loads(text)
    except Exception:
        m = re.search(r"\{[^{}]*\}", text, re.S)
        if not m:
            raise RuntimeError("LLM 未返回可解析 JSON")
        return json.loads(m.group(0))


def check_duplicate(
    title: str,
    problem: str,
    novelty: Optional[Dict[str, Any]] = None,
    llm_fn: Optional[Any] = None,
    source: str = "manual",
    dry_run: bool = False,
) -> Dict[str, Any]:
    """输入端判重：机械预筛 + agent 语义仲裁。

    Args:
        novelty: registration.novelty_report 的结果（预筛复用它，避免重复算相似度）。
        llm_fn: 测试注入的仲裁回调 (system, user) -> dict；None 用默认网关路径。
        dry_run: True 时不写台账。

    Returns:
        {verdict: "distinct"|"duplicate", band: "hard"|"arbiter"|"fail_open"|"disabled",
         duplicate_of: 课题 ID 或空, reason, novelty}
    """
    problem_text = f"{title} {problem or ''}".strip()
    nov = novelty  # 预筛结果由调用方传入（register_question 已算过）

    # ① 机械预筛：≥ 阈值直接拒（注册门既有语义，零 LLM）
    if nov is not None and not nov["passed"]:
        rec = {"at": state._now(), "title": title[:80], "source": source,
               "band": "hard", "verdict": "duplicate",
               "duplicate_of": "", "reason": f"机械相似度 {nov['max_score']} ≥ {A2_NOVELTY_THRESHOLD}"}
        if not dry_run:
            _log(rec)
        return {"verdict": "duplicate", "band": "hard", "duplicate_of": "", "reason": rec["reason"],
                "novelty": nov}

    # ② agent 语义仲裁
    comps = _competitors(problem_text)
    if not comps:
        return {"verdict": "distinct", "band": "disabled", "duplicate_of": "",
                "reason": "库内无既有课题，无从对照", "novelty": nov}
    if llm_fn is None and not _llm_available():
        return {"verdict": "distinct", "band": "disabled",
                "duplicate_of": "", "reason": "语义仲裁未启用（配置关闭 / LLM 不可用 / 回归保险丝）",
                "novelty": nov}

    comp_block = "\n\n".join(
        f"【既有课题 {i + 1}】ID: {c['id']}\n标题：{c['title']}\n问题：{c['text']}"
        for i, c in enumerate(comps))
    system = (
        "你是课题库的审题助手。判断候选问题是否与某个既有课题是**同一个具体问题**——"
        "研究对象、观测/计算通道、可判定判据实质相同（仅措辞、视角或详略不同）即算重复；"
        "同一个大方向但问题实质不同（不同的物理量、不同的机制、不同的可判定答案）不算。"
        '只输出 JSON：{"duplicate": true/false, "duplicate_of": "重复时填既有课题 ID，否则空串", "reason": "≤60字"}'
    )
    user = (
        f"【候选问题】{problem_text[:600]}\n\n{comp_block}\n\n"
        "（机械相似度仅供参考，措辞不同的同一问题字面重叠可以很低。"
        "保守口径：仅在确信是同一问题时返回 true。）"
    )
    try:
        fn = llm_fn if llm_fn is not None else _default_llm
        verdict = fn(system, user)
        duplicate = bool(isinstance(verdict, dict) and verdict.get("duplicate") is True)
        dup_of = str((verdict or {}).get("duplicate_of") or "").strip()
        reason = str((verdict or {}).get("reason") or "")[:80]
        if duplicate and not dup_of:
            dup_of = comps[0]["id"]  # 未指认时归到机械最相似者
        band = "arbiter"
    except Exception as exc:  # noqa: BLE001 —— fail-open：接口抖动不吞候选
        duplicate, dup_of = False, ""
        reason = f"仲裁失败（fail-open 放行）: {str(exc)[:60]}"
        band = "fail_open"

    rec = {"at": state._now(), "title": title[:80], "source": source, "band": band,
           "verdict": "duplicate" if duplicate else "distinct",
           "duplicate_of": dup_of if duplicate else "", "reason": reason,
           "top_scores": {c["id"]: c["score"] for c in comps}}
    if not dry_run:
        _log(rec)
    return {"verdict": "duplicate" if duplicate else "distinct", "band": band,
            "duplicate_of": dup_of if duplicate else "", "reason": reason, "novelty": nov}


def _self_check() -> None:
    """自检：预筛带 / 仲裁解析 / fail-open 语义。"""
    nov_hard = {"max_score": 0.9, "threshold": A2_NOVELTY_THRESHOLD,
                "passed": False, "competitor": "x", "competitors": []}
    dd = check_duplicate("t", "p", novelty=nov_hard, llm_fn=lambda *a: (_ for _ in ()).throw(AssertionError("硬拒不应调 LLM")), dry_run=True)
    assert dd["verdict"] == "duplicate" and dd["band"] == "hard"

    nov_ok = {"max_score": 0.1, "threshold": A2_NOVELTY_THRESHOLD, "passed": True,
              "competitor": "", "competitors": []}
    dd = check_duplicate("t", "p", novelty=nov_ok,
                         llm_fn=lambda s, u: {"duplicate": True, "duplicate_of": "general-x", "reason": "同一问题"},
                         source="test", dry_run=True)
    assert dd["verdict"] == "duplicate" and dd["duplicate_of"] == "general-x" and dd["band"] == "arbiter"
    dd = check_duplicate("t", "p", novelty=nov_ok,
                         llm_fn=lambda s, u: {"duplicate": False, "reason": "问题不同"},
                         source="test", dry_run=True)
    assert dd["verdict"] == "distinct" and dd["band"] == "arbiter"
    dd = check_duplicate("t", "p", novelty=nov_ok,
                         llm_fn=lambda s, u: (_ for _ in ()).throw(RuntimeError("接口抖动")),
                         source="test", dry_run=True)
    assert dd["verdict"] == "distinct" and dd["band"] == "fail_open", dd
    assert "fail-open" in dd["reason"]
    print("✓ sem_dedup 自检通过")


if __name__ == "__main__":
    _self_check()

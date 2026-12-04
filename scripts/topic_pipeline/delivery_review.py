"""新交付验收——v9 起并入唯一出口 agent（arbiter）的薄兼容壳。

用户裁决 2026-12-04：「机械审核初筛，agent 审核评判」——评判只能有一道 agent。
原先本模块是第二道 LLM 判官，与 arbiter 并列、各自落盘、各自 digest，是重复任务。
现在评判逻辑（全文证据、联审 rubric、digest、带记忆复审、 verdict 压分）全部收敛到
arbiter.py；本模块只做两件事：

1. 把 arbiter 的联审能力以旧函数名 re-export，兼容 CLI / gap_repair / 既有测试；
2. 提供 delivery_* 别名，供"只看新交付"的调用语义（内部仍走同一道 agent、同一口径）。

六维 DELIVERY_DIMS / delivery_rubric 仍从 writing_standard 导出，供测试与文档引用；
真正的评判提示词在 arbiter 里由 judge_rubric + unified_review_addendum 组成。
"""

from . import arbiter as _A
from . import constants as _C
from .writing_standard import (
    DELIVERY_DIMS, MAIN_REPORT_REL, MAIN_SUPPLEMENT_REL, delivery_rubric,
)

# ── 单一真相源：全部委托 arbiter ────────────────────────────────────────────
has_delivery = _A.has_delivery
build_evidence = _A.build_evidence
latest_record = _A.latest_record


def prior_findings(topic_id, tdir=None):
    """薄壳包装：arbiter.prior_findings 需要 tdir，这里按状态总线补齐。"""
    if tdir is None:
        from . import state
        d = state.topic_dir(topic_id)
        if d is None:
            return {}
        from pathlib import Path
        tdir = Path(d)
    return _A.prior_findings(topic_id, tdir)


def arbitrate_delivery(topic_id, llm_fn=None, dry_run=False, tdir=None, full=True):
    """联审单个包——直接委托唯一判官 arbiter；dry-run 早退，不烧 LLM。"""
    if tdir is None:
        from . import state
        d = state.topic_dir(topic_id)
        if d is None:
            return {"topic_id": topic_id, "verdict": "unjudged", "reason": "课题目录不存在"}
        from pathlib import Path
        tdir = Path(d)
    if dry_run:
        def _n(rel):
            f = tdir / rel
            return len(__import__("re").sub(r"\s", "", f.read_text(encoding="utf-8"))) if f.exists() else 0
        p = prior_findings(topic_id)
        return {"topic_id": topic_id, "verdict": "unjudged", "digest": _A._scheme_digest(tdir),
                "reason": f"dry-run：将送审 主报告 {_n(MAIN_REPORT_REL)} 字 + 补充 {_n(MAIN_SUPPLEMENT_REL)} 字"
                          + (f"；上轮 {len(p['gaps'])} 条缺口必查" if p.get("gaps") else ""),
                "mode": "dry-run"}
    return _A.arbitrate_topic(topic_id, llm_fn=llm_fn, dry_run=dry_run, tdir=tdir)


def review_all(topic_ids=None, llm_fn=None, dry_run=False, limit=None,
               only_with_delivery=True):
    """批量联审——委托唯一判官 arbiter；保留「只看有交付包」的过滤语义。"""
    from . import state
    from pathlib import Path
    if topic_ids is None:
        root = _C.TOPICS_ROOT / "ready"
        topic_ids = sorted(d.name for d in root.iterdir() if d.is_dir()) if root.exists() else []
    if limit:
        topic_ids = topic_ids[:limit]
    if only_with_delivery:
        kept = []
        for tid in topic_ids:
            d = state.topic_dir(tid)
            if d is not None and has_delivery(Path(d)):
                kept.append(tid)
        topic_ids = kept
    if dry_run:
        # 兼容壳的 dry-run 承诺是「早退不烧 LLM」。arbiter.arbitrate_topic 的 dry_run
        # 是历史契约（--arbitrate --dry-run 仍调判官、只是不落盘），不能直接透传；
        # 这里逐个走 arbitrate_delivery 的早退分支，只报「将送审什么」。
        results = []
        for tid in topic_ids:
            d = state.topic_dir(tid)
            results.append(arbitrate_delivery(tid, llm_fn=llm_fn, dry_run=True,
                                              tdir=Path(d) if d else None))
        summary = {"ran": len(results),
                   **{v: sum(1 for r in results if r.get("verdict") == v)
                      for v in ("pass", "weak", "fail", "unjudged")}}
        return {**summary, "prior_open": 0, "results": results,
                "report": None, "report_file": ""}
    return _A.arbitrate_all(topic_ids=topic_ids, llm_fn=llm_fn, dry_run=dry_run)

# 新交付 digest 的旧名：与 arbiter 统一哈希同源（两份新交付都在时计入）。
# 无新交付的包返回空串的语义由薄壳补上——arbiter._scheme_digest 对老包返回老哈希，不为空。
def delivery_digest(tdir) -> str:
    return _A._scheme_digest(tdir) if _A.has_delivery(tdir) else ""


def delivery_paths(tdir):
    from pathlib import Path
    return {"report": Path(tdir) / MAIN_REPORT_REL, "supplement": Path(tdir) / MAIN_SUPPLEMENT_REL}


def _audit_dir():
    return _A._audit_dir()


def _now():
    return _A._now()


def _self_check() -> None:
    """薄壳自检：确认委托链与统一口径一致（不再有独立判官）。"""
    import tempfile
    from pathlib import Path
    with tempfile.TemporaryDirectory() as td:
        tdir = Path(td)
        assert not has_delivery(tdir)
        assert delivery_digest(tdir) == ""
        (tdir / MAIN_REPORT_REL).parent.mkdir(parents=True, exist_ok=True)
        (tdir / MAIN_REPORT_REL).write_text("# 主报告\n立项依据\n" + "论证内容。" * 30, encoding="utf-8")
        assert not has_delivery(tdir)
        (tdir / MAIN_SUPPLEMENT_REL).write_text("# 补充材料\n理论基座\n" + "理论公式。" * 30, encoding="utf-8")
        assert has_delivery(tdir)
        d1 = delivery_digest(tdir)
        assert build_evidence(tdir)
        good = {"verdict": "pass", "scores": {k: 5 for k in _A._DIMS}, "gaps": [], "reason": "ok"}
        r = arbitrate_delivery("x", llm_fn=lambda s, u: good, tdir=tdir)
        assert r["verdict"] == "pass" and r["digest"] == _A._scheme_digest(tdir)
    print("delivery_review (thin shell) self-check OK")


if __name__ == "__main__":
    _self_check()

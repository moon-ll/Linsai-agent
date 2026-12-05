# -*- coding: utf-8 -*-
"""课题启动包管线（v8）——轻量状态总线 `_topics.json`。

v8 设计原则（对比 v7 `_lifecycle.json` 的 60 字段状态机）：状态由「目录位置 +
课题卡头域」承载，_topics.json 只存轻量元数据索引，正文一律落文件。

用法示例：
    from topic_pipeline import state
    with state.state_lock():
        st = state.load_state()
        state.set_stage(st, "general-mos2-hhg-20261116", "kickoff")
        state.save_state(st)
"""
from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

from common import file_lock, load_json, save_json

from . import constants as _C
from .constants import REJECTED_DIRNAME, STAGES


def _now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def state_lock():  # noqa: ANN201
    """跨进程状态锁（写路径必须持有）。"""
    return file_lock("topic-pipeline")


def topic_lock(topic_id: str, blocking: bool = True):  # noqa: ANN201
    """单课题写入锁（v9.0.4）：同一课题的每日 worker 与 --repair 互斥，不同课题可并行。

    lock_name 做 slug 化，避免课题 ID 里的特殊字符进入锁文件名。
    """
    import re as _re
    safe = _re.sub(r"[^A-Za-z0-9_-]", "_", str(topic_id))[:96]
    return file_lock(f"topic-{safe}", blocking=blocking)


def _state_file():
    """状态文件路径（动态取 TOPICS_ROOT，测试可重定向）。"""
    return _C.TOPICS_ROOT / "_topics.json"


def load_state() -> Dict[str, Any]:
    data = load_json(_state_file(), default=None)
    if not isinstance(data, dict):
        data = {}
    data.setdefault("topics", {})
    data.setdefault("rejected", {})
    return data


def save_state(data: Dict[str, Any]) -> None:
    data["updated_at"] = _now()
    save_json(_state_file(), data)


def get_topic(data: Dict[str, Any], topic_id: str) -> Optional[Dict[str, Any]]:
    t = data.get("topics", {}).get(topic_id)
    return t if isinstance(t, dict) else None


def upsert_topic(data: Dict[str, Any], topic_id: str, fields: Dict[str, Any]) -> Dict[str, Any]:
    topics = data.setdefault("topics", {})
    rec = topics.setdefault(topic_id, {})
    rec.update({k: v for k, v in fields.items() if v is not None})
    rec.setdefault("created_at", _now())
    rec["updated_at"] = _now()
    return rec


def set_stage(data: Dict[str, Any], topic_id: str, stage: str, note: str = "") -> Dict[str, Any]:
    """更新课题阶段；stage 必须是五阶段之一。"""
    if stage not in STAGES:
        raise ValueError(f"非法阶段: {stage}（合法值 {STAGES}）")
    rec = upsert_topic(data, topic_id, {"stage": stage})
    history = rec.setdefault("stage_history", [])
    history.append({"stage": stage, "at": _now(), "note": note})
    return rec


def set_flag(data: Dict[str, Any], topic_id: str, key: str, value: Any) -> Dict[str, Any]:
    return upsert_topic(data, topic_id, {key: value})


class StageDirConflict(RuntimeError):
    """阶段目录冲突：磁盘上同 ID 课题目录无法安全搬移（须人工合并）。"""


def stage_copies(topic_id: str) -> List["Path"]:  # noqa: F821
    """全阶段扫描：磁盘上现存的同 ID 课题目录（按 STAGES 顺序）。"""
    from pathlib import Path

    return [p for p in (Path(_C.TOPICS_ROOT) / st / topic_id for st in STAGES) if p.is_dir()]


def stage_dir_issues(topic_id: str, stage: str, require_report: bool = False) -> List[str]:
    """阶段目录一致性核查（零写入）：目录位置须与状态阶段一致，且无跨阶段副本。

    v8.0.161 新增。2026-11-24 ati-holography 实例：状态记 ready、看板计 18 个
    启动包，而 ready/ 下只有课题卡，完整包留在 kickoff/——监控与治理日报均未发现。

    Args:
        require_report: ready/active 课题须有 topic-report.md（启动包完整）。

    Returns:
        问题说明列表；一致时为空列表。
    """
    from pathlib import Path

    names = [p.parent.name for p in stage_copies(topic_id)]
    issues: List[str] = []
    if stage not in names:
        where = f"（磁盘副本在: {','.join(names)}）" if names else "（磁盘无目录）"
        issues.append(f"阶段目录缺失: {topic_id} 状态为 {stage} 但 {stage}/ 下无目录{where}")
    extra = [n for n in names if n != stage]
    if extra:
        issues.append(f"阶段目录重复: {topic_id} 在 {stage}/ 之外另有副本: {','.join(extra)}")
    if require_report and stage in names \
            and not (Path(_C.TOPICS_ROOT) / stage / topic_id / "topic-report.md").exists():
        issues.append(f"启动包不完整: {topic_id} 的 {stage}/ 目录缺 topic-report.md")
    return issues


def plan_move(topic_id: str, to_stage: str) -> Dict[str, Any]:
    """阶段搬移预检（零写入）：在改状态之前判定能否安全搬移。

    v8.0.161 新增。搬移来源只认磁盘扫描，不信任状态记录——状态可能已被重置
    或领先于目录；原实现在目标目录已存在时静默返回目标，而 topic_dir 优先信任
    状态记录，状态一旦指向目标阶段，源目录就解析成目标自身，启动包留在原阶段。

    Returns:
        {dst, src, ok, conflict}：
        - 目标已在位且无其它副本 → src=None（幂等空操作）
        - 目标不存在、恰有一个其它阶段副本 → src=该副本
        - 其余情况 → ok=False + conflict 说明（调用方不得改状态）
    """
    from pathlib import Path

    dst = Path(_C.TOPICS_ROOT) / to_stage / topic_id
    others = [p for p in stage_copies(topic_id) if p.parent.name != to_stage]
    plan: Dict[str, Any] = {"dst": dst, "src": None, "ok": True, "conflict": ""}
    if len(others) > 1:
        plan["ok"] = False
        plan["conflict"] = (f"{topic_id} 在多个阶段目录下有副本"
                            f"（{','.join(p.parent.name for p in others)}），无法判定搬移来源")
    elif others and dst.exists():
        plan["ok"] = False
        plan["conflict"] = (f"目标 {to_stage}/{topic_id} 已存在，而 "
                            f"{others[0].parent.name}/{topic_id} 仍有副本（须人工合并）")
    elif others:
        plan["src"] = others[0]
    return plan


def _apply_move(plan: Dict[str, Any]) -> Optional["Path"]:  # noqa: F821
    """按预检结果执行物理搬移（预检后目标被并发创建 → 仍按冲突报错，不覆盖）。"""
    import shutil as _shutil

    src, dst = plan["src"], plan["dst"]
    if src is None:
        return dst if dst.exists() else None
    dst.parent.mkdir(parents=True, exist_ok=True)
    if dst.exists():
        raise StageDirConflict(
            f"阶段目录冲突：搬移执行时目标 {dst.parent.name}/{dst.name} 已被并发创建")
    _shutil.move(str(src), str(dst))
    return dst


def flag_dir_conflict(topic_id: str, messages: List[str]) -> None:
    """阶段目录冲突挂起：置 needs_human 并把说明写入 check_gaps（看板/监控可见）。"""
    with state_lock():
        data = load_state()
        upsert_topic(data, topic_id, {
            "needs_human": True, "check_gaps": list(messages), "stage_dir_conflict": list(messages)})
        save_state(data)


def transition(topic_id: str, to_stage: str, note: str = "") -> Dict[str, Any]:
    """阶段流转唯一入口（v8.0.1）：状态 set_stage + 目录物理搬移。

    「阶段即目录」不变量：任何阶段变更必须同时改 _topics.json 与物理目录，
    否则 topic_dir 信任状态记录会指向不存在的目录（2026-11-17 全量验证发现的
    破缺点：acceptance 晋级 ready、CLI/Web activate、CLI archive 等 4 处只改状态）。

    v8.0.161：预检先于改状态——目标目录已存在而别处仍有副本时抛 StageDirConflict，
    状态与目录都不动（此前静默跳过搬移，启动包留在原阶段）。

    Returns:
        {topic_id, from, to, dir}；课题不存在抛 KeyError，目录冲突抛 StageDirConflict。
    """
    if to_stage not in STAGES:
        raise ValueError(f"非法阶段: {to_stage}（合法值 {STAGES}）")
    with state_lock():
        data = load_state()
        rec = get_topic(data, topic_id)
        if not rec:
            raise KeyError(f"课题不存在: {topic_id}")
        from_stage = rec.get("stage", "")
        plan = plan_move(topic_id, to_stage)
        if not plan["ok"]:
            raise StageDirConflict(f"阶段目录冲突：{plan['conflict']}")
        set_stage(data, topic_id, to_stage, note)
        save_state(data)
        moved = _apply_move(plan)
    if moved is not None:
        sync_card_stage(moved, to_stage)
    return {"topic_id": topic_id, "from": from_stage, "to": to_stage, "dir": moved}


def sync_card_stage(tdir: Any, stage: str) -> bool:
    """课题卡头域的「状态」行同步为所在阶段（v8.0.179）。流转后调用；也可单独用于补齐存量。"""
    from pathlib import Path

    from . import card

    try:
        return card.set_card_stage(Path(tdir) / "topic-card.md", stage)
    except OSError:
        return False       # 卡片写不进去不影响流转本身（状态与目录已是新阶段）


def move_to_rejected(topic_id: str) -> Optional["Path"]:  # noqa: F821
    """否决流转的目录搬移：任意阶段 → _rejected-questions/（状态由 reject_topic 清）。"""
    from pathlib import Path
    import shutil as _shutil

    src = topic_dir(topic_id)
    if src is None:
        return None
    dst = _C.TOPICS_ROOT / REJECTED_DIRNAME / topic_id
    if Path(src).resolve() == dst.resolve():
        return dst
    dst.parent.mkdir(parents=True, exist_ok=True)
    if dst.exists():
        return dst
    _shutil.move(str(src), str(dst))
    return dst


def reject_topic(data: Dict[str, Any], topic_id: str, reason: str) -> Dict[str, Any]:
    """问题候选否决：移入台账（保留否决理由，防重复立项）。"""
    rec = get_topic(data, topic_id) or {}
    data.setdefault("rejected", {})[topic_id] = {
        "title": rec.get("title", ""),
        "reason": reason,
        "rejected_at": _now(),
        "migrated_from": rec.get("migrated_from", ""),
    }
    data.get("topics", {}).pop(topic_id, None)
    return data["rejected"][topic_id]


def list_by_stage(data: Dict[str, Any], stage: str) -> List[str]:
    return [tid for tid, rec in sorted(data.get("topics", {}).items())
            if isinstance(rec, dict) and rec.get("stage") == stage]


def topic_dir(topic_id: str, stage: Optional[str] = None) -> Optional["Path"]:  # noqa: F821
    """课题目录定位：优先信任状态记录的阶段，状态缺失时按目录扫描。"""
    from pathlib import Path

    if stage:
        p = _C.TOPICS_ROOT / stage / topic_id
        return p if p.exists() else None
    data = load_state()
    rec = get_topic(data, topic_id)
    if rec and rec.get("stage"):
        p = _C.TOPICS_ROOT / rec["stage"] / topic_id
        if p.exists():
            return p
    for st in STAGES:
        p = _C.TOPICS_ROOT / st / topic_id
        if p.exists():
            return p
    if (_C.TOPICS_ROOT / REJECTED_DIRNAME / topic_id).exists():
        return _C.TOPICS_ROOT / REJECTED_DIRNAME / topic_id
    return None


def move_topic_dir(topic_id: str, to_stage: str) -> Optional["Path"]:  # noqa: F821
    """阶段即目录：物理搬移课题目录到目标阶段（幂等，不覆盖已有目标）。

    v8.0.161：目标已存在且别处仍有副本 → 抛 StageDirConflict（不再静默跳过）。
    状态流转请走 transition——它先预检再改状态。
    """
    plan = plan_move(topic_id, to_stage)
    if not plan["ok"]:
        raise StageDirConflict(f"阶段目录冲突：{plan['conflict']}")
    return _apply_move(plan)


def all_topics_for_match() -> List[Dict[str, str]]:
    """供新颖性对照 / 周末输入链 topic_match 使用的全阶段课题清单。

    Returns:
        [{id, title, stage, dir, text}]（text = 标题 + 一句话问题）
    """
    data = load_state()
    out: List[Dict[str, str]] = []
    for tid, rec in sorted(data.get("topics", {}).items()):
        if not isinstance(rec, dict):
            continue
        d = topic_dir(tid, rec.get("stage"))
        out.append({
            "id": tid,
            "title": rec.get("title", ""),
            "stage": rec.get("stage", ""),
            "dir": str(d) if d else "",
            "text": f"{rec.get('title', '')} {rec.get('problem', '')}",
        })
    return out

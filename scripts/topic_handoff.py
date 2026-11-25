#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""课题流转后的工作台衔接（v8.0.164，工作台核心层）。

v8 需求：启动包被人工启动后进入正式研究（林赛做 1v1 协作助手）；课题收尾归档时
关键知识回流知识库。此前这两步都只搬目录——启动后只打印一句「建议同步
task_manager 建任务」，归档后不往知识库写任何东西。

本脚本位于工作台核心层（可导入 task_manager / knowledge_base），由课题管线经
子进程调用（管线不得导入核心模块，见 AGENTS.md「模块分类与导入边界」）：
    python3 scripts/topic_handoff.py --activated <topic_id>
    python3 scripts/topic_handoff.py --archived  <topic_id>
标准输出最后一行为 JSON 结果。

--activated（幂等）：建「课题推进」任务并置为进行中。任务描述写入启动包各文件的
    绝对路径与建议的第一句话；任务进入进行中后由 task_manager 同步到
    working-context 的 active_projects，1v1 会话由此知道当前在推进哪个课题。
--archived：① 核心文件原样拷入 knowledge/raw/projects/<topic_id>/（raw 层保留原貌）；
    ② 写项目索引 knowledge/wiki/projects/<topic_id>.json（与 v7 归档页同构）；
    ③ 经 knowledge_base.save_proposal_sync 门面写知识库页面（type=proposal）；
    ④ 关闭对应的「课题推进」任务。
    沿用 v7 归档回流的约定位置，v8 课题自此也进入同一套知识库检索面。

用法示例：
    python3 scripts/topic_handoff.py --activated general-xxx-20261125
    python3 scripts/topic_handoff.py --archived general-xxx-20260726
    python3 scripts/topic_handoff.py --self-check
"""
from __future__ import annotations

import argparse
import contextlib
import io
import json
import re
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional

sys.path.insert(0, str(Path(__file__).parent.parent))

from paths import KNOWLEDGE_DIR, PROJECT_ROOT  # noqa: E402

#: 归档时拷入知识库 raw 层的核心文件（缺失的跳过）
CORE_FILES = (
    "topic-report.md",
    "topic-card.md",
    "02_problem/problem.md",
    "03_scheme/scheme.md",
    "04_references/references.bib",
    "01_background/literature-map.md",
    "01_background/reading-notes.md",
)


def _now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _marker(topic_id: str) -> str:
    return f"[topic:{topic_id}]"


def _find_tasks(tm, topic_id: str, statuses: ("active", "backlog", "completed")) -> List[dict]:
    out = []
    for st in statuses:
        for t in tm.list_tasks(status=st):
            if _marker(topic_id) in str(t.get("description", "")):
                out.append(t)
    return out


def _statement(tdir: Path) -> str:
    """问题定位里的一句话陈述（剥掉引用符/加粗等行首装饰）。"""
    p = tdir / "02_problem" / "problem.md"
    if not p.exists():
        return ""
    m = re.search(r"^#{1,4}\s[^\n]*问题一句话陈述[^\n]*\n", p.read_text(encoding="utf-8"), re.M)
    if not m:
        return ""
    for line in m.string[m.end():].splitlines():
        s = re.sub(r"^[\s>*\-–—|`#]+", "", line).strip()
        if s and not s.startswith("迁移自"):
            return re.sub(r"\[\[([^\]|]+)\]\]", r"\1", s)
    return ""


def _scheme_outline(tdir: Path) -> str:
    """方案分解的步骤标题与首月路线标题（知识库页面用）。"""
    p = tdir / "03_scheme" / "scheme.md"
    if not p.exists():
        return ""
    heads = re.findall(r"^#{1,3}\s+(S\d+[^\n]*|首月路线[^\n]*)$", p.read_text(encoding="utf-8"), re.M)
    return "\n".join(h.strip() for h in heads)


def on_activated(topic_id: str, tm=None, tstate=None) -> Dict[str, Any]:
    """启动后建推进任务（幂等）。tm / tstate 可注入（测试用）。"""
    if tm is None:
        import task_manager as tm
    if tstate is None:
        from topic_pipeline import state as tstate
    rec = tstate.get_topic(tstate.load_state(), topic_id) or {}
    tdir = tstate.topic_dir(topic_id)
    if not tdir:
        return {"ok": False, "error": f"课题目录不存在: {topic_id}"}
    tdir = Path(tdir)
    title = rec.get("title") or topic_id
    existing = _find_tasks(tm, topic_id, ("active", "backlog"))
    with contextlib.redirect_stdout(io.StringIO()):  # task_manager 的进度打印不混进 JSON 输出
        if existing:
            if existing[0].get("status") != "active":
                tm.transition_task(existing[0]["task_id"], "active")
            return {"ok": True, "task_id": existing[0]["task_id"], "created": False}
        def _rel(rel: str) -> str:
            return str(tdir / rel) if (tdir / rel).exists() else f"（缺 {rel}）"
        related = rec.get("related") or []
        desc = "\n".join([
            f"课题启动包已人工启动，进入正式研究。{_marker(topic_id)}",
            f"课题 ID: {topic_id}",
            f"课题报告: {_rel('topic-report.md')}",
            f"方案与首月路线: {_rel('03_scheme/scheme.md')}",
            f"问题定位: {_rel('02_problem/problem.md')}",
            f"参考文献: {_rel('04_references/references.bib')}",
            f"关联课题: {', '.join(related) if related else '（无）'}",
            "",
            f"建议开场（可直接对林赛说）：请读取课题报告 {_rel('topic-report.md')}，我们按首月路线推进第 1 周。",
        ])
        task_id, _ = tm.create_task(title=f"课题推进：{title}", category="research", priority="high",
                                    description=desc, project=title)
        tm.transition_task(task_id, "active")
    return {"ok": True, "task_id": task_id, "created": True}


def on_archived(topic_id: str, tm=None, tstate=None, knowledge_dir: Optional[Path] = None,
                save_page: Optional[Callable[[str, Dict[str, Any]], str]] = None) -> Dict[str, Any]:
    """归档后知识回流（raw 层 + 项目索引 + 知识库页面）并关闭推进任务。

    knowledge_dir / save_page 可注入（测试用）；默认写生产知识库，
    页面经 knowledge_base.save_proposal_sync 门面（type=proposal，project=NSFC-强场超快）。
    """
    if tm is None:
        import task_manager as tm
    if tstate is None:
        from topic_pipeline import state as tstate
    if save_page is None:
        from knowledge_base import save_proposal_sync as save_page
    rec = tstate.get_topic(tstate.load_state(), topic_id) or {}
    tdir = tstate.topic_dir(topic_id)
    if not tdir:
        return {"ok": False, "error": f"课题目录不存在: {topic_id}"}
    tdir = Path(tdir)
    kdir = Path(knowledge_dir) if knowledge_dir is not None else KNOWLEDGE_DIR
    title = rec.get("title") or topic_id
    archived_at = next((h.get("at") for h in reversed(rec.get("stage_history") or [])
                        if h.get("stage") == "archive"), "") or _now()

    # ① raw 层：核心文件原样拷入（已存在则覆盖，保证与归档包一致）
    dest = kdir / "raw" / "projects" / topic_id
    copied: List[str] = []
    for rel in CORE_FILES:
        src = tdir / rel
        if src.is_file() and src.stat().st_size > 0:
            (dest / rel).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dest / rel)
            copied.append(rel)

    # ② 项目索引（与 v7 归档页同构；final_score 置 None——v8 不做评分）
    #    已有同名索引且不是 v8 记录（v7 归档页）→ 原样保留，v8 索引写进 raw 项目目录
    #    （D3「复制不删除」：v7 留存的知识库记录不得覆盖）
    index = {
        "proposal_id": topic_id,
        "title": title,
        "project_type": "general",
        "archived_at": archived_at,
        "final_score": None,
        "optimization_rounds": 0,
        "core_questions": _statement(tdir),
        "innovations": _scheme_outline(tdir),
        "archived_path": f"research_topics/archive/{topic_id}",
        "kb_project_path": f"knowledge/raw/projects/{topic_id}",
        "source": "v8-topic-archive",
    }
    index_path = kdir / "wiki" / "projects" / f"{topic_id}.json"
    if index_path.exists() and not _is_v8_record(index_path):
        index["kept_index"] = f"wiki/projects/{topic_id}.json（v7 归档记录，原样保留）"
        index_path = dest / "archive-index.json"
    index_path.parent.mkdir(parents=True, exist_ok=True)
    index_path.write_text(json.dumps(index, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    # ③ 知识库页面（门面）。目标页已存在且不是 v8 写的（v7 同步页）→ 不覆盖，如实报告
    page_path = kdir / "wiki" / "projects" / "NSFC-强场超快" / "proposals" / f"{_slug(topic_id)}.md"
    page = "written"
    if page_path.exists() and PAGE_MARK not in page_path.read_text(encoding="utf-8"):
        kb_path, page = None, "skipped_existing_v7_page"
    else:
        kb_path = save_page(topic_id, {
            "title": title, "proposal_id": topic_id, "status": "archived", "project_type": "general",
            "optimization_rounds": 0, "last_score": 0.0,
            "core_questions": f"{PAGE_MARK}\n{index['core_questions']}", "innovations": index["innovations"],
            # 门面口径：key_files 为 [{label, path}]（见 knowledge_base._render_proposal_body）
            "key_files": [{"label": rel, "path": f"knowledge/raw/projects/{topic_id}/{rel}"} for rel in copied],
        })

    # ④ 关闭推进任务
    closed: List[str] = []
    with contextlib.redirect_stdout(io.StringIO()):
        for t in _find_tasks(tm, topic_id, ("active", "backlog")):
            if t.get("status") != "active":
                tm.transition_task(t["task_id"], "active")
            if tm.transition_task(t["task_id"], "completed"):
                closed.append(t["task_id"])
    return {"ok": True, "kb_path": kb_path, "page": page, "raw_copied": copied, "index": str(index_path),
            "tasks_closed": closed}


PAGE_MARK = "<!-- v8-topic-archive -->"


def _is_v8_record(path: Path) -> bool:
    try:
        return json.loads(path.read_text(encoding="utf-8")).get("source") == "v8-topic-archive"
    except Exception:  # noqa: BLE001
        return False


def _slug(topic_id: str) -> str:
    """与 knowledge_base._slugify 同口径的项目页文件名（不可导入时退化为原 ID）。"""
    try:
        from knowledge_base import _slugify
        return _slugify(topic_id)
    except Exception:  # noqa: BLE001
        return topic_id


def main(argv: Optional[List[str]] = None) -> int:
    ap = argparse.ArgumentParser(description="课题流转后的工作台衔接（启动建任务 / 归档回流知识库）")
    ap.add_argument("--activated", default="", metavar="TOPIC_ID")
    ap.add_argument("--archived", default="", metavar="TOPIC_ID")
    ap.add_argument("--self-check", action="store_true")
    args = ap.parse_args(argv)
    if args.self_check:
        return _self_check()
    res: Dict[str, Any]
    if not (args.activated or args.archived):
        ap.print_help()
        return 2
    try:
        res = on_activated(args.activated) if args.activated else on_archived(args.archived)
    except Exception as e:  # noqa: BLE001 —— 调用方按 JSON 解析，崩溃也要给出结构化结果
        res = {"ok": False, "error": f"{type(e).__name__}: {e}"[:300]}
    print(json.dumps(res, ensure_ascii=False))
    return 0 if res.get("ok") else 1


def _self_check() -> int:
    """自检：临时目录 + 假的任务库/知识库门面，零生产副作用。"""
    import tempfile

    class FakeTM:
        def __init__(self):
            self.tasks: Dict[str, dict] = {}
            self.n = 0

        def list_tasks(self, status="all", **_):
            return [dict(t) for t in self.tasks.values()
                    if status == "all" or t["status"] == status or (status == "paused" and t["status"] == "backlog")]

        def create_task(self, title, category="general", priority="medium", description="", project="", **_):
            self.n += 1
            tid = f"TASK-{self.n}"
            self.tasks[tid] = {"task_id": tid, "title": title, "status": "backlog", "description": description}
            return tid, None

        def transition_task(self, task_id, new_status):
            self.tasks[task_id]["status"] = new_status
            return True

    class FakeState:
        def __init__(self, tdir):
            self._tdir = tdir
            self.rec = {"title": "自检课题", "stage": "archive", "related": ["general-other-20260101"],
                        "stage_history": [{"stage": "archive", "at": "2026-11-26T00:00:00Z"}]}

        def load_state(self):
            return {"topics": {"general-selfcheck-20260101": self.rec}}

        def get_topic(self, data, tid):
            return data["topics"].get(tid)

        def topic_dir(self, tid):
            return self._tdir if tid in ("general-selfcheck-20260101",) else None

    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        tdir = root / "archive" / "general-selfcheck-20260101"
        (tdir / "02_problem").mkdir(parents=True)
        (tdir / "03_scheme").mkdir()
        (tdir / "02_problem" / "problem.md").write_text(
            "## 问题一句话陈述\n\n> **能否用谐波谱读出序参量？**\n", encoding="utf-8")
        (tdir / "03_scheme" / "scheme.md").write_text("## S1 第一步\n判据：x\n\n## S2 第二步\n\n## 首月路线\n先做 S1\n", encoding="utf-8")
        (tdir / "topic-report.md").write_text("# 报告\n", encoding="utf-8")
        tm, st = FakeTM(), FakeState(tdir)
        saved = []
        a1 = on_activated("general-selfcheck-20260101", tm=tm, tstate=st)
        a2 = on_activated("general-selfcheck-20260101", tm=tm, tstate=st)
        assert a1["created"] and not a2["created"] and a1["task_id"] == a2["task_id"], "启动衔接须幂等"
        assert a1["task_id"] in tm.tasks and tm.tasks[a1["task_id"]]["status"] == "active"
        assert str(tdir / "topic-report.md") in tm.tasks[a1["task_id"]]["description"], "任务描述须含启动包路径"
        r = on_archived("general-selfcheck-20260101", tm=tm, tstate=st, knowledge_dir=root / "knowledge",
                        save_page=lambda pid, meta: saved.append((pid, meta)) or "wiki/projects/x.md")
        assert r["ok"] and len(saved) == 1 and saved[0][1]["status"] == "archived", "须经门面写一页"
        assert "能否用谐波谱读出序参量" in saved[0][1]["core_questions"], "须取到一句话陈述"
        assert (root / "knowledge" / "raw" / "projects" / "general-selfcheck-20260101" / "topic-report.md").exists()
        assert json.loads((root / "knowledge" / "wiki" / "projects" / "general-selfcheck-20260101.json").read_text(encoding="utf-8"))["source"] == "v8-topic-archive"
        assert r["tasks_closed"] == [a1["task_id"]], "归档须关闭推进任务"
        assert on_archived("general-nope-20260101", tm=tm, tstate=st, knowledge_dir=root / "knowledge",
                           save_page=lambda pid, meta: "x").get("ok") is False
        # 保护分支：v7 留存的索引与页面不得被覆盖
        kdir = root / "knowledge"
        v7_index = kdir / "wiki" / "projects" / "general-selfcheck-20260101.json"
        v7_index.write_text(json.dumps({"proposal_id": "general-selfcheck-20260101", "final_score": 0.77}), encoding="utf-8")
        v7_page = kdir / "wiki" / "projects" / "NSFC-强场超快" / "proposals" / "general-selfcheck-20260101.md"
        v7_page.parent.mkdir(parents=True, exist_ok=True)
        v7_page.write_text("# v7 同步页\n", encoding="utf-8")
        saved.clear()
        r2 = on_archived("general-selfcheck-20260101", tm=tm, tstate=st, knowledge_dir=kdir,
                         save_page=lambda pid, meta: saved.append(pid) or "x")
        assert r2["page"] == "skipped_existing_v7_page" and not saved, "已有 v7 页面不得覆盖"
        assert json.loads(v7_index.read_text(encoding="utf-8"))["final_score"] == 0.77, "已有 v7 索引不得覆盖"
        assert r2["index"].endswith("archive-index.json"), "v8 索引应另存进 raw 项目目录"
        assert v7_page.read_text(encoding="utf-8") == "# v7 同步页\n"
    print("✓ topic_handoff 自检通过")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

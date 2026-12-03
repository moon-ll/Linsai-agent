# -*- coding: utf-8 -*-
"""课题启动包管线（v8）——agent 越界写入护栏（v8.0.182）。

深研 / 修复用的 agent 是带文件工具的通用 agent。提示词约束它只写课题目录，但这只是约定：
2026-11-28 每日深研的方案 agent（writer）在做 general-bichromatic-light-20261128 的 B3 时，顺手改了
scripts/topic_pipeline/assemble.py 与 scripts/kb_methods_pack.py（想让自己引用的知识库方法页挂进素材包），
未经审查即被之后的全部管线进程加载。这里在每次 agent 运行前后各拍一张快照（受保护路径的 git 状态），
运行期间新出现的改动一律视为越界：先留底到 research_topics/_audit/overflow-writes/<时间戳>/，再回滚。

受保护的是代码、技能、文档、配置与 v7 遗留域——这些路径上没有别的合法写入方。知识库不在此列：
KB 的 cron 与深研可能同时写，按时间分不清是谁写的（遗留域另有 R3.6 的内容级指纹比对）。

开发会话要在这期间改生产代码：先建「保留文件」research_topics/_audit/dev-hold，护栏只留底不回滚；
改完提交后删掉它。已提交的改动不在工作区差异里，本来就不会被动。

用法示例：
    from topic_pipeline.write_guard import write_guard
    with write_guard("writer", "深研 scheme"):
        run_agent()
"""
from __future__ import annotations

import contextlib
import os
import shutil
import subprocess
from pathlib import Path
from typing import Any, Dict, Iterator, Optional


from common import now_utc, save_json

from . import constants as _C

#: 受保护的路径（相对项目根）。没有别的合法写入方，所以「运行期间新出现的改动」= agent 越界
PROTECTED = ("scripts", ".hermes", "docs", "skills", "persona", "references",
             "memory/config", "research_proposals", "tmp",
             "AGENTS.md", "CHANGELOG.md", "VERSION", "README.md")
HOLD_NAME = "dev-hold"


def _snapshot(repo: Path) -> Optional[Dict[str, str]]:
    """受保护路径的 git 状态 {路径: 状态码}。不是 git 仓库 / git 不可用返回 None（护栏不生效）。"""
    try:
        # GIT_OPTIONAL_LOCKS=0：只读查询不抢索引锁，免得与别的进程的快照提交互相干扰
        out = subprocess.run(["git", "-C", str(repo), "status", "--porcelain", "-z", "--untracked-files=all",
                              "--no-renames", "--", *PROTECTED],
                             capture_output=True, timeout=30,
                             env={**os.environ, "GIT_OPTIONAL_LOCKS": "0"})
    except (OSError, subprocess.SubprocessError):
        return None
    if out.returncode != 0:
        return None
    status: Dict[str, str] = {}
    for item in out.stdout.decode("utf-8", errors="replace").split("\0"):
        if len(item) > 3:
            status[item[3:]] = item[:2]
    return status


def _restore_from_head(repo: Path, rel: str) -> bool:
    """把已跟踪文件写回 HEAD 的内容（逐文件内容级回滚，不用 git 的还原命令）。"""
    try:
        blob = subprocess.run(["git", "-C", str(repo), "show", f"HEAD:{rel}"], capture_output=True, timeout=30)
    except (OSError, subprocess.SubprocessError):
        return False
    if blob.returncode != 0:
        return False
    dst = repo / rel
    dst.parent.mkdir(parents=True, exist_ok=True)
    tmp = dst.with_name(dst.name + ".write-guard.tmp")
    tmp.write_bytes(blob.stdout)
    os.replace(tmp, dst)
    return True


def _rollback(repo: Path, changes: Dict[str, str], profile: str, note: str) -> Dict[str, Any]:
    # 时间戳只取一次：目录名与 manifest 的 at 必须一致（此前各取一次，跨秒时对不上——
    # 2026-12-03 机器负载高时回归用例偶发读不到留底文件）
    at = now_utc() or ""
    stamp = at.replace("-", "").replace(":", "")
    dest = _C.TOPICS_ROOT / "_audit" / "overflow-writes" / stamp
    hold = (_C.TOPICS_ROOT / "_audit" / HOLD_NAME).exists()
    files = []
    for rel, code in sorted(changes.items()):
        src = repo / rel
        item: Dict[str, Any] = {"path": rel, "status": code}
        try:
            if src.is_file():
                (dest / rel).parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(src, dest / rel)
                item["backup"] = str((dest / rel).relative_to(_C.TOPICS_ROOT.parent))
            if hold:
                item["action"] = "留底（dev-hold 生效，未回滚）"
            elif code == "??":                      # 新建的未跟踪文件：留底后移走
                if src.is_file():
                    src.unlink()
                elif src.is_dir():
                    shutil.rmtree(src, ignore_errors=True)
                item["action"] = "已移走"
            else:                                   # 已跟踪文件被改 / 被删：写回 HEAD 的内容
                item["action"] = "已按 HEAD 还原" if _restore_from_head(repo, rel) else "还原失败（git show 未成功）"
        except OSError as e:
            item["action"] = f"处理失败: {e}"
        files.append(item)
    manifest = {"at": at, "profile": profile, "note": note, "dev_hold": hold, "files": files}
    try:
        dest.mkdir(parents=True, exist_ok=True)
        save_json(dest / "manifest.json", manifest)
    except OSError:
        pass
    print(f"⚠ agent（{profile}{'，' + note if note else ''}）越界改写了 {len(files)} 个受保护文件，"
          f"已{'留底（dev-hold 生效，未回滚）' if hold else '留底并回滚'}：{dest}")
    return manifest


@contextlib.contextmanager
def write_guard(profile: str, note: str = "") -> Iterator[None]:
    """包住一次 agent 运行：前后比对受保护路径的 git 状态，新出现的改动留底后回滚。

    护栏自身出任何错都不影响主流程。
    """
    repo = Path(_C.PROJECT_ROOT)
    before = _snapshot(repo)
    try:
        yield
    finally:
        if before is None:
            return
        try:
            after = _snapshot(repo)
            if after is None:
                return
            new = {p: c for p, c in after.items() if before.get(p) != c}
            if new:
                _rollback(repo, new, profile, note)
        except Exception:  # noqa: BLE001
            pass


def _self_check() -> None:
    """自检：快照解析与「只看新出现的改动」的判定（不打 git、不写文件）。"""
    assert HOLD_NAME == "dev-hold"
    before = {"scripts/a.py": "M", "AGENTS.md": " M"}
    after = {"scripts/a.py": "M", "AGENTS.md": " M", "scripts/new.py": "??", "docs/x.md": " M"}
    assert {p: c for p, c in after.items() if before.get(p) != c} == {"scripts/new.py": "??", "docs/x.md": " M"}
    assert "knowledge" not in PROTECTED and "research_topics" not in PROTECTED
    assert Path(_C.PROJECT_ROOT).exists()
    print("✓ topic_pipeline.write_guard 自检通过")


if __name__ == "__main__":
    _self_check()

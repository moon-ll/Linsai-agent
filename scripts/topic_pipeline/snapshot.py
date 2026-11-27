# -*- coding: utf-8 -*-
"""课题启动包管线（v8）——生产数据快照提交（v8.0.163）。

背景：research_topics/ 是运行中的生产数据——cron worker、周末输入链直接写入，
Web 服务随时读取。2026-11-23 的事故：09:30 每日 worker 的产出（_topics.json 的
ati 条目 + 整个 kickoff 包）直到 17:53 才被提交；其间 15:19 一个开发会话用 git
把已跟踪文件还原到 HEAD，未提交的状态记录随之丢失（ati 被打回注册态），次日
09:30 worker 在错误现场上把只有一张旧课题卡的目录搬进了 ready/。
教训：生产数据不能悬在未提交状态等人来提交——无人值守的写入方写完即提交。

本模块只做一件事：把指定课题相关的生产数据路径提交为一个 commit。

安全边界（回归用例见 scripts/tests/test_topic_snapshot.py）：
- 路径限定：只提交状态文件与指定课题的目录，其它改动（含别的会话已暂存的
  内容）原样保留；
- 只用 rev-parse / ls-files / diff / add / commit，不 push、不 reset、不 stash、
  不 checkout、不 restore；
- 非生产数据域（测试的临时目录、不在 git 工作区内）一律跳过；
- 任何失败（锁冲突、无 git、无变更）只返回结果，不抛异常、不影响调用方的产出；
  add 成功而 commit 失败时这些路径保持已暂存，内容与工作区一致，无损。

用法示例：
    from topic_pipeline import snapshot
    res = snapshot.commit_topics(["general-xxx-20261125"], "topics: 每日深研自动提交")
"""
from __future__ import annotations

import os
import re
import subprocess
import time
from typing import Any, Dict, List, Optional, Sequence, Tuple

from . import constants as _C
from . import state as _state

#: 本模块允许执行的 git 子命令（回归用例校验，防止日后混入 push/reset/stash 等）
ALLOWED_SUBCOMMANDS = ("rev-parse", "ls-files", "diff", "add", "commit")

_STATE_FILE = "_topics.json"
_TIMEOUT_S = 120
_MAX_ATTEMPTS = 3          # 索引锁与别的会话冲突时的尝试次数
_RETRY_DELAY_S = 2.0
_TOPIC_ID_RE = re.compile(r"^[A-Za-z0-9_][A-Za-z0-9_.-]*$")


def _run(repo, *args: str) -> subprocess.CompletedProcess:
    """在仓库根执行 git（不继承 GIT_DIR / GIT_INDEX_FILE 等外层环境变量）。"""
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    env["GIT_OPTIONAL_LOCKS"] = "0"  # 只读命令不抢索引锁，避免与别的会话互相阻塞
    return subprocess.run(["git", *args], cwd=str(repo), capture_output=True,
                          text=True, timeout=_TIMEOUT_S, env=env)


def _split_z(text: str) -> List[str]:
    return [p for p in text.split("\0") if p]


def _lock_conflict(proc: subprocess.CompletedProcess) -> bool:
    return "index.lock" in (proc.stderr or "") + (proc.stdout or "")


def _locate(topics_root: Optional[str]) -> Tuple[str, str]:
    """定位数据域所在的仓库：返回 (仓库根, 数据域相对仓库的路径)。

    不满足下列任一条件抛 ValueError（调用方按「无需提交」跳过）：
    不在 git 工作区内；状态文件 _topics.json 未被 git 跟踪——后者是「这是 git
    管理的生产数据域」的凭据，仓库内的临时测试目录因此不会触发真实提交。
    """
    root = os.path.realpath(str(topics_root or _C.TOPICS_ROOT))
    probe = _run(root, "rev-parse", "--show-toplevel")
    if probe.returncode != 0:
        raise ValueError("数据域不在 git 工作区内")
    repo = os.path.realpath(probe.stdout.strip())
    if os.path.commonpath([repo, root]) != repo or root == repo:
        raise ValueError("数据域不在该 git 工作区内")
    base = os.path.relpath(root, repo).replace(os.sep, "/")
    if not _split_z(_run(repo, "ls-files", "-z", "--", f"{base}/{_STATE_FILE}").stdout):
        raise ValueError("数据域状态文件未被 git 跟踪")
    return repo, base


def commit_topics(topic_ids: List[str], subject: str, *,
                  topics_root: Optional[str] = None,
                  dry_run: bool = False,
                  extra_paths: Optional[Sequence[str]] = None) -> Dict[str, Any]:
    """把指定课题相关的生产数据（状态文件 + 课题目录）提交为一个 commit。

    Args:
        topic_ids: 课题 ID 列表；各阶段目录下该课题的目录（现存的，或已不存在
            但 git 仍跟踪的——阶段搬迁留下的删除也要一并提交）
        subject: 提交说明
        topics_root: 数据域根目录，默认生产域 research_topics/（测试可注入临时仓库）
        dry_run: 只列出会提交的文件，不暂存不提交
        extra_paths: 随本次快照一并提交的其它文件（v8.0.167：如每日问题发现的审计记录）。
            绝对路径须在仓库内；只收「已跟踪，或未跟踪且未被忽略」的路径，其余忽略

    Returns:
        {ok, subject, topic_ids, paths, files, commit?, skipped?, error?, dry_run?}
        ok=False 且有 error 表示提交失败（调用方的产出不受影响）；有 skipped 表示无需提交。
    """
    res: Dict[str, Any] = {"ok": False, "subject": subject, "topic_ids": list(topic_ids), "paths": []}
    try:
        bad = [t for t in topic_ids if not _TOPIC_ID_RE.match(t)]
        if bad:
            res["error"] = f"非法课题 ID: {bad}"
            return res
        try:
            repo, base = _locate(topics_root)
        except ValueError as e:  # 不在 git 工作区内（测试临时目录等）→ 无需提交
            res.update(ok=True, skipped=str(e))
            return res

        paths = [f"{base}/{_STATE_FILE}"]
        for tid in topic_ids:
            for stage in _state.STAGES:
                rel = f"{base}/{stage}/{tid}"
                # 已跟踪（含已搬走、只剩删除的旧目录）→ 纳入
                if _split_z(_run(repo, "ls-files", "-z", "--", rel).stdout):
                    paths.append(rel)
                # 未跟踪的新目录 → 须确有未忽略的文件，否则 git 因路径无匹配而拒绝提交
                elif os.path.isdir(os.path.join(repo, rel)) and _split_z(_run(
                        repo, "ls-files", "-z", "--others", "--exclude-standard", "--", rel).stdout):
                    paths.append(rel)
        # v8.0.167：附加路径——与课题目录同一口径（已跟踪，或未跟踪且未被忽略的才收）
        for raw in extra_paths or []:
            if os.path.isabs(raw):
                real = os.path.realpath(raw)
                if os.path.commonpath([real, repo]) != repo:
                    res["error"] = f"附加路径不在仓库内: {raw}"
                    return res
                rel = os.path.relpath(real, repo).replace(os.sep, "/")
            else:
                rel = str(raw).replace(os.sep, "/")
                rel = rel[2:] if rel.startswith("./") else rel
            if rel in paths:
                continue
            if _split_z(_run(repo, "ls-files", "-z", "--", rel).stdout) or _split_z(_run(
                    repo, "ls-files", "-z", "--others", "--exclude-standard", "--", rel).stdout):
                paths.append(rel)
        res["paths"] = paths

        # 变更 = 已跟踪文件相对 HEAD 的差异 + 未跟踪文件（--no-renames：改名拆成
        # 新旧两条路径，阶段搬迁留下的删除才会出现在清单里）
        changed = _split_z(_run(repo, "diff", "--name-only", "-z", "--no-renames", "HEAD",
                                "--", *paths).stdout)
        changed += _split_z(_run(repo, "ls-files", "-z", "--others", "--exclude-standard",
                                 "--", *paths).stdout)
        res["files"] = sorted(set(changed))
        if not res["files"]:
            res.update(ok=True, skipped="无变更")
            return res
        if dry_run:
            res.update(ok=True, dry_run=True)
            return res

        # 暂存 + 提交。commit 带路径 = --only 语义：只取这些路径的工作区内容，
        # 别的会话已暂存的其它路径保持暂存、不入本提交。索引锁冲突则重试。
        for attempt in range(_MAX_ATTEMPTS):
            add = _run(repo, "add", "-A", "--", *paths)
            if add.returncode != 0:
                if _lock_conflict(add) and attempt < _MAX_ATTEMPTS - 1:
                    time.sleep(_RETRY_DELAY_S)
                    continue
                res["error"] = "git add 失败: " + (add.stderr or add.stdout).strip()[:300]
                return res
            commit = _run(repo, "commit", "-q", "-m", subject, "--", *paths)
            if commit.returncode == 0:
                res.update(ok=True, commit=_run(repo, "rev-parse", "--short", "HEAD").stdout.strip())
                return res
            if _lock_conflict(commit) and attempt < _MAX_ATTEMPTS - 1:
                time.sleep(_RETRY_DELAY_S)
                continue
            res["error"] = "git commit 失败: " + (commit.stderr or commit.stdout).strip()[:300]
            return res
    except (subprocess.TimeoutExpired, OSError, ValueError) as e:  # noqa: BLE001
        res["error"] = f"{type(e).__name__}: {e}"[:300]
    return res

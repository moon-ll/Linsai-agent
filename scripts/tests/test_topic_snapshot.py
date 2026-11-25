# -*- coding: utf-8 -*-
"""生产数据快照提交（topic_pipeline.snapshot，v8.0.163）回归测试。

动机：2026-11-23 每日 worker 的产出数小时未提交，被一次 git 回退吞掉。v8.0.163 起
无人值守写入方写完即提交。本文件在**临时 git 仓库**里验证提交行为与安全边界：
  只提交指定课题路径（别的会话已暂存/已修改/未跟踪的内容原样保留）/
  阶段搬迁留下的删除一并提交 / 无变更即跳过 / dry-run 不落盘 /
  不在 git 工作区内即跳过 / 非法课题 ID 拒绝 / 索引锁冲突重试后只报错不抛异常 /
  不继承外层 GIT_* 环境变量 / 只用白名单内的 git 子命令。

零 LLM / 零 hermes / 零真实仓库触碰（全部在 tempfile 临时目录内 git init）。
"""
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

SCRIPTS = Path(__file__).resolve().parent.parent
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

from topic_pipeline import snapshot  # noqa: E402

_TID = "t-alpha-20260101"
_OTHER = "t-other-20260101"
_BANNED = ("push", "reset", "stash", "clean", "checkout", "restore", "rebase", "merge")


def _git(cwd, *args):
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    return subprocess.run(["git", *args], cwd=str(cwd), capture_output=True, text=True, env=env)


def _init_repo(work: Path) -> Path:
    """在 work 下建一个与生产同构的仓库：<work>/research_topics/ 为数据域。"""
    rt = work / "research_topics"
    (rt / "questions" / _TID).mkdir(parents=True)
    (rt / "ready" / _OTHER).mkdir(parents=True)
    (work / "notes").mkdir()
    (rt / "_topics.json").write_text('{"topics": {"%s": {"stage": "questions"}}}' % _TID, encoding="utf-8")
    (rt / "questions" / _TID / "topic-card.md").write_text("# 卡\n", encoding="utf-8")
    (rt / "ready" / _OTHER / "topic-report.md").write_text("# 报告\n", encoding="utf-8")
    (work / "notes" / "n.md").write_text("n\n", encoding="utf-8")
    hooks = work / "no-hooks"
    hooks.mkdir()
    _git(work, "init", "-q")
    for k, v in (("user.email", "t@example.com"), ("user.name", "t"),
                 ("commit.gpgsign", "false"), ("core.hooksPath", str(hooks))):
        _git(work, "config", k, v)
    _git(work, "add", "-A")
    _git(work, "commit", "-q", "-m", "init")
    return rt


@unittest.skipUnless(shutil.which("git"), "需要 git")
class SnapshotCommitTest(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.work = Path(self._tmp.name).resolve()
        self.rt = _init_repo(self.work)
        self.base = _git(self.work, "rev-parse", "HEAD").stdout.strip()
        self.addCleanup(self._tmp.cleanup)

    def _commit(self, tids=(_TID,), **kw):
        return snapshot.commit_topics(list(tids), "topics: 测试提交", topics_root=str(self.rt), **kw)

    def _worker_output(self):
        """模拟每日 worker 的产出：状态改写 + 课题从 questions/ 搬到 kickoff/ 并写入产物。"""
        pkg = self.rt / "kickoff" / _TID / "01_background"
        pkg.mkdir(parents=True)
        (self.rt / "questions" / _TID / "topic-card.md").rename(self.rt / "kickoff" / _TID / "topic-card.md")
        (pkg / "literature-map.md").write_text("# 文献地图\n", encoding="utf-8")
        (self.rt / "_topics.json").write_text('{"topics": {"%s": {"stage": "kickoff"}}}' % _TID, encoding="utf-8")

    def _unrelated_changes(self):
        """别的会话的状态：已修改 / 已暂存 / 未跟踪 / 另一个课题的未提交改动。"""
        (self.work / "notes" / "n.md").write_text("n\nchanged\n", encoding="utf-8")
        (self.work / "notes" / "staged.txt").write_text("s\n", encoding="utf-8")
        (self.work / "notes" / "untracked.txt").write_text("u\n", encoding="utf-8")
        _git(self.work, "add", "notes/staged.txt")
        (self.rt / "ready" / _OTHER / "topic-report.md").write_text("# 报告\n别的会话改到一半\n", encoding="utf-8")

    def _status(self):
        return _git(self.work, "status", "--porcelain").stdout.splitlines()

    def test_commits_only_topic_paths_and_keeps_other_sessions_intact(self):
        self._worker_output()
        self._unrelated_changes()
        res = self._commit()
        self.assertTrue(res["ok"] and res.get("commit"), res)
        self.assertEqual(_git(self.work, "rev-list", "--count", self.base + "..HEAD").stdout.strip(), "1")
        committed = set(_git(self.work, "diff", "--no-renames", "--name-only", self.base, "HEAD").stdout.split())
        self.assertEqual(committed, {
            "research_topics/_topics.json",
            "research_topics/questions/%s/topic-card.md" % _TID,          # 搬迁留下的删除
            "research_topics/kickoff/%s/01_background/literature-map.md" % _TID,
            "research_topics/kickoff/%s/topic-card.md" % _TID,
        })
        # 别的会话的已修改 / 已暂存 / 未跟踪 / 另一个课题，全部原样保留
        self.assertEqual(sorted(self._status()), sorted([
            " M notes/n.md",
            "A  notes/staged.txt",
            "?? notes/untracked.txt",
            " M research_topics/ready/%s/topic-report.md" % _OTHER,
        ]))
        self.assertEqual(_git(self.work, "log", "-1", "--format=%s").stdout.strip(), "topics: 测试提交")

    def test_commit_takes_worktree_content_not_stale_staged_content(self):
        # 别的会话早先暂存了状态文件的旧版本；提交须取工作区当前内容
        staged = self.rt / "_topics.json"
        old = staged.read_text(encoding="utf-8")
        staged.write_text('{"topics": {"%s": {"stage": "kickoff", "v": 1}}}' % _TID, encoding="utf-8")
        _git(self.work, "add", "research_topics/_topics.json")
        staged.write_text('{"topics": {"%s": {"stage": "kickoff", "v": 2}}}' % _TID, encoding="utf-8")
        res = self._commit()
        self.assertTrue(res["ok"], res)
        self.assertIn('"v": 2', _git(self.work, "show", "HEAD:research_topics/_topics.json").stdout)
        self.assertEqual(staged.read_text(encoding="utf-8").count('"v": 2'), 1)
        self.assertNotEqual(staged.read_text(encoding="utf-8"), old)

    def test_deletion_of_vanished_tracked_dir_is_committed(self):
        shutil.rmtree(self.rt / "questions" / _TID)       # 已跟踪目录整个消失
        res = self._commit()
        self.assertTrue(res["ok"] and res.get("commit"), res)
        self.assertEqual(_git(self.work, "show", "--name-status", "--format=", "HEAD").stdout.splitlines()[0][:2].strip(), "D")
        self.assertEqual(_git(self.work, "status", "--porcelain", "--", "research_topics").stdout, "")

    def test_skips_when_nothing_changed(self):
        res = self._commit()
        self.assertTrue(res["ok"] and res.get("skipped") == "无变更", res)
        self.assertEqual(_git(self.work, "rev-parse", "HEAD").stdout.strip(), self.base)

    def test_dry_run_lists_files_without_staging_or_committing(self):
        self._worker_output()
        res = self._commit(dry_run=True)
        self.assertTrue(res["ok"] and res.get("dry_run") and res["files"], res)
        self.assertIn("research_topics/_topics.json", res["files"])
        self.assertEqual(_git(self.work, "rev-parse", "HEAD").stdout.strip(), self.base)
        self.assertEqual(_git(self.work, "diff", "--cached", "--name-only").stdout, "")

    def test_skips_outside_git_worktree(self):
        with tempfile.TemporaryDirectory() as bare:
            root = Path(bare) / "research_topics"
            root.mkdir()
            res = snapshot.commit_topics([_TID], "topics: x", topics_root=str(root))
            self.assertTrue(res["ok"] and "不在 git" in res.get("skipped", ""), res)

    def test_skips_when_state_file_is_not_tracked(self):
        # 仓库内的临时数据域（状态文件从未入库）不得触发提交
        scratch = self.work / "scratch" / "research_topics"
        (scratch / "questions" / _TID).mkdir(parents=True)
        (scratch / "_topics.json").write_text('{"topics": {}}', encoding="utf-8")
        res = snapshot.commit_topics([_TID], "topics: x", topics_root=str(scratch))
        self.assertTrue(res["ok"] and "未被 git 跟踪" in res.get("skipped", ""), res)
        self.assertEqual(_git(self.work, "rev-parse", "HEAD").stdout.strip(), self.base)
        self.assertEqual(_git(self.work, "diff", "--cached", "--name-only").stdout, "")

    def test_empty_topic_dir_does_not_break_commit(self):
        # 课题目录存在但空无一物（或只有被忽略的文件）：路径不传给 git，状态文件照常提交
        (self.rt / "kickoff" / _TID).mkdir(parents=True)
        (self.rt / "questions" / _TID / "debug.log").write_text("ignored\n", encoding="utf-8")
        (self.work / ".git" / "info" / "exclude").write_text("*.log\n", encoding="utf-8")
        (self.rt / "_topics.json").write_text('{"topics": {"%s": {"stage": "kickoff"}}}' % _TID, encoding="utf-8")
        res = self._commit()
        self.assertTrue(res["ok"] and res.get("commit"), res)
        self.assertEqual(res["paths"], ["research_topics/_topics.json", "research_topics/questions/%s" % _TID])
        self.assertEqual(_git(self.work, "show", "--name-only", "--format=", "HEAD").stdout.split(),
                         ["research_topics/_topics.json"])

    def test_rejects_unsafe_topic_ids(self):
        for bad in ("../notes", "a b", ":(glob)*", "", ".git", "x/y"):
            res = self._commit((bad,))
            self.assertFalse(res["ok"], bad)
            self.assertIn("非法课题 ID", res["error"])
        self.assertEqual(_git(self.work, "rev-parse", "HEAD").stdout.strip(), self.base)

    def test_lock_conflict_reports_error_then_recovers(self):
        self._worker_output()
        lock = self.work / ".git" / "index.lock"
        lock.write_text("", encoding="utf-8")
        try:
            with mock.patch.object(snapshot, "_RETRY_DELAY_S", 0):
                res = self._commit()
        finally:
            lock.unlink()
        self.assertFalse(res["ok"])
        self.assertIn("index.lock", res["error"])
        self.assertEqual(_git(self.work, "rev-parse", "HEAD").stdout.strip(), self.base)
        self.assertTrue(self._commit()["ok"])                # 锁释放后可正常提交

    def test_ignores_outer_git_env(self):
        self._worker_output()
        outer = {"GIT_DIR": "/nonexistent/.git", "GIT_INDEX_FILE": "/nonexistent/index",
                 "GIT_WORK_TREE": "/nonexistent"}
        with mock.patch.dict(os.environ, outer):
            res = self._commit()
        self.assertTrue(res["ok"] and res.get("commit"), res)

    def test_only_whitelisted_git_subcommands(self):
        self._worker_output()
        seen, real = [], subprocess.run

        def spy(argv, *a, **k):
            seen.append(list(argv))
            return real(argv, *a, **k)

        with mock.patch.object(snapshot.subprocess, "run", spy):
            self.assertTrue(self._commit()["ok"])
        self.assertGreaterEqual(len(seen), 5)
        for argv in seen:
            self.assertEqual(argv[0], "git")
            self.assertIn(argv[1], snapshot.ALLOWED_SUBCOMMANDS)
        flat = " ".join(" ".join(argv) for argv in seen)
        for word in _BANNED:
            self.assertNotRegex(flat, r"\b%s\b" % word)

    def test_source_has_no_destructive_git_args(self):
        src = (SCRIPTS / "topic_pipeline" / "snapshot.py").read_text(encoding="utf-8")
        self.assertIsNone(re.search(r"""["'](push|reset|stash|clean|checkout|restore|rebase|merge)["']""", src))


if __name__ == "__main__":
    unittest.main()

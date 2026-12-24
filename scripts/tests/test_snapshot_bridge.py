# -*- coding: utf-8 -*-
"""snapshot_bridge 决策逻辑回归测试（v8.0.44）。

覆盖动机：main 历史被 4.2GB 遗留 PDF 阻断期间，异地恢复点由 snapshot
分支承担；refresh 决策错了会造成假新鲜（恢复点实际过期）或重复推送。
纯逻辑单测（不碰网络、不碰真实仓库对象）：
  远程缺失/不可解析 → 刷新；树一致 → 跳过；树漂移 → 刷新。
v9.0.44 起另有一组：GitHub 公开镜像闸装上之后 refresh 只报不动（临时仓库）。

零 LLM / 零 hermes / 零网络。
"""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

SCRIPTS = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SCRIPTS))

import snapshot_bridge  # noqa: E402
from snapshot_bridge import resolve_remote_tree, should_refresh  # noqa: E402


class TestShouldRefresh(unittest.TestCase):
    def test_missing_remote_refreshes(self):
        self.assertTrue(should_refresh("tree-a", None))

    def test_same_tree_skips(self):
        self.assertFalse(should_refresh("tree-a", "tree-a"))

    def test_drifted_tree_refreshes(self):
        self.assertTrue(should_refresh("tree-b", "tree-a"))


class TestResolveRemoteTree(unittest.TestCase):
    """离线可验的坏输入路径：垃圾 SHA 解析失败 → None（保守判刷新）。"""

    def test_garbage_commit_returns_none(self):
        self.assertIsNone(resolve_remote_tree("not-a-commit"))

    def test_none_commit_returns_none(self):
        self.assertIsNone(resolve_remote_tree(None))


class TestMirrorGuard(unittest.TestCase):
    """v9.0.44（用户裁决「课题启动包不进 github 仓库」）：这里推的是全树快照，
    GitHub 公开镜像闸装上之后必须只报不动——否则一次手动运行就把课题启动包又带上去。"""

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory(prefix="lc-sb-guard-")
        self.addCleanup(self._tmp.cleanup)
        self.repo = Path(self._tmp.name)
        self._git("init", "-q", "-b", "main")
        self._git("config", "user.name", "测试")
        self._git("config", "user.email", "t@example.invalid")
        (self.repo / "README.md").write_text("x\n", encoding="utf-8")
        self._git("add", "-A")
        self._git("commit", "-q", "-m", "首提交")
        patcher = mock.patch.object(snapshot_bridge, "PROJECT_ROOT", self.repo)
        patcher.start()
        self.addCleanup(patcher.stop)

    def _git(self, *args):
        r = subprocess.run(["git", "-C", str(self.repo), *args], capture_output=True, text=True)
        if r.returncode != 0:
            raise AssertionError(f"git {' '.join(args)} 失败: {r.stderr[-200:]}")
        return r.stdout.strip()

    def test_unguarded_repo_keeps_the_old_behavior(self):
        self.assertFalse(snapshot_bridge.mirror_guard_installed())

    def test_guarded_repo_refuses_to_push_full_tree_snapshots(self):
        self._git("config", "remote.origin.pushurl", "no-direct-push::run scripts/github_mirror.py")
        self.assertTrue(snapshot_bridge.mirror_guard_installed())
        before = self._git("rev-parse", "--all")
        for dry_run in (True, False):
            res = snapshot_bridge.refresh(dry_run=dry_run)
            self.assertTrue(res["guarded"])
            self.assertEqual(len(res["actions"]), 1)
            self.assertIn("github_mirror.py --sync", res["actions"][0])
            self.assertNotIn("snapshot_commit", res, "不生成快照提交")
        self.assertEqual(self._git("rev-parse", "--all"), before, "什么都没动")


if __name__ == "__main__":
    unittest.main()

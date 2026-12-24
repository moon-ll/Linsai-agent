# -*- coding: utf-8 -*-
"""GitHub 公开镜像回归（v9.0.44）：课题启动包不进 GitHub。

背景（用户裁决 2026-12-25）：GitHub 上的仓库是公开的，research_topics/（课题启动包）与 research_proposals/
（v7 旧项目书）是用户尚未发表的研究思路。本地 git 必须继续跟踪它们（每日 worker 写完即提交），但推到 GitHub
的树里不能有——github_mirror 在同一个库里维护第二条提交线，推送只从它出发。
公开范围是**白名单**（点名排除拦不住散落在 tmp/、knowledge/raw/projects/、memory/ 等处的课题副本）。
这里验证：公开线整条历史只有白名单内的路径；作者 / 时间 / 说明原样保留；只动过非公开路径的提交被跳过；
泄漏必被拦（不推送、远端不动）——包括「建线时规则没生效」「白名单目录里出现启动包特征文件」「超大文件」；
增量同步是快进且幂等，白名单改过必须重建；
防直推闸拦得住直推、不拦镜像（镜像推送成功即自动装闸）；干跑什么都不碰（含闸）；远端 snapshot-* 分支会被删；
进度基点不在 main 历史上时要求重建。

自包含：临时仓库 + 临时裸仓库充当 GitHub，零网络、零 LLM。运行：
    python3 -m unittest scripts.tests.test_github_mirror
"""
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

SCRIPTS = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SCRIPTS))

import github_mirror as gm  # noqa: E402


def _git(repo, *args, check=True):
    r = subprocess.run(["git", "-C", str(repo), *args], capture_output=True,
                       env={k: v for k, v in os.environ.items() if not k.startswith("GIT_")})
    if check and r.returncode != 0:
        raise AssertionError(f"git {' '.join(args)} 失败: {r.stderr.decode('utf-8', 'replace')[-200:]}")
    return r


def _out(repo, *args):
    return _git(repo, *args).stdout.decode("utf-8", "replace").strip()


class _Base(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory(prefix="lc-mirror-test-")
        self.addCleanup(self._tmp.cleanup)
        self.root = Path(self._tmp.name)
        self.repo = self.root / "repo"
        self.repo.mkdir()
        _git(self.repo, "init", "-q", "-b", "main")
        _git(self.repo, "config", "user.name", "测试")
        _git(self.repo, "config", "user.email", "t@example.invalid")
        _git(self.root, "init", "-q", "--bare", str(self.root / "github.git"))
        _git(self.repo, "remote", "add", "origin", str(self.root / "github.git"))

    def _write(self, rel, text="x\n"):
        p = self.repo / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8")

    def _commit(self, message):
        _git(self.repo, "add", "-A")
        _git(self.repo, "commit", "-q", "-m", message)
        return _out(self.repo, "rev-parse", "HEAD")

    def _seed(self):
        """三个提交：首提交（带排除路径）→ 动 README → 只动课题启动包。"""
        self._write("README.md")
        self._write("research_topics/t/topic-card.md")
        self._write("research_proposals/p/项目书.md")
        self._write("knowledge/raw/pdfs/x.pdf")
        self._write("knowledge/wiki/note.md")
        self._commit("首提交")
        self._write("README.md", "改\n")
        self.c_readme = self._commit("动 README")
        self._write("research_topics/t/topic-card.md", "只动课题启动包\n")
        self.c_topics_only = self._commit("只动课题启动包")

    def _remote_files(self):
        return sorted(x for x in _git(self.root / "github.git", "ls-tree", "-r", "-z", "--name-only", "main").stdout
                      .decode("utf-8").split("\0") if x)

    def _remote_touched_paths(self):
        """远端整条历史碰过的全部路径。"""
        return sorted(set(_out(self.root / "github.git", "log", "--format=", "--name-only", "main").splitlines()) - {""})


class TestPublicLine(_Base):
    def test_only_allowlisted_paths_are_in_the_public_history(self):
        self._seed()
        res = gm.mirror(self.repo, rebuild=True, force_push=True)
        self.assertEqual((res["created"], res["skipped"]), (2, 1), "只动过排除路径的提交被跳过")
        self.assertEqual(res["files"], 2, "公开线的树只剩 README 与知识库笔记")
        self.assertEqual(self._remote_files(), ["README.md", "knowledge/wiki/note.md"])
        self.assertEqual(self._remote_touched_paths(), ["README.md", "knowledge/wiki/note.md"],
                         "整条历史都没碰过课题启动包 / 旧项目书 / PDF")
        self.assertEqual(len(_out(self.root / "github.git", "rev-list", "main").split()), 2)

    def test_copies_of_packages_outside_the_usual_dirs_do_not_go_public(self):
        """v9.0.44 生产体检抓到的：点名排除三处之后，公开线里仍有课题的副本与派生物（迁移审计留下的整批拷贝、
        归档课题回流知识库的原始层、每个课题一页的项目页、管线状态备份、周报页、更早一代的项目书）。
        所以是白名单——没点名说可以公开的都不进，不管它出现在哪个目录、叫什么名字。"""
        self._seed()
        private = {
            "tmp/v8-migration-pass1-audit/kickoff/t/02_problem/problem.md": "迁移审计拷贝",
            "tmp/v8-migration-pass1-audit/archive/old/topic-card.md": "迁移审计拷贝",
            "knowledge/raw/projects/t/topic-card.md": "归档回流",
            "knowledge/wiki/projects/NSFC-x/proposals/t.md": "项目页",
            "knowledge/wiki/projects/NSFC-x/decisions/d.md": "决策记录",
            "memory/weekend-pipeline.json.bak-x": '{"topics": []}',
            "memory/config/workbench.json": "{}",
            "outputs/weekly-review.html": "<html>周报</html>",
            "proposals/t/04_proposal/main.md": "更早一代的项目书",
            "logs/healthchecks/x.txt": "日志",
            "knowledge/categories.json": "{}",
            "knowledge/raw/projects/t/p.pdf": "x",
            "knowledge/raw/papers/2026-1234.5678.md": "arXiv 全文的转写（第三方）",
            "notes/papers/x.md": "x",
            "root-report-20260815.md": "x",
        }
        public = {
            "scripts/a.py": "x", "web/index.html": "x", "docs/d.md": "x", "skills/s/SKILL.md": "x",
            ".hermes/skills/x/SKILL.md": "x", "persona/p.md": "x", "references/nsfc-templates/a.md": "x",
            "knowledge/wiki/papers/p.md": "x", "knowledge/wiki/methods/m.md": "x",
            "knowledge/wiki/method-topics/x.md": "x",
            "VERSION": "9.0.44", ".gitignore": "x",
        }
        for rel, text in {**private, **public}.items():
            self._write(rel, text)
        _git(self.repo, "add", "-f", ".hermes/skills/x/SKILL.md")     # 有的机器全局忽略 .hermes/，这里显式入库
        self._commit("副本与可公开内容混在一个提交里")
        gm.mirror(self.repo, rebuild=True, force_push=True)
        expect = sorted(["README.md", "knowledge/wiki/note.md", *public])
        self.assertEqual(self._remote_files(), expect)
        self.assertEqual(self._remote_touched_paths(), expect, "整条历史")

    def test_package_files_inside_an_allowlisted_dir_do_not_go_public(self):
        """有人把课题文件拷进 docs/ 之类的地方：目录在白名单里，启动包特征文件名照样不进——同目录的普通文档照常公开。"""
        self._seed()
        self._write("docs/backup/t/topic-report.md", "课题报告")
        self._write("docs/backup/t/research-report-supplement.md", "补充材料")
        self._write("docs/d.md", "普通文档")
        self._write("docs/fixture/03_scheme/scheme.md", "整个步骤目录")
        self._commit("拷进 docs")
        res = gm.mirror(self.repo, rebuild=True, force_push=True)
        self.assertEqual(res["files"], 3)
        self.assertEqual(self._remote_touched_paths(), ["README.md", "docs/d.md", "knowledge/wiki/note.md"])

    def test_verifier_catches_package_files_even_if_the_build_did_not_filter_them(self):
        """核对这道防线单独验：让建线不看特征文件名，核对照样拦住、远端不动。"""
        import re as _re
        self._seed()
        self._write("docs/backup/t/topic-report.md", "课题报告")
        self._commit("拷进 docs")
        with tempfile.TemporaryDirectory() as w, \
                mock.patch.object(gm, "PACKAGE_SIGNATURE", _re.compile(r"(?!x)x")):
            tip = gm.build(self.repo, _out(self.repo, "rev-parse", "main"), None, None, Path(w))["tip"]
        with self.assertRaisesRegex(gm.LeakError, "启动包特征文件.*docs/backup/t/topic-report.md"):
            gm.verify(self.repo, tip)
        with mock.patch.object(gm, "build", return_value={"tip": tip, "created": 3, "skipped": 0, "source": tip}):
            with self.assertRaises(gm.LeakError):
                gm.mirror(self.repo, rebuild=True, force_push=True)
        self.assertNotEqual(_git(self.root / "github.git", "rev-parse", "--verify", "-q", "main", check=False).returncode, 0)

    def test_a_live_credential_in_any_historical_version_blocks_the_push(self):
        """v9.0.44 的起因：一把明文密钥被 agent 写进归档、在公开仓库里至少放了一个月。现行凭据（工作区 .env 里
        的值）只要出现在公开线的任何历史版本里就不推——报变量名与文件，不报值。"""
        self._seed()
        (self.repo / ".env").write_text("GLM_API_KEY = \"abcdefghijklmnop1234\"\nMODEL=x\n", encoding="utf-8")
        self._write("docs/notes.md", "模型 x\n")                       # 短值 / 非凭据变量不算
        self._commit("干净")
        gm.mirror(self.repo, rebuild=True, force_push=True)             # 对照：没有凭据时照常推
        self._write("docs/archived-chat.md", "建议修复 GLM_API_KEY（当前值 abcdefghijklmnop1234）")
        self._commit("把环境值写进了归档")
        self._write("docs/another.md", "无关改动\n")
        self._commit("之后又改了别的")
        with self.assertRaisesRegex(gm.LeakError, "现行凭据 GLM_API_KEY.*docs/archived-chat.md"):
            gm.mirror(self.repo, rebuild=True, force_push=True)         # 值只在中途一个版本里，顶端树已经没有
        self.assertEqual(sorted(gm.live_secrets(self.repo)), ["GLM_API_KEY"])
        # 用户换了钥匙：旧值成了死值，不再是「现行凭据」→ 照常同步（所以发现泄露之后，换钥匙才是真正的修复）
        (self.repo / ".env").write_text("GLM_API_KEY = \"a-different-key-0123456789\"\nMODEL=x\n", encoding="utf-8")
        gm.mirror(self.repo)
        # 首提交 + 动 README + 干净 + 归档 + 之后 = 5（「只动课题启动包」那个是空提交）
        self.assertEqual(len(_out(self.root / "github.git", "rev-list", "main").split()), 5)

    def test_changing_the_allowlist_requires_a_rebuild(self):
        """白名单改过之后增量同步会把新旧规则混在一条线里：拒绝，要求重建。"""
        self._seed()
        gm.mirror(self.repo, rebuild=True, force_push=True)
        self._write("README.md", "新\n")
        self._commit("新提交")
        with mock.patch.object(gm, "PUBLIC_FILES", gm.PUBLIC_FILES + ("EXTRA.md",)):
            with self.assertRaisesRegex(RuntimeError, "rebuild"):
                gm.mirror(self.repo)
        self.assertEqual(gm.mirror(self.repo)["created"], 1, "规则没改时照常同步")

    def test_message_author_and_time_are_preserved(self):
        self._seed()
        os.environ["GIT_AUTHOR_DATE"] = "2026-01-02T03:04:05+08:00"
        os.environ["GIT_COMMITTER_DATE"] = "2026-01-02T03:04:05+08:00"
        try:
            self._write("README.md", "带时间\n")
            src = self._commit("带时间的提交\n\n第二行说明")
        finally:
            os.environ.pop("GIT_AUTHOR_DATE", None)
            os.environ.pop("GIT_COMMITTER_DATE", None)
        gm.mirror(self.repo, rebuild=True, force_push=True)
        pub = _out(self.root / "github.git", "rev-parse", "main")
        fmt = "%s%n%b|an=%an|ae=%ae|ad=%aI|cn=%cn|cd=%cI"
        self.assertEqual(_out(self.repo, "log", "-1", f"--format={fmt}", src),
                         _out(self.root / "github.git", "log", "-1", f"--format={fmt}", pub))

    def test_local_main_and_worktree_are_untouched(self):
        self._seed()
        head = _out(self.repo, "rev-parse", "HEAD")
        status = _out(self.repo, "status", "--porcelain")
        gm.mirror(self.repo, rebuild=True, force_push=True)
        self.assertEqual(_out(self.repo, "rev-parse", "HEAD"), head)
        self.assertEqual(_out(self.repo, "status", "--porcelain"), status)
        self.assertEqual(_out(self.repo, "branch", "--list"), "* main", "没有多出分支")
        self.assertEqual(_out(self.repo, "for-each-ref", "--format=%(refname)", "refs/public"), gm.PUBLIC_REF)

    def test_build_is_deterministic_so_a_rerun_is_idempotent(self):
        self._seed()
        head = _out(self.repo, "rev-parse", "main")
        import tempfile as _tf
        with _tf.TemporaryDirectory() as a, _tf.TemporaryDirectory() as b:
            t1 = gm.build(self.repo, head, None, None, Path(a))["tip"]
            t2 = gm.build(self.repo, head, None, None, Path(b))["tip"]
        self.assertEqual(t1, t2)


class TestSync(_Base):
    def test_sync_adds_only_new_commits_and_is_a_fast_forward(self):
        self._seed()
        first = gm.mirror(self.repo, rebuild=True, force_push=True)
        old = first["public"]
        self._write("README.md", "再改\n")
        self._commit("再动 README")
        self._write("research_topics/u/topic-card.md")
        self._commit("又只动课题启动包")
        again = gm.mirror(self.repo)
        self.assertEqual((again["rebuild"], again["created"], again["skipped"]), (False, 1, 1), again)
        new = again["public"]
        _git(self.root / "github.git", "merge-base", "--is-ancestor", old, new)
        self.assertEqual(new, _out(self.root / "github.git", "rev-parse", "main"))
        self.assertEqual(len(_out(self.root / "github.git", "rev-list", "main").split()), 3)
        self.assertEqual(gm.mirror(self.repo)["created"], 0, "没有新提交时什么都不建")
        self.assertEqual(gm.status(self.repo)["lag"], 0)

    def test_status_counts_unmirrored_commits(self):
        self._seed()
        gm.mirror(self.repo, rebuild=True, force_push=True)
        self._write("README.md", "1\n")
        self._commit("新 1")
        self._write("README.md", "2\n")
        self._commit("新 2")
        self.assertEqual(gm.status(self.repo)["lag"], 2)

    def test_sync_after_github_diverged_is_rejected_without_force(self):
        self._seed()
        gm.mirror(self.repo, rebuild=True, force_push=True)
        # GitHub 上的 main 被别人改过（另一条线）：普通同步必须被拒，而不是覆盖
        other = _out(self.repo, "commit-tree", "HEAD^{tree}", "-m", "别人推的")
        _git(self.repo, "push", str(self.root / "github.git"), f"{other}:refs/heads/main", "--force")
        self._write("README.md", "本地新提交\n")
        self._commit("本地新提交")
        with self.assertRaises(RuntimeError):
            gm.mirror(self.repo)
        self.assertEqual(_out(self.root / "github.git", "rev-parse", "main"), other, "远端没被覆盖")

    def test_base_that_left_mains_history_asks_for_rebuild(self):
        """进度基点不在 main 的历史上了（main 被重写过、或进度文件对不上）：增量映射无从谈起，明说让重建，
        而不是悄悄把全部历史重映射一遍再去推送。"""
        self._seed()
        first = gm.mirror(self.repo, rebuild=True, force_push=True)
        orphan = _out(self.repo, "commit-tree", "HEAD^{tree}", "-m", "孤儿")
        gm.save_state(self.repo, {"source": orphan, "public": first["public"]})
        self._write("README.md", "新\n")
        self._commit("新提交")
        with self.assertRaisesRegex(RuntimeError, "rebuild"):
            gm.mirror(self.repo)
        self.assertEqual(_out(self.root / "github.git", "rev-parse", "main"), first["public"], "远端不动")
        # 基点提交干脆不存在了（历史被重写后旧对象被回收）：同样报重建
        gm.save_state(self.repo, {"source": "0" * 39 + "1", "public": first["public"]})
        with self.assertRaisesRegex(RuntimeError, "rebuild"):
            gm.mirror(self.repo)


class TestSafety(_Base):
    def test_verifier_catches_a_builder_rule_that_did_not_take_effect(self):
        """v9.0.44 自测抓到的真事：带通配符的路径规则 git ls-tree 不认、git log 认——建线没删、核对得拦。
        核对必须独立于建线的匹配：这里直接让建线「什么都没筛」，核对照样拦住，远端不动。"""
        self._seed()
        with mock.patch.object(gm, "non_public_paths", return_value=[]):
            with self.assertRaisesRegex(gm.LeakError, "白名单之外的路径.*research_topics/"):
                gm.mirror(self.repo, rebuild=True, force_push=True)
        self.assertNotEqual(_git(self.root / "github.git", "rev-parse", "--verify", "-q", "main", check=False).returncode, 0)

    def test_verifier_rejects_an_oversized_file(self):
        self._seed()
        big = self.repo / "docs" / "big.bin"                # 放在白名单目录里：白名单外的文件建线就筛掉了，轮不到核对
        big.parent.mkdir(parents=True)
        big.write_bytes(b"\0" * int(1.5 * 1024 * 1024))
        self._commit("塞一个大文件")
        with mock.patch.object(gm, "MAX_BLOB_MB", 1):
            with self.assertRaisesRegex(gm.LeakError, "MB 的文件"):
                gm.mirror(self.repo, rebuild=True, force_push=True)
        self.assertNotEqual(_git(self.root / "github.git", "rev-parse", "--verify", "-q", "main", check=False).returncode, 0)

    def test_leak_is_caught_before_anything_is_pushed(self):
        self._seed()
        good = gm.mirror(self.repo, rebuild=True, force_push=True)["public"]
        with self.assertRaises(gm.LeakError):
            gm.verify(self.repo, _out(self.repo, "rev-parse", "main"))        # 本地提交带着课题启动包
        leaked = _out(self.repo, "rev-parse", "main")
        with mock.patch.object(gm, "build", return_value={"tip": leaked, "created": 9, "skipped": 0, "source": leaked}):
            with self.assertRaises(gm.LeakError):
                gm.mirror(self.repo, rebuild=True, force_push=True)
        self.assertEqual(_out(self.root / "github.git", "rev-parse", "main"), good, "泄漏时远端不动")

    def test_rebuild_refuses_to_push_without_the_force_flag(self):
        self._seed()
        rc = gm.main(["--repo", str(self.repo), "--rebuild"])
        self.assertEqual(rc, 2)
        self.assertNotEqual(_git(self.root / "github.git", "rev-parse", "--verify", "-q", "main", check=False).returncode, 0)

    def test_dry_run_touches_neither_refs_nor_remote(self):
        self._seed()
        res = gm.mirror(self.repo, dry_run=True, rebuild=True, force_push=True)
        self.assertTrue(res["dry_run"] and res["commits"] == 2)
        self.assertIsNone(gm.ref_value(self.repo, gm.PUBLIC_REF))
        self.assertEqual(gm.load_state(self.repo), {})
        self.assertNotEqual(_git(self.root / "github.git", "rev-parse", "--verify", "-q", "main", check=False).returncode, 0)
        self.assertFalse(gm.guard_installed(self.repo), "干跑不装闸")

    def test_install_guard_flag_alone_is_a_pure_preview_under_dry_run(self):
        """v9.0.44 生产干跑抓到的错：--install-guard 在 --dry-run 下也照装（闸被提前装进了生产库）。"""
        self._seed()
        _git(self.repo, "push", "-q", "-u", "origin", "main")        # 装闸之前的年代：main 跟着 origin/main
        rc = gm.main(["--repo", str(self.repo), "--install-guard", "--dry-run"])
        self.assertEqual(rc, 0)
        self.assertFalse(gm.guard_installed(self.repo))
        self.assertIsNone(gm.config_get(self.repo, "remote.origin.pushurl"))
        self.assertEqual(_out(self.repo, "rev-parse", "--abbrev-ref", "main@{upstream}"), "origin/main", "上游没被解除")
        self.assertEqual(gm.main(["--repo", str(self.repo), "--install-guard"]), 0)
        self.assertTrue(gm.guard_installed(self.repo))
        self.assertNotEqual(_git(self.repo, "rev-parse", "--abbrev-ref", "main@{upstream}", check=False).returncode, 0,
                            "真装的时候才解除上游")

    def test_a_real_mirror_installs_the_guard_by_itself(self):
        """闸不是可选项：推送的唯一出口是镜像，镜像成功就必须把直推的路堵上。"""
        self._seed()
        res = gm.mirror(self.repo, rebuild=True, force_push=True)
        self.assertTrue(res["guard_installed"])
        self.assertTrue(gm.guard_installed(self.repo))
        self.assertEqual(_out(self.repo, "config", "--get", "remote.origin.pushurl"), gm.GUARD_URL)
        self.assertEqual(gm.mirror(self.repo)["guard_installed"], False, "闸已在：第二次不算改动")

    def test_guard_blocks_direct_push_but_not_the_mirror(self):
        self._seed()
        self.assertTrue(gm.install_guard(self.repo))
        self.assertTrue(gm.guard_installed(self.repo))
        r = _git(self.repo, "push", "origin", "main", check=False)
        self.assertNotEqual(r.returncode, 0, "直推必须失败")
        self.assertIn("no-direct-push", r.stderr.decode("utf-8", "replace") + r.stdout.decode("utf-8", "replace"))
        self.assertNotEqual(_git(self.root / "github.git", "rev-parse", "--verify", "-q", "main", check=False).returncode, 0)
        self.assertFalse(gm.install_guard(self.repo), "闸已在，第二次不报改动")
        res = gm.mirror(self.repo, rebuild=True, force_push=True)
        self.assertEqual(_out(self.root / "github.git", "rev-parse", "main"), res["public"], "镜像照常推得出去")
        self.assertEqual(_out(self.repo, "rev-parse", "refs/remotes/origin/main"), res["public"],
                         "origin/main 记的是 GitHub 上的实际状态")

    def test_remote_snapshot_branches_are_deleted_and_local_tracking_refs_follow(self):
        self._seed()
        tip = _out(self.repo, "rev-parse", "HEAD")
        for name in ("snapshot-20261120", "snapshot-latest"):
            _git(self.repo, "push", str(self.root / "github.git"), f"{tip}:refs/heads/{name}")
        _git(self.repo, "fetch", "-q", "origin")
        self.assertIn("origin/snapshot-latest", _out(self.repo, "branch", "-r"))
        res = gm.mirror(self.repo, rebuild=True, force_push=True, delete_snapshots=True)
        self.assertEqual(sorted(res["snapshots_to_delete"]), ["snapshot-20261120", "snapshot-latest"])
        self.assertEqual(gm.remote_branches(self.repo, str(self.root / "github.git")), ["main"])
        self.assertNotIn("snapshot", _out(self.repo, "branch", "-r"))

    def test_callers_git_environment_does_not_leak_in(self):
        self._seed()
        with mock.patch.dict(os.environ, {"GIT_DIR": str(self.root / "nowhere"), "GIT_INDEX_FILE": str(self.root / "x")}):
            res = gm.mirror(self.repo, rebuild=True, force_push=True)
        self.assertEqual(res["files"], 2)


if __name__ == "__main__":
    unittest.main()

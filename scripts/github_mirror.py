#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""LinSai-CoPilot —— GitHub 公开镜像（v9.0.44）：课题启动包不进 GitHub。

为什么需要（用户裁决 2026-12-25「课题启动包不进 github 仓库」）：GitHub 上的 moon-ll/Linsai-agent 是
**公开**仓库，而 research_topics/（课题启动包）、research_proposals/（v7 旧项目书）是用户尚未发表的研究
思路。本地 git 必须继续跟踪它们——每日 worker 写完即提交，生产数据不悬在未提交状态（AGENTS.md「快照提交」）
——但同一个分支没法只推一部分路径。

做法：在同一个库里维护**第二条提交线**（refs/public/main）。每个公开提交对应 main 上的一个提交：作者、时间、
提交说明原样保留，树 = 原提交的树里**只留白名单内的路径**；只动过非公开路径的提交在公开线里是空的，跳过。
只多出树对象与提交对象，不复制任何文件内容，不碰工作区、不碰 main。
推送只从这条线出发：refs/public/main → GitHub 的 main。

白名单，而不是点名排除（v9.0.44 自测时的教训）：先做的是排除 research_topics / research_proposals /
knowledge/raw/pdfs 三处，给建出来的公开线做体检才发现课题的副本与派生物散落在别处——tmp/v8-migration-pass1-audit/
（整批课题拷贝）、knowledge/raw/projects/（归档课题回流知识库的原始层）、knowledge/wiki/projects/（134 个
项目页）、proposals/（更早一代的项目书，只在历史里）、memory/ 的管线状态备份、outputs/ 的周报页；另外
research_proposals/_archive/ 里还躺着一把明文 API 密钥（2026-08-05 入库）。点名拦不全，所以反过来：
**没点名说可以公开的，都不进 GitHub**。白名单见 PUBLIC_DIRS / PUBLIC_FILES，要多公开一类就往里加一行，
再 --rebuild --force-push。

防直推：镜像推送成功后自动给生产库设 `remote.origin.pushurl` 指向一个不存在的地址，`git push origin main`
这类直接推送会立刻失败——带课题启动包的完整历史只能待在本机。本脚本推送时写明 URL，不受这道闸影响。

用法示例：
    python3 scripts/github_mirror.py --status              # 本地状态（加 --online 另查 GitHub）
    python3 scripts/github_mirror.py --rebuild --force-push --delete-snapshots   # 首次
    python3 scripts/github_mirror.py --sync [--dry-run]    # 把 main 的新提交镜像过去并推送（快进）
    python3 scripts/github_mirror.py --self-check

零 LLM；只用 git 自带的底层命令（read-tree / update-index / write-tree / commit-tree）。
"""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

PROJECT_ROOT = Path(__file__).parent.parent

#: 公开镜像**只收**这些目录（字面前缀，不带通配符）：代码与配置、文献知识库。
#: 只用字面前缀、不用通配符：`git ls-tree` 不认带 * 的路径规则而 `git log` 认——建线与核对会各看各的。
PUBLIC_DIRS: Tuple[str, ...] = (
    "scripts", "web", "docs", "skills", ".hermes", "persona", "references",
    "knowledge/wiki",               # 文献笔记 / 方法卡 / 概念页；课题项目页见 PUBLIC_DIR_EXCLUDE
)
# 不进公开镜像、但容易被当成「文献知识库」放行的：knowledge/raw/papers/ 是 arXiv 全文的转写——第三方的全文，
# 不是本项目写的东西，转载的授权各篇不同，放在公开仓库里没有必要（文献笔记在 knowledge/wiki/ 里）
#: 白名单目录里再抠掉的：每个课题一页的摘要与决策记录，是课题启动包的派生物
PUBLIC_DIR_EXCLUDE: Tuple[str, ...] = ("knowledge/wiki/projects",)
#: 根目录下公开的说明文件
PUBLIC_FILES: Tuple[str, ...] = ("README.md", "AGENTS.md", "CHANGELOG.md", "VERSION", ".gitignore")
#: 启动包特征文件名 / 子目录名：出现在白名单目录里也不推（有人把课题文件拷进 docs/ 之类的时候）
PACKAGE_SIGNATURE = re.compile(
    r"(^|/)(topic-card|topic-report|research-report(-supplement)?|agent-brief|literature-map|scheme(-supplement)?)\.(md|bib)$"
    r"|/(01_background|02_problem|03_scheme|04_references|05_review)/")
#: 公开线里单个文件的上限（MB）。GitHub 的硬限是 100 MB；超过这个数说明有本不该入库的大文件
MAX_BLOB_MB = 50
#: 公开提交线在本地库里的位置（不是分支：`git branch` 不列出，工作区不受影响）
PUBLIC_REF = "refs/public/main"
#: GitHub 上对应的分支
REMOTE_BRANCH = "main"
#: 镜像进度（最近一次已镜像的本地提交 ↔ 公开提交），放在 .git/ 里，不进工作区
STATE_NAME = "linsai-github-mirror.json"
#: 防直推闸：remote.origin.pushurl 指向这里，直接 push 立刻失败
GUARD_URL = "no-direct-push::run scripts/github_mirror.py"


class LeakError(RuntimeError):
    """公开线里查到了不该公开的东西——不推送。"""


# --------------------------------------------------------------------------- git 底层调用
def _git(repo: Path, *args: str, env: Optional[Dict[str, str]] = None, inp: Optional[bytes] = None,
         timeout: int = 900) -> bytes:
    """在 repo 里跑一条 git 命令，失败抛错（带 stderr 末尾）。调用方环境里的 GIT_* 不让它串进来。"""
    e = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    if env:
        e.update(env)
    r = subprocess.run(["git", "-C", str(repo), *args], input=inp, capture_output=True, env=e, timeout=timeout)
    if r.returncode != 0:
        raise RuntimeError("git " + " ".join(args[:3]) + " 失败: "
                           + r.stderr.decode("utf-8", "replace").strip()[-300:])
    return r.stdout


def _text(repo: Path, *args: str, **kw: Any) -> str:
    return _git(repo, *args, **kw).decode("utf-8", "replace").strip()


def git_dir(repo: Path) -> Path:
    return Path(_text(repo, "rev-parse", "--absolute-git-dir"))


def state_path(repo: Path) -> Path:
    return git_dir(repo) / STATE_NAME


def load_state(repo: Path) -> Dict[str, Any]:
    p = state_path(repo)
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except Exception:  # noqa: BLE001 —— 没有进度文件 = 从头来
        return {}


def save_state(repo: Path, state: Dict[str, Any]) -> None:
    p = state_path(repo)
    tmp = p.with_name(p.name + ".tmp")
    tmp.write_text(json.dumps(state, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    tmp.replace(p)


def ref_value(repo: Path, ref: str) -> Optional[str]:
    try:
        return _text(repo, "rev-parse", "--verify", "--quiet", ref) or None
    except RuntimeError:
        return None


# --------------------------------------------------------------------------- 建线
def _in_allowlist(path: str) -> bool:
    """路径是否落在白名单里（不看启动包特征文件名）。"""
    if any(path == f for f in PUBLIC_FILES):
        return True
    if not any(path == d or path.startswith(d + "/") for d in PUBLIC_DIRS):
        return False
    return not any(path == d or path.startswith(d + "/") for d in PUBLIC_DIR_EXCLUDE)


def is_public(path: str) -> bool:
    """一条路径进不进公开镜像：白名单之外的、白名单目录里抠掉的、启动包特征文件名，都不进。"""
    return _in_allowlist(path) and not PACKAGE_SIGNATURE.search(path)


def non_public_paths(repo: Path, commit: str) -> List[bytes]:
    """这个提交的树里不进公开镜像的路径（-z 原样输出，不转义非 ASCII）。"""
    out = _git(repo, "ls-tree", "-r", "-z", "--name-only", commit)
    return [x for x in out.split(b"\0") if x and not is_public(x.decode("utf-8", "replace"))]


def filtered_tree(repo: Path, commit: str, index: Path) -> str:
    """原提交的树只留公开路径之后的树 SHA（用临时索引，不动工作区的索引）。"""
    names = non_public_paths(repo, commit)
    if not names:
        return _text(repo, "rev-parse", commit + "^{tree}")
    env = {"GIT_INDEX_FILE": str(index)}
    _git(repo, "read-tree", commit, env=env)
    _git(repo, "update-index", "--force-remove", "-z", "--stdin", env=env, inp=b"\0".join(names) + b"\0")
    return _text(repo, "write-tree", env=env)


def _log_records(repo: Path, head: str, base_source: Optional[str]) -> List[Dict[str, Any]]:
    """base_source..head（给了基点时）或 head 的全部历史，父提交排在子提交前面。"""
    fmt = "%H%x00%P%x00%an%x00%ae%x00%aI%x00%cn%x00%ce%x00%cI%x00%B%x1e"
    rng = [f"{base_source}..{head}"] if base_source else []
    out = _git(repo, "log", "--reverse", "--topo-order", f"--format={fmt}", *rng, head)
    recs: List[Dict[str, Any]] = []
    for raw in out.split(b"\x1e"):
        # git 在每条记录之后输出 "\x1e\n"：下一条记录开头因此多一个换行，不去掉提交号就带上它了。
        # 只去这一个——提交说明（%B）要逐字节原样保留，连结尾的换行也不例外
        if raw.startswith(b"\n"):
            raw = raw[1:]
        if not raw.strip():
            continue
        f = raw.split(b"\0")
        if len(f) < 9:
            continue
        recs.append({"sha": f[0].decode(), "parents": f[1].decode().split(),
                     "an": f[2].decode("utf-8", "replace"), "ae": f[3].decode("utf-8", "replace"),
                     "ad": f[4].decode(), "cn": f[5].decode("utf-8", "replace"),
                     "ce": f[6].decode("utf-8", "replace"), "cd": f[7].decode(), "msg": f[8]})
    return recs


def build(repo: Path, head: str, base_source: Optional[str], base_public: Optional[str],
          workdir: Path) -> Dict[str, Any]:
    """把 head 的新提交逐个映射成公开提交。返回公开线顶端与计数；不更新任何 ref。

    同样的输入生成同样的提交（树、父、作者、时间、说明都取自原提交），所以中断后重跑是幂等的。
    """
    pub: Dict[str, str] = {}
    if base_source and base_public:
        pub[base_source] = base_public
    index = workdir / "mirror.index"
    tip = base_public
    trees: Dict[str, str] = {}
    created = skipped = 0
    for r in _log_records(repo, head, base_source):
        parents: List[str] = []
        for p in r["parents"]:
            m = pub.get(p)
            if m and m not in parents:
                parents.append(m)
        if r["parents"] and not parents:
            raise RuntimeError(f"{r['sha'][:10]} 的父提交还没镜像过（基点不在 main 的历史上？）——请用 --rebuild 重建")
        tree = filtered_tree(repo, r["sha"], index)
        if len(parents) == 1:
            ptree = trees.get(parents[0]) or _text(repo, "rev-parse", parents[0] + "^{tree}")
            trees[parents[0]] = ptree
            if ptree == tree:                      # 只动过非公开路径 → 公开线里是空的
                pub[r["sha"]] = parents[0]
                skipped += 1
                continue
        env = {"GIT_AUTHOR_NAME": r["an"], "GIT_AUTHOR_EMAIL": r["ae"], "GIT_AUTHOR_DATE": r["ad"],
               "GIT_COMMITTER_NAME": r["cn"], "GIT_COMMITTER_EMAIL": r["ce"], "GIT_COMMITTER_DATE": r["cd"]}
        args = ["commit-tree", tree]
        for p in parents:
            args += ["-p", p]
        new = _text(repo, *args, env=env, inp=r["msg"])
        pub[r["sha"]] = new
        tip = new
        trees[new] = tree
        created += 1
    return {"tip": tip, "created": created, "skipped": skipped, "source": head}


def verify(repo: Path, tip: str, secrets: Optional[Dict[str, bytes]] = None) -> Dict[str, Any]:
    """推送前的独立核对，三条里任何一条不过就抛 LeakError、调用方不推送：
    ① 公开线整条历史碰过的**每一个路径**都在白名单内（`git log --name-only` 列的是各提交改动过的路径，
       它们的并集就是历史上出现过的全部路径——不只是顶端的树）；② 没有启动包特征文件名；
    ③ 单个文件不超过 MAX_BLOB_MB；④ 工作区 .env 里的现行凭据不在任何历史版本里出现过。
    核对与建线不共用 git 的路径匹配：建线靠 ls-tree + update-index，核对靠 log 的名单加 Python 规则——
    各看各的，才拦得住「建线时规则没生效」这一类错（v9.0.44 自测抓到过通配符规则没被 ls-tree 认）。
    """
    if not tip:
        raise LeakError("公开线是空的")
    stray: List[str] = []
    package: List[str] = []
    for raw in _git(repo, "log", "--format=", "--name-only", "-z", tip).split(b"\0"):
        if not raw:
            continue
        path = raw.decode("utf-8", "replace")
        if _in_allowlist(path):
            if PACKAGE_SIGNATURE.search(path):
                package.append(path)
        else:
            stray.append(path)
    if stray or package:
        kind = "启动包特征文件" if package and not stray else "白名单之外的路径"
        shown = sorted(set(stray))[:3] + sorted(set(package))[:3]
        raise LeakError(f"公开线里查到了{kind}：{'、'.join(p[:90] for p in shown)}"
                        f"（共 {len(set(stray)) + len(set(package))} 个路径）——不推送")
    objs = [line.split(b" ", 1) for line in _git(repo, "rev-list", "--objects", tip).splitlines() if line.strip()]
    info = _git(repo, "cat-file", "--batch-check=%(objectname) %(objecttype) %(objectsize)",
                inp=b"\n".join(o[0] for o in objs) + b"\n").decode("utf-8", "replace").splitlines()
    size_by_sha = {f[0]: (f[1], int(f[2])) for f in (line.split() for line in info) if len(f) == 3}
    biggest = 0
    for parts in objs:
        sha = parts[0].decode()
        kind, size = size_by_sha.get(sha, ("missing", 0))
        if kind == "blob":
            biggest = max(biggest, size)
            if size > MAX_BLOB_MB * 1024 * 1024:
                path = parts[1].decode("utf-8", "replace") if len(parts) > 1 else sha
                raise LeakError(f"公开线里有 {size / 1048576:.0f} MB 的文件（上限 {MAX_BLOB_MB} MB）：{path[:100]}——不推送")
    _scan_secrets(repo, objs, size_by_sha, secrets)
    return {"commits": int(_text(repo, "rev-list", "--count", tip)),
            "files": len([x for x in _git(repo, "ls-tree", "-r", "-z", "--name-only", tip).split(b"\0") if x]),
            "biggest_mb": round(biggest / 1048576, 1)}


def live_secrets(repo: Path) -> Dict[str, bytes]:
    """工作区 .env 里现行凭据的值：变量名含 key / token / secret / password 且长度 ≥ 12 的。只读，不打印。"""
    env = repo / ".env"
    out: Dict[str, bytes] = {}
    try:
        lines = env.read_text(encoding="utf-8", errors="replace").splitlines()
    except OSError:
        return out
    for line in lines:
        if "=" not in line or line.lstrip().startswith("#"):
            continue
        name, value = line.split("=", 1)
        name, value = name.strip(), value.strip().strip("\"").strip("'")
        if re.search(r"(?i)(key|token|secret|passwd|password)", name) and len(value) >= 12:
            out[name] = value.encode("utf-8")
    return out


def _scan_secrets(repo: Path, objs: List[List[bytes]], size_by_sha: Dict[str, Any], secrets: Dict[str, bytes]) -> None:
    """现行凭据的值不得出现在公开线的任何历史版本里。v9.0.44 的起因：一把明文密钥在公开仓库里至少放了一个月，
    因为 agent 把当时的环境值写进了对话归档。逐个文件版本查（流式，不落盘），命中即 LeakError——只报变量名与文件，
    不报值。"""
    if not secrets:
        return
    shas = [o[0] for o in objs if size_by_sha.get(o[0].decode(), ("", 0))[0] == "blob"]
    by_sha = {o[0]: (o[1].decode("utf-8", "replace") if len(o) > 1 else "") for o in objs}
    proc = subprocess.Popen(["git", "-C", str(repo), "cat-file", "--batch"], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                            env={k: v for k, v in os.environ.items() if not k.startswith("GIT_")})
    try:
        for sha in shas:
            proc.stdin.write(sha + b"\n")
            proc.stdin.flush()
            head = proc.stdout.readline().split()
            if len(head) < 3:
                break
            body = proc.stdout.read(int(head[2]))
            proc.stdout.read(1)
            for name, value in secrets.items():
                if value in body:
                    raise LeakError(f"公开线的历史里出现了现行凭据 {name} 的值（文件：{by_sha.get(sha, '')[:100]}）——不推送")
    finally:
        proc.stdin.close()
        proc.stdout.close()
        proc.kill()
        proc.wait()


# --------------------------------------------------------------------------- 推送
def remote_url(repo: Path) -> str:
    return _text(repo, "config", "--get", "remote.origin.url")


def remote_branches(repo: Path, url: str) -> List[str]:
    out = _git(repo, "ls-remote", "--heads", url, timeout=60)
    return [line.split("\t")[1].strip()[len("refs/heads/"):] for line in
            out.decode("utf-8", "replace").splitlines() if "\t" in line]


def mirror(repo: Path, dry_run: bool = False, rebuild: bool = False, force_push: bool = False,
           delete_snapshots: bool = False) -> Dict[str, Any]:
    """主流程：建线 → 核对 → （更新本地 ref → 推送 → 删远端快照分支 → 记进度）。"""
    url = remote_url(repo)
    head = _text(repo, "rev-parse", "main")
    st = load_state(repo)
    cur_public = ref_value(repo, PUBLIC_REF)
    base_source = base_public = None
    if not rebuild and st.get("source") and st.get("public") and cur_public == st["public"]:
        base_source, base_public = st["source"], st["public"]
        r = subprocess.run(["git", "-C", str(repo), "merge-base", "--is-ancestor", base_source, head],
                           capture_output=True, env={k: v for k, v in os.environ.items() if not k.startswith("GIT_")})
        if r.returncode != 0:
            raise RuntimeError(f"进度基点 {base_source[:10]} 不在 main 的历史上了（main 被重写过？）——请用 --rebuild 重建")
        if st.get("allow") != allow_rule():
            # 新规则只管新提交、旧提交还是按老规则筛的——一条线里两套口径：收紧时核对会拦，放宽时静默地少公开
            raise RuntimeError("公开范围（白名单）在上次镜像之后改过——增量同步会让新旧规则混在一条线里，请用 --rebuild --force-push 重建")
    with tempfile.TemporaryDirectory(prefix="linsai-mirror-") as td:
        res = build(repo, head, base_source, base_public, Path(td))
    secrets = live_secrets(repo)
    res.update(verify(repo, res["tip"], secrets))
    # GitHub 上的 snapshot-* 分支是整棵工作树的孤儿快照，带着课题启动包——删
    snaps = [n for n in remote_branches(repo, url) if n.startswith("snapshot-")] if delete_snapshots else []
    out: Dict[str, Any] = {"rebuild": not base_source, "source": head, "public": res["tip"],
                           "created": res["created"], "skipped": res["skipped"],
                           "commits": res["commits"], "files": res["files"], "biggest_mb": res["biggest_mb"],
                           "secrets_checked": sorted(secrets), "url": url,
                           "force": force_push, "dry_run": dry_run, "snapshots_to_delete": snaps}
    if dry_run:
        return out
    _git(repo, "update-ref", PUBLIC_REF, res["tip"], cur_public or "0" * 40)
    args = ["push", url, f"{PUBLIC_REF}:refs/heads/{REMOTE_BRANCH}"]
    if force_push:
        args.insert(1, "--force")
    _git(repo, *args)
    if snaps:
        _git(repo, "push", url, "--delete", *snaps)
        for n in snaps:
            try:
                _git(repo, "update-ref", "-d", f"refs/remotes/origin/{n}")
            except RuntimeError:
                pass
    _git(repo, "update-ref", "refs/remotes/origin/" + REMOTE_BRANCH, res["tip"])
    save_state(repo, {"source": head, "public": res["tip"],
                      "at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                      "url": url, "allow": allow_rule()})
    # 闸是镜像的一部分，不是可选项：推送的唯一出口是这里，忘了装闸等于没拦（直推一次就把课题启动包带上去）。
    # v9.0.44 生产干跑时抓到：此前闸只靠 --install-guard 这个参数装，而那个参数在 --dry-run 下也照装
    out["guard_installed"] = install_guard(repo)
    return out


# --------------------------------------------------------------------------- 防直推闸
def config_get(repo: Path, key: str) -> Optional[str]:
    """读一个 git 配置项；没设置返回 None（git config --get 对未设置的键以非 0 退出）。"""
    r = subprocess.run(["git", "-C", str(repo), "config", "--get", key], capture_output=True,
                       env={k: v for k, v in os.environ.items() if not k.startswith("GIT_")})
    return r.stdout.decode("utf-8", "replace").strip() if r.returncode == 0 else None


def install_guard(repo: Path) -> bool:
    """直推闸：remote.origin.pushurl 指向不存在的地址；并解除 main 的上游（两条线不同源，ahead/behind 没有意义）。"""
    changed = False
    if config_get(repo, "remote.origin.url") and config_get(repo, "remote.origin.pushurl") != GUARD_URL:
        _git(repo, "config", "remote.origin.pushurl", GUARD_URL)
        changed = True
    try:
        _git(repo, "branch", "--unset-upstream", "main")
        changed = True
    except RuntimeError:
        pass
    return changed


def guard_installed(repo: Path) -> bool:
    return config_get(repo, "remote.origin.pushurl") == GUARD_URL


def allow_rule() -> Dict[str, Any]:
    """当前白名单（记进进度文件；改过之后增量同步会拒绝、要求重建）。"""
    return {"dirs": list(PUBLIC_DIRS), "exclude": list(PUBLIC_DIR_EXCLUDE), "files": list(PUBLIC_FILES),
            "signature": PACKAGE_SIGNATURE.pattern}


def describe_allow() -> str:
    return ("白名单：" + "、".join(PUBLIC_DIRS) + "（其中不算：" + "、".join(PUBLIC_DIR_EXCLUDE) + "）"
            + "，以及根目录的 " + "、".join(PUBLIC_FILES) + "；其余路径都不进 GitHub")


def status(repo: Path, online: bool = False) -> Dict[str, Any]:
    st = load_state(repo)
    out: Dict[str, Any] = {"source": st.get("source"), "public": st.get("public"), "at": st.get("at"),
                           "allow": describe_allow(), "guard": guard_installed(repo),
                           "url": None, "lag": None, "github_main": None}
    try:
        out["url"] = remote_url(repo)
    except RuntimeError:
        pass
    if st.get("source"):
        try:
            out["lag"] = int(_text(repo, "rev-list", "--count", f"{st['source']}..main"))
        except RuntimeError:
            pass
    if online and out["url"]:
        for line in _git(repo, "ls-remote", "--heads", out["url"], "main", timeout=60).decode().splitlines():
            if line.strip():
                out["github_main"] = line.split("\t")[0]
    return out


def _one_line(r: Dict[str, Any]) -> str:
    snaps = r.get("snapshots_to_delete") or []
    head = "○ (预览) " if r.get("dry_run") else "✓ "
    return (head + ("重建公开线" if r.get("rebuild") else "同步公开线")
            + f"：新建 {r.get('created')} 个公开提交、跳过 {r.get('skipped')} 个只动过非公开路径的提交"
            + f"；最大文件 {r.get('biggest_mb')} MB"
            + f"；公开线共 {r.get('commits')} 个提交、{r.get('files')} 个文件 → GitHub main = {str(r.get('public'))[:10]}"
            + ("（强推）" if r.get("force") else "")
            + (f"；删除远端快照分支 {len(snaps)} 个" if snaps else ""))


# --------------------------------------------------------------------------- 自检
def _self_check() -> int:
    """自检：在临时库里走一遍建线 → 核对 → 跳空提交 → 泄漏必被拦。零网络。"""
    ok = True
    with tempfile.TemporaryDirectory(prefix="linsai-mirror-check-") as td:
        repo = Path(td) / "repo"
        repo.mkdir()
        _git(repo, "init", "-q", "-b", "main")
        _git(repo, "config", "user.name", "自检")
        _git(repo, "config", "user.email", "self-check@example.invalid")
        for rel in ("README.md", "research_topics/t/topic-card.md", "knowledge/raw/pdfs/p.pdf",
                    "tmp/v8-audit/kickoff/t/02_problem/problem.md", "memory/state.json.bak", "knowledge/wiki/note.md"):
            p = repo / rel
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text("x\n", encoding="utf-8")
        _git(repo, "add", "-A")
        _git(repo, "commit", "-q", "-m", "首提交")
        (repo / "research_topics" / "t" / "topic-card.md").write_text("改\n", encoding="utf-8")
        _git(repo, "add", "-A")
        _git(repo, "commit", "-q", "-m", "只动课题启动包")
        (repo / "README.md").write_text("y\n", encoding="utf-8")
        _git(repo, "add", "-A")
        _git(repo, "commit", "-q", "-m", "动 README")
        head = _text(repo, "rev-parse", "main")
        with tempfile.TemporaryDirectory() as w:
            res = build(repo, head, None, None, Path(w))
        if (res["created"], res["skipped"]) != (2, 1):
            print("✗ 应新建 2 个、跳过 1 个空提交", res); ok = False
        if len(_text(repo, "rev-list", res["tip"]).split()) != 2:
            print("✗ 公开线应有 2 个提交"); ok = False
        names = [x.decode() for x in _git(repo, "ls-tree", "-r", "-z", "--name-only", res["tip"]).split(b"\0") if x]
        if names != ["README.md", "knowledge/wiki/note.md"]:
            print("✗ 公开线的树应只剩 README.md", names); ok = False
        if _text(repo, "log", "-1", "--format=%s", res["tip"]) != "动 README":
            print("✗ 提交说明应原样保留"); ok = False
        verify(repo, res["tip"])
        try:
            verify(repo, head)                    # 原提交带着排除路径 → 必须被拦
            print("✗ 泄漏没有被拦住"); ok = False
        except LeakError:
            pass
        try:
            _text(repo, "rev-parse", "main")      # main 没被动
        except RuntimeError:
            print("✗ main 被动了"); ok = False
    print("✓ github_mirror 自检通过" if ok else "✗ 自检未通过")
    return 0 if ok else 1


def main(argv: Optional[List[str]] = None) -> int:
    ap = argparse.ArgumentParser(description="GitHub 公开镜像：课题启动包不进 GitHub（零 LLM）")
    ap.add_argument("--repo", default=str(PROJECT_ROOT), help="仓库路径（测试用）")
    ap.add_argument("--status", action="store_true", help="看状态")
    ap.add_argument("--online", action="store_true", help="--status 时另查 GitHub 上的 main")
    ap.add_argument("--sync", action="store_true", help="把 main 的新提交镜像到公开线并推送（快进）")
    ap.add_argument("--rebuild", action="store_true", help="从根提交重建公开线（首次、或改了排除规则之后）")
    ap.add_argument("--force-push", action="store_true", help="重建后强推（会替换 GitHub 上的 main）")
    ap.add_argument("--delete-snapshots", action="store_true", help="随本次推送删除 GitHub 上的 snapshot-* 分支")
    ap.add_argument("--install-guard", action="store_true",
                    help="只装防直推闸（不推送）；推送成功后本来就会自动装，这里用于还没推送时先把闸装上")
    ap.add_argument("--dry-run", action="store_true", help="只建线与核对，不更新 ref、不推送、不装闸、不记进度")
    ap.add_argument("--self-check", action="store_true", help="自检")
    a = ap.parse_args(argv)
    repo = Path(a.repo).resolve()
    if a.self_check:
        return _self_check()
    try:
        if a.install_guard and not a.dry_run:
            print("✓ 防直推闸已装" if install_guard(repo) else "○ 防直推闸已在")
            if not (a.sync or a.rebuild or a.status):
                return 0
        if a.install_guard and a.dry_run:
            print("○ (预览) 防直推闸" + ("已在" if guard_installed(repo) else "将装（remote.origin.pushurl 指向推不出去的地址）"))
        if a.delete_snapshots and not (a.sync or a.rebuild):
            print("✗ --delete-snapshots 要和 --sync / --rebuild 一起用")
            return 2
        if a.rebuild and not (a.force_push or a.dry_run):
            print("✗ --rebuild 生成的线与 GitHub 上的 main 不同源，推送必须加 --force-push（它会替换 GitHub 上的 main）")
            return 2
        if a.sync or a.rebuild:
            print(_one_line(mirror(repo, dry_run=a.dry_run, rebuild=a.rebuild, force_push=a.force_push,
                                   delete_snapshots=a.delete_snapshots)))
            return 0
        s = status(repo, online=a.online)
        print(f"本地 main 领先已镜像的提交：{s['lag'] if s['lag'] is not None else '（还没镜像过）'}"
              + (f"　｜　GitHub main：{str(s['github_main'])[:10]}" if s.get("github_main") else "")
              + f"　｜　公开线：{str(s['public'] or '无')[:10]}"
              + f"　｜　防直推闸：{'已装' if s['guard'] else '未装'}")
        print(s["allow"])
        return 0
    except LeakError as e:
        print(f"✗ 不推送：{e}")
        return 3
    except Exception as e:  # noqa: BLE001
        print(f"✗ github_mirror: {e}")
        return 1


if __name__ == "__main__":
    sys.exit(main())

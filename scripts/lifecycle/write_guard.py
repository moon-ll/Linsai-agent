#!/usr/bin/env python3
"""写作并发守卫（零 LLM，供 lifecycle 派活/落盘钩子调用）。

用途：
1. 派活前检查提案目录下的 `.write-lock`——锁存在且持有者不是该 job 时跳过并记录；
2. writer 落盘后登记写入日志，同一章节 10 分钟内出现 ≥2 个不同 writer 即判定冲突；
3. writer 落盘后复核历史 round-N 评审报告的版本存证哈希，不一致即把报告改名
   `*.stale-<时间戳>.md`（保留原文件，不静默覆盖）。

用法示例：
    python3 scripts/lifecycle/write_guard.py --self-check
    python3 scripts/lifecycle/write_guard.py --prop-dir research_proposals/optimizing/xxx --section content

约定：
- 所有函数 fail-open：异常由调用方捕获后继续主流程；
- 不写正文，只读正文哈希、改名旧报告、写 `05_review/.write-guard/` 下的审计文件。
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import time
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

PROJECT_ROOT = Path(__file__).parent.parent.parent

LOCK_NAME = ".write-lock"
JOURNAL_DIR = ".write-guard"
CONFLICT_WINDOW_S = 600

# 报告头存证写法（round-3 / round-4 / 首轮 round-3-provenance）
_HASH_PATTERNS = [
    re.compile(r"评前 sha256：`([0-9a-f]{64})`"),
    re.compile(r"评前 sha256:\s*`?([0-9a-f]{64})`?"),
    re.compile(r"被评文件 sha256：`([0-9a-f]{64})`"),
]


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _now_iso() -> str:
    return datetime.now().strftime("%Y-%m-%dT%H:%M:%S")


def _sections_dir(prop_dir: Path) -> Path:
    return prop_dir / "04_proposal" / "sections"


def _review_dir(prop_dir: Path) -> Path:
    return prop_dir / "05_review"


def _guard_dir(prop_dir: Path) -> Path:
    d = _review_dir(prop_dir) / JOURNAL_DIR
    d.mkdir(parents=True, exist_ok=True)
    return d


def _append_jsonl(path: Path, record: Dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "a", encoding="utf-8") as f:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")


def read_write_lock(prop_dir: Path) -> Optional[Dict[str, str]]:
    """解析 `.write-lock`：返回 {holder, frozen_at, raw}；无锁返回 None。"""
    lock = prop_dir / LOCK_NAME
    if not lock.exists():
        return None
    raw = lock.read_text(encoding="utf-8", errors="replace")
    holder = ""
    m = re.search(r"持有者[：:]\s*(.+)", raw)
    if m:
        holder = m.group(1).strip()
    m2 = re.search(r"冻结时间[：:]\s*(.+)", raw)
    return {
        "holder": holder,
        "frozen_at": m2.group(1).strip() if m2 else "",
        "raw": raw,
    }


def check_write_lock(prop_dir: Path, job_holder: str) -> Tuple[bool, str]:
    """派活前守卫：锁存在且持有者不是本 job → (False, 原因)。"""
    info = read_write_lock(prop_dir)
    if info is None:
        return True, "无写锁"
    holder = info.get("holder", "")
    if job_holder and holder and job_holder in holder:
        return True, f"写锁由本 job 持有（{holder}）"
    shown = holder or "未注明"
    return False, f"写锁存在且持有者为「{shown}」，非 {job_holder}"


def record_section_write(prop_dir: Path, section_key: str, job_holder: str,
                         lock_held_by_caller: bool = False) -> Dict[str, Any]:
    """登记一次 writer 落盘；同一章节 10 分钟内 ≥2 个不同写入者 → conflict=True。"""
    section_path = _sections_dir(prop_dir) / f"{section_key}.md"
    sha = _sha256(section_path) if section_path.exists() else ""
    now = time.time()
    journal_path = _guard_dir(prop_dir) / "writes.jsonl"
    record = {
        "ts": _now_iso(),
        "epoch": round(now, 3),
        "section": section_key,
        "holder": job_holder,
        "sha256": sha,
        "lock_held_by_caller": bool(lock_held_by_caller),
    }
    _append_jsonl(journal_path, record)

    recent: List[Dict[str, Any]] = []
    if journal_path.exists():
        for line in journal_path.read_text(encoding="utf-8").splitlines():
            try:
                item = json.loads(line)
            except Exception:
                continue
            if item.get("section") != section_key:
                continue
            if now - float(item.get("epoch", 0)) <= CONFLICT_WINDOW_S:
                recent.append(item)

    holders = {i.get("holder", "") for i in recent if i.get("holder")}
    conflict = len(holders) >= 2
    if conflict:
        reason = (
            f"同一章节 {section_key} 在 {CONFLICT_WINDOW_S}s 内出现 {len(holders)} 个 "
            f"写入者：{', '.join(sorted(holders))}"
        )
        _append_jsonl(
            _guard_dir(prop_dir) / "conflicts.jsonl",
            {"ts": _now_iso(), "section": section_key, "holders": sorted(holders),
             "reason": reason},
        )
        return {"sha256": sha, "conflict": True, "reason": reason,
                "recent_writers": len(holders)}
    return {"sha256": sha, "conflict": False, "reason": "", "recent_writers": len(holders)}


def _report_hashes(report_path: Path) -> List[str]:
    try:
        text = report_path.read_text(encoding="utf-8", errors="replace")
    except Exception:
        return []
    found: List[str] = []
    for pat in _HASH_PATTERNS:
        for m in pat.finditer(text):
            if m.group(1) not in found:
                found.append(m.group(1))
    return found


def mark_stale_reports(prop_dir: Path, section_key: str,
                       current_sha: Optional[str] = None) -> Dict[str, Any]:
    """复核 critic-round-* 报告存证哈希；不一致则改名 stale（不删除、不覆盖）。"""
    section_path = _sections_dir(prop_dir) / f"{section_key}.md"
    if not section_path.exists():
        return {"checked": 0, "stale": []}
    cur = current_sha or _sha256(section_path)
    review = _review_dir(prop_dir)
    stale: List[str] = []
    checked = 0
    for rp in sorted(review.glob(f"critic-round-*-{section_key}.md")):
        hashes = _report_hashes(rp)
        if not hashes:
            continue
        checked += 1
        # 报告存证里可能同时有评前/评后两枚哈希，任一与当前一致即视为同一版本
        if cur in hashes:
            continue
        ts = datetime.now().strftime("%Y%m%d-%H%M%S")
        target = rp.with_name(f"{rp.stem}.stale-{ts}.md")
        rp.rename(target)
        stale.append(target.name)
        _append_jsonl(
            _guard_dir(prop_dir) / "stale-reports.jsonl",
            {"ts": _now_iso(), "section": section_key,
             "report": rp.name, "renamed_to": target.name,
             "report_sha256": hashes, "current_sha256": cur},
        )
    return {"checked": checked, "stale": stale}


def _self_check() -> bool:
    import tempfile
    ok = True
    with tempfile.TemporaryDirectory() as td:
        prop = Path(td) / "prop"
        (prop / "04_proposal" / "sections").mkdir(parents=True)
        (prop / "05_review").mkdir(parents=True)
        section = prop / "04_proposal" / "sections" / "content.md"
        section.write_text("正文 A", encoding="utf-8")
        ok &= check_write_lock(prop, "job:j1")[0]

        (prop / LOCK_NAME).write_text("- 持有者：TraeCode 会话\n", encoding="utf-8")
        ok &= check_write_lock(prop, "job:j1")[0] is False
        ok &= check_write_lock(prop, "job:j1")[1].startswith("写锁存在")
        ok &= check_write_lock(prop, "TraeCode 会话")[0]

        sha1 = _sha256(section)
        (prop / LOCK_NAME).unlink()
        r1 = record_section_write(prop, "content", "job:j1")
        ok &= r1["conflict"] is False
        r2 = record_section_write(prop, "content", "job:j2")
        ok &= r2["conflict"] is True

        report = prop / "05_review" / "critic-round-4-content.md"
        report.write_text(
            "<!-- round-4-sha256 -->\n- 评前 sha256：`" + sha1 + "`\n", encoding="utf-8")
        res = mark_stale_reports(prop, "content")
        ok &= res["stale"] == []
        section.write_text("正文 B", encoding="utf-8")
        res2 = mark_stale_reports(prop, "content")
        ok &= len(res2["stale"]) == 1
        ok &= (not report.exists()) and (prop / "05_review" / res2["stale"][0]).exists()
    print("✓ write_guard self-check passed" if ok else "✗ write_guard self-check failed")
    return ok


def main() -> int:
    ap = argparse.ArgumentParser(description="写作并发守卫（自检/只读查询）")
    ap.add_argument("--self-check", action="store_true", help="运行内置自检")
    ap.add_argument("--prop-dir", help="提案目录（只读查询）")
    ap.add_argument("--section", help="章节键，如 content")
    args = ap.parse_args()
    if args.self_check:
        return 0 if _self_check() else 1
    if args.prop_dir:
        prop = Path(args.prop_dir)
        if not prop.is_absolute():
            prop = PROJECT_ROOT / prop
        info = read_write_lock(prop)
        print(json.dumps({"write_lock": info and {k: info[k] for k in ("holder", "frozen_at")}},
                         ensure_ascii=False, indent=2))
        if args.section:
            print(json.dumps(mark_stale_reports(prop, args.section), ensure_ascii=False, indent=2))
        return 0
    ap.print_help()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

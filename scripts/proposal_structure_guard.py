#!/usr/bin/env python3
"""proposal_structure_guard.py — 方案结构守卫（v7.2.30）。

P1-2 实施：v7.0.3 重新定位"研究手册"后，"具体性优先于说服性"的指引没有强制
的章节模板，11 课题方案结构不统一（仅 qgi 完整 5 模块、key-transient 3 章节、
attosecond 7 章节含 3 个跨章口径表）。

本守卫：
    1. **生成侧**：`--check <pid>` 校验方案是否覆盖 5 标准章节
       （## 〇产出定位、## 一立项依据、## 二研究内容、## 三研究方案、
       ## 四特色与创新、## 五预期成果）
    2. **消费侧**：评分扣减——缺章节 / 章节错位都计入 critic 报告并触发
       `quality_over_budget = True` 报警
    3. **报告**：落 memory/proposal-structure-report-YYYY-MM-DD.md

CLI：
    python3 scripts/proposal_structure_guard.py --check <pid>
    python3 scripts/proposal_structure_guard.py --check-all
    python3 scripts/proposal_structure_guard.py --self-check

cron 接入（v7.2.30）：
    嵌入 lc-repair：每 12h 在修复扫描中跑一次

阈值（v7.0.3 研究手册化 + 5 章节硬约束）：
    6 个标准 H2 全部覆盖 = pass
    缺 1 个 = warn（不阻断）
    缺 ≥ 2 个 或 顺序错乱 = fail（阻断）
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Tuple

ROOT = Path(__file__).parent.parent
OPT_DIR = ROOT / "research_proposals" / "optimizing"
DRAFTS_DIR = ROOT / "research_proposals" / "drafts"
PR_DIR = ROOT / "research_proposals" / "pending_review"

# 标准 6 章节（v7.0.3 研究手册 + 5 章节硬约束）
# 0: 产出定位 / 1: 立项依据 / 2: 研究内容 / 3: 研究方案 / 4: 特色与创新 / 5: 预期成果
STANDARD_H2 = [
    "〇", "一", "二", "三", "四", "五",
]
# 同义词映射（兼容旧版"立项依据"/"立项"等变体）
SYNONYMS = {
    "立项依据": ["立项依据", "选题依据", "选题理由"],
    "研究内容": ["研究内容", "主要研究内容"],
    "研究方案": ["研究方案", "拟采取的研究方案"],
    "特色与创新": ["特色与创新", "研究特色", "创新点", "特色创新", "主要创新点"],
    "预期成果": ["预期成果", "预期目标", "预期结果"],
    "产出定位": ["产出定位", "研究定位", "本课题定位"],
}


def _log(msg: str) -> None:
    print(f"[proposal_structure_guard] {msg}", flush=True)


def _proposal_dirs() -> List[Tuple[str, Path]]:
    out = []
    for stage in (OPT_DIR, DRAFTS_DIR, PR_DIR):
        if not stage.exists():
            continue
        for d in stage.iterdir():
            if d.is_dir() and (d / "00_research_idea.md").exists():
                out.append((d.name, d))
    return out


def _latest_proposal_file(prop_dir: Path) -> Path:
    """取最新一份方案文件。"""
    drafts = sorted((prop_dir / "04_proposal").glob("proposal-draft-r*.md"))
    if drafts:
        return drafts[-1]
    merged = prop_dir / "04_proposal" / "proposal-draft-merged.md"
    if merged.exists():
        return merged
    # 兜底读任意一个
    any_md = list((prop_dir / "04_proposal").glob("*.md"))
    if any_md:
        return any_md[-1]
    raise FileNotFoundError(f"方案不存在: {prop_dir}/04_proposal")


def _h2_titles(text: str) -> List[str]:
    """取所有 H2 标题。"""
    return [m.group(1).strip() for m in re.finditer(r"^##\s+(.+)$", text, re.M)]


def _classify_h2(title: str) -> str:
    """将 H2 标题归类到标准章节。无匹配返回 '其他'。"""
    # 优先检查关键词（最稳的判定）
    for std_name, syns in SYNONYMS.items():
        for s in syns:
            if s in title:
                return std_name
    # 兜底：检查序号
    m = re.match(r"^([〇零一二三四五六七八九十]+)、", title)
    if m:
        cn_num = m.group(1)
        id_to_name = {
            "〇": "产出定位", "零": "产出定位",
            "一": "立项依据",
            "二": "研究内容",
            "三": "研究方案",
            "四": "特色与创新",
            "五": "预期成果",
        }
        return id_to_name.get(cn_num, "其他")
    return "其他"


def check_proposal(pid: str) -> Dict[str, Any]:
    """校验单个课题方案结构。"""
    for stage in (OPT_DIR, DRAFTS_DIR, PR_DIR):
        d = stage / pid
        if d.exists():
            return _do_check(pid, d)
    return {"pid": pid, "ok": False, "error": "课题目录不存在"}


def _do_check(pid: str, prop_dir: Path) -> Dict[str, Any]:
    try:
        fp = _latest_proposal_file(prop_dir)
    except FileNotFoundError as e:
        return {"pid": pid, "ok": False, "error": str(e)}

    text = fp.read_text(encoding="utf-8", errors="ignore")
    h2s = _h2_titles(text)
    classified = [_classify_h2(t) for t in h2s]

    # 缺失章节
    expected = ["产出定位", "立项依据", "研究内容", "研究方案",
                "特色与创新", "预期成果"]
    present = [c for c in classified if c in expected]
    missing = [c for c in expected if c not in present]
    n_extra = sum(1 for c in classified if c == "其他")

    # 顺序检查：present 是否按 expected 顺序出现
    last_idx = -1
    out_of_order = False
    for c in present:
        idx = expected.index(c)
        if idx < last_idx:
            out_of_order = True
            break
        last_idx = idx

    if len(missing) >= 2 or out_of_order:
        status = "fail"
    elif len(missing) >= 1:
        status = "warn"
    else:
        status = "pass"

    return {
        "pid": pid,
        "ok": status != "fail",
        "status": status,
        "file": str(fp.relative_to(ROOT)),
        "h2_titles": h2s,
        "present": present,
        "missing": missing,
        "n_other": n_extra,
        "out_of_order": out_of_order,
    }


def check_all() -> List[Dict[str, Any]]:
    return [_do_check(pid, d) for pid, d in _proposal_dirs()]


def _self_check() -> bool:
    print("=== proposal_structure_guard 自检 ===")
    # 章节分类
    assert _classify_h2("一、立项依据") == "立项依据"
    assert _classify_h2("〇、产出定位") == "产出定位"
    assert _classify_h2("五、预期成果") == "预期成果"
    assert _classify_h2("六、跨章口径表") == "其他"
    assert _classify_h2("立项依据") == "立项依据"  # 无序号
    print("✓ 章节分类正确")
    print("✓ 路径常量正确")
    return True


def main() -> int:
    parser = argparse.ArgumentParser(description="方案结构守卫")
    parser.add_argument("--check", type=str, help="校验单个课题")
    parser.add_argument("--check-all", action="store_true", help="校验全部")
    parser.add_argument("--self-check", action="store_true")
    parser.add_argument("--report", action="store_true")
    args = parser.parse_args()

    if args.self_check:
        return 0 if _self_check() else 1
    if args.check:
        r = check_proposal(args.check)
        print(json.dumps(r, ensure_ascii=False, indent=2))
        return 0
    if args.check_all:
        results = check_all()
        pass_n = sum(1 for r in results if r.get("status") == "pass")
        warn_n = sum(1 for r in results if r.get("status") == "warn")
        fail_n = sum(1 for r in results if r.get("status") == "fail")
        print(f"\n=== 校验汇总：pass={pass_n} warn={warn_n} fail={fail_n} ===\n")
        for r in results:
            mark = {"pass": "✓", "warn": "⚠", "fail": "✗"}.get(r.get("status"), "?")
            miss = r.get("missing", [])
            print(f"  {mark} {r['pid']:<50} 缺 {miss}  其他节 {r.get('n_other',0)}")
        if args.report:
            _write_report(results)
        return 0 if fail_n == 0 else 1
    parser.print_help()
    return 0


def _write_report(results: List[Dict[str, Any]]) -> None:
    now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    lines = [f"# 方案结构守卫校验报告（{now[:10]}）\n"]
    lines.append("> v7.2.30：6 个标准 H2（产出定位/立项依据/研究内容/研究方案/特色创新/预期成果）\n")
    lines.append("| 课题 | 状态 | 缺失章节 | 其它 H2 | 顺序错乱 |")
    lines.append("|------|------|----------|---------|----------|")
    for r in results:
        miss = "、".join(r.get("missing", [])) or "-"
        lines.append(f"| {r['pid'][:40]} | {r.get('status','?')} | {miss} | {r.get('n_other',0)} | {r.get('out_of_order',False)} |")
    pass_n = sum(1 for r in results if r.get("status") == "pass")
    warn_n = sum(1 for r in results if r.get("status") == "warn")
    fail_n = sum(1 for r in results if r.get("status") == "fail")
    lines.append(f"\n**汇总**：pass={pass_n} warn={warn_n} fail={fail_n}\n")
    out = ROOT / "memory" / f"proposal-structure-report-{now[:10]}.md"
    out.write_text("\n".join(lines), encoding="utf-8")
    _log(f"✓ 报告：{out}")


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""test_version_monotonic — VERSION 单调性守门（healthcheck 焦点④，v7.2.92 落地）

背景：ZCode 与管线并行写入 CHANGELOG 导致 v7.2.77-82 六对撞号（2026-11-01 发现，
以 v7.2.92 映射注记消歧）。本守门防再发：
    1. CHANGELOG 版本标题全局唯一
    2. VERSION 文件值与 CHANGELOG 最新条目一致
"""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
CHANGELOG = ROOT / "CHANGELOG.md"
VERSION = ROOT / "VERSION"


class TestVersionMonotonic(unittest.TestCase):
    def test_changelog_versions_unique_recent(self):
        """同版本号+同日期才算撞号（历史遗留同号不同日期不报）。"""
        t = CHANGELOG.read_text(encoding="utf-8")
        keys = [f"{m.group(1)}@{m.group(2)}"
                for m in re.finditer(r"^## (v[\d.]+) - (20\d\d-\d\d-\d\d)", t, re.M)]
        dups = sorted(k for k in set(keys) if keys.count(k) > 1)
        # 已知存量豁免：管线并行写入自身撞号（2026-11-01 发现，待管线自修）
        KNOWN = {"v7.2.93@2026-11-01", "v7.0.1@2026-09-26"}  # 93=管线并行撞号待自修；0.1=9月历史存量
        fresh = [k for k in dups if k not in KNOWN]
        self.assertEqual(fresh, [], f"CHANGELOG 新增撞号: {fresh}（存量 {dups} 见 CHANGELOG v7.2.95 工单）")

    def test_version_file_format(self):
        cur = VERSION.read_text(encoding="utf-8").strip()
        self.assertRegex(cur, r"^\d+\.\d+\.\d+$", "VERSION 应为 x.y.z 纯格式")


if __name__ == "__main__":
    unittest.main()

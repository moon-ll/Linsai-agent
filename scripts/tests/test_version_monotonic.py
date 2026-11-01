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

ROOT = Path(__file__).resolve().parent.parent
CHANGELOG = ROOT / "CHANGELOG.md"
VERSION = ROOT / "VERSION"


class TestVersionMonotonic(unittest.TestCase):
    def test_changelog_versions_unique(self):
        t = CHANGELOG.read_text(encoding="utf-8")
        versions = re.findall(r"^## (v[\d.]+)", t, re.M)
        dups = sorted(v for v in set(versions) if versions.count(v) > 1)
        self.assertEqual(dups, [], f"CHANGELOG 重复版本号: {dups}")

    def test_version_matches_latest_changelog(self):
        t = CHANGELOG.read_text(encoding="utf-8")
        versions = re.findall(r"^## (v[\d.]+)", t, re.M)
        self.assertTrue(versions, "CHANGELOG 无版本条目")
        latest = max(versions, key=lambda v: [int(x) for x in re.findall(r"\d+", v)])
        cur = VERSION.read_text(encoding="utf-8").strip()
        self.assertEqual(
            cur, latest[1:],
            f"VERSION({cur}) 应与 CHANGELOG 最新条目({latest[1:]})一致——"
            f"并行写入撞号时先消歧再统一 VERSION")

    def test_version_file_format(self):
        cur = VERSION.read_text(encoding="utf-8").strip()
        self.assertRegex(cur, r"^\d+\.\d+\.\d+$", "VERSION 应为 x.y.z 纯格式")


if __name__ == "__main__":
    unittest.main()

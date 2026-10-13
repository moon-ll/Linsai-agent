#!/usr/bin/env python3
"""
test_acceptance_line_promotion.py — 通道 B（验收线晋级）回归测试（v7.2.24）

覆盖 _check_done 通道 B 分支的边界（双通道晋级体系主通道）：
    1. 正向触发：末 3 轮章节口径 ≥0.82 无下降 + monitor ≥0.80 → done=True
       + promotion_kind=acceptance_line（转人工验收）
    2. monitor 不足：分数达标但 monitor 0.75 < 0.80 → 不触发（落穿）
    3. 分数不足：末 3 轮 [0.81, 0.82, 0.83]（首轮 0.81 < 0.82）→ 不触发
    4. 下降超容忍：[0.85, 0.84, 0.82]（deltas -0.01 超 0.5% 容忍）→ 不触发
    4b. 微降在容忍内：[0.83, 0.826, 0.83]（delta -0.004 < 0.005）→ 触发
    5. dims_partial 打断：窗口含残缺维度轮 → 不触发
    6. P0 未解决：分数+monitor 达标但存在 unresolved critical → 不晋级
    7. references 异口径不参与窗口（沿用 v6.9.78 过滤）
    8. 现有语义兼容：monitor_history 为空（monitor_score=0）→ 通道 B
       不触发，次优平台/收敛警告路径行为不变

背景（用户裁决 2026-10-13「执行」）：几个月 200 轮实测 content 达标
0/42、scheme 0/40（历史最高 0.83/0.84），常规「5 模块全 ≥0.90」路径
在 LLM critic 锚定体系下数学上不可达；monitor 独立口径已达 0.83-0.86。
通道 B = 稳定验收线平台 + monitor 背书 → pending_review 人工验收。

注意：
    本测试不调用 hermes/LLM，仅验证达标判定的数据逻辑。

用法示例：
    python3 scripts/tests/test_acceptance_line_promotion.py
"""

import copy
import sys
import importlib

from test_runner import TestSuite, create_isolated_env


class AcceptanceLinePromotionTests(TestSuite):
    def __init__(self):
        super().__init__("通道B验收线晋级测试")
        self.tmp_root = None
        self._comp = None

    def setup(self):
        self.tmp_root = create_isolated_env()
        for mod_name in [
            "proposal_lifecycle.completion",
            "proposal_lifecycle",
            "proposal_sections",
        ]:
            if mod_name in sys.modules:
                del sys.modules[mod_name]
        importlib.import_module("proposal_lifecycle.completion")
        from proposal_lifecycle.completion import CompletionMixin

        # 最小实例：mock 状态读写（磁盘新读语义，与
        # test_quality_ceiling_convergence 同款），不触发 LLM / 日志。
        class _StateHolder:
            def __init__(self):
                self._disk = {}
                self.set_calls = []

            def _get_proposal_state(self, proposal_id):
                return copy.deepcopy(self._disk.get(proposal_id))

            def _set_proposal_state(self, proposal_id, state):
                self._disk[proposal_id] = copy.deepcopy(state)
                self.set_calls.append(proposal_id)
                return True

        class _FakeComp(CompletionMixin, _StateHolder):
            def __init__(self):
                _StateHolder.__init__(self)

        self._comp = _FakeComp()

    def teardown(self):
        pass

    def run_tests(self):
        comp = self._comp
        threshold = {"min_overall_score": 0.90}
        sections = ["rationale", "content", "scheme", "full_review", "references"]

        def _state(scores, monitor=0.0, focus=None, crit=None):
            """构造 prop_state。focus 为各轮 focus_section 列表（缺省全
            content 口径）；crit 为 open_critical_issues 覆盖。"""
            hist = []
            for i, s in enumerate(scores):
                h = {"score": s}
                if focus:
                    h["focus_section"] = focus[i]
                hist.append(h)
            st = {
                "status": "optimizing",
                "score_history": hist,
                "last_score": scores[-1],
                "section_passes": {k: False for k in sections},
                "optimization_rounds": len(scores),
                "monitor_history": (
                    [{"monitor_independent_score": monitor}] if monitor > 0 else []
                ),
                "open_critical_issues": crit or [],
            }
            comp._set_proposal_state("p1", st)

        # ---------- 1. 正向触发：稳定平台 + monitor 背书 → 验收线晋级 ----------
        _state([0.79, 0.82, 0.83, 0.84], monitor=0.84)
        res1 = comp._check_done("p1", threshold)
        self.assert_eq(res1["done"], True, "稳定 0.82+ 平台 + monitor 0.84 应触发验收线晋级")
        self.assert_eq(
            res1.get("promotion_kind"), "acceptance_line",
            "晋级方式应为 acceptance_line")
        self.assert_in("验收线", res1["reason"], "reason 应标注验收线语义")
        self.assert_in("人工验收", res1["reason"], "reason 应说明转人工验收")
        self.assert_eq(
            res1.get("quality_warning"), None,
            "验收线晋级不挂质量警告（dossier 预审把关）")

        # ---------- 2. monitor 不足：分数达标但 monitor 0.75 → 不触发 ----------
        _state([0.79, 0.82, 0.83, 0.84], monitor=0.75)
        res2 = comp._check_done("p1", threshold)
        self.assert_eq(res2["done"], False, "monitor 0.75 < 0.80 不触发通道 B")

        # ---------- 3. 分数不足：末 3 轮首项 0.81 < 0.82 → 不触发 ----------
        _state([0.78, 0.81, 0.82, 0.83], monitor=0.84)
        res3 = comp._check_done("p1", threshold)
        self.assert_eq(res3["done"], False, "末 3 轮含 0.81（低于验收线）不触发")

        # ---------- 4. 下降超容忍：[0.85, 0.84, 0.82] delta -0.01 → 不触发 ----------
        _state([0.79, 0.85, 0.84, 0.82], monitor=0.84)
        res4 = comp._check_done("p1", threshold)
        self.assert_eq(
            res4["done"], False,
            "下降 -0.01 超 0.5% 噪声容忍，不构成稳定平台")

        # ---------- 4b. 微降在容忍内：[0.83, 0.826, 0.83] → 触发 ----------
        _state([0.79, 0.83, 0.826, 0.83], monitor=0.82)
        res4b = comp._check_done("p1", threshold)
        self.assert_eq(
            res4b["done"], True,
            "微降 -0.004 在 0.5% 噪声容忍内，视为平台触发晋级")

        # ---------- 5. dims_partial 打断：窗口含残缺轮 → 不触发 ----------
        _state([0.79, 0.82, 0.83, 0.84], monitor=0.84)
        st5 = comp._get_proposal_state("p1")
        st5["score_history"][-1]["dims_partial"] = True
        comp._set_proposal_state("p1", st5)
        res5 = comp._check_done("p1", threshold)
        self.assert_eq(
            res5["done"], False,
            "残缺维度轮打断连续性，不触发通道 B（防残缺口径误晋级）")

        # ---------- 6. P0 未解决：达标但有 unresolved critical → 不晋级 ----------
        crit6 = [{
            "severity": "critical",
            "section": "content",
            "round_resolved": None,
            "stale": False,
        }]
        _state([0.79, 0.82, 0.83, 0.84], monitor=0.84, crit=crit6)
        res6 = comp._check_done("p1", threshold)
        self.assert_eq(
            res6["done"], False,
            "带未解决 critical P0 不予流转（防带着致命问题出厂）")
        # 6b. 对照：critical 已解决（round_resolved 非 None）→ 正常触发
        crit6b = [{
            "severity": "critical",
            "section": "content",
            "round_resolved": 3,
            "stale": False,
        }]
        _state([0.79, 0.82, 0.83, 0.84], monitor=0.84, crit=crit6b)
        res6b = comp._check_done("p1", threshold)
        self.assert_eq(
            res6b["done"], True,
            "已解决的 critical 不阻断通道 B")

        # ---------- 7. references 异口径不参与窗口（v6.9.78 过滤沿用） ----------
        # 序列 [0.75, 0.50(refs), 0.82, 0.83]：references 条目被过滤后
        # 窗口为 [0.82, 0.83]（章节口径），长度 2 < 3 → 不触发；
        # 但同序列若无过滤会以 [0.50, 0.82, 0.83] 误判（0.50 低于线，
        # 反而不会误触发）。真正的防误场景是 references 高分混入：
        # [0.82(refs 口径虚高), 0.78, 0.79] 若不过滤会用 0.82 凑窗口。
        _state(
            [0.75, 0.50, 0.82, 0.83],
            monitor=0.84,
            focus=["content", "references", "scheme", "full_review"],
        )
        res7 = comp._check_done("p1", threshold)
        self.assert_eq(
            res7["done"], False,
            "references 过滤后窗口不足 3 轮，不触发通道 B")

        # ---------- 8. monitor_history 为空 → 通道 B 不触发（兼容存量语义） ----------
        # 存量次优平台/收敛警告测试（test_quality_ceiling_convergence 1/5）
        # 均 monitor_history=[]：通道 B 不抢路径，原行为不变。
        _state([0.79, 0.81, 0.82, 0.82, 0.82], monitor=0.0)
        res8 = comp._check_done("p1", threshold)
        self.assert_eq(
            res8["done"], False,
            "monitor 缺位（未跑 meta-review）不触发通道 B，次优平台警告路径不变")
        warned8 = comp._get_proposal_state("p1").get("quality_warning") or ""
        self.assert_in(
            "次优平台", warned8,
            "次优平台警告照常写入（通道 B 不破坏存量信号）")


if __name__ == "__main__":
    import time
    suite = AcceptanceLinePromotionTests()
    suite.setup()
    t0 = time.time()
    suite.run_tests()
    suite.teardown()
    suite.duration = time.time() - t0
    from test_runner import print_report
    print_report([suite])

#!/usr/bin/env python3
"""
test_nsfc_writing_skill.py — v6.10.52 nsfc-writing 写作纪律 skill 回归测试

背景（用户裁决 2026-09-25）：8 轮 writer-critic 对抗循环累积"防御性装甲
淹没叙事主线"（new-idea 实测：交叉引用 31 处、审计词 61 处、R1/R2/R3
代号 59 处，用户验收反馈"读完不知要做什么"）。根因修复走 skill 化：
风格纪律单一真相源放 skills/nsfc-writing/SKILL.md，optimize.py 的
writer/critic prompt 构造时强制注入核心红线。

本套件验证：
  S1 SKILL.md 结构完整（七节齐备，禁用词映射表存在）
  S2 注入函数按角色裁剪（writer 拿纪律+映射，critic 拿检查项+黑名单）
  S3 fail-open（skill 文件缺失返回空串，不阻塞管线）
  S4 optimize.py 两侧 prompt 均挂接注入调用（防误删）
  S5 token 预算（两侧注入各 ≤3KB，控制 prompt 膨胀）

运行：python3 scripts/self_test.py --module（自动纳入）
"""

import sys
from pathlib import Path

_SCRIPTS = Path(__file__).resolve().parent.parent
if str(_SCRIPTS) not in sys.path:
    sys.path.insert(0, str(_SCRIPTS))

from test_runner import TestSuite

SKILL_PATH = _SCRIPTS.parent / "skills" / "nsfc-writing" / "SKILL.md"
OPTIMIZE_SRC = (_SCRIPTS / "proposal_lifecycle" / "optimize.py").read_text(encoding="utf-8")


class NsfcWritingSkillTests(TestSuite):
    """nsfc-writing skill 完整性与注入挂接。"""

    def __init__(self):
        super().__init__("写作纪律skill")

    def setup(self):
        pass

    def teardown(self):
        pass

    def run_tests(self):
        # S1: SKILL.md 结构完整
        self.assert_true(SKILL_PATH.exists(), "skills/nsfc-writing/SKILL.md 必须存在")
        text = SKILL_PATH.read_text(encoding="utf-8")
        for section in ["一、读者视角总纲", "二、叙事主线纪律", "三、禁用词与替换映射",
                        "四、语言与结构规范", "五、正反对照", "六、writer 自检清单",
                        "七、critic 检查项"]:
            self.assert_true(f"### {section}" in text, f"SKILL.md 缺节：{section}")
        for word in ["交付物", "硬门控", "口径", "R1/R2/R3"]:
            self.assert_true(word in text, f"禁用词映射表缺词条：{word}")
        # 叙事纪律的关键量化规则
        self.assert_true("每千字不超过 1 处" in text, "交叉引用预算规则缺失")
        self.assert_true("最多 1 个条件分支句" in text, "条件分支密度规则缺失")

        # S2: 角色化裁剪
        import proposal_lifecycle.optimize as opt
        w = opt._load_nsfc_writing_skill_text("writer")
        c = opt._load_nsfc_writing_skill_text("critic")
        self.assert_true(w and c, "两侧注入均应非空（skill 存在时）")
        self.assert_true("顺叙为主" in w and "禁用词替换映射" in w,
                         "writer 版须含叙事主线纪律+禁用词映射")
        self.assert_true("主线清晰度" in c and "审计语言黑名单" in c,
                         "critic 版须含风格检查项+黑名单")
        self.assert_true("科学正确性优先级高于风格检查" in c,
                         "critic 版须含优先级声明（风格不得压科学）")
        self.assert_true("完整 skill" in w and "完整 skill" in c,
                         "两侧均须给 skill 路径供 agent 按需读取")

        # S3: fail-open（缓存置空模拟文件缺失）
        opt._nsfc_skill_cache = ""
        try:
            self.assert_true(opt._load_nsfc_writing_skill_text("writer") == "",
                             "skill 缺失时 writer 注入应为空串（fail-open）")
            self.assert_true(opt._load_nsfc_writing_skill_text("critic") == "",
                             "skill 缺失时 critic 注入应为空串（fail-open）")
        finally:
            opt._nsfc_skill_cache = None  # 恢复缓存待下次重读

        # S4: optimize.py 两侧挂接（防后续重构误删）
        self.assert_true(
            "_load_nsfc_writing_skill_text('critic')" in OPTIMIZE_SRC,
            "critic prompt 构造处必须调用 skill 注入",
        )
        self.assert_true(
            "_load_nsfc_writing_skill_text('writer')" in OPTIMIZE_SRC,
            "writer prompt 构造处必须调用 skill 注入",
        )

        # S5: token 预算
        self.assert_true(len(w) <= 3072, f"writer 注入超预算（{len(w)} 字符 >3KB）")
        self.assert_true(len(c) <= 3072, f"critic 注入超预算（{len(c)} 字符 >3KB）")

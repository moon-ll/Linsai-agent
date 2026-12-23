# -*- coding: utf-8 -*-
"""课题启动包管线（v8）——常量与路径。

v8.0.0 架构（用户裁决 2026-11-16）：全自动化产出的目标定位为课题启动包
（proposal）——文献阅读发掘科学问题 → 单遍深度研究探索方案 → 整合参考文献
与课题报告。设计文档：docs/WORKBENCH-ARCHITECTURE.md。

用法示例：
    from topic_pipeline.constants import TOPICS_ROOT, STAGES
"""
from __future__ import annotations

import os
from pathlib import Path

PROJECT_ROOT = Path(__file__).parent.parent.parent

# 数据域根目录（测试可用 LINSAI_TOPICS_ROOT 环境变量重定向到临时目录）
TOPICS_ROOT = Path(os.environ.get("LINSAI_TOPICS_ROOT") or (PROJECT_ROOT / "research_topics"))

# v8 五阶段 + 否决台账（阶段即目录，状态由目录位置承载）
STAGES = ("questions", "kickoff", "ready", "active", "archive")
REJECTED_DIRNAME = "_rejected-questions"
AUDIT_DIRNAME = "_audit"

STATE_FILE = TOPICS_ROOT / "_topics.json"

# 项目类型前缀（命名规则沿用 v6.5.4：{scope}-{slug}-{YYYYMMDD}）
SCOPE_SHORT = ("general", "key", "major")

# ---------------------------------------------------------------------------
# 验收标准参数（docs/WORKBENCH-ARCHITECTURE.md §4）
# ---------------------------------------------------------------------------
#: v9.0.34（用户裁决 2026-12-23「提产提质的建议全部直接上」）：文献下限 8 → 15、近 24 个月 3 → 5。
#: 依据是实引文献在逐月变薄——达标包的中位数 11 月 23 篇、12 月 15 篇，最近五个包只有 10–12 篇，
#: 贴着旧下限 8。背景调研是新颖性对照与方案参数出处的来源，文献太薄这两处就没根。
#: 存量包按新规则复判不达标的，用 `--repair all` 重做背景调研（只重研 B1）。
A1_MIN_SOURCES = 15         # A1 背景调研：文献笔记/知识卡 ≥ 15 篇
A1_MIN_RECENT = 5           # A1：近 24 个月文献 ≥ 5 篇
A1_RECENT_MONTHS = 24
A2_NOVELTY_THRESHOLD = 0.50  # A2：与既有课题相似度上限（2-gram Jaccard）
A3_MIN_STEPS = 3            # A3：方案分解 ≥ 3 个步骤
G1_REPORT_MAX_CHARS = 8000  # G1：课题报告正文上限
G2_MIN_WIKILINKS = 5        # G2：报告内 KB wikilink 下限

# ---------------------------------------------------------------------------
# A4 加严口径（v8.0.159）
# ---------------------------------------------------------------------------
# A4 原判据「报告引用键与 bib 对得上」在「无引用则不卡」分支下对 v7 迁移包
# 全部失效（15/17 包 cited=0 直接放行，644 条 bib 条目实际零引用）。
# v8.0.159 改为双向硬门：
#   ① 正向：正文引用标记必须全部解析到 bib 条目（不得有悬空标记）
#   ② 反向：bib 条目必须被正文实际引用（未被引用的库存条目不得算通过）
# 覆盖率阈值按实测校准：v8 原生包（NSDR 96%、attosecond 84%）轻松达标，
# v7 迁移包普遍 5%–48% → 会被如实标记为待补齐，走自动化补齐流程。
A4_MIN_CITED_RATIO = 0.60   # A4：正文引用覆盖率下限（被引 bib 条目 / bib 总条目）
A4_MAX_DANGLING = 0         # A4：悬空引用标记上限（正文引用必须全部可解析）

# ---------------------------------------------------------------------------
# v8.0.191 收紧（具备开工的完整信息：问题准确清晰、意义明确、研究对象具体、
# 方案可操作、方法完整可复现且有文献支撑）。阈值按 2026-11-29 对 22 个达标包
# 的实证普查校准（意义节最短 1923 字 / 判定路径 20/22 / 每步方法锚点 17/22 /
# 量化判据 17/22）——真实好包自然过，空壳拦得住。
# ---------------------------------------------------------------------------
A2_MEANING_MIN_CHARS = 300  # A2：「为什么是这个问题」意义节最小字数（去空白后）
A2_OBJECT_MIN_CHARS = 80    # A2：显式「研究对象与范围」节最小字数（陈述带判定路径时可不设节）
A3_CALIB_MIN_ROWS = 3       # A3：判据口径表的量化行下限（步骤把判据委托给口径表时）
A5_METHOD_ANCHOR_PER_STEP = 1  # A5：每步「方法」要素至少 1 个文献锚点（[ref:] 或 [[KB 页]]）
# v8.0.197：读者=学生+辅助 agent——「产出可被学生/agent 继续推进的课题」（用户核心需求）
A6_EXPECTED_MIN_CHARS = 300   # A6：报告「预期结果」节最小字数（去空白后）
A6_QUANT_REQUIRED = True      # A6：预期须量化（数字+比较/显著性标记）
A7_MIN_ROUTE_REFS = 3         # A7：启动阅读路线三组合计实引下限
A7_GROUPS = ("背景入门|背景文献|入门文献", "方法与实现|方法文献|核心方法",
             "结果分析|结果对照|分析与对照")

# v8.0.208（用户裁决 2026-12-03「方案整体不超过 8 千字」）：方案正文上限。此前方案实测 2.8–6.7 万字（不含空白），
# 出口仲裁只能看约 5–10% 的节选；限在 8 千字内，仲裁审全文。细节不写进方案，用文献与知识库页指向素材。
G3_SCHEME_MAX_CHARS = 8000
# 出口前仲裁退回后的自动修复（带意见重研方案）累计次数上限：修满仍不过 → needs_human 等人裁决
# （workbench.json 的 arbitral_repair_limit 可覆盖）。机械缺口是补 2 次，这里给 3 次——2026-12-01/02
# 实测存量包从 weak/fail 修到 pass 多数要 1–2 轮，个别 3 轮。
ARBITRAL_REPAIR_LIMIT = 3

# 同一缺口补齐次数上限：补 2 次仍不过 → needs_human 挂起等人裁决
GAP_REPAIR_LIMIT = 2

# v9.0.4：连续仲裁未判（provider 限流 / 坏 JSON / 超时）次数上限。
# 达到即挂 needs_human 等人裁决——避免三连撞限流空耗配额（用户裁决 2026-12-05「挂起等人」）。
UNJUDGED_STREAK_LIMIT = 3

# 每日深研配额（memory/config/workbench.json 可覆盖）
DEFAULT_DAILY_QUOTA = 1
# v9.0.4：ready 返工单列配额——在 daily_quota 之外额外处理已 ready 但未出口放行的包，
# 不挤占新候选吞吐。缺省 1；设 0 关闭。
DEFAULT_READY_REWORK_QUOTA = 1

# 深研各步 hermes profile 映射（B1 背景调研 / B2 问题定位 / B3 方案分解 /
# B4 主报告撰写 / B5 补充材料撰写）
# v8.0.209（用户裁决 2026-12-04）：主报告+补充材料是与机器入口并列的最终交付物，
# 由 writer 撰写（申请书体与完整方法学文档都是写作任务），追加在 scheme 之后。
STEP_PROFILE_MAP = {
    "background": "researcher",
    "problem": "analyst",
    "scheme": "writer",
    "report": "writer",
    "supplement": "writer",
}

# 深研步骤 → 预期产物（相对课题目录）
STEP_ARTIFACTS = {
    "background": ["01_background/literature-map.md"],
    "problem": ["02_problem/problem.md"],
    "scheme": ["03_scheme/scheme.md", "04_references/references.bib"],
    "report": ["research-report.md"],
    "supplement": ["research-report-supplement.md"],
}

# hermes 单步超时（秒）——v8.0.2 按步差异化：首跑实测 B1（检索+领域地图+bib）
# 900s 超时零产物（2026-11-17 09:45 attosecond 课题），检索型任务给足预算
STEP_TIMEOUT_S = 900
STEP_TIMEOUTS = {
    # v9.0.34：背景调研 1800 → 2400（文献下限 8 → 15，检索量随之上升）；
    # 方案 1500 → 2100——近 7 天 12 次方案步里 4 次撞 25 分钟的线被杀（会话工具调用 63–170 次，
    # 与正常完成的 104–209 次同一量级，是长尾不是跑偏；跑完的那几次也有 28–36 分钟的）。
    "background": 2400,
    "problem": 1200,
    "scheme": 2100,
    # 主报告的申请书体连续论证 + 补充材料的完备理论方法文档，均为长文档，给足预算
    "report": 2400,
    "supplement": 2700,
}
# v8.0.208：把存量长方案整理成「主报告 + 补充材料」的一次 agent 运行——比常规方案重研多 15 分钟。
# 2026-12-03 试压：25 分钟只够把步骤写齐、来不及补其余各节，下一轮又得重来
SCHEME_RESTRUCTURE_TIMEOUT_S = 2400

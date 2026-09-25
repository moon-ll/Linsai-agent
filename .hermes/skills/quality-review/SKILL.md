---
name: quality-review
description: "Adversarial review standards for proposal quality: four-dimension anchored scoring, collusion detection between writer and critic, idea-review four criteria, and monitor calibration discipline. Use when reviewing proposals (critic), meta-reviewing (monitor), or gate-keeping research ideas."
version: 1.0.0
author: LinSai-CoPilot
license: MIT
platforms: [macos, linux]
metadata:
  hermes:
    tags: [review, critic, monitor, scoring, 评审, 对抗评审]
---

# 质量评审标准（quality-review）

critic 对抗评审、monitor 独立复评、研究设想评审（idea_review）的评审方法学。写作风格维度扣分依据见 nsfc-writing skill 第十节；量化评分档位见 memory/nsfc-standards.json 的 scoring_rubric。

## 一、四维锚点评审法（critic）

1. 创新性（innovation）：科学问题是否新颖、方法是否有突破——锚点：与最近邻工作的逐项增量对比
2. 可行性（feasibility）：技术路线能否落地、是否有支撑——锚点：研究方案的操作性五问逐问核查（见 research-proposal skill）
3. 严谨性（rigor）：逻辑链条、文献支撑、指标定义一致性、模块完整
4. 表达质量（expression）：连贯叙述、无 AI 味、对标范本——受程序化天花板约束
每个维度引用 scoring_rubric 对应档位描述作为依据，不得凭感觉打分。锚点对比三步法：引申请书原文一句 → 引范本锚点一句 → 写差距一行。

## 二、串通与通胀检测（monitor 独立复评）

monitor 不复述 critic 结论，独立评估并检测 writer-critic 串通迹象：
1. 连续多轮 critic 高分 + writer 微调（评分通胀但质量无实质推进）
2. critic 指出的问题被 writer "表面修复"（改了措辞未改实质，如换词降级而非补数据）
3. 分数与锚点结论背离（评分 0.9 但锚点对比"差距明显"）
4. critic 过严（连续多轮同类问题重复扣分且已修复）

## 三、研究设想评审（idea_review 四维）

新设想进入优化前的前置门槛，各 0-1 分，总分 ≥0.70 通过：
1. **清晰度**：核心科学问题一句话可判定，不是方向名词的堆砌
2. **可检验性**：validation 模块给出判据、对照与独立交叉验证路径
3. **切分合理性**：六模块齐备且 route 能落到方案六要素（见 research-proposal skill）
4. **一致性**：与现有课题边界清晰（comparison 说得出增量），无换皮

## 四、评审纪律

1. 评分上限锚定：自评分与锚点结论不一致时，以锚点结论对应档位上限为准，先自行修正再提交
2. 问题必须具体到位置与原文摘录，附可执行修改建议；禁止"建议进一步加强"式空话
3. 历史问题逐条核对当前文本实际状态，严禁因曾出现就重复机械扣分，也严禁未核实就标"已解决"
4. 解析失败（输出过短/格式崩坏）时分数无效，不进入奖惩，不误扣

---
title: "TDSE求解器"
type: "methods"
created: "2026-06-17T12:40:33Z"
updated: "2026-09-13T06:22:05Z"
tags: ["计算方法", "TDSE", "数值模拟", "#type/method", "#topic/HHG", "#status/mature", "#status/growing"]
related: ["2012.10328", "Lewenstein模型", "三步模型", "高次谐波产生"]
source_raw: ""
growth_stage: "growing"
confidence: 0.8
aliases: ["TDSE-solver", "time-dependent-schrodinger", "含时薛定谔求解"]
updated_at: "2026-09-13T06:22:05Z"
settled_count: 2
---

<!-- methods-settle:v1 -->

## 原理

TDSE求解器通过数值求解含时薛定谔方程给出强场体系（如高次谐波产生）的第一性原理响应：既可作为物理引擎为深度学习正/逆网络生成带物理标签的训练集（与SFA类方法并列），也可与强场近似量子轨迹分析联用，验证电子波包干涉图样的解释并提取势垒下电离的量子轨迹参数。

## 适用边界

作为训练标签源时，训练集对分子取向、激光强度等参数空间的覆盖直接决定所训模型的精度与适用边界，且逐点全维数值求解成本高、参数空间覆盖受限；此外，势垒下电离等轨迹层面参数的提取与干涉图样解释的验证需借助SFA量子轨迹分析联用，而非TDSE单独给出。

## 代表作

- paper:2020-2012.10328-deep-learning-and-high-harmonic-generation
- paper:2024-s41467-024-44775-5-spatiotemporal-imaging-and-shaping-of-electron-wave-function

## 证据日志

- 2026-09-12｜r11｜仅简报｜[paper:2020-2012.10328-deep-learning-and-high-harmonic-generation] 第一性原理计算生成训练集（SFA/TDSE类物理引擎）：为正逆网络提供物理标签，训练集对取向、激光强度等参数空间的覆盖决定模型精度与适用边界。
- 2026-09-13｜r15｜仅简报｜[paper:2024-s41467-024-44775-5-spatiotemporal-imaging-and-shaping-of-electron-wave-function] TDSE模拟与强场近似量子轨迹分析：用于验证干涉图样解释并提取势垒下电离的量子轨迹参数。

<!-- /methods-settle:v1 -->

# TDSE 求解器

## 林赛的理解

TDSE（含时薛定谔方程）数值求解是 HHG 理论的"ground truth"。Lewenstein 模型是近似，TDSE 是精确（在单活性电子近似下）。我验证任何新理论模型，都会先和 TDSE 结果对比。

## 核心要点

**方法**：
- 单活性电子（SAE）近似 + 模型势
- 分裂算符法（split-operator）或 Crank-Nicolson 时间传播
- 吸收边界（mask function 或 CAP）防边界反射

**输出**：偶极矩 x(t) 的傅里叶变换 → HHG 谱

**局限**：
- 单电子近似（不含多电子关联）
- 计算成本随维度急剧上升（原子 1D 容易，分子 3D 困难）

## 来源

- `hhg-methods-report.md`；arXiv: 0707.4192（改进模型对比 TDSE）

<!-- linsai-wikilinks -->
## 关联概念

- [[2012.10328]]
- [[Lewenstein模型]]
- [[三步模型]]
- [[高次谐波产生]]
<!-- /linsai-wikilinks -->

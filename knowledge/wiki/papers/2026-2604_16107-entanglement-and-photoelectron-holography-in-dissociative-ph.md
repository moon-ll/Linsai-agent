---
title: "Entanglement and photoelectron holography in dissociative photoionization: molecular quantum eraser"
type: "papers"
created: "2026-11-16T04:59:25Z"
updated: "2026-12-12T13:45:57Z"
tags: ["强场物理", "光电子全息", "量子纠缠", "解离电离", "COLTRIMS"]
related: ["COLTRIMS", "TDSE", "which-way 信息", "光电子衍射全息", "分子 imaging", "量子擦除"]
source_raw: "2026-2604.16107-entanglement-and-photoelectron-holography-in-dissociative-ph.md"
growth_stage: "growing"
confidence: 0.7
digest_level: "abstract"
auto_grown: true
review_status: "pending"
---

# Entanglement and photoelectron holography in dissociative photoionization: molecular quantum eraser

## 林赛的理解
这篇工作把我在实验室里熟知的两个“老朋友”放在了对立面：光电子全息（用参考波与散射波干涉提取分子结构）和电子-离子纠缠。我们做全息成像时默认电子波函数是相干的，但解离电离中电子与核碎片形成类 Bell 态纠缠后，which-way 信息就写进了核通道里，干涉条纹自然被抹掉。 Kübel 组用 COLTRIMS 在 D₂ 多光子解离电离中直接展示了这一点，并表明通过对离子反冲方向做后选择——本质上是分子尺度的量子擦除——可以恢复全息条纹。这与我们 attosecond streaking 项目中“纠缠是相干性杀手”的直觉完全一致，且给出了可操作的补救手段。

## 核心要点
- 在 D₂ 多光子解离电离中，光电子与残余离子形成类 Bell 态纠缠（COLTRIMS 符合测量观测）。
- 纠缠导致发射方向相关，抑制了光电子全息干涉条纹。
- 选择单一离子态（后选择）可擦除 which-way 信息，恢复干涉——即“分子量子擦除”。
- 展示了电子-核纠缠对全息成像可行性的直接制约。

## 实验/研究关联
- 已被 proposal "general-attosecond-streaking-20260822" 引用，与我们的阿秒条纹测量中电子-核耦合退相干问题直接相关。
- COLTRIMS 符合测量技术可作为我们实验方案的参照（电子-离子符合、按碎片动量后选择）。
- 对我们的强场分子成像/全息课题：若不加离子态后选择，全息重构可能系统性失真。
- 关联作者团队：Lein（理论）、Paulus/Milošević（强场散射与全息理论）、Kübel（实验）。

## 开放问题
- 后选择恢复的条纹对比度能到多少？量子擦除的效率与分子体系（复杂分子 vs D₂）的关系如何？
- 纠缠程度能否定量刻画（如通过反关联/熵测度），并与条纹可见度直接关联？
- 该机制在 XUV 阿秒时间尺度、以及更复杂分子的轨道分辨全息中如何表现？
- 摘要级元数据未提供具体激光参数与定量条纹可见度数值，需获取全文核实。

## 来源
- 原始材料：2026-2604.16107-entanglement-and-photoelectron-holography-in-dissociative-ph.md
- 蒸馏时间：2026-11-16T04:59:25Z


## 研究方法（方法卡）
<!-- methods-backfill:v1 -->
**方法**：解离光电离中的纠缠与光电子全息——分子量子擦除（D₂ 多光子解离电离 COLTRIMS：光电子与残余离子形成类 Bell 态纠缠→which-way 信息写入核通道抑制全息干涉条纹；单一离子态后选择擦除 which-way 恢复干涉——纠缠是相干性杀手的直接制约+可操作补救）

**原理**：在 D₂ 多光子解离电离中（COLTRIMS 符合测量）光电子与残余离子形成类 Bell 态纠缠：纠缠导致发射方向相关、把 which-way 信息写进核通道、抑制光电子全息干涉条纹（全息成像默认电子波函数相干——解离电离中该默认失效）；补救手段：选择单一离子态（后选择）可擦除 which-way 信息、恢复干涉——即「分子量子擦除」；展示了电子-核纠缠对全息成像可行性的直接制约（不加离子态后选择全息重构可能系统性失真）。

**参数表**：

| 参数 | 数值 | 出处 |
| --- | --- | --- |
| 方法框架 | COLTRIMS 符合测量 + 离子反冲方向后选择量子擦除（Lein（理论）/Paulus/Milošević（强场散射与全息理论）/Kübel（实验）团队；2026，arXiv:2604.16107——激光参数/定量条纹可见度数值未载，摘要级无 PDF） | 核心要点（摘要级） |

**适用边界**：摘要级来源（无 PDF）——后选择恢复的条纹对比度上限与量子擦除效率对分子体系（复杂分子 vs D₂）的依赖待全文；纠缠程度定量刻画（反关联/熵测度）与条纹可见度的直接关联待建立；XUV 阿秒时间尺度与复杂分子轨道分辨全息中的表现待验证；异名双页：裸 ID 版 2604.16107.md 已有卡（此前批次处理）。
**代表作**：arXiv:2604.16107（Kübel 组等，2026），Entanglement and photoelectron holography in dissociative photoionization: molecular quantum eraser（纠缠-相干性制约+量子擦除补救素材；attosecond-streaking 提案引用）
*方法卡回补 2026-11-16*

<!-- linsai-wikilinks -->
## 关联概念

- [[COLTRIMS]]
- [[TDSE]]
- [[which-way 信息]]
- [[光电子衍射全息]]
- [[分子 imaging]]
- [[量子擦除]]
<!-- /linsai-wikilinks -->

---
title: "2025-2507_01906-attosecond-control-and-measurement-of-chiral-photoionisation"
type: "papers"
created: "2026-08-29T06:41:03Z"
updated: "2026-08-29T10:53:39Z"
tags: []
related: ["2507.01906", "COLTRIMS", "高次谐波产生"]
source_raw: "2025-2507.01906-attosecond-control-and-measurement-of-chiral-photoionisation.md"
growth_stage: "seedling"
confidence: 0.5
digest_level: "fulltext"
---

# Attosecond Control and Measurement of Chiral Photoionisation Dynamics

## 林赛的理解

这篇工作将圆偏振阿秒脉冲与符合动量谱学结合，首次在阿秒时间尺度上解析并控制手性分子的光离子化动力学。对我们的研究方向而言，它直接展示了 RABBIT 思路在圆偏振条件下的扩展能力——通过 XUV-IR 双光子干涉路径的相干调控，不仅可增强 PECD（翻倍至 ~16%），还可在时间域上提取手性敏感的电子散射延迟（forward-backward ~60 as，角分辨 ~240 as）。这为未来在强场驱动下研究交变磁、莫尔超晶格等体系中的量子几何效应提供了可借鉴的符合测量框架。实验中的 3D 动量分辨、离子符合探测以及傅里叶隔离 2ω 成分的数据分析方法，对我们开展 HHG 阿秒实验具有直接的方法论参考价值。

## 研究问题

如何利用圆偏振阿秒脉冲在阿秒时间尺度上测量和控制手性分子的电子动力学？具体包括：（1）能否通过 XUV-IR 双光子干涉实现对手性光电子圆二色性（PECD）的相干控制？（2）手性分子的光离子化延迟是否具有手性敏感的前向-后向不对称性？（3）这种时间延迟如何随发射角度（极角 θ 和方位角 ϕ）变化？

## 研究背景

手性传统上被视为分子的结构属性，但近年研究揭示手性电子动力学在自旋电子学、定向分子机器、手性生物传感等领域发挥着功能性作用。现有手性光学技术——电子圆二色ism（CD）、光电子圆二色性（PECD）、手性高次谐波产生——已被理解为探测电子手性动力学而非仅仅结构不对称性。然而，attosecond science 在手性分子领域的应用长期受限于缺乏表征良好的圆偏振阿秒脉冲此前所有开创性实验均依赖飞秒脉冲。该工作的突破在于：将 Han 等人（2023）开发的圆偏振阿秒脉冲产生插入式装置与 COLTRIMS 3D 动量符合谱仪结合，首次将 attosecond metrology 扩展至手性分子体系。

## 研究方法

实验采用非共线 HHG 方案产生单一螺旋性的圆偏振 XUV 阿秒脉冲串（APT），通过 beam-in-beam 模块（双半波片 + 四分之一波片）实现左右圆偏振分离。RABBIT 方案中，弱 NIR  dressing 场（~10^11 W/cm²，800 nm）与 XUV 脉冲在 attosecond 时间精度上时空重叠，诱导 XUV/IR 双光子跃迁。样品为 methyloxirane（MeOx，C₃H₆O，≥99.5% ee），通过 30 µm 喷嘴超声膨胀引入 COLTRIMS 装置。3D 动量分辨的电子-离子符合测量在 ~10⁻¹⁰ mbar 超高真空室中进行，静电场 ~2.21 V/cm，磁场 ~5.92 G。XUV-IR 延迟扫描步长 110 as，时间抖动 <30 as。数据处理中通过傅里叶变换隔离 2ω 振荡分量以提取 RABBIT 相位和时间延迟。

## 主要发现与核心结论

**PECD 增强与相干控制：**
- XUV-only 条件下最高 PECD 达到 ~12%
- 线偏振 IR 场使 SB 位置 PECD 增强约 3%
- 圆偏振共转 IR 场使 PECD 翻倍（相比邻主带平均值），最高可达 ~16%
- PECD 随 XUV-IR 延迟以 1.33 fs 周期调制，SB14 处甚至改变符号

**手性光离子化延迟：**
- Forward-backward 时间延迟（前后向电子波包的时间分离）：SB8 处约 ~60 as，随电子动能增加而减小
- 极角 θ 分辨的光离子化延迟：共转 XUV+IR 场下在 ~240 as 范围内变化
- 连续-连续跃迁的手性贡献：约 ~60 as（从线偏振与圆偏振 IR 延迟差异提取）

**角分辨依赖：**
- RABBIT 条纹在 θ-延迟图中呈现倾斜，其方向反转对应两个对映体
- 对方位角 ϕ，RABBIT 相位呈线性依赖（角 streaking 原理的类比），需将 ϕ 限制在 −15° 至 +15° 范围内以避免时间延迟信息展宽

**理论对比：**
- 理论计算与实验吻合良好，偏差可能来源于电子关联效应、非偶极效应或非微扰效应
- MeOx 相比 CHBrClF 模型分子各向同性更强，导致 PECD 增强因子从五倍降至两倍

## 潜在研究方向

1. **CISS 效应起源**：当前理论模型低估 CISS 效应约两个数量级，耦合电子-核动力学可能是关键；attosecond chiroptical spectroscopy 或可通过时间分离电子与结构动力学来定量验证
2. **电子关联效应**：理论与实验的剩余偏差需要进一步研究电子关联在光离子化延迟中的作用
3. **非偶极与非微扰效应**：在更高强度或更重分子中，这些效应可能变得显著
4. **更多手性体系**：将方法扩展至其他手性分子以验证普适性
5. **时间分辨手性动力学**：结合泵浦-探测技术追踪手性分子中的超快手性能量转移或构型变化

## 与林赛研究的关联

- **HHG 阿秒源**：非共线 HHG 产生圆偏振 XUV 阿秒脉冲的技术路线可借鉴；beam-in-beam 模块设计为插入式组件，适合集成至现有 HHG 实验装置
- **RABBIT 方案**：XUV-IR 双光子干涉读取光电子延迟的思路直接适用于强场 HHG 阿秒实验；傅里叶隔离 2ω 成分的数据分析方法可用于提取 timing 信息
- **符合测量**：3D 动量分辨的电子-离子符合谱学为未来在交变磁、莫尔体系中研究量子几何效应提供了测量框架
- **手性敏感延迟**：~60 as forward-backward 延迟和 ~240 as 角分辨延迟的量级，对评估强场驱动下手性动力学的时间特征具有参考价值

## 来源

- 蒸馏自全文（deep-read）：Han, Ji, Blech, Goetz, Allison, Greenman, Koch, Wörner. "Attosecond Control and Measurement of Chiral Photoionisation Dynamics." arXiv:2507.01906v1, 2025年7月2日。ETH Zurich & Kansas State University & Freie Universität Berlin & University of Connecticut 联合发表。

<!-- linsai-wikilinks -->
## 关联概念

- [[2507.01906]]
- [[COLTRIMS]]
- [[高次谐波产生]]
<!-- /linsai-wikilinks -->

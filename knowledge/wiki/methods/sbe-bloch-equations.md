---
title: "sbe-bloch-equations"
type: "methods"
created: "2026-09-20T03:03:21Z"
updated: "2026-09-25T15:44:10Z"
tags: ["方法学", "#type/method"]
related: ["2023-2310_17007-unambiguous-discrimination-of-high-harmonic-generation-mecha", "2504.01640", "固体高次谐波", "固体高次谐波产生", "高次谐波产生"]
source_raw: ""
growth_stage: "mature"
confidence: 0.6
updated_at: "2026-09-20T13:41:37Z"
settled_count: 3
aliases: ["SBE", "semiconductor Bloch equations", "Bloch equation", "optical Bloch", "布洛赫方程", "半导体布洛赫"]
---

<!-- methods-settle:v1 -->

## 原理

半导体布洛赫方程（含时密度矩阵传播，或 Houston 态基组）演化动量分辨的带间极化与载流子布居（含自旋），既定量给出光泵浦下偏振—自旋极化映射及其时间演化、亚周期分解带间与带内电流以实现固体高次谐波产生的瞬态机制归属并解析失相时间 T2 与场强对谐波谱形的影响，亦可计算莫尔体系的相干光学响应——如偏压双层转角石墨烯中解析分辨莫尔激子共振，且形式上可直接推广到强场与泵浦-探测情形。

## 适用边界

依赖给定能带结构与相干（平均场）泵浦近似，散射/退相（如 T2）仅唯象处理，动量—时间分辨网格带来计算成本限制；以带投影/带指标区分带内—带间电流不唯一且非规范不变，随导带数增多与谐波阶升高歧义增大并引入显著计算开销，瞬时本征态方案仅适用于低频驱动且存在数值不稳定；超出平均场的强关联多体效应下失效；莫尔激子的演示目前限于（弱场）相干光学响应，强场与泵浦-探测情形仅为形式上的直接推广。

## 代表作

- paper:2025-2504.01640-controlling-photoexcited-electron-spin-by-light-polarization
- paper:2023-2310.17007-unambiguous-discrimination-of-high-harmonic-generation-mecha
- paper:2024-s41567-024-02640-8-ultrafast-high-harmonic-spectroscopy-of-solids
- paper:2024-PhysRevB.110.035405-moiré-excitons-in-biased-twisted-bilayer-graphene-under-a-se

## 证据日志

- 2026-09-20｜r28｜仅简报｜[paper:2025-2504.01640-controlling-photoexcited-electron-spin-by-light-polarization] 非平衡载流子动力学模拟（密度矩阵/布洛赫方程类）：求解泵浦过程中动量分辨的自旋布居演化，给出偏振-自旋极化映射的定量结果与时间演化。
- 2026-09-20｜r30｜回原文｜[paper:2023-2310.17007-unambiguous-discrimination-of-high-harmonic-generation-mecha] 含时密度矩阵/半导体布洛赫方程传播：给出两电流分量的亚周期时间演化，实现瞬态机制归属而非仅频谱归属
- 2026-09-20｜r30｜仅简报｜[paper:2024-s41567-024-02640-8-ultrafast-high-harmonic-spectroscopy-of-solids] 半导体布洛赫方程 / Houston 态模拟：提供带间与带内电流的定量分解，明确失相时间 T2 与场强参数对谐波谱形的影响。
- 2026-09-20｜r31｜仅简报｜[paper:2024-PhysRevB.110.035405-moiré-excitons-in-biased-twisted-bilayer-graphene-under-a-se] 半导体Bloch方程（SBE）：计算偏压TBG的相干光学响应并解析分辨莫尔激子共振，形式上可直接推广到强场与泵浦-探测情形。

<!-- /methods-settle:v1 -->

<!-- linsai-wikilinks -->
## 关联概念

- [[2023-2310_17007-unambiguous-discrimination-of-high-harmonic-generation-mecha]]
- [[2504.01640]]
- [[固体高次谐波]]
- [[固体高次谐波产生]]
- [[高次谐波产生]]
<!-- /linsai-wikilinks -->

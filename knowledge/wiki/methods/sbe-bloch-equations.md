---
title: "sbe-bloch-equations"
type: "methods"
created: "2026-09-20T03:03:21Z"
updated: "2026-09-26T05:03:17Z"
tags: ["方法学", "type/method"]
related: ["2023-2310_17007-unambiguous-discrimination-of-high-harmonic-generation-mecha", "2310.17007", "2504.01640", "2604.13901", "固体高次谐波", "固体高次谐波产生", "高次谐波产生"]
source_raw: ""
growth_stage: "mature"
confidence: 0.8
updated_at: "2026-09-26T03:03:41Z"
settled_count: 5
aliases: ["SBE", "半导体布洛赫方程"]
---

<!-- methods-settle:v1 -->

## 原理

半导体布洛赫方程（含时密度矩阵传播，动量空间/Houston 基组或实空间表述）演化动量（或实空间）分辨的带间极化与载流子布居（含自旋），既定量给出光泵浦下偏振—自旋极化映射及其时间演化、亚周期分解带间与带内电流以实现固体高次谐波产生的瞬态机制归属并解析失相时间 T2 与场强对谐波谱形的影响，亦可计算莫尔体系的相干光学响应（如偏压转角双层石墨烯的莫尔激子）；其含时屏蔽交换扩展（TD-HSEX 多带密度矩阵方程，含 Rytova-Keldysh 屏蔽的 Hartree+静态交换）显式纳入电子—空穴库仑关联，可在固态 HHG 框架内分离库仑关联对谐波产率、相位与角分布的净贡献、证明 e-h 相互作用是材料依赖的主导修正项，从而将密度矩阵框架从半导体推广至强驱动金属晶体（如 2H-NbSe2）的 HHG；对无能隙拓扑体系（Weyl/多 Weyl 半金属），同一带内电流—带间极化分解框架进一步解释无截止、低阈值等‘反常’谐波特征及其对拓扑荷、节点倾斜与化学势的依赖。

## 参数表

| 参数 | 数值 | 出处 |
| --- | --- | --- |
| 失相时间 T2 (MoS2) | 100 fs | paper:2026-2604.13901-contrasting-ultrafast-light-driven-electron-hole-interaction |
| 失相时间 T2 (NbSe2) | 10 fs | paper:2026-2604.13901-contrasting-ultrafast-light-driven-electron-hole-interaction |
| 驱动波长 (MoS2/NbSe2 TD-HSEX) | 3400 nm | paper:2026-2604.13901-contrasting-ultrafast-light-driven-electron-hole-interaction |
| 驱动脉冲宽度 (MoS2/NbSe2, 高斯包络 FWHM) | 50 fs | paper:2026-2604.13901-contrasting-ultrafast-light-driven-electron-hole-interaction |
| 驱动强度 (MoS2, 两档) | 180 GW/cm2 与 500 GW/cm2 | paper:2026-2604.13901-contrasting-ultrafast-light-driven-electron-hole-interaction |
| 传播带数 (含自旋轨道耦合) | 22 | paper:2026-2604.13901-contrasting-ultrafast-light-driven-electron-hole-interaction |
| MoS2 A/B 激子能量 | 1.7 eV / 1.9 eV | paper:2026-2604.13901-contrasting-ultrafast-light-driven-electron-hole-interaction |
| 驱动波长 (多 Weyl 半金属 HHG) | 3.2 µm | paper:2025-2501.10293-intense-laser-driven-phenomena-in-weyl-semimetals |
| 驱动脉冲宽度 (多 Weyl 半金属 HHG) | 100 fs | paper:2025-2501.10293-intense-laser-driven-phenomena-in-weyl-semimetals |
| 驱动强度 (多 Weyl 半金属 HHG, 线偏振沿 x) | 10^11 W/cm2 | paper:2025-2501.10293-intense-laser-driven-phenomena-in-weyl-semimetals |
| 失相时间 T2 (多 Weyl 半金属, 唯象) | 1.5 fs | paper:2025-2501.10293-intense-laser-driven-phenomena-in-weyl-semimetals |
| 多 Weyl 半金属拓扑荷扫描 | n = 1, 2, 3 | paper:2025-2501.10293-intense-laser-driven-phenomena-in-weyl-semimetals |

## 适用边界

基础（无关联）形式依赖给定能带结构与相干平均场泵浦近似，散射/退相（T2）仅唯象处理且数值强烈材料依赖（MoS2 取 100 fs、金属 NbSe2 取 10 fs、无能隙多 Weyl 半金属更短至 1.5 fs），动量—时间网格与实空间多带含 SOC 传播（22 带）带来显著计算成本，带内—带间电流的带投影分解不唯一且非规范不变；电子—空穴关联虽可经 TD-HSEX 显式纳入，但仅达含时屏蔽交换层级且金属 NbSe2 借用 MoS2 的 Rytova-Keldysh 屏蔽参数、只保证定性趋势而非定量准确，超出此层级的强关联多体效应仍失效；无能隙 Weyl 体系的推广依赖节点附近（近）线性色散的极简紧束缚模型与唯象退相，主要再现无截止、低阈值等趋势特征而非定量谱形；莫尔激子演示仍限于弱场相干光学响应，实空间表述还需引入位点距离依赖的唯象退相项以逼近实验谱形。

## 代表作

- paper:2025-2504.01640-controlling-photoexcited-electron-spin-by-light-polarization
- paper:2023-2310.17007-unambiguous-discrimination-of-high-harmonic-generation-mecha
- paper:2024-s41567-024-02640-8-ultrafast-high-harmonic-spectroscopy-of-solids
- paper:2024-PhysRevB.110.035405-moiré-excitons-in-biased-twisted-bilayer-graphene-under-a-se
- paper:2026-2604.13901-contrasting-ultrafast-light-driven-electron-hole-interaction
- paper:2025-2501.10293-intense-laser-driven-phenomena-in-weyl-semimetals

## 证据日志

- 2026-09-20｜r28｜仅简报｜[paper:2025-2504.01640-controlling-photoexcited-electron-spin-by-light-polarization] 非平衡载流子动力学模拟（密度矩阵/布洛赫方程类）：求解泵浦过程中动量分辨的自旋布居演化，给出偏振-自旋极化映射的定量结果与时间演化。
- 2026-09-20｜r30｜回原文｜[paper:2023-2310.17007-unambiguous-discrimination-of-high-harmonic-generation-mecha] 含时密度矩阵/半导体布洛赫方程传播：给出两电流分量的亚周期时间演化，实现瞬态机制归属而非仅频谱归属
- 2026-09-20｜r30｜仅简报｜[paper:2024-s41567-024-02640-8-ultrafast-high-harmonic-spectroscopy-of-solids] 半导体布洛赫方程 / Houston 态模拟：提供带间与带内电流的定量分解，明确失相时间 T2 与场强参数对谐波谱形的影响。
- 2026-09-20｜r31｜仅简报｜[paper:2024-PhysRevB.110.035405-moiré-excitons-in-biased-twisted-bilayer-graphene-under-a-se] 半导体Bloch方程（SBE）：计算偏压TBG的相干光学响应并解析分辨莫尔激子共振，形式上可直接推广到强场与泵浦-探测情形。
- 2026-09-25｜r32｜回原文｜[paper:2026-2604.13901-contrasting-ultrafast-light-driven-electron-hole-interaction] TD-HSEX 多带密度矩阵方程（含时屏蔽交换的半导体布洛赫方程）：在固态 HHG 框架内显式分离库仑关联对谐波产率、相位与角分布的净贡献，证明 e-h 相互作用是材料依赖的主导修正项。
- 2026-09-26｜r35｜回原文｜[paper:2025-2501.10293-intense-laser-driven-phenomena-in-weyl-semimetals] 带内/带外机制分离的固态HHG建模（半导体布洛赫方程/密度矩阵）：为无能隙体系提供区分带内电流与带间极化对谐波贡献的分析框架，解释无截止、低阈值等'反常'谐波特征。

<!-- /methods-settle:v1 -->

<!-- linsai-wikilinks -->
## 关联概念

- [[2023-2310_17007-unambiguous-discrimination-of-high-harmonic-generation-mecha]]
- [[2310.17007]]
- [[2504.01640]]
- [[2604.13901]]
- [[固体高次谐波]]
- [[固体高次谐波产生]]
- [[高次谐波产生]]
<!-- /linsai-wikilinks -->

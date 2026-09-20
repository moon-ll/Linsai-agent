---
title: "统一Hamiltonian框架的rt-TDDFT"
type: "methods"
created: "2026-08-22T06:00:35Z"
updated: "2026-09-19T19:40:39Z"
tags: []
related: []
source_raw: ""
growth_stage: "mature"
confidence: 0.5
source_reliability: "reliable"
sources: ["{"title": "briefing-2026-08-02.md", "source_type": "briefing"}"]
updated_at: "2026-09-19T19:40:39Z"
settled_count: 4
aliases: ["rt-TDDFT", "real-time TDDFT", "TDDFT", "time-dependent density functional theory", "含时密度泛函", "实时含时密度泛函"]
---

<!-- methods-settle:v1 -->

## 原理

统一Hamiltonian框架的rt-TDDFT通过实时传播含时Kohn-Sham/TDSE方程追踪强场电子动力学：平均场层面（TDHF/TDDFT）可扩展至多电子体系并同步演化OMXC辅助变量以嵌入非绝热修正；速度规范全极小耦合（保留(p+A(r,t))²完整矢势空间结构）突破偶极近似进入X射线波段非微扰模拟；离域态缀饰的TDSE/TDDFT类计算重现瞬态Stark位移导致的液相谐波红移与展宽，将宏观光谱特征映射回带隙与离域态极化率；无经验参数实时TDDFT直接给出滑动双层石墨烯逐堆叠序列完整高次谐波谱及Lifshitz转变引起的谱结构与偏振变化；且在同一TDDFT框架的线性响应分支，采用超越RPA的处理可在低密度二维电子气中直接算出激子型集体模式的极点结构，揭示关联驱动的电子-空穴束缚激发。

## 适用边界

有效性受多重限制：常规偶极近似传播无法处理X射线波段矢势空间结构（需全极小耦合速度规范）；绝热平均场实时传播本身缺失电子关联，非绝热效应依赖OMXC辅助变量演化精度，固态HHG亦限于该平均场层面且不含经验参数校准；关联驱动的激子型束缚激发目前仅在低密度2DEG、超越RPA的线性响应TDDFT层面可得，尚未进入实时强场传播；液相谐波定量特征仍受离域态缀饰与交换关联泛函对无序电子结构描述精度及宏观传播、核动力学缺失的影响；且实时传播计算成本高。

## 代表作

- arXiv:2508.00610
- arXiv:2606.10701
- arXiv:1908.10941
- arXiv:2609.16441
- paper:2026-J. Phys. B: At. Mol. Opt. Phys. 59 155602-high-harmonic-generation-in-sliding-bilayer-graphene-with-li
- arXiv:2609.11138

## 证据日志

- 2026-09-13｜r17｜仅简报｜[paper:2025-2508.00610-unveiling-unique-ultrafast-nonlinearities-in-liquid-phase-hi] 强场含时电子动力学模拟（含离域态缀饰的TDSE/TDDFT类计算）：重现瞬态Stark位移导致的谐波红移与展宽，将宏观光谱特征映射回液相电子结构参数（带隙、离域态极化率）。
- 2026-09-19｜r21｜仅简报｜[paper:2025-2606.10701-time-dependent-gaussian-basis-sets-for-many-body-systems-usi] TDHF/TDDFT 平均场传播：在平均场层面验证方法可扩展至多电子体系，为后续含关联修正的多体版本铺路。
- 2026-09-19｜r21｜仅简报｜[paper:2019-1908.10941-nonadiabatic-time-dependent-density-functional-theory-at-the] 实时含时 Kohn-Sham 传播（TDDFT）：提供非绝热修正嵌入的基线传播框架，OMXC 辅助变量与之同步演化。
- 2026-09-19｜r21｜仅简报｜[paper:2026-2609.16441-full-minimal-coupling-all-electron-real-time-tddft-for-x-ray] 全极小耦合 RT-TDDFT（速度规范）：保留 (p+A(r,t))² 中矢势的完整空间结构，突破偶极近似，使 TDDFT 可进入 X 射线波段的非微扰光与物质相互作用模拟。
- 2026-09-19｜r24｜仅简报｜[paper:2026-J. Phys. B: At. Mol. Opt. Phys. 59 155602-high-harmonic-generation-in-sliding-bilayer-graphene-with-li] 第一性原理实时含时模拟固态HHG（TDDFT级）：在无经验参数下给出滑动堆叠序列的完整谐波谱，直接揭示 Lifshitz 转变引起的谱结构与偏振特征变化。
- 2026-09-19｜r26｜仅简报｜[paper:2026-2609.11138-fingerprints-of-excitonic-collective-modes-in-the-two-dimens] TDDFT 线性响应（含时密度泛函理论）：在低密度 2DEG 中直接算出激子型集体模式的极点结构，超出 RPA 揭示关联驱动的电子-空穴束缚激发。

<!-- /methods-settle:v1 -->

在同一综述中统一1c / 2c amfX2C / 4c Dirac-Coulomb三种Hamiltonian处理瞬态吸收(TAS)与瞬态圆二色性(TCD)

<!-- linsai-wikilinks -->
## 关联概念

_暂无关联概念_
<!-- /linsai-wikilinks -->

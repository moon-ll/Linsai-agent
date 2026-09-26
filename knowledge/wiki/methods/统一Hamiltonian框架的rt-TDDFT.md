---
title: "统一Hamiltonian框架的rt-TDDFT"
type: "methods"
created: "2026-08-22T06:00:35Z"
updated: "2026-09-26T10:57:11Z"
tags: []
related: ["2025-2508_12563-enhancing-cutoff-energy-of-solid-high-harmonic-generation-fr", "2026-2604_25483-probing-sliding-ferroelectricity-in-bilayer-t-_-ma", "2505.19894", "2508.12563", "2604.25483"]
source_raw: ""
growth_stage: "mature"
confidence: 0.8
source_reliability: "reliable"
sources: ["{"title": "briefing-2026-08-02.md", "source_type": "briefing"}"]
updated_at: "2026-09-26T07:04:43Z"
settled_count: 7
aliases: ["rt-TDDFT", "real-time TDDFT", "TDDFT", "time-dependent density functional theory", "含时密度泛函", "实时含时密度泛函"]
---

<!-- methods-settle:v1 -->

## 原理

统一Hamiltonian框架的rt-TDDFT通过实时传播含时Kohn-Sham/TDSE方程追踪强场电子动力学：平均场层面（TDHF/TDDFT）可扩展至多电子体系并同步演化OMXC辅助变量以嵌入非绝热修正；速度规范全极小耦合（保留(p+A(r,t))²完整矢势空间结构）突破偶极近似进入X射线波段非微扰模拟；离域态缀饰的TDSE/TDDFT类计算重现瞬态Stark位移导致的液相谐波红移与展宽，将宏观光谱特征映射回带隙与离域态极化率；无经验参数实时TDDFT直接给出滑动双层石墨烯逐堆叠序列完整高次谐波谱及Lifshitz转变引起的谱结构与偏振变化，并将对称性分辨能力延伸至滑动铁电体系——在双层Td-WTe2中从第一性原理同时分辨带间/带内电流贡献，证明层堆叠对称性支配谐波谱与偏振选择定则，镜面对称破缺产生的偏振分辨谐波特征使HHG成为滑动铁电极化态的非侵入式光学识别手段，耦合电子-晶格TDDFT进一步表明0.24 THz层间剪切声子慢到与谐波发射的超快电子响应有效解耦；同一框架可定量支撑应变工程——全量子rt-TDDFT（平面波基组+绝热PBE）给出键长—截止能量关系：7.5%键长压缩使固态HHG截止能量提升近1/3，主导机制为材料无关的带隙展宽驱动的带间截止能量增强（Si与AlAs均验证）；线性响应分支超越RPA可在低密度二维电子气中算出激子型集体模式的极点结构；在含时波函数的后处理分析层面，Floquet-Bloch+全势LAPW+lo DFT构造的激光缀饰态提供含时电子密度与流密度等观测量（与rt-TDDFT实时传播同源的逐时刻轨道投影数据来源），经muffin-tin球内Kohn-Sham轨道分波投影得到激光缀饰PDOS，把强场响应解析为亚周期演化的瞬时成键结构（wurtzite ZnO中按Zn/O原子与角动量分波分辨，覆盖一、二阶并可扩展至与高次谐波对应的高阶电子振荡）；工作流层面SALMON 2.3以线性标度DC-DFT基态初始化重构全局Kohn-Sham轨道并直连实时传播模块，补齐千原子尺度基态初态准备成本可超过实时传播本身的短板。

## 参数表

| 参数 | 数值 | 出处 |
| --- | --- | --- |
| 键长压缩量（应变调控截止能量） | 7.5% | arXiv:2508.12563 |
| 7.5%键长压缩下固态HHG截止能量提升幅度 | 近1/3 | arXiv:2508.12563 |
| Si平衡晶格常数 | 5.470 Å | arXiv:2508.12563 |
| AlAs（立方相）平衡晶格常数 | 5.657 Å | arXiv:2508.12563 |
| 平面波基组截断能 | 50 Ry | arXiv:2508.12563 |
| 驱动激光中心波长（光子能量） | 3000 nm（0.60 eV） | arXiv:2508.12563 |
| 激光脉冲宽度（sin²包络，FWHM，无载波包络相位） | 20 fs | arXiv:2508.12563 |
| 激光峰值强度（真空值，低于材料损伤阈值） | 1.0 TW/cm² | arXiv:2508.12563 |
| HHG收敛计算k点网格 | 28×28×28 | arXiv:2508.12563 |
| 原胞弛豫收敛判据 | 10⁻³ eV/Å | arXiv:2508.12563 |
| DC初始化rt-TDDFT精度验证体系（非晶Si） | 512 原子 | arXiv:2606.21125 |
| DC初始化rt-TDDFT精度验证体系（液态H₂O） | 4134 原子 | arXiv:2606.21125 |

## 适用边界

有效性受多重限制：常规偶极近似传播无法处理X射线波段矢势空间结构（需全极小耦合速度规范）；绝热平均场实时传播本身缺失电子关联，非绝热效应依赖OMXC辅助变量演化精度；键长—截止能量模拟采用绝热PBE并明确忽略DFT带隙低估、自旋、晶格与杂质散射退相、载流子寿命及自聚焦与宏观传播等效应，激光强度限于材料损伤阈值以下；关联驱动的激子型束缚激发目前仅在低密度2DEG、超越RPA的线性响应TDDFT层面可得，尚未进入实时强场传播；液相谐波定量特征仍受离域态缀饰与交换关联泛函对无序电子结构描述精度及宏观传播、核动力学缺失的影响；滑动铁电HHG识别依赖镜面对称破缺的偏振分辨谐波特征（双层Td-WTe2极化仅在350 K以下稳定、由面外电场经层间滑移切换），且声子—电子解耦结论目前仅对慢剪切模（0.24 THz）证实，更快晶格模式对谐波发射的影响未涉及；激光缀饰PDOS路线建立在Floquet周期驱动假设上，仅对含10–15个光周期的强场脉冲（几十飞秒及以上）成立、少周期脉冲须回到实时传播，且依赖剪刀算符修正GGA-PBE带隙低估（0.77 eV→约3.4 eV）、受0.27 eV高斯展宽限制能量分辨率，实际分析亦仅展开至一、二阶电子振荡（高阶虽方法可行但未做）；成本上实时传播昂贵且千—万原子体系的常规基态DFT初态准备可超过传播本身——SALMON 2.3的DC-DFT初始化以线性标度SCF缓解该瓶颈，但DC模式暂不含k点采样、假定规则片段分解，且最终DC-LCFO对角化并非线性标度。

## 代表作

- arXiv:2508.00610
- arXiv:2606.10701
- arXiv:1908.10941
- arXiv:2609.16441
- paper:2026-J. Phys. B: At. Mol. Opt. Phys. 59 155602-high-harmonic-generation-in-sliding-bilayer-graphene-with-li
- arXiv:2609.11138
- arXiv:2508.12563
- arXiv:2606.21125

## 证据日志

- 2026-09-13｜r17｜仅简报｜[paper:2025-2508.00610-unveiling-unique-ultrafast-nonlinearities-in-liquid-phase-hi] 强场含时电子动力学模拟（含离域态缀饰的TDSE/TDDFT类计算）：重现瞬态Stark位移导致的谐波红移与展宽，将宏观光谱特征映射回液相电子结构参数（带隙、离域态极化率）。
- 2026-09-19｜r21｜仅简报｜[paper:2025-2606.10701-time-dependent-gaussian-basis-sets-for-many-body-systems-usi] TDHF/TDDFT 平均场传播：在平均场层面验证方法可扩展至多电子体系，为后续含关联修正的多体版本铺路。
- 2026-09-19｜r21｜仅简报｜[paper:2019-1908.10941-nonadiabatic-time-dependent-density-functional-theory-at-the] 实时含时 Kohn-Sham 传播（TDDFT）：提供非绝热修正嵌入的基线传播框架，OMXC 辅助变量与之同步演化。
- 2026-09-19｜r21｜仅简报｜[paper:2026-2609.16441-full-minimal-coupling-all-electron-real-time-tddft-for-x-ray] 全极小耦合 RT-TDDFT（速度规范）：保留 (p+A(r,t))² 中矢势的完整空间结构，突破偶极近似，使 TDDFT 可进入 X 射线波段的非微扰光与物质相互作用模拟。
- 2026-09-19｜r24｜仅简报｜[paper:2026-J. Phys. B: At. Mol. Opt. Phys. 59 155602-high-harmonic-generation-in-sliding-bilayer-graphene-with-li] 第一性原理实时含时模拟固态HHG（TDDFT级）：在无经验参数下给出滑动堆叠序列的完整谐波谱，直接揭示 Lifshitz 转变引起的谱结构与偏振特征变化。
- 2026-09-19｜r26｜仅简报｜[paper:2026-2609.11138-fingerprints-of-excitonic-collective-modes-in-the-two-dimens] TDDFT 线性响应（含时密度泛函理论）：在低密度 2DEG 中直接算出激子型集体模式的极点结构，超出 RPA 揭示关联驱动的电子-空穴束缚激发。
- 2026-09-20｜r29｜回原文｜[paper:2025-2508.12563-enhancing-cutoff-energy-of-solid-high-harmonic-generation-fr] 实时含时密度泛函理论 (rt-TDDFT)：全量子模拟强场下固体的电子动力学与谐波发射，定量给出键长—截止能量关系并定位带隙展宽这一主导机制。
- 2026-09-20｜r29｜回原文｜[paper:2026-2606.21125-salmon-2-3-implementation-of-divide-and-conquer-gr] 实时 TDDFT 时间演化（SALMON 代码）：本文的成本分析表明千原子尺度上基态初始化可超过实时传播本身，DC 初始化补齐了大规模 rt-TDDFT 工作流中初态准备的短板。
- 2026-09-20｜r30｜回原文｜[paper:2026-2604.25483-probing-sliding-ferroelectricity-in-bilayer-t-_-ma] 实时含时密度泛函理论（RT-TDDFT）固态 HHG 模拟：从第一性原理同时分辨带间/带内电流贡献，并揭示层堆叠对称性对谐波谱与选择定则的支配作用。
- 2026-09-26｜r36｜回原文｜[paper:2025-2505.19894-laser-dressed-partial-density-of-states] 实时含时密度泛函理论（rt-TDDFT）：为 ZnO 强场响应提供含时波函数与密度，是逐时刻轨道投影的数据来源。

<!-- /methods-settle:v1 -->

在同一综述中统一1c / 2c amfX2C / 4c Dirac-Coulomb三种Hamiltonian处理瞬态吸收(TAS)与瞬态圆二色性(TCD)

<!-- linsai-wikilinks -->
## 关联概念

- [[2025-2508_12563-enhancing-cutoff-energy-of-solid-high-harmonic-generation-fr]]
- [[2026-2604_25483-probing-sliding-ferroelectricity-in-bilayer-t-_-ma]]
- [[2505.19894]]
- [[2508.12563]]
- [[2604.25483]]
<!-- /linsai-wikilinks -->

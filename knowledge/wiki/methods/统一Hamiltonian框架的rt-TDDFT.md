---
title: "统一Hamiltonian框架的rt-TDDFT"
type: "methods"
created: "2026-08-22T06:00:35Z"
updated: "2026-09-27T04:59:27Z"
tags: []
related: ["2025-2508_12563-enhancing-cutoff-energy-of-solid-high-harmonic-generation-fr", "2026-2604_25483-probing-sliding-ferroelectricity-in-bilayer-t-_-ma", "2401.09884", "2505.19894", "2508.12563", "2604.25483"]
source_raw: ""
growth_stage: "mature"
confidence: 0.9
source_reliability: "reliable"
sources: ["{"title": "briefing-2026-08-02.md", "source_type": "briefing"}"]
updated_at: "2026-09-26T19:47:19Z"
settled_count: 8
aliases: ["rt-TDDFT", "real-time TDDFT", "TDDFT", "time-dependent density functional theory", "含时密度泛函", "实时含时密度泛函"]
---

<!-- methods-settle:v1 -->

## 原理

统一Hamiltonian框架的rt-TDDFT通过实时传播含时Kohn-Sham/TDSE方程追踪强场电子动力学：平均场层面（TDHF/TDDFT）可扩展至多电子体系并同步演化OMXC辅助变量以嵌入非绝热修正；速度规范全极小耦合（保留(p+A(r,t))²完整矢势空间结构）突破偶极近似进入X射线波段非微扰模拟；离域态缀饰的TDSE/TDDFT类计算重现瞬态Stark位移导致的液相谐波红移与展宽，将宏观光谱特征映射回带隙与离域态极化率；无经验参数实时TDDFT直接给出滑动双层石墨烯逐堆叠序列完整高次谐波谱及Lifshitz转变引起的谱结构与偏振变化，并在双层Td-WTe2中从第一性原理同时分辨带间/带内电流贡献，使HHG成为滑动铁电极化态的非侵入式光学识别手段；同一框架定量支撑应变工程——全量子rt-TDDFT（平面波基组+绝热PBE）给出键长—截止能量关系：7.5%键长压缩使固态HHG截止能量提升近1/3，主导机制为材料无关的带隙展宽驱动的带间截止能量增强（Si与AlAs均验证）；线性响应分支超越RPA可在低密度2DEG中算出激子型集体模式的极点结构；Floquet-Bloch+全势LAPW+lo DFT构造激光缀饰态，经muffin-tin球内Kohn-Sham轨道分波投影得到激光缀饰PDOS，把强场响应解析为亚周期演化的瞬时成键结构；工作流层面SALMON 2.3以线性标度DC-DFT基态初始化直连实时传播模块，缓解千原子尺度基态初态准备成本可超过实时传播本身的短板；等效类映射进一步把该框架推广到转角电子学——利用扭转角与层间魔距的等效类γ_ma（扭转角增大则魔距减小，GPa量级垂直压力可实验调节层间距），TDDFT可在原子数很少的大角度超胞上做第一性原理含时模拟、重现魔角TBG低能准平坦带物理，回避魔角约10⁴原子超胞的计算瓶颈；同时需注意其形式基础存在争议——2024年批判性综述指出Runge-Gross奠基存在缺陷（密度函数无相位而含时演化本质依赖相位），TDDFT作为原则上精确理论的地位目前缺乏有效论证，实际使用应按Kohn-Sham方程含时扩展的实用工具对待。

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

有效性受多重限制：常规偶极近似传播无法处理X射线波段矢势空间结构（需全极小耦合速度规范）；绝热平均场实时传播缺失电子关联，非绝热效应依赖OMXC辅助变量演化精度；键长—截止能量模拟采用绝热PBE并明确忽略DFT带隙低估、自旋、晶格与杂质散射退相、载流子寿命及自聚焦与宏观传播等效应，激光强度限于损伤阈值以下；关联驱动的激子型束缚激发仅在低密度2DEG、超越RPA的线性响应TDDFT层面可得，尚未进入实时强场传播；液相谐波定量特征受离域态缀饰与泛函对无序电子结构描述精度及宏观传播、核动力学缺失的影响；滑动铁电HHG识别依赖镜面对称破缺的偏振分辨谐波特征（Td-WTe2极化仅在350 K以下稳定），声子—电子解耦结论仅对0.24 THz慢剪切模证实；激光缀饰PDOS路线建立在Floquet周期驱动假设上、仅对含10–15个光周期的强场脉冲成立，依赖剪刀算符修正（0.77 eV→约3.4 eV）并受0.27 eV高斯展宽限制能量分辨率，实际分析仅展开至一、二阶电子振荡；成本上实时传播昂贵且千—万原子体系常规基态DFT初态准备可超过传播本身（SALMON 2.3的DC-DFT初始化以线性标度SCF缓解，但DC模式暂不含k点采样、假定规则片段分解且最终对角化非线性标度）——魔角TBG类万原子体系可用大角度超胞+层间魔距的等效类映射回避超胞瓶颈，但该等效类仅在费米能级附近约0.04 eV能量范围内良定义（更大能量尺度上失效），且以GPa量级压力调节层间距为实验前提；此外方法的形式基础本身存在未决争议：密度函数不含相位而量子含时演化依赖相位，Runge-Gross奠基被指有缺陷、迄今缺乏有效的补救性奠基，故TDDFT原则上精确的地位存疑，其可靠性须以KS含时扩展的实际基准表现背书。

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
- 2026-09-26｜r40｜回原文｜[paper:2024-2401.09884-magic-distances-in-twisted-bilayer-graphene] TDDFT（含时密度泛函理论）：借助等效类映射，可在原子数很少的大角度超胞上做第一性原理含时模拟，回避 magic 角万原子超胞的计算瓶颈。
- 2026-09-26｜r40｜回原文｜[paper:2024-2411.16607-review-of-the-foundations-of-time-dependent-density-function] QED-TDDFT：把密度-势映射推广到量子化光场，覆盖腔QED超强耦合等超出外场近似的多体-光子体系。

<!-- /methods-settle:v1 -->

在同一综述中统一1c / 2c amfX2C / 4c Dirac-Coulomb三种Hamiltonian处理瞬态吸收(TAS)与瞬态圆二色性(TCD)

<!-- linsai-wikilinks -->
## 关联概念

- [[2025-2508_12563-enhancing-cutoff-energy-of-solid-high-harmonic-generation-fr]]
- [[2026-2604_25483-probing-sliding-ferroelectricity-in-bilayer-t-_-ma]]
- [[2401.09884]]
- [[2505.19894]]
- [[2508.12563]]
- [[2604.25483]]
<!-- /linsai-wikilinks -->

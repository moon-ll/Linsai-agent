---
title: "floquet-engineering"
type: "methods"
created: "2026-09-06T07:31:00Z"
updated: "2026-12-21T00:55:56Z"
tags: ["方法学", "type/method"]
related: ["2018-1807.02525-floquet-theoretical-formulation-and-analysis-of-high-harmoni", "2019-1905.05205-disorder-effects-on-the-origin-of-high-order-harmonic-genera", "2026-2503_04431-observation-of-non-adiabatic-landau-zener-tunnelin", "2026-2607.19242-time-resolved-arpes-in-pumped-excitonic-systems-floquet-phys", "2026-2608_11192-floquet-engineering-of-topological-phases-and-magneto-optica", "2026-s41567-026-03429-7-optical-control-of-electrons-in-a-floquet-topological-insula", "2302.00604", "2302.03918", "2311.13309", "2407.17917", "2502.11967", "2503.04431", "2503.21698", "2504.00122", "2504.06130", "2505.19894", "2506.02238", "2507.03791", "2508.14212", "2510.02452", "2602.14875", "2602.20862", "2603.28725", "2603.29106", "2606.31867", "2607.02717", "2607.19483", "2607.19897", "2608.11192", "2609.06480", "2609.17500", "2609.28293", "Berry曲率", "Berry曲率热点处的非绝热Hall效应（Floquet-Bloch Wilson loop有效性相关）", "Chern数", "Dynamic moiré-like band modulation in Dirac materials via multi-beam optical interference", "Floquet工程", "Floquet能带工程", "Floquet边带", "Geometric Floquet condition for quantum adiabaticity", "Lewenstein模型", "MnPS3", "Observation of Floquet-induced gap in graphene", "arpes", "交变磁体", "光致反常霍尔效应", "半导体Bloch方程", "双色调Floquet驱动在2D补偿磁体中产生巨垂直Edelstein极化", "反常霍尔效应", "层间耦合", "强场驱动", "拓扑绝缘体", "拓扑表面态", "相位匹配", "自旋劈裂", "谷极化", "量子度规", "非共振驱动", "黑磷中赝自旋选择的Floquet能带工程"]
source_raw: ""
growth_stage: "mature"
confidence: 0.9
updated_at: "2026-12-21T00:55:56Z"
settled_count: 56
aliases: ["Floquet 工程化", "Floquet工程", "Floquet理论"]
---

<!-- methods-settle:v1 -->

## 原理

Floquet工程以周期光场（或周期声子、双频驱动）将含时哈密顿量化为Floquet-Bloch准能级与边带：严格基础是Sambe扩展希尔伯特空间中K = H(t) − i∂_t本征问题（给出准能量谱、含反常π能隙的逐准能隙绕数/动态不变量拓扑分析、区分驱动诱导边界态，并支撑时空晶体类时间平移对称破缺相、周期耗散Floquet-Liouvillian例外点描述与周期驱动Kitaev链π能隙的时间滑移对称约束）；驱动可按频率展开为时间反演相关Floquet通道并为能带交叉与拓扑不变量计算提供基础；高频非共振时Floquet-Magnus/van Vleck/Floquet-Schrieffer-Wolff展开约化为时间平均静态有效哈密顿量（量化光子缀饰、有效规范场、光致质量/自旋劈裂、多极矩逆法拉第效应、反常霍尔、双圆偏振级联拓扑相变、谷选择质量项与谷极化、等效moire超晶格、合成时间对称操作等），其1/Ω展开可给出由驱动参数决定的拓扑相图与能隙开合判据，微观SOC形式决定光致自旋劈裂微扰层级，且在altermagnet等自旋分裂磁性体系中可由1/ω²阶有效哈密顿量的对称性修正项实现Chern数的解析调控；含时态可投影分解到静态本征态与光子副本上以分辨能带与光子阶贡献；对以周期解为背景的动力学系统，Floquet谱分析（线性化算子的Floquet乘子位置）可判定周期解的谱稳定性与失稳阈值；Floquet拓扑由准能隙Chern数与Rudner绕数等驱动专属不变量刻画，强场下回避交叉发生在Floquet边带之间成为非绝热Landau-Zener隧穿通道，数值上可用Fourier-Sambe频域展开（已有Julia实现）；'Floquet'时间周期性概念还延伸至周期测量调度领域：CSS Floquet码（蜂窝码）通过周期性演化的稳定子测量实现动态量子纠错编码，将周期驱动的思想从相干哈密顿量工程扩展到基于测量的自旋-光子混合架构。

## 参数表

| 参数 | 数值 | 出处 |
| --- | --- | --- |
| 石墨烯Floquet回避交叉能隙（扩展区图像定量拟合） | 241±18 meV | paper:2026-2603.28725-observation-of-floquet-induced-gap-in-graphene |

## 适用边界

高频Floquet-Magnus/van Vleck/FSW展开（含各偏振/谷选择质量项、等效moire势、1/Ω拓扑相图、altermagnet中1/ω²阶对称性修正与Chern数解析调控）仅在驱动频率Ω大于带宽且远离共振时收敛（收敛性依赖远程能带虚跃迁，弱SOC、1/Ω领头阶下SOC微扰层级决定光致自旋劈裂与拓扑相变路径）；共振强场、关联绝缘体Keldysh交叉区或开放耗散体系须回到全对角化Floquet能带、Floquet-Sambe本征值问题、Floquet-Keldysh或GKSL框架（周期耗散Floquet EP条件由耗散参数解析决定并可通过含时ARPES复制带间距与线宽重组观测）；强场非绝热隧穿区须以Floquet边带间回避交叉的Landau-Zener图像处理；Floquet拓扑判定不能仅凭静态体Chern数（须逐准能隙以绕数/动态不变量分析），周期驱动Kitaev链π能隙的可提取拓扑信息受时间滑移对称与信息极限约束；Floquet态投影分解到静态本征态+光子副本适用于对Floquet结构做能带/光子阶归因，但不替代准能量本征值问题；Floquet乘子谱稳定性分析仅适用于线性化算子可定义的周期解背景，对一般量子多体Floquet工程不直接适用；频域Fourier-Sambe对角化只给周期稳态谐波响应，无法覆盖瞬态建立与失相（瞬态区受准能带亚周期建立、失相及样品加热/损伤光强上限约束）；Floquet时空晶体提案尚未有实验实现；Floquet纠错码（CSS蜂窝码）属于周期测量调度的稳定子编码框架，与相干光驱动哈密顿量的Floquet能带工程在物理对象与方法上不通用，其结论不能直接移植到准能级/拓扑带工程分析。

## 代表作

- paper:2026-2612.21559-floquet-spectra-and-subharmonic-stability-of-ellip
- paper:2026-2612.20971-floquet-states-resolved-band-orbital-and-layer-cha
- paper:2026-2612.19688-enhanced-spin-polarized-photocurrent-and-topologic
- paper:2024-2411.13954-light-induced-renormalization-of-the-band-structure-of-chira
- paper:2026-2302.03918-geometric-floquet-condition-for-quantum-adiabaticity
- paper:2026-2606.31550-floquet-majorana-flat-bands-and-emergent-cooper-pair-symmetr
- paper:2025-2508.01783-floquet-theory-and-applications-in-open-quantum-and-classica
- paper:2026-2603.28725-observation-of-floquet-induced-gap-in-graphene

## 证据日志

- 2026-11-15｜r137｜仅简报｜[paper:2026-2611.02785-quantized-pumping-of-boundary-hilbert-space-in-chiral-floque] 反常 Floquet-Anderson 绝缘体（AFAI）模型：提供体局域化加手征边缘态的典型平台，演示边界希尔伯特空间的量子化输运。
- 2026-11-15｜r138｜仅简报｜[paper:2026-2603.06486-linearly-polarized-light-induced-anomalous-hall-effect-and-t] Floquet 高频展开（Floquet-Magnus / van Vleck 有效哈密顿量）：给出光修饰跃迁各向异性与等效对称性破缺项，解释线偏振光为何足以诱导反常霍尔。
- 2026-11-15｜r138｜仅简报｜[paper:2025-2505.06078-unified-theory-of-the-photovoltaic-hall-effect-by-field-and] Floquet/周期驱动带混合：将光场视为对布洛赫带几何的周期调制，给出光致Berry曲率及其螺旋度依赖的产生机制。
- 2026-11-15｜r138｜仅简报｜[paper:2026-2602.00569-floquet-quantum-geometry-in-periodically-driven-topological] Floquet 微运动算符分解（演化算符 U(k,t) 与等效哈密顿量分离）：使量子度规被推广为动量-时间空间中的时间分辨量，捕捉驱动周期内被平均掉的几何信息。
- 2026-11-15｜r138｜仅简报｜[paper:2025-2509.19992-breakdown-of-the-symmetry-constraint-in-a-floquet-topologica] Floquet 理论 / Sambe 扩展空间表示：将时间周期驱动系统映射为扩展空间静态本征问题，给出准能谱并逐准能隙分析拓扑，是判定约束破缺的框架基础。
- 2026-11-15｜r138｜仅简报｜[paper:2025-2509.19992-breakdown-of-the-symmetry-constraint-in-a-floquet-topologica] Floquet 拓扑不变量（绕数/动态不变量）：刻画各准能隙（含反常 π 能隙）的拓扑，区分静态无对应的驱动诱导边界态。
- 2026-11-15｜r138｜仅简报｜[paper:2025-2509.08068-laser-engineered-γ-point-topology-in-trigonal-bismuthene] Floquet 能带工程（周期性圆偏振驱动）：±1 级 replica 带与母带在 Γ 点反转，实现激光对陈数的逐级、可控调控。
- 2026-11-15｜r138｜仅简报｜[paper:2026-2610.26163-bicircular-light-tunable-topological-phases-and-nonlinear-ha] 双圆偏振 Floquet 工程：以两束反向旋转圆偏振光的振幅比为单一旋钮，在时间平均有效哈密顿量层面实现级联拓扑相变的全光调谐。
- 2026-11-15｜r138｜仅简报｜[paper:2026-2610.26163-bicircular-light-tunable-topological-phases-and-nonlinear-ha] Floquet 拓扑不变量计算：标识级联相变中各相的拓扑类别并定位临界振幅比。
- 2026-11-15｜r138｜仅简报｜[paper:2026-2602.05745-anomalous-thermoelectric-and-thermal-hall-effects-in-irradia] 高频 Floquet 有效哈密顿量（van Vleck 高频展开）：将椭圆偏振高频光辐照映射为静态等效哈密顿量，揭示光致手性质量项在 M/Γ 带交叉处开拓扑能隙的机制。
- 2026-11-15｜r139｜仅简报｜[paper:2026-2603.24551-interlayer-coupling-and-floquetdriven-topological-phases-in] Floquet高频展开（离共振圆偏驱动有效哈密顿量）：在光子频率远离能带的高频区将周期驱动映射为准静态有效哈密顿量，得到符号随螺旋度可调的光致质量项。
- 2026-11-21｜r1｜仅简报｜[paper:2026-2609.28293-dynamic-moiré-like-band-modulation-in-dirac-materi] Floquet理论（高频平均/弗洛凯能带工程）：将含时光学干涉势映射为等效静态moire超晶格势，得到重构能带与微型布里渊区。
- 2026-11-21｜r1｜仅简报｜[paper:2026-2609.21586-floquet-spin-orbit-compensation-and-flat-and-quadr] Floquet 理论（周期驱动哈密顿量的准能带分析）：用于计算圆偏振场驱动下α-T3+SOC 体系的准能带结构与 Floquet 能隙。
- 2026-11-21｜r1｜仅简报｜[paper:2026-2609.21586-floquet-spin-orbit-compensation-and-flat-and-quadr] Floquet-SOC 补偿判据分析：通过驱动强度/SOC 比对抵消条件给出解析与数值验证。
- 2026-11-26｜r1｜仅简报｜[paper:2026-2611.28980-observation-of-nonadiabatic-quantum-tunneling-in-a] Floquet工程/强场驱动光谱：用以在关联绝缘体中进入Keldysh交叉区并探测非绝热隧穿响应。
- 2026-11-27｜r1｜仅简报｜[paper:2026-2611.28797-floquet-induced-valley-polarization-and-topologica] Floquet理论（高频率展开/有效哈密顿量）：解析给出圆偏振光诱导的谷选择质量项与拓扑能隙。
- 2026-11-30｜r1｜仅简报｜[paper:2021-2103.09874-floquet-engineering-of-lattice-structure-and-dimensionality] Floquet高频有效理论（时间平均有效势）：将周期驱动的层间位移映射为对莫尔势的Floquet重构，给出三角-方格有效晶格切换判据
- 2026-12-03｜r1｜仅简报｜[paper:2026-2608.18556-floquet-engineering-of-topological-bands-in-semiconductor-va] Floquet-Sambe展开与有效哈密顿量：将周期驱动问题映射为准能量本征值问题，解析获得光子修饰能带与拓扑相变条件。
- 2026-12-09｜r1｜回原文｜[paper:2026-2612.01188-symmetry-theory-of-floquet-unconventional-magnets] Floquet理论/高频展开：通过周期驱动的高频平均得到有效哈密顿量，揭示光场诱导的合成时间对称操作。
- 2026-12-09｜r1｜回原文｜[paper:2026-2612.00705-interatomic-spin-orbit-coupling-controls-floquet-s] Floquet准能带/有效哈密顿量方法：揭示周期驱动下SOC诱导的自旋劈裂与多重拓扑相变对驱动参数的依赖。
- 2026-12-12｜r1｜仅简报｜[paper:2026-2612.07196-periodic-driving-with-periodic-dissipation-signatu] Floquet-Liouvillian非厄米有效理论（周期驱动+周期耗散的精确主方程）：给出了周期耗散条件下Floquet准能与Floquet态合并（Floquet EP）的严格描述，将EP条件与耗散参数解析关联。
- 2026-12-12｜r1｜仅简报｜[paper:2026-2612.07196-periodic-driving-with-periodic-dissipation-signatu] 含时ARPES谱函数计算（Floquet格林函数/谱响应）：证明Floquet EP在ARPES谱中表现为复制带间距与线宽的特征性重组，提供了可直接实验观测的判据。
- 2026-12-14｜r1｜仅简报｜[paper:2026-2612.16299-proposal-of-a-topological-space-time-crystal-in-th] Floquet 展开与 Floquet 通道分裂：把声子驱动按频率展开为两个时间反演相关的 Floquet 通道，为上行/下行能带交叉与拓扑不变量计算提供基础。
- 2026-12-15｜r1｜仅简报｜[paper:2026-2612.17259-antiphase-symmetry-and-information-limits-of-floqu] Floquet准能级/有效哈密顿量方法：用于解析周期驱动Kitaev链的π能隙拓扑与时间滑移对称约束。
- 2026-12-15｜r1｜仅简报｜[paper:2026-2612.16147-spin-selective-floquet-topology-and-anomalous-tran] Floquet能带工程（双频周期驱动准能级理论）：给出自旋分辨的Floquet准能带与驱动诱导的拓扑隙及Berry曲率分布。
- 2026-12-16｜r1｜仅简报｜[paper:2026-2612.21559-floquet-spectra-and-subharmonic-stability-of-ellip] Floquet谱分析：通过线性化算子的Floquet乘子位置判定周期解的谱稳定性与失稳阈值。
- 2026-12-16｜r1｜仅简报｜[paper:2026-2612.20971-floquet-states-resolved-band-orbital-and-layer-cha] Floquet态分解/投影分析：将含时态投影到静态本征态与光子副本上，分辨能带与光子阶贡献。
- 2026-12-16｜r1｜仅简报｜[paper:2026-2612.19688-enhanced-spin-polarized-photocurrent-and-topologic] 高频Floquet理论（Floquet有效哈密顿量/1/Ω展开）：给出驱动参数决定的拓扑相图及能隙开合判据
- 2026-12-17｜r1｜仅简报｜[paper:2026-2612.22071-floquet-engineering-of-chern-topology-in-altermagn] Floquet高频率展开（1/ω²有效哈密顿量）：给出非共振驱动下Chern数调控的解析有效哈密顿量与对称性修正项。
- 2026-12-21｜r1｜仅简报｜[paper:2026-2612.29040-css-floquet-codes-in-a-spin-photon-hybrid-architec] CSS Floquet code（蜂窝码）：提供周期测量调度的动态稳定子编码方案，是本文的核心纠错框架

<!-- /methods-settle:v1 -->

<!-- linsai-wikilinks -->
## 关联概念

- [[2018-1807.02525-floquet-theoretical-formulation-and-analysis-of-high-harmoni]]
- [[2019-1905.05205-disorder-effects-on-the-origin-of-high-order-harmonic-genera]]
- [[2026-2503_04431-observation-of-non-adiabatic-landau-zener-tunnelin]]
- [[2026-2607.19242-time-resolved-arpes-in-pumped-excitonic-systems-floquet-phys]]
- [[2026-2608_11192-floquet-engineering-of-topological-phases-and-magneto-optica]]
- [[2026-s41567-026-03429-7-optical-control-of-electrons-in-a-floquet-topological-insula]]
- [[2302.00604]]
- [[2302.03918]]
- [[2311.13309]]
- [[2407.17917]]
- [[2502.11967]]
- [[2503.04431]]
- [[2503.21698]]
- [[2504.00122]]
- [[2504.06130]]
- [[2505.19894]]
- [[2506.02238]]
- [[2507.03791]]
- [[2508.14212]]
- [[2510.02452]]
- [[2602.14875]]
- [[2602.20862]]
- [[2603.28725]]
- [[2603.29106]]
- [[2606.31867]]
- [[2607.02717]]
- [[2607.19483]]
- [[2607.19897]]
- [[2608.11192]]
- [[2609.06480]]
- [[2609.17500]]
- [[2609.28293]]
- [[Berry曲率]]
- [[Berry曲率热点处的非绝热Hall效应（Floquet-Bloch Wilson loop有效性相关）]]
- [[Chern数]]
- [[Dynamic moiré-like band modulation in Dirac materials via multi-beam optical interference]]
- [[Floquet工程]]
- [[Floquet能带工程]]
- [[Floquet边带]]
- [[Geometric Floquet condition for quantum adiabaticity]]
- [[Lewenstein模型]]
- [[MnPS3]]
- [[Observation of Floquet-induced gap in graphene]]
- [[arpes]]
- [[交变磁体]]
- [[光致反常霍尔效应]]
- [[半导体Bloch方程]]
- [[双色调Floquet驱动在2D补偿磁体中产生巨垂直Edelstein极化]]
- [[反常霍尔效应]]
- [[层间耦合]]
- [[强场驱动]]
- [[拓扑绝缘体]]
- [[拓扑表面态]]
- [[相位匹配]]
- [[自旋劈裂]]
- [[谷极化]]
- [[量子度规]]
- [[非共振驱动]]
- [[黑磷中赝自旋选择的Floquet能带工程]]
<!-- /linsai-wikilinks -->

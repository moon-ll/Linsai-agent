---
title: "floquet-engineering"
type: "methods"
created: "2026-09-06T07:31:00Z"
updated: "2026-11-08T05:06:52Z"
tags: ["方法学", "type/method"]
related: ["2018-1807.02525-floquet-theoretical-formulation-and-analysis-of-high-harmoni", "2019-1905.05205-disorder-effects-on-the-origin-of-high-order-harmonic-genera", "2026-2503_04431-observation-of-non-adiabatic-landau-zener-tunnelin", "2026-2607.19242-time-resolved-arpes-in-pumped-excitonic-systems-floquet-phys", "2026-2608_11192-floquet-engineering-of-topological-phases-and-magneto-optica", "2026-s41567-026-03429-7-optical-control-of-electrons-in-a-floquet-topological-insula", "2302.00604", "2302.03918", "2311.13309", "2407.17917", "2502.11967", "2503.04431", "2503.21698", "2504.00122", "2504.06130", "2505.19894", "2506.02238", "2507.03791", "2508.14212", "2510.02452", "2602.14875", "2602.20862", "2603.28725", "2603.29106", "2606.31867", "2607.02717", "2607.19483", "2607.19897", "2608.11192", "2609.06480", "2609.17500", "2609.28293", "Berry", "Berry曲率", "Berry曲率热点处的非绝热Hall效应（Floquet-Bloch Wilson loop有效性相关）", "Chern数", "Dynamic moiré-like band modulation in Dirac materials via multi-beam optical interference", "Floquet工程", "Floquet能带工程", "Floquet边带", "Geometric Floquet condition for quantum adiabaticity", "Lewenstein", "Lewenstein模型", "MnPS3", "Observation of Floquet-induced gap in graphene", "arpes", "交变磁体", "光致反常霍尔效应", "半导体Bloch方程", "双色调Floquet驱动在2D补偿磁体中产生巨垂直Edelstein极化", "反常霍尔效应", "强场驱动", "拓扑绝缘体", "拓扑表面态", "相位匹配", "自旋劈裂", "黑磷中赝自旋选择的Floquet能带工程"]
source_raw: ""
growth_stage: "mature"
confidence: 0.9
updated_at: "2026-11-08T00:02:09Z"
settled_count: 40
aliases: ["Floquet 工程化", "Floquet工程", "Floquet理论"]
---

<!-- methods-settle:v1 -->

## 原理

Floquet工程以周期光场将固体哈密顿量化为Floquet-Bloch准能级与边带，其严格基础是Sambe扩展希尔伯特空间中把时间作为坐标的 K = H(t) − i∂_t 本征问题（给出准能量谱与周期性本征射线并作为绝热展开的严格基），将该Sambe扩展推进到BdG哈密顿量的光子扇区可精确加倍Cooper对关联流形（对称性加倍机制）并在Sigrist-Ueda/Balian-Werthamer自旋-宇称分类中新增Floquet频率宇称量子数、预言奇频-奇宇称-轨道单重态新配对通道及Floquet Majorana平带，高频非共振时Floquet-Magnus/van Vleck展开可将其约化为静态有效哈密顿量（在Ω大于带宽时近解析成立，量化光子缀饰、能带反转与有效规范场生成）用于调控拓扑、Berry曲率、自旋轨道耦合、磁序、RKKY、频率转换、moiré能带与磁激发谱（如将圆偏振光约化为时间反演奇的有效磁相互作用项，使奇宇称磁振子分裂具有对光强与螺旋度的明确依赖，并以非平衡手段破坏有效时间反演、打开拓扑磁振子能隙），并可由周期光场动力学破缺PT/tT联合对称性实现反铁磁体到交变磁体的光致瞬态转变，GKSL量子主方程在Floquet表象写入Lindblad耗散以严格刻画周期驱动开放体系的非平衡稳态、逆法拉第效应的Floquet边带理论阐明圆偏振光诱导瞬态磁化的微观机制（手性、失谐与散射时间决定磁化符号与幅度），Floquet基下的绝热微扰展开以非绝热耦合⟨u_m|∂_t u_n⟩与准能隙之比给出跃迁幅上界（几何Floquet绝热性判据的核心中间量），Floquet-Keldysh非平衡格林函数可同时处理强场驱动和无序散射并逐谐波求得电流响应，Floquet准能级理论可给出任意时刻的谐波电流解析分量且Floquet定理可把周期驱动下的激光谐波产生纳入同一准能图像、由动力学对称性给出谐波频率选择的等价判据，强场下隧穿对象由裸带改为周期场修饰的准能带流形、回避交叉发生在Floquet边带之间并成为非绝热Landau-Zener隧穿通道，结合边带间距、出现时序与寿命的复制带分析能够区分激光直接驱动和泵浦激子内禀振荡场产生的Floquet物理（E(k)+nħω复制带映射可将观测边带归回准能带结构），边带指标n可视为离散自由度在Fermi边附近定义实验可测的边带占据谱，全对角化Floquet能带理论可解释边带折叠、回避交叉隙与带隙重整化的能带结构来源（如黑磷赝自旋选择能带工程），Floquet准能带/光致能带重整化分析定量给出带隙与自旋劈裂随场强和频率的重整及副本能带杂化，纳入光学Stark与Bloch-Siegert位移的Floquet哈密顿量（与半导体Bloch方程微扰解联用，给出强度依赖二阶极化率 |χyyy|² = |χint(1+αI)|²）把非微扰光致能带重整与微扰参量极化统一到同一框架并界定光谱学'调制区'与'探测区'的过渡，数值实现上可用Fourier-Sambe频域Floquet展开将含时哈密顿量在光子复本空间展开并对角化Floquet矩阵（已有Julia实现），结合Bloch定理与Floquet定理对强场驱动的周期晶体逐k点求解、直接获得准能带与Floquet态及准能谱的布里渊区结构，从而免去长时域演化即得到稳态谐波响应。

## 参数表

| 参数 | 数值 | 出处 |
| --- | --- | --- |
| 石墨烯Floquet回避交叉能隙（扩展区图像定量拟合） | 241±18 meV | paper:2026-2603.28725-observation-of-floquet-induced-gap-in-graphene |

## 适用边界

Floquet-Magnus/van Vleck高频展开仅在驱动频率Ω大于带宽且远离共振时收敛（且收敛性依赖是否纳入导带等远程能带的虚跃迁），共振强场或开放耗散体系须回到全对角化Floquet能带、Floquet-Keldysh或GKSL框架处理；频域Fourier-Sambe对角化以有限光子复本截断求解、只给出周期稳态谐波响应而无法覆盖瞬态建立与失相过程，瞬态区仍受准能带的亚周期建立与失相以及样品加热/损伤的光强上限约束。

## 代表作

- paper:2024-2411.13954-light-induced-renormalization-of-the-band-structure-of-chira
- paper:2026-2302.03918-geometric-floquet-condition-for-quantum-adiabaticity
- paper:2026-2606.31550-floquet-majorana-flat-bands-and-emergent-cooper-pair-symmetr
- paper:2025-2508.01783-floquet-theory-and-applications-in-open-quantum-and-classica
- paper:2026-2603.28725-observation-of-floquet-induced-gap-in-graphene
- paper:2023-2311.13309-buildup-and-dephasing-of-floquet-bloch-bands-on-subcycle-tim
- paper:2024-2403.09935-topological-frequency-conversion-in-rhombohedral-multilayer
- paper:2026-2503.04431-observation-of-non-adiabatic-landau-zener-tunnelin

## 证据日志

- 2026-10-11｜r69｜回原文｜[paper:2025-2508.14212-a-unified-perspective-of-high-harmonic-generation-in-gases-a] 量子光学/光子缀饰态（Floquet）框架：以缀饰态间光子跃迁统一描述气体与固体谐波发射，为跨体系机制对照提供同一形式语言
- 2026-10-11｜r71｜仅简报｜[paper:2026-2602.14875-probing-topological-floquet-states-in-graphene-with-ultrafas] Floquet准能谱理论：用周期驱动下的准能级边带复制与能隙打开来解释太赫兹驱动诱导的拓扑相变与边界态出现。
- 2026-10-11｜r72｜回原文｜[paper:2025-2507.03791-floquet-engineering-unveiled-by-high-harmonic-generation] Floquet缀饰态理论分析：以含动态Stark位移修正的Floquet复制能带共振条件定量指认弧形特征的起源。
- 2026-10-17｜r76｜回原文｜[paper:2026-2606.31867-giant-perpendicular-edelstein-polarization-in-2d-compensated] Floquet-Kubo/非平衡格林函数响应计算：在驱动稳态中计算直流Edelstein响应张量，捕捉Floquet能带重构与边带共振增强
- 2026-10-18｜r82｜回原文｜[paper:2023-2311.13309-buildup-and-dephasing-of-floquet-bloch-bands-on-subcycle-tim] Floquet-Bloch 理论：用于刻画周期性驱动下晶体准能带结构，揭示其在亚周期尺度上的瞬态建立
- 2026-10-18｜r82｜回原文｜[paper:2023-2311.13309-buildup-and-dephasing-of-floquet-bloch-bands-on-subcycle-tim] Floquet 工程光谱学：通过光场参数调控瞬态准能带，连接能带形貌与可观测的退相动力学
- 2026-10-18｜r82｜回原文｜[paper:2024-2407.17917-optical-control-of-electrons-in-a-floquet-topological-insula] Floquet-Bloch准能带理论：把周期驱动下的能带折叠为含边带的准能谱，定量预言杂化隙位置、深度与拓扑变化
- 2026-10-18｜r84｜仅简报｜[paper:2026-2605.07190-floquet-second-order-topological-insulator-in-strained-graph] Floquet高频展开（van Vleck有效哈密顿量）：在非共振高频极限下解析给出准能谱与光致质量项，确立角模出现的参数判据。
- 2026-10-23｜r86｜仅简报｜[paper:2019-1905.05205-disorder-effects-on-the-origin-of-high-order-harmonic-genera] Floquet-Keldysh（非平衡格林函数）方法：把周期性强场作Floquet展开并在NEGF框架内同时处理强场驱动与无序散射，逐谐波解析固体电流响应。
- 2026-10-23｜r86｜仅简报｜[paper:2018-1807.02525-floquet-theoretical-formulation-and-analysis-of-high-harmoni] Floquet准能级理论：将周期驱动固体哈密顿量对角化为准能级本征态，给出任意时刻谐波电流分量的普适解析公式
- 2026-10-23｜r86｜仅简报｜[paper:2026-2607.19242-time-resolved-arpes-in-pumped-excitonic-systems-floquet-phys] Floquet 边带/复制带分析：利用边带间距（激子振荡频率而非激光频率）、出现时序与寿命，区分内禀激子场驱动与激光直接驱动的 Floquet 物理。
- 2026-10-23｜r87｜回原文｜[paper:2026-2503.04431-observation-of-non-adiabatic-landau-zener-tunnelin] Floquet 准能带（修饰态）理论：本文的关键在于把隧穿对象从裸带改为周期场修饰的准能带流形，回避交叉发生在 Floquet 边带之间。
- 2026-10-24｜r89｜仅简报｜[paper:2026-2302.03918-geometric-floquet-condition-for-quantum-adiabaticity] Floquet理论/Sambe扩展希尔伯特空间：把时间作为坐标，K = H(t) - i∂_t 的本征问题给出准能量谱与周期性本征射线，作为绝热展开的严格基。
- 2026-10-24｜r89｜仅简报｜[paper:2026-2302.03918-geometric-floquet-condition-for-quantum-adiabaticity] Floquet基下的绝热微扰展开：非绝热耦合 ⟨u_m|∂_t u_n⟩ 与准能隙之比给出跃迁幅上界，是判据推导的核心中间量。
- 2026-10-25｜r95｜仅简报｜[paper:2026-2606.31550-floquet-majorana-flat-bands-and-emergent-cooper-pair-symmetr] Floquet/Sambe空间周期驱动扩展：把BdG哈密顿量扩展到光子扇区，揭示了周期驱动使Cooper对关联流形精确加倍这一'对称性加倍'机制。
- 2026-10-25｜r95｜仅简报｜[paper:2026-2606.31550-floquet-majorana-flat-bands-and-emergent-cooper-pair-symmetr] Floquet推广的Cooper对自旋-宇称-频率分类：在Sigrist-Ueda/Balian-Werthamer分类中增加Floquet频率宇称量子数，预言奇频-奇宇称-轨道单重态新配对通道。
- 2026-10-30｜r102｜回原文｜[paper:2026-2504.06130-ultrafast-coherent-bandgap-modulation-probed-by-pa] 强场缀饰/Floquet型能带图像与非线性极化率模型耦合：把非微扰的光致能带重整与微扰展开的参量极化统一到同一框架，界定'调制区'与'探测区'的过渡。
- 2026-10-30｜r102｜仅简报｜[paper:2023-2302.00604-pseudospin-selective-floquet-band-engineering-in-black-phosp] Floquet能带理论（全对角化）：解释边带折叠、避免交叉能隙与带隙重整化的能带结构来源
- 2026-10-31｜r104｜仅简报｜[paper:2025-2505.31411-odd-parity-magnons] Floquet 高频展开：将圆偏振光约化为时间反演奇的有效磁相互作用项，给出分裂对光强与螺旋度的明确依赖。
- 2026-11-01｜r110｜仅简报｜[paper:2026-2605.31411-odd-parity-magnons] 圆偏振光 Floquet 调控：作为非平衡手段破坏有效时间反演、打开拓扑磁振子能隙，提示光控磁振子拓扑的光学路径。
- 2026-11-01｜r112｜仅简报｜[paper:2024-2501.03798-build-up-and-dephasing-of-floquet-bloch-bands-on-subcycle-ti] Floquet-Bloch 准能带分析（E(k)+nħω 复制带）：把观测边带映射回准能带结构，量化修饰带随场包络的时序演化。
- 2026-11-01｜r112｜仅简报｜[paper:2026-2604.05244-edge-universality-in-floquet-sideband-spectra] Floquet 边带占据分析：将边带指标 n 视为离散自由度，定义了 Fermi 边附近边带占据谱这一问题框架。
- 2026-11-06｜r116｜仅简报｜[paper:2024-2410.17747-transition-from-antiferromagnets-to-altermagnets-symmetry-br] Floquet周期驱动工程：提出用周期性光场动力学破缺PT/tT对称性，实现光诱导的AFM→AM瞬态转变，是光控物态调控的新对称性机制。
- 2026-11-07｜r117｜仅简报｜[paper:2025-2508.01783-floquet-theory-and-applications-in-open-quantum-and-classica] GKSL 量子主方程（Floquet 表象）：将 Lindblad 耗散写入 Floquet 基，严格刻画周期驱动的非平衡稳态，是激光驱动耗散固态体系的标准理论工具（fallback：LLM 融合失败，附录式追加）
- 2026-11-07｜r117｜仅简报｜[paper:2025-2508.01783-floquet-theory-and-applications-in-open-quantum-and-classica] Floquet 高频展开 / van Vleck 有效哈密顿量：在 Ω 大于带宽时给出近解析有效哈密顿量，量化光子缀饰、能带反转与有效规范场的生成（fallback：LLM 融合失败，附录式追加）
- 2026-11-07｜r117｜仅简报｜[paper:2025-2508.01783-floquet-theory-and-applications-in-open-quantum-and-classica] 逆法拉第效应的 Floquet 边带理论：阐明圆偏振光诱导瞬态磁化的微观机制，连接光学驱动与磁性调控，手性、失谐、散射时间决定磁化符号与幅度（fallback：LLM 融合失败，附录式追加）
- 2026-11-07｜r120｜仅简报｜[paper:2024-2411.13954-light-induced-renormalization-of-the-band-structure-of-chira] Floquet 准能带/光致能带重整化分析：把含时能带映射为准能谱，量化带隙与自旋劈裂随场强、频率的重整及副本能带杂化。
- 2026-11-07｜r122｜仅简报｜[paper:2025-2507.08635-dynamical-symmetries-in-laser-harmonic-generation-via-a-cubi] Floquet定理：把周期驱动下的谐波产生纳入Floquet准能图像，给出频率选择的等价判据。
- 2026-11-08｜r123｜仅简报｜[paper:2026-2611.00354-a-julia-implementation-of-floquet-bloch-theory-for] Fourier-Sambe 频域 Floquet 展开：将含时哈密顿量在光子复本空间展开并对角化 Floquet 矩阵，直接获得准能带与 Floquet 态，避免长时域演化即可得到稳态谐波响应。
- 2026-11-08｜r123｜仅简报｜[paper:2026-2611.00354-a-julia-implementation-of-floquet-bloch-theory-for] Floquet-Bloch 理论：结合 Bloch 定理与 Floquet 定理对强场驱动的周期晶体逐 k 点求解，给出准能谱的布里渊区结构。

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
- [[Berry]]
- [[Berry曲率]]
- [[Berry曲率热点处的非绝热Hall效应（Floquet-Bloch Wilson loop有效性相关）]]
- [[Chern数]]
- [[Dynamic moiré-like band modulation in Dirac materials via multi-beam optical interference]]
- [[Floquet工程]]
- [[Floquet能带工程]]
- [[Floquet边带]]
- [[Geometric Floquet condition for quantum adiabaticity]]
- [[Lewenstein]]
- [[Lewenstein模型]]
- [[MnPS3]]
- [[Observation of Floquet-induced gap in graphene]]
- [[arpes]]
- [[交变磁体]]
- [[光致反常霍尔效应]]
- [[半导体Bloch方程]]
- [[双色调Floquet驱动在2D补偿磁体中产生巨垂直Edelstein极化]]
- [[反常霍尔效应]]
- [[强场驱动]]
- [[拓扑绝缘体]]
- [[拓扑表面态]]
- [[相位匹配]]
- [[自旋劈裂]]
- [[黑磷中赝自旋选择的Floquet能带工程]]
<!-- /linsai-wikilinks -->

---
title: "floquet-engineering"
type: "methods"
created: "2026-09-06T07:31:00Z"
updated: "2026-10-23T20:03:22Z"
tags: ["方法学", "type/method"]
related: ["2026-2608_11192-floquet-engineering-of-topological-phases-and-magneto-optica", "2026-s41567-026-03429-7-optical-control-of-electrons-in-a-floquet-topological-insula", "2311.13309", "2407.17917", "2502.11967", "2503.21698", "2504.00122", "2505.19894", "2506.02238", "2507.03791", "2508.14212", "2510.02452", "2602.14875", "2602.20862", "2603.28725", "2603.29106", "2606.31867", "2607.02717", "2607.19483", "2607.19897", "2608.11192", "2609.06480", "2609.17500", "2609.28293", "Berry曲率", "Berry曲率热点处的非绝热Hall效应（Floquet-Bloch Wilson loop有效性相关）", "Chern数", "Dynamic moiré-like band modulation in Dirac materials via multi-beam optical interference", "Floquet边带", "Lewenstein模型", "MnPS3", "Observation of Floquet-induced gap in graphene", "arpes", "交变磁体", "光致反常霍尔效应", "双色调Floquet驱动在2D补偿磁体中产生巨垂直Edelstein极化", "反常霍尔效应", "拓扑绝缘体", "相位匹配"]
source_raw: ""
growth_stage: "mature"
confidence: 0.9
updated_at: "2026-10-23T20:03:22Z"
settled_count: 29
aliases: ["Floquet 工程化", "Floquet工程", "Floquet理论"]
---

<!-- methods-settle:v1 -->

## 原理

Floquet工程以周期光场将固体哈密顿量化为Floquet-Bloch准能级与边带（高频非共振时Floquet-Magnus/van Vleck展开可将其约化为静态有效哈密顿量，用于调控拓扑、Berry曲率、自旋轨道耦合、磁序、RKKY、频率转换与moiré能带），Floquet-Keldysh非平衡格林函数可同时处理强场驱动和无序散射并逐谐波求得电流响应，Floquet准能级理论可给出任意时刻的谐波电流解析分量，强场下隧穿对象由裸带改为周期场修饰的准能带流形、回避交叉发生在Floquet边带之间并成为非绝热Landau-Zener隧穿通道（瞬时Floquet态理论可追踪非微扰区实时激发路径），而结合边带间距、出现时序与寿命的复制带分析能够区分激光直接驱动和泵浦激子内禀振荡场产生的Floquet物理。

## 参数表

| 参数 | 数值 | 出处 |
| --- | --- | --- |
| 圆偏振场在Dirac点打开的手征质量隙宽标度律 | ∝ E²/Ω³ | paper:2026-2609.17500-visualizing-berry-curvature-in-a-floquet-chern-insulator |
| 含相互作用体系驱动响应区划分 | 低频区 ℏΩ≪U；中间区 ℏΩ∼U；高频非共振区 ℏΩ≫U | paper:2026-2607.02717-correlation-induced-topological-reconstruction-in-a-periodic |
| d/g/i波交变磁体光致高阶SOC导致的低能带Chern数改变 | ΔC=±1/±2/±3 | paper:2025-2504.00122-dynamical-generation-of-higher-order-spin-orbit-couplings-to |
| Floquet周期驱动假设成立所需强场脉冲的最少光周期数 | 10–15个光周期（对应数十飞秒或更长的激光脉冲） | paper:2025-2505.19894-laser-dressed-partial-density-of-states |
| 强驱动JC模型中的驱动强度示例 | Ω_L=0.2ω_eg | paper:2026-2609.06480-quantum-optics-of-harmonic-generation-in-the-strongly-driven |
| 单层1T′-MoS2平衡QSH态带隙 | 0.1–0.3 eV | paper:2025-2511.15268-photoinduced-topological-phase-transition-in-monolayer-1t-mo |
| 2D d波交变磁体RKKY光剪裁模型中的交变磁强度β | 0.5 | paper:2025-2503.21698-anisotropic-light-tailored-rkky-interaction-in-two-dimension |
| 2D d波交变磁体RKKY光剪裁模型中的Rashba自旋轨道耦合λ | 0.5 eV·Å | paper:2025-2503.21698-anisotropic-light-tailored-rkky-interaction-in-two-dimension |
| 石墨烯中实验观测的Floquet光致能隙 | 241±18 meV | paper:2026-2603.28725-observation-of-floquet-induced-gap-in-graphene |
| 气体HHG量子光学缀饰态模型中的电子返回轨迹截断 | 电离后半个驱动光周期内 | paper:2025-2508.14212-a-unified-perspective-of-high-harmonic-generation-in-gases-a |
| 双色Floquet驱动激活的垂直Edelstein极化幅值 | 0.5–1.5 µB | paper:2026-2606.31867-giant-perpendicular-edelstein-polarization-in-2d-compensated |
| Bi2Te3拓扑表面态亚周期tr-ARPES实验中的MIR光子能量 | ℏΩ_MIR=0.1 eV（Ω_MIR/2π=25 THz） | paper:2023-2311.13309-buildup-and-dephasing-of-floquet-bloch-bands-on-subcycle-tim |

## 适用边界

Floquet-Magnus与van Vleck静态有效哈密顿量通常限于高频非共振区，低频或共振区、Berry曲率热点及强场非绝热区须采用完整Floquet、Floquet-Keldysh非平衡格林函数或非绝热处理；当场强增大到缀饰态间出现非绝热Landau-Zener隧穿时绝热Floquet演化失效，低场下的微扰缀饰图像（如Autler-Townes劈裂）不再适用，须改用瞬时Floquet态等非绝热描述，且金属中负实部介电函数使光场与自由电子屏蔽响应纠缠、场增强呈非局域性；Floquet-Keldysh虽可纳入强场和无序散射但仍以周期驱动为前提，边带归属也须联合边带间距、出现时序和寿命判断，尤其泵浦激子体系中若复制带间距对应激子振荡频率而非激光频率，就不能解释为激光直接驱动的Floquet边带，而moiré远程带收敛性、磁性体系SOC条件及有限脉冲寿命仍构成额外限制。

## 代表作

- paper:2019-1905.05205-disorder-effects-on-the-origin-of-high-order-harmonic-genera
- paper:2018-1807.02525-floquet-theoretical-formulation-and-analysis-of-high-harmoni
- paper:2026-2607.19242-time-resolved-arpes-in-pumped-excitonic-systems-floquet-phys
- paper:2026-s41567-026-03429-7-optical-control-of-electrons-in-a-floquet-topological-insula
- paper:2025-2506.02238-non-adiabatic-hall-effect-at-berry-curvature-hot-spot-relate
- paper:2025-2511.23471-wilson-loops-symmetries-and-selective-bulk-boundary-correspo
- paper:2026-2609.17500-visualizing-berry-curvature-in-a-floquet-chern-insulator
- paper:2026-2602.14875-probing-topological-floquet-states-in-graphene-with-ultrafas

## 证据日志

- 2026-09-26｜r39｜回原文｜[paper:2025-2505.07189-unified-theory-of-the-photovoltaic-hall-effect-by-field-and] Floquet光缀饰能带（光致Berry曲率）：用圆偏振光对能带的有效缀饰描述螺旋度依赖的曲率修正，给出CPGE型霍尔电流的微观来源。
- 2026-09-26｜r40｜回原文｜[paper:2025-2511.15268-photoinduced-topological-phase-transition-in-monolayer-1t-mo] Floquet理论+van Vleck高频展开：对非共振圆偏振驱动生成等效静态哈密顿量修正，解析导出光致Haldane型质量项及其自旋/谷符号结构。
- 2026-09-26｜r41｜回原文｜[paper:2022-2207.02830-enhancement-of-high-harmonic-generation-in-bulk-floquet-syst] Floquet理论与准能带边带分析：以nħΩ边带结构解析定位增强峰位（m光子共振于带隙），为数值结果提供机制解释。
- 2026-09-26｜r41｜回原文｜[paper:2022-2207.02830-enhancement-of-high-harmonic-generation-in-bulk-floquet-syst] 双场驱动方案（Floquet驱动+线偏振HHG探针）：给出实验可行的主动调控路线：通过选择辅助驱动的频率、幅度与偏振设计谐波增强窗口。
- 2026-09-27｜r44｜回原文｜[paper:2025-2503.21698-anisotropic-light-tailored-rkky-interaction-in-two-dimension] Floquet 高频展开（Floquet-Magnus）：将圆偏振光严格映射为有效 Rashba 自旋轨道耦合项，实现无加热的等效哈密顿量重构。
- 2026-09-27｜r44｜回原文｜[paper:2026-2602.20862-efficient-two-color-floquet-control-of-the-rkky-interaction] Floquet 非微扰能带工程：将周期驱动映射为等效静态哈密顿量，给出 Floquet 准能带及其重构费米面，作为 RKKY 调控的载体。
- 2026-10-03｜r50｜仅简报｜[paper:2026-2609.16758-floquet-spin-antiferroelectric-phase-in-collinear-antiferrom] Floquet有效哈密顿量理论（高频Magnus展开）：解析给出周期驱动诱导的自旋依赖极化项及该相出现的对称性判据
- 2026-10-03｜r50｜仅简报｜[paper:2026-2609.16758-floquet-spin-antiferroelectric-phase-in-collinear-antiferrom] 第一性原理Floquet计算（Floquet-DFT）：在单层MnPS3上定量证实自旋分辨面内极化可实现，并界定实验可及的光场参数窗口
- 2026-10-03｜r52｜仅简报｜[paper:2024-2501.03798-build-up-and-dephasing-of-floquet-bloch-bands-on-subcycle-ti] Floquet-Bloch / Volkov 缀饰态理论分析：用于区分固体内的真实 Floquet 副带与真空中的激光辅助光发射旁带，并提取瞬态能隙与失相时间。
- 2026-10-03｜r53｜仅简报｜[paper:2026-2604.05244-edge-universality-in-floquet-sideband-spectra] Floquet边带谱学：边带占据序列是实验可测的量，构成检验关联核结构与边沿统计的直接窗口。
- 2026-10-04｜r56｜仅简报｜[paper:2024-1906.12135-low-frequency-and-moiré-floquet-engineering-a-review] Floquet-Magnus高频展开：作为基准方法给出光修饰能带的高频近似，并界定其适用边界。
- 2026-10-04｜r56｜仅简报｜[paper:2023-2302.00604-pseudospin-selective-floquet-band-engineering-in-black-phosp] Floquet-Bloch能带理论模拟：复现光致避免交叉与能带重整化，定量验证杂化强度由带间跃迁矩阵元决定。
- 2026-10-04｜r58｜仅简报｜[paper:2026-2603.29106-exploring-non-trivial-band-structure-and-spin-polarizations] Floquet 周期驱动理论：将各向异性线偏振光作为周期驱动，解析给出准能带结构与光致能隙的参数依赖。
- 2026-10-09｜r60｜仅简报｜[paper:2026-2609.28293-dynamic-moiré-like-band-modulation-in-dirac-materials-via-mu] Floquet高频展开/缀饰态方法：将时间周期驱动映射为等效静态超晶格哈密顿量，是光学moiré能带计算的核心工具
- 2026-10-09｜r60｜仅简报｜[paper:2026-2601.03104-floquet-engineering-of-twisted-mote2-homobilayer-with-circul] Floquet高频展开（Floquet-Magnus/van Vleck等效哈密顿量）：构造光缀饰莫尔能带的静态等效哈密顿量，并暴露出展开收敛性依赖于是否包含导带等远程能带的虚跃迁。
- 2026-10-10｜r63｜仅简报｜[paper:2026-2609.28680-altermagnetic-kondo-logic-via-floquet-symmetry-conversion] Floquet理论/高频有效哈密顿量展开：周期驱动改变宿主对称性类别，把动量反对称自旋分裂转化为有效净自旋劈裂，是全文核心对称性工程工具。
- 2026-10-10｜r66｜仅简报｜[paper:2024-2403.09935-topological-frequency-conversion-in-rhombohedral-multilayer] Floquet 边带分辨陈数理论：把强驱动下周期演化带的拓扑响应归结为边带分辨陈数 C_n，为量子化频率转换给出选择定则与幅值公式。
- 2026-10-10｜r67｜仅简报｜[paper:2026-2603.28725-observation-of-floquet-induced-gap-in-graphene] Floquet-Bloch理论（扩展区图像）：提供准能量ħω折叠与交叉处avoided crossing的分析框架，定量拟合出241±18 meV能隙并提取耦合强度。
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

<!-- /methods-settle:v1 -->

<!-- linsai-wikilinks -->
## 关联概念

- [[2026-2608_11192-floquet-engineering-of-topological-phases-and-magneto-optica]]
- [[2026-s41567-026-03429-7-optical-control-of-electrons-in-a-floquet-topological-insula]]
- [[2311.13309]]
- [[2407.17917]]
- [[2502.11967]]
- [[2503.21698]]
- [[2504.00122]]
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
- [[Floquet边带]]
- [[Lewenstein模型]]
- [[MnPS3]]
- [[Observation of Floquet-induced gap in graphene]]
- [[arpes]]
- [[交变磁体]]
- [[光致反常霍尔效应]]
- [[双色调Floquet驱动在2D补偿磁体中产生巨垂直Edelstein极化]]
- [[反常霍尔效应]]
- [[拓扑绝缘体]]
- [[相位匹配]]
<!-- /linsai-wikilinks -->

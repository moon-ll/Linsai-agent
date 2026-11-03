---
title: "floquet-engineering"
type: "methods"
created: "2026-09-06T07:31:00Z"
updated: "2026-11-02T04:50:31Z"
tags: ["方法学", "type/method"]
related: ["2018-1807.02525-floquet-theoretical-formulation-and-analysis-of-high-harmoni", "2019-1905.05205-disorder-effects-on-the-origin-of-high-order-harmonic-genera", "2026-2503_04431-observation-of-non-adiabatic-landau-zener-tunnelin", "2026-2607.19242-time-resolved-arpes-in-pumped-excitonic-systems-floquet-phys", "2026-2608_11192-floquet-engineering-of-topological-phases-and-magneto-optica", "2026-s41567-026-03429-7-optical-control-of-electrons-in-a-floquet-topological-insula", "2302.00604", "2302.03918", "2311.13309", "2407.17917", "2502.11967", "2503.04431", "2503.21698", "2504.00122", "2504.06130", "2505.19894", "2506.02238", "2507.03791", "2508.14212", "2510.02452", "2602.14875", "2602.20862", "2603.28725", "2603.29106", "2606.31867", "2607.02717", "2607.19483", "2607.19897", "2608.11192", "2609.06480", "2609.17500", "2609.28293", "Berry", "Berry曲率", "Berry曲率热点处的非绝热Hall效应（Floquet-Bloch Wilson loop有效性相关）", "Chern数", "Dynamic moiré-like band modulation in Dirac materials via multi-beam optical interference", "Floquet能带工程", "Floquet边带", "Lewenstein", "Lewenstein模型", "MnPS3", "Observation of Floquet-induced gap in graphene", "arpes", "交变磁体", "光致反常霍尔效应", "半导体Bloch方程", "双色调Floquet驱动在2D补偿磁体中产生巨垂直Edelstein极化", "反常霍尔效应", "强场驱动", "拓扑绝缘体", "拓扑表面态", "相位匹配", "自旋劈裂", "黑磷中赝自旋选择的Floquet能带工程"]
source_raw: ""
growth_stage: "mature"
confidence: 0.9
updated_at: "2026-11-01T10:27:10Z"
settled_count: 35
aliases: ["Floquet 工程化", "Floquet工程", "Floquet理论"]
---

<!-- methods-settle:v1 -->

## 原理

Floquet工程以周期光场将固体哈密顿量化为Floquet-Bloch准能级与边带，其严格基础是Sambe扩展希尔伯特空间中把时间作为坐标的 K = H(t) − i∂_t 本征问题（给出准能量谱与周期性本征射线并作为绝热展开的严格基），将该Sambe扩展推进到BdG哈密顿量的光子扇区可精确加倍Cooper对关联流形（对称性加倍机制）并在Sigrist-Ueda/Balian-Werthamer自旋-宇称分类中新增Floquet频率宇称量子数、预言奇频-奇宇称-轨道单重态新配对通道及Floquet Majorana平带，高频非共振时Floquet-Magnus/van Vleck展开可将其约化为静态有效哈密顿量用于调控拓扑、Berry曲率、自旋轨道耦合、磁序、RKKY、频率转换、moiré能带与磁激发谱（如将圆偏振光约化为时间反演奇的有效磁相互作用项，使奇宇称磁振子分裂具有对光强与螺旋度的明确依赖，并以非平衡手段破坏有效时间反演、打开拓扑磁振子能隙，构成光控磁振子拓扑的光学路径），Floquet基下的绝热微扰展开以非绝热耦合⟨u_m|∂_t u_n⟩与准能隙之比给出跃迁幅上界（几何Floquet绝热性判据的核心中间量），Floquet-Keldysh非平衡格林函数可同时处理强场驱动和无序散射并逐谐波求得电流响应，Floquet准能级理论可给出任意时刻的谐波电流解析分量，强场下隧穿对象由裸带改为周期场修饰的准能带流形、回避交叉发生在Floquet边带之间并成为非绝热Landau-Zener隧穿通道（瞬时Floquet态理论可追踪非微扰区实时激发路径），结合边带间距、出现时序与寿命的复制带分析能够区分激光直接驱动和泵浦激子内禀振荡场产生的Floquet物理，其中E(k)+nħω复制带映射可将观测边带归回准能带结构并量化修饰带随场包络的时序建立与失相，进一步把边带指标n视为离散自由度可在Fermi边附近定义边带占据谱这一实验可测量、构成检验Floquet关联核结构与边沿统计的直接窗口，全对角化Floquet能带理论可解释边带折叠、回避交叉隙与带隙重整化的能带结构来源（如黑磷赝自旋选择能带工程），而纳入光学Stark与Bloch-Siegert位移的Floquet哈密顿量（与半导体Bloch方程微扰解联用，给出强度依赖二阶极化率 |χyyy|² = |χint(1+αI)|²）进一步把非微扰光致能带重整与微扰参量极化统一到同一框架，表明弱场相干光-物质相互作用亦能重整晶体能带结构（激子共振附近SHG偏离二次方功率标度即为其表现），据此界定光谱学中'调制区'与'探测区'的过渡。

## 参数表

| 参数 | 数值 | 出处 |
| --- | --- | --- |
| 圆偏振场在Dirac点打开的手征质量隙宽标度律 | ∝ E²/Ω³ | paper:2026-2609.17500-visualizing-berry-curvature-in-a-floquet-chern-insulator |
| 含相互作用体系驱动响应区划分 | 低频区 ħΩ≪U；中间区 ħΩ∼U；高频非共振区 ħΩ≫U | paper:2026-2607.02717-correlation-induced-topological-reconstruction-in-a-periodic |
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

Floquet-Magnus与van Vleck静态有效哈密顿量（含圆偏振光约化出的时间反演奇有效磁相互作用项及其打开的拓扑磁振子能隙，其成立同样以高频非共振展开收敛为前提）通常限于高频非共振区，低频或共振区、Berry曲率热点及强场非绝热区须采用完整Floquet、Floquet-Keldysh非平衡格林函数或非绝热处理，Floquet基下绝热演化成立的定量前提是各时刻非绝热耦合⟨u_m|∂_t u_n⟩与准能隙之比足够小、一旦准能隙变小（如缀饰态回避交叉处）或耦合过大该跃迁幅上界判据即被突破并发生非绝热Landau-Zener隧穿而低场微扰缀饰图像（如Autler-Townes劈裂）随之失效，金属中负实部介电函数使光场与自由电子屏蔽响应纠缠、场增强呈非局域性，Floquet-Keldysh与Floquet-BdG光子扇区扩展均以周期驱动的Sambe框架为前提，边带归属须联合边带间距、出现时序和寿命判断（泵浦激子体系中复制带间距对应激子振荡频率而非激光频率时不能解释为激光直接驱动的Floquet边带），且E(k)+nħω复制带映射与Fermi边附近的边带占据谱分析依赖能分辨边带结构的时间分辨测量及Fermi边区域的恰当定义，moiré远程带收敛性、磁性体系SOC条件及有限脉冲寿命构成额外限制；以谐波功率标度ξ=n划分微扰/强场区亦非绝对界标——激子共振附近相干光学Stark与Bloch-Siegert带隙调制可在弱场微扰区使SHG偏离ξ=2的二次方标度、'非侵入探测'假设随之失效，须以强度依赖极化率|χyyy|²=|χint(1+αI)|²描述调制区与探测区之间的过渡。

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
- [[Floquet能带工程]]
- [[Floquet边带]]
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

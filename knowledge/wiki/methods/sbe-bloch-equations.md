---
title: "sbe-bloch-equations"
type: "methods"
created: "2026-09-20T03:03:21Z"
updated: "2026-11-02T04:50:31Z"
tags: ["方法学", "type/method"]
related: ["1409.2725", "1809.08109", "2021-2112_01745-high-harmonic-spectroscopy-of-light-driven-nonlinear-anisotr", "2023-2310_17007-unambiguous-discrimination-of-high-harmonic-generation-mecha", "2024-s41567-024-02640-8-ultrafast-high-harmonic-spectroscopy-of-solids", "2025-2510_12443-self-attention-enabled-quantum-path-analysis-of-high-harmoni", "2025-2512_01712-effects-of-zero-point-motion-in-the-high-harmonic-generation", "2026-2609.20085-transient-high-harmonic-generation-from-solids-fro", "2109.04508", "2111.10986", "2112.01745", "2310.17007", "2401.12929", "2405.17673", "2408.09364", "2410.11542", "2410.17077", "2501.06885", "2503.11432", "2504.01640", "2508.07869", "2508.16494", "2510.12443", "2510.15207", "2510.22064", "2511.05112", "2511.13114", "2512.01712", "2512.15370", "2602.22463", "2604.13901", "2609.20085", "2610.15251", "5-11", "Berry", "Berry 曲率", "Nodal-Line Semimetals 的非线性光学谱学：NbSi_xTe_2 二维节线半金属的 HHG 理论", "PLAN", "TDDFT", "TDSE", "Unveiling the Role of Electron-Phonon Scattering in Dephasing High-Order Harmonics in Solids", "Vampa", "strong-field-ionization", "半导体Bloch方程", "单色激光场调控固体电子动力学以优化阿秒脉冲产生", "反常速度", "固体超快高次谐波光谱学", "固体高次谐波", "固体高次谐波产生", "带内/带间电流分解", "带内载流子动力学对二维材料光学性质的影响：I. 一般理论", "强驱动固体中电子—空穴相干性的探测", "扭曲双层石墨烯中高次谐波产生的激光椭圆率依赖", "拓扑表面态", "波形控制", "莫尔超晶格", "谷分辨高次谐波：探测 Dirac 锥之外的对称性破缺", "谷极化", "阿秒瞬态吸收", "非线性光学", "高次谐波产生", "高次谐波光谱学"]
source_raw: ""
growth_stage: "mature"
confidence: 0.9
updated_at: "2026-11-01T06:40:55Z"
settled_count: 40
aliases: ["SBE", "半导体布洛赫方程"]
---

<!-- methods-settle:v1 -->

## 原理

半导体布洛赫方程（k 空间含时密度矩阵传播，Houston 基或长度/Wannier 规范，亦可实现为含时紧束缚+密度矩阵模拟，属 TDSE/密度矩阵/TDDFT 三类固体 HHG 模拟中的密度矩阵类）在强场下以长度规范非微扰时间演化直接获得含高阶谐波成分的电流、绕开微扰展开阶数限制，长度规范方程显含带间相位积累、偶极诱导跃迁、带内加速（iF·∇k）与唯象退相四项，Houston 基形式确立为强场下布居与相干演化的标准框架（各 k 点方程解耦便于并行，配合 FFT 插值矩阵元后计算量可与稳态基相当，且已有并行开源实现），演化带间极化与载流子布居（含自旋与谷分辨），统一描述带间极化—带内电流耦合与退相干，定量分解带内/带间电流以实现固体 HHG 机制归属、偏振—自旋/谷极化映射与 T2/γ(k) 假设检验，含带内电流、带间极化与唯象失相的 SBE 可同时再现谐波谱与非线性吸收的角度/强度依赖，并作为连接 HHG 与 ATAS/ATRS 的主流理论桥梁；多带/含 e-h 关联扩展推广至莫尔、节线/Weyl/磁性 WSM、Haldane 拓扑、倾斜-劈裂 Weyl 锥（手性光发射）、自旋-动量锁定 massive Dirac 拓扑表面态（偶次谐波源于带内自旋织构非线性电流）、拓扑能带高次谐波光谱（Houston 基分离带内/带间电流定位拓扑信号通道，2401.01100，简报级）及单层/双层 TMD 层依赖响应，并延伸为半导体万尼尔方程（SWE）等价性交叉验证基准与单层 hBN 两带固体阿秒脉冲优化正向设计工具；表象与参考系进一步扩展：激子基 SBE 在激子表象求解密度矩阵动力学、统一覆盖从微扰区到饱和/非微扰区的 SHG 与 THG 强度依赖响应（2511.05112，简报级），共动（加速）参考系 SBE 把带内加速严格变换为含时失谐与含时相位、将强场两带问题化为解析可控的驱动二能级形式（2501.06885，简报级）；唯象 T2 物理地位经澄清：几飞秒级均匀 T2 拟合实为空间/传播诱导轨迹过滤与零点涨落系综平均效应的有效参数化（零温量子抖动无需附加退相即可产生干净谐波谱），实空间视角新证据进一步表明微观实空间退相干可直接替换拟合实验所需的超短唯象 T2（2410.04512，简报级），且长度规范两能级有质量 Dirac 模型的 SBE 模拟证实带内电流与带间极化相干相消可在小多光子数 M、大强场参数 ζ 区高效抑制谐波谱（特征谱肩结构），增大退相（减小 T2）反而解除相消干涉使被抑制谐波再入（再入强度遵从 ∼(ωT2)^−1 幂律、构成退相强度实验可测特征）；Wannier 规范退相算符经系统性诊断与修正：常数退相算符（CDO）在带简并/交叉处数学上不适定、平滑退相算符（SDO，随能级差平滑衰减、简并带退相归零）消除载流子分布伪影并显著加速计算而对高次谐波谱影响甚微（2503.11432 与 2508.07869 原文确认）；GaAs 单粒子 SBE 经典模拟与超快光谱量子模拟定量一致、可作为量子模拟可行性的经典对照基准；多带 SBE 在强场固态 HHG 建模中再现实验谐波相位结构、把谐波谱与多带布居、带间耦合矩阵元和光驱动瞬态带结构定量关联（2022.01010/2309.00734，简报级）；多带 TDSE/SBE 新近用于 ZnO 取向分辨 HHG 实验解读：同时求解带内电流与带间极化相干动力学并分解两通道贡献以定位各向异性来源（源于 ZnO 能带固有各向异性及多耦合价带向导带的隧穿跃迁），与 ELI-ALPS 实验（3.2 μm MIR、45 fs 少周期脉冲、约 1 TW/cm²、50 μm 透射样品）定性一致地再现谐波强度对偏振角的强依赖：c-cut（0001 面）仅奇次谐波（13/15/17/19 阶）且带隙以上强调制显著、a-cut（1120 面）极性晶体出奇偶次谐波（13–19 阶），但实测信号四重对称而六角晶格下模型给出三重调制、偏差或源于对激光波长与峰值强度的敏感依赖（2512.15370 原文确认）；带内电流—带间极化通道分离论证框架亦被引用于单层 WS2 应变与双色场正交控制研究，但 2511.13114 经原文定位核对实为 rt-TDDFT（Octopus、ALDA）而非 SBE，其张应变增强带内电流、Berry 曲率重塑放大反常速度使垂直偏振谐波近 2 倍放大、双色场相对相位提供电子-空穴量子相干亚飞秒开关等结论应记为 rt-TDDFT 证据、不计入 SBE 方法能力（简报的方法学归属以原文为准修正）。

## 参数表

| 参数 | 数值 | 出处 |
| --- | --- | --- |
| 磁性WSM两带d·σ模型晶格常数 a=b | 3.437 Å | paper:2021-2112.01745 |
| 磁性WSM两带d·σ模型晶格常数 c | 11.646 Å | paper:2021-2112.01745 |
| 磁性WSM模型跃迁积分 tx/ty/tz | 1.88 / 0.49 / 0.16 eV | paper:2021-2112.01745 |
| 磁性WSM模型Weyl点位置 | (±0.2 rad/au, 0, 0) | paper:2021-2112.01745 |
| MoS2 唯象退相时间 T2 | 100 fs | 方法页存档摘要（早期证据，出处待回原文回溯） |
| NbSe2 唯象退相时间 T2 | 10 fs | 方法页存档摘要（早期证据，出处待回原文回溯） |
| 多Weyl体系唯象退相时间 T2 | 1.5 fs | 方法页存档摘要（早期证据，出处待回原文回溯） |
| 倒空间均匀k无关T2拟合实验的典型量级 | 几飞秒量级（order of a few fs） | paper:2026-2609.20085 |
| Vampa等拟合实验所需唯象退相时间 T2 | ≈4 fs | paper:2025-2512.01712 |
| Floss等含宏观光传播模拟所用 T2 | 10 fs | paper:2025-2512.01712 |
| Du & Ma 声学晶格振动等效退相时间（室温，1D碳链） | ~25 fs | paper:2025-2512.01712 |
| Du & Ma 1D碳链 Debye 温度 Θ | 150 K | paper:2025-2512.01712 |

## 适用边界

非微扰优势依赖给定能带结构与相干平均场泵浦近似（静态材料势、忽略载流子-载流子相互作用、非相对论与偶极近似），唯象退相 T2 取值材料依赖（MoS2 100 fs、NbSe2 10 fs、多 Weyl 1.5 fs）且倒空间均匀 T2 拟合实验典型仅几飞秒、实为空间/传播诱导轨迹过滤与零点涨落系综平均的有效参数化（相位失配、吸收与驱动强度空间变化可模仿短 T2、仅凭谐波产率无法区分传播效应与微观退相干），退相对谐波谱作用非单调（相干相消抑制与退相再入、再入签名作为退相强度实验探针尚待实验验证），微观实空间退相干可替换超短拟合 T2 的结论（2410.04512）目前为仅简报级证据待回原文核对；Wannier 规范数值实现中 CDO 在带简并/交叉处不适定、在回避交叉附近诱发载流子分布尖锐折痕，需以 SDO 类按能级差平滑的退相算符修正，且基于无场态的唯象退相算符不满足规范不变性；带内/带间电流分解依赖基选取、仅总电流为可观测量、两通道动态互馈、机制指认依赖模型解释而非唯一实验观测，k 空间长度规范位置算符在周期边界下不适定且带数收敛与结构规范歧义显著，Weyl/磁性 WSM/节线/莫尔、倾斜-劈裂 Weyl 锥及 massive Dirac 表面态等扩展依赖两带/紧束缚极简模型与唯象退相、仅再现趋势，相干抑制与退相再入结论出自无量纲模型体系属模型级趋势而非真实材料从头定量预测，拓扑能带 HHG 通道定位（2401.01100）、TMD 层依赖通道分解与 SBE 同时再现 HHG 谱及非线性吸收角度/强度依赖（2303.10956）、GaAs 量子模拟单粒子层面对照、SBE 再现实验谐波相位结构并关联瞬态带结构（2022.01010 与 2309.00734 为同工作前后版）均为仅简报级证据待回原文核对；2511.13114 经原文定位核对实际为 rt-TDDFT（Octopus、ALDA）、其结论不构成 SBE 的数值验证或能力背书；ZnO 取向分辨对照（2512.15370，回原文）与实验仅定性一致——角对称性定量再现（实测四重 vs 模型三重）尚待参数精调；本轮两项新扩展均为仅简报级证据待回原文核对：共动（加速）参考系把带内加速变换为含时失谐与含时相位的解析约化目前限于强场两带问题、其对光学传播中载流子动力学影响的结论待原文验证，激子基 SBE 统一覆盖微扰至饱和/非微扰区 SHG/THG 强度依赖的适用范围与前提亦待原文确认。

## 代表作

- paper:2018-1809.08109-reciprocal-space-trajectory-perspective-on-high-harmonic-gen
- paper:2025-2510.22064-semiconductor-wannier-equations-a-real-time-real-space-appro
- paper:2025-2504.01640-controlling-photoexcited-electron-spin-by-light-polarization
- paper:2023-2310.17007-unambiguous-discrimination-of-high-harmonic-generation-mecha
- paper:2024-s41567-024-02640-8-ultrafast-high-harmonic-spectroscopy-of-solids
- paper:2024-2405.17673-ultrafast-high-harmonic-spectroscopy-of-solids
- paper:2024-PhysRevB.110.035405-moiré-excitons-in-biased-twisted-bilayer-graphene-under-a
- paper:2026-2604.13901-contrasting-ultrafast-light-driven-electron-hole-interaction

## 证据日志

- 2026-10-17｜r75｜仅简报｜[paper:2024-110.115415-dependence-of-high-harmonic-generation-in-twisted-bilayer-gr] 半导体布洛赫方程（密度矩阵，长度规范）：在任意偏振（含椭圆）驱动下自洽演化带内/带间电流，直接给出谐波谱与偏振。
- 2026-10-17｜r75｜仅简报｜[paper:2024-109.043102-angle-dependent-high-order-harmonic-generation-in-a-topologi] 含时强场固体HHG模拟（半导体布洛赫方程/含时密度泛宗类方法）：对不同偏振角做全谱演化计算，是定量验证差分信号消失、排除数值伪信号的核心工具。
- 2026-10-17｜r77｜仅简报｜[paper:2025-s10043-025-01020-8-tuning-high-harmonic-generation-via-interlayer-spacing-in-aa] 多带半导体布洛赫方程（SBE）：在多带框架下同时演化带间极化与带内电流，定量给出层间距依赖的谐谱及其干涉结构。
- 2026-10-17｜r77｜仅简报｜[paper:2022-2109.04508-probing-electron-hole-coherence-in-strongly-driven-solids] 半导体Bloch方程（SBE）密度矩阵模拟：区分相干带间极化与非相干载流子布居，复现Pauli阻塞导致的阶数依赖抑制并约束T2。
- 2026-10-17｜r78｜仅简报｜[paper:2024-2405.17673-ultrafast-high-harmonic-spectroscopy-of-solids] 半导体布洛赫方程(SBE)模拟：定量再现谐波谱及其椭圆率、偏振依赖，可用于检验两带/多带模型与退相干假设
- 2026-10-17｜r79｜仅简报｜[paper:2026-2610.15251-valley-resolved-high-harmonics-probe-symmetry-brea] 半导体布洛赫方程/含时密度矩阵 k 空间传播：模拟强场下带内-带间电流分解的谐波发射，是定位各阶修正贡献的主力数值工具。
- 2026-10-17｜r80｜仅简报｜[paper:2024-2408.04690-the-attoscience-of-strong-field-driven-solids] 半导体布洛赫方程（SBE）：统一描述带间极化-带内电流耦合与退相干的主流微观框架，是连接HHG与ATAS/ATRS两种信号的理论桥梁。
- 2026-10-17｜r81｜仅简报｜[paper:2021-2104.03311-high-order-harmonic-generation-from-twisted-bilayer-graphene] 含时紧束缚 + 密度矩阵（半导体布洛赫方程型）模拟：给出带内/带间电流分解的谐波谱，并量化去相干 T2 对高阶谐波产率与截止的限制。
- 2026-10-18｜r82｜仅简报｜[paper:2020-2003.03201-high-order-nonlinear-optical-response-of-a-twisted-bilayer-g] 密度矩阵/半导体布洛赫方程非微扰时间演化（长度规范）：在强场下直接演化密度矩阵获得含高阶谐波成分的电流，绕开微扰展开阶数限制。
- 2026-10-18｜r84｜仅简报｜[paper:2024-2407.09700-non-perturbative-nonlinear-optical-responses-in-weyl-semimet] 含时密度矩阵/半导体布洛赫方程（长度规）：在含倾斜与劈裂的Weyl锥上求解强场响应，分别提取带内电流与带间极化对谐波的贡献。
- 2026-10-18｜r84｜仅简报｜[paper:2024-2408.13760-tabletop-tunable-chiral-photonic-emitter-based-on-two-planar] 含倾斜项的两带外尔哈密顿量强场动力学（密度矩阵/半导体布洛赫方程求解）：给出强场下带内电流与带间极化的纵、横分量及其相位关系，是谐波偏振态计算的底层工具。
- 2026-10-18｜r84｜仅简报｜[paper:2020-2009.10378-high-harmonic-generation-from-topological-surface-states] 半导体布洛赫方程（密度矩阵）强场含时模拟：基于自旋-动量锁定 massive Dirac 表面模型的含时模拟确认偶次谐波来源于带内自旋织构非线性电流。
- 2026-10-23｜r86｜回原文｜[paper:2025-2510.22064-semiconductor-wannier-equations-a-real-time-real-space-appro] 半导体布洛赫方程（k空间密度矩阵）：作为基准方法交叉验证万尼尔实空间表述的等价性，同时暴露k空间方法在带数收敛与规范处理上的局限。
- 2026-10-24｜r91｜仅简报｜[paper:2024-2410.17077-optimizing-attosecond-pulse-generation-in-solids-by-modulati] 半导体布洛赫方程（SBEs）含时模拟（单层hBN两带模型）：用于模拟HHG谱与载流子带内/带间动力学，确认矢势对k空间轨迹的调制作用
- 2026-10-24｜r93｜回原文｜[paper:2026-2609.20085-transient-high-harmonic-generation-from-solids-fro] 半导体Bloch方程（SBEs）：自洽分解带内电流与带间极化贡献，指认各谐波阶次的通道来源。
- 2026-10-24｜r93｜回原文｜[paper:2025-2512.01712-effects-of-zero-point-motion-in-the-high-harmonic-generation] 含退相干项的半导体布洛赫方程（SBE）模拟：对照表明唯象T2实际上只是零点涨落系综平均效应的有效参数化。
- 2026-10-24｜r94｜回原文｜[paper:2018-1809.08109-reciprocal-space-trajectory-perspective-on-high-harmonic-gen] 半导体布洛赫方程 (SBEs)：作为 RST 轨迹图像的量子基准，验证轨迹分解的正确性并显现多轨迹量子干涉效应。
- 2026-10-25｜r96｜回原文｜[paper:2025-2503.11432-coherent-suppression-and-dephasing-induced-reentrance-of-hig] 半导体布洛赫方程/密度矩阵动力学（长度规范，两能级有质量Dirac模型）：分别计算带内电流与带间极化的谐波贡献，直接证实二者相干相消并定位抑制的谐波阶次。
- 2026-10-25｜r98｜仅简报｜[paper:2021-2111.10986-high-harmonic-generation-in-monolayer-and-bilayer-of-transit] 强场半导体布洛赫方程（Houston 基）：强场下布居与相干演化的标准框架，是分解谐波微观通道的计算载体。
- 2026-10-30｜r100｜仅简报｜[paper:2023-2303.10956-linking-high-harmonic-generation-and-strong-field-ionization] 半导体布洛赫方程（SBE）模拟：含带内电流、带间极化与唯象失相的 SBE 同时再现谐波谱与非线性吸收的角度/强度依赖。
- 2026-10-30｜r100｜回原文｜[paper:2025-2508.07869-semiconductor-bloch-equations-in-wannier-gauge-with-well-beh] 半导体布洛赫方程（SBE）密度矩阵动力学：提供含退相干的强场载流子动力学核心框架，本文将其在 Wannier 规范下整体重写
- 2026-10-30｜r101｜仅简报｜[paper:2026-2606.04295-quantum-simulations-of-ultrafast-optical-spectroscopy-of-sem] 半导体布洛赫方程（SBE）经典模拟：作为基准，GaAs 单粒子 SBE 结果与量子模拟定量一致，验证了映射的正确性。
- 2026-10-31｜r104｜回原文｜[paper:2025-2511.13114-orthogonal-attosecond-control-of-solid-state-harmonics-by-op] 半导体布洛赫方程（SBE）模拟：将谐波分解为带内电流与带间极化两部分分别计算，是通道分离论证的核心工具。
- 2026-10-31｜r104｜仅简报｜[paper:2022-2022.01010-observation-of-light-driven-band-structure-via-multi-band-hi] 半导体布洛赫方程（SBEs）模拟：在强场固态HHG建模中再现实验谐波相位结构，连接微观带动力学与宏观发射。
- 2026-10-31｜r104｜仅简报｜[paper:2023-2309.00734-observation-of-light-driven-band-structure-via-multiband-hig] 多带半导体布洛赫方程（SBE）模拟：把谐波谱与多带布居、带间耦合矩阵元和瞬态带结构定量关联，是解读实验的物理基准。
- 2026-10-31｜r106｜回原文｜[paper:2025-2512.15370-orientation-dependent-high-harmonic-generation-in-zno] 多带TDSE/半导体布洛赫方程（SBE）模拟：同时求解带内电流与带间极化的相干动力学，并将谐波分解为两通道贡献以定位各向异性来源。
- 2026-10-31｜r109｜仅简报｜[paper:2024-2401.01100-topological-high-harmonic-spectroscopy] 半导体布洛赫方程（SBE）/Houston 基矢强场动力学：在拓扑能带上自洽求解激光驱动演化，并分离带内/带间电流以定位拓扑信号的来源通道。
- 2026-10-31｜r109｜仅简报｜[paper:2024-2410.04512-real-space-perspective-on-dephasing-in-solid-state-high-harm] 半导体布洛赫方程（SBE）+ 唯象 T2 对比：证明微观实空间退相干可替换拟合实验所需的超短 T2 参数，统一了此前唯象处理与第一性动力学的矛盾。
- 2026-11-01｜r111｜仅简报｜[paper:2025-2501.06885-the-impact-of-intraband-carrier-dynamics-on-the-optical-prop] 共动（加速）参考系中的半导体布洛赫方程：把带内加速严格变换为含时失谐与含时相位，将强场两带问题化为解析可控的驱动二能级形式。
- 2026-11-01｜r111｜仅简报｜[paper:2025-2511.05112-unexpected-increase-of-intensity-dependent-excitonic-second] 激子基半导体Bloch方程（SBE）：在激子表象求解密度矩阵动力学，统一覆盖从微扰区到饱和/非微扰区的SHG与THG强度依赖响应。

<!-- /methods-settle:v1 -->

<!-- linsai-wikilinks -->
## 关联概念

- [[1409.2725]]
- [[1809.08109]]
- [[2021-2112_01745-high-harmonic-spectroscopy-of-light-driven-nonlinear-anisotr]]
- [[2023-2310_17007-unambiguous-discrimination-of-high-harmonic-generation-mecha]]
- [[2024-s41567-024-02640-8-ultrafast-high-harmonic-spectroscopy-of-solids]]
- [[2025-2510_12443-self-attention-enabled-quantum-path-analysis-of-high-harmoni]]
- [[2025-2512_01712-effects-of-zero-point-motion-in-the-high-harmonic-generation]]
- [[2026-2609.20085-transient-high-harmonic-generation-from-solids-fro]]
- [[2109.04508]]
- [[2111.10986]]
- [[2112.01745]]
- [[2310.17007]]
- [[2401.12929]]
- [[2405.17673]]
- [[2408.09364]]
- [[2410.11542]]
- [[2410.17077]]
- [[2501.06885]]
- [[2503.11432]]
- [[2504.01640]]
- [[2508.07869]]
- [[2508.16494]]
- [[2510.12443]]
- [[2510.15207]]
- [[2510.22064]]
- [[2511.05112]]
- [[2511.13114]]
- [[2512.01712]]
- [[2512.15370]]
- [[2602.22463]]
- [[2604.13901]]
- [[2609.20085]]
- [[2610.15251]]
- [[5-11]]
- [[Berry]]
- [[Berry 曲率]]
- [[Nodal-Line Semimetals 的非线性光学谱学：NbSi_xTe_2 二维节线半金属的 HHG 理论]]
- [[PLAN]]
- [[TDDFT]]
- [[TDSE]]
- [[Unveiling the Role of Electron-Phonon Scattering in Dephasing High-Order Harmonics in Solids]]
- [[Vampa]]
- [[strong-field-ionization]]
- [[半导体Bloch方程]]
- [[单色激光场调控固体电子动力学以优化阿秒脉冲产生]]
- [[反常速度]]
- [[固体超快高次谐波光谱学]]
- [[固体高次谐波]]
- [[固体高次谐波产生]]
- [[带内/带间电流分解]]
- [[带内载流子动力学对二维材料光学性质的影响：I. 一般理论]]
- [[强驱动固体中电子—空穴相干性的探测]]
- [[扭曲双层石墨烯中高次谐波产生的激光椭圆率依赖]]
- [[拓扑表面态]]
- [[波形控制]]
- [[莫尔超晶格]]
- [[谷分辨高次谐波：探测 Dirac 锥之外的对称性破缺]]
- [[谷极化]]
- [[阿秒瞬态吸收]]
- [[非线性光学]]
- [[高次谐波产生]]
- [[高次谐波光谱学]]
<!-- /linsai-wikilinks -->

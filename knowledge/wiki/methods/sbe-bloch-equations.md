---
title: "sbe-bloch-equations"
type: "methods"
created: "2026-09-20T03:03:21Z"
updated: "2026-10-30T04:55:13Z"
tags: ["方法学", "type/method"]
related: ["1409.2725", "1809.08109", "2021-2112_01745-high-harmonic-spectroscopy-of-light-driven-nonlinear-anisotr", "2023-2310_17007-unambiguous-discrimination-of-high-harmonic-generation-mecha", "2024-s41567-024-02640-8-ultrafast-high-harmonic-spectroscopy-of-solids", "2025-2510_12443-self-attention-enabled-quantum-path-analysis-of-high-harmoni", "2025-2512_01712-effects-of-zero-point-motion-in-the-high-harmonic-generation", "2109.04508", "2111.10986", "2112.01745", "2310.17007", "2401.12929", "2405.17673", "2408.09364", "2410.11542", "2410.17077", "2501.06885", "2503.11432", "2504.01640", "2508.07869", "2508.16494", "2510.12443", "2510.15207", "2510.22064", "2512.01712", "2602.22463", "2604.13901", "2609.20085", "2610.15251", "5-11", "Berry 曲率", "Nodal-Line Semimetals 的非线性光学谱学：NbSi_xTe_2 二维节线半金属的 HHG 理论", "TDDFT", "TDSE", "Unveiling the Role of Electron-Phonon Scattering in Dephasing High-Order Harmonics in Solids", "半导体Bloch方程", "单色激光场调控固体电子动力学以优化阿秒脉冲产生", "反常速度", "固体超快高次谐波光谱学", "固体高次谐波", "固体高次谐波产生", "带内/带间电流分解", "带内载流子动力学对二维材料光学性质的影响：I. 一般理论", "强驱动固体中电子—空穴相干性的探测", "扭曲双层石墨烯中高次谐波产生的激光椭圆率依赖", "拓扑表面态", "波形控制", "莫尔超晶格", "谷分辨高次谐波：探测 Dirac 锥之外的对称性破缺", "谷极化", "阿秒瞬态吸收", "非线性光学", "高次谐波产生", "高次谐波光谱学"]
source_raw: ""
growth_stage: "mature"
confidence: 0.9
updated_at: "2026-10-25T10:23:29Z"
settled_count: 34
aliases: ["SBE", "半导体布洛赫方程"]
---

<!-- methods-settle:v1 -->

## 原理

半导体布洛赫方程（k 空间含时密度矩阵传播，Houston 基或长度/Wannier 规范，亦可实现为含时紧束缚+密度矩阵模拟，属 TDSE/密度矩阵/TDDFT 三类固体 HHG 模拟中的密度矩阵类）在强场下以长度规范非微扰时间演化直接获得含高阶谐波成分的电流、绕开微扰展开阶数限制，长度规范方程显含带间相位积累、偶极诱导跃迁、带内加速（iF·∇k）与唯象退相四项，Houston 基形式确立为强场下布居与相干演化的标准框架，演化带间极化与载流子布居（含自旋与谷分辨），统一描述带间极化—带内电流耦合与退相干，定量分解带内/带间电流以实现固体 HHG 机制归属、偏振—自旋/谷极化映射与 T2/γ(k) 假设检验，并作为连接 HHG 与 ATAS/ATRS 的主流理论桥梁；多带/含 e-h 关联扩展推广至莫尔、节线/Weyl/磁性 WSM、Haldane 拓扑、倾斜-劈裂 Weyl 锥（手性光发射）、自旋-动量锁定 massive Dirac 拓扑表面态（偶次谐波源于带内自旋织构非线性电流），并延伸为半导体万尼尔方程（SWE）等价性交叉验证基准与单层 hBN 两带固体阿秒脉冲优化正向设计工具；本轮新证据将 Houston 基强场 SBE 进一步用作单层/双层过渡金属硫族化合物（TMD）HHG 的计算载体，以布居与相干演化分解谐波微观通道、支撑层依赖响应对照（2111.10986）；唯象 T2 物理地位经澄清：几飞秒级均匀 T2 拟合实为空间/传播诱导轨迹过滤与零点涨落系综平均效应的有效参数化（零温量子抖动无需附加退相即可产生干净谐波谱），且长度规范两能级有质量 Dirac 模型（对照二次色散双层石墨烯类模型）的 SBE 模拟证实带内电流与带间极化相干相消可在小多光子数 M、大强场参数 ζ（小带隙、强驱动）区高效抑制谐波谱（特征谱"肩"结构），增大退相（减小 T2）反而解除相消干涉使被抑制谐波再入（再入强度遵从 ∼(ωT2)^−1 幂律、构成退相强度实验可测特征），由此修正"T2 仅单调限制产率与截止"的直觉（2503.11432 原文确认）。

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

非微扰优势依赖给定能带结构与相干平均场泵浦近似（静态材料势、忽略载流子-载流子相互作用、非相对论与偶极近似），唯象退相 T2 取值材料依赖（MoS2 100 fs、NbSe2 10 fs、多 Weyl 1.5 fs）且倒空间均匀 T2 拟合实验典型仅几飞秒、实为空间/传播诱导轨迹过滤与零点涨落系综平均的有效参数化（相位失配、吸收与驱动强度空间变化可模仿短 T2、仅凭谐波产率无法区分传播效应与微观退相干），带内/带间电流分解依赖基选取、仅总电流为可观测量、两通道动态互馈、机制指认依赖模型解释而非唯一实验观测，k 空间长度规范位置算符在周期边界下不适定且带数收敛与结构规范歧义显著（CDO 在带简并/交叉处不适定），Weyl/磁性 WSM/节线/莫尔、倾斜-劈裂 Weyl 锥及 massive Dirac 表面态等扩展依赖两带/紧束缚极简模型与唯象退相、仅再现趋势，相干抑制与退相再入结论出自无量纲模型体系（哈密顿量无量纲、无材料级可核参数）属模型级趋势而非真实材料从头定量预测、且退相对谐波谱的作用非单调（再入签名作为退相强度实验探针尚待实验验证），本轮新增的单层/双层 TMD Houston 基强场 SBE 应用为仅简报级证据（无数值、未回原文），其层依赖通道分解结论待回原文回溯核对。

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

- 2026-10-04｜r59｜回原文｜[paper:2025-2508.07869-semiconductor-bloch-equations-in-wannier-gauge-with-well-beh] 半导体布洛赫方程（SBE）密度矩阵形式：提供含带间相干-布居耦合的完整相干动力学框架，是固态 HHG 与载流子动力学模拟的标准载体。
- 2026-10-09｜r62｜仅简报｜[paper:2025-2508.16494-nonlinear-optical-spectroscopy-of-nodal-line-semimetals] 含时密度矩阵 / 半导体布洛赫方程类固态 HHG 模拟：在节线半金属真实能带上求解强场演化，分离间带极化与带内电流对各阶谐波的贡献。
- 2026-10-10｜r64｜回原文｜[paper:2021-2112.01745-high-harmonic-spectroscopy-of-light-driven-nonlinear-anisotr] 含时紧束缚/半导体布洛赫方程强场模拟：在模型晶格上数值验证强场区非线性反常霍尔的偶次谐波谱及其对场强、晶体取向的依赖。
- 2026-10-10｜r64｜仅简报｜[paper:2024-2412.13311-non-perturbative-nonlinear-optical-responses-in-weyl-semimet] 含时密度矩阵/半导体布洛赫方程（Houston基）：求解强场下Weyl体系的带内/带间电流并合成非微扰谐波谱，是拆分谐波来源机制的标准框架。
- 2026-10-10｜r65｜仅简报｜[paper:2025-2504.17335-high-order-harmonic-generation-and-its-ellipticity-in-gapped] 紧束缚密度矩阵 / 半导体布洛赫方程（含唯象T2退相干）：在真实石墨烯能带（含三角翘曲）上非微扰地同时给出HHG谱与谐波偏振椭圆度。
- 2026-10-10｜r65｜仅简报｜[paper:2025-111.184314-theoretical-investigations-of-high-harmonic-generation-in-th] Wannier 规范半导体 Bloch 方程（SBE）：在含 Berry 连接矩阵元的形式下自洽演化 3D 实际能带的占据与极化，自然纳入 Berry 曲率与反常速度对 HHG 的贡献。
- 2026-10-10｜r65｜回原文｜[paper:2025-2510.12443-self-attention-enabled-quantum-path-analysis-of-high-harmoni] 半导体布洛赫方程（两带模型）：作为训练数据生成器提供带间极化与带内电流的真值标签，使网络可被监督训练并验证。
- 2026-10-10｜r67｜仅简报｜[paper:2024-2401.12929-unveiling-the-role-of-electron-phonon-scattering-in-dephasin] 半导体布洛赫方程（SBE）/密度矩阵动力学：作为植入动量依赖退相干 γ(k) 的载体，重现单层与体相的波长标度，区分带内/带间电流与耗散通道。
- 2026-10-11｜r69｜回原文｜[paper:2025-2510.15207-solid-state-high-order-harmonic-generation-emerging-frontier] 半导体布洛赫方程（SBE）/ Houston基传播：统一描述带内-带间电流及其干涉，是解析谐波偏振与选择定则的标准理论框架。
- 2026-10-11｜r73｜仅简报｜[paper:2014-1409.2725-theoretical-analysis-of-high-harmonic-generation-in-solids] 双带半导体布洛赫方程（密度矩阵）：给出带内/带间电流的严格分解，揭示被忽略的带间极化通道主导 plateau 谐波发射。
- 2026-10-11｜r73｜仅简报｜[paper:2024-2401.00099-strong-ultrafast-demagnetization-due-to-the-intraband-transi] 速度规范 TD-Liouville / 半导体布洛赫方程：以密度矩阵全量子演化描述含 SOC 的相干退磁动力学，可分辨自旋分辨的带间跃迁与退相干缺失下的磁化衰减。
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
- [[2512.01712]]
- [[2602.22463]]
- [[2604.13901]]
- [[2609.20085]]
- [[2610.15251]]
- [[5-11]]
- [[Berry 曲率]]
- [[Nodal-Line Semimetals 的非线性光学谱学：NbSi_xTe_2 二维节线半金属的 HHG 理论]]
- [[TDDFT]]
- [[TDSE]]
- [[Unveiling the Role of Electron-Phonon Scattering in Dephasing High-Order Harmonics in Solids]]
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

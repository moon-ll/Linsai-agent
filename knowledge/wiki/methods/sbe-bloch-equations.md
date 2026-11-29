---
title: "sbe-bloch-equations"
type: "methods"
created: "2026-09-20T03:03:21Z"
updated: "2026-11-29T05:24:50Z"
tags: ["方法学", "type/method"]
related: ["1409.2725", "1809.08109", "2021-2112_01745-high-harmonic-spectroscopy-of-light-driven-nonlinear-anisotr", "2023-2310_17007-unambiguous-discrimination-of-high-harmonic-generation-mecha", "2024-s41567-024-02640-8-ultrafast-high-harmonic-spectroscopy-of-solids", "2025-2510_12443-self-attention-enabled-quantum-path-analysis-of-high-harmoni", "2025-2512_01712-effects-of-zero-point-motion-in-the-high-harmonic-generation", "2026-2609.20085-transient-high-harmonic-generation-from-solids-fro", "2026-2609_20085-transient-high-harmonic-generation-from-solids-from-spectros", "2109.04508", "2111.10986", "2112.01745", "2206.11935", "2310.17007", "2401.12929", "2405.17673", "2408.09364", "2410.11542", "2410.17077", "2501.06885", "2503.11432", "2504.01640", "2508.07869", "2508.16494", "2510.12443", "2510.15207", "2510.22064", "2511.05112", "2511.13114", "2512.01712", "2512.15370", "2602.22463", "2603.05346", "2604.13901", "2605.28236", "2607.23652", "2608.20306", "2609.20085", "2609.30282", "2610.15251", "5-11", "Berry 曲率", "Nodal-Line Semimetals 的非线性光学谱学：NbSi_xTe_2 二维节线半金属的 HHG 理论", "PLAN", "TDDFT", "TDSE", "Unveiling the Role of Electron-Phonon Scattering in Dephasing High-Order Harmonics in Solids", "bayesian-inference", "strong-field-ionization", "半导体Bloch方程", "单色激光场调控固体电子动力学以优化阿秒脉冲产生", "反常速度", "含时密度泛函", "固体HHG", "固体超快高次谐波光谱学", "固体高次谐波", "固体高次谐波产生", "带内/带间电流分解", "带内载流子动力学对二维材料光学性质的影响：I. 一般理论", "强驱动固体中电子—空穴相干性的探测", "扭曲双层石墨烯中高次谐波产生的激光椭圆率依赖", "拓扑表面态", "波形控制", "相干控制", "莫尔超晶格", "谷分辨高次谐波：探测 Dirac 锥之外的对称性破缺", "谷极化", "贝叶斯反演", "阿秒瞬态吸收", "非线性光学", "高次谐波产生", "高次谐波光谱学"]
source_raw: ""
growth_stage: "mature"
confidence: 0.9
updated_at: "2026-11-29T01:03:40Z"
settled_count: 51
aliases: ["SBE", "半导体布洛赫方程"]
---

<!-- methods-settle:v1 -->

## 原理

半导体布洛赫方程在给定能带结构上以 k 空间含时密度矩阵作非微扰传播，统一产生带间相位、带内加速和退相干控制的 HHG 电流，并支持带内/带间及逐跃迁通道分解、Berry 联络与拓扑、Maxwell-SBE、自旋/谷与 OAM、量子化驱动及含库仑多体扩展；新证据中 SBE 复现了 NbP 的 HHG 与偏振实验结果，将手性响应归因于多通道带间跃迁的相干叠加而非单一通道。

## 参数表

| 参数 | 数值 | 出处 |
| --- | --- | --- |
| 磁性 WSM 两带 d·σ 模型晶格常数 a=b | 3.437 Å | paper:2021-2112.01745 |
| 磁性 WSM 两带 d·σ 模型晶格常数 c | 11.646 Å | paper:2021-2112.01745 |
| 磁性 WSM 模型跃迁积分 tx/ty/tz | 1.88 / 0.49 / 0.16 eV | paper:2021-2112.01745 |
| 磁性 WSM 模型 Weyl 点位置 | (±0.2 rad/au, 0, 0) | paper:2021-2112.01745 |
| MoS2 唯象退相时间 T2 | 100 fs | 方法页存档摘要（早期证据，出处待回原文回溯） |
| NbSe2 唯象退相时间 T2 | 10 fs | 方法页存档摘要（早期证据，出处待回原文回溯） |
| 多 Weyl 体系唯象退相时间 T2 | 1.5 fs | 方法页存档摘要（早期证据，出处待回原文回溯） |
| 倒空间均匀、k 无关 T2 拟合实验的典型量级 | 几飞秒量级（order of a few fs） | paper:2026-2609.20085 |
| Vampa 等拟合实验所需唯象退相时间 T2 | ≈4 fs | paper:2025-2512.01712 |
| Floss 等含宏观光传播模拟所用 T2 | 10 fs | paper:2025-2512.01712 |
| Du & Ma 声学晶格振动等效退相时间（室温、1D 碳链） | ~25 fs | paper:2025-2512.01712 |
| Du & Ma 1D 碳链 Debye 温度 Θ | 150 K | paper:2025-2512.01712 |

## 适用边界

NbP 手性结论目前仍为简报级证据，SBE 实现及多通道分解细节待回原文核对，通道归属还依赖基选取和模型解释；一般应用受给定能带、相干平均场与偶极近似、空间均匀驱动及材料依赖唯象 T2 限制，拓扑、多带和含库仑扩展多为模型级趋势，且 2511.13114 与 2603.05346 主文的 TDDFT 结果不计入 SBE 验证。

## 代表作

- paper:2026-2611.16721-chiral-high-harmonic-generation-via-coherent-superposition-o
- paper:2018-1809.08109-reciprocal-space-trajectory-perspective-on-high-harmonic-gen
- paper:2025-2510.22064-semiconductor-wannier-equations-a-real-time-real-space-appro
- paper:2025-2504.01640-controlling-photoexcited-electron-spin-by-light-polarization
- paper:2023-2310.17007-unambiguous-discrimination-of-high-harmonic-generation-mecha
- paper:2024-s41567-024-02640-8-ultrafast-high-harmonic-spectroscopy-of-solids
- paper:2024-2405.17673-ultrafast-high-harmonic-spectroscopy-of-solids
- paper:2024-PhysRevB.110.035405-moiré-excitons-in-biased-twisted-bilayer-graphene-under-a

## 证据日志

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
- 2026-11-06｜r114｜回原文｜[paper:2026-2607.23652-carrier-envelope-phase-control-of-orbital-angular-] 固态 HHG 微观模型（带内电流 + 带间极化 / 半导体布洛赫方程图像）：为亚周期发射时序如何映射为方位相位并改写 OAM 谱提供解释框架（依据固态 HHG 领域通行方法推断）。
- 2026-11-06｜r115｜仅简报｜[paper:2024-2410.14385-attosecond-vortices-in-semiconductor-materials] 半导体Bloch方程（SBE，含唯象退相干时间）：给出ZnO在涡旋强场下带内/带间电流的微观响应，并量化退相干时间T2对平台谐波产率与相位的影响。
- 2026-11-07｜r117｜仅简报｜[paper:2024-2402.11449-nonlinear-harmonic-spectra-in-bilayer-van-der-waals-antiferr] 含时波包/半导体布洛赫方程动力学模拟：通过数百次波长扫描的动力学模拟逐一定位对二次、三次谐波有贡献的偶极允许跃迁，是全文峰位归属的数据基础。
- 2026-11-07｜r117｜回原文｜[paper:2026-2605.28236-symmetry-breaking-by-quantum-light-in-solid-state-high-harmo] 量子化驱动场 + 半导体布洛赫方程非微扰数值模拟：将驱动光作为量子化场而非经典场代入固体 HHG 模拟，直接给出禁戒级次出现及其与非经典参数依赖的谱学证据。
- 2026-11-07｜r117｜仅简报｜[paper:2025-2503.16329-real-time-simulations-of-laser-induced-electron-excitations] 半导体布洛赫方程（SBE）：在预设能带结构下描述带间极化与布居动力学，用于桥接解析模型与 TDDFT 的中间强度区。
- 2026-11-07｜r117｜仅简报｜[paper:2024-2404.10293-orbital-angular-momentum-beam-assisted-high-order-harmonic-g] 半导体布洛赫方程（SBE）模拟：在双带加弛豫近似下把 HHG 谱分解为带内电流与带间极化的微观贡献，给出谐波强度的可计算来源。
- 2026-11-07｜r117｜回原文｜[paper:2026-2608.20306-computational-methods-of-wave-propagation-for-semi] Maxwell-半导体布洛赫方程自洽耦合求解：核心方法贡献——首次将体材料 HHG 的辐射源项与驱动场演化双向耦合，替代单向驱动近似。
- 2026-11-07｜r117｜回原文｜[paper:2026-2608.20306-computational-methods-of-wave-propagation-for-semi] 半经典 SBE 动量网格积分：作为偶极源项发生器，支撑含时极化的非线性辐射计算。
- 2026-11-07｜r118｜仅简报｜[paper:2024-doi-10-1088-1674-1056-ad5d95-high-order-harmonic-generation-in-zno-crystals-driven-by-one] 多能带半导体布洛赫方程（SBE）数值求解：在多能带框架下自洽演化密度矩阵，逐带分解各导带对谐波产率与平台的贡献，是本文的核心计算手段。
- 2026-11-07｜r118｜仅简报｜[paper:2025-2508.00273-spatially-inhomogeneous-field-induced-harmonic-radiation-in] 半导体Bloch方程（SBE）：作为均匀场极限的基准框架，用于对比验证非均匀系数方程给出的偶次谐波与增强效应。
- 2026-11-08｜r123｜回原文｜[paper:2026-2603.05346-pulse-duration-sensitive-high-harmonics-and-attosecond-local] 半导体布洛赫方程 / Houston 基组含时模拟：复现脉宽依赖的谐波谱与偏振，分离带内电流与带间极化对局部手性光的各自贡献。
- 2026-11-08｜r124｜仅简报｜[paper:2022-2206.11935-characterizing-anomalous-high-harmonic-generation-in-solids] 含 Berry 曲率的半经典波包/半导体布洛赫方程模拟：在波包动力学中引入反常速度项 E×Ω(k)，定量复现波长与强度依赖特征并指认谐波机制。
- 2026-11-14｜r132｜仅简报｜[paper:2024-doi-10-1038-s41467-024-50534-3-many-body-enhancement-of-high-harmonic-generation-in-monolay] 密度矩阵/半导体布洛赫方程演化（含库仑修正）：提供强场下载流子相干动力学框架，用以追踪极化、布居与退相干随场的演化。
- 2026-11-15｜r139｜仅简报｜[paper:2023-2301.08636-bayeshhg-bayesian-inference-for-high-harmonic-generation-spe] 半导体布洛赫方程（双带前向模型）：作为被代理的物理模拟器，定义参数—谐波谱映射，能带间隙、失相时间等是反演目标（以 ZnO 体系为演示）。
- 2026-11-20｜r1｜仅简报｜[paper:2026-2611.16721-chiral-high-harmonic-generation-via-coherent-super] 半导体布洛赫方程（SBEs）/含时密度泛函或紧模型带间电流计算：分解各带间跃迁通道贡献，证明手性谐波来自多通道相干叠加而非单通道响应。
- 2026-11-26｜r1｜仅简报｜[paper:2026-2609.30282-attosecond-topological-interference-beyond-floquet] 多带半导体布洛赫方程（SBE）含Berry联络求解：给出含拓扑相位的多路径干涉图样，区分Floquet-Volkov单带图像之外的拓扑贡献。
- 2026-11-29｜r1｜仅简报｜[paper:2026-2611.16721-chiral-high-harmonic-generation-via-coherent-superposition-o] 半导体Bloch方程（SBE）模拟：复现NbP的HHG及偏振实验结果，并将手性响应追溯到多通道带间跃迁的相干叠加。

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
- [[2026-2609_20085-transient-high-harmonic-generation-from-solids-from-spectros]]
- [[2109.04508]]
- [[2111.10986]]
- [[2112.01745]]
- [[2206.11935]]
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
- [[2603.05346]]
- [[2604.13901]]
- [[2605.28236]]
- [[2607.23652]]
- [[2608.20306]]
- [[2609.20085]]
- [[2609.30282]]
- [[2610.15251]]
- [[5-11]]
- [[Berry 曲率]]
- [[Nodal-Line Semimetals 的非线性光学谱学：NbSi_xTe_2 二维节线半金属的 HHG 理论]]
- [[PLAN]]
- [[TDDFT]]
- [[TDSE]]
- [[Unveiling the Role of Electron-Phonon Scattering in Dephasing High-Order Harmonics in Solids]]
- [[bayesian-inference]]
- [[strong-field-ionization]]
- [[半导体Bloch方程]]
- [[单色激光场调控固体电子动力学以优化阿秒脉冲产生]]
- [[反常速度]]
- [[含时密度泛函]]
- [[固体HHG]]
- [[固体超快高次谐波光谱学]]
- [[固体高次谐波]]
- [[固体高次谐波产生]]
- [[带内/带间电流分解]]
- [[带内载流子动力学对二维材料光学性质的影响：I. 一般理论]]
- [[强驱动固体中电子—空穴相干性的探测]]
- [[扭曲双层石墨烯中高次谐波产生的激光椭圆率依赖]]
- [[拓扑表面态]]
- [[波形控制]]
- [[相干控制]]
- [[莫尔超晶格]]
- [[谷分辨高次谐波：探测 Dirac 锥之外的对称性破缺]]
- [[谷极化]]
- [[贝叶斯反演]]
- [[阿秒瞬态吸收]]
- [[非线性光学]]
- [[高次谐波产生]]
- [[高次谐波光谱学]]
<!-- /linsai-wikilinks -->

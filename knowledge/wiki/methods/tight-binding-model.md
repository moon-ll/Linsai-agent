---
title: "tight-binding-model"
type: "methods"
created: "2026-09-06T14:41:04Z"
updated: "2026-09-26T14:05:29Z"
tags: ["方法学", "type/method"]
related: ["2023-2310_17007-unambiguous-discrimination-of-high-harmonic-generation-mecha", "2025-2506_13493-nonlinear-bulk-photocurrent-probe-of-z2-topological-phase-tr", "2026-2608_11192-floquet-engineering-of-topological-phases-and-magneto-optica", "2310.17007", "2410.11541", "2412.13329", "2504.00122", "2506.05230", "2506.13493", "2601.12098", "2606.23806", "2608.11192", "Berry曲率", "TiSe₂高次谐波揭示电荷密度波各向异性序参量", "floquet-engineering", "交变磁体"]
source_raw: ""
growth_stage: "mature"
confidence: 0.9
updated_at: "2026-09-26T14:05:29Z"
settled_count: 13
aliases: ["tight-binding", "tight binding", "TB model", "TBM", "紧束缚"]
---

<!-- methods-settle:v1 -->

## 原理

紧束缚模型以原子（或第一性原理下折的Wannier）轨道为基、用有限截断内跃迁矩阵元构筑稀疏多带晶格哈密顿量：既可将三个Q方向CDW序参量（Δ1、Δ2、Δ3）显式写入TiSe₂的p-d多带平均场哈密顿量使能带折叠与能隙由各序参量独立调控，也可经第一性原理+Wannier在真实Z2拓扑材料中构建可调跨强/弱拓扑相变的晶格模型以验证光电流符号与拓扑不变量的对应，还可给出净磁化为零的交变磁体最小模型族——含d波自旋劈裂加SOC的二维构型与动量依赖自旋劈裂能带构型——并以k·p/紧束缚有效模型定量描述奇宇称共线磁体中随尼尔矢量方向可调的Rashba/Weyl/Dresselhaus型非相对论自旋劈裂，且该最小模型族可统一推广为p/d/f/g/i各型X波磁体框架、并可按交变磁序角动量阶数分类构建d/g/i波交变磁体可比模型族以隔离波对称性对拓扑响应的影响：以两带哈密顿量H(k)=h0(k)+σ·h(k)不借助本征函数闭式给出量子度规与Berry曲率以及Zeeman量子度规、Zeeman Berry曲率与自旋量子几何（含Rashba相互作用下的电磁交叉响应，另综述非厄米与密度矩阵情形的量子几何）并推广至多带体系，便于对称性归类与参数扫描；亦可在Wannier实空间基底下以两带模型对高次谐波发射做带指标与格点间距的分离分辨、经最大局域化规范固定后规范不变地区分带内与带间HHG机制并展示机制主导性随带隙、色散与场强的转变，并延伸至无平移周期的C8/C10准晶与莫尔超晶格体系作为陈数镶嵌实现平台、揭示准周期调制下局域拓扑的强烈空间涨落，以及以CCDW相√13×√13 SoD超胞Wannier近平带为基、层内跃迁取至第三近邻并叠加投影在位Hubbard、经非共线平均场Hartree-Fock自洽求解的转角双层1T-TaS2紧束缚+Hubbard模型提取堆叠依赖层间杂化与窄带参数、实现莫尔图案烙印的莫特-单粒子能隙竞争与层间偏压可控的莫特镶嵌，另据新简报还可用含时紧束缚密度矩阵传播、以长度规范激光场驱动多层/扭转石墨烯并把电流分解为带内与带间分量以逐谐波阶定位其起源（此用法本轮仅简报携入且定位片段不符、待核）；此前回原文核验的证据进一步表明：利用实轨道基与时间反演对称（无磁场）将稀疏Hermitian TB哈密顿量严格实化（复Hermitian亦可经实对称嵌入处理）、以KD-tree近邻搜索把近邻构建代价从O(N²)降至O(N log N)、并以谱窗提取+秩校准定费米能级、移位反转Arnoldi提取近费米能带、稀疏LDL分解与Sylvester惯性计数全局定谱秩而免于完全对角化，可绕开O(N³)精确对角化瓶颈实现近线性标度的百万原子级TB能带计算——1.08°转角石墨烯能带降至标准笔记本分钟级、大至1.5×10⁶原子的超低转角（低至0.09°）超胞单工作站数天——并可分辨含原子级结构弛豫时有限超低转角窗口内的孤立低能带簇、垂直磁场对低能微带孤立与平坦化的增强、以及Stone-Wales缺陷在AA区附近最强的位置依赖带扰动；本轮回原文核验的新证据再表明：方格子经Peierls替换的Harper-Hofstadter紧束缚模型在φ=1/4磁通下，利用仅在特定对称磁胞准动量空间存活的子格对称性使布洛赫哈密顿量呈反块对角、把四带问题约化为单个2×2块而精确解析对角化，闭式给出四条能带的谱与全部本征态，并以适用于任意子格对称布洛赫哈密顿量的量子几何张量（QGT）子格分解闭式给出能隙带的Berry曲率与量子度规及简并中带的非阿贝尔对应，从而解析识别出基带为量子权重K≈1.083略超拓扑下界|C1|=1、平坦度比f≈7.1097优于最优微调Haldane模型（f≈6.0136）的近FCI理想平坦陈带，且该四分之一磁通模型只需最近邻隧穿并已在多平台实现、并可为理解四分之一磁通最低带半满时玻色Laughlin型FCI基态提供解析基础。

## 参数表

| 参数 | 数值 | 出处 |
| --- | --- | --- |
| CDW平带折减莫特能标 | 约200 meV | 2026-2604.02001 |
| 层间跃迁模型能标 τ | 0.2 eV | 2026-2604.02001（该文引文献25） |
| 示例莫尔转角 θ | 7.34° | 2026-2604.02001 |
| 最近邻层内跃迁 t1 | 0.05U | 2026-2604.02001（该文引文献42） |
| 次近邻跃迁 t2 | -0.23 t1 | 2026-2604.02001（DFT色散定比） |
| 第三近邻跃迁 t3 | -0.27 t1 | 2026-2604.02001（DFT色散定比） |
| CCDW SoD超胞 | √13×√13（每SoD含13个Ta原子） | 2026-2604.02001 |
| 两带体系量子度规-Berry曲率逐点约束 | det g_n^μν(k) ≥ (Ω_n^xy/2)²（无单位不等式） | 2025-2512.05477 |
| 拓扑带量子度规BZ积分下界 | (1/2π)∫dk Tr g_n^μν(k) ≥ C_n，拓扑带 C_n ≥ 1 | 2025-2512.05477 |
| 实化TB框架最大演示体系 | 1.5×10⁶原子（单工作站数天） | 2026-2601.12098 |
| 实化TB框架演示最低转角 | 0.09° | 2026-2601.12098 |
| 1.08° TBG能带计算耗时 | 标准笔记本分钟级 | 2026-2601.12098 |

## 适用边界

十二类用法均为'参数外部可调'的模型化框架——TiSe2的CDW序参量是平均场输入而非自洽解，Wannier晶格模型质量依赖第一性原理下折的准确性，两类交变磁体最小模型为骨架式通用模型而非具体材料参数化，奇宇称共线磁体自旋劈裂能标此前仅简报未携数值仍需另核原文，X波磁体几何量与响应闭式公式基于两带模型（多带体系为文中另行推广）、属便于对称性归类与参数扫描的综述级骨架模型而非具体材料参数化，其中d/g/i波（交变磁）破缺时间反演而p/f波保持时间反演，且其Zeeman几何诱导交叉响应的能标在此前定位片段中亦未携带数值，按交变磁序角动量阶数分类的d/g/i波交变磁体可比模型族用法仍仅简报待核、属隔离波对称性效应的对照性模型族而非具体材料参数化且未携数值；HHG机制判别在同一格点间距处两机制均显著（尤其低于最小带隙对应谐波阶）及高阶谐波多导带参与时无法区分、须以最大局域化Wannier函数固定Bloch态相位规范，准晶陈数镶嵌用法仍仅简报待核且限于C8/C10准晶与莫尔紧束缚建模范围（无平移周期下常规布洛赫拓扑不变量不再直接适用、实空间局域拓扑须配合张量网络方法判定），转角1T-TaS2莫尔-莫特用法的跃迁比源自单层DFT色散并直接移用于莫尔模型、层间能标τ=0.2 eV引自体相堆叠文献、关联仅以非共线平均场Hartree-Fock处理而无超越平均场涨落（几何阻挫量子自旋液体等强涨落相不在此范围）、'莫特镶嵌'相图属平均场水平结论；实化哈密顿量近线性标度框架虽把单粒子TB能带计算推至1.5×10⁶原子与0.09°超低转角，但其严格实化（存储减半/加速核心）依赖时间反演对称即无磁场（垂直磁场情形须以复Hermitian的实对称嵌入、维度翻倍处理），超低转角须采用完整共度超胞以容纳莫尔尺度结构弛豫，且该框架止于单粒子能带层级，不消解自洽多体（如转角1T-TaS2平均场Hartree-Fock）计算在小转角下的规模瓶颈；此前新增的含时紧束缚密度矩阵传播HHG逐阶归源用法仍仅简报级待核——上轮所附原文定位片段（arXiv 2410.11541）实际内容为开放量子系统路径积分与Grassmann TEMPO/GTEMPO张量网络求解器综述，未含多层/扭转石墨烯HHG或带内/带间电流分解的任何内容与可核数值，卡片标题、简报与定位片段三者对应关系需复核，核实前该用法不提供任何定量参数与结论；本轮回原文核验成立的四分之一磁通Harper-Hofstadter解析解用法中，子格对称性在准动量空间的存活限于q被4整除的Hofstadter族磁通α=p/q（q=8已需解4×4块，更大q失去解析约化优势），QGT子格分解虽普适于任意子格对称布洛赫哈密顿量、其闭式可用性仍要求非对角块D足够小（不平衡子格体系如dice/Lieb晶格的简并平坦扇区须用非阿贝尔对应、更大块或需结合N带本征投影方法），基带'近FCI理想'为近似而非严格理想（K≈1.083仅略超拓扑下界1），其相对更平坦或严格平坦能带模型（Kapit-Mueller型指数衰减长程微调耦合、微调体系尺寸等）的优势恰在只需最近邻隧穿、无需长程或微调跃迁的实验可实现性。

## 代表作

- 2024-2412.13329-revealing-the-anisotropic-charge-density-wave-order-of-tise2
- 2025-2506.13493-nonlinear-bulk-photocurrent-probe-of-z2-topological-phase-tr
- 2026-2608.11192-floquet-engineering-of-topological-phases-and-magneto-optica
- 2025-2507.03571-phonon-enhanced-optical-spin-conductivity-and-spin-splitter
- 2026-2606.23806-nonrelativistic-spin-orbit-coupling-effects-in-odd-parity-co
- 2025-2504.00122-dynamical-generation-of-higher-order-spin-orbit-couplings-to
- 2023-2310.17007-unambiguous-discrimination-of-high-harmonic-generation-mecha
- 2025-2506.05230-tensor-network-method-for-real-space-topology-in-quasicrysta

## 证据日志

- 2026-09-06｜r3｜仅简报｜[paper:2024-2412.13329-revealing-the-anisotropic-charge-density-wave-order-of-tise2] 多序参量平均场紧束缚CDW哈密顿量：将三个Q方向序参量显式写入TiSe₂的p-d多带模型，使能带折叠结构与能隙可由Δ1、Δ2、Δ3独立调控，为'调序参量—看谱形'提供了可控的理论实验台。
- 2026-09-12｜r7｜仅简报｜[paper:2025-2506.13493-nonlinear-bulk-photocurrent-probe-of-z2-topological-phase-tr] 第一性原理+Wannier紧束缚建模：在真实Z2材料体系中构建可调跨强/弱拓扑相变的晶格模型，用以计算和验证光电流符号与拓扑不变量的对应。
- 2026-09-19｜r23｜仅简报｜[paper:2026-2608.11192-floquet-engineering-of-topological-phases-and-magneto-optica] 二维d波交变磁体紧束缚建模：给出净磁化为零但d波自旋劈裂加SOC的最小模型，是后续其他驱动/材料替换的通用骨架。
- 2026-09-19｜r24｜仅简报｜[paper:2025-2507.03571-phonon-enhanced-optical-spin-conductivity-and-spin-splitter] 含交变磁自旋劈裂的紧束缚模型：提供了描述零净磁矩但动量依赖自旋劈裂能带的最小模型，是计算自旋分辨光学响应的基础构型。
- 2026-09-20｜r28｜仅简报｜[paper:2026-2606.23806-nonrelativistic-spin-orbit-coupling-effects-in-odd-parity-co] k·p/紧束缚有效模型：定量给出Rashba/Weyl/Dresselhaus型自旋劈裂随尼尔矢量方向的可调性及能标。
- 2026-09-20｜r30｜回原文｜[paper:2023-2310.17007-unambiguous-discrimination-of-high-harmonic-generation-mecha] 紧束缚两带模型强场动力学：作为可解析对照检验分解正确性，并展示机制主导性随带隙、色散与场强的转变行为
- 2026-09-20｜r31｜仅简报｜[paper:2025-2506.05230-tensor-network-method-for-real-space-topology-in-quasicrysta] C8/C10 对称准晶与莫尔超晶格紧束缚模型：作为陈数镶嵌的实现平台，展示了准周期调制下局域拓扑的强烈空间涨落。
- 2026-09-25｜r32｜回原文｜[paper:2026-2604.02001-moiré-mott-correlated-mosaics-in-twisted-bilayer-1t-tas2] 转角莫尔超晶格建模（DFT/紧束缚构型扫描）：提取堆叠依赖的层间杂化与窄带参数，量化莫特-单粒子能隙竞争的实空间分布。
- 2026-09-25｜r33｜回原文｜[paper:2026-2601.12098-real-symmetric-hamiltonian-enables-near-linear-scaling-for-f] 实对称紧束缚哈密顿量构造：利用实轨道基与时间反演对称（无磁场）将TB哈密顿量严格实化，是存储减半、运算加速与近线性标度的核心技巧。
- 2026-09-25｜r34｜回原文｜[paper:2025-2512.05477-quantum-geometry-and-x-wave-magnets-with-xp-d-f-g-i] 二带最小紧束缚/解析k·p模型：对p/d/f/g/i各型自旋劈裂能带闭式给出几何量与响应公式，便于对称性归类与参数扫描。
- 2026-09-26｜r36｜回原文｜[paper:2025-2504.00122-dynamical-generation-of-higher-order-spin-orbit-couplings-to] d/g/i波交变磁体紧束缚建模：提供按交变磁序角动量阶数分类的可比模型族，用于隔离波对称性对拓扑响应的影响。
- 2026-09-26｜r37｜回原文｜[paper:2024-2410.11541-dependence-of-high-harmonic-generation-in-twisted-bilayer-gr] 含时紧束缚密度矩阵传播：以长度规范驱动多层/扭转石墨烯并分解带内与带间电流，逐阶定位谐波的带内/带间起源。
- 2026-09-26｜r38｜回原文｜[paper:2026-2608.26099-exact-analytical-spectrum-eigenstates-and-quantum-geometry-o] Harper-Hofstadter 模型（Peierls 替换方格子紧束缚）：在 φ=1/4 时 4×4 布洛赫哈密顿量可精确对角化，给出四条能带的闭式谱。

<!-- /methods-settle:v1 -->

<!-- linsai-wikilinks -->
## 关联概念

- [[2023-2310_17007-unambiguous-discrimination-of-high-harmonic-generation-mecha]]
- [[2025-2506_13493-nonlinear-bulk-photocurrent-probe-of-z2-topological-phase-tr]]
- [[2026-2608_11192-floquet-engineering-of-topological-phases-and-magneto-optica]]
- [[2310.17007]]
- [[2410.11541]]
- [[2412.13329]]
- [[2504.00122]]
- [[2506.05230]]
- [[2506.13493]]
- [[2601.12098]]
- [[2606.23806]]
- [[2608.11192]]
- [[Berry曲率]]
- [[TiSe₂高次谐波揭示电荷密度波各向异性序参量]]
- [[floquet-engineering]]
- [[交变磁体]]
<!-- /linsai-wikilinks -->

---
title: "tight-binding-model"
type: "methods"
created: "2026-09-06T14:41:04Z"
updated: "2026-12-17T11:36:57Z"
tags: ["方法学", "type/method"]
related: ["1807.01616", "2018-1807.02525-floquet-theoretical-formulation-and-analysis-of-high-harmoni", "2023-2310_17007-unambiguous-discrimination-of-high-harmonic-generation-mecha", "2024-2405_16125-impact-of-crystal-symmetries-and-weyl-nodes-on-high-harmonic", "2024-2410.14213-quantum-geometric-tensor-in-systems-with-fractional-band-dis", "2025-2506_13493-nonlinear-bulk-photocurrent-probe-of-z2-topological-phase-tr", "2026-2602.04854-real-and-momentum-space-analysis-of-topological-phases-in-2d", "2026-2606.07983-equilibrium-spin-currents-in-altermagnet-junctions-josephson", "2026-2608_11192-floquet-engineering-of-topological-phases-and-magneto-optica", "2026-2610.35991-theoretical-study-of-high-order-harmonic-generation-in-solid", "2111.10986", "2306.09575", "2310.17007", "2401.09884", "2405.16125", "2407.08420", "2408.04136", "2408.09364", "2410.11541", "2410.11542", "2412.13329", "2501.06885", "2503.13140", "2504.00122", "2506.05230", "2506.13493", "2508.14633", "2512.15370", "2601.12098", "2602.04854", "2602.14875", "2605.22294", "2606.23806", "2608.11192", "2608.26099", "2609.28293", "2610.15251", "5-11", "Berry 曲率", "Berry曲率", "Chern数", "Circular dichroism in high-order harmonic generation: Heralding topological phases and transitions in Chern insulators", "Dynamic moiré-like band modulation in Dirac materials via multi-beam optical interference", "Floquet工程", "Odd-Parity Chiral Magnons in Collinear Antiferromagnetic Multiferroics（共线反铁磁多铁体中的奇宇称手性磁振子）", "R-WSe₂/MoSe₂ 异质双层中 1s–2p 层间激子超快跃迁的贝里曲率贡献", "TDSE", "TiSe₂高次谐波揭示电荷密度波各向异性序参量", "Wannier函数", "Weyl半金属", "arXivID", "arpes", "circular-dichroism", "floquet-engineering", "交变磁体", "位移电流", "光致相变", "层间耦合", "带内载流子动力学对二维材料光学性质的影响：I. 一般理论", "强场驱动", "扭曲双层石墨烯中高次谐波产生的激光椭圆率依赖", "拓扑绝缘体", "拓扑边缘态", "有限尺寸效应", "电荷密度波", "自旋劈裂", "莫尔超晶格", "谷分辨高次谐波：探测 Dirac 锥之外的对称性破缺", "谷极化", "量子几何", "量子度规", "非线性光学", "高次谐波产生"]
source_raw: ""
growth_stage: "mature"
confidence: 0.9
updated_at: "2026-12-17T00:55:00Z"
settled_count: 67
aliases: ["tight-binding", "tight binding", "TB model", "TBM", "紧束缚"]
---

<!-- methods-settle:v1 -->

## 原理

紧束缚模型以原子（或Wannier）轨道为基、用有限截断内跃迁矩阵元构筑稀疏多带晶格哈密顿量，并可引入子格分辨/复数/含时（Peierls相位）跃迁以编码拓扑、SOC、应变与光驱动效应；经扩展Slater-Koster参数化还可将原子间SOC以键依赖、动量依赖形式嵌入多带模型（与纯局域原子内SOC并存，弱SOC、1/Ω主导阶下原子间SOC的光致自旋劈裂以线性阶出现而纯原子内SOC仅二次阶）；Kane-Mele框架结合栅极电场可显式建模Janus型材料（如Pt₂HgSe₃）中自旋轨道质量与电致质量的竞争实现拓扑相门控调谐；四能带d波交变磁Lieb晶格TB模型以含自旋劈裂平带连接几何阻挫与磁性拓扑，蜂窝双能带Dirac锥最小模型支撑拓扑时空晶体解析；并由第一性原理紧束缚模型（如Tc₂Cl₂O）为真实二维交变磁材料提供具体能带与对称性输入、支撑Floquet工程化Chern拓扑调控；亦可结合超导配对（交变磁性下MZM门压窗口判据）等，应用面同前（TiSe₂ CDW、交变磁体、量子几何、HHG、莫尔体系、Majorana零模、拓扑时空晶体、d波交变磁Lieb晶格自旋极化光电流等）。

## 参数表

| 参数 | 数值 | 出处 |
| --- | --- | --- |
| tBLG可公度摩尔超晶格最小超胞扭角 | 21.79° | 2020-2003.03201 |
| kagome紧束缚模型Dirac能带填充 | 1/3填充 | 2024-2409.12345 |
| kagome紧束缚模型Dirac点数 | 2个 | 2024-2409.12345 |
| 超莫尔TB无对角化谱算法测试平台规模 | 2^30站点 | 2024-2409.18898 |
| 热原子实现Haldane紧束缚模型高陈数相Chern数绝对值 | 2（无量纲，|C|=2） | 2025-2509.08411 |
| 屈曲蜂窝单层Floquet拓扑相变路径之一（高阶拓扑绝缘体） | C=0→|C|=1→|C|=2（无量纲Chern数序列） | 2026-2612.00705 |
| 屈曲蜂窝单层Floquet拓扑相变路径之二（量子自旋霍尔绝缘体） | 直接跃迁至|C|=2（无量纲Chern数） | 2026-2612.00705 |

## 适用边界

2026-2612.22071以Tc2Cl2O为代表的第一性原理TB支撑Floquet工程化Chern拓扑为简报级、未携数值，核实前仅限定性结论（Floquet拓扑调控结果依赖所提取TB跃迁参数质量与Floquet截断收敛性）；2026-2612.19688四能带d波交变磁Lieb晶格TB含自旋劈裂平带、2026-2612.16970 Kane-Mele加栅极电场Pt2HgSe3质量竞争、2026-2612.16299拓扑时空晶体双带Dirac锥最小模型等均为简报级未携数值，核实前仅限定性结论；2026-2612.00705扩展Slater-Koster含原子间SOC的Chern数路径与SOC阶数分析已见原文文字但未见具体参数数值、弱SOC 1/Ω主导阶结论依赖微扰展开条件；此前各简报级条目（2026-2612.06080拓扑超导MZM门压窗口、2026-2611.39457子格依赖次近邻跃迁谷陈数、2022-2203.05761两带密度矩阵含退相干及皱褶ZGNR/tTBG/ZGNR横向电场/超莫尔/α-T3/菱方多层/热原子Haldane/ABC/骰子T3/方八角SMF-SOC/零净磁通Haldane/AB双层Haldane/开边界Floquet/d波能隙TB/多轨道与二聚化反铁磁TB/各向异性蜂窝TB/Star-of-David/超莫尔TB/Julia少带TB-Floquet/DMI磁振子TB/石墨烯非均匀场/反自旋Laue群/DFTB/Haldane可调质量项/V2Se2O DFT-Wannier/深度学习TB/两带TDSE解析解（闭式解限定两格点单胞两带单电子情形）/MoS₂含层间TB等）均未携数值、核实前仅限定性结论（含退相干结论依赖唯象参数、谷陈数依赖次近邻截断形式、MZM门压窗口依赖配对与对称破缺参数化形式）；交变磁自旋位移电流Wannier插值（2025-2503.13140）数值属Berry phase法材料属性、极化场线性估算非自洽；ZnO各向异性多带TB（2025-2512.15370）片段未含TB本征参数且角向调制预测与实验存在差异；异质双层Berry曲率（2024-2408.04136）、莫尔微带激子极化子（2025-2503.07712）、奇异平带（2026-2601.20093）、分数阶导数（2024-2410.14213，幂律长程跃迁突破近邻有限截断假设、尾部收敛性与稀疏性成本需检验）、交变磁异质结（2026-2606.07983）、d波交变双子晶格（2026-2602.04854）等仍无核实数值；SSH链闭式Floquet（2018-1807.02525）、kagome质量项分类（2024-2409.12345）、应变石墨烯Peierls耦合Floquet（2026-2605.07190）、可公度摩尔超晶格TB（2020-2003.03201）核实前仅限已携数值；模型整体精度仍受Wannier轨道质量、近邻截断半径、SOC项形式（原子内/原子间取舍与SK键依赖参数化质量）与可公度超胞选取限制，Peierls替换仅以跃迁相位引入光场、强场/多带情形规范与带间耦合近似（含Floquet截断收敛性及高阶1/Ω展开的有效域、第一性原理TB驱动Floquet工程的能带/对称性输入对所得Chern拓扑的可靠性）需另行检验，拓扑时空晶体类含时周期体系的结论亦依赖双带Dirac锥近似与Floquet截断有效性，Lieb晶格平带类模型的自旋劈裂与拓扑结论依赖精确平带（阻挫）几何的理想化假设，原子间SOC项引入增加参数化与第一性原理拟合成本，密度矩阵类含退相干解析结论依赖退相干时间等唯象参数实验校准，大体系实空间含时传播成本仍随原子数增长（学习型TB或可摊薄多热构型采样成本、DFTB推进至数千原子量级但无序构型仍需大超胞统计采样、KPM类属静态谱方法不改变含时传播标度），Wannier插值可靠性依赖所截Wannier基组对低能带完整再现，纳米带输运与门压调控类结果（含MZM门压窗口及Janus型门控拓扑调谐）的器件可比性还受边缘无序、声子散射与有限温效应在TB框架中被忽略的近似限制。

## 代表作

- 2018-1807.02525-floquet-theoretical-formulation-and-analysis-of-high-harmoni
- 2020-2007.13434-intense-laser-driven-electron-dynamics-and-high-harmoni
- 2022-2203.05761-knee-structure-in-the-laser-intensity-dependence-of-high-ord
- 2024-2401.01100-topological-high-harmonic-spectroscopy
- 2024-2409.12345-classification-of-mass-terms-in-kagome-semimetals
- 2026-2605.07190-floquet-second-order-topological-insulator-in-strained-graph
- 2020-2003.03201-high-order-nonlinear-optical-response-of-a-twisted-bilayer-g
- 2026-2610.15251-valley-resolved-high-harmonics-probe-symmetry-brea

## 证据日志

- 2026-11-08｜r123｜仅简报｜[paper:2026-2605.22294-odd-parity-chiral-magnons-in-collinear-antiferromagnetic-mul] Haldane 通量/复跃迁紧束缚建模：将亚晶格内 DMI 映射为反手性 Haldane 通量，建立手性劈裂符号与 DMI 几何的直观对应。
- 2026-11-14｜r132｜仅简报｜[paper:2024-2409.18898-correlated-states-in-super-moiré-materials-with-a-kernel-pol] 超莫尔大尺度紧束缚建模：构造扭转石墨烯/hBN 对齐等多尺度莫尔的原子级大体系哈密顿量，为算法提供 2^30 站点规模的测试平台。
- 2026-11-14｜r135｜仅简报｜[paper:2025-2509.17419-topical-review-the-nature-of-the-ground-state-and-possibilit] Star-of-David团簇分子轨道/紧束缚分析：量化CDW导致的窄带压缩因子，并构造有效单带Hubbard模型以估计U/W莫特判据。
- 2026-11-14｜r136｜仅简报｜[paper:2026-2610.28529-symmetry-guided-machine-learning-of-spin-dependent-nonlinear] 各向异性蜂窝紧束缚模型：通过调节跃迁各向异性、交换场取向与化学势构造可控参数空间，充当数据生成与对称性检验的模型平台。
- 2026-11-15｜r137｜仅简报｜[paper:2025-2508.18361-odd-parity-altermagnetism-originated-from-orbital-orders] 多轨道紧束缚晶格模型：以最简多轨道模型复现轨道序诱导的p/f波自旋劈裂及其随序参量、 Hund耦合的演化。
- 2026-11-15｜r137｜仅简报｜[paper:2025-2508.18360-light-induced-odd-parity-altermagnets-on-dimerized-lattices] 二聚化格子反铁磁紧束缚模型：提供最小晶格模型完整演示PT简并解除、光致自旋劈裂与拓扑相变过程。
- 2026-11-15｜r138｜仅简报｜[paper:2025-2509.19992-breakdown-of-the-symmetry-constraint-in-a-floquet-topologica] 开边界紧束缚数值对角化：直接展示同一准能隙内螺旋边界模与二阶角模的共存，验证混合高阶拓扑相的体边对应。
- 2026-11-15｜r138｜仅简报｜[paper:2025-2503.21766-ultrafast-readout-of-the-order-parameter-symmetry-in-high-tc] d波能隙紧束缚/BCS最小模型（二维方格子、铜氧化物费米面）：以能隙节点与各向异性编码晶体对称性，是取向分辨谐波指纹的理论来源。
- 2026-11-15｜r139｜仅简报｜[paper:2025-2503.04161-square-lattice-model-with-staggered-magnetic-fluxes-zero-che] Haldane型零净磁通紧束缚建模（佩尔斯相位）：以交错复跃迁相位在无真实磁场条件下破缺时间反演并诱导拓扑能带。
- 2026-11-15｜r139｜仅简报｜[paper:2026-2603.24551-interlayer-coupling-and-floquetdriven-topological-phases-in] AB堆叠双层Haldane紧束缚模型：含层间跃迁与层内Haldane磁通的模型使层间耦合与光驱动对拓扑的贡献可被分离解析。
- 2026-11-15｜r140｜仅简报｜[paper:2025-2509.08411-realizing-the-haldane-model-in-thermal-atoms] Haldane紧束缚模型的Chern数能带分析：用以解析调制深度、失谐与相位参数空间中的带隙闭合与高陈数（|C|=2）相的出现。
- 2026-11-15｜r140｜仅简报｜[paper:2025-2504.03842-tunable-topological-phases-in-multilayer-graphene-coupled-to] 多层石墨烯（ABC 堆叠）紧束缚模型：提供层间隧穿 t⊥ 与手性简并能带结构，构成与腔诱导项竞争的另一关键参数轴。
- 2026-11-15｜r140｜仅简报｜[paper:2026-2605.21229-probing-topological-phase-transitions-via-nonlinear-hall-res] 骰子（T3）晶格紧束缚模型：提供枢纽-边缘三子格框架，天然携带可承载非平庸拓扑的简并平带。
- 2026-11-15｜r140｜仅简报｜[paper:2025-2511.13349-topologically-nontrivial-flat-bands-and-quantum-hall-crossov] 紧束缚模型（方八角格子 + SMF/SOC 调制）：给出最小模型，展示 Dirac 节点与平带如何被交错磁通和自旋轨道耦合调制为拓扑非平庸能带。
- 2026-11-15｜r140｜仅简报｜[paper:2025-2511.13349-topologically-nontrivial-flat-bands-and-quantum-hall-crossov] DFT + Wannier 紧束缚参数化：在候选材料中提取真实跃迁参数，论证方八角拓扑平带方案的材料可实现性。
- 2026-11-21｜r1｜仅简报｜[paper:2026-2611.04076-chirality-rules-for-optical-vortices-in-rhombohedr] 菱方堆叠石墨烯多层紧束缚/能带模型：用于确定偶极零点位置与手性规则随层数和堆叠对称性的演化。
- 2026-11-21｜r1｜仅简报｜[paper:2026-2609.21586-floquet-spin-orbit-compensation-and-flat-and-quadr] 紧束缚模型（三带 α-T3 哈密顿量）：提供插值石墨烯与骰子格子的最小模型框架，含离面内 SOC 项。
- 2026-11-26｜r1｜仅简报｜[paper:2026-2611.07435-supermoiré-formation-and-robust-topological-edge-s] 扭转多层石墨烯连续模型/紧束缚计算：计算超莫尔势调制下的低能能带与带隙打开，确认拓扑边缘态的存在。
- 2026-11-27｜r1｜仅简报｜[paper:2026-2611.28797-floquet-induced-valley-polarization-and-topologica] 连续模型/紧束缚计算（tTBG低能模型）：描述莫尔平带在位移场与光场下的能带重构。
- 2026-11-27｜r1｜仅简报｜[paper:2026-2609.18340-tuneable-terahertz-transitions-in-zigzag-graphene-] 紧束缚模型/第一性电子结构计算（对ZGNR施加横向电场）：给出能隙随电场连续可调且覆盖THz能区的定量关系
- 2026-11-28｜r1｜仅简报｜[paper:2026-2611.18042-tunable-valley-filtering-and-splitting-via-gate-co] 紧束缚模型输运模拟：定量给出皱褶石墨烯纳米带中K/K'谷透射率与谷极化度，验证栅压可调的谷过滤。
- 2026-12-03｜r1｜仅简报｜[paper:2026-2611.39457-intrinsic-quantum-valley-hall-effect-in-monolayer-] 紧束缚蜂窝晶格模型含子格依赖次近邻跃迁：在标准Haldane/Kane-Mele框架外引入子格分辨跃迁，揭示谷陈数的本征来源。
- 2026-12-03｜r1｜仅简报｜[paper:2026-2611.36741-symmetric-and-hall-type-transverse-harmonics-in-st] 应变蜂巢格子紧束缚模型：给出可解析控制的Berry曲率与规范势分布，用于分辨谐波对称性
- 2026-12-03｜r1｜仅简报｜[paper:2022-2203.05761-knee-structure-in-the-laser-intensity-dependence-of-high-ord] 两带密度矩阵模型（紧束缚，含退相干）：给出膝结构的解析物理解释——布居饱和与带间极化非线性两段机制的自然衔接
- 2026-12-08｜r1｜仅简报｜[paper:2026-2612.06080-symmetry-driven-electrical-control-of-majorana-fus] 拓扑超导紧束缚建模：给出交变磁对称性下MZM存在性与门压窗口的判据。
- 2026-12-09｜r1｜回原文｜[paper:2026-2612.00705-interatomic-spin-orbit-coupling-controls-floquet-s] 扩展Slater-Koster紧束缚参数化：将原子间SOC以键依赖形式嵌入多带模型，实现SOC微观形式可切换的对照计算。
- 2026-12-14｜r1｜仅简报｜[paper:2026-2612.16299-proposal-of-a-topological-space-time-crystal-in-th] 蜂窝晶格紧束缚模型（graphene-like tight-binding）：以 Dirac 锥双能带作为最小模型，使拓扑不变量与体边对应关系的解析推导可行。
- 2026-12-15｜r1｜仅简报｜[paper:2026-2612.16970-charge-and-spin-hall-viscosities-of-light-driven-m] Kane-Mele紧束缚模型加栅极电场：显式建模Pt2HgSe3的自旋轨道质量、电致质量与拓扑门控调谐。
- 2026-12-16｜r1｜仅简报｜[paper:2026-2612.19688-enhanced-spin-polarized-photocurrent-and-topologic] 四能带d波交变磁Lieb晶格紧束缚模型：提供含自旋劈裂平带的模型平台，连接几何阻挫与磁性拓扑
- 2026-12-17｜r1｜仅简报｜[paper:2026-2612.22071-floquet-engineering-of-chern-topology-in-altermagn] 第一性原理紧束缚模型（以Tc2Cl2O为例）：为真实二维交磁材料的Floquet工程提供具体能带与对称性输入。

<!-- /methods-settle:v1 -->

<!-- linsai-wikilinks -->
## 关联概念

- [[1807.01616]]
- [[2018-1807.02525-floquet-theoretical-formulation-and-analysis-of-high-harmoni]]
- [[2023-2310_17007-unambiguous-discrimination-of-high-harmonic-generation-mecha]]
- [[2024-2405_16125-impact-of-crystal-symmetries-and-weyl-nodes-on-high-harmonic]]
- [[2024-2410.14213-quantum-geometric-tensor-in-systems-with-fractional-band-dis]]
- [[2025-2506_13493-nonlinear-bulk-photocurrent-probe-of-z2-topological-phase-tr]]
- [[2026-2602.04854-real-and-momentum-space-analysis-of-topological-phases-in-2d]]
- [[2026-2606.07983-equilibrium-spin-currents-in-altermagnet-junctions-josephson]]
- [[2026-2608_11192-floquet-engineering-of-topological-phases-and-magneto-optica]]
- [[2026-2610.35991-theoretical-study-of-high-order-harmonic-generation-in-solid]]
- [[2111.10986]]
- [[2306.09575]]
- [[2310.17007]]
- [[2401.09884]]
- [[2405.16125]]
- [[2407.08420]]
- [[2408.04136]]
- [[2408.09364]]
- [[2410.11541]]
- [[2410.11542]]
- [[2412.13329]]
- [[2501.06885]]
- [[2503.13140]]
- [[2504.00122]]
- [[2506.05230]]
- [[2506.13493]]
- [[2508.14633]]
- [[2512.15370]]
- [[2601.12098]]
- [[2602.04854]]
- [[2602.14875]]
- [[2605.22294]]
- [[2606.23806]]
- [[2608.11192]]
- [[2608.26099]]
- [[2609.28293]]
- [[2610.15251]]
- [[5-11]]
- [[Berry 曲率]]
- [[Berry曲率]]
- [[Chern数]]
- [[Circular dichroism in high-order harmonic generation: Heralding topological phases and transitions in Chern insulators]]
- [[Dynamic moiré-like band modulation in Dirac materials via multi-beam optical interference]]
- [[Floquet工程]]
- [[Odd-Parity Chiral Magnons in Collinear Antiferromagnetic Multiferroics（共线反铁磁多铁体中的奇宇称手性磁振子）]]
- [[R-WSe₂/MoSe₂ 异质双层中 1s–2p 层间激子超快跃迁的贝里曲率贡献]]
- [[TDSE]]
- [[TiSe₂高次谐波揭示电荷密度波各向异性序参量]]
- [[Wannier函数]]
- [[Weyl半金属]]
- [[arXivID]]
- [[arpes]]
- [[circular-dichroism]]
- [[floquet-engineering]]
- [[交变磁体]]
- [[位移电流]]
- [[光致相变]]
- [[层间耦合]]
- [[带内载流子动力学对二维材料光学性质的影响：I. 一般理论]]
- [[强场驱动]]
- [[扭曲双层石墨烯中高次谐波产生的激光椭圆率依赖]]
- [[拓扑绝缘体]]
- [[拓扑边缘态]]
- [[有限尺寸效应]]
- [[电荷密度波]]
- [[自旋劈裂]]
- [[莫尔超晶格]]
- [[谷分辨高次谐波：探测 Dirac 锥之外的对称性破缺]]
- [[谷极化]]
- [[量子几何]]
- [[量子度规]]
- [[非线性光学]]
- [[高次谐波产生]]
<!-- /linsai-wikilinks -->

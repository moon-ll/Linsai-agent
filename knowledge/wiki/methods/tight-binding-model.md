---
title: "tight-binding-model"
type: "methods"
created: "2026-09-06T14:41:04Z"
updated: "2026-11-08T05:06:52Z"
tags: ["方法学", "type/method"]
related: ["1807.01616", "2018-1807.02525-floquet-theoretical-formulation-and-analysis-of-high-harmoni", "2023-2310_17007-unambiguous-discrimination-of-high-harmonic-generation-mecha", "2024-2405_16125-impact-of-crystal-symmetries-and-weyl-nodes-on-high-harmonic", "2024-2410.14213-quantum-geometric-tensor-in-systems-with-fractional-band-dis", "2025-2506_13493-nonlinear-bulk-photocurrent-probe-of-z2-topological-phase-tr", "2026-2602.04854-real-and-momentum-space-analysis-of-topological-phases-in-2d", "2026-2606.07983-equilibrium-spin-currents-in-altermagnet-junctions-josephson", "2026-2608_11192-floquet-engineering-of-topological-phases-and-magneto-optica", "2026-2610.35991-theoretical-study-of-high-order-harmonic-generation-in-solid", "2111.10986", "2306.09575", "2310.17007", "2401.09884", "2405.16125", "2407.08420", "2408.04136", "2408.09364", "2410.11541", "2410.11542", "2412.13329", "2501.06885", "2503.13140", "2504.00122", "2506.05230", "2506.13493", "2508.14633", "2512.15370", "2601.12098", "2602.04854", "2602.14875", "2605.22294", "2606.23806", "2608.11192", "2608.26099", "2609.28293", "2610.15251", "5-11", "Berry", "Berry 曲率", "Berry曲率", "Chern数", "Circular dichroism in high-order harmonic generation: Heralding topological phases and transitions in Chern insulators", "Dynamic moiré-like band modulation in Dirac materials via multi-beam optical interference", "Han", "R-WSe₂/MoSe₂ 异质双层中 1s–2p 层间激子超快跃迁的贝里曲率贡献", "TDSE", "TiSe₂高次谐波揭示电荷密度波各向异性序参量", "Wannier函数", "Weyl半金属", "arXivID", "arpes", "circular-dichroism", "floquet-engineering", "交变磁体", "位移电流", "层间耦合", "带内载流子动力学对二维材料光学性质的影响：I. 一般理论", "强场驱动", "扭曲双层石墨烯中高次谐波产生的激光椭圆率依赖", "拓扑绝缘体", "电荷密度波", "自旋劈裂", "莫尔超晶格", "谷分辨高次谐波：探测 Dirac 锥之外的对称性破缺", "量子几何", "量子度规", "非线性光学", "高次谐波产生"]
source_raw: ""
growth_stage: "mature"
confidence: 0.9
updated_at: "2026-11-08T00:05:55Z"
settled_count: 48
aliases: ["tight-binding", "tight binding", "TB model", "TBM", "紧束缚"]
---

<!-- methods-settle:v1 -->

## 原理

紧束缚模型以原子（或Wannier）轨道为基、用有限截断内跃迁矩阵元构筑稀疏多带晶格哈密顿量，应用面广泛：含TiSe₂多带平均场CDW序参量、Wannier下折跨拓扑相变晶格模型、交变磁体最小模型族及p/d/f/g/i各型X波磁体框架、多带/两带闭式量子度规与Berry曲率（含Zeeman、密度矩阵、非厄米推广）、高次谐波机制分离与Floquet-Bloch光学电流、SSH/Holstein电声耦合联合求解、Wannier+TDDM含时驱动多层/扭转石墨烯逐谐波阶归源、魔角/魔距等价类距离依赖Slater-Koster层间跃迁、Haldane型复数次近邻手性跃迁、补偿亚铁磁巨自旋劈裂Wannier最小模型、Harper-Hofstadter在φ=1/4精确解析对角化、实对称化近线性百万原子级能带计算、层状反铁磁（CrI3）能带与偶极矩阵元作非线性光学输入、拓扑反铁磁量子度量偶极子、WP2/TaAs等Weyl半金属多带TDSE-HHG、ARPES初态Wannier输入、THz石墨烯纳米带Floquet、动态莫尔映射magic-angle到光场参数、蜂窝晶格交错交换场自旋劈裂、C8/C10准晶莫尔陈数镶嵌、转角双层1T-TaS2莫尔-莫特竞争、弱耦合分子晶体双分子二聚体最小模型、含三角翘曲与高阶项的扩展k·p/紧束缚逐阶对称破缺归源、可公度摩尔超晶格TB（θ=21.79°最小超胞提供tBLG能带与跃迁偶极矩阵元、作非微扰强场高阶非线性光学输入）、kagome紧束缚最小晶格模型（1/3填充Dirac能带、两个Dirac点，作为质量项分类载体）、Peierls相位耦合含时紧束缚（以跃迁相因子t·exp(ie/ℏ∫A·dl)引入光场，在有限尺寸样品谱中分辨Floquet二阶拓扑绝缘体0D角态与一阶/二阶边界态）、SSH型交错势双带链紧束缚模型（解析能带+闭式Floquet处理，解析证明HHG带内/带间双平台及宽度标度律）、两带紧束缚TDSE动量表解析解（对任意维度两格点单胞与任意矢量势A(t)给出单电子波函数系数的闭式解，可作数值TDSE与近似方法如Houston基+Landau-Zener的精确基准）、Grünwald-Letnikov分数阶导数紧束缚模型（格点上直接实现分数色散、等价幂律长程跃迁，可推广到其它晶格与维度做色散与量子几何工程）、二维交变磁体/p波磁体异质结格点模型直接计算平衡自旋流随结参数依赖、d波交变磁双子晶格有效模型以子晶格间跃迁强度为可调参量扫描相图并定位拓扑相变临界点与能隙闭合位置、奇异平带紧束缚晶格模型提供带触点与平带缠绕平台（演示量子几何使能的Landau-Zener隧穿与平带离域动力学）、DFT参数化k·p/紧束缚为不同扭转角异质双层提供低能能带与Berry曲率随堆叠几何演化输入（1s-2p层间激子语境）、莫尔微带连续/紧束缚模型提供电子态miniband色散与带边/范霍夫结构并决定激子极化子临界填充位置、最大局域化Wannier函数紧束缚插值（Wannier90类流程）在稠密k网格上高效计算自旋分辨位移电流张量频率谱（支撑VOX₂巨自旋位移电流与σxxx随铁电极化可调结论）、含层间跃迁紧束缚模型为单层/双层MoS₂提供真实能带与动量依赖跃迁偶极（使谐波计算超越抛物带/两带近似）、深度学习紧束缚哈密顿量以等变神经网络学习构型-哈密顿映射（对任意热构型以第一性原理精度即时给出TB矩阵元，使大体系、多热构型HHG计算在成本上可行）、DFT-Wannier参数化的V2Se2O族交变磁体最小TB哈密顿量（将DFT能带投影为以V-d轨道为主、可解析调用的多带模型，为输运与强场带动力学模拟提供真实能带基础）、ZnO各向异性多带紧束缚/k·p建模（提供沿不同晶轴方向的色散与带间偶极矩阵元d_cv(k)作为取向依赖HHG模拟的关键微观输入，以多个耦合价带经隧穿跃迁至导带的图像定性复现谐波产率随偏振角的强各向异性调制：a-cut面奇偶次谐波并存、c-cut面仅奇次）、Haldane/陈绝缘体可调质量项紧束缚模型（同一模型内通过质量项连续扫描实现拓扑平庸相、非平庸相及相变点的对照研究，为拓扑高次谐波谱学提供单一模型内可连续调制的对照平台）、DFTB（密度泛函紧束缚，以DFT派生的最小基组双中心参数化将紧束缚扩展至数千原子量级大超胞，使不同空位构型的电子结构计算成为可能）、反自旋Laue群分类的最小k·p/紧束缚模型构建（为反交变磁体每个群类给出代表性最小模型、显式展示自旋劈裂的波矢依赖形式）、石墨烯强场能带模型（紧束缚/狄拉克锥，以中心对称二维能带体系为算例演示空间非均匀场诱导的偶次谐波与产率增强）、本轮新增少带紧束缚Floquet-Bloch固态HHG的Julia实现（在少带TB框架下计算驱动电流及高次谐波谱，为固态HHG建模提供轻量可复用的数值途径）与Haldane通量/复跃迁磁振子紧束缚建模（将共线反铁磁多层中亚晶格内DMI映射为反手性Haldane通量，建立奇宇称手性磁振子劈裂符号与DMI几何的直观对应，把TB复跃迁框架从电子能带推广至磁振子体系）。

## 参数表

| 参数 | 数值 | 出处 |
| --- | --- | --- |
| tBLG可公度摩尔超晶格最小超胞扭角θ | 21.79° | paper:2020-2003.03201-high-order-nonlinear-optical-response-of-a-twisted-bilayer-g |
| kagome紧束缚模型Dirac能带电子填充 | 1/3（费米填充） | paper:2024-2409.12345-classification-of-mass-terms-in-kagome-semimetals |
| kagome最小晶格模型Dirac点数目 | 2个 | paper:2024-2409.12345-classification-of-mass-terms-in-kagome-semimetals |
| VOI₂单层P↓M↑↓构型沿面内a轴铁电极化P | −2.77×10⁻¹⁰ C/m | paper:2025-2503.13140-giant-spin-shift-current-in-two-dimensional-altermagnetic-mu |
| VOI₂对应极化场EP（原文以E=P/ε₀关系估算） | ≈7.026 V/Å | paper:2025-2503.13140-giant-spin-shift-current-in-two-dimensional-altermagnetic-mu |
| DFTB大超胞不同空位构型电子结构计算规模 | 数千原子量级 | paper:2026-2608.04742-atomic-scale-ordering-of-sulfur-vacancies-enhance-charge-tr |

## 适用边界

本轮两条新证据（2026-2611.00354 Julia少带TB-Floquet-Bloch固态HHG实现、2026-2605.22294亚晶格DMI映射反手性Haldane通量磁振子建模）均仅简报级携入、未携数值，核实前仅限定性结论（少带截断与Floquet-Bloch展开收敛性/代码基准验证细节、DMI-通量映射的参数化与手性劈裂符号判据待回原文核实）；石墨烯非均匀场诱导谐波（2025-2508.00273）仅简报级携入、未携数值，核实前仅限定性结论（非均匀场的空间分布/梯度参数设置、偶次谐波产率增强的具体幅度及中心对称二维体系中反演对称破缺机制的定量细节待回原文核实）；反自旋Laue群分类最小k·p/紧束缚模型（2026-2608.19056）仅简报级携入、未携数值，核实前仅限定性结论（各群类代表模型的自旋劈裂波矢依赖具体形式、d/g波节点图样与输运/光学响应估算的定量结果待回原文核实）；DFTB（2026-2608.04742）仅简报级携入、未携具体数值（Slater-Koster参数化来源、双中心近似的适用范围、有序/随机空位构型统计采样规模与收敛性均无具体数），核实前仅限定性结论——DFTB为DFT派生的半经验最小基组双中心近似、其精度依赖参数化方案的可迁移性（尤其对含缺陷非平衡构型的转移误差待回原文核实）；Haldane/陈绝缘体可调质量项TB（2024-2401.01100）仅简报级携入、未携数值，核实前仅限定性结论（质量项扫描区间、Chern数相变点位置及平庸/非平庸相谐波对照的具体结论待回原文核实）；ZnO各向异性多带TB/k·p取向依赖HHG（2025-2512.15370）已携原文定位片段但片段内未含TB本征参数数值（跃迁矩阵元、带隙、d_cv(k)均无具体数，片段所携仅为实验激光/样品参数如3.2 μm驱动波长、45 fs脉宽、1 TW/cm²强度、50 µm厚c-cut/a-cut样品），且模型按六方晶格对称给出谐波强度的三重角向调制而实验测得四重对称，提示该各向异性多带模型结果对激光波长与峰值强度等精细参数敏感、理论-实验对称性差异的来源待回全文核实；V2Se2O族交变磁体DFT-Wannier紧束缚（2026-2602.09465）仅简报级携入、未携数值，核实前仅限定性结论（'V-d轨道为主'最小模型对DFT能带尤其是交变磁自旋劈裂与节点结构的再现精度、最小截断的轨道/近邻取舍及其对输运与强场动力学结论的敏感性均待回原文核实）；深度学习紧束缚哈密顿量（2026-2610.35991）、两带TDSE解析解（2020-2007.13434，闭式解限定两格点单胞/两带单电子情形）、MoS₂含层间跃迁紧束缚（2021-2111.10986）等此前简报级条目亦未携数值、核实前仅限定性结论；交变磁体自旋位移电流Wannier插值（2025-2503.13140）已回原文核实但其所携数值（VOI₂极化−2.77×10⁻¹⁰ C/m与极化场7.026 V/Å）属Berry phase法材料属性而非TB本征参数、极化场由E=P/ε₀线性估算非自洽场结果外推需谨慎；异质双层Berry曲率（2024-2408.04136）、莫尔微带激子极化子（2025-2503.07712）、奇异平带（2026-2601.20093）、分数阶导数（2024-2410.14213，其幂律长程跃迁突破传统近邻有限截断假设、尾部收敛性与稀疏性/成本需另行检验）、交变磁体异质结（2026-2606.07983）、d波交变磁双子晶格（2026-2602.04854）等简报级条目仍无核实数值，SSH链闭式Floquet（2018-1807.02525）、kagome质量项分类（2024-2409.12345）、应变石墨烯Peierls耦合Floquet（2026-2605.07190）及可公度摩尔超晶格TB（2020-2003.03201）核实前仅限已携数值（θ=21.79°、1/3填充、两个Dirac点）；模型整体精度仍受Wannier轨道质量、近邻截断半径与可公度超胞选取（仅特定离散扭角可严格周期化）限制，Peierls替换把光场仅以跃迁相位引入、强场/多带情形的规范与带间耦合近似需另行检验（少带Floquet-Bloch实现还叠加Floquet截断与收敛性问题），大体系实空间含时传播的计算成本仍随原子数显著增长（学习型TB或可摊薄多热构型采样的矩阵元获取成本、DFTB虽把可处理规模推进至数千原子量级但随机无序构型仍需大超胞统计采样与构型平均，且二者均以参数化/训练数据覆盖范围与转移误差为代价、不改变波包传播本身的标度），Wannier插值对位移电流类响应的可靠性亦依赖所截Wannier基组对低能带的完整再现。

## 代表作

- 2018-1807.02525-floquet-theoretical-formulation-and-analysis-of-high-harmoni
- 2020-2007.13434-intense-laser-driven-electron-dynamics-and-high-harmonic-gen
- 2024-2401.01100-topological-high-harmonic-spectroscopy
- 2024-2409.12345-classification-of-mass-terms-in-kagome-semimetals
- 2026-2605.07190-floquet-second-order-topological-insulator-in-strained-graph
- 2020-2003.03201-high-order-nonlinear-optical-response-of-a-twisted-bilayer-g
- 2026-2610.15251-valley-resolved-high-harmonics-probe-symmetry-brea
- 2024-110.115415-dependence-of-high-harmonic-generation-in-twisted-bilayer-gr

## 证据日志

- 2026-10-10｜r66｜仅简报｜[paper:2024-2403.09935-topological-frequency-conversion-in-rhombohedral-multilayer] 菱方多层石墨手性低能紧束缚模型：(vσ·k)^J 手性模型给出 Berry 曲率热点与谷陈数 ∝J，解释层数依赖的量子化幅值与谷-螺旋度选择性。
- 2026-10-11｜r71｜仅简报｜[paper:2025-2511.15178-wannier-based-analysis-of-the-direct-indirect-bandgap-transi] 最大局域化Wannier函数紧束缚构建（Wannier90类流程）：把DFT能带转化为原子轨道分辨的跃迁参数，实现层间耦合的逐通道分解，直接揭示pz-px/py通道对间接带隙的隐性贡献。
- 2026-10-11｜r71｜仅简报｜[paper:2026-2602.14875-probing-topological-floquet-states-in-graphene-with-ultrafas] 含时周期驱动的紧束缚模型：对石墨烯纳米带在THz驱动下的Floquet能带与边界态局域化进行建模，给出可对照STM谱学的理论预言。
- 2026-10-16｜r74｜仅简报｜[paper:2024-2404.12345-compensated-ferrimagnets-with-colossal-spin-splitting-in-org] Wannier/紧束缚有效模型分析：从第一性原理结果中剥离出最小模型，将巨自旋劈裂归因于二聚体诱导的自旋依赖跃迁，澄清机制。
- 2026-10-16｜r74｜仅简报｜[paper:2025-2502.04920-discovery-of-a-large-magnetic-nonlinear-hall-effect-in-an-al] 含手性次近邻跳跃的紧束缚/有效模型分析：复数次近邻跳跃（Haldane型手性项）被指认为贝里曲率与非线性霍尔的微观来源，建立了符号—磁手性对应关系。
- 2026-10-17｜r75｜仅简报｜[paper:2024-110.115415-dependence-of-high-harmonic-generation-in-twisted-bilayer-gr] 扭转双层石墨烯紧束缚/莫尔连续模型：提供含层间隧穿的扭角依赖能带，定位范霍夫奇点与平带化，作为 HHG 模拟的输入。
- 2026-10-17｜r75｜仅简报｜[paper:2025-2512.02623-high-harmonic-generation-from-two-weakly-coupled-molecules-a] 双分子紧束缚（二聚体）模型：将弱耦合分子晶体约化为最小两分子模型，可在谐波谱中分离并对比分子内与分子间通道的贡献。
- 2026-10-17｜r79｜仅简报｜[paper:2026-2610.15251-valley-resolved-high-harmonics-probe-symmetry-brea] 含三角翘曲与高阶项的 k·p/紧束缚扩展哈密顿量：逐阶开启狄拉克哈密顿量之上的对称破缺项，直接映射各修正对谐波谱的定量贡献。
- 2026-10-18｜r82｜仅简报｜[paper:2020-2003.03201-high-order-nonlinear-optical-response-of-a-twisted-bilayer-g] 可公度摩尔超晶格紧束缚模型（θ=21.79° 最小超胞）：提供 tBLG 摩尔超胞的能带与跃迁偶极矩阵元，是非微扰强场计算的出发点。
- 2026-10-18｜r84｜仅简报｜[paper:2024-2409.12345-classification-of-mass-terms-in-kagome-semimetals] kagome 紧束缚模型（1/3 填充 Dirac 能带）：提供了含两个 Dirac 点的最小晶格模型，作为质量项分析的具体载体。
- 2026-10-18｜r84｜仅简报｜[paper:2026-2605.07190-floquet-second-order-topological-insulator-in-strained-graph] Peierls耦合的含时紧束缚模型：以跃迁相因子 t·exp(ie/ℏ∫A·dl) 引入光场，直接在有限尺寸样品谱中分辨0D角态与一阶/二阶边界态。
- 2026-10-23｜r86｜仅简报｜[paper:2018-1807.02525-floquet-theoretical-formulation-and-analysis-of-high-harmoni] 紧束缚交错势链（SSH型双带）模型：解析能带+闭式Floquet处理，用于解析证明带内/带间双平台及宽度标度律
- 2026-10-23｜r88｜仅简报｜[paper:2024-2410.14213-quantum-geometric-tensor-in-systems-with-fractional-band-dis] Grünwald-Letnikov分数阶导数紧束缚模型：提供格点上可实现的分数色散构造方案（等价于幂律长程跃迁），可推广到其它晶格与维度做色散与几何工程。
- 2026-10-23｜r88｜仅简报｜[paper:2026-2606.07983-equilibrium-spin-currents-in-altermagnet-junctions-josephson] 紧束缚格点模型：构造二维交变磁体/p波磁体异质结，直接计算平衡自旋流随结参数的依赖关系
- 2026-10-23｜r88｜仅简报｜[paper:2026-2602.04854-real-and-momentum-space-analysis-of-topological-phases-in-2d] 双子晶格紧束缚模型（d波交变磁有效模型）：以子晶格间跃迁强度为可调参量扫描相图，定位拓扑相变临界点与能隙闭合位置。
- 2026-10-24｜r94｜仅简报｜[paper:2026-2601.20093-quantum-geometry-enabled-landau-zener-tunneling-in-singular] 奇异平带紧束缚晶格模型：提供带触点与平带缠绕的具体平台，用于演示隧穿与平带离域动力学
- 2026-10-25｜r97｜仅简报｜[paper:2024-2408.04136-berry-curvature-contribution-towards-1s-2p-interlayer-excito] 第一性原理能带与贝里曲率计算（DFT参数化k·p/紧束缚）：为不同扭转角下异质双层提供低能能带与贝里曲率随堆叠几何演化的定量输入。
- 2026-10-25｜r97｜仅简报｜[paper:2025-2503.07712-purely-electronic-model-for-exciton-polaron-formation-in-moi] 莫尔微带连续/紧束缚模型：提供电子态的莫尔miniband色散与带边/范霍夫结构，作为极化子物理的输入并决定临界填充位置。
- 2026-10-25｜r98｜回原文｜[paper:2025-2503.13140-giant-spin-shift-current-in-two-dimensional-altermagnetic-mu] 最大局域化瓦尼尔函数紧束缚插值（Wannier90类流程）：在稠密k网格上高效计算自旋分辨位移电流张量的频率谱。
- 2026-10-25｜r98｜仅简报｜[paper:2021-2111.10986-high-harmonic-generation-in-monolayer-and-bilayer-of-transit] 紧束缚模型（含层间跃迁）：为单层/双层 MoS2 提供真实能带与动量依赖跃迁偶极，使谐波计算超越抛物带/两带近似。
- 2026-10-30｜r101｜仅简报｜[paper:2020-2007.13434-intense-laser-driven-electron-dynamics-and-high-harmonic-gen] 两带紧束缚TDSE动量表解析解：对任意维度两格点单胞与任意矢量势A(t)给出单电子波函数系数的闭式解，可作数值TDSE与近似方法（如Houston基+Landau-Zener）的精确基准。
- 2026-10-30｜r102｜仅简报｜[paper:2026-2610.35991-theoretical-study-of-high-order-harmonic-generation-in-solid] 深度学习紧束缚哈密顿量（等变神经网络学习构型-哈密顿映射）：对任意热构型以第一性原理精度即时给出 TB 矩阵元，使大体系、多热构型的 HHG 计算在成本上可行。
- 2026-10-31｜r103｜仅简报｜[paper:2026-2602.09465-realistic-tight-binding-model-for-v2se2o-family-altermagnets] DFT-Wannier紧束缚参数化：将DFT能带投影为以V-d轨道为主的最小TB哈密顿量，为输运或强场带动力学模拟提供可直接调用的可解析多带模型。
- 2026-10-31｜r106｜回原文｜[paper:2025-2512.15370-orientation-dependent-high-harmonic-generation-in-zno] 各向异性能带与带间偶极矩阵元建模（紧束缚/k·p）：提供ZnO沿不同晶轴方向的色散与d_cv(k)输入，是取向依赖模拟的关键微观参量。
- 2026-10-31｜r109｜仅简报｜[paper:2024-2401.01100-topological-high-harmonic-spectroscopy] Haldane/陈绝缘体紧束缚模型（可调质量项）：通过质量项连续扫描实现同一模型内拓扑平庸相、非平庸相及相变点的对照研究。
- 2026-11-06｜r115｜仅简报｜[paper:2026-2608.04742-atomic-scale-ordering-of-sulfur-vacancies-enhances-charge-tr] DFTB（密度泛函紧束缚）：使数千原子量级大超胞中不同空位构型（有序 vs 随机）的电子结构计算成为可能。
- 2026-11-06｜r116｜仅简报｜[paper:2026-2608.19056-anti-spin-laue-groups-classification-of-anti-altermagnets-an] 最小k·p/紧束缚模型构建：为每个群类给出代表性最小模型，显式展示自旋劈裂的波矢依赖形式（如d/g波节点图样），可直接用于输运与光学响应估算。
- 2026-11-07｜r118｜仅简报｜[paper:2025-2508.00273-spatially-inhomogeneous-field-induced-harmonic-radiation-in] 石墨烯强场能带模型（紧束缚/狄拉克锥）：提供中心对称二维能带体系作为算例，演示非均匀场诱导的偶次谐波与产率增强。
- 2026-11-08｜r123｜仅简报｜[paper:2026-2611.00354-a-julia-implementation-of-floquet-bloch-theory-for] 紧束缚模型固态 HHG 计算：在少带紧束缚框架下计算驱动电流及高次谐波谱，为固态 HHG 建模提供轻量途径。
- 2026-11-08｜r123｜仅简报｜[paper:2026-2605.22294-odd-parity-chiral-magnons-in-collinear-antiferromagnetic-mul] Haldane 通量/复跃迁紧束缚建模：将亚晶格内 DMI 映射为反手性 Haldane 通量，建立手性劈裂符号与 DMI 几何的直观对应。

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
- [[Berry]]
- [[Berry 曲率]]
- [[Berry曲率]]
- [[Chern数]]
- [[Circular dichroism in high-order harmonic generation: Heralding topological phases and transitions in Chern insulators]]
- [[Dynamic moiré-like band modulation in Dirac materials via multi-beam optical interference]]
- [[Han]]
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
- [[层间耦合]]
- [[带内载流子动力学对二维材料光学性质的影响：I. 一般理论]]
- [[强场驱动]]
- [[扭曲双层石墨烯中高次谐波产生的激光椭圆率依赖]]
- [[拓扑绝缘体]]
- [[电荷密度波]]
- [[自旋劈裂]]
- [[莫尔超晶格]]
- [[谷分辨高次谐波：探测 Dirac 锥之外的对称性破缺]]
- [[量子几何]]
- [[量子度规]]
- [[非线性光学]]
- [[高次谐波产生]]
<!-- /linsai-wikilinks -->

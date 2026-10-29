---
title: "tight-binding-model"
type: "methods"
created: "2026-09-06T14:41:04Z"
updated: "2026-10-26T18:55:37Z"
tags: ["方法学", "type/method"]
related: ["1807.01616", "2023-2310_17007-unambiguous-discrimination-of-high-harmonic-generation-mecha", "2024-2405_16125-impact-of-crystal-symmetries-and-weyl-nodes-on-high-harmonic", "2025-2506_13493-nonlinear-bulk-photocurrent-probe-of-z2-topological-phase-tr", "2026-2608_11192-floquet-engineering-of-topological-phases-and-magneto-optica", "2111.10986", "2306.09575", "2310.17007", "2401.09884", "2405.16125", "2407.08420", "2408.04136", "2408.09364", "2410.11541", "2410.11542", "2412.13329", "2501.06885", "2503.13140", "2504.00122", "2506.05230", "2506.13493", "2508.14633", "2601.12098", "2602.14875", "2606.23806", "2608.11192", "2608.26099", "2609.28293", "2610.15251", "5-11", "Berry 曲率", "Berry曲率", "Circular dichroism in high-order harmonic generation: Heralding topological phases and transitions in Chern insulators", "Dynamic moiré-like band modulation in Dirac materials via multi-beam optical interference", "R-WSe₂/MoSe₂ 异质双层中 1s–2p 层间激子超快跃迁的贝里曲率贡献", "TDSE", "TiSe₂高次谐波揭示电荷密度波各向异性序参量", "Wannier函数", "Weyl半金属", "arpes", "circular-dichroism", "floquet-engineering", "交变磁体", "位移电流", "层间耦合", "带内载流子动力学对二维材料光学性质的影响：I. 一般理论", "扭曲双层石墨烯中高次谐波产生的激光椭圆率依赖", "拓扑绝缘体", "电荷密度波", "自旋劈裂", "莫尔超晶格", "谷分辨高次谐波：探测 Dirac 锥之外的对称性破缺", "量子几何", "量子度规", "非线性光学", "高次谐波产生"]
source_raw: ""
growth_stage: "mature"
confidence: 0.9
updated_at: "2026-10-25T10:21:58Z"
settled_count: 39
aliases: ["tight-binding", "tight binding", "TB model", "TBM", "紧束缚"]
---

<!-- methods-settle:v1 -->

## 原理

紧束缚模型以原子（或Wannier）轨道为基、用有限截断内跃迁矩阵元构筑稀疏多带晶格哈密顿量，应用面广泛：含TiSe₂多带平均场CDW序参量、Wannier下折跨拓扑相变晶格模型、交变磁体最小模型族及p/d/f/g/i各型X波磁体框架、多带/两带闭式量子度规与Berry曲率（含Zeeman、密度矩阵、非厄米推广）、高次谐波机制分离与Floquet-Bloch光学电流、SSH/Holstein电声耦合联合求解、Wannier+TDDM含时驱动多层/扭转石墨烯逐谐波阶归源、魔角/魔距等价类距离依赖Slater-Koster层间跃迁、Haldane型复数次近邻手性跃迁、补偿亚铁磁巨自旋劈裂Wannier最小模型、Harper-Hofstadter在φ=1/4精确解析对角化、实对称化近线性百万原子级能带计算、层状反铁磁（CrI3）能带与偶极矩阵元作非线性光学输入、拓扑反铁磁量子度量偶极子、WP2/TaAs等Weyl半金属多带TDSE-HHG、ARPES初态Wannier输入、THz石墨烯纳米带Floquet、动态莫尔映射magic-angle到光场参数、蜂窝晶格交错交换场自旋劈裂、C8/C10准晶莫尔陈数镶嵌、转角双层1T-TaS2莫尔-莫特竞争、弱耦合分子晶体双分子二聚体最小模型、含三角翘曲与高阶项的扩展k·p/紧束缚逐阶对称破缺归源、可公度摩尔超晶格TB（θ=21.79°最小超胞提供tBLG能带与跃迁偶极矩阵元、作非微扰强场高阶非线性光学输入）、kagome紧束缚最小晶格模型（1/3填充Dirac能带、两个Dirac点，作为质量项分类载体）、Peierls相位耦合含时紧束缚（以跃迁相因子t·exp(ie/ℏ∫A·dl)引入光场，在有限尺寸样品谱中分辨Floquet二阶拓扑绝缘体0D角态与一阶/二阶边界态）、SSH型交错势双带链紧束缚模型（解析能带+闭式Floquet处理，解析证明HHG带内/带间双平台及宽度标度律）、Grünwald-Letnikov分数阶导数紧束缚模型在格点上直接实现分数色散（等价于幂律长程跃迁）并可推广到其它晶格与维度做色散与量子几何工程、二维交变磁体/p波磁体异质结紧束缚格点模型直接计算平衡自旋流随结参数的依赖、d波交变磁双子晶格有效模型以子晶格间跃迁强度为可调参量扫描相图并定位拓扑相变临界点与能隙闭合位置、奇异平带紧束缚晶格模型提供带触点与平带缠绕的具体平台（演示量子几何使能的Landau-Zener隧穿与平带离域动力学）、DFT参数化k·p/紧束缚为不同扭转角异质双层提供低能能带与Berry曲率随堆叠几何演化的定量输入（1s-2p层间激子语境）、莫尔微带连续/紧束缚模型提供电子态miniband色散与带边/范霍夫结构并决定激子极化子临界填充位置；本轮新增：最大局域化Wannier函数紧束缚插值（Wannier90类流程）在稠密k网格上高效计算自旋分辨位移电流张量的频率谱（支撑VOX₂二维铁电交变磁体中σyyy巨自旋位移电流与σxxx随铁电极化可调的结论），以及含层间跃迁紧束缚模型为单层/双层MoS₂提供真实能带与动量依赖跃迁偶极、使谐波计算超越抛物带/两带近似。

## 参数表

| 参数 | 数值 | 出处 |
| --- | --- | --- |
| tBLG可公度摩尔超晶格最小超胞扭角θ | 21.79° | paper:2020-2003.03201-high-order-nonlinear-optical-response-of-a-twisted-bilayer-g |
| kagome紧束缚模型Dirac能带电子填充 | 1/3（费米填充） | paper:2024-2409.12345-classification-of-mass-terms-in-kagome-semimetals |
| kagome最小晶格模型Dirac点数目 | 2个 | paper:2024-2409.12345-classification-of-mass-terms-in-kagome-semimetals |
| VOI₂单层P↓M↑↓构型沿面内a轴铁电极化P | −2.77×10⁻¹⁰ C/m | paper:2025-2503.13140-giant-spin-shift-current-in-two-dimensional-altermagnetic-mu |
| VOI₂对应极化场EP（原文以E=P/ε₀关系估算） | ≈7.026 V/Å | paper:2025-2503.13140-giant-spin-shift-current-in-two-dimensional-altermagnetic-mu |

## 适用边界

本轮新证据中MoS₂单层/双层含层间跃迁紧束缚（2021-2111.10986）仅简报级携入、未携数值，核实前仅限定性结论（提供真实能带与动量依赖跃迁偶极、超越抛物带/两带近似）；交变磁体自旋位移电流Wannier插值（2025-2503.13140）已回原文核实，但其携带数值（VOI₂极化−2.77×10⁻¹⁰ C/m与极化场7.026 V/Å）属Berry phase法算得的材料属性而非紧束缚模型本征参数，且极化场由E=P/ε₀线性估算、非自洽场结果，外推需谨慎；此前异质双层Berry曲率（2024-2408.04136）、莫尔微带激子极化子（2025-2503.07712）、奇异平带（2026-2601.20093）、分数阶导数（2024-2410.14213）、交变磁体异质结（2026-2606.07983）、d波交变磁双子晶格（2026-2602.04854）等简报级证据仍无核实数值，其中分数色散'等价于幂律长程跃迁'突破传统近邻有限截断假设、长程跃迁尾部收敛性与稀疏性/计算成本需另行检验；SSH链闭式Floquet（2018-1807.02525）、kagome质量项分类（2024-2409.12345）、应变石墨烯Peierls耦合Floquet（2026-2605.07190）及可公度摩尔超晶格TB（2020-2003.03201）等简报级条目核实前仅限已携数值（θ=21.79°、1/3填充、两个Dirac点）；模型整体精度仍受Wannier轨道质量、近邻截断半径与可公度超胞选取（仅特定离散扭角可严格周期化）限制，Peierls替换把光场仅以跃迁相位引入、强场/多带情形的规范与带间耦合近似需另行检验，大体系实空间含时传播的计算成本仍随原子数显著增长，Wannier插值对位移电流类响应的可靠性亦依赖所截Wannier基组对低能带的完整再现。

## 代表作

- 2018-1807.02525-floquet-theoretical-formulation-and-analysis-of-high-harmoni
- 2024-2409.12345-classification-of-mass-terms-in-kagome-semimetals
- 2026-2605.07190-floquet-second-order-topological-insulator-in-strained-graph
- 2020-2003.03201-high-order-nonlinear-optical-response-of-a-twisted-bilayer-g
- 2026-2610.15251-valley-resolved-high-harmonics-probe-symmetry-brea
- 2024-110.115415-dependence-of-high-harmonic-generation-in-twisted-bilayer-gr
- 2025-2512.02623-high-harmonic-generation-from-two-weakly-coupled-molecules-a
- 2024-2412.13329-revealing-the-anisotropic-charge-density-wave-order-of-tise2

## 证据日志

- 2026-10-03｜r50｜仅简报｜[paper:2019-1908.10976-higher-order-topological-insulators-in-a-magnetic-field] Peierls替换（磁场紧束缚）：将均匀磁场以跃迁相位引入2D SSH晶格模型，得到磁通依赖的Hofstadter分形能谱。
- 2026-10-03｜r51｜仅简报｜[paper:2025-2501.06885-the-impact-of-intraband-carrier-dynamics-on-the-optical-prop] 紧束缚/k·p能带模型输入：提供跃迁能量与带间/带内偶极矩阵元沿轨迹的k依赖，是理论落地的材料端输入。
- 2026-10-04｜r57｜仅简报｜[paper:2024-2410.11542-dependence-of-high-harmonic-generation-in-twisted-bilayer-gr] 双层石墨烯紧束缚模型（Slater-Koster层间跃迁）：以层间hopping参数化AA/AB/扭转构型，是各堆垛谐波对称性差异的微观根源。
- 2026-10-04｜r58｜仅简报｜[paper:2024-2407.08420-skin-effect-of-nonlinear-optical-responses-in-antiferromagne] 第一性原理 + Wannier 紧束缚：为 CrI3 等层状反铁磁提供能带与速度/偶极矩阵元，支撑非线性光学系数的从头计算。
- 2026-10-04｜r59｜仅简报｜[paper:2023-2306.09575-quantum-metric-nonlinear-hall-effect-in-a-topological-antife] DFT + Wannier 紧束缚模型计算量子度量偶极子：定量复现实验信号的符号与数量级，将宏观二阶输运回溯到能带量子几何
- 2026-10-09｜r60｜仅简报｜[paper:2026-2609.28293-dynamic-moiré-like-band-modulation-in-dirac-materials-via-mu] moiré连续模型/超晶格紧束缚计算：刻画Dirac锥在迷你布里渊区边界的杂化与平带形成条件，把magic-angle条件映射到光场参数
- 2026-10-10｜r63｜仅简报｜[paper:2024-2412.03657-dirac-points-and-weyl-phase-in-a-honeycomb-altermagnet] 蜂窝晶格紧束缚模型（交错交换场）：解析给出动量依赖的自旋劈裂能带及节点位置随交换参数的演化
- 2026-10-10｜r64｜回原文｜[paper:2024-2405.16125-impact-of-crystal-symmetries-and-weyl-nodes-on-high-harmonic] TaAs多带紧束缚模型：采用含真实W1/W2 Weyl节点排布的紧束缚能带进行HHG数值模拟，为对称性规则提供定量对照。
- 2026-10-10｜r65｜仅简报｜[paper:2025-111.184314-theoretical-investigations-of-high-harmonic-generation-in-th] DFT → Wannier 紧束缚建模：为 WP2 提供真实多带结构与位置/偶极矩阵元，支撑全 Brillouin 区的强场动力学模拟。
- 2026-10-10｜r66｜仅简报｜[paper:2024-2402.14496-first-principle-tight-binding-approach-to-angle-resolved-pho] DFT-Wannier第一性原理紧束缚建模：为ARPES模拟提供含真实轨道特征与相位的初态波函数，使谱强度可从头计算而非唯象拟合。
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

<!-- /methods-settle:v1 -->

<!-- linsai-wikilinks -->
## 关联概念

- [[1807.01616]]
- [[2023-2310_17007-unambiguous-discrimination-of-high-harmonic-generation-mecha]]
- [[2024-2405_16125-impact-of-crystal-symmetries-and-weyl-nodes-on-high-harmonic]]
- [[2025-2506_13493-nonlinear-bulk-photocurrent-probe-of-z2-topological-phase-tr]]
- [[2026-2608_11192-floquet-engineering-of-topological-phases-and-magneto-optica]]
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
- [[2601.12098]]
- [[2602.14875]]
- [[2606.23806]]
- [[2608.11192]]
- [[2608.26099]]
- [[2609.28293]]
- [[2610.15251]]
- [[5-11]]
- [[Berry 曲率]]
- [[Berry曲率]]
- [[Circular dichroism in high-order harmonic generation: Heralding topological phases and transitions in Chern insulators]]
- [[Dynamic moiré-like band modulation in Dirac materials via multi-beam optical interference]]
- [[R-WSe₂/MoSe₂ 异质双层中 1s–2p 层间激子超快跃迁的贝里曲率贡献]]
- [[TDSE]]
- [[TiSe₂高次谐波揭示电荷密度波各向异性序参量]]
- [[Wannier函数]]
- [[Weyl半金属]]
- [[arpes]]
- [[circular-dichroism]]
- [[floquet-engineering]]
- [[交变磁体]]
- [[位移电流]]
- [[层间耦合]]
- [[带内载流子动力学对二维材料光学性质的影响：I. 一般理论]]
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

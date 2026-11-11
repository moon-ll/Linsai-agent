---
title: "arpes"
type: "methods"
created: "2026-09-11T16:41:26Z"
updated: "2026-11-09T05:32:46Z"
tags: ["方法学", "type/method"]
related: ["1T-TaS2 一级 CDW 相变中相干性的热滞坍缩", "1T-TaSe2 中 CDW 金属-绝缘畴的电子结构本质——triclinic 堆叠的关键角色", "2024-2411_18761-relativistic-and-nonrelativistic-spin-splitting-above-and-be", "2025-2510_03759-the-magnon-spectra-of-g-type-altermagnet-bulk-crsb", "2025-2512_24553-from-berry-curvature-to-quantum-metric-a-new-era-of-quantum", "2025-s41467-025-60020-z-kramers-nodal-lines-in-intercalated-tas2-superconductors", "2026-2503_04431-observation-of-non-adiabatic-landau-zener-tunnelin", "2026-2607.19242-time-resolved-arpes-in-pumped-excitonic-systems-floquet-phys", "2026-2610.10140-progress-and-prospect-of-ai-in-arpes-workflow", "2026-2610.17984-direct-view-of-exciton-and-carrier-dynamics-in-twisted-bilay", "2302.00604", "2405.12679", "2408.08997", "2411.18205", "2411.18761", "2503.04431", "2503.16670", "2506.03251", "2506.03261", "2507.14890", "2508.12985", "2510.03759", "2511.01388", "2512.10405", "2512.24553", "2603.16635", "2603.28725", "2609.07923", "2609.28293", "ARPES 与 DFT 研究 Co₁/₄TaSe₂：层状交错磁体与自旋劈裂基准", "Berry", "CoNb4Se8 层状交变磁性化合物的电子结构（ARPES+DFT）", "CrSb", "Dynamic moiré-like band modulation in Dirac materials via multi-beam optical interference", "Floquet能带工程", "Floquet边带", "Observation of Floquet-induced gap in graphene", "PLAN", "Spin-dependent spectral weight in correlated Mott altermagnets", "Ultra-low-power electric-field control of altermagnetism in MnTe heterostructures（MnTe 异质结中的超低功耗电场调控交错磁性）", "Weyl半金属", "交变磁体", "拓扑表面态", "时间分辨ARPES", "时间反演对称性破缺", "相干声子", "自旋分辨ARPES", "自旋劈裂", "量子几何", "量子几何张量", "黑磷中赝自旋选择的Floquet能带工程"]
source_raw: ""
growth_stage: "mature"
confidence: 0.9
updated_at: "2026-11-08T14:06:13Z"
settled_count: 32
aliases: ["ARPES", "angle-resolved photoemission spectroscopy", "角分辨光电子能谱"]
---

<!-- methods-settle:v1 -->

## 原理

ARPES通过同时测量光发射电子的动能与出射角反推能量–动量色散并三维测绘占据态能带，费米面成像可直接观测SrGa2/BaGa2的节线环与费米面拓扑、为Berry相位解释提供独立于输运的谱学判据，可把电荷序能隙作为可谱学读出的有序参量并以动量分辨观测CDW/Mott能隙随温度坍塌与重现、一级相变滞回、金属畴与绝缘畴各自色散及能隙、跨NC-IC相界逐温追踪背折叠带强度/线宽与能带重构，可在解理面上同时分辨自旋劈裂体带与费米能附近的表面态色散并给出CrSb(100)等拓扑表面带的实验签名，也可作为对照手段排除能带结构大幅重构而将磁振子阻尼归因于动态巡居–局域互作；自旋分辨ARPES进一步给出自旋极化，在MnTe中直接测得劈裂能带自旋极化方向与符号并给出交变磁非相对论自旋劈裂的直接证据（CrSb量级约1 eV、近费米面0.93 eV及g波自旋织构，六角易面交变磁体同一单晶读出0.2–0.4 eV劈裂能标），α-MnTe中测得节点面上d波型自旋极化并区分基态织构与光发射矩阵元等探测诱导成分，还可逐分量测量三个自旋极化分量直接重构Γ附近刺猬状自旋纹理并以劈裂带自旋方向同向判定其为磁致而非Rashba起源，在层状g波交变磁体CoNb4Se8中量化占据态g波非相对论自旋劈裂的幅值与动量分布、借动量空间节面区分NRSS与RSS并联用自旋/角度分辨电子反射谱完成占据与非占据态自旋织构测绘、借T_N以上NRSS坍塌而RSS存留区分真磁相变与空间反演破缺，在近补偿铁磁体中量化恢复反演中心前后自旋劈裂坍缩约两个数量级，并可沿M-Γ-M高对称线分辨自旋劈裂能带与费米面拓扑；自旋积分软X射线ARPES已分辨插层TaS2超导体Kramers节点线附近的Ising型自旋极化、并能以体灵敏的三维动量探测追踪d波型自旋劈裂随极角/方位角在整个布里渊区的交替符号变化，圆二色ARPES既在MnTe中确认时间反演破缺能带结构及d波对称性、又以左右旋激发谱强度不对称给出时间反演破缺与轨道手性的谱学指纹并与自旋纹理交叉验证，还从左右圆偏光二色动量映射读出布洛赫态手征、轨道角动量、准QGT实部与虚部并在CoSn和黑磷中实现逐带逐动量测绘；原位ARPES已在MnTe/InP(111)薄膜观测交错磁d波自旋劈裂、直接分辨d带色散在T_N以下的分裂并给出370 meV自旋劈裂的直接光谱证据，μ-ARPES以微米级光斑在NiPS3上完成跨T_N色散测量并空间分辨解理面不同终止区域，微聚焦/位置分辨ARPES可在扭转角不均匀样品上锁定单一约9°扭转畴以保证层分辨超快动力学数据可靠性、还可凭微米级光斑在单一样品上选择性测量不同晶面以直接区分体带与表面态贡献并回避大光斑混叠，TR-ARPES/动量显微镜以能量–动量–时间三重分辨追踪体带谷至拓扑表面态的载流子转移、谷间散射开关、黑磷与石墨烯的瞬态能带、Floquet边带/复制带/杂化能隙及Floquet-moiré型瞬态能带并以中红外载波作亚周期光学时钟，其中亚周期时间分辨ARPES/超快动量显微可在驱动周期内为Floquet边带的强度与色散打时间戳、直接分辨Floquet-Bloch带的建立与失相动力学，并可借助trion谱学特征的理论判据分辨激子与trion双组分，还可在ReSe2中同时分辨激子的动量空间谱特征与带边载流子布居、对两类布居作独立时间追踪以隔离激子解离通道，Cu(111)上的ITR-mPP还逐场强读取Floquet边带、Autler-Townes劈裂及其非绝热Landau-Zener隧穿指纹，四维ARPES则可作为能带重建和ARPESNet压缩的高维输入，ML驱动的数据后处理（去噪、谱函数重构与自动化谱分析）可替代人工逐谱拟合、自能提取Σ(k,ω)反演的各类ML与传统方法精度与失效模式已获系统综述并界定可分辨的ΔΣ(ω)尺度，新证据进一步表明交变磁劈裂的实验指认必须同时受理论可提取性、有限温度可分辨性和同一样品相界标定约束，Co1/4TaSe2的ARPES已直接分辨交错磁自旋劈裂峰并提供独立于计算的实验基准、跨T_N标定了无序相中劈裂信号的可分辨程度，关联诱导的自旋依赖谱权重给出了关联强度对可提取劈裂值的理论上限约束，而原位电调T_N使同一样品可在磁有序与无序两侧扫描能带自旋劈裂并规避换样和变温漂移，tr-ARPES的第一性原理模拟（lesser格林函数/含时谱函数）进一步可从G^<(k,t,t')构造泵浦-探测光电子谱、把相干声子光生与微观载流子–晶格动力学映射为可测谱学指纹，tr-ARPES还以亚百飞秒时间与动量分辨直接成像CDW能隙闭合、化学势移动及Γ-M能带瞬态交叠形成光致半金属态的全过程，并可测量CDW能隙的光致熔化与恢复、把电子序幅度动力学与结构序参量动力学对齐比较。

## 参数表

| 参数 | 数值 | 出处 |
| --- | --- | --- |
| CrSb交换驱动自旋劈裂量级（动量依赖） | 约1 eV | paper:2024-2405.12679; paper:2025-2510.03759 |
| CrSb近费米面自旋劈裂（Ding等ARPES，g波自旋织构） | 0.93 eV | paper:2025-2510.03759 |
| 块体CrSb Néel温度 | ≈705 K | paper:2025-2510.03759 |
| MnTe d带自旋劈裂（T_N以下，原位ARPES直接分辨） | 370 meV | paper:2024-2308.11180 |
| 六角易面交变磁体交变磁自旋劈裂 | 0.2–0.4 eV | paper:2025-2511.01388 |
| μ-ARPES光斑尺寸 | 微米级（μm量级） | paper:2025-2507.14890 |
| 微聚焦ARPES光斑尺寸（晶面选择测量） | 微米级（μm量级） | paper:2025-2501.10649 |
| NiPS3 μ-ARPES实测薄片厚度 | 15层 | paper:2025-2507.14890 |
| NiPS3 Néel温度T_N | ≈155 K | paper:2025-2507.14890 |
| NiPS3 DFT+U最优有效Hubbard参数U_eff | 1.6 eV | paper:2025-2507.14890 |
| Bi2Te3导带温度致重整化量级 | 约15 meV | paper:2025-2506.03251 |
| TR-ARPES泵浦/探测光子能量（Bi2Te3实验） | 泵浦300 meV / 探测6 eV | paper:2025-2506.03251 |

## 适用边界

静态ARPES仍是表面敏感、仅探测占据态的准平衡积分手段，费米面与Berry相位判据属于拓扑间接推定，自旋分辨模式还受计数效率、样品均匀性、化学计量和矩阵元伪影限制，半导体低温测量需导电衬底以抑制光电荷积累，软X射线模式不能同时保持自旋分辨（其体灵敏三维d波劈裂符号追踪属自旋积分读出、体/表面贡献拆分仍需晶面或能量依赖交叉判据），μ-ARPES与微聚焦/位置分辨ARPES虽可剥离终止差异、在扭转角不均匀样品上锁定单一约9°扭转畴、并在单一样品上选择性测量不同晶面以区分体带与表面态贡献，但层分辨超快动力学数据可靠性以先锁定单一畴为前提且不能消除表面敏感性和畴平均问题（晶面选择测量还以样品实际暴露多个可测晶面为前提），CDW畴与一级相变中的能隙读出受空间/能量分辨和热历史影响，NC-IC相界须逐温稳定扫描，CrSb等解理面表面态指认不能替代体拓扑不变量测量，TR-ARPES受泵浦扰动及时间/能量分辨折衷约束且强场下Floquet缀饰图像会在出现dressed带间主导中央峰后失效，亚周期时间戳分辨Floquet成带/失相动力学亦属强场TR-ARPES范畴、同样受缀饰图像失效条件与亚周期时间标定约束，ReSe2中激子解离通道的隔离亦以激子动量空间谱特征与带边载流子布居可在同一测量中被同时分辨并独立追踪为前提、并同受TR-ARPES泵浦扰动与时间/能量分辨折衷约束，QGT提取又依赖布洛赫波函数导数、矩阵元和相位并且准QGT严格比例关系主要限于两带或近孤立能带，SARPES的探测诱导极化须以一步光发射计算分离、刺猬状自旋纹理的磁致/Rashba判定须以三个自旋极化分量的完整重构为前提而非单分量读出、近补偿铁磁体的局域起源结论属于对比性证据而非直接机制测量，交变磁劈裂的解读还受关联强度对可提取劈裂值所设理论上限约束，RuO2类候选中未经上限与拟合可靠性检验的劈裂值不能直接视为本征基态劈裂，MnTe原位ARPES的370 meV劈裂读出依赖薄膜外延质量与T_N以下有序相成立、其数值迁移到其他样品体系须重新标定，Co1/4TaSe2在T_N以上的残余信号须依据实测可分辨程度判别而不能自动归因于磁序，原位电调T_N虽可在同一样品跨越有序/无序相并规避换样及变温漂移但相界比较仍须以该次实验标定的T_N和信号可分辨性为界，机器学习重建与压缩依赖能带色散的低秩先验，自能提取Σ(k,ω)反演的可分辨ΔΣ(ω)尺度与失效模式随方法而异、须按综述界定的精度判据选用，ML去噪与谱函数重构等后处理不能替代物理模型校验，trion与激子双组分分辨目前以理论谱形判据为据而非独立直接指认，而ARPES作为对照也只能排除静态占据态电子结构变化而不能直接测量磁振子阻尼等动态互作；相干声子等载流子–晶格耦合动力学的tr-ARPES谱指纹目前以lesser格林函数第一性原理模拟的正向映射为据而非独立直接反演，其指认依赖模拟谱形与实验对比并同受泵浦扰动与时间/能量分辨折衷约束，光致CDW能隙闭合/熔化与恢复及Γ-M瞬态交叠成像亦属泵浦扰动下的非平衡瞬态探测、所成像的半金属态为光致瞬态而非平衡基态，电子序幅度动力学与结构序参量动力学的对齐比较以CDW能隙作为电子序幅度的可靠谱学读出及两种序参量可在同一样品上对齐测得为前提。

## 代表作

- papers:2025-2510.03759-the-magnon-spectra-of-g-type-altermagnet-bulk-crsb
- paper:2025-s41467-025-60020-z-kramers-nodal-lines-in-intercalated-tas2-superconductors
- paper:2024-2405.12679-observation-of-spin-splitting-in-room-temperature-metallic-a
- paper:2024-2308.11180-broken-kramers-degeneracy-in-altermagnetic-mnte
- paper:2024-2402.01613-altermagnetic-lifting-of-kramers-spin-degeneracy
- paper:2025-2501.10649-spin-degenerate-bulk-bands-and-topological-surface-states-as
- paper:2025-2507.12603-signature-of-topological-surface-bands-in-altermagnetic-weyl
- paper:2025-2507.14890-probing-the-band-structure-of-the-strongly-correlated-antife

## 证据日志

- 2026-10-11｜r69｜仅简报｜[paper:2026-2603.11405-electronic-coherence-evolution-at-the-nearly-commensurate-in] 变温ARPES（角分辨光电子能谱）：在350 K相变两侧逐温测量，给出动量分辨能带重构随相变的连续演化轨迹。
- 2026-10-11｜r69｜仅简报｜[paper:2025-2511.01388-low-field-magnetization-processes-of-hexagonal-easy-plane-al] ARPES能带测量：在相同单晶上直接观测0.2-0.4 eV交变磁性自旋劈裂，为光学探测提供能级劈裂能标。
- 2026-10-11｜r70｜回原文｜[paper:2025-2512.24553-from-berry-curvature-to-quantum-metric-a-new-era-of-quantum] 圆二色角分辨光电子能谱（CD-ARPES）：通过左右圆偏光矩阵元差的动量映射读出布洛赫态手征/轨道角动量织构，充当贝里曲率的局域探针。
- 2026-10-11｜r70｜仅简报｜[paper:2025-2512.00747-evidence-for-itinerant-electron-local-moment-interaction-in] 角分辨光电子能谱（ARPES）：对照排除能带结构大幅重构，将磁振子阻尼的成因锁定为动态巡游-局域互作用而非静态电子结构变化。
- 2026-10-11｜r71｜仅简报｜[paper:2025-2510.05304-fermi-surface-and-berry-phase-analysis-for-dirac-nodal-line] ARPES费米面成像：直接观测SrGa2/BaGa2的节线环与费米面拓扑，为Berry相位解释提供独立于输运的判据。
- 2026-10-11｜r72｜仅简报｜[paper:2025-2407.12603-signature-of-topological-surface-bands-in-altermagnetic-weyl] ARPES（角分辨光电子能谱）：在CrSb(100)解理面上直接分辨自旋劈裂体带与费米能附近的表面态色散，给出拓扑表面带的实验签名。
- 2026-10-23｜r86｜仅简报｜[paper:2026-2607.19242-time-resolved-arpes-in-pumped-excitonic-systems-floquet-phys] TR-ARPES（时间分辨角分辨光电子能谱）理论模拟：在能量-动量-时间三域中给出激子场诱导 Floquet 边带与能带共振边带的可观测指纹。
- 2026-10-23｜r87｜回原文｜[paper:2026-2503.04431-observation-of-non-adiabatic-landau-zener-tunnelin] 时间/角度分辨光电子能谱（tr-ARPES，据该组技术路线推断）：以动量分辨方式读出各 Floquet 边带布居随延迟的变化，作为非绝热隧穿的直接实验指纹。
- 2026-10-24｜r89｜仅简报｜[paper:2025-2503.16670-electronic-structure-of-a-layered-altermagnetic-compound-con] ARPES（角分辨光电子能谱）：直接分辨M-Γ-M高对称线上的自旋劈裂能带与费米面拓扑，给出交替磁性在能带层面的实验判据。
- 2026-10-24｜r89｜回原文｜[paper:2024-2411.18761-relativistic-and-nonrelativistic-spin-splitting-above-and-be] 自旋分辨角分辨光电子能谱（SARPES）：给出费米能以下占据态的自旋分辨能带与自旋织构，直接量化g波NRSS的幅值与动量分布。
- 2026-10-24｜r90｜仅简报｜[paper:2026-2609.12931-spin-splitting-without-symmetry-a-nearly-compensated-ferrima] ARPES/自旋分辨能带测量：直接量化恢复反演中心前后自旋劈裂坍缩约两个数量级，为局域起源图像提供关键实验判据。
- 2026-10-24｜r90｜仅简报｜[paper:2026-2610.23375-termination-dependent-surface-fermiology-in-the-intercalated] 微区ARPES（micro-ARPES，微米级光斑）：实现对解理面上不同终止区域的空间分辨谱学，把表面终止差异从空间平均谱中剥离出来。
- 2026-10-24｜r93｜仅简报｜[paper:2025-2506.03261-spin-dependent-spectral-weight-in-correlated-mott-altermagne] ARPES 劈裂拟合的可信度判据：给出关联强度对可提取劈裂值的理论上限约束，为解读 RuO2 类等候选交错磁体的 ARPES 数据提供审慎原则。
- 2026-10-24｜r93｜仅简报｜[paper:2025-2508.12985-arpes-and-dft-study-of-co14tase2-as-a-layered-altermagnet] 角分辨光电子能谱（ARPES）：直接分辨 Co1/4TaSe2 能带中的交错磁自旋劈裂峰，为自旋劈裂特征提供独立于计算的实验基准。
- 2026-10-24｜r93｜仅简报｜[paper:2025-2508.12985-arpes-and-dft-study-of-co14tase2-as-a-layered-altermagnet] 变温 ARPES（跨奈尔温度测量）：标定相变温度以上交错磁自旋劈裂的可分辨程度，为非有序相中交错磁信号的判别提供量化依据。
- 2026-10-24｜r93｜仅简报｜[paper:2025-2512.10405-ultra-low-power-electric-field-control-of-altermagnetism-in] 温度依赖 ARPES 自旋劈裂测量（下游使能技术）：可原位电调 T_N 意味着在同一样品上即可在磁有序/无序两侧扫描能带自旋劈裂，规避换样与变温漂移。
- 2026-10-24｜r94｜仅简报｜[paper:2025-2502.06416-hedgehog-like-spin-texture-and-time-reversal-symmetry-breaki] 自旋分辨 ARPES（SARPES）：逐分量测量三个自旋极化分量，直接重构 Γ 附近刺猬状自旋纹理并确认劈裂带自旋方向同向（磁致而非 Rashba）。
- 2026-10-24｜r94｜仅简报｜[paper:2025-2502.06416-hedgehog-like-spin-texture-and-time-reversal-symmetry-breaki] 圆二色 ARPES（CD-ARPES）：左右旋激发的谱强度不对称性给出时间反演对称性破缺与轨道手性的谱学指纹，与自旋纹理交叉验证。
- 2026-10-24｜r94｜仅简报｜[paper:2025-2511.11448-trion-signatures-in-arpes-of-2d-semiconductors] 时间分辨 ARPES / 动量显微镜：本文为该技术首次提供 trion 谱学特征的理论判据，使 tr-ARPES 可分辨激子与 trion 双组分。
- 2026-10-25｜r96｜仅简报｜[paper:2024-2308.11180-broken-kramers-degeneracy-in-altermagnetic-mnte] 原位角分辨光电子能谱（in-situ ARPES）：直接分辨d带色散在TN以下分裂，给出370 meV自旋劈裂的直接光谱证据。
- 2026-10-30｜r102｜仅简报｜[paper:2026-2610.10140-progress-and-prospect-of-ai-in-arpes-workflow] ARPES 自能提取（Σ(k,ω) 反演）：综述各类 ML 与传统方法在自能提取上的精度与失效模式，界定可分辨的 ΔΣ(ω) 尺度。
- 2026-10-30｜r102｜仅简报｜[paper:2026-2610.10140-progress-and-prospect-of-ai-in-arpes-workflow] ML 驱动的 ARPES 数据后处理：去噪、谱函数重构与自动化谱分析，替代人工逐谱拟合。
- 2026-10-30｜r102｜仅简报｜[paper:2026-2610.17984-direct-view-of-exciton-and-carrier-dynamics-in-twisted-bilay] 微聚焦/位置分辨 ARPES：在扭转角不均匀的样品上锁定单一 ~9° 扭转畴，保证层分辨超快动力学数据的可靠性。
- 2026-11-01｜r112｜仅简报｜[paper:2024-2501.03798-build-up-and-dephasing-of-floquet-bloch-bands-on-subcycle-ti] 亚周期时间分辨 ARPES / 超快动量显微：在驱动周期内为 Floquet 边带的强度与色散打时间戳，是分辨成带与失相动力学的核心技术。
- 2026-11-01｜r113｜仅简报｜[paper:2025-2501.10649-spin-degenerate-bulk-bands-and-topological-surface-states-as] 微聚焦ARPES（micro-focused ARPES）：以微米级光斑在单一样品上选择性测量不同晶面，直接区分体带与表面态贡献、回避大光斑混叠。
- 2026-11-01｜r113｜仅简报｜[paper:2024-2402.01613-altermagnetic-lifting-of-kramers-spin-degeneracy] 软X射线ARPES（SX-ARPES）：提供体灵敏的三维动量探测，追踪d波型自旋劈裂随极角/方位角在整个布里渊区的交替符号变化。
- 2026-11-06｜r116｜仅简报｜[paper:2026-2604.11906-isolating-exciton-dissociation-pathways-in-rese2] 时间-角度分辨光电子谱（TR-ARPES）：同时分辨激子的动量空间谱特征与带边载流子布居，实现两类布居的独立时间追踪。
- 2026-11-07｜r119｜仅简报｜[paper:2026-2607.12783-photogeneration-and-signatures-of-coherent-phonons-in-time-r] tr-ARPES第一性原理模拟（lesser格林函数/含时谱函数）：从G^<(k,t,t')构造泵浦-探测光电子谱，把微观载流子-晶格动力学映射为可测谱学指纹。
- 2026-11-08｜r127｜仅简报｜[paper:2024-2408.08997-ultrafast-creation-of-a-light-induced-semimetallic-state-in] 时间分辨角分辨光电子能谱（tr-ARPES）：以亚百飞秒时间与动量分辨直接成像CDW能隙闭合、化学势移动及Γ-M能带瞬态交叠的全过程。
- 2026-11-08｜r127｜仅简报｜[paper:2025-2509.16493-dynamics-of-a-jointly-commensurate-moiré-charge-density-wave] 时间分辨ARPES (tr-ARPES)：直接测量CDW能隙的光致熔化与恢复，将电子序幅度动力学与结构序参量动力学对齐比较。

<!-- /methods-settle:v1 -->

<!-- linsai-wikilinks -->
## 关联概念

- [[1T-TaS2 一级 CDW 相变中相干性的热滞坍缩]]
- [[1T-TaSe2 中 CDW 金属-绝缘畴的电子结构本质——triclinic 堆叠的关键角色]]
- [[2024-2411_18761-relativistic-and-nonrelativistic-spin-splitting-above-and-be]]
- [[2025-2510_03759-the-magnon-spectra-of-g-type-altermagnet-bulk-crsb]]
- [[2025-2512_24553-from-berry-curvature-to-quantum-metric-a-new-era-of-quantum]]
- [[2025-s41467-025-60020-z-kramers-nodal-lines-in-intercalated-tas2-superconductors]]
- [[2026-2503_04431-observation-of-non-adiabatic-landau-zener-tunnelin]]
- [[2026-2607.19242-time-resolved-arpes-in-pumped-excitonic-systems-floquet-phys]]
- [[2026-2610.10140-progress-and-prospect-of-ai-in-arpes-workflow]]
- [[2026-2610.17984-direct-view-of-exciton-and-carrier-dynamics-in-twisted-bilay]]
- [[2302.00604]]
- [[2405.12679]]
- [[2408.08997]]
- [[2411.18205]]
- [[2411.18761]]
- [[2503.04431]]
- [[2503.16670]]
- [[2506.03251]]
- [[2506.03261]]
- [[2507.14890]]
- [[2508.12985]]
- [[2510.03759]]
- [[2511.01388]]
- [[2512.10405]]
- [[2512.24553]]
- [[2603.16635]]
- [[2603.28725]]
- [[2609.07923]]
- [[2609.28293]]
- [[ARPES 与 DFT 研究 Co₁/₄TaSe₂：层状交错磁体与自旋劈裂基准]]
- [[Berry]]
- [[CoNb4Se8 层状交变磁性化合物的电子结构（ARPES+DFT）]]
- [[CrSb]]
- [[Dynamic moiré-like band modulation in Dirac materials via multi-beam optical interference]]
- [[Floquet能带工程]]
- [[Floquet边带]]
- [[Observation of Floquet-induced gap in graphene]]
- [[PLAN]]
- [[Spin-dependent spectral weight in correlated Mott altermagnets]]
- [[Ultra-low-power electric-field control of altermagnetism in MnTe heterostructures（MnTe 异质结中的超低功耗电场调控交错磁性）]]
- [[Weyl半金属]]
- [[交变磁体]]
- [[拓扑表面态]]
- [[时间分辨ARPES]]
- [[时间反演对称性破缺]]
- [[相干声子]]
- [[自旋分辨ARPES]]
- [[自旋劈裂]]
- [[量子几何]]
- [[量子几何张量]]
- [[黑磷中赝自旋选择的Floquet能带工程]]
<!-- /linsai-wikilinks -->

---
title: "arpes"
type: "methods"
created: "2026-09-11T16:41:26Z"
updated: "2026-09-27T10:24:19Z"
tags: ["方法学", "type/method"]
related: ["2025-2510_03759-the-magnon-spectra-of-g-type-altermagnet-bulk-crsb", "2025-s41467-025-60020-z-kramers-nodal-lines-in-intercalated-tas2-superconductors", "2405.12679", "2506.03251", "2507.14890", "2510.03759", "2603.16635"]
source_raw: ""
growth_stage: "mature"
confidence: 0.9
updated_at: "2026-09-27T10:24:19Z"
settled_count: 8
aliases: ["ARPES", "angle-resolved photoemission spectroscopy", "角分辨光电子能谱"]
---

<!-- methods-settle:v1 -->

## 原理

角分辨光电子能谱（ARPES）通过同时测量光发射电子的动能与出射角反推能量–动量色散并可三维测绘占据态能带，自旋分辨（SARPES）进一步给出自旋极化（CrSb中观测到量级约1 eV的动量依赖交换驱动自旋劈裂，Ding等测得近费米面0.93 eV及g波自旋织构；α-MnTe中SARPES直接测得非相对论节点面上相对论性d波型自旋极化，同时揭示所测自旋织构随光子能量与探测几何的变化部分源自光发射过程而非基态——涉及矩阵元效应、光与磁畴Néel矢量的耦合及线偏振光下反常的光发射选择定则，须结合从头能带与一步光发射计算区分基态自旋织构与探测诱导极化）；新证据在MBE外延MnTe/InP(111)薄膜上以原位ARPES直接观测到与交错磁d波自旋劈裂第一性计算相符的能带结构（薄膜本征金属化、费米能级位于价带内），为贝里曲率起源的反常霍尔提供谱学佐证，并联合中子衍射与极化中子反射证认出弱铁磁矩源于本征Mn富集且强烈影响电子响应，展示了原位ARPES＋磁结构表征联用解析计量–磁序–能带关系的能力；自旋积分软X射线ARPES已在外延薄膜上验证能带计算并分辨插层TaS2超导体Kramers节点线附近的Ising型自旋极化（证实l_z为好量子数），微聚焦μ-ARPES以微米级光斑在小尺寸强关联样品（NiPS3）上完成跨T_N的温变动量分辨色散测量并经DFT+U对照确定元素/轨道归属，TR-ARPES以能量–动量–时间三重分辨追踪泵浦后体带谷→拓扑表面态的载流子转移与谷间散射通道的温度开关行为；现代偏振–自旋分辨ARPES（含圆二色CD-ARPES）可把测量对象从能带色散进一步扩展到布洛赫态的量子几何张量（QGT，虚部为贝里曲率、实部为量子度量）：在kagome金属CoSn中借准QGT框架重构完整QGT，在黑磷中以偏振依赖ARPES赝自旋层析直接测得量子度量的全部矩阵元，实现QGT实部的动量空间成像，使量子几何从理论导出量变为可逐带、逐动量测绘的实验对象。

## 参数表

| 参数 | 数值 | 出处 |
| --- | --- | --- |
| CrSb交换驱动自旋劈裂量级（动量依赖） | 约1 eV | paper:2024-2405.12679; paper:2025-2510.03759 |
| CrSb近费米面自旋劈裂（Ding等ARPES，g波自旋织构） | 0.93 eV | paper:2025-2510.03759 |
| 块体CrSb Néel温度（室温磁序稳定、支撑室温ARPES测量） | ≈705 K | paper:2025-2510.03759 |
| μ-ARPES光斑尺寸 | 微米级（μm量级） | paper:2025-2507.14890 |
| NiPS3 μ-ARPES实测薄片厚度 | 15层 | paper:2025-2507.14890 |
| NiPS3 Néel温度 T_N（温变测量跨越的相变点） | ≈155 K | paper:2025-2507.14890 |
| NiPS3 DFT+U最优有效Hubbard参数 U_eff | 1.6 eV | paper:2025-2507.14890 |
| Bi2Te3导带温度致重整化量级 | 约15 meV | paper:2025-2506.03251 |
| TR-ARPES泵浦/探测光子能量（Bi2Te3实验） | 泵浦300 meV / 探测6 eV | paper:2025-2506.03251 |
| α-MnTe（NiAs型nickeline相）间接带隙 Eg（据2026-2603.16635） | ≈1.27–1.46 eV | paper:2026-2603.16635 |
| MnTe（NiAs结构）直接带隙（据2406.04474引文[23]，与上一条间接带隙表述并存待核） | ≈1–1.5 eV | paper:2024-2406.04474 |
| α-MnTe（NiAs结构）Néel温度（两Mn子格反平行排列） | ≈307–310 K | paper:2026-2603.16635; paper:2024-2406.04474 |

## 适用边界

静态ARPES本质仍是表面敏感、仅探测占据态的（准）平衡积分探测手段，对样品表面质量要求高、自旋分辨模式计数效率低且数据采集成本大，半导体低温测量还需将薄层剥离至导电衬底（Au/Ti/SiO2/Si）以抑制光电荷积累；自旋积分软X射线模式以放弃自旋分辨为代价且不解除占据态与表面敏感限制，μ-ARPES的微米级光斑仅规避畴与样品间差异，TR-ARPES整体仍受表面敏感、泵浦扰动及时间/能量分辨折衷约束；量子几何（QGT/量子度量）提取对布洛赫波函数动量导数、矩阵元与相位高度敏感，准QGT途径仅在两带体系中与真实QGT严格成正比、赝自旋层析途径要求简单低能带结构材料；SARPES测得的自旋极化并非基态自旋织构的直接读出——矩阵元效应、光与Néel矢量耦合及线偏振光下的反常选择定则可引入随光子能量与探测几何变化的光发射诱导极化，须以从头能带与一步光发射计算为对照方能分离基态自旋结构与探测伪影（交变磁样品还须考虑磁畴Néel矢量取向的影响）；新证据进一步提示在（MBE）薄膜上以ARPES判定交错磁自旋劈裂时化学计量是隐藏变量——本征Mn富集即可引入弱铁磁矩并强烈调制反常霍尔等电子响应，且薄膜可偏离块体性质（本征金属化、费米能级进入价带），原位能带与第一性计算的相符须与中子衍射/极化中子反射等磁结构及计量表征联立方能把谱学劈裂可靠归因于交错磁基态。

## 代表作

- papers:2025-2510.03759-the-magnon-spectra-of-g-type-altermagnet-bulk-crsb
- paper:2025-s41467-025-60020-z-kramers-nodal-lines-in-intercalated-tas2-superconductors
- paper:2024-2405.12679-observation-of-spin-splitting-in-room-temperature-metallic-a
- paper:2025-2507.14890-probing-the-band-structure-of-the-strongly-correlated-antife
- paper:2025-2506.03251-control-of-intervalley-scattering-in-bi2te3-via-temperature
- paper:2025-2512.24553-from-berry-curvature-to-quantum-metric-a-new-era-of-quantum
- paper:2026-2603.16635-discerning-ground-state-and-photoemission-induced-spin-textu
- paper:2024-2406.04474-stoichiometry-induced-ferromagnetism-in-altermagnetic-candid

## 证据日志

- 2026-09-11｜r4｜仅简报｜[paper:2025-2510.03759-the-magnon-spectra-of-g-type-altermagnet-bulk-crsb] ARPES自旋分辨能带学：作为实验对照锚点，确认g波交变磁劈裂的存在与量级，可用作超快瞬态测量的平衡态基准。
- 2026-09-13｜r14｜仅简报｜[paper:2025-s41467-025-60020-z-kramers-nodal-lines-in-intercalated-tas2-superconductors] 自旋分辨角分辨光电子能谱 (Spin-resolved ARPES)：直接分辨节点线附近的 Ising 型自旋极化方向，证实 l_z 为好量子数
- 2026-09-18｜r20｜仅简报｜[paper:2024-2405.12679-observation-of-spin-splitting-in-room-temperature-metallic-a] ARPES（角分辨光电子能谱）：直接测绘CrSb三维能带，观测到动量依赖的、量级约eV的交换驱动自旋劈裂。
- 2026-09-18｜r20｜仅简报｜[paper:2025-2507.14890-probing-the-band-structure-of-the-strongly-correlated-antife] μ-ARPES（微聚焦角分辨光电子能谱）：微米级光斑使温变能带测量可在同一小尺寸 NiPS3 薄片/单晶上完成，直接给出跨 T_N 的能带演化而不受畴与样品差异干扰。
- 2026-09-25｜r33｜回原文｜[paper:2025-2507.14890-probing-the-band-structure-of-the-strongly-correlated-antife] μ-ARPES（微区角分辨光电子能谱）：在微米尺度/薄层 NiPS3 样品上获取动量分辨的占据态色散，使小尺寸强关联样品的高质量变温能带测量成为可能。
- 2026-09-25｜r33｜回原文｜[paper:2025-2507.14890-probing-the-band-structure-of-the-strongly-correlated-antife] 变温 ARPES：逐点比较 T_N 上下谱函数，直接捕捉磁相变伴随的带移与能带重构，给出序参量-电子结构耦合的实验指纹。
- 2026-09-25｜r33｜回原文｜[paper:2025-2506.03251-control-of-intervalley-scattering-in-bi2te3-via-temperature] TR-ARPES（时间分辨角分辨光电子能谱）：以能量-动量-时间三重分辨直接追踪泵浦后体带谷→拓扑表面态的载流子转移与布居衰减，是分辨谷间散射通道开关行为的核心手段。
- 2026-09-26｜r35｜回原文｜[paper:2025-2510.03759-the-magnon-spectra-of-g-type-altermagnet-bulk-crsb] ARPES自旋劈裂对比验证：计算与实验1 eV自旋劈裂一致，为交变磁交换模型提供了独立实验校准点。
- 2026-09-26｜r37｜回原文｜[paper:2025-2512.24553-from-berry-curvature-to-quantum-metric-a-new-era-of-quantum] 圆二色ARPES (CD-ARPES)：在CoSn中从左右圆偏振光电子谱的二色动量映射中直接提取初态量子度量张量，实现QGT实部的动量空间成像。
- 2026-09-26｜r38｜回原文｜[paper:2026-2603.16635-discerning-ground-state-and-photoemission-induced-spin-textu] 自旋分辨角分辨光电子能谱（SARPES）：直接测量α-MnTe能带自旋极化，并揭示其随光子能量/探测几何变化的部分源于探测过程而非基态。
- 2026-09-27｜r44｜回原文｜[paper:2024-2406.04474-stoichiometry-induced-ferromagnetism-in-altermagnetic-candid] ARPES（角分辨光电子能谱）：直接观测 MnTe 的交错磁 d 波自旋劈裂能带，为贝里曲率起源的反常霍尔提供谱学佐证。

<!-- /methods-settle:v1 -->

<!-- linsai-wikilinks -->
## 关联概念

- [[2025-2510_03759-the-magnon-spectra-of-g-type-altermagnet-bulk-crsb]]
- [[2025-s41467-025-60020-z-kramers-nodal-lines-in-intercalated-tas2-superconductors]]
- [[2405.12679]]
- [[2506.03251]]
- [[2507.14890]]
- [[2510.03759]]
- [[2603.16635]]
<!-- /linsai-wikilinks -->

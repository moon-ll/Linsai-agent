---
title: "arpes"
type: "methods"
created: "2026-09-11T16:41:26Z"
updated: "2026-10-23T20:04:15Z"
tags: ["方法学", "type/method"]
related: ["1T-TaS2 一级 CDW 相变中相干性的热滞坍缩", "1T-TaSe2 中 CDW 金属-绝缘畴的电子结构本质——triclinic 堆叠的关键角色", "2025-2510_03759-the-magnon-spectra-of-g-type-altermagnet-bulk-crsb", "2025-2512_24553-from-berry-curvature-to-quantum-metric-a-new-era-of-quantum", "2025-s41467-025-60020-z-kramers-nodal-lines-in-intercalated-tas2-superconductors", "2405.12679", "2411.18205", "2506.03251", "2507.14890", "2510.03759", "2511.01388", "2512.24553", "2603.16635", "2603.28725", "2609.07923", "2609.28293", "Dynamic moiré-like band modulation in Dirac materials via multi-beam optical interference", "Floquet边带", "Observation of Floquet-induced gap in graphene", "交变磁体"]
source_raw: ""
growth_stage: "mature"
confidence: 0.9
updated_at: "2026-10-23T20:04:15Z"
settled_count: 21
aliases: ["ARPES", "angle-resolved photoemission spectroscopy", "角分辨光电子能谱"]
---

<!-- methods-settle:v1 -->

## 原理

角分辨光电子能谱（ARPES）通过同时测量光发射电子的动能与出射角反推能量–动量色散并可三维测绘占据态能带，费米面成像可直接观测节线体系（SrGa2/BaGa2）的节线环与费米面拓扑、为Berry相位解释提供独立于输运的谱学判据，可把电荷序能隙作为可谱学读出的有序参量（动量分辨观测CDW/Mott能隙随温度坍塌与重现、一级相变呈滞回、直接分辨金属畴与绝缘畴各自色散与能隙、跨NC-IC相界逐温追踪背折叠带强度/线宽与能带重构），可在解理面上同时分辨自旋劈裂体带与费米能附近的表面态色散、给出拓扑表面带的实验签名（如交变磁Weyl半金属CrSb(100)解理面），也可作为对照手段排除能带结构大幅重构、把磁振子阻尼等动态现象的成因锁定为动态巡居–局域互作用而非静态电子结构变化；自旋分辨（SARPES）进一步给出自旋极化——在MnTe中直接测得劈裂能带自旋极化方向与符号、给出非相对论（交变磁）自旋劈裂最直接证据（CrSb量级约1 eV、近费米面0.93 eV及g波自旋织构，六角易面交变磁体同一单晶读出0.2–0.4 eV劈裂能标），α-MnTe中SARPES测得节点面上d波型自旋极化并揭示部分自旋织构源自光发射矩阵元等探测过程而非基态，自旋积分软X射线ARPES已分辨插层TaS2超导体Kramers节点线附近Ising型自旋极化（l_z为好量子数）；圆二色ARPES（CD-ARPES）既可在MnTe中经左右圆偏振光电子产额二色差异确认时间反演破缺能带结构及其d波对称性，又可通过左右圆偏光矩阵元差的动量映射读出布洛赫态手征/轨道角动量织构、充当贝里曲率的局域探针，进而把测量对象从能带色散扩展到布洛赫态量子几何张量（虚部贝里曲率、实部量子度量；准QGT实部/虚部对应实验可及的带Drude权重与布洛赫电子轨道角动量，已在kagome金属CoSn与黑磷中实现逐带、逐动量测绘）；原位ARPES已在MBE外延MnTe/InP(111)薄膜直接观测交错磁d波自旋劈裂能带并联合中子衍射/极化中子反射证认Mn富集弱铁磁矩，μ-ARPES以微米级光斑在小尺寸强关联样品（NiPS3）完成跨T_N温变动量分辨色散测量，TR-ARPES以能量–动量–时间三重分辨追踪体带谷→拓扑表面态载流子转移与谷间散射温度开关、拍摄黑磷与石墨烯瞬态能带及Floquet边带/复制带/杂化能隙（含动量各向异性）与Floquet-moiré型瞬态能带，亚周期模式以中红外场载波为光学时钟直接拍摄瞬态Floquet–Bloch能带建立与坍塌，理论模拟进一步表明该三域测量可在泵浦激子体系中读出激子场诱导Floquet边带与能带共振边带的可观测指纹；强场动量分辨时间分辨光发射谱（Cu(111)上干涉时间分辨多光子光发射ITR-mPP，20 fs双脉冲、50 as延迟精度、光子能量1.54 eV对准IP1-SS三光子共振）逐场强读取Floquet边带与Autler-Townes劈裂及其布居动力学，并在高场区发现谱结构偏离Floquet缀饰图像、给出缀饰态间非绝热Landau-Zener隧穿的直接实验指纹；四维ARPES提供动量–能量分辨占据态谱信息作为能带重建高维输入，可与能带低秩先验的免训练集两阶段深度学习重建及卷积自编码器（ARPESNet）压缩结合。

## 参数表

| 参数 | 数值 | 出处 |
| --- | --- | --- |
| CrSb交换驱动自旋劈裂量级（动量依赖） | 约1 eV | paper:2024-2405.12679; paper:2025-2510.03759 |
| CrSb近费米面自旋劈裂（Ding等ARPES，g波自旋织构） | 0.93 eV | paper:2025-2510.03759 |
| 块体CrSb Néel温度（室温磁序稳定、支撑室温ARPES测量） | ≈705 K | paper:2025-2510.03759 |
| 六角易面交变磁体交变磁自旋劈裂（同一单晶ARPES实测，为光学探测提供的能级劈裂能标） | 0.2–0.4 eV | paper:2025-2511.01388 |
| μ-ARPES光斑尺寸 | 微米级（μm量级） | paper:2025-2507.14890 |
| NiPS3 μ-ARPES实测薄片厚度 | 15层 | paper:2025-2507.14890 |
| NiPS3 Néel温度 T_N（温变测量跨越的相变点） | ≈155 K | paper:2025-2507.14890 |
| NiPS3 DFT+U最优有效Hubbard参数 U_eff | 1.6 eV | paper:2025-2507.14890 |
| Bi2Te3导带温度致重整化量级 | 约15 meV | paper:2025-2506.03251 |
| TR-ARPES泵浦/探测光子能量（Bi2Te3实验） | 泵浦300 meV / 探测6 eV | paper:2025-2506.03251 |
| NC-IC相变温度（变温ARPES逐温扫描跨越的相变点） | 350 K | paper:2026-2603.11405 |
| α-MnTe（NiAs型nickeline相）间接带隙 Eg | ≈1.27–1.46 eV | paper:2026-2603.16635 |

## 适用边界

静态ARPES本质仍是表面敏感、仅探测占据态的（准）平衡积分探测手段，费米面成像给出的Berry相位判据系由占据态费米面与节线环拓扑间接推定而非对相位本身的直接测量，对样品表面质量要求高、自旋分辨模式计数效率低且数据采集成本大，半导体低温测量还需剥离至导电衬底（Au/Ti/SiO2/Si）抑制光电荷积累，软X射线模式以放弃自旋分辨为代价且不解除占据态与表面敏感限制，μ-ARPES微米级光斑仅规避畴与样品间差异，金属/绝缘畴共存的CDW体系须有足够空间/能量分辨避免畴平均且一级相变处能隙'有序参量'读出受热滞影响依赖热历史与升降温路径，跨NC-IC相界（350 K）变温测量须逐温稳定扫描，解理面表面态/拓扑表面带指认在表面敏感框架内须区分真实表面态与体态投影或散射特征并依赖解理面质量——CrSb(100)拓扑表面带签名为解理面电子结构的实验判据而非体拓扑不变量的直接测量；TR-ARPES（含亚周期模式）整体受表面敏感、泵浦扰动及时间/能量分辨折衷约束，瞬态能带、Floquet边带/复制带、动态能隙与Floquet-moiré能带均系强场泵浦诱导非平衡态（亚周期模式时间基准绑定中红外驱动场载波），黑磷赝自旋选择性与石墨烯Floquet能隙各向异性证认依赖低能带结构与能带指认先验，泵浦激子体系的激子场诱导Floquet边带与能带共振边带指纹目前系理论模拟预言而非实验实证，其边带指认须区分激子场诱导与光场（驱动场）诱导机制并依赖激子序参量建模；Floquet缀饰图像本身存在强场失效边界——当场强超过中等值（Cu(111) ITR-4PP在~2.2 V/nm仍见Autler-Townes二重劈裂、继续增大后偏离）谱结构出现dressed带间主导中央峰，须以缀饰态间非绝热Landau-Zener隧穿而非Floquet缀饰描述，故Floquet边带/AT劈裂指认仅在扰动至中等场强区有效且以表面态多光子共振平台（SS/IP1）为载体，该证据简报对此实验的'tr-ARPES'定性系据研究组技术路线推断、原文方法为干涉时间分辨多光子光发射（ITR-mPP）而非常规探测光子TR-ARPES构型；量子几何（QGT/量子度量）提取对布洛赫波函数动量导数、矩阵元与相位高度敏感——准QGT仅在两带体系中与真实QGT严格成正比（多带情形为能带近孤立时的近似）、赝自旋层析要求简单低能带结构材料，CD-ARPES二色信号经由光发射矩阵元承载，其'偏振/自旋依赖作为层析手柄而非干扰矩阵元'的解读须以矩阵元建模区分初态性质与探测过程，手征/轨道角动量织构与贝里曲率局域读出同样继承此约束；SARPES测得自旋极化并非基态自旋织构直接读出——矩阵元效应、光与磁畴Néel矢量耦合及线偏振光反常选择定则可引入随光子能量与探测几何变化的探测诱导极化，须以从头能带与一步光发射计算为对照分离基态与探测伪影，同一单晶0.2–0.4 eV交变磁劈裂能标作为光学探测参考时仅刻画占据态能级分裂而非基态动力学；薄膜判定交错磁自旋劈裂时化学计量是隐藏变量（本征Mn富集即可引入弱铁磁矩），须与中子衍射/极化中子反射等联立方能可靠归因；机器学习重建与压缩以能带色散在动量–能量空间确具低秩结构为先验，先验不成立或压缩过度会丢失带结构判别信息且结果继承占据态与表面敏感局限；ARPES作为对照排除手段时仅约束静态占据态电子结构——对磁振子阻尼等动态巡居–局域互作用的归因是排除性证据而非对互作用本身的直接测量。

## 代表作

- papers:2025-2510.03759-the-magnon-spectra-of-g-type-altermagnet-bulk-crsb
- paper:2025-s41467-025-60020-z-kramers-nodal-lines-in-intercalated-tas2-superconductors
- paper:2024-2405.12679-observation-of-spin-splitting-in-room-temperature-metallic-a
- paper:2025-2507.12603-signature-of-topological-surface-bands-in-altermagnetic-weyl
- paper:2025-2507.14890-probing-the-band-structure-of-the-strongly-correlated-antife
- paper:2025-2506.03251-control-of-intervalley-scattering-in-bi2te3-via-temperature
- paper:2025-2512.24553-from-berry-curvature-to-quantum-metric-a-new-era-of-quantum
- paper:2026-2603.16635-discerning-ground-state-and-photoemission-induced-spin-textu

## 证据日志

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
- 2026-10-03｜r52｜仅简报｜[paper:2024-2501.03798-build-up-and-dephasing-of-floquet-bloch-bands-on-subcycle-ti] 亚周期时间分辨 ARPES（subcycle trARPES）：以中红外场载波为光学时钟，实现远快于光周期的时间分辨，直接拍摄瞬态能带的建立与坍塌。
- 2026-10-03｜r54｜仅简报｜[paper:2024-2402.01613-altermagnetic-lifting-of-kramers-spin-degeneracy] 自旋分辨角分辨光电子能谱（SARPES）：直接测量MnTe劈裂能带的自旋极化方向与符号，给出非相对论自旋劈裂的最直接证据。
- 2026-10-03｜r54｜仅简报｜[paper:2024-2402.01613-altermagnetic-lifting-of-kramers-spin-degeneracy] 圆二色ARPES（CD-ARPES）：利用左右圆偏振光电子产额的二色差异确认时间反演破缺能带结构及其d波对称性。
- 2026-10-04｜r56｜仅简报｜[paper:2023-2302.00604-pseudospin-selective-floquet-band-engineering-in-black-phosp] 时间分辨角分辨光电子能谱 (trARPES)：在能量-动空间直接拍摄瞬态能带与Floquet边带，定位动态能隙打开的位置并确认其赝自旋选择性。
- 2026-10-09｜r60｜仅简报｜[paper:2026-2609.28293-dynamic-moiré-like-band-modulation-in-dirac-materials-via-mu] 时间分辨ARPES（tr-ARPES）：对该类瞬态Floquet-moiré能带进行动量空间直接成像的自然实验验证手段
- 2026-10-10｜r66｜仅简报｜[paper:2026-2603.16725-machine-learning-reconstruction-of-high-dimensional-electron] 四维ARPES（角分辨光电子能谱）：提供动量-能量分辨的占据态谱信息，作为能带重建的高维输入数据。
- 2026-10-10｜r66｜仅简报｜[paper:2024-2402.18830-training-set-free-two-stage-deep-learning-for-spectroscopic] ARPES 低秩结构先验建模：利用能带色散在动量-能量空间的低秩性作为结构约束，是方法成立的物理基础，可迁移到其他具低秩特性的谱学数据。
- 2026-10-10｜r66｜仅简报｜[paper:2024-2407.04631-an-autoencoder-for-compressing-angle-resolved-photoemission] 卷积自编码器（ARPESNet）：将ARPES谱图压缩为低维隐向量，高压缩比下保留带结构判别信息，可用于海量ARPES/trARPES数据的存储与预处理。
- 2026-10-10｜r67｜仅简报｜[paper:2026-2603.28725-observation-of-floquet-induced-gap-in-graphene] 时间分辨角分辨光电子能谱（trARPES）：以飞秒紫外探测对瞬态能带直接成像，同时分辨Floquet复制带、杂化能隙及其动量各向异性。
- 2026-10-10｜r68｜仅简报｜[paper:2026-2609.07923-hysteretic-coherence-collapse-across-the-first-order-cdw-tra] ARPES（角分辨光电子能谱）：动量分辨地直接观测间隙态随温度的坍塌/重现，把CDW/Mott能隙作为可谱学读出的有序参量。
- 2026-10-10｜r68｜仅简报｜[paper:2024-2411.18205-nature-of-metallic-and-insulating-domains-in-the-cdw-system] ARPES（角分辨光电子能谱）：直接分辨金属畴与绝缘畴各自的能带色散与能隙，实证堆叠决定电子结构。
- 2026-10-10｜r68｜仅简报｜[paper:2026-2605.20030-electronic-coherence-evolution-at-the-nearly-commensurate-in] 变温角分辨光电子能谱（ARPES）跨相界扫描：逐温追踪NC-IC相界两侧动量空间电子结构，直接给出背折叠带强度与线宽随相界的演化轨迹。
- 2026-10-11｜r69｜仅简报｜[paper:2026-2603.11405-electronic-coherence-evolution-at-the-nearly-commensurate-in] 变温ARPES（角分辨光电子能谱）：在350 K相变两侧逐温测量，给出动量分辨能带重构随相变的连续演化轨迹。
- 2026-10-11｜r69｜仅简报｜[paper:2025-2511.01388-low-field-magnetization-processes-of-hexagonal-easy-plane-al] ARPES能带测量：在相同单晶上直接观测0.2-0.4 eV交变磁性自旋劈裂，为光学探测提供能级劈裂能标。
- 2026-10-11｜r70｜回原文｜[paper:2025-2512.24553-from-berry-curvature-to-quantum-metric-a-new-era-of-quantum] 圆二色角分辨光电子能谱（CD-ARPES）：通过左右圆偏光矩阵元差的动量映射读出布洛赫态手征/轨道角动量织构，充当贝里曲率的局域探针。
- 2026-10-11｜r70｜仅简报｜[paper:2025-2512.00747-evidence-for-itinerant-electron-local-moment-interaction-in] 角分辨光电子能谱（ARPES）：对照排除能带结构大幅重构，将磁振子阻尼的成因锁定为动态巡游-局域互作用而非静态电子结构变化。
- 2026-10-11｜r71｜仅简报｜[paper:2025-2510.05304-fermi-surface-and-berry-phase-analysis-for-dirac-nodal-line] ARPES费米面成像：直接观测SrGa2/BaGa2的节线环与费米面拓扑，为Berry相位解释提供独立于输运的判据。
- 2026-10-11｜r72｜仅简报｜[paper:2025-2407.12603-signature-of-topological-surface-bands-in-altermagnetic-weyl] ARPES（角分辨光电子能谱）：在CrSb(100)解理面上直接分辨自旋劈裂体带与费米能附近的表面态色散，给出拓扑表面带的实验签名。
- 2026-10-23｜r86｜仅简报｜[paper:2026-2607.19242-time-resolved-arpes-in-pumped-excitonic-systems-floquet-phys] TR-ARPES（时间分辨角分辨光电子能谱）理论模拟：在能量-动量-时间三域中给出激子场诱导 Floquet 边带与能带共振边带的可观测指纹。
- 2026-10-23｜r87｜回原文｜[paper:2026-2503.04431-observation-of-non-adiabatic-landau-zener-tunnelin] 时间/角度分辨光电子能谱（tr-ARPES，据该组技术路线推断）：以动量分辨方式读出各 Floquet 边带布居随延迟的变化，作为非绝热隧穿的直接实验指纹。

<!-- /methods-settle:v1 -->

<!-- linsai-wikilinks -->
## 关联概念

- [[1T-TaS2 一级 CDW 相变中相干性的热滞坍缩]]
- [[1T-TaSe2 中 CDW 金属-绝缘畴的电子结构本质——triclinic 堆叠的关键角色]]
- [[2025-2510_03759-the-magnon-spectra-of-g-type-altermagnet-bulk-crsb]]
- [[2025-2512_24553-from-berry-curvature-to-quantum-metric-a-new-era-of-quantum]]
- [[2025-s41467-025-60020-z-kramers-nodal-lines-in-intercalated-tas2-superconductors]]
- [[2405.12679]]
- [[2411.18205]]
- [[2506.03251]]
- [[2507.14890]]
- [[2510.03759]]
- [[2511.01388]]
- [[2512.24553]]
- [[2603.16635]]
- [[2603.28725]]
- [[2609.07923]]
- [[2609.28293]]
- [[Dynamic moiré-like band modulation in Dirac materials via multi-beam optical interference]]
- [[Floquet边带]]
- [[Observation of Floquet-induced gap in graphene]]
- [[交变磁体]]
<!-- /linsai-wikilinks -->

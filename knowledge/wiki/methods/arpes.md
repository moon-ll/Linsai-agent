---
title: "arpes"
type: "methods"
created: "2026-09-11T16:41:26Z"
updated: "2026-09-26T05:03:14Z"
tags: ["方法学", "type/method"]
related: ["2025-2510_03759-the-magnon-spectra-of-g-type-altermagnet-bulk-crsb", "2025-s41467-025-60020-z-kramers-nodal-lines-in-intercalated-tas2-superconductors", "2405.12679", "2506.03251", "2507.14890", "2510.03759"]
source_raw: ""
growth_stage: "mature"
confidence: 0.7
updated_at: "2026-09-26T03:05:27Z"
settled_count: 5
aliases: ["ARPES", "angle-resolved photoemission spectroscopy", "角分辨光电子能谱"]
---

<!-- methods-settle:v1 -->

## 原理

角分辨光电子能谱（ARPES）通过同时测量光发射电子的动能与出射角反推能量–动量色散并可三维测绘占据态能带，自旋分辨（SARPES）进一步给出自旋极化：其在CrSb中观测到的量级约1 eV动量依赖交换驱动自旋劈裂（Ding等ARPES测得近费米面0.93 eV及g波自旋织构）经多体微扰理论计算对照一致，成为交变磁交换模型与磁振子谱计算的独立实验校准锚点，自旋积分软X射线ARPES亦已在外延薄膜上验证能带计算、确认CrSb的交变磁性，并分辨了插层TaS2超导体Kramers节点线附近的Ising型自旋极化（证实l_z为好量子数）；微聚焦μ-ARPES以微米级光斑在小尺寸强关联样品上完成温变动量分辨色散测量，逐点比较T_N上下谱函数直接捕捉磁相变伴随的带移与能带重构（NiPS3中识别跨T_N移动的Ni 3d/S 3p混合带并与DFT+U对照确定元素/轨道归属及最优U_eff）；时间分辨TR-ARPES以能量–动量–时间三重分辨追踪泵浦后体带谷→拓扑表面态的载流子转移与布居衰减，是分辨谷间散射通道随温度开关行为的核心手段。

## 参数表

| 参数 | 数值 | 出处 |
| --- | --- | --- |
| CrSb交换驱动自旋劈裂量级（动量依赖） | 约1 eV | paper:2024-2405.12679; paper:2025-2510.03759（计算与实验对照一致） |
| CrSb近费米面自旋劈裂（Ding等ARPES，g波自旋织构） | 0.93 eV | paper:2025-2510.03759 |
| 块体CrSb Néel温度（室温磁序稳定、支撑室温ARPES测量的背景） | ≈705 K | paper:2025-2510.03759 |
| μ-ARPES光斑尺寸 | 微米级（μm量级） | paper:2025-2507.14890 |
| NiPS3 μ-ARPES实测薄片厚度 | 15层 | paper:2025-2507.14890 |
| NiPS3 Néel温度 T_N（温变测量跨越的相变点） | ≈155 K | paper:2025-2507.14890 |
| NiPS3 DFT+U最优有效Hubbard参数 U_eff | 1.6 eV | paper:2025-2507.14890 |
| Bi2Te3导带温度致重整化量级 | 约15 meV | paper:2025-2506.03251 |
| TR-ARPES泵浦/探测光子能量（Bi2Te3实验） | 泵浦300 meV / 探测6 eV | paper:2025-2506.03251 |

## 适用边界

静态ARPES本质仍是表面敏感、仅探测占据态的（准）平衡积分探测手段，对样品表面质量要求高、自旋分辨模式计数效率低且数据采集成本大，半导体低温测量还需将薄层剥离至导电衬底（Au/Ti/SiO2/Si）以抑制光电荷积累；自旋积分软X射线模式虽可在外延薄膜上验证能带计算、但以放弃自旋分辨为代价且不解除占据态与表面敏感的总限制，μ-ARPES的微米级光斑仅规避畴与样品间差异而不改变上述限制，TR-ARPES借泵浦–探测可延伸至非占据态与超快瞬态、但整体仍受表面敏感、泵浦扰动及时间/能量分辨折衷与数据成本的约束。

## 代表作

- papers:2025-2510.03759-the-magnon-spectra-of-g-type-altermagnet-bulk-crsb
- paper:2025-s41467-025-60020-z-kramers-nodal-lines-in-intercalated-tas2-superconductors
- paper:2024-2405.12679-observation-of-spin-splitting-in-room-temperature-metallic-a
- paper:2025-2507.14890-probing-the-band-structure-of-the-strongly-correlated-antife
- paper:2025-2506.03251-control-of-intervalley-scattering-in-bi2te3-via-temperature

## 证据日志

- 2026-09-11｜r4｜仅简报｜[paper:2025-2510.03759-the-magnon-spectra-of-g-type-altermagnet-bulk-crsb] ARPES自旋分辨能带学：作为实验对照锚点，确认g波交变磁劈裂的存在与量级，可用作超快瞬态测量的平衡态基准。
- 2026-09-13｜r14｜仅简报｜[paper:2025-s41467-025-60020-z-kramers-nodal-lines-in-intercalated-tas2-superconductors] 自旋分辨角分辨光电子能谱 (Spin-resolved ARPES)：直接分辨节点线附近的 Ising 型自旋极化方向，证实 l_z 为好量子数
- 2026-09-18｜r20｜仅简报｜[paper:2024-2405.12679-observation-of-spin-splitting-in-room-temperature-metallic-a] ARPES（角分辨光电子能谱）：直接测绘CrSb三维能带，观测到动量依赖的、量级约eV的交换驱动自旋劈裂。
- 2026-09-18｜r20｜仅简报｜[paper:2025-2507.14890-probing-the-band-structure-of-the-strongly-correlated-antife] μ-ARPES（微聚焦角分辨光电子能谱）：微米级光斑使温变能带测量可在同一小尺寸 NiPS3 薄片/单晶上完成，直接给出跨 T_N 的能带演化而不受畴与样品差异干扰。
- 2026-09-25｜r33｜回原文｜[paper:2025-2507.14890-probing-the-band-structure-of-the-strongly-correlated-antife] μ-ARPES（微区角分辨光电子能谱）：在微米尺度/薄层 NiPS3 样品上获取动量分辨的占据态色散，使小尺寸强关联样品的高质量变温能带测量成为可能。
- 2026-09-25｜r33｜回原文｜[paper:2025-2507.14890-probing-the-band-structure-of-the-strongly-correlated-antife] 变温 ARPES：逐点比较 T_N 上下谱函数，直接捕捉磁相变伴随的带移与能带重构，给出序参量-电子结构耦合的实验指纹。
- 2026-09-25｜r33｜回原文｜[paper:2025-2506.03251-control-of-intervalley-scattering-in-bi2te3-via-temperature] TR-ARPES（时间分辨角分辨光电子能谱）：以能量-动量-时间三重分辨直接追踪泵浦后体带谷→拓扑表面态的载流子转移与布居衰减，是分辨谷间散射通道开关行为的核心手段。
- 2026-09-26｜r35｜回原文｜[paper:2025-2510.03759-the-magnon-spectra-of-g-type-altermagnet-bulk-crsb] ARPES自旋劈裂对比验证：计算与实验1 eV自旋劈裂一致，为交变磁交换模型提供了独立实验校准点。

<!-- /methods-settle:v1 -->

<!-- linsai-wikilinks -->
## 关联概念

- [[2025-2510_03759-the-magnon-spectra-of-g-type-altermagnet-bulk-crsb]]
- [[2025-s41467-025-60020-z-kramers-nodal-lines-in-intercalated-tas2-superconductors]]
- [[2405.12679]]
- [[2506.03251]]
- [[2507.14890]]
- [[2510.03759]]
<!-- /linsai-wikilinks -->

---
title: "Observation of Giant Band Splitting in Altermagnetic MnTe"
type: "papers"
created: "2026-09-22T04:53:14Z"
updated: "2026-09-22T04:55:08Z"
tags: ["altermagnet", "MnTe", "ARPES", "band-splitting", "g-wave", "ultrafast-candidate", "spintronics"]
related: ["2308.10117", "altermagnetism", "angle-resolved photoemission", "arpes", "g-wave spin splitting", "non-equilibrium spin dynamics", "strong-field ultrafast optics"]
source_raw: "2024-2308.10117-observation-of-giant-band-splitting-in-altermagnetic-mnte.md"
growth_stage: "growing"
confidence: 0.7
digest_level: "abstract"
auto_grown: true
review_status: "pending"
---

# Observation of Giant Band Splitting in Altermagnetic MnTe

## 林赛的理解

这篇 arXiv:2308.10117 的摘要信息很短，但核心信号非常清晰：Osumi 等人用 ARPES 在 MnTe 中**首次直接观测到非高对称动量点处 0.8 eV 的巨带劈裂**，且沿 ΓK 方向 SOC 的贡献仅约 0.3 eV——这意味着剩余约 0.5 eV 必须来自**非 SOC 的交变磁（altermagnetic）本征劈裂**，并被作者指认为 g 波对称性。

从我们强场超快光学的视角，这篇工作最值得关注的不是 ARPES 本身的能带解析，而是三个层面：(1) 0.8 eV 量级的劈裂在交变磁体中属于"巨型"尺度，远超传统反铁磁体几百 meV 的水平，意味着 MnTe 的自旋极化在动量空间分布极强；(2) 劈裂在**非高对称点**出现且具有 g 波节点结构，恰好是 altermagnet 与传统反铁磁/铁磁的根本区分特征，这是动量分辨自旋结构的"指纹"；(3) ARPES 给出的是平衡态证据，给我们提供了一个**静态参照系**，可以用来校准和解释未来在 MnTe 上做的强场/超快实验所观测到的瞬态能带重整化。

## 核心要点

- **实验方法**：角分辨光电子能谱（ARPES），对 MnTe 单晶进行动量分辨的能带测量。
- **关键观测**：在**非高对称动量点**处观测到约 **0.8 eV** 的巨带劈裂。
- **SOC 贡献剥离**：沿 **ΓK 方向**的自旋–轨道耦合贡献被定量估计为约 **0.3 eV**，剩余劈裂归因于交变磁序。
- **对称性指认**：巨劈裂具有 g 波（g-wave）节点结构，与 MnTe 的交变磁对称性一致。
- **结论**：实验直接证实了 MnTe 中 g 波交变磁性产生的非 SOC 本征自旋劈裂，且尺度远超传统磁性材料的 SOC 劈裂。

## 实验/研究关联

- **与强场超快光学的接口**：0.8 eV 的劈裂能量尺度已经进入**可见–近红外光子能量**范围（~1.55 μm ≈ 0.8 eV），这意味着用近红外强场激发（HHG、high-harmonic probe、或 mid-IR pump）有可能**非扰动地共振驱动**不同自旋子带之间的跃迁。这一点与我们组惯用的瞬态吸收/瞬态反射测量在能标上是兼容的。
- **瞬态 ARPES / time-resolved ARPES 衔接**：平衡态 ARPES 已经把这套能带"画清楚"，下一步自然是用 tr-ARPES 看 0.8 eV 劈裂在强场激发后如何崩塌、重整、甚至出现瞬态新相。我们的强场泵浦–探测平台（光–物质相互作用的非线性响应部分）可与之互补。
- **磁序动力学交叉点**：交变磁序的自旋排列与晶格对称性深度耦合，强场激发可能通过**对称性破缺/声子–磁振子耦合**触发序参量的瞬态崩塌。这是 altermagnet 在超快尺度下与铁磁/反铁磁的关键差异点，值得专门设计时间分辨磁二色性或时间分辨 ARPES 实验去检验。
- **可作为基准样品**：MnTe 已经是可批量获得的范德瓦尔斯外延候选材料，0.8 eV 这种大劈裂让它在自旋电子学（特别是无磁场自旋选择器、自旋阀）应用中常被讨论，我们若做超快自旋流注入实验，MnTe 可作为一个高对比度参考体系。

## 开放问题

- 摘要级信息未给出**温度依赖**：Néel 温度附近这个 0.8 eV 劈裂如何消失？是连续消失还是临界涨落？超快实验上能否在亚 ps 时间尺度"人为触发"这种序参量崩塌？
- 0.3 eV SOC 贡献是沿 ΓK 方向给出的，**其它高对称方向**（如 ΓM）的 SOC 贡献与晶体对称性关系未在摘要中体现——需要查阅正文以理解各向异性 SOC 的来源。
- g 波交变磁性的"节点"在动量空间何处？节点附近的自旋纹理对输运和光学响应意味着什么？这对超快光学实验中是否会出现**节点选择性的瞬态信号**非常关键。
- 摘要级别无法判断样品的**表面态 vs 体态**问题——ARPES 表面敏感，0.8 eV 是否反映体带本征劈裂需要正文/补充材料交叉验证。
- 与我们组工作的直接关联需要进一步思考：是否值得在 MnTe 上做一次**波长扫描的瞬态吸收**，在 ~0.8 eV（~1550 nm）附近寻找与劈裂能标相对应的相干振荡信号？

## 来源
- 原始材料：2024-2308.10117-observation-of-giant-band-splitting-in-altermagnetic-mnte.md
- 蒸馏时间：2026-09-22T04:53:14Z

<!-- linsai-wikilinks -->
## 关联概念

- [[2308.10117]]
- [[altermagnetism]]
- [[angle-resolved photoemission]]
- [[arpes]]
- [[g-wave spin splitting]]
- [[non-equilibrium spin dynamics]]
- [[strong-field ultrafast optics]]
<!-- /linsai-wikilinks -->

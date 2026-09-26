---
title: "Floquet odd-parity collinear magnets"
type: "papers"
created: "2026-09-11T10:50:35Z"
updated: "2026-09-26T04:58:56Z"
tags: ["Floquet工程", "odd-parity磁性", "圆偏振光驱动", "反铁磁", "自旋劈裂", "强场超快"]
related: ["Floquet工程", "MnPS3", "MnPS3-Rashba体系", "arpes", "general-berry-mnps3-rashba-20260816", "odd-parity超导类比", "反铁磁超快磁学", "圆偏振光诱导自旋劈裂", "强场超快"]
source_raw: "2025-2508.02542-floquet-odd-parity-collinear-magnets.md"
growth_stage: "growing"
confidence: 0.6
digest_level: "abstract"
auto_grown: true
review_status: "pending"
---

# Floquet odd-parity collinear magnets

## 林赛的理解

这篇工作把我一直在想的一个问题用对称性语言讲清楚了：**能不能用光在常规共线反铁磁里"造出"原本只有非共线磁体才有的非常规自旋劈裂？** 作者的答案是肯定的——CPL（圆偏振光）辐照共线反铁磁晶格，通过 Floquet 机制诱导出 p 波和 f 波形式的非常规自旋劈裂（所谓 odd-parity 磁体）。

这对我做强场超快光学有几个直接冲击：

1. **工具层面**：CPL pump 是我实验室的标配（800 nm/400 nm 的 σ+/σ- 都可以做）。这种"用光对称性替代晶格对称性"的思路，可以直接迁移到我们正在推的 MnPS3-Rashba 体系（参 used_by_proposals: general-berry-mnps3-rashba-20260816）。

2. **物理层面**：它把"反铁磁 + 光"这个老话题从"瞬时退磁/相干声子"层面提升到了"能带拓扑重整化"层面。这意味着我们做 HHG、光场发射、自旋流注入时，必须把 pump 的 CPL 手性当作一个**主动的量子调控旋钮**，而不是被动地只看泵浦-探测动力学。

3. **概念层面**：p 波/f 波的命名直接借自 odd-parity 超导，这暗示着这类 Floquet 态可能承载 Majorana-like 的准粒子激发或非平凡的拓扑响应——这是一个我目前还没有充分展开的方向。

## 核心要点

- **问题驱动**：通常 p 波/f 波等非常规自旋劈裂被认为是非共线磁体的"专利"（如 Mn3Sn、非共线反铁磁等）。共线反铁磁在平衡态下由于 PT 或镜像对称性，odd-parity 自旋劈裂是被禁止的。
- **Floquet 破对称方案**：用 CPL 辐照共线反铁磁晶格，光场的圆极化打破了必要的时间反演/空间反演对称组合，从而在 Floquet 侧带中允许 p 波（偶极）和 f 波（八极）形式的自旋劈裂出现。
- **关键结论**：作者通过**纯对称性分析**（不依赖具体材料参数）证明了一类普适结论——只要满足晶格对称 + CPL 极化矢量的对称筛选规则，odd-parity 劈裂就会被允许。
- **命名**：Floquet odd-parity magnets，强调这是**非平衡稳态**（Floquet 态）下的人造物相，不是平衡态相。

## 实验/研究关联

与林赛工作的具体对接点：

- **MnPS3-Rashba 提案**：MnPS3 是共线反铁磁，理论上属于被对称性禁止 odd-parity 劈裂的一类。如果本工作的结论普适，那么 CPL pump 在 MnPS3 中应该也能诱导出 Floquet p/f 波劈裂。我们提案里写的 Berry curvature 和 Rashba 劈裂在 pump 之后的瞬态行为，应该重新用这个框架审视——CPL 手性会不会成为一个额外的拓扑调控自由度？
- **强场超快**：在多周期中红外/THz 强场 regime 下，CPL 已经很难维持（椭偏度退化）。但少周期、宽带的可见/NIR CPL 是完全可行的。可以设计一个两束 CPL（σ+ pump + σ+ probe，扫描延迟），用 TR-ARPES 或时间分辨 MOKE 去看 Floquet 边带的 spin texture。
- **HHG / 高次谐波**：在反铁磁中 Floquet odd-parity 态被诱导后，其高次谐波产率对 CPL 手性的不对称性（CD- HHG）应该出现特征增强。这是一个可以直接实验检验的预测。

## 开放问题

按重要性排序，需要后续追问：

1. **稳态 vs. 瞬态**：Floquet 态需要周期驱动才能维持。CPL 脉冲关闭后，odd-parity 劈裂的退相干时间尺度是多少？是亚皮秒还是纳秒？这直接决定了能否做器件级别的应用。
2. **材料普适性**：对称性分析是普适的，但具体哪些材料体系（哪些共线反铁磁 + 哪些晶格点群）会给出**最大**的 p 波或 f 波劈裂？需要 DFT+ Floquet 的具体计算来筛选候选材料。
3. **与超导类比的边界**：odd-parity 这个名字借自超导。但这里的"odd-parity"指的是自旋在动量空间展开的角动量宇称（p=1, f=3），而非 Cooper 对的配对宇称。两个 odd-parity 之间有没有更深的拓扑对应？是否真的承载 Majorana 模？
4. **实验观测手段**：time-resolved spin-ARPES 是最直接的，但通量和能量分辨率可能不够。有没有别的探针（比如非线性霍尔、二次谐波圆二色性）能更便宜地验证？
5. **与现有文献的关系**：需要交叉对比——是否已有实验组在共线反铁磁里看到过 CPL pump 之后的手性依赖自旋流？如果有，本工作是事后解释还是事前预测？

## 来源
- 原始材料：2025-2508.02542-floquet-odd-parity-collinear-magnets.md
- 蒸馏时间：2026-09-11T10:50:35Z
- arXiv: 2508.02542
- 关联提案：general-berry-mnps3-rashba-20260816
- 当前状态：未读（pool），需补充 PDF 后精读

<!-- linsai-wikilinks -->
## 关联概念

- [[Floquet工程]]
- [[MnPS3]]
- [[MnPS3-Rashba体系]]
- [[arpes]]
- [[general-berry-mnps3-rashba-20260816]]
- [[odd-parity超导类比]]
- [[反铁磁超快磁学]]
- [[圆偏振光诱导自旋劈裂]]
- [[强场超快]]
<!-- /linsai-wikilinks -->

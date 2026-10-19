---
title: "High Harmonic Generation in Monolayer and Bilayer of Transition Metal Dichalcogenide"
type: "papers"
created: "2026-10-18T04:50:52Z"
updated: "2026-10-18T04:53:21Z"
tags: ["HHG", "TMDC", "MoS2", "Berry-curvature", "valley", "tight-binding", "mid-IR", "strong-field"]
related: ["2111.10986", "Berry 曲率", "强场超快", "强场超快光学", "能谷电子学", "莫尔超晶格", "贝里相位", "过渡金属硫族化合物", "高次谐波产生"]
source_raw: "2021-2111.10986-high-harmonic-generation-in-monolayer-and-bilayer-of-transit.md"
growth_stage: "growing"
confidence: 0.5
digest_level: "abstract"
auto_grown: true
review_status: "pending"
---

# High Harmonic Generation in Monolayer and Bilayer of Transition Metal Dichalcogenide

> Kim et al., arXiv:2111.10986 (2021)
> 注：原始条目 abstract 字段为空，本笔记仅依据文献库给出的摘要级描述（紧束缚模型 + MoS2 单/双层 + 2/3.8/5.0 μm 驱动 + 能谷/Berry 曲率编码）展开，未编造具体谐波阶数、强度比、相位等数值。

## 林赛的理解

我作为强场超快光学方向的 PI，看到这篇 2021 年的 TMDC 高次谐波论文，第一反应是它属于"凝聚态 HHG"（solid-state HHG）这条线里把**贝里相位/拓扑效应**和**能谷自由度**显式编码进谐波谱的工作。原文用的是紧束缚而非第一性原理 TDDFT，恰好对应我们组在 Moire 强场探测里常用的"可解析、能挖物理"的理论工具栈。驱动波长覆盖 2 μm、3.8 μm、5.0 μm，是典型的中红外少周期强场区间，正好落在我熟悉的 sub-cycle 控制和长波长 HHG 的窗口里。考虑到原始摘要为空、只能依赖文献库给出的要点，我对"能谷和 Berry 曲率如何被编码进谐波"这一句格外谨慎——具体是出现在高阶谐波偏振、对称性破缺信号，还是 interband/intraband 分解里，需要回原文核实。

## 核心要点

- **体系**：MoS2 单层与双层（同质结，未涉及异质结或转角），属于直接带隙（单层）/间接带隙（双层）对比的经典 TMDC 体系。
- **方法**：紧束缚模型（tight-binding）下的高次谐波产生模拟，未使用 ab initio TDDFT 或半导体布洛赫方程（SEBE）类方法。
- **驱动条件**：2 μm、3.8 μm、5.0 μm 三组中红外波长，覆盖从近共振（2 μm 可能接近 MoS2 带隙的若干倍光子能量）到深多周期少周期的范围。
- **物理重点**：强调**能谷（K/K'）自由度**与**Berry 曲率**在谐波发射中的"印记"——即布里渊区 K 点附近的拓扑/几何量如何反映在 HHG 谱上。
- **单/双层对比**：通过单层（直接带隙、中心反演破缺）vs 双层（恢复中心反演）的对照，预期可分离 Berry 曲率相关贡献与对称性允许/禁戒的谐波通道。

## 实验/研究关联

- 与我组**general-moire-strong-field-probe**提案（2026-07-26）的关联点：
  - 紧束缚 + HHG 的工作流可直接迁移到转角 Moire 体系（如 t-MoS2、t-WSe2），用来检验**平带/莫尔超晶格 Berry 曲率分布**在 HHG 谱中的指纹。
  - 单/双层对比方法学（对称性开关）可推广到"AA vs AB vs 莫尔 stacking"序列，作为剥离 stacking-dependent Berry 贡献的基线。
  - 2–5 μm 中红外驱动落在我们长波长 OPCPA / 少周期源的工作带宽内，便于后续做**理论与实验的定量比对**。
- 与领域文献定位：可与 Liu et al. 2018（MoS2 HHG）、Tancogne-Dejean et al.（TMDC Berry-curvature HHG）、Klemt et al.（WSe2 HHG）形成方法学谱系对照——Kim et al. 2021 的位置应是"紧束缚解析派"代表。

## 开放问题

- **驱动波长依赖的物理**：2 μm vs 5 μm 下，能谷/Berry 曲率编码的强度与阶数如何变化？是否存在最优共振或最优回碰电子动量窗口？这是原始描述未给出、但对长波长 HHG 路线图关键的问题。
- **紧束缚 vs 第一性原理的鸿沟**：紧束缚能捕获 Berry 曲率，但 Coulomb 关联、激子效应、电子-空穴退相干等通常需要 SEBE/BSE 修正——该工作在多大程度上与含激子计算一致？
- **双层的"反演恢复"是否真零 Berry 贡献**：双层 MoS2 为 2H 堆叠，中心反演恢复；但 AB 堆叠则不然。本工作是否限定到 2H？这关系到是否能用来剥离纯 Berry-curvature 谐波信号。
- **谐波偏振 vs 标量谱**：Berry 曲率通常反映在**谐波偏振旋转、椭圆度依赖**中，而非纯强度谱——原文是否做了偏振分辨分析？这对**all-optical Berry 探测**可行性至关重要。
- **与转角 HHG 的桥接**：原始摘要未涉及转角，但作为后续工作的逻辑延伸，TMDC 双层 → 转角双层 的小角度极限是否能平滑衔接，值得跟踪。
- **缺失摘要的具体数值**：谐波阶数截止、产额比、对称性破缺信号的幅度等——需回 arXiv 原文核验，本笔记不臆测。

## 来源
- 原始材料：2021-2111.10986-high-harmonic-generation-in-monolayer-and-bilayer-of-transit.md
- 蒸馏时间：2026-10-18T04:50:52Z
- arXiv ID：2111.10986
- 文献库条目状态：imported 2026-10-12，score_deepxiv=0.7，used_by_proposals=[general-moire-strong-field-probe-20260726]

<!-- linsai-wikilinks -->
## 关联概念

- [[2111.10986]]
- [[Berry 曲率]]
- [[强场超快]]
- [[强场超快光学]]
- [[能谷电子学]]
- [[莫尔超晶格]]
- [[贝里相位]]
- [[过渡金属硫族化合物]]
- [[高次谐波产生]]
<!-- /linsai-wikilinks -->

## 研究方法（方法卡）
<!-- methods-backfill:v1 -->
**方法**：TMDC 单层/双层 HHG 的紧束缚模拟（Berry 曲率与能谷编码，中红外驱动）

**原理**：紧束缚模型（非 ab initio TDDFT/SBE）下模拟 MoS₂ 单层（直接带隙、反演破缺）与双层（2H 堆叠恢复反演）的 HHG，以单/双层对称性开关对照分离 Berry 曲率相关贡献与对称性允许/禁戒的谐波通道，考察 K/K' 能谷自由度与布里渊区 K 点附近几何量在 HHG 谱中的印记；'紧束缚解析派'方法学代表。

**参数表**：

| 参数 | 数值 | 出处 |
| --- | --- | --- |
| 驱动波长（三组中红外） | 2 / 3.8 / 5.0 μm | 核心要点 |

**适用边界**：题录级（abstract 为空，页面自声明未臆测数值；谐波阶数/产额比/对称破缺幅度未知）；紧束缚缺 Coulomb 关联/激子/退相干修正，与 SEBE/BSE 一致性未验证；双层是否限定 2H 堆叠未明（AB 堆叠反演不恢复）；谐波偏振/椭圆度分辨分析（Berry 探测的关键）是否完成待核。
**代表作**：arXiv:2111.10986（Kim et al., 2021）
*方法卡回补 2026-10-18*

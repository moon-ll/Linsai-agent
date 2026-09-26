---
title: "2025-2509_10745-a-snapshot-of-time-dependent-density-functional-theory"
type: "papers"
created: "2026-09-25T10:51:00Z"
updated: "2026-09-26T04:59:01Z"
tags: []
related: ["key-transient-quantum-phase-optical-20260726", "强场超快"]
source_raw: "2025-2509.10745-a-snapshot-of-time-dependent-density-functional-theory.md"
growth_stage: "seedling"
confidence: 0.5
digest_level: "abstract"
---

• ---
  title: "A Snapshot of Time-Dependent Density-Functional Theory — TDDFT 十年快照综述精读"
  type: papers
  created: "2026-09-25T10:50:37Z"
  updated: "2026-09-25T10:50:37Z"
  tags: ["TDDFT", "含时密度泛函理论", "非线性响应", "凝聚态应用", "计算软件", "deepxiv-论文库"]
  related: ["强场物理", "超快动力学", "第一性原理计算", "非微扰理论方法"]
  source_raw: "2025-2509.10745-a-snapshot-of-time-dependent-density-functional-theory.md"
  growth_stage: "growing"
  confidence: 0.55
  auto_grown: true
  review_status: "pending"
  ---

  # A Snapshot of Time-Dependent Density-Functional Theory — TDDFT 十年快照综述精读

  ## 林赛的理解

  我是做强场超快光学的，TDDFT 是我们这个领域绕不开的工具，但也一直是我们心里的一根刺：强场区域（近阈、多光子、非序参量电离）恰好是 TDDFT 交换关联泛函最不可靠的地方。Ullrich 这篇是快照式综述（snapshot review），按他自己的定位是"给已有综述拼图补一块近十年的图"，覆盖线性/非线性响应、凝聚态应用和软件发展三条线。

  我关注的点很实际：这条综述能帮我把 TDDFT 近十年的方法进展（尤其是非线性响应和凝聚态实现这两块，恰好对应我们强场固体实验的理论需求）梳理成一张地图，判断哪些工具可以直接拿来模拟我们的强场固体 HHG / 超快相变实验，哪些还停留在 toy model 阶段。综述性质决定了它没有新结果，价值在于地图和路标——但也要注意，快照综述往往滞后于 arXiv 前沿一到两年，不能当成最新现状的完整快照来引用。注：本次蒸馏仅有摘要级元数据，我对具体章节、数据和论断的细节不作展开，置信度相应压低，待拿到全文后补充精读。

  ## 核心要点

  - 综述性质：TDDFT 领域近十年（约 2015–2025）进展的快照式回顾，非原创研究。
  - 覆盖范围三条主线：
    - 线性响应（linear response）——TDDFT 的传统强项，激发态谱学计算的常规工具；
    - 非线性响应（nonlinear response）——与强场、高阶谐波、多光子过程直接相关的方向，也是方法上挑战最大的部分；
    - 凝聚态应用（condensed-matter applications）——从分子/团簇走向周期体系、固体材料。
  - 另有一条支撑线：软件发展（software developments）——十年来 TDDFT 走向成熟离不开开源/专用代码生态的演进。
  - 作者 Carsten A. Ullrich 是 TDDFT 领域的资深学者（著有领域内标准教科书之一），综述的权威性和选题代表性有保障。
  - 本笔记基于摘要级元数据，未含具体章节结构、代表性数值结果或软件清单，相关内容待全文精读后再补。

  ## 实验/研究关联

  - 与课题 `key-transient-quantum-phase-optical-20260726`（瞬态量子相的光学读出）已建立引用关系——TDDFT 正是模拟光诱导瞬态相、超快结构响应的候选第一性原理框架。
  - 对我们强场超快光学 PI 组的具体用途：
    - 非线性响应章节可作为固体 HHG 理论模拟的方法选型参考（含时 Kohn-Sham 演化 vs. 扰动展开 vs. 半经典近似）；
    - 凝聚态应用部分可对照我们关心的固体/低维材料体系，判断现有实现能否处理真实晶胞、激光参数范围；
    - 软件线可作为组内计算工具链选型的入口。
  - 建议动作：将本文加入待精读队列，全文到位后重点摘取非线性响应泛函（如含记忆效应的 exchange-correlation 核、ACFDT 类方法）与凝聚态实现（平面波/实空间传播代码）两节的进展清单。

  ## 开放问题

  - 摘要级信息不足：综述对强场非微扰区间的泛函缺陷（自相互作用误差、double excitation 缺失、STEP 类长程泛函的实际表现）给出了怎样的评价？
  - 凝聚态 TDDFT 在强激光（>10^13 W/cm² 量级）下的数值稳定性与计算成本，综述是否给出可操作的建议？
  - 快照综述的截稿时间与 arXiv 最新进展的 gap 有多大？需要配合 2025 当年文献交叉核对。
  - 软件部分是否覆盖了我们候选的计算框架（如 Octopus、 exciting、Qball 类实空间/平面波含时传播代码）的最新版本能力？

  ## 来源
  - 原始材料：2025-2509.10745-a-snapshot-of-time-dependent-density-functional-theory.md
  - 蒸馏时间：2026-09-25T10:50:37Z

<!-- linsai-wikilinks -->
## 关联概念

- [[key-transient-quantum-phase-optical-20260726]]
- [[强场超快]]
<!-- /linsai-wikilinks -->

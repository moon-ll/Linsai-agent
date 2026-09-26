---
title: "2025-2506_10701-time-dependent-gaussian-basis-sets-for-many-body-systems-usi"
type: "papers"
created: "2026-09-25T10:50:28Z"
updated: "2026-09-26T04:58:48Z"
tags: []
related: ["key-transient-quantum-phase-optical-20260726", "强场超快", "高次谐波产生"]
source_raw: "2025-2506.10701-time-dependent-gaussian-basis-sets-for-many-body-systems-usi.md"
growth_stage: "seedling"
confidence: 0.5
digest_level: "abstract"
---

• ---
  title: "Time-dependent Gaussian basis sets for many-body systems using Rothe's method: A mean-field study"
  type: papers
  created: "2026-09-25T10:50:06Z"
  updated: "2026-09-25T10:50:06Z"
  tags: ["强场动力学", "TDHF", "TDDFT", "高斯基组", "数值方法"]
  related: ["TDHF", "TDDFT", "强场超快动力学", "数值传播方法"]
  source_raw: "2025-2506.10701-time-dependent-gaussian-basis-sets-for-many-body-systems-usi.md"
  growth_stage: "growing"
  confidence: 0.7
  auto_grown: true
  review_status: "pending"
  ---

  # Time-dependent Gaussian basis sets for many-body systems using Rothe's method: A mean-field study

  ## 林赛的理解

  这篇论文把 Rothe 方法（时间算符的半离散化，将 TD 传播化为逐时间步的边界值问题）与解冻复高斯基组（thawed complex Gaussians）结合，在平均场层级（TDHF / TDDFT）上做非微扰强场动力学传播。对我这种做强场超快光学的人来说，关注点很直接：强场电离、高次谐波产生这类过程里电子波函数被场剧烈扭曲，固定网格或静态基组要么分辨率不够、要么维数爆炸。让高斯波包随动力学"解冻"（宽度、位置、动量都随时间演化）并且允许复宽度描述隧穿尾部，再配合 Rothe 方法逐时间步求解，意味着可以用无网格（grid-free）的紧凑表示去追踪强场下的多体平均场演化。论文定位是 mean-field study，即先在 TDHF/TDDFT 层级验证这套表示的可行性，不涉及时变性关联。目前我手上只有一句摘要级描述，具体精度、基准体系、与标准网格传播的对比数据都看不到，需要读全文才能评估。

  ## 核心要点

  - **方法组合**：Rothe 时间离散 + 解冻复高斯基组，用于 TDHF / TDDFT 含时传播。
  - **无网格表示**：以随时间演化的复高斯函数张成基组，避免显式坐标网格，为强场非微扰动力学提供紧凑表示。
  - **层级定位**：平均场（mean-field）研究，属于方法可行性验证，未涉及超越 TDHF/TDDFT 的关联效应。
  - **目标问题**：非微扰强场动力学，即微扰论失效、电子态被场大幅混合/电离的区域。

  ## 实验/研究关联

  - 我们的课题池里 `key-transient-quantum-phase-optical-20260726` 已引用此文，方向对口强场超快（NSFC-强场超快）。
  - 与我们的潜在接口：HHG / 强场电离的理论模拟常受限于传播方法与基组选择，若该无网格解冻高斯方案在平均场层级稳定且可扩展到多电子，可能作为我们强场模拟工具箱的备选数值路线。
  - 可作为方法学对照基准：我们现有模拟若基于固定基组或网格传播，本文提供了一条 Rothe + 时变高基的替代路径，值得在精读全文后做小规模复现性评估。

  ## 开放问题

  - 在哪些基准体系上验证了精度？与网格传播（如 Crank–Nicolson、分裂算符）相比误差如何？（原文未给出，需读全文）
  - 解冻复高斯基组的尺寸随电离/离解过程如何增长，是否会出现线性依赖或尺寸失控？
  - 从平均场（TDHF/TDDFT）向含关联层级（如 MCTDHF、TD-CC）推广的路径与代价是什么？
  - 对强场 HHG 谱、电离率等可观测量的收敛行为尚未在摘要层面确认。

  ## 批判性思考

  - 摘要声称 grid-free + 非微扰，但对强场问题真正的考验是长时间传播下的数值稳定性与基组完备性，单一句子无法证明这两点。
  - mean-field study 意味着强关联体系（我们关心的瞬态量子相、多体关联效应）不在本文射程内，引用到我们提案中时应明确标注这一边界。
  - 复高斯描述隧穿尾部是合理思路（与半经典复轨迹一脉相承），但多电子情形下高斯之间的非正交性与重叠积分复杂度可能是实际瓶颈。
  - 原始材料元数据中 abstract 为空、正文仅一句概述，本笔记所有具体判断均受限于此；数值结论一律未采信，待全文精读后再更新。

  ## 来源
  - 原始材料：2025-2506.10701-time-dependent-gaussian-basis-sets-for-many-body-systems-usi.md
  - 蒸馏时间：2026-09-25T10:50:06Z

<!-- linsai-wikilinks -->
## 关联概念

- [[key-transient-quantum-phase-optical-20260726]]
- [[强场超快]]
- [[高次谐波产生]]
<!-- /linsai-wikilinks -->

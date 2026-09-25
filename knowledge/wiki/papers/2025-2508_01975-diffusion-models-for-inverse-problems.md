---
title: "2025-2508_01975-diffusion-models-for-inverse-problems"
type: "papers"
created: "2026-09-25T15:54:25Z"
growth_stage: "seedling"
source_raw: "2025-2508.01975-diffusion-models-for-inverse-problems.md"
digest_level: "abstract"
related: []
---

• ---
  title: "Diffusion Models for Inverse Problems（扩散模型求解逆问题综述）精读笔记"
  type: papers
  created: "2026-09-25T15:53:51Z"
  updated: "2026-09-25T15:53:51Z"
  tags: ["扩散模型", "逆问题", "计算成像", "深度学习", "先验建模"]
  related: ["相位恢复", "超快成像反演", "tomography", "强场超快"]
  source_raw: "2025-2508.01975-diffusion-models-for-inverse-problems.md"
  growth_stage: "growing"
  confidence: 0.7
  auto_grown: true
  review_status: "pending"
  ---

  # Diffusion Models for Inverse Problems（扩散模型求解逆问题综述）精读笔记

  ## 林赛的理解

  我拿到这篇综述时，第一反应是：这正是我们强场超快光学实验迟早要面对的那类工具。我们的实验本质上都是逆问题——从角分辨光电子谱、超快衍射图样、或截断的频谱测量中反推出体系的量子态、相位或瞬态结构。传统上我们用压缩感知、TV 正则、或物理 forward model 迭代求解，但这些先验要么太弱（平滑性假设），要么太刚性（字典、稀疏基）。扩散模型作为 learned prior 提供了一个不同的承诺：把"自然界合理图像长什么样"这一先验学进生成模型里，然后在逆问题求解中把它当作软约束去引导重建。这篇 Daras 等人的综述给出了这个方向的 taxonomy、实现路径和挑战清单，对我想把数据驱动先验引入超快反演管线很有地图价值。需要坦白的是，目前我手上的只有标题和一句话概述，正文细节（具体算法、benchmark 数字）尚未精读，下面的理解以综述的定位和该领域公开共识为骨架，待全文细读后回填。

  ## 核心要点

  - **定位**：一篇关于"扩散模型作为先验求解成像逆问题"的综合综述，覆盖 taxonomy（分类体系）、implementation（实现方法）与 challenges（挑战）。
  - **方法论主线**：扩散模型学习数据分布本身，因此可以替代传统 handcrafted 先验（稀疏性、全变分），在欠定（underdetermined）反演中提供更强的语义级约束。
  - **综述价值**：作为入门与地图，它把该领域的方法分成若干流派（如无条件生成后验采样、task-conditioned 训练、zero-shot 后验逼近等——此为领域通行分类，具体以正文为准），便于快速定位自己该读哪一支。
  - **挑战意识**：综述明确讨论了实现层面的难点（采样成本、保真度与先验强度的权衡、物理一致性约束的嵌入方式），这些是把它搬进实验室之前必须想清楚的问题。

  ## 实验/研究关联

  - **超快成像反演**：超快电子衍射、单发光谱诊断等场景天然是欠定逆问题，扩散先验有望改善低信噪比、少视角条件下的重建质量。
  - **相位与量子态层析**：我们关心的瞬态量子相位读出（key-transient-quantum-phase-optical 方向）涉及从可观测量反演波函数——生成式先验在量子态重建界已有先行探索，值得对照阅读。
  - **管线意义**：这篇已进入我们的文献池并被 key-transient-quantum-phase-optical-20260726 提案引用，可作为该提案中"数据驱动反演"章节的综述性引文。

  ## 开放问题

  - 扩散先验在物理 hard constraint（守恒律、对称性）不满足时会"幻觉"出貌似合理实则错误的解——在科学反演中这比在图像美化中危险得多，综述对此给了哪些具体对策？
  - 采样几百步的成本对在线实验反馈是否可接受？有没有蒸馏采样器（如 consistency models）与逆问题求解结合的现状梳理？
  - 对于非自然图像的物理量（复数场、谱函数、密度矩阵），扩散模型架构和噪声调度需要怎样的改造？综述是否覆盖了 imaging 之外的领域？
  - 缺少全文与具体数值，本笔记的 confidence 仅为 0.7，待 deep-read 全文后回填算法细节与 benchmark 结论。

  ## 来源
  - 原始材料：2025-2508.01975-diffusion-models-for-inverse-problems.md
  - 蒸馏时间：2026-09-25T15:53:51Z

<!-- linsai-wikilinks -->
## 关联概念

_暂无关联概念_
<!-- /linsai-wikilinks -->

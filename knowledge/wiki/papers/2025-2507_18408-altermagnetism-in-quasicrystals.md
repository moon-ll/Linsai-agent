---
title: "准晶中的交变磁序（Altermagnetism in quasicrystals）"
type: "papers"
created: "2026-09-14T10:53:00Z"
updated: "2026-09-26T04:58:54Z"
tags: ["交变磁序", "准晶", "对称分析", "g波/i波磁各向异性", "强场超快磁动力学"]
related: ["MnPS3", "altermagnet", "arpes", "non-collinear order parameter", "pump-probe", "quasicrystal", "symmetry-protected nodes", "ultrafast spin dynamics", "强场超快"]
source_raw: "2025-2507.18408-altermagnetism-in-quasicrystals.md"
growth_stage: "seedling"
confidence: 0.4
digest_level: "abstract"
auto_grown: true
review_status: "pending"
---

# 准晶中的交变磁序

## 林赛的理解

作为强场超快光学方向的 PI，我对这篇论文的第一反应是：它把 altermagnet 的概念从周期性晶体硬推到了准晶里，这意味着对称保护机制需要在"无平移周期但有禁止对称"的框架下重新定义。摘要级元数据只给了一句话——用对称分析与平均场预测八角/十二角准晶中存在稳定的 g 波和 i 波交变磁序，且 C8T/C12T 全局对称保护节点结构。我需要去读全文才知道：(1) 平均场预测的临界温度量级；(2) 是否给出了具体的候选材料体系；(3) 自旋劈裂能带的节点到底在布里渊区（或其准晶对应物）什么位置。这三点决定了它能不能被我组的 THz/光发射实验直接打靶。

如果节点结构真的受 C8T/C12T 全局对称保护，那我立刻想到的是——我们最近在 rashba-MnPS3 体系里做的 Berry 关联测量，是否可以迁移到这套体系：节点的存在意味着 spin-momentum locking 的符号改变，这在瞬态吸收和光发射谱中会表现为时间反演非对称的信号。

## 核心要点

- **体系**：八角（octagonal）与十二角（dodecagonal）准晶，而非传统周期晶体。
- **方法**：对称性分析 + 平均场理论预测，不依赖具体能带计算。
- **序参量**：g 波（g-wave）与 i 波（i-wave）形式的 altermagnetic 阶，对应更高阶的自旋劈裂各向异性。
- **对称保护**：C8T / C12T（八重/十二重旋转加时间反演）全局对称保护了能带节点结构。
- **关键推论**：节点处自旋劈裂消失，节点间通过对称操作相连，构成"对称屏蔽"的拓扑特征。

## 实验/研究关联

- **与林赛组的潜在连接点**：
  - **超快磁动力学**：altermagnet 因零净磁化对抗退磁，但其非平庸自旋纹理在强场激发下可能呈现与传统铁磁/反铁磁完全不同的退相干路径。我们在 MnPS3（非共线反铁磁）上建立的 THz pump-probe 协议可能可以平移到 altermagnet，但准晶的"无平移周期"会使得泵浦-探测信号的相干振荡频率出现非周期特征——这反而可能成为指纹信号。
  - **Berry 测量**：节点结构 + 自旋-动量锁定是 Berry 曲率分布的强信号。我们做过的 time-resolved ARPES 思路理论上可以分辨 g 波与 i 波序在动量空间的符号翻转位置。
  - **强场相干控制**：如果 g 波 vs i 波序之间存在外场可调的势垒，那这就是我们做相干控制的天然靶标。

- **NSFC-强场超快项目层面**：该工作属于"新物态 + 对称保护"驱动型研究，与本组"用光场读出新对称"的思路互补；如果该工作后续给出具体候选材料，可作为外延合作/理论协作的入口。

## 开放问题

1. 平均场预测的 Tc 是否现实？准晶体系里局域磁矩的来源是什么（d 电子还是 f 电子？摘要完全未给）。
2. g 波 vs i 波序在实验上如何区分？角分辨光发射的能量分辨率是否够？
3. C8T/C12T 在真实准晶样品中是否严格存在，还是会被结构缺陷/相位子（phason）涨落破坏？这决定了节点是否真的"受保护"——准晶的 phason 自由度是常被忽视的杀手。
4. 该工作没有给出 PDF（has_pdf: false），我必须先拿到全文才能判断方法是否考虑了自旋-轨道耦合强度。
5. 是否能与已有的 altermagnet 材料数据库（MnTe, CrSb 等）做横向对比，建立"周期→准晶"的统一相图？

## 来源
- 原始材料：2025-2507.18408-altermagnetism-in-quasicrystals.md
- 蒸馏时间：2026-09-14T10:53:00Z

<!-- linsai-wikilinks -->
## 关联概念

- [[MnPS3]]
- [[altermagnet]]
- [[arpes]]
- [[non-collinear order parameter]]
- [[pump-probe]]
- [[quasicrystal]]
- [[symmetry-protected nodes]]
- [[ultrafast spin dynamics]]
- [[强场超快]]
<!-- /linsai-wikilinks -->

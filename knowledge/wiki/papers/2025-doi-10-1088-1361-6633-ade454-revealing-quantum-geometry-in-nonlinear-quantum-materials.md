---
title: "Revealing quantum geometry in nonlinear quantum materials"
type: "papers"
created: "2026-09-24T04:51:04Z"
updated: "2026-09-24T04:51:04Z"
tags: ["量子几何", "非线性响应", "综述", "Reports on Progress in Physics", "强场超快", "Berry曲率", "量子度量"]
related: ["强场非线性光学", "量子几何反演", "量子材料", "高次谐波"]
source_raw: "2025-doi-10-1088-1361-6633-ade454-revealing-quantum-geometry-in-nonlinear-quantum-materials.md"
digest_level: "abstract"
growth_stage: "growing"
confidence: 0.7
auto_grown: true
review_status: "pending"
---

# Revealing quantum geometry in nonlinear quantum materials

## 林赛的理解

这篇综述我看了一下摘要级别信息，作者是 Jiang、Holder、Yan，2025 年发在 *Reports on Progress in Physics*。从题目和描述看，核心是把"量子几何量"——也就是 Berry 曲率、量子度量张量、连接这些几何对象——和非量子材料里的非线性响应自然地联系起来，覆盖光学、亚阈值（sub-threshold）和输运三条线。

作为强场超快光学的 PI，我最关心的是量子几何量能不能在**时域强场驱动**的场景里被"看见"。传统的非线性光学（SHG、THz、HHG）里，几何贡献通常埋在动力学贡献下面，要做差分、做对称性破缺剥离才能提取。Jiang 等人如果系统梳理了"哪些非线性通道对几何量是线性或低阶敏感的"，那对我们设计强场实验——比如用圆偏 HHG 探测 Berry 曲率、用量子度量张量解释 sub-cycle 动力学——会有直接的参考价值。

原始材料里 abstract 是空的，所以我没拿到具体数值或公式细节。下面基于摘要级的范围描述做笔记，详细内容需要后续拿到 PDF 再补充。

## 核心要点

- **论文类型**：综述（Review），刊于 *Reports on Progress in Physics*，DOI: 10.1088/1361-6633/ade454。
- **核心命题**：量子几何量（Berry 曲率、量子度量等）不是抽象的数学对象，而是会**自然地**进入量子材料的非线性响应函数里。
- **覆盖的三类响应**：
  - **光学响应**：非线性光学过程（具体通道和阶数需查正文确认）。
  - **亚阈值（sub-threshold）响应**：在带隙以下的非线性过程（机制需正文确认）。
  - **输运响应**：非线性霍尔效应等几何贡献主导的输运现象。
- **意义**：把"几何"和"动力学"两条理解非线性响应的路径统一起来，为实验上通过非线性信号反演量子几何提供理论桥梁。
- **关联项目**：被标记为 `general-quantum-geometry-inversion-20260726` 提案的来源文献（提案方向：量子几何反演）。
- **相关性评分**：deepxiv 评分 0.94，属于高优先级文献。

## 实验/研究关联

与我组工作的潜在交叉点：

1. **强场 HHG 中的几何指纹**：高次谐波的产生本身是非线性光学过程，圆偏驱动下谐波的旋转对称性破缺被认为携带 Berry 曲率信息。这篇综述如果系统比较了不同非线性阶次对几何量的敏感度，能帮我判断 HHG 在"几何探测器"谱系里的定位。
2. **亚阈值 HHG 与量子度量**：sub-threshold 的非线性过程通常被认为对带内几何更敏感——这正好对应我组近期在拓扑/缠绕材料上的实验规划。需要确认综述是否讨论了量子度量张量（而非仅 Berry 曲率）在 sub-threshold 通道的角色。
3. **NSFC 强场超快项目**：原始材料标注 `project: NSFC-强场超快`，说明这篇已纳入我们项目的文献追踪池。后续写申请书或进展报告时，可作为"量子几何在强场非线性中的理论基础"引用。
4. **与"量子几何反演"提案的对接**：提案 ID `general-quantum-geometry-inversion-20260726` 暗示我们正在筹划一个从非线性信号反演量子几何的实验方案，这篇综述是关键的"理论地图"。

## 开放问题

- 综述正文里**具体列出了哪些非线性通道**？是否覆盖了三阶以上的强场过程（如 HHG、双色驱动、THG）？
- 对**量子度量张量**（quantum metric）的讨论深度如何？因为很多实验上能测的是度量相关量（积分对应量子度规），而非 Berry 曲率（微分对应）。
- 是否有给出**实验可观测量的明确公式**？例如把二阶光学响应分解为几何项 + 动力学项的具体形式。
- **时域 vs 频域**的处理是否对称？强场超快这边天然是时域的，综述如果偏频域（线性响应函数的解析延拓），那对我们是个 gap。
- **三位作者（Jiang、Holder、Yan）**的分工和侧重：Holder 在我印象里是 quantum geometry（非线性霍尔方向）的活跃作者之一，需要确认这篇是否延续其以往框架。
- 原始材料 abstract 为空，需要拉取 PDF 补充具体内容。

## 来源
- 原始材料：2025-doi-10-1088-1361-6633-ade454-revealing-quantum-geometry-in-nonlinear-quantum-materials.md
- 蒸馏时间：2026-09-24T04:51:04Z
- DOI: [10.1088/1361-6633/ade454](https://doi.org/10.1088/1361-6633/ade454)

<!-- linsai-wikilinks -->
## 关联概念

- [[强场非线性光学]]
- [[量子几何反演]]
- [[量子材料]]
- [[高次谐波]]
<!-- /linsai-wikilinks -->

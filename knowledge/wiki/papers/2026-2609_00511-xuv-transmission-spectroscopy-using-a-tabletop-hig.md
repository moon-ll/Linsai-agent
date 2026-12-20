---
title: "XUV Transmission Spectroscopy Using a Tabletop High-Harmonic Source"
type: "papers"
created: "2026-12-09T17:12:58Z"
updated: "2026-12-09T17:42:41Z"
tags: ["HHG光谱学", "XUV透射谱", "桌面型光源", "薄膜表征"]
related: ["HHG", "XUV光谱学", "强场驱动", "时间分辨光谱", "薄膜材料表征"]
source_raw: "2026-2609.00511-xuv-transmission-spectroscopy-using-a-tabletop-hig.md"
growth_stage: "growing"
confidence: 0.7
digest_level: "abstract"
auto_grown: true
review_status: "pending"
---

# XUV Transmission Spectroscopy Using a Tabletop High-Harmonic Source

## 林赛的理解

这篇工作本质上是一篇 HHG 光源工程 + 应用验证的文章，走的是 Yb:KGW 驱动 Ar 气高次谐波的路线，实现到 59 次谐波（70.6 eV）的 XUV 输出，然后用它做 Mg 薄膜和 Si₃N₄ 膜的透射测量。这个配置在我们实验室算是相当成熟的技术路径——Yb 驱动的重频 HHG 好处是平均功率高、稳定性好，缺点是驱动波长长导致截止能受限，70 eV 左右的截止与 Ar 的电离势和驱动参数是自洽的。让我感兴趣的点不在光源本身，而在他们把 XUV 透射谱与 XPS 表面表征做了对照：Mg 这种极易氧化的金属，XUV 透射对表面氧化层其实相当敏感，这种"光学 + 表面化学"交叉验证的思路对薄膜瞬态测量的可信度很重要。

## 核心要点

- 使用 Yb:KGW 激光（PHAROS, Light Conversion）驱动 Ar 气产生高次谐波，构建桌面型 XUV 光源。
- 观测到最高 59 次谐波，对应光子能量 70.6 eV。
- 应用演示：测量 Mg 薄膜与 Si₃N₄ 膜的 XUV 透射。
- 用 XPS 表征 Mg 膜表面化学态（含表面氧化），并与 HHG-XUV 透射结果对照，考察表面条件与 XUV 透射的关系。
- 结论：Ar 基 HHG 光源可用于 XUV 波段的薄膜透射表征。

## 实验/研究关联

- 光源路线（Yb:KGW + Ar HHG）与我们实验室的强场 HHG 平台直接同源，其谐波截止与稳定性指标可作横向参考。
- XUV 透射 + XPS 交叉验证的方法论，对我们做瞬态 XUV 吸收谱实验中的样品老化/氧化控制有直接借鉴意义。
- 桌面型 XUV 透射光谱是时间分辨材料表征的静态基础，若作者后续加入泵浦-探测，则与我们课题组的核心方向（强场驱动下的超快动力学）高度重合。
- Mg 薄膜对表面氧化敏感，提示我们在 XUV 区做金属薄膜动力学测量时必须纳入表面态作为变量。

## 开放问题

- 原始材料仅为摘要级信息，未给出透射谱的具体结构（如 Mg 的 M 边吸收特征、氧化层贡献如何定量分离）——需要拿到全文确认。
- 是否有时间分辨能力？摘要仅呈现静态透射，未见泵浦-探测部分。
- 谐波效率、光子通量、光谱分辨率等关键性能指标未在摘要中体现，无法评估该系统对弱吸收信号（如瞬态差分信号）的探测能力。
- XPS（真空、表面敏感）与 XUV 透射（体敏感为主）的空间探测深度差异如何处理？作者声称建立了"表面条件与透射的关系"，但定量模型不明。
- deepxiv 评分仅 0.5，属于初步浏览级别，值得后续全文精读后再更新评价。

## 来源
- 原始材料：2026-2609.00511-xuv-transmission-spectroscopy-using-a-tabletop-hig.md
- 蒸馏时间：2026-12-09T17:12:58Z

<!-- linsai-wikilinks -->
## 关联概念

- [[HHG]]
- [[XUV光谱学]]
- [[强场驱动]]
- [[时间分辨光谱]]
- [[薄膜材料表征]]
<!-- /linsai-wikilinks -->

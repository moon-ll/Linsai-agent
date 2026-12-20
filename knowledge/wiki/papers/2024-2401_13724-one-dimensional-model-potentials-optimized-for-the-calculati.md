---
title: "一维模型势优化用于HHG谱计算（精读笔记）"
type: "papers"
created: "2026-11-28T10:50:46Z"
updated: "2026-12-12T13:45:56Z"
tags: ["HHG", "模型势", "固体高次谐波", "数值方法"]
related: ["HHG谱计算", "NSFC-强场超快", "TDDFT", "TDSE", "general-chiral-hhg-20261101", "固体HHG", "强场超快", "强场驱动", "模型-实验对比"]
source_raw: "2024-2401.13724-one-dimensional-model-potentials-optimized-for-the-calculati.md"
growth_stage: "growing"
confidence: 0.7
digest_level: "abstract"
auto_grown: true
review_status: "pending"
---

# 一维模型势优化用于HHG谱计算（精读笔记）

## 林赛的理解
这篇工作属于"降维建模"路线：用优化后的一维模型势来复现 HHG 谱的关键特征。作为做强场超快实验的 PI，我很关注这类工作，因为它直接关系到我们的手性 HHG 提案（general-chiral-hhg-20261101）里模型-实验对比环节的成本问题——全维 TDSE/TDDFT 计算太贵，一个标定好的一维势能让参数扫描和实验拟合快一到两个量级。需要确认的是它对谱形（截止位置、多平台结构、干涉结构）的保真度，而不只是总谐波产额。

## 核心要点
- 构建针对 HHG 谱计算优化的一维模型势。
- 目标是为固体 HHG 的模型-实验对比提供高效基准。
- 作者：Krisztina Sallai 等，2024 年（arXiv: 2401.13724）。
- 原始材料仅为摘要级信息，具体优化目标函数、势函数形式、验证体系等细节未见，不做推断。

## 实验/研究关联
- 与本组 NSFC-强场超快项目直接相关：一维模型势可用于快速拟合实验 HHG 谱参数（带隙、有效质量等效参数）。
- 已被 general-chiral-hhg-20261101 提案列入参考，但需评估一维模型是否足以描述手性响应（手性本质上是三维/矢量效应，一维模型可能失效）。
- 可作为全维计算的对照基准，或作为扫描激光参数（强度、波长）的低成本代理模型。

## 开放问题
- 一维势的优化目标是否包含相位信息（attosecond 时间结构、群延迟），还是仅幅度谱？
- 对带间/带内机制占比、动态 Bloch 振荡等固体 HHG 特征是否可复现？
- 手性 HHG 中一维模型基本不适用，需要何种最小维度扩展？
- 验证体系是什么（模型晶体/真实材料实验谱）？误差量化如何？
- 需要获取全文 PDF（当前 has_pdf: false）后再补充方法细节。

## 来源
- 原始材料：2024-2401.13724-one-dimensional-model-potentials-optimized-for-the-calculati.md
- 蒸馏时间：2026-11-28T10:50:46Z

<!-- linsai-wikilinks -->
## 关联概念

- [[HHG谱计算]]
- [[NSFC-强场超快]]
- [[TDDFT]]
- [[TDSE]]
- [[general-chiral-hhg-20261101]]
- [[固体HHG]]
- [[强场超快]]
- [[强场驱动]]
- [[模型-实验对比]]
<!-- /linsai-wikilinks -->

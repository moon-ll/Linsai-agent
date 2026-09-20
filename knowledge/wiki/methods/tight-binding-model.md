---
title: "tight-binding-model"
type: "methods"
created: "2026-09-06T14:41:04Z"
updated: "2026-09-19T14:01:38Z"
tags: ["方法学", "#type/method"]
related: ["2412.13329", "2506.13493", "2608.11192", "floquet-engineering"]
source_raw: ""
growth_stage: "mature"
confidence: 0.5
updated_at: "2026-09-19T14:01:38Z"
settled_count: 4
aliases: ["tight-binding", "tight binding", "TB model", "TBM", "紧束缚"]
---

<!-- methods-settle:v1 -->

## 原理

紧束缚模型以原子（或第一性原理下折的Wannier）轨道为基、用跃迁矩阵元构筑多带晶格哈密顿量：既可将三个Q方向的CDW序参量（Δ1、Δ2、Δ3）显式写入TiSe₂的p-d多带平均场哈密顿量使能带折叠与能隙由各序参量独立调控，也可经第一性原理+Wannier在真实Z2拓扑材料中构建可调跨强/弱拓扑相变的晶格模型以计算并验证光电流符号与拓扑不变量的对应，还可给出净磁化为零的交变磁体最小模型族——含d波自旋劈裂加SOC的二维构型，以及描述动量依赖自旋劈裂能带、作为计算自旋分辨光学响应基础构型的变体——共同构成Floquet驱动、材料替换、光学自旋响应等后续外场操控研究的通用骨架。

## 适用边界

四类用法均为'参数外部可调'的模型化框架——CDW序参量是平均场输入而非自洽解，Wannier晶格模型质量依赖第一性原理下折的准确性，两类交变磁体最小模型（d波+SOC构型与动量依赖自旋劈裂构型）均为骨架式通用模型而非具体材料参数化；结论分别局限于TiSe₂类p-d多带CDW能带折叠/能隙演化建模、Z2体系光电流—拓扑不变量对应性验证与交变磁体自旋分辨光学响应计算，且证据文本均未提供跃迁参数、Δ、拓扑不变量或自旋劈裂能标等具体数值，数值复现需另核原文。

## 代表作

- 2024-2412.13329-revealing-the-anisotropic-charge-density-wave-order-of-tise2
- 2025-2506.13493-nonlinear-bulk-photocurrent-probe-of-z2-topological-phase-tr
- 2026-2608.11192-floquet-engineering-of-topological-phases-and-magneto-optica
- 2025-2507.03571-phonon-enhanced-optical-spin-conductivity-and-spin-splitter

## 证据日志

- 2026-09-06｜r3｜仅简报｜[paper:2024-2412.13329-revealing-the-anisotropic-charge-density-wave-order-of-tise2] 多序参量平均场紧束缚CDW哈密顿量：将三个Q方向序参量显式写入TiSe₂的p-d多带模型，使能带折叠结构与能隙可由Δ1、Δ2、Δ3独立调控，为'调序参量—看谱形'提供了可控的理论实验台。
- 2026-09-12｜r7｜仅简报｜[paper:2025-2506.13493-nonlinear-bulk-photocurrent-probe-of-z2-topological-phase-tr] 第一性原理+Wannier紧束缚建模：在真实Z2材料体系中构建可调跨强/弱拓扑相变的晶格模型，用以计算和验证光电流符号与拓扑不变量的对应。
- 2026-09-19｜r23｜仅简报｜[paper:2026-2608.11192-floquet-engineering-of-topological-phases-and-magneto-optica] 二维d波交变磁体紧束缚建模：给出净磁化为零但d波自旋劈裂加SOC的最小模型，是后续其他驱动/材料替换的通用骨架。
- 2026-09-19｜r24｜仅简报｜[paper:2025-2507.03571-phonon-enhanced-optical-spin-conductivity-and-spin-splitter] 含交变磁自旋劈裂的紧束缚模型：提供了描述零净磁矩但动量依赖自旋劈裂能带的最小模型，是计算自旋分辨光学响应的基础构型。

<!-- /methods-settle:v1 -->

<!-- linsai-wikilinks -->
## 关联概念

- [[2412.13329]]
- [[2506.13493]]
- [[2608.11192]]
- [[floquet-engineering]]
<!-- /linsai-wikilinks -->

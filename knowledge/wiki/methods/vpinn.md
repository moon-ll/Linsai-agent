---
title: "VPINN / hp-VPINN（变分形式 PINN）"
type: "methods"
created: "2026-09-12T19:42:09Z"
updated: "2026-09-12T19:42:09Z"
tags: ["方法学", "#type/method"]
related: []
source_raw: ""
growth_stage: "seedling"
confidence: 0.5
updated_at: "2026-09-12T19:42:09Z"
settled_count: 1
---

<!-- methods-settle:v1 -->

## 原理

VPINN/hp-VPINN 以测试函数的弱（变分）形式替代逐点残差进行训练，从而降低对高频振荡解在采样密度与网络表达能力上的要求，尤其适合具有快速振荡特征的波类型方程。

## 适用边界

其优势集中于具有快速振荡特征的波类型方程，本轮证据未覆盖非振荡光滑解等其他场景；且同期逐点改进路线 I-PINN 声称在无额外计算开销下较 PINN/IAW-PINN/IA-PINN 精度至少提升一个数量级，弱形式路线与逐点改进路线的优劣需在同一基准上对照验证。

## 代表作

- arXiv:2505.22761
- arXiv:2407.19421

## 证据日志

- 2026-09-12｜r12｜仅简报｜[paper:2025-2505.22761-a-comprehensive-analysis-of-pinns-variants-applications-and] VPINN / hp-VPINN（变分形式 PINN）：以测试函数弱形式替代逐点残差，降低对高频振荡解的采样与表达能力要求，适合具有快速振荡特征的波类型方程。
- 2026-09-12｜r12｜仅简报｜[paper:2024-2407.19421-improved-physics-informed-neural-network-in-mitigating-gradi] I-PINN（改进型 PINN）：本文核心方法，在无额外计算开销下将求解精度相对 PINN/IAW-PINN/IA-PINN 至少提升一个数量级。

<!-- /methods-settle:v1 -->

<!-- linsai-wikilinks -->
## 关联概念

_暂无关联概念_
<!-- /linsai-wikilinks -->

---
title: "平衡零差层析（homodyne tomography）"
type: "methods"
created: "2026-10-02T23:21:14Z"
updated: "2026-10-02T23:21:14Z"
tags: ["方法学", "#type/method"]
related: []
source_raw: ""
growth_stage: "seedling"
confidence: 0.5
updated_at: "2026-10-02T23:21:14Z"
settled_count: 1
---

<!-- methods-settle:v1 -->

## 原理

平衡零差层析通过扫描本底振荡（LO）相位测得各相位下正交分量的边缘分布，再经反演重构 Wigner 函数/密度矩阵，常作为与外差层析逐点对比的基准方案；但新证据表明该重构流程脆弱——即使对不含非经典性的经典模型数据，也可能反演出带 Wigner 负值的密度矩阵。

## 适用边界

在有限相位采样与反演流程下，Wigner 负值并非非经典性的可靠判据（经典模型数据经同一层析流程仍可产生虚假负值），且需逐相位扫描 LO，测量成本随重构维度增长。

## 代表作

- arXiv:2512.17031
- arXiv:2512.13462

## 证据日志

- 2026-10-02｜r48｜仅简报｜[paper:2025-2512.17031-comparing-homodyne-and-heterodyne-tomography-of-quantum-stat] 平衡零差层析（homodyne tomography）：作为基准方案，通过 LO 相位扫描测正交分量边缘分布重构 Wigner 函数，用于逐点对比外差性能。
- 2026-10-02｜r48｜仅简报｜[paper:2025-2512.13462-wigner-function-negativity-in-a-classical-model-of-quantum-l] 平衡零差层析：本文用它对经典模型数据执行与实验相同的态重构，反演出带Wigner负值的密度矩阵，暴露层析流程的脆弱点。

<!-- /methods-settle:v1 -->

<!-- linsai-wikilinks -->
## 关联概念

_暂无关联概念_
<!-- /linsai-wikilinks -->

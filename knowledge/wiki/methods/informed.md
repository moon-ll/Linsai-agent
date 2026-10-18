---
title: "Physics-Informed Neural Networks (PINN)"
type: "methods"
created: "2026-10-02T23:20:55Z"
updated: "2026-10-02T23:20:55Z"
tags: ["方法学", "#type/method"]
related: []
source_raw: ""
growth_stage: "seedling"
confidence: 0.5
updated_at: "2026-10-02T23:20:55Z"
settled_count: 1
---

<!-- methods-settle:v1 -->

## 原理

PINN 以物理方程残差与观测数据构成双损失训练单个神经网络，将 PDE 求解与参数反演统一到无网格框架中，可整体作为反演问题的框架基座。

## 适用边界

作为反演基座时需搭配处理不连续性的机制——单独使用会把待反演系数中的跳变抹平，无法恢复间断界面；依赖损失中物理残差与数据项的平衡，属软约束近似而非精确满足。

## 代表作

- paper:2025-2510.14656-inverse-problems-for-partial-differential-equations-with-jum
- paper:2024-2408.16806-physics-informed-neural-networks-and-extensions

## 证据日志

- 2026-10-02｜r48｜仅简报｜[paper:2025-2510.14656-inverse-problems-for-partial-differential-equations-with-jum] Physics-Informed Neural Networks (PINN)：将PDE残差嵌入损失实现无网格参数反演，是整体框架基座，但单独使用会把系数中的跳变抹平。
- 2026-10-02｜r48｜仅简报｜[paper:2024-2408.16806-physics-informed-neural-networks-and-extensions] Physics-Informed Neural Networks (PINN)：本文的骨架方法：以物理残差+数据双损失训练神经网络，作为求解/反演PDE的统一框架被系统综述。

<!-- /methods-settle:v1 -->

<!-- linsai-wikilinks -->
## 关联概念

_暂无关联概念_
<!-- /linsai-wikilinks -->

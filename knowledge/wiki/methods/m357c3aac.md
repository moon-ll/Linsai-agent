---
title: "自动微分构造物理约束损失"
type: "methods"
created: "2026-10-02T23:21:37Z"
updated: "2026-10-11T04:53:34Z"
tags: ["方法学", "#type/method"]
related: ["2506.10379", "Hamiltonian learning via inverse physics-informed neural networks"]
source_raw: ""
growth_stage: "seedling"
confidence: 0.5
updated_at: "2026-10-02T23:21:37Z"
settled_count: 1
---

<!-- methods-settle:v1 -->

## 原理

利用自动微分对网络输出关于时空坐标直接求各阶导数，据此构造PDE/方程残差作为物理约束损失，避免了离散网格与数值差分，是向机器学习模型（如PINN及其逆问题扩展）注入物理先验的通用技术路线。

## 适用边界

要求网络输出关于输入坐标连续可微且问题定义在连续时空坐标上（网格型离散数据无法直接套用），高阶、高维导数的自动微分计算开销随阶数增长，且解的光滑性依赖网络表达能力而非数值格式的收敛保证。

## 代表作

- arXiv:2408.16806
- arXiv:2506.10379

## 证据日志

- 2026-10-02｜r48｜仅简报｜[paper:2025-2506.10379-hamiltonian-learning-via-inverse-physics-informed-neural-net] 自动微分构造物理约束损失：通过对网络输出的时空自动求导构造方程残差，是物理先验注入机器学习逆问题的通用技术路线。
- 2026-10-02｜r48｜仅简报｜[paper:2024-2408.16806-physics-informed-neural-networks-and-extensions] 自动微分：对网络输出直接求时空各阶导数以构造PDE残差，避免了离散网格与数值差分，是PINN区别于传统数值格式的关键。

<!-- /methods-settle:v1 -->

<!-- linsai-wikilinks -->
## 关联概念

- [[2506.10379]]
- [[Hamiltonian learning via inverse physics-informed neural networks]]
<!-- /linsai-wikilinks -->

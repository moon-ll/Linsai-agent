---
title: "bayesian-inference"
type: "methods"
created: "2026-09-12T23:20:39Z"
updated: "2026-09-12T23:20:39Z"
tags: ["方法学", "#type/method"]
related: []
source_raw: ""
growth_stage: "seedling"
confidence: 0.5
updated_at: "2026-09-12T23:20:39Z"
settled_count: 1
aliases: ["Bayesian inference", "Bayesian", "MCMC", "贝叶斯推断", "贝叶斯"]
---

<!-- methods-settle:v1 -->

## 原理

贝叶斯物理信息神经网络（BPINN）将PINN的损失函数重新解释为负对数后验，通过贝叶斯推断对反演参数和待求函数输出后验分布与置信区间，从而量化不确定性，替代传统的单一最优解。

## 适用边界

推断结果依赖先验分布与噪声似然模型的选择，且后验采样或变分近似的计算成本显著高于确定性PINN训练；先验设定不当时后验可信度受限。

## 代表作

- arXiv:2512.02495

## 证据日志

- 2026-09-12｜r13｜仅简报｜[paper:2025-2512.02495-bayesian-physics-informed-neural-networks-for-inverse-proble] 贝叶斯物理信息神经网络 (BPINN)：将PINN损失重新解释为负对数后验，为反演参数/函数输出后验分布与置信区间，而非单一最优解。

<!-- /methods-settle:v1 -->

<!-- linsai-wikilinks -->
## 关联概念

_暂无关联概念_
<!-- /linsai-wikilinks -->

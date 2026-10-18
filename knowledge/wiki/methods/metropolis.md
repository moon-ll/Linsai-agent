---
title: "Metropolis-Hastings within-model sampling"
type: "methods"
created: "2026-10-03T16:45:50Z"
updated: "2026-10-11T04:53:34Z"
tags: ["方法学", "#type/method"]
related: ["2404.05671", "2506.18802", "Trans-dimensional Hamiltonian 模型选择与参数估计笔记", "bayesian-inference", "混合几何自适应MCMC在高阶Ising模型贝叶斯推断中的应用"]
source_raw: ""
growth_stage: "seedling"
confidence: 0.5
updated_at: "2026-10-03T16:45:50Z"
settled_count: 1
---

<!-- methods-settle:v1 -->

## 原理

在固定模型维数下用 Metropolis-Hastings 类 MCMC 采样更新参数后验，为参数估计提供置信区间与不确定度量化；其全局探索效率可由基于链历史协方差自适应构造提议分布的自适应 Metropolis-Hastings（AMH）提升，以应对高维耦合参数空间。

## 适用边界

仅在固定模型维数内更新参数后验，不能进行跨模型比较与选择（需转维/trans-dimensional 方法）；标准 MH 在高维强耦合参数下混合缓慢、需大量后验评估、计算成本高，需自适应提议或混合几何策略缓解。

## 代表作

- arXiv:2506.18802
- arXiv:2404.05671

## 证据日志

- 2026-10-03｜r53｜仅简报｜[paper:2025-2506.18802-trans-dimensional-hamiltonian-model-selection-and-parameter] Metropolis-Hastings within-model sampling：在固定模型维数下更新参数后验，为参数估计提供置信区间与不确定度量化。
- 2026-10-03｜r53｜仅简报｜[paper:2024-2404.05671-hybrid-geometry-adaptive-mcmc-for-bayesian-inference-in-high] 自适应Metropolis-Hastings（AMH）：基于链历史协方差自适应提议分布，为高维耦合参数提供高效全局探索。

<!-- /methods-settle:v1 -->

<!-- linsai-wikilinks -->
## 关联概念

- [[2404.05671]]
- [[2506.18802]]
- [[Trans-dimensional Hamiltonian 模型选择与参数估计笔记]]
- [[bayesian-inference]]
- [[混合几何自适应MCMC在高阶Ising模型贝叶斯推断中的应用]]
<!-- /linsai-wikilinks -->

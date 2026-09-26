---
title: "bayesian-inference"
type: "methods"
created: "2026-09-12T23:20:39Z"
updated: "2026-09-26T14:01:09Z"
tags: ["方法学", "type/method"]
related: []
source_raw: ""
growth_stage: "growing"
confidence: 0.6
updated_at: "2026-09-26T14:01:09Z"
settled_count: 2
aliases: ["Bayesian inference", "Bayesian", "MCMC", "贝叶斯推断", "贝叶斯"]
---

<!-- methods-settle:v1 -->

## 原理

贝叶斯推断将物理信息神经网络（PINN）的损失重释为负对数后验，对反演参数与待求函数输出后验分布和置信区间以量化不确定性，并可将超参数贝叶斯化——对扩散后验采样中的引导系数 ζ_t 施加先验并维持其近似后验（ZAPS 以零样本物理引导损失学习各不规则时间步的 ζ_t），从而在噪声水平未知时稳健地选择引导强度。

## 参数表

| 参数 | 数值 | 出处 |
| --- | --- | --- |
| 实验噪声水平 σ（高斯与运动去模糊、图像修复、超分辨率四类噪声逆问题） | 0.05 | arXiv:2407.11288 |

## 适用边界

推断结果依赖先验分布与噪声似然模型的选择，后验采样及超参数贝叶斯化的计算成本显著高于确定性PINN训练；扩散后验采样还假定已知前向算符，且在不规则噪声调度下引导系数 ζ_t 难以启发式调节，需固定采样步数并以给定计算预算做零样本微调。

## 代表作

- arXiv:2512.02495
- arXiv:2407.11288

## 证据日志

- 2026-09-12｜r13｜仅简报｜[paper:2025-2512.02495-bayesian-physics-informed-neural-networks-for-inverse-proble] 贝叶斯物理信息神经网络 (BPINN)：将PINN损失重新解释为负对数后验，为反演参数/函数输出后验分布与置信区间，而非单一最优解。
- 2026-09-26｜r38｜回原文｜[paper:2024-2407.11288-zero-shot-adaptation-for-approximate-posterior-sampling-of-d] 超参数贝叶斯化（引导系数随机化+先验）：对 ζ_t 引入先验并维持近似后验，实现噪声水平未知时稳健的引导强度选择。

<!-- /methods-settle:v1 -->

<!-- linsai-wikilinks -->
## 关联概念

_暂无关联概念_
<!-- /linsai-wikilinks -->

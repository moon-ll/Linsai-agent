---
title: "bayesian-inference"
type: "methods"
created: "2026-09-12T23:20:39Z"
updated: "2026-09-27T06:40:45Z"
tags: ["方法学", "type/method"]
related: ["2407.11288", "物理信息神经网络（PINN）"]
source_raw: ""
growth_stage: "growing"
confidence: 0.7
updated_at: "2026-09-27T06:40:45Z"
settled_count: 3
aliases: ["Bayesian inference", "Bayesian", "MCMC", "贝叶斯推断", "贝叶斯"]
---

<!-- methods-settle:v1 -->

## 原理

贝叶斯推断以概率视角统一不确定性量化与优化：将 PINN 损失重释为负对数后验，对反演参数与待求函数输出后验分布和置信区间，并可将超参数贝叶斯化——对扩散后验采样的引导系数 ζ_t 施加先验并维持其近似后验（ZAPS 以零样本物理引导损失学习各不规则时间步的 ζ_t）从而在噪声水平未知时稳健选择引导强度；在优化侧，经拉格朗日乘子把约束并入目标函数（以可变乘子的拉格朗日量作为 BO 目标），使约束贝叶斯优化退化为标准 BO，可直接调用现成 BO 库，无需约束专用采集函数或额外约束代理模型即可处理求值代价高昂的约束。

## 参数表

| 参数 | 数值 | 出处 |
| --- | --- | --- |
| 实验噪声水平 σ（高斯与运动去模糊、图像修复、超分辨率四类噪声逆问题） | 0.05 | arXiv:2407.11288 |
| LDMOS 功率晶体管 FOM 物理极限探索的目标击穿电压（BV）范围 | 30–50 V | arXiv:2308.09612 |

## 适用边界

推断与优化结果依赖先验分布与噪声似然模型（或 BO 代理模型）的选择，后验采样及超参数贝叶斯化的计算成本显著高于确定性 PINN 训练，扩散后验采样还假定已知前向算符且在不规则噪声调度下 ζ_t 需固定采样步数并以给定计算预算做零样本微调；拉格朗日乘子约束 BO 的有效性依赖乘子的自适应调节策略，主要适用于约束求值昂贵（如 TCAD 器件仿真）而评估预算有限的场景。

## 代表作

- arXiv:2512.02495
- arXiv:2407.11288
- arXiv:2308.09612

## 证据日志

- 2026-09-12｜r13｜仅简报｜[paper:2025-2512.02495-bayesian-physics-informed-neural-networks-for-inverse-proble] 贝叶斯物理信息神经网络 (BPINN)：将PINN损失重新解释为负对数后验，为反演参数/函数输出后验分布与置信区间，而非单一最优解。
- 2026-09-26｜r38｜回原文｜[paper:2024-2407.11288-zero-shot-adaptation-for-approximate-posterior-sampling-of-d] 超参数贝叶斯化（引导系数随机化+先验）：对 ζ_t 引入先验并维持近似后验，实现噪声水平未知时稳健的引导强度选择。
- 2026-09-27｜r43｜回原文｜[paper:2023-2308.09612-constrained-bayesian-optimization-using-a-lagrange-multiplie] 拉格朗日乘子约束贝叶斯优化：把约束以乘子并入目标函数，使约束 BO 退化为标准 BO，可直接调用现成 BO 库而无需约束专用采集函数。

<!-- /methods-settle:v1 -->

<!-- linsai-wikilinks -->
## 关联概念

- [[2407.11288]]
- [[物理信息神经网络（PINN）]]
<!-- /linsai-wikilinks -->

---
title: "PSIS-LOO（Pareto 平滑重要性抽样留一交叉验证）"
type: "methods"
created: "2026-10-18T03:25:55Z"
updated: "2026-10-25T18:56:35Z"
tags: ["方法学", "#type/method"]
related: ["2402.08151", "Perturbative adaptive importance sampling for Bayesian LOO cross-validation"]
source_raw: ""
growth_stage: "seedling"
confidence: 0.5
updated_at: "2026-10-18T03:25:55Z"
settled_count: 1
---

<!-- methods-settle:v1 -->

## 原理

PSIS-LOO 用 Pareto 平滑重要性抽样从单次后验拟合中估计留一交叉验证得分，并以 k-hat（Pareto-k）诊断重要性权重尾部；吸收新证据：其在弱先验与层次（部分池化）数据下重要性比呈重尾，k-hat 超阈即估计失效、需对相应观测重拟合。

## 适用边界

近似有效的前提是重要性权重尾部受控：弱先验或层次数据会使重要性比呈重尾，Pareto-k（k-hat）超阈时 PSIS-LOO 失效，须对超标观测重拟合，带来额外计算成本。

## 代表作

- arXiv:2402.08151
- arXiv:2607.18836

## 证据日志

- 2026-10-18｜r82｜仅简报｜[paper:2024-2402.08151-perturbative-adaptive-importance-sampling-for-bayesian-loo-c] PSIS-LOO（Pareto 平滑重要性抽样留一交叉验证）：作为被改进的基线，暴露出其在弱先验下重要性权重重尾、k-hat 超标需重拟合的失效模式。
- 2026-10-18｜r82｜仅简报｜[paper:2026-2607.18836-partial-pooling-predicts-cross-validation-reliability-a-clos] PSIS-LOO（Pareto 平滑重要性采样留一交叉验证）：被诊断对象：层次数据下其重要性比呈重尾，Pareto-k 超阈即失效。

<!-- /methods-settle:v1 -->

<!-- linsai-wikilinks -->
## 关联概念

- [[2402.08151]]
- [[Perturbative adaptive importance sampling for Bayesian LOO cross-validation]]
<!-- /linsai-wikilinks -->

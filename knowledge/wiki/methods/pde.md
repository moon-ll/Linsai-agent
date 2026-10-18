---
title: "自动微分求 PDE 残差"
type: "methods"
created: "2026-10-03T03:02:44Z"
updated: "2026-10-03T03:02:44Z"
tags: ["方法学", "#type/method"]
related: []
source_raw: ""
growth_stage: "seedling"
confidence: 0.5
updated_at: "2026-10-03T03:02:44Z"
settled_count: 1
---

<!-- methods-settle:v1 -->

## 原理

利用自动微分对网络输出（解或动量函数的连续可微表示）直接解析地求任意阶时空偏导（如二阶导 ψ''），在无网格的连续域上精确构造 PDE 残差项，从而避免有限差分的噪声放大与数值差分误差，并便于处理积分-微分混合算子。

## 适用边界

仅当目标函数以可微的神经网络解析表示时才能精确求导，导数的准确性受网络对真解的光滑逼近程度限制，对非网络形式的散乱离散数据本身仍需差分等数值手段。

## 代表作

- arXiv:1711.10566
- arXiv:2411.02177
- arXiv:2504.05367

## 证据日志

- 2026-10-03｜r49｜仅简报｜[paper:2017-1711.10566-physics-informed-deep-learning-part-ii-data-driven-discovery] 自动微分求 PDE 残差：对网络输出直接求高阶时空偏导，使稀疏散乱数据下的导数计算不再受有限差分噪声放大之害。
- 2026-10-03｜r49｜仅简报｜[paper:2025-2411.02177-physics-informed-neural-networks-viewpoint-for-solving-the-d] 自动微分：对网络表示的动量函数精确求导以构造方程中的导数项，避免数值差分误差，便于处理积分-微分混合算子。
- 2026-10-03｜r49｜仅简报｜[paper:2025-2504.05367-physics-informed-neural-networks-for-one-dimensional-quantum] 自动微分：直接对网络输出求二阶导获得动能项 ψ''，免去网格差分离散，适用于无网格的连续域求解。

<!-- /methods-settle:v1 -->

<!-- linsai-wikilinks -->
## 关联概念

_暂无关联概念_
<!-- /linsai-wikilinks -->

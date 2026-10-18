---
title: "GRAPE（梯度上升脉冲工程）"
type: "methods"
created: "2026-10-17T06:42:09Z"
updated: "2026-10-17T06:42:09Z"
tags: ["方法学", "#type/method"]
related: []
source_raw: ""
growth_stage: "seedling"
confidence: 0.5
updated_at: "2026-10-17T06:42:09Z"
settled_count: 1
---

<!-- methods-settle:v1 -->

## 原理

GRAPE 将控制场按时间分段常数离散，并利用解析梯度进行梯度上升优化波形，是量子门、态转移及 NMR 脉冲优化的标准高效方法，广泛应用于离子阱、超导比特等量子技术平台。

## 适用边界

以控制场分段常数近似和可解析求梯度的系统模型为前提（梯度与动力学仿真成本随体系规模增长），适用于波形可离散化、模型精确已知的门与态转移控制场景。

## 代表作

- arXiv:2205.15574
- arXiv:2205.12110

## 证据日志

- 2026-10-17｜r76｜仅简报｜[paper:2022-2205.15574-quantum-optimal-control-practical-aspects-and-diverse-method] GRAPE（梯度上升脉冲工程）：控制场分段常数离散并使用解析梯度，是量子门与 NMR 脉冲优化的标准高效工具。
- 2026-10-17｜r76｜仅简报｜[paper:2022-2205.12110-quantum-optimal-control-in-quantum-technologies-strategic-re] GRAPE（梯度上升脉冲工程）：基于梯度的波形优化，是离子阱/超导比特等平台上量子门与态转移控制的主流算法。

<!-- /methods-settle:v1 -->

<!-- linsai-wikilinks -->
## 关联概念

_暂无关联概念_
<!-- /linsai-wikilinks -->

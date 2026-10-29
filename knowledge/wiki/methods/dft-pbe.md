---
title: "自旋极化DFT（PBE）电子结构计算"
type: "methods"
created: "2026-10-03T06:43:52Z"
updated: "2026-10-24T11:03:50Z"
tags: ["方法学", "#type/method"]
related: ["2112.12712", "CrPX3单层水吸附的DFT研究（CrPS3与CrPSe3本征及缺陷体系）", "DFT计算"]
source_raw: ""
growth_stage: "seedling"
confidence: 0.5
updated_at: "2026-10-03T06:43:52Z"
settled_count: 1
---

<!-- methods-settle:v1 -->

## 原理

基于PBE泛函的（自旋极化）DFT计算可直接给出二维材料电子结构基准：对磁性半导体CrPS3/CrPSe3单层提供PBE带隙标尺用于MPX3家族横向比较，对TMDC异质结（如MoSe2/WS2，II型对齐）提供基态几何、层间结合与初始带对齐基线。

## 适用边界

PBE为半局域GGA泛函，系统性低估带隙且本身不含层间范德华色散（层间结合与带隙绝对值不可定量外推），所得数值宜作同泛函体系内部横向标尺；对Cr系磁性体系须开启自旋极化方得正确基态。

## 代表作

- arXiv:2112.12712
- arXiv:2501.08138

## 证据日志

- 2026-10-03｜r50｜仅简报｜[paper:2021-2112.12712-adsorption-of-water-on-the-pristine-and-defective-semiconduc] 自旋极化DFT（PBE）电子结构计算：给出CrPS3/CrPSe3单层PBE带隙基准，可直接作为MPX3家族带隙横向比较的标尺。
- 2026-10-03｜r50｜仅简报｜[paper:2025-2501.08138-two-dimensional-transition-metal-dichalcogenides-based-bilay] DFT（PBE）：给出异质结基态几何、层间结合与初始带对齐基线（MoSe2/WS2 为 II 型）。

<!-- /methods-settle:v1 -->

<!-- linsai-wikilinks -->
## 关联概念

- [[2112.12712]]
- [[CrPX3单层水吸附的DFT研究（CrPS3与CrPSe3本征及缺陷体系）]]
- [[DFT计算]]
<!-- /linsai-wikilinks -->

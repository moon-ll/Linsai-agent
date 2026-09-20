---
title: "双位点DFT+U（阳离子+阴离子Hubbard修正）"
type: "methods"
created: "2026-09-18T23:21:54Z"
updated: "2026-09-19T04:56:12Z"
tags: ["方法学", "#type/method"]
related: ["2411.10790", "2411.19357"]
source_raw: ""
growth_stage: "seedling"
confidence: 0.5
updated_at: "2026-09-18T23:21:54Z"
settled_count: 1
---

<!-- methods-settle:v1 -->

## 原理

在DFT+U框架中同时引入阳离子（如Cr 3d）与阴离子（如I 5p）两个位点的Hubbard在位修正，校正电荷转移型磁性半导体中阳、阴离子的在位占据，比仅对阳离子加U（U_Cr）更好地再现DOS与磁矩；U修正对带隙、磁矩、磁各向异性、交换能与居里温度具有可量化的系统性影响方向与幅度。

## 适用边界

适用于阴离子p轨道与阳离子d轨道均欠局域化的电荷转移型磁性半导体（如Cr-I体系）；需为阳、阴离子两位点分别确定U值，参数依赖性与计算成本高于单点DFT+U，且各物理量对U的响应幅度需系统标定。

## 代表作

- arXiv:2411.19357
- arXiv:2411.10790

## 证据日志

- 2026-09-18｜r20｜仅简报｜[paper:2025-2411.19357-optimizing-hubbard-u-parameters-for-enhanced-description-of] 双位点DFT+U（阳离子+阴离子Hubbard修正）：同时校正Cr 3d与I 5p在位占据，比单加U_Cr更好再现电荷转移型磁性半导体的DOS与磁矩。
- 2026-09-18｜r20｜仅简报｜[paper:2024-2411.10790-effect-of-hubbard-u-corrections-on-the-electronic-and-magnet] DFT+U（Hubbard U 修正）：量化了 U 修正对带隙、磁矩、磁各向异性、交换能与居里温度的系统性影响方向与幅度。

<!-- /methods-settle:v1 -->

<!-- linsai-wikilinks -->
## 关联概念

- [[2411.10790]]
- [[2411.19357]]
<!-- /linsai-wikilinks -->

---
title: "VMI"
type: "methods"
created: "2026-06-17T12:40:33Z"
updated: "2026-09-13T06:21:50Z"
tags: ["表征方法", "光电子", "动量成像", "#type/method", "#topic/HHG", "#status/mature", "#status/growing"]
related: ["COLTRIMS", "RABBITT"]
source_raw: ""
growth_stage: "growing"
confidence: 0.8
aliases: ["velocity-map-imaging", "速度映射成像"]
updated_at: "2026-09-13T06:21:50Z"
settled_count: 1
---

<!-- methods-settle:v1 -->

## 原理

VMI（速度映射成像，属动量分辨电子谱探测，与COLTRIMS同类）利用静电透镜将光电子的初速度矢量映射为位置灵敏探测器上的二维分布，从而测量二维光电子动量谱，从中提取电子波包干涉图样及其角向/径向结构。

## 适用边界

作为二维投影式测量，通常需满足轴对称条件（或采用切片/符合技术）才能重构三维动量分布；本轮证据未提供能量范围、分辨本领等具体数值边界。

## 代表作

- paper:2024-s41467-024-44775-5-spatiotemporal-imaging-and-shaping-of-electron-wave-function

## 证据日志

- 2026-09-13｜r15｜仅简报｜[paper:2024-s41467-024-44775-5-spatiotemporal-imaging-and-shaping-of-electron-wave-function] 动量分辨电子谱探测（VMI/COLTRIMS类）：测量二维光电子动量分布以获取干涉图样及其角向/径向结构。

<!-- /methods-settle:v1 -->

# VMI（速度映射成像）

## 林赛的理解

VMI 用静电透镜把光电子的初始速度映射到二维探测器位置，一次曝光就能获得完整的角度分辨光电子动量分布。是 RABBITT、COLTRIMS 等实验的标准探测方案。

## 核心要点

- 静电透镜聚焦 → 位置 = f(初始速度)
- 探测器：MCP + 荧光屏 + CCD
- 与 RABBITT 结合：角度分辨的阿秒时间延迟测量

## 来源

- arXiv: 0908.2575（动量空间层析）；`hhg-methods-report.md`

<!-- linsai-wikilinks -->
## 关联概念

- [[COLTRIMS]]
- [[RABBITT]]
<!-- /linsai-wikilinks -->

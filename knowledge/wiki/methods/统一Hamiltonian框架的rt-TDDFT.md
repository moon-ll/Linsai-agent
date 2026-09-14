---
title: "统一Hamiltonian框架的rt-TDDFT"
type: "methods"
created: "2026-08-22T06:00:35Z"
updated: "2026-09-13T13:40:56Z"
tags: []
related: []
source_raw: ""
growth_stage: "seedling"
confidence: 0.5
source_reliability: "reliable"
sources: ["{"title": "briefing-2026-08-02.md", "source_type": "briefing"}"]
updated_at: "2026-09-13T13:40:56Z"
settled_count: 1
aliases: ["rt-TDDFT", "real-time TDDFT", "TDDFT", "time-dependent density functional theory", "含时密度泛函", "实时含时密度泛函"]
---

<!-- methods-settle:v1 -->

## 原理

统一Hamiltonian框架的rt-TDDFT通过实时传播含时Kohn-Sham/TDSE方程追踪强场电子动力学；结合离域态缀饰的TDSE/TDDFT类计算可重现瞬态Stark位移导致的谐波红移与展宽，从而将宏观光谱特征映射回液相电子结构参数（带隙、离域态极化率）。

## 适用边界

有效性依赖离域态缀饰与交换关联泛函对液相无序电子结构（带隙、离域态极化率）的描述精度，且在缺乏宏观传播与核动力学处理时谐波定量特征可能偏差，实时传播计算成本高。

## 代表作

- arXiv:2508.00610

## 证据日志

- 2026-09-13｜r17｜仅简报｜[paper:2025-2508.00610-unveiling-unique-ultrafast-nonlinearities-in-liquid-phase-hi] 强场含时电子动力学模拟（含离域态缀饰的TDSE/TDDFT类计算）：重现瞬态Stark位移导致的谐波红移与展宽，将宏观光谱特征映射回液相电子结构参数（带隙、离域态极化率）。

<!-- /methods-settle:v1 -->

在同一综述中统一1c / 2c amfX2C / 4c Dirac-Coulomb三种Hamiltonian处理瞬态吸收(TAS)与瞬态圆二色性(TCD)

<!-- linsai-wikilinks -->
## 关联概念

_暂无关联概念_
<!-- /linsai-wikilinks -->

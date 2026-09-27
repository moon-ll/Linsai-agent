---
title: "FROG"
type: "methods"
created: "2026-06-17T12:40:33Z"
updated: "2026-09-27T03:03:02Z"
tags: ["表征方法", "阿秒", "频率分辨", "type/method", "topic/HHG", "status/mature"]
related: ["2312.14174", "2410.10189", "RABBITT"]
source_raw: ""
growth_stage: "mature"
confidence: 0.9
aliases: ["FROG-CRAB", "frequency-resolved-optical-gating", "频率分辨光学门控"]
updated_at: "2026-09-27T03:03:02Z"
settled_count: 3
---

<!-- methods-settle:v1 -->

## 原理

FROG 通过测量频率分辨的门控痕迹（自相关迹或激光辅助光电子条纹谱），以迭代相位检索类算法（FROG-CRAB / VTG-FROG）同时反演脉冲的时间包络与相位，对飞秒/阿秒脉冲给出完整时间表征并可提取光电发射时延而非仅脉宽下限，并已扩展至软X射线连续谱以定量重建时域形状与啁啾；其中 FROG-CRAB 相位检索即阿秒条纹谱的标准反演算法。

## 适用边界

标准 FROG-CRAB 反演依赖中心动量近似与迭代算法收敛性，其在通道混合（多通道电离）、脉冲啁啾与库仑-激光耦合（CLC）下的失效边界已被定量表征：这些条件下提取的时延/相位相对真值存在系统性偏差，脉宽与啁啾的定量结论须对照真值检验；完整包络、相位与啁啾重建还要求条纹径迹有足够信噪比与充分的延时采样。

## 代表作

- arXiv:2312.14174
- arXiv:2410.10189
- arXiv:2407.05937
- Kane & Trebino, IEEE J. Quantum Electron. 29, 571 (1993)
- Mairesse & Quéré, Phys. Rev. A 71, 011401(R) (2005)
- Yakovlev et al., Opt. Express 16, 15351 (2008)

## 证据日志

- 2026-09-18｜r18｜仅简报｜[paper:2023-2312.14174-evaluating-the-accuracy-of-attosecond-streaking-time-delay-m] 条纹谱延迟反演（FROG-CRAB 类相位重建）：本文检验标准反演算法在多通道/啁啾/CLC 存在时提取延迟相对真值的偏差。
- 2026-09-18｜r18｜仅简报｜[paper:2024-2410.10189-complete-temporal-characterization-of-isolating-water-window] 完整相位检索重建（FROG-CRAB / VTG-FROG 类算法）：从条纹径迹同时反演脉冲时间包络与相位，给出完整时间表征而非仅脉宽下限。
- 2026-09-26｜r41｜回原文｜[paper:2024-2407.05937-generation-and-characterization-of-isolated-attosecond-pulse] 条纹迹时域重建（FROG-CRAB/类Volkov反演）：从条纹迹反演软X射线连续谱的时域形状与啁啾，给出脉宽的定量结论。
- 2026-09-27｜r42｜回原文｜[paper:2023-2312.14174-evaluating-the-accuracy-of-attosecond-streaking-time-delay-m] FROG-CRAB相位检索：标准条纹谱反演算法，其在通道混合、啁啾与CLC下的失效边界被定量表征。

<!-- /methods-settle:v1 -->

# FROG（FROG-CRAB）

## 林赛的理解

FROG-CRAB（Complete Reconstruction of Attosecond Burst）是把传统 FROG 技术推广到阿秒脉冲表征的方法。用孤立阿秒脉冲 + IR 场，扫描延时记录光电子谱，通过相位反演重建阿秒脉冲的时间结构。

## 核心要点

- 与 RABBITT 互补：FROG-CRAB 用孤立脉冲，RABBITT 用脉冲串
- 反演算法：PCGPA（Principal Component Generalized Projections Algorithm）
- 两者在相同条件下结果一致（arXiv: 0707.4228）

## 来源

- arXiv: 0707.4228

<!-- linsai-wikilinks -->
## 关联概念

- [[2312.14174]]
- [[2410.10189]]
- [[RABBITT]]
<!-- /linsai-wikilinks -->

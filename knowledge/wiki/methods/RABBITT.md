---
title: "RABBITT"
type: "methods"
created: "2026-06-17T12:40:33Z"
updated: "2026-09-06T12:07:17Z"
tags: ["表征方法", "阿秒", "干涉", "#type/method", "#topic/HHG", "#status/mature"]
related: ["2505.04837", "2602.22137", "FROG", "Lewenstein模型", "三步模型", "相位匹配", "高次谐波产生"]
source_raw: ""
growth_stage: "mature"
confidence: 0.9
aliases: ["reconstruction-of-attosecond-beating", "重建阿秒拍频干涉"]
updated_at: "2026-09-06T11:31:01Z"
merged_from: ["wiki/concepts/RABBITT.md"]
source_reliability: "reliable"
sources: ["{"title": "briefing-research_briefing_2026-06-08.md", "source_type": "briefing"}"]
settled_count: 2
---

<!-- methods-settle:v1 -->

## 原理

RABBITT（Reconstruction of Attosecond harmonic Beating By Interference of Two-photon transitions）用阿秒脉冲串相邻高次谐波叠加弱红外场，通过吸收/受激辐射一个IR光子的双光子跃迁边带随XUV-IR延迟的干涉振荡重建谐波拍频、以EWS时间为本征参照提取光电离延迟（测得延迟为非零、数十阿秒量级，且脉冲光谱相位整形可主动偏移所测延迟：大光谱相位下延迟符号与相位符号一致，正相位引起streaking谱压缩、负相位引起谱增宽）；高谱分辨RABBITT进一步以精细光子能量步进分辨Cooper极小附近快速变化的相位结构，直接重建通道分辨（3s通道）的时间延迟谱，成为解决理论-实验分歧、以光电离延迟探测电子关联的实验关键。

## 参数表

| 参数 | 数值 | 出处 |
| --- | --- | --- |
| 典型光电离时间延迟量级 | 数十阿秒（tens of attoseconds，非零） | paper:2026-2602.22137-spectral-phase-pulse-shaping-alters-photoionization-time |

## 适用边界

将测得延迟解读为EWS本征电离延迟依赖弱IR微扰与光电离截面随频率平滑变化的近似：在截面剧变区（如Cooper极小附近）平滑假设失效、常规RABBITT受脉冲啁啾效应显著影响，需以精细光子能量步进的高谱分辨测量方能分辨快速变化的相位结构并直接重建通道分辨延迟谱；显著光谱相位整形（如三阶Airy型）仍会直接改变所测延迟与谱形（长程库仑与激光场耦合不依赖光谱相位，但短程势信息可被相位效应掩盖），测量中须将本征电离动力学与光场相位整形贡献区分开。

## 代表作

- paper:2026-2602.22137-spectral-phase-pulse-shaping-alters-photoionization-time
- paper:2025-2505.04837-photoionization-time-delays-probe-electron-correlations

## 证据日志

- 2026-09-06｜r1｜回原文｜[paper:2026-2602.22137-spectral-phase-pulse-shaping-alters-photoionization-time] 阿秒光电离计时（streaking/RABBITT 类时间延迟测量）：以阿秒计时方案量化相位整形引入的延迟偏移，建立脉冲相位—电离时间的实验映射。
- 2026-09-06｜r2｜仅简报｜[paper:2025-2505.04837-photoionization-time-delays-probe-electron-correlations] 高谱分辨 RABBITT 阿秒干涉：以精细光子能量步进分辨 Cooper 最小附近快速变化的相位结构，直接重建 3s 通道时间延迟谱，是解决理论-实验分歧的实验关键。

<!-- /methods-settle:v1 -->

# RABBITT

## 定义

RABBITT（Reconstruction of Attosecond Beating By Interference of Two-photon Transitions）是测量阿秒时间延迟的"金标准"方法。

## 原理

用一个孤立阿秒脉冲串（odd harmonics）加上弱红外（IR）驱动场，通过双光子跃迁的边带振荡，反推出电离时间延迟：

- XUV（odd harmonics）+ IR（fundamental）→ 产生 sideband（even harmonics）
- Sideband 振荡相位 ∝ 电离-连续态相位差 → 阿秒时间延迟 τ = Δφ/(2ω)
- 扫描 IR-XUV 延时，测 sideband 振荡

## 测量的是什么

电子从某能级电离后在连续态中积累的相位（Wigner-like delay）。

## 与其他方法对比

- **vs FROG**：RABBITT 需要阿秒脉冲串（频率梳），FROG-CRAB 用孤立阿秒脉冲。
- 简报标签中明确提到的相位匹配/高次谐波产生相关技术。

## 来源

- arXiv: 0707.4228（RABBITT vs FROG 对比）
- `hhg-methods-report.md`

## 关联概念

- [[FROG]]
- [[Lewenstein模型]]
- [[三步模型]]



---

Reconstruction of Attosecond Beating by Interference of Two-Photon Transitions，用于测量attosecond脉冲

<!-- linsai-wikilinks -->
## 关联概念

- [[2505.04837]]
- [[2602.22137]]
- [[FROG]]
- [[Lewenstein模型]]
- [[三步模型]]
- [[相位匹配]]
- [[高次谐波产生]]
<!-- /linsai-wikilinks -->

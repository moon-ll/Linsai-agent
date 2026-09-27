---
title: "RABBITT"
type: "methods"
created: "2026-06-17T12:40:33Z"
updated: "2026-09-27T06:41:25Z"
tags: ["表征方法", "阿秒", "干涉", "type/method", "topic/HHG", "status/mature"]
related: ["2026-2602_22137-spectral-phase-pulse-shaping-alters-photoionization-time", "2403.13650", "2503.09459", "2505.04837", "2602.22137", "FROG", "Lewenstein模型", "三步模型", "光致电离时间延迟探测电子相关——Ar 3s Cooper 最小附近的阿秒干涉研究", "相位匹配", "高次谐波产生"]
source_raw: ""
growth_stage: "mature"
confidence: 0.9
aliases: ["reconstruction-of-attosecond-beating", "重建阿秒拍频干涉"]
updated_at: "2026-09-27T06:41:25Z"
merged_from: ["wiki/concepts/RABBITT.md"]
source_reliability: "reliable"
sources: ["{"title": "briefing-research_briefing_2026-06-08.md", "source_type": "briefing"}"]
settled_count: 5
---

<!-- methods-settle:v1 -->

## 原理

RABBITT（Reconstruction of Attosecond harmonic Beating By Interference of Two-photon transitions）用阿秒脉冲串相邻高次谐波叠加弱红外场，通过吸收/受激辐射一个 IR 光子的双光子边带随 XUV-IR 延迟的干涉振荡重建谐波拍频，边带振荡相位按标准理论框架解析分解为 EWS 本征延迟 + 连续-连续跃迁延迟 τ_cc + 原子相位项 τ_A——本轮证据再次确认该边带振荡相位与原子延迟的关系式不仅是单通道延迟反演的标准框架，也是多通道光电离延迟提取的实验对应理论框架（氙 4d 亚层测量已据此分解出 Wigner 分量与连续-连续分量），测得光电离延迟非零、数十阿秒量级且脉冲光谱相位整形可主动偏移所测延迟，高谱分辨 RABBITT 可分辨 Cooper 极小附近快速相位结构并重建通道分辨延迟谱；另有证据表明该双光子边带干涉骨架可承载光场量子统计信息——量子光场下边带振荡相位中出现经典理论没有的光子统计项，而 Rainbow RABBITT 变体以连续谱阿秒脉冲 + IR 侧带干涉、把电子能量作为连续变量直接读出两光子振幅比与相位差，免除谐波调谐式波长扫描，直接给出共振区完整复振幅谱。

## 参数表

| 参数 | 数值 | 出处 |
| --- | --- | --- |
| 典型光电离时间延迟量级 | 数十阿秒（tens of attoseconds，非零） | paper:2026-2602.22137-spectral-phase-pulse-shaping-alters-photoionization-time |

## 适用边界

经典解读依赖弱 IR 微扰、光电离截面随频率平滑变化及经典光场假设，须经 EWS + τ_cc + τ_A 分解扣除连续-连续跃迁分量与原子/光场相位项方能分离本征 Wigner 延迟，且该分解式要求所测各通道边带相位可分离、多通道延迟提取时须逐一处理通道间相位贡献；当驱动光场具非经典光子统计时，边带振荡相位中出现经典理论缺失的光子统计项，仅用经典分解式反演延迟不再完备；截面剧变区（如 Cooper 极小附近）平滑假设失效、常规 RABBITT 受脉冲啁啾效应显著影响，需精细光子能量步进的高谱分辨测量方能分辨快速变化的相位结构；常规谐波式 RABBITT 的能量扫描依赖谐波/波长调谐、难以连续覆盖共振区，Rainbow RABBITT 以连续谱阿秒脉冲克服此局限（代价是需连续谱阿秒光源）；显著光谱相位整形（如三阶 Airy 型）仍会直接改变所测延迟与谱形，测量中须将本征电离动力学、光场相位整形贡献与光子统计贡献区分开。

## 代表作

- paper:2024-2403.13650-theory-of-attosecond-time-delays-in-multiphoton-multichannel
- paper:2025-2503.09459-attosecond-photoionization-delays-of-xenon-4d-subshell
- paper:2025-2505.04837-photoionization-time-delays-probe-electron-correlations
- paper:2026-2602.22137-spectral-phase-pulse-shaping-alters-photoionization-time
- paper:2026-doi-10-1103-qygr-6xcg-photon-statistics-time-delay-in-quantum-attosecond-photoelec
- paper:2026-doi-10-1088-1361-6455-ae68cc-continuous-rainbow-rabbitt-investigation-of-resonant-states

## 证据日志

- 2026-09-06｜r1｜回原文｜[paper:2026-2602.22137-spectral-phase-pulse-shaping-alters-photoionization-time] 阿秒光电离计时（streaking/RABBITT 类时间延迟测量）：以阿秒计时方案量化相位整形引入的延迟偏移，建立脉冲相位—电离时间的实验映射。
- 2026-09-06｜r2｜仅简报｜[paper:2025-2505.04837-photoionization-time-delays-probe-electron-correlations] 高谱分辨 RABBITT 阿秒干涉：以精细光子能量步进分辨 Cooper 最小附近快速变化的相位结构，直接重建 3s 通道时间延迟谱，是解决理论-实验分歧的实验关键。
- 2026-09-18｜r18｜仅简报｜[paper:2024-2403.13650-theory-of-attosecond-time-delays-in-multiphoton-multichannel] RABBITT 双光子干涉理论：给出侧带振荡相位到 EWS 延迟 + τ_cc + τ_A 的解析分解式，是实验延迟反演的标准框架。
- 2026-09-18｜r18｜仅简报｜[paper:2025-2503.09459-attosecond-photoionization-delays-of-xenon-4d-subshell] RABBITT相位复原：通过双光子边带振荡相位提取延迟，并分解出Wigner分量与连续-连续跃迁分量。
- 2026-09-18｜r19｜仅简报｜[paper:2026-doi-10-1103-qygr-6xcg-photon-statistics-time-delay-in-quantum-attosecond-photoelec] RABBIT（双光子边带干涉重建阿秒拍频）：作为承载光场量子统计信息的干涉骨架，边带振荡相位中出现经典理论没有的光子统计项。
- 2026-09-18｜r19｜仅简报｜[paper:2026-doi-10-1088-1361-6455-ae68cc-continuous-rainbow-rabbitt-investigation-of-resonant-states] Rainbow RABBITT（连续谱阿秒脉冲 + IR 侧带干涉）：以电子能量为连续变量读出两光子振幅比与相位差，免除谐波调谐式波长扫描，直接给出共振区完整复振幅谱
- 2026-09-27｜r43｜回原文｜[paper:2024-2403.13650-theory-of-attosecond-time-delays-in-multiphoton-multichannel] RABBITT双光子干涉理论：给出边带振荡相位与原子延迟的关系，是多通道延迟提取的实验对应框架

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

- [[2026-2602_22137-spectral-phase-pulse-shaping-alters-photoionization-time]]
- [[2403.13650]]
- [[2503.09459]]
- [[2505.04837]]
- [[2602.22137]]
- [[FROG]]
- [[Lewenstein模型]]
- [[三步模型]]
- [[光致电离时间延迟探测电子相关——Ar 3s Cooper 最小附近的阿秒干涉研究]]
- [[相位匹配]]
- [[高次谐波产生]]
<!-- /linsai-wikilinks -->

---
title: "First-principles electron-phonon scattering in real-time TDDFT"
type: "papers"
created: "2026-11-01T05:40:00Z"
updated: "2026-11-01T10:54:42Z"
tags: ["topic/TDDFT", "topic/电子声子耦合", "topic/计算方法"]
related: ["2607.17265", "TDDFT", "TDSE", "TDSE求解器", "固体高次谐波", "密度泛函微扰理论"]
source_raw: "2026-2607.17265-first-principles-electron-phonon-scattering-in-real-time-tdd.md"
growth_stage: "seedling"
confidence: 0.6
arxiv_id: "2607.17265"
authors: "Zhengwei Nie, Subhojit Pal, Marti Lüders, Alexander Buccheri, Hannes Hübener, Shunsuke A. Sato, Umberto De Giovannini"
year: "2026"
review_status: "pending"
digest_level: "abstract"
---

# First-principles electron-phonon scattering in real-time TDDFT

## 林赛的理解

我们的 RT-TDDFT/SBE 管线长期只有相干电子动力学，退相干靠唯象加宽硬塞；这篇把自能导出的碰撞积分（Born–Markov）塞进实时传播，让弛豫、退相干、时间分辨谱学都能在第一性原理层自洽出现——方法卡价值极高，直接是「计算设置」级别的可实施素材。

## 研究问题

如何在保持第一性原理精度的实时 TDDFT 中引入电子-声子散射（弛豫与退相干），使激光驱动固体的时间分辨谱学可预测？

## 研究背景

实时 TDDFT 给出激光驱动固体中相干电子动力学的第一性原理描述，但不含耗散通道：电子-声子散射导致的弛豫/退相干在原框架中缺失，长时动力学与有限温度谱学失真。

## 研究方法

耗散实时 TDDFT：自能导出的碰撞积分（Born–Markov 近似）嵌入实时传播；保留量子相干电子传播的同时引入 e-ph 散射通道；真实晶体材料的时间分辨光谱模拟。

## 主要发现与核心结论

框架可在真实材料中自洽模拟弛豫、退相干与时间分辨谱学：相干传播与散射耗散并存，避免了唯象展宽参数；适用于激光驱动固体的泵浦-探测类观测量。

## 潜在研究方向

超越 Born–Markov 的记忆效应；e-ph 与 e-e 散射联合；强场下的非平衡声子动力学。

## 与林赛研究的关联

- HHG 计算退相干修正：带间相干的 e-ph 退相干直接影响谐波相干性与平台结构——我们的 MoS₂/ZnO TDDFT 计算链可并入该碰撞积分。
- 方法卡候选：装置=计算框架、参数=碰撞积分构造、边界=Born–Markov 适用区。
- 与深读管线接口：has_fulltext 后按方法卡格式补参数表。

## 来源

- 蒸馏自摘要（abstract 级，arXiv 摘要补充，ZCode 消费）


## 研究方法（方法卡）
<!-- methods-backfill:v1 -->
**方法**：耗散实时 TDDFT：自能碰撞积分（Born–Markov）嵌入实时传播的第一性原理电子-声子散射

**原理**：在实时 TDDFT 中嵌入自能导出的碰撞积分（Born–Markov 近似），在保留量子相干电子传播的同时引入电子-声子散射通道——弛豫、退相干与时间分辨谱学在第一性原理层自洽出现，免除唯象展宽参数。

**适用边界**：Born–Markov 近似适用区（超越记忆效应为开放方向）；e-ph 与 e-e 散射联合、强场非平衡声子动力学未覆盖；摘要级，fulltext 到位后补碰撞积分构造参数。
**代表作**：Nie et al., First-principles electron-phonon scattering in real-time TDDFT, arXiv:2607.17265 (2026)
*方法卡回补 2026-11-01*

<!-- linsai-wikilinks -->
## 关联概念

- [[2607.17265]]
- [[TDDFT]]
- [[TDSE]]
- [[TDSE求解器]]
- [[固体高次谐波]]
- [[密度泛函微扰理论]]
<!-- /linsai-wikilinks -->

---
title: "rabi-oscillation"
type: "methods"
created: "2026-10-17T10:27:02Z"
updated: "2026-11-01T04:55:12Z"
tags: ["方法学", "#type/method"]
related: ["2603.19875", "DFT计算", "sbe-bloch-equations", "库仑关联对单层TMDC高次谐波生成的影响", "量子拍读出", "高次谐波产生", "高次谐波产生（HHG）"]
source_raw: ""
growth_stage: "seedling"
confidence: 0.5
updated_at: "2026-10-17T10:27:02Z"
settled_count: 1
aliases: ["Rabi oscillation", "Rabi frequency", "Rabi", "拉比振荡", "喇比振荡", "拉比频率"]
---

<!-- methods-settle:v1 -->

## 原理

拉比振荡指共振驱动下两耦合能级（如场-激子强耦合形成的缀饰态）间布居的相干周期性往返；在缀饰态图像中，该强耦合导致准能级劈裂与谱线展宽，可用来解释共振高次谐波产生（HHG）中的宽谱谐波结构。

## 参数表

**终极升级**（2026-11-01，canonical 要素，引用已核实/库内锚）：
Rabi 振荡：二能级系统在近共振驱动下的布居相干振荡，Rabi 频率 Ω_R = |d·E|/ℏ——相干操控（π 脉冲/π/2 脉冲）与量子拍读出的物理基础；强场 HHG 语境下对应带间布居的拉比动力学（SBE 的无阻尼极限）。

| Rabi 频率 | $Ω_R = |\mathbf{d}_{cv}·\mathbf{E}|/\hbar$ | [[sbe-bloch-equations]] |
| 脉冲面积 | 翻转条件 ∫Ω_R dt = π（π 脉冲） | [[DFT计算]] |
| 阻尼 | T₁/T₂ 进入后为阻尼拉比振荡 | [[sbe-bloch-equations]] |

✅ 布居操控设计、相干时间测量（Ramsey/拉比条纹）。
❌ 多能级体系需 avoided crossing 分析；强场非微扰区 Rabi 图像需 SBE 数值支撑。

- 库内锚：[[sbe-bloch-equations]]（SBE 无阻尼极限即拉比动力学）；[[DFT计算]]（偶极矩阵元来源）

## 适用边界

仅在强共振耦合且相干性保持（退相干/耗散较弱）的条件下适用，依赖少能级缀饰态近似；当耦合进入微扰区或多体库仑关联与退相干主导时，简单拉比/缀饰态图像失效，且全时域含时模拟成本高。

## 代表作

- 2026-2603.19875-influence-of-coulomb-correlations-on-high-harmonic-generatio

## 证据日志

- 2026-10-17｜r77｜仅简报｜[paper:2026-2603.19875-influence-of-coulomb-correlations-on-high-harmonic-generatio] 共振驱动的缀饰态/拉比振荡谱分析：用dressed-state图像解释共振HHG的谱线展宽与劈裂，将宽谱谐波归因于场-激子强耦合。

<!-- /methods-settle:v1 -->

<!-- linsai-wikilinks -->
## 关联概念

- [[2603.19875]]
- [[DFT计算]]
- [[sbe-bloch-equations]]
- [[库仑关联对单层TMDC高次谐波生成的影响]]
- [[量子拍读出]]
- [[高次谐波产生]]
- [[高次谐波产生（HHG）]]
<!-- /linsai-wikilinks -->

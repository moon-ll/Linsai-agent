---
title: "rabi-oscillation"
type: "methods"
created: "2026-10-17T10:27:02Z"
updated: "2026-12-14T10:17:24Z"
tags: ["方法学", "#type/method"]
related: ["2603.19875", "DFT计算", "sbe-bloch-equations", "库仑关联对单层TMDC高次谐波生成的影响", "量子拍读出", "高次谐波产生", "高次谐波产生（HHG）"]
source_raw: ""
growth_stage: "mature"
confidence: 0.5
updated_at: "2026-12-14T10:17:24Z"
settled_count: 3
aliases: ["Rabi oscillation", "Rabi frequency", "Rabi", "拉比振荡", "喇比振荡", "拉比频率"]
---

<!-- methods-settle:v1 -->

## 原理

拉比振荡指近共振强耦合下两能级/带间（或激子-腔光子）布居的相干周期性往返，耦合强度由 Ω_R = |d_cv·E|/ℏ 表征（腔强耦合情形由 anticrossing/Rabi 劈裂直接标定）；新证据显示亚辐射激子-极化激元通过 anticrossing 验证强耦合并延长相干寿命，将拉比相干从自由空间缀饰态推广到受限腔体系，且 T₂ 型退相干时间窗口依然支配 Floquet 带成带与失相。

## 参数表

| 参数 | 数值 | 出处 |
| --- | --- | --- |
| Rabi 频率 | Ω_R = |d_cv·E|/ℏ | sbe-bloch-equations |
| 脉冲面积（π 脉冲翻转条件） | ∫Ω_R dt = π | DFT计算 |
| 退相干时间 T₁/T₂（阻尼拉比振荡；T₂ 型退相干设定 Floquet 带成带-失相时间窗口） | T₁/T₂ 进入后为阻尼拉比振荡 | sbe-bloch-equations; paper:2024-2501.03798-build-up-and-dephasing-of-floquet-bloch-bands-on-subcycle-ti |
| 腔强耦合表征（anticrossing / Rabi 劈裂） | 以 anticrossing 观测验证强耦合，并对应延长的相干寿命 | paper:2026-2612.15919-subradiant-nanocavity-exciton-polaritons |

## 适用边界

仅当强共振耦合且缀饰态相干积累能在 T₂ 型退相干前的有限时间窗口内完成时适用；腔体系需以 anticrossing 确认强耦合区，弱耦合或退相干主导（多体库仑关联、微扰区）时失效，全时域含时模拟成本高。

## 代表作

- 2026-2603.19875-influence-of-coulomb-correlations-on-high-harmonic-generatio
- 2024-2501.03798-build-up-and-dephasing-of-floquet-bloch-bands-on-subcycle-ti
- 2026-2612.15919-subradiant-nanocavity-exciton-polaritons

## 证据日志

- 2026-10-17｜r77｜仅简报｜[paper:2026-2603.19875-influence-of-coulomb-correlations-on-high-harmonic-generatio] 共振驱动的缀饰态/拉比振荡谱分析：用dressed-state图像解释共振HHG的谱线展宽与劈裂，将宽谱谐波归因于场-激子强耦合。
- 2026-11-01｜r112｜仅简报｜[paper:2024-2501.03798-build-up-and-dephasing-of-floquet-bloch-bands-on-subcycle-ti] 缀饰态/Rabi 相干图像的时域检验：把成带时间与缀饰态相干积累、失相与 T2 型退相干时间直接联系起来，给出 Floquet 工程的时间窗口约束。
- 2026-12-14｜r1｜仅简报｜[paper:2026-2612.15919-subradiant-nanocavity-exciton-polaritons] 激子-极化激元强耦合表征（ anticrossing / Rabi 劈裂）：用于验证亚辐射极化激元的强耦合及其延长的相干寿命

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

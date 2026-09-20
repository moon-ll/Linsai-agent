---
title: "少周期脉冲CEP门控实验"
type: "methods"
created: "2026-09-05T06:01:33Z"
updated: "2026-09-19T16:39:12Z"
tags: []
related: ["2407.05937", "CEP门控", "三步模型", "相位匹配", "相对论等离子体镜面"]
source_raw: ""
growth_stage: "growing"
confidence: 0.5
source_reliability: "reliable"
sources: ["{"title": "briefing-research_briefing_2026-06-08.md", "source_type": "briefing"}"]
updated_at: "2026-09-19T16:39:12Z"
settled_count: 2
aliases: ["few-cycle CEP gating", "CEP gating", "few-cycle pulse", "少周期", "CEP 门控"]
---

<!-- methods-settle:v1 -->

## 原理

少周期脉冲的电场波形由载波包络相位（CEP）唯一决定，通过CEP锁定与门控可选通特定半周期的强场发射，实现孤立阿秒脉冲的产生与表征；结合中红外少周期驱动，利用截止能量随驱动波长平方上移的标度可将相干高次谐波推至碳K边以上的水窗波段；新证据进一步表明，少周期泵浦-探测脉冲对（6-fs pulse pairs）可通过延迟扫描控制电离发生时刻的核拉伸几何，把分子增强电离窗口在时间上选通并与其他电离通道区分开，将少周期门控从阿秒脉冲产生拓展至分子核动力学电子谱测量。

## 参数表

| 参数 | 数值 | 出处 |
| --- | --- | --- |
| HHG截止能量随驱动波长的标度指数 | 2（无量纲，E_cutoff ∝ λ²） | paper:2024-2407.05937-generation-and-characterization-of-isolated-attosecond-pulse |
| 泵浦-探测脉冲对脉宽 | 6 fs | paper:2026-260527612-electron-spectra-from-strong-field-enhanced-i |

## 适用边界

CEP门控与延迟选通均仅在少周期（数个光学周期，如6-fs量级）脉冲下有效，脉宽较长时波形对CEP及延迟时间分辨不再敏感；λ²截止上移是三步模型近似下的单原子标度，实际受电离势、电离饱和与宏观相位匹配限制；增强电离的延迟门控还依赖核波包拉伸动力学（须存在可被泵浦激发的拉伸运动）且需泵浦-探测延迟稳定扫描，少周期CEP稳定中红外光源与水窗表征的成本与复杂度较高。

## 代表作

- paper:2024-2407.05937-generation-and-characterization-of-isolated-attosecond-pulse
- paper:2026-260527612-electron-spectra-from-strong-field-enhanced-i

## 证据日志

- 2026-09-18｜r18｜仅简报｜[paper:2024-2407.05937-generation-and-characterization-of-isolated-attosecond-pulse] 中红外少周期驱动高次谐波：利用截止能量随驱动波长平方上移，把相干辐射推至碳K边以上的水窗波段。
- 2026-09-19｜r25｜仅简报｜[paper:2026-260527612-electron-spectra-from-strong-field-enhanced-i] 少周期泵浦-探测脉冲对（6-fs pulse pairs）：通过延迟扫描控制电离发生时的核拉伸几何，把增强电离窗口在时间上选通并与其他电离通道区分开。

<!-- /methods-settle:v1 -->

使用sub-1.5-cycle、CEP门控激光脉冲在kHz重频下驱动相对论等离子体镜面，实现XUV连续谱产生与电子束attosecond控制；CEP稳定性约380 mrad rms、可持续约1小时。

<!-- linsai-wikilinks -->
## 关联概念

- [[2407.05937]]
- [[CEP门控]]
- [[三步模型]]
- [[相位匹配]]
- [[相对论等离子体镜面]]
<!-- /linsai-wikilinks -->

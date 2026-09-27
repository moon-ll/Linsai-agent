---
title: "少周期脉冲CEP门控实验"
type: "methods"
created: "2026-09-05T06:01:33Z"
updated: "2026-09-27T04:59:26Z"
tags: []
related: ["2407.05937", "CEP门控", "三步模型", "波形控制", "相位匹配", "相对论等离子体镜面"]
source_raw: ""
growth_stage: "mature"
confidence: 0.6
source_reliability: "reliable"
sources: ["{"title": "briefing-research_briefing_2026-06-08.md", "source_type": "briefing"}"]
updated_at: "2026-09-27T03:06:27Z"
settled_count: 4
aliases: ["few-cycle CEP gating", "CEP gating", "few-cycle pulse", "少周期", "CEP 门控"]
---

<!-- methods-settle:v1 -->

## 原理

少周期脉冲的电场波形由载波包络相位（CEP）唯一决定，通过CEP锁定与门控可选通特定半周期的强场发射，实现孤立阿秒脉冲（IAP）的产生；结合中红外少周期驱动，利用U_p∝Iλ²的截止能量标度可将相干高次谐波推至碳K边以上的水窗波段（IAP脉宽可达数十阿秒量级）；6-fs泵浦-探测脉冲对可经延迟扫描选通分子增强电离窗口，将少周期门控拓展至核动力学电子谱测量；延时少周期强IR激光扰动HHG形成的streaking谱可实现全光学表征——既能重构带光谱极小、约π相位跳变及劈裂时间轮廓的整形IAP的谱相位，也能单独从streaking谱反演IR激光的CEP乃至高次谐波相位；新证据进一步表明，少周期中红外强场的偏振整形（椭圆率/螺旋度连续调控）可把驱动场偏振态本身作为谷极化的定量控制旋钮（区别于依赖共振圆偏振激发的传统方案），把少周期场波形控制从CEP时间维度拓展到偏振维度及谷电子学应用。

## 参数表

| 参数 | 数值 | 出处 |
| --- | --- | --- |
| HHG截止能量随驱动波长的标度指数 | 2（无量纲，E_cutoff ∝ λ²，U_p ∝ Iλ²） | paper:2024-2407.05937-generation-and-characterization-of-isolated-attosecond-pulse |
| 泵浦-探测脉冲对脉宽 | 6 fs | paper:2026-260527612-electron-spectra-from-strong-field-enhanced-i |
| HHG streaking用IR激光波长 | 800 nm | paper:2023-2309.02647-extension-of-all-optical-reconstruction-method-for-isolated |
| IR激光脉宽（FWHM） | 5 fs | paper:2023-2309.02647-extension-of-all-optical-reconstruction-method-for-isolated |
| IR激光峰值强度 | 2.5 × 10^14 W/cm² | paper:2023-2309.02647-extension-of-all-optical-reconstruction-method-for-isolated |
| 整形IAP峰值强度 | 2.5 × 10^11 W/cm² | paper:2023-2309.02647-extension-of-all-optical-reconstruction-method-for-isolated |
| 整形IAP光谱极小中心能量 | 60 eV | paper:2023-2309.02647-extension-of-all-optical-reconstruction-method-for-isolated |
| 光谱极小附近相位跳变 | 约 π（rad） | paper:2023-2309.02647-extension-of-all-optical-reconstruction-method-for-isolated |

## 适用边界

CEP门控与延迟选通仅在少周期（约5–6 fs量级）脉冲下有效，脉宽较长时波形对CEP及延迟时间分辨不再敏感；λ²（U_p∝Iλ²）截止上移是三步模型近似下的单原子标度，实际受电离势、电离饱和与宏观相位匹配限制；全光学streaking重构依赖EQRS/SFA模型描述IAP与延时IR的相互作用，整形IAP谱相位重构需已知光谱极小/结构极小等特征且CEP与延迟稳定可控；增强电离的延迟门控依赖核波包拉伸动力学；偏振整形谷极化控制属非共振强场方案，定量效果依赖椭圆率/螺旋度与场强的协同调控（本轮仅文献简报、无原文数值，定量参数待核）；少周期CEP稳定中红外光源与水窗表征的成本与复杂度较高。

## 代表作

- paper:2024-2407.05937-generation-and-characterization-of-isolated-attosecond-pulse
- paper:2026-260527612-electron-spectra-from-strong-field-enhanced-i
- paper:2023-2309.02647-extension-of-all-optical-reconstruction-method-for-isolated
- paper:2022-2209.04928-polarization-shaped-strong-field-control-over-valley-polariz

## 证据日志

- 2026-09-18｜r18｜仅简报｜[paper:2024-2407.05937-generation-and-characterization-of-isolated-attosecond-pulse] 中红外少周期驱动高次谐波：利用截止能量随驱动波长平方上移，把相干辐射推至碳K边以上的水窗波段。
- 2026-09-19｜r25｜仅简报｜[paper:2026-260527612-electron-spectra-from-strong-field-enhanced-i] 少周期泵浦-探测脉冲对（6-fs pulse pairs）：通过延迟扫描控制电离发生时的核拉伸几何，把增强电离窗口在时间上选通并与其他电离通道区分开。
- 2026-09-26｜r41｜回原文｜[paper:2024-2407.05937-generation-and-characterization-of-isolated-attosecond-pulse] 中红外少周期驱动高次谐波（HHG）：利用 U_p∝Iλ² 的截止标度把连续谱推到碳K边以上，给出水窗下边界阿秒源的可行参数窗口。
- 2026-09-26｜r41｜回原文｜[paper:2023-2309.02647-extension-of-all-optical-reconstruction-method-for-isolated] 孤立阿秒脉冲产生（少周期驱动+门控方案）：提供待表征的超连续谱/孤立阿秒脉冲源，是方法验证的对象。
- 2026-09-27｜r42｜回原文｜[paper:2022-2209.04928-polarization-shaped-strong-field-control-over-valley-polariz] 少周期中红外强场偏振整形（椭圆率/螺旋度连续调控）：把驱动场偏振态本身作为谷极化的定量控制旋钮，区别于依赖共振圆偏振激发的传统方案。

<!-- /methods-settle:v1 -->

使用sub-1.5-cycle、CEP门控激光脉冲在kHz重频下驱动相对论等离子体镜面，实现XUV连续谱产生与电子束attosecond控制；CEP稳定性约380 mrad rms、可持续约1小时。

<!-- linsai-wikilinks -->
## 关联概念

- [[2407.05937]]
- [[CEP门控]]
- [[三步模型]]
- [[波形控制]]
- [[相位匹配]]
- [[相对论等离子体镜面]]
<!-- /linsai-wikilinks -->

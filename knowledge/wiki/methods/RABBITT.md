---
title: "RABBITT"
type: "methods"
created: "2026-06-17T12:40:33Z"
updated: "2026-11-29T01:02:39Z"
tags: ["表征方法", "阿秒", "干涉", "type/method", "topic/HHG", "status/mature"]
related: ["2024-2407_14160-angular-momentum-dependence-in-multiphoton-ionization-and-at", "2025-2502_08811-continuous-rainbow-rabbitt-investigation-of-resonant-states", "2025-2506_07445-circular-rabbitt-goes-under-threshold", "2026-2602_22137-spectral-phase-pulse-shaping-alters-photoionization-time", "2403.13650", "2407.09662", "2407.14160", "2502.08811", "2503.09459", "2505.04837", "2506.07445", "2602.22137", "2609.37838", "2610.31187", "Continuum-continuum 跃迁振幅的解析表达（含角动量依赖）—— Ji", "FROG", "Han & Wörner (2024)", "Lewenstein模型", "RABBIT", "TDSE", "Ueda", "rainbow-RABBITT", "三步模型", "光致电离时间延迟探测电子相关——Ar 3s Cooper 最小附近的阿秒干涉研究", "基于光电子干涉的阿秒光场纠缠认证", "孤立阿秒脉冲", "相位匹配", "阿秒脉冲串", "高次谐波产生"]
source_raw: ""
growth_stage: "mature"
confidence: 0.9
aliases: ["reconstruction-of-attosecond-beating", "重建阿秒拍频干涉"]
updated_at: "2026-11-29T01:02:39Z"
merged_from: ["wiki/concepts/RABBITT.md"]
source_reliability: "reliable"
sources: ["[\"{\"title\": \"briefing-research_briefing_2026-06-08.md\", "\"source_type\": \"briefing\"}\"]", "{"title": "briefing-research_briefing_2026-06-08.md", "source_type": "briefing"}"]
settled_count: 18
---

<!-- methods-settle:v1 -->

## 原理

RABBITT以阿秒脉冲串相邻奇次谐波与弱红外场的两路径边带干涉重建2ω拍频，并用τ_a≈τ_W+τ_cc及必要的通道、角动量、耦合和永久偶极修正提取原子、多通道或分波光电离延迟以及双光子跃迁矩阵元的复相位与振幅；其应用已扩展至多边带与高阶路径、圆偏振、连续rainbow、量子统计和关联测量，最新路线图还表明，相位敏感侧带或干涉反演可恢复光场波形与跃迁偶极相位，扩展传统条纹技术可获取的信息。

## 参数表

| 参数 | 数值 | 出处 |
| --- | --- | --- |
| 典型光电离时间延迟量级 | 数十阿秒（tens of attoseconds，非零） | paper:2026-2602.22137-spectral-phase-pulse-shaping-alters-photoionization-time |
| 相干主驱动波长 | 800 nm | arXiv:2609.37838 |
| 主驱动峰值强度 | 1×10^14 W/cm² | arXiv:2609.37838 |
| TMBSV信号模光子能量（≈0.58 ω_p） | 0.9 eV | arXiv:2609.37838 |
| TMBSV闲置模光子能量（≈0.40 ω_p） | 0.62 eV | arXiv:2609.37838 |
| 泵浦有效和频ω_s+ω_i=ω_p,eff | ≈1.52 eV | arXiv:2609.37838 |
| 偶次谐波干涉读出振荡频率 | 2ω_p | arXiv:2609.37838 |
| 分数谐波振幅关联带宽 | ≈20 eV | arXiv:2609.37838 |
| 涨落至场寂静转变时标 | 30 as | arXiv:2609.37838 |
| IR光子频率 | 6.09 eV（~200 nm波段） | paper:2025-2506.07445-circular-rabbitt-goes-under-threshold |
| 阈值附近Cooper型极小深度（Xe 4d，CR比值） | ~0.01量级 | paper:2025-2506.07445-circular-rabbitt-goes-under-threshold |
| 边带调制相位测量精度 | 数十毫弧度（数阿秒） | paper:2026-2603.15293-breakdown-of-the-isotropic-asymptotic-approximation-in-two-c |

## 适用边界

经典解读仍要求弱IR微扰、近似平滑的截面和可分辨的两路径边带；多边带或高阶路径、光谱重叠、Cooper极小附近的剧变、量子光子统计以及各向同性渐近CC公式在数十毫弧度精度下的系统偏差均限制标准反演，而光场波形与跃迁偶极相位的扩展恢复还要求有效的相位敏感边带或干涉信息，并须区分脉冲谱相位整形的贡献。

## 代表作

- paper:2019-1907.13605-a-new-method-for-measuring-angle-resolved-phases-in-photoemi
- paper:2020-2005.12654-angle-resolved-time-delays-for-shake-up-ionization-of-helium
- paper:2020-2011.02989-decomposition-of-the-transition-phase-in-multi-sideband-sche
- paper:2021-2109.01581-attosecond-dynamics-of-multi-channel-single-photon-ionizatio
- paper:2022-2211.02769-attosecond-metrology-in-circular-polarization
- paper:2024-2403.13650-theory-of-attosecond-time-delays-in-multiphoton-multichannel
- paper:2024-2407.09662-analytical-expression-for-continuum-continuum-transition-amp
- paper:2024-2407.14160-angular-momentum-dependence-in-multiphoton-ionization-and-at

## 证据日志

- 2026-09-06｜r1｜回原文｜[paper:2026-2602.22137-spectral-phase-pulse-shaping-alters-photoionization-time] 阿秒光电离计时（streaking/RABBITT 类时间延迟测量）：以阿秒计时方案量化相位整形引入的延迟偏移，建立脉冲相位—电离时间的实验映射。
- 2026-09-06｜r2｜仅简报｜[paper:2025-2505.04837-photoionization-time-delays-probe-electron-correlations] 高谱分辨 RABBITT 阿秒干涉：以精细光子能量步进分辨 Cooper 最小附近快速变化的相位结构，直接重建 3s 通道时间延迟谱，是解决理论-实验分歧的实验关键。
- 2026-09-18｜r18｜仅简报｜[paper:2024-2403.13650-theory-of-attosecond-time-delays-in-multiphoton-multichannel] RABBITT 双光子干涉理论：给出侧带振荡相位到 EWS 延迟 + τ_cc + τ_A 的解析分解式，是实验延迟反演的标准框架。
- 2026-09-18｜r18｜仅简报｜[paper:2025-2503.09459-attosecond-photoionization-delays-of-xenon-4d-subshell] RABBITT相位复原：通过双光子边带振荡相位提取延迟，并分解出Wigner分量与连续-连续跃迁分量。
- 2026-09-18｜r19｜仅简报｜[paper:2026-doi-10-1103-qygr-6xcg-photon-statistics-time-delay-in-quantum-attosecond-photoelec] RABBIT（双光子边带干涉重建阿秒拍频）：作为承载光场量子统计信息的干涉骨架，边带振荡相位中出现经典理论没有的光子统计项。
- 2026-09-18｜r19｜仅简报｜[paper:2026-doi-10-1088-1361-6455-ae68cc-continuous-rainbow-rabbitt-investigation-of-resonant-states] Rainbow RABBITT（连续谱阿秒脉冲 + IR 侧带干涉）：以电子能量为连续变量读出两光子振幅比与相位差，免除谐波调谐式波长扫描，直接给出共振区完整复振幅谱
- 2026-09-27｜r43｜回原文｜[paper:2024-2403.13650-theory-of-attosecond-time-delays-in-multiphoton-multichannel] RABBITT双光子干涉理论：给出边带振荡相位与原子延迟的关系，是多通道延迟提取的实验对应框架
- 2026-10-02｜r47｜仅简报｜[paper:2024-2407.09662-analytical-expression-for-continuum-continuum-transition-amp] 双光子跃迁矩阵元 / cc相位提取（RABBITT框架）：将cc振幅应用于XUV+IR双光子干涉路径，分离出进入时延提取的原子相位项，给出可移植的定标公式。
- 2026-10-03｜r53｜回原文｜[paper:2025-2502.08811-continuous-rainbow-rabbitt-investigation-of-resonant-states] Rainbow RABBITT（连续能量边带干涉）：用宽带 XUV+IR 使边带相位随电子能量连续读出，实现优于谐波间距限制的高能量分辨共振扫描。
- 2026-10-03｜r53｜回原文｜[paper:2025-2506.07445-circular-rabbitt-goes-under-threshold] 圆偏振 RABBITT（cuRABBITT）：利用圆偏振谐波串+圆偏振 IR 的共旋/反旋双路径干涉，直接、模型无关地提取磁量子数分辨的双光子电离幅值与相对相位。
- 2026-10-11｜r70｜仅简报｜[paper:2025-2405.06275-quantitative-uncertainty-analysis-of-extracting-attosecond-d] RABBIT（双光子干涉重建阿秒拍频）：本文针对其光谱重叠情形建立了时延提取不确定度的定量分析框架。
- 2026-10-17｜r78｜仅简报｜[paper:2020-2011.02989-decomposition-of-the-transition-phase-in-multi-sideband-sche] RABBITT阿秒干涉计量：提供从边带拍频相位提取时延的标准框架，本文将其推广到多边带/高阶路径共存的情形。
- 2026-10-24｜r91｜回原文｜[paper:2024-2407.14160-angular-momentum-dependence-in-multiphoton-ionization-and-at] RABBITT 双光子干涉计量（阿秒脉冲串+红外弱场）：通过边带相位振荡提取角度/通道分辨的时间延迟，为分波延迟差的理论预测提供实验验证。
- 2026-10-24｜r91｜仅简报｜[paper:2019-1907.13605-a-new-method-for-measuring-angle-resolved-phases-in-photoemi] 类 RABBITT 侧带干涉的对比框架：与 RABBITT 型阿秒干涉同属两路径相位灵敏测量，但此处以 ω/2ω 直通干涉替代高次谐波梳，适配 FEL 相位控制。
- 2026-10-24｜r91｜仅简报｜[paper:2020-2005.12654-angle-resolved-time-delays-for-shake-up-ionization-of-helium] RABBITT（阿秒脉冲串 + 弱 IR）模拟：通过边带相位随 XUV-IR 延迟的振荡提取角分辨双光子时间延迟。
- 2026-10-31｜r105｜仅简报｜[paper:2026-2609.37838-attosecond-correlation-interferometry] 阿秒脉冲串双光子干涉（RABBITT 型边带干涉）：相邻谐波的两条上转换路径干涉充当阿秒时间分辨的相关器，把模式间关联映射到边带强度/相位涨落。
- 2026-10-31｜r105｜仅简报｜[paper:2022-2211.02769-attosecond-metrology-in-circular-polarization] 圆偏振阿秒干涉术（circular RABBITT）：将边带相位测量推广到圆偏振几何，分螺旋度通道提取相位，实现圆偏振阿秒脉冲的相位与含时偏振态重构。
- 2026-11-01｜r112｜回原文｜[paper:2025-2502.08811-continuous-rainbow-rabbitt-investigation-of-resonant-states] 连续 rainbow RABBITT（XUV 超连续 + 弱 IR 探测）：以连续能量取谱替代离散边带，实现对共振 Fano 剖型及其相位结构的逐点连续测绘。
- 2026-11-01｜r113｜回原文｜[paper:2025-2506.07445-circular-rabbitt-goes-under-threshold] 圆偏振 RABBITT（cuRABBITT）：利用螺旋度选择的双光子跃迁干涉直接提取电离幅值与分波相对相位，把 RABBITT 相位计量从阈上拓展到阈下谐波。
- 2026-11-01｜r113｜回原文｜[paper:2025-2506.07445-circular-rabbitt-goes-under-threshold] 彩虹宽带光谱分析（rainbow RABBITT）：宽带谐波使每个电子动能对应唯一谐波对组合，从能量分辨谱而非延迟扫描中解出幅值与相位，规避阈下边带缺失问题。
- 2026-11-08｜r127｜仅简报｜[paper:2026-2610.31187-entanglement-certification-of-attosecond-light-fields-with-p] 光电子干涉-关联函数映射（RABBITT 型边带）：证明边带两光子跃迁幅度正比于场算符关联函数，把延迟扫描的电子能谱转化为光学关联测量
- 2026-11-15｜r138｜仅简报｜[paper:2021-2109.01581-attosecond-dynamics-of-multi-channel-single-photon-ionizatio] RABBITT 双光子阿秒干涉：通过边带产额随 XUV-IR 延时的 2ω 振荡相位，提取两光子跃迁矩阵元的复数相位与振幅，实现通道分辨的完整表征。
- 2026-11-15｜r139｜仅简报｜[paper:2026-2603.15293-breakdown-of-the-isotropic-asymptotic-approximation-in-two-c] 双色光电离边带干涉（RABBITT类）相位测量：在数十毫弧度（数阿秒）精度上测量边带调制相位，量化普适CC公式的系统偏差。
- 2026-11-20｜r1｜仅简报｜[paper:2026-2610.31187-entanglement-certification-of-attosecond-light-fie] 光电子干涉谱学（RABBITT型边带干涉）：将阿秒XUV光场的量子纠缠信息编码进光电子干涉条纹，实现不可见XUV量子态的可测认证。
- 2026-11-29｜r1｜回原文｜[paper:2026-2604.15085-roadmap-on-attosecond-science] RABBITT与相位敏感反演：通过侧带或干涉结构恢复光电场波形与跃迁偶极相位，扩展传统条纹技术可获取的信息。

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



---

来源明确列出该方法名称，但未在所给节选中说明其配置、数据重建方式或结果。

<!-- linsai-wikilinks -->
## 关联概念

- [[2024-2407_14160-angular-momentum-dependence-in-multiphoton-ionization-and-at]]
- [[2025-2502_08811-continuous-rainbow-rabbitt-investigation-of-resonant-states]]
- [[2025-2506_07445-circular-rabbitt-goes-under-threshold]]
- [[2026-2602_22137-spectral-phase-pulse-shaping-alters-photoionization-time]]
- [[2403.13650]]
- [[2407.09662]]
- [[2407.14160]]
- [[2502.08811]]
- [[2503.09459]]
- [[2505.04837]]
- [[2506.07445]]
- [[2602.22137]]
- [[2609.37838]]
- [[2610.31187]]
- [[Continuum-continuum 跃迁振幅的解析表达（含角动量依赖）—— Ji]]
- [[FROG]]
- [[Han & Wörner (2024)]]
- [[Lewenstein模型]]
- [[RABBIT]]
- [[TDSE]]
- [[Ueda]]
- [[rainbow-RABBITT]]
- [[三步模型]]
- [[光致电离时间延迟探测电子相关——Ar 3s Cooper 最小附近的阿秒干涉研究]]
- [[基于光电子干涉的阿秒光场纠缠认证]]
- [[孤立阿秒脉冲]]
- [[相位匹配]]
- [[阿秒脉冲串]]
- [[高次谐波产生]]
<!-- /linsai-wikilinks -->

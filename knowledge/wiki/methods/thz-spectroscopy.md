---
title: "thz-spectroscopy"
type: "methods"
created: "2026-09-26T10:20:49Z"
updated: "2026-11-03T04:55:38Z"
tags: ["方法学", "#type/method"]
related: ["2604.13429", "2610.11126", "Han", "arXivID"]
source_raw: ""
growth_stage: "mature"
confidence: 0.6
updated_at: "2026-09-26T10:20:49Z"
settled_count: 1
aliases: ["THz spectroscopy", "terahertz spectroscopy", "THz probe", "THz detection", "THz field", "太赫兹谱", "太赫兹光谱", "太赫兹探测"]
---

<!-- methods-settle:v1 -->

## 原理

THz spectroscopy uses ultrashort strong-field THz pulses to resonantly excite infrared-active phonons for time-resolved detection of lattice/magnetic low-energy dynamics; two-dimensional THz spectroscopy (2D THz spectroscopy) further maps diagonal peaks and cross peaks in the excitation–detection frequency two-dimensional map, distinguishing linear phonon responses from nonlinear coupling channels such as phonon–phonon and phonon–magnetic order—as in FePS3, revealing that an IR-active phonon nonlinearly displaces the Raman-active phonon at 3.27 THz, thereby inducing a two-phonon ionic mechanism of metastable net magnetization.

## 参数表

| 参数 | 数值 | 出处 |
| --- | --- | --- |
| Raman-active phonon mode frequency of FePS3 (ΩR) | 3.27 THz | arXiv:2510.16993 |

**库内方法卡回补参数**（2026-11-01，[[arXivID]] 均可验证）：
| LiNbO3倾斜波前源带宽 | 0.1–1 THz（宽带单周期） | [[2610.11126]] |
| 有机晶体DSTMS/DAST覆盖 | 1–10 THz，场强达MV/cm | [[2610.11126]] |
| GaSe差频可调范围 | 10–100 THz | [[2610.11126]] |
| SECUF双强场THz源参数 | 3–20 THz可调，TW级峰值功率 | [[2610.11126]] |
| 驱动THz脉冲中心频率 | ~1 THz | [[2604.13429]] |
| 驱动脉冲带宽 | 0.3–2.5 THz | [[2604.13429]] |
| B₁ᵤ 红外活性声子频率 ω_IR | ~1.17 THz（沿c轴驱动） | [[2604.13429]] |
| 交叉耦合声子模式 Q_S 频率 | ~1.68 THz | [[2604.13429]] |
| 谐波峰位（2/3/4ω_IR） | 2.34 / 3.51 / 4.68 THz | [[2604.13429]] |
| 和频边带（2ω_IR+ω_S，三阶交叉耦合） | 4.02 THz | [[2604.13429]] |
<!-- src:2610.11126 -->
<!-- src:2604.13429 -->

## 适用边界

Coherent control requires the target mode to be infrared-active, minimally disturbing to the electronic subsystem and capable of being resonantly driven by shaped THz pulse sequences (e.g., double-pulse schemes), and requiring sufficiently strong nonlinear coupling with Raman-active modes; conventional Raman processes proportional to the square of the light field cannot achieve deterministic control of magnetic order on timescales far beyond pulse duration.

## 代表作

- arXiv:2510.16993

## 证据日志

- 2026-09-26｜r37｜回原文｜[paper:2025-2510.16993-coherent-terahertz-control-of-metastable-magnetization-in-fe] 二维太赫兹光谱（2D THz spectroscopy）：以激发-探测频率二维映射中的对角峰与交叉峰，把线性声子响应与声子-声子、声子-磁序的非线性耦合通道逐一分辨开。

<!-- /methods-settle:v1 -->

<!-- linsai-wikilinks -->
## 关联概念

- [[2604.13429]]
- [[2610.11126]]
- [[Han]]
- [[arXivID]]
<!-- /linsai-wikilinks -->

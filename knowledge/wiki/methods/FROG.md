---
title: "FROG"
type: "methods"
created: "2026-06-17T12:40:33Z"
updated: "2026-11-01T09:00:00Z"
tags: ["表征方法", "阿秒", "频率分辨", "type/method", "topic/HHG", "status/mature"]
related: ["2104.07687", "2312.14174", "2410.10189", "One decade of quantum optimal control in the chopped random basis：CRAB量子最优控制十年综述", "RABBIT", "RABBITT", "孤立阿秒脉冲"]
source_raw: ""
growth_stage: "mature"
confidence: 0.9
aliases: ["FROG-CRAB", "frequency-resolved-optical-gating", "频率分辨光学门控"]
updated_at: "2026-10-17T06:44:51Z"
settled_count: 6
---

<!-- methods-settle:v1 -->

## 原理

FROG 通过测量频率分辨的门控痕迹（自相关迹或激光辅助光电子条纹谱）并以 FROG-CRAB/VTG-FROG 类迭代相位检索同时反演脉冲的时间包络与相位，可扩展至软X射线连续谱重建时域形状与啁啾并提取光电发射时延（能量分辨时延需 rainbow 类扩展，宽带/快变谱相位下迭代重构病态、仅给带宽平均延迟）；新证据进一步表明同名异义的 CRAB 最优控制算法以少量随机基函数构成变分随机基对控制场降维参数化，使无梯度优化在高维控制空间仍然可行，可直接移植到强场脉冲波形设计，Group-CRAB 多智能体并行共识搜索还显著增强对噪声、漂移与局部极值的鲁棒性，与 FROG 的表征端互补，可构成强场脉冲的设计—测量闭环。

## 参数表

**canonical 升级**（2026-11-01，教科书级方法要素，引用已核实）：
FROG（频率分辨光学门）通过把待测脉冲与已知延迟门脉冲在非线性介质中混频，记录谱分辨的门控信号 FROG trace I(Ω,τ)，再用相位恢复算法（广义投影）同时反演脉冲强度与相位——是超短脉冲完整时域表征的基准方法。

| 要素 | 内容 | 出处 |
| --- | --- | --- |
| 反演问题 | 二维相位恢复（trace 与脉冲谱的联合约束） | [1] |
| 算法核心 | 广义投影 + 梯度下降，收敛到物理一致解 | [1] |
| 变体 | PG-FROG / SHG-FROG / XFROG（门类型不同） | [1] |

✅ 飞秒-亚皮秒脉冲完整表征；可校验 HHG 驱动脉宽/啁啾。
❌ 阿秒区需改用条纹/RABBITT（电离门控太弱）；trace 采样不足时相位恢复存在多解风险。

- R. Trebino, D. J. Kane, "Using phase retrieval to measure the intensity and phase of ultrashort pulses: frequency-resolved optical gating," IEEE J. Quantum Electron. 29, 571–579 (1993). https://doi.org/10.1109/3.199311

## 适用边界

标准 FROG-CRAB 反演依赖中心动量近似与迭代收敛性：通道混合、脉冲啁啾与库仑-激光耦合（CLC）下提取的时延/相位相对真值存在系统性偏差，宽带/快变谱相位重构病态、仅给带宽平均延迟，完整包络-相位-啁啾重建还需条纹径迹足够信噪比与充分延时采样；且 CRAB 最优控制（以少量随机基函数降维、支持高维空间无梯度优化的优化器，其降维可行性与抗噪/抗漂移结论均来自量子控制场景）与 FROG-CRAB 相位检索仅为缩写撞名，前者的优化可行性不可直接外推到后者的病态反演问题。

## 代表作

- arXiv:2312.14174
- arXiv:2410.10189
- arXiv:2407.05937
- arXiv:2403.05073
- arXiv:2104.07687
- arXiv:2205.15574
- Kane & Trebino, IEEE J. Quantum Electron. 29, 571 (1993)
- Mairesse & Quéré, Phys. Rev. A 71, 011401(R) (2005)

## 证据日志

- 2026-09-18｜r18｜仅简报｜[paper:2023-2312.14174-evaluating-the-accuracy-of-attosecond-streaking-time-delay-m] 条纹谱延迟反演（FROG-CRAB 类相位重建）：本文检验标准反演算法在多通道/啁啾/CLC 存在时提取延迟相对真值的偏差。
- 2026-09-18｜r18｜仅简报｜[paper:2024-2410.10189-complete-temporal-characterization-of-isolating-water-window] 完整相位检索重建（FROG-CRAB / VTG-FROG 类算法）：从条纹径迹同时反演脉冲时间包络与相位，给出完整时间表征而非仅脉宽下限。
- 2026-09-26｜r41｜回原文｜[paper:2024-2407.05937-generation-and-characterization-of-isolated-attosecond-pulse] 条纹迹时域重建（FROG-CRAB/类Volkov反演）：从条纹迹反演软X射线连续谱的时域形状与啁啾，给出脉宽的定量结论。
- 2026-09-27｜r42｜回原文｜[paper:2023-2312.14174-evaluating-the-accuracy-of-attosecond-streaking-time-delay-m] FROG-CRAB相位检索：标准条纹谱反演算法，其在通道混合、啁啾与CLC下的失效边界被定量表征。
- 2026-10-03｜r51｜仅简报｜[paper:2026-2403.05073-rainbow-retrieval-of-atomic-time-delays-in-attosecond-streak] FROG-CRAB相位重构：作为对照基线：迭代重构对宽带/快变相位病态，只能给出带宽平均延迟，凸显rainbow方法优势。
- 2026-10-17｜r75｜仅简报｜[paper:2021-2104.07687-one-decade-of-quantum-optimal-control-in-the-chopped-random] CRAB最优控制算法：截断随机傅里叶基参数化控制场实现降维优化，可直接移植到强场脉冲波形设计问题。
- 2026-10-17｜r75｜仅简报｜[paper:2021-2104.07687-one-decade-of-quantum-optimal-control-in-the-chopped-random] Group-CRAB多智能体协同优化：多优化器并行共识搜索，显著增强对噪声、漂移和局部极值的鲁棒性。
- 2026-10-17｜r76｜仅简报｜[paper:2022-2205.15574-quantum-optimal-control-practical-aspects-and-diverse-method] CRAB 变分随机基：用少量随机基函数参数化控制场实现降维，使无梯度优化在高维控制空间仍可行。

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

- [[2104.07687]]
- [[2312.14174]]
- [[2410.10189]]
- [[One decade of quantum optimal control in the chopped random basis：CRAB量子最优控制十年综述]]
- [[RABBIT]]
- [[RABBITT]]
- [[孤立阿秒脉冲]]
<!-- /linsai-wikilinks -->

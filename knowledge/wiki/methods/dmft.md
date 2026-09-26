---
title: "dmft"
type: "methods"
created: "2026-09-25T19:44:29Z"
updated: "2026-09-26T05:03:14Z"
tags: ["方法学", "#type/method"]
related: ["2410.01424"]
source_raw: ""
growth_stage: "seedling"
confidence: 0.6
updated_at: "2026-09-25T19:44:29Z"
settled_count: 1
aliases: ["DMFT", "dynamical mean-field theory", "dynamical mean field theory", "动力学平均场"]
---

<!-- methods-settle:v1 -->

## 原理

DMFT 将晶格强关联电子模型映射为自洽量子杂质问题（局域自能近似），其非平衡/含时扩展（含时 Gutzwiller 类理论）可从强关联模型层面计算非线性光学响应：Mott 体系 THz 高次谐波在不同相区起源不同——AFM 绝缘相由强自旋-电荷与轨道-电荷耦合主导（低温 THG 反常增强），PM 金属相来自具频率依赖散射率的重整化准粒子带内电流，PM 绝缘相则受 Mott 能隙打开导致的载流子密度降低支配。

## 参数表

| 参数 | 数值 | 出处 |
| --- | --- | --- |
| Mott 能隙典型尺度 | ~1 eV（数量级） | paper:2024-2410.01424-terahertz-harmonic-generation-across-the-mott-insulator-meta |
| THz 光子能量 | 数 meV（比 Mott 能隙小约三个数量级） | paper:2024-2410.01424-terahertz-harmonic-generation-across-the-mott-insulator-meta |
| THz 驱动频率（实验） | 0.3 THz | paper:2024-2410.01424-terahertz-harmonic-generation-across-the-mott-insulator-meta |
| 三次谐波频率（实验） | 0.9 THz | paper:2024-2410.01424-terahertz-harmonic-generation-across-the-mott-insulator-meta |

## 适用边界

采用局域（动量无关）自能近似，不含非局域关联与空间涨落；该应用限于 THz 光子能量（数 meV）远低于 Mott 能隙（~1 eV）的强关联体系非线性响应建模，且谐波强度随阶数衰减，需 ~100 阶才能匹配 Mott 能隙能量尺度的响应实际不可探测。

## 代表作

- arXiv:2410.01424

## 证据日志

- 2026-09-25｜r33｜回原文｜[paper:2024-2410.01424-terahertz-harmonic-generation-across-the-mott-insulator-meta] 非平衡 DMFT / 含时 Gutzwiller 类理论建模：从强关联模型层面确认自旋-电荷与轨道-电荷耦合对三阶非线性（THG 增强）的贡献机制。

<!-- /methods-settle:v1 -->

<!-- linsai-wikilinks -->
## 关联概念

- [[2410.01424]]
<!-- /linsai-wikilinks -->

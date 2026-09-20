---
title: "平衡零拍探测（可变 LO 带宽）"
type: "methods"
created: "2026-09-19T16:38:51Z"
updated: "2026-09-19T16:38:51Z"
tags: ["方法学", "#type/method"]
related: []
source_raw: ""
growth_stage: "seedling"
confidence: 0.5
updated_at: "2026-09-19T16:38:51Z"
settled_count: 1
---

<!-- methods-settle:v1 -->

## 原理

平衡零拍探测通过信号与本振光（LO）干涉后对两路光电流求差来量化光场正交分量的噪声（如标定压缩度）；采用可变 LO 带宽时，可通过改变 LO 带宽选择性探测不同时域宽度的超模，从而将探测带宽对测得压缩度的影响与真实压缩特性分离开。

## 参数表

| 参数 | 数值 | 出处 |
| --- | --- | --- |
| 标定压缩水平 | -5.7 dB | paper:2025-2510.26414 |

## 适用边界

测得的压缩度依赖探测带宽与目标超模时域宽度的匹配（带宽失配会混入探测带宽的影响），且以强 LO 经典场近似与散粒噪声标定为前提，需扫描正交角才能完整表征正交噪声。

## 代表作

- arXiv:2602.22806
- arXiv:2510.26414

## 证据日志

- 2026-09-19｜r25｜仅简报｜[paper:2026-2602.22806-experimental-investigation-of-the-effect-of-dispersion-on-sq] 平衡零拍探测（可变 LO 带宽）：通过改变 LO 带宽选择性探测不同宽度的超模，分离探测带宽对测得压缩度的影响。
- 2026-09-19｜r25｜仅简报｜[paper:2025-2510.26414-generation-and-detection-of-squeezed-states-via-a-synchronou] 平衡零拍探测：量化正交分量噪声，标定-5.7 dB的压缩水平，是评估量子驱动场品质的关键诊断手段。

<!-- /methods-settle:v1 -->

<!-- linsai-wikilinks -->
## 关联概念

_暂无关联概念_
<!-- /linsai-wikilinks -->

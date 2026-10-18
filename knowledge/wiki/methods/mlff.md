---
title: "On-the-fly机器学习力场（MLFF）"
type: "methods"
created: "2026-10-18T14:01:52Z"
updated: "2026-10-18T14:01:52Z"
tags: ["方法学", "#type/method"]
related: []
source_raw: ""
growth_stage: "seedling"
confidence: 0.5
updated_at: "2026-10-18T14:01:52Z"
settled_count: 1
---

<!-- methods-settle:v1 -->

## 原理

On-the-fly机器学习力场（MLFF）在MD轨迹运行中按需在线采样DFT数据并自更新力场，免除预构建训练集、仅在模型不确定的必要时刻调用DFT，以近DFT精度实现大尺度长时MD，将第一性原理MD的构型采样成本降低多个量级。

## 参数表

| 参数 | 数值 | 出处 |
| --- | --- | --- |
| Langevin Flow Maps（LFM）相对MLFF驱动MD的加速比（同等精度基准测试） | ≈10倍（快约一个数量级） | 2610.05998 |

## 适用边界

精度与数据来源受限于在线调用所选DFT泛函，且仍需逐步积分MD（并承担训练期按需DFT调用开销），在同等精度下速度已被Langevin Flow Maps等新方法超越约一个数量级，对超长时稀疏事件采样效率存在局限。

## 代表作

- arXiv:1903.09613
- arXiv:2402.13450
- arXiv:2610.05998

## 证据日志

- 2026-10-18｜r85｜仅简报｜[paper:2019-1903.09613-phase-transitions-of-hybrid-perovskites-simulated-by-machine] On-the-fly机器学习力场（MLFF）：MD运行中按需在线采样DFT数据自更新力场，免除预构建训练集，实现DFT精度与大尺度长时MD的兼得。
- 2026-10-18｜r85｜仅简报｜[paper:2024-2402.13450-on-the-fly-machine-learned-force-fields-for-warm-dense-matte] 在线（On-the-fly）机器学习力场MD：在轨迹上边跑边学、仅在必要时调用DFT，把第一性原理MD的构型采样成本降低多个量级
- 2026-10-18｜r85｜仅简报｜[paper:2026-2610.05998-langevin-flow-maps-efficient-molecular-dynamics-and-transiti] 机器学习力场（MLFF）基准对比：作为基线，LFM 在同等精度下较 MLFF 驱动的 MD 快约一个数量级。

<!-- /methods-settle:v1 -->

<!-- linsai-wikilinks -->
## 关联概念

_暂无关联概念_
<!-- /linsai-wikilinks -->

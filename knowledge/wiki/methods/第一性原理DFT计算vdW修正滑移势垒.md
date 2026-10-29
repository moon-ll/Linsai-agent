---
title: "第一性原理DFT计算（含vdW修正的滑移势垒与能带计算）"
type: "methods"
created: "2026-09-19T14:00:42Z"
updated: "2026-10-26T10:59:50Z"
tags: ["方法学", "type/method"]
related: ["DFT计算", "层间耦合", "自旋劈裂"]
source_raw: ""
growth_stage: "seedling"
confidence: 0.5
updated_at: "2026-09-27T02:13:42Z"
settled_count: 1
---

<!-- methods-settle:v1 -->

## 原理

基于第一性原理DFT并引入vdW色散修正，可定量计算层状材料的滑移势垒（如铁电翻转势垒）与堆叠依赖的电子结构（能带、滑移铁电极化、层间磁基态及自旋劈裂），既能刻画S→Te等电子替换系列中势垒与电子结构随堆叠演化的系统趋势，也能确定特定堆叠（如R堆叠2H-VX2双层）的滑移铁电极化、层间反铁磁基态与自旋劈裂能带。

## 参数表

| 参数 | 数值 | 出处 |
| --- | --- | --- |
| S→Te等电子替换系列滑移势垒范围 | 5.47→0.18 meV/f.u. | paper:2025-acs.jpcc.5c04939-low-ferroelectric-switching-barriers-and-stacking-insensitiv |

## 适用边界

适用于以vdW层间耦合为主的二维层状体系，meV/f.u.量级的极低势垒对交换关联泛函与vdW修正方案的选择较敏感，且结论依赖具体堆叠构型，计算成本随体系尺寸增大。

## 代表作

- paper:2025-acs.jpcc.5c04939-low-ferroelectric-switching-barriers-and-stacking-insensitiv
- paper:2024-s41524-024-01288-5-strain-engineering-the-spin-valley-coupling-of-the-r-stackin

## 证据日志

- 2026-09-19｜r24｜仅简报｜[paper:2025-acs.jpcc.5c04939-low-ferroelectric-switching-barriers-and-stacking-insensitiv] 第一性原理DFT计算（含vdW修正的滑移势垒与能带计算）：定量给出S→Te等电子替换系列中滑移势垒（5.47→0.18 meV/f.u.）与电子结构随堆叠演化的系统趋势。
- 2026-09-19｜r24｜仅简报｜[paper:2024-s41524-024-01288-5-strain-engineering-the-spin-valley-coupling-of-the-r-stackin] 第一性原理DFT计算：确定R堆叠2H-VX2双层的滑移铁电极化、层间反铁磁基态与自旋劈裂能带。

<!-- /methods-settle:v1 -->

<!-- linsai-wikilinks -->
## 关联概念

- [[DFT计算]]
- [[层间耦合]]
- [[自旋劈裂]]
<!-- /linsai-wikilinks -->

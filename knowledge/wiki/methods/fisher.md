---
title: "量子Fisher信息（QFI）分析"
type: "methods"
created: "2026-10-09T20:02:26Z"
updated: "2026-10-24T04:54:36Z"
tags: ["方法学", "#type/method"]
related: ["强场电离"]
source_raw: ""
growth_stage: "growing"
confidence: 0.5
updated_at: "2026-10-10T03:21:56Z"
settled_count: 2
---

<!-- methods-settle:v1 -->

## 原理

以Fisher统计量化'可分辨性'：量子Fisher信息（QFI）给出参数估计的终极量子精度极限——既可为光学猫态相位估计给出极限并分解为经典/量子份额以追踪损耗下各自的衰减，也可为强场电离的Up估计提供首个量子精度极限、作为评估任何场强测量方案的信息论基准；其经典判别近亲则作标量诊断用：最大Fisher判别比（FDR）以层级可分性定位多任务网络中表征瓶颈发生的具体层级，Fisher线性判别分析（FLDA）把高维密度矩阵特征投影到单一判别方向并以标量阈值二分类，为纠缠探测提供线性代价的可扩展替代。

## 适用边界

QFI是信息论精度下界而非具体测量方案，实际方案须逼近该界方能获益；光学损耗等退相干下猫态QFI的量子份额（量子优势）会衰减，且计算QFI需对体系量子态/动力学有准确模型；FDR/FLDA属经典线性判别近似，隐含'单一判别方向可分'假设，只提供判别与层级定位而非量子精度界，不能替代QFI的极限分析。

## 代表作

- arXiv:2311.01371
- arXiv:2008.10070
- arXiv:2509.03233
- arXiv:2609.18525

## 证据日志

- 2026-10-09｜r61｜仅简报｜[paper:2023-2311.01371-metrological-robustness-of-high-photon-number-optical-cat-st] 量子Fisher信息（QFI）分析：量化猫态相位估计极限，并将QFI分解为经典/量子份额以追踪损耗下各自衰减行为
- 2026-10-09｜r61｜仅简报｜[paper:2020-2008.10070-quantum-estimation-in-strong-fields-in-situ-ponderomotive-se] 量子Fisher信息（QFI）：首次为强场电离给出 Up 估计的量子精度极限，作为评估任何场强测量方案的信息论基准。
- 2026-10-10｜r63｜仅简报｜[paper:2026-2609.18525-triprobe-probing-task-separability-beyond-classification-for] 最大 Fisher 判别比（FDR）：作为层级可分性的标量量化指标，用于定位多任务网络中表征瓶颈发生的具体层级。
- 2026-10-10｜r63｜仅简报｜[paper:2025-2509.03233-scalable-entanglement-detection-in-quantum-systems-via-fishe] Fisher线性判别分析（FLDA）：把高维密度矩阵特征投影到单一判别方向并以标量阈值二分类，为纠缠探测提供线性代价的可扩展替代方案。

<!-- /methods-settle:v1 -->

<!-- linsai-wikilinks -->
## 关联概念

- [[强场电离]]
<!-- /linsai-wikilinks -->

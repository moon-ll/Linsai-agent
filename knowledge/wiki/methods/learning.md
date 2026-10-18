---
title: "闭环学习控制（closed-loop learning control）"
type: "methods"
created: "2026-10-17T06:41:58Z"
updated: "2026-10-17T06:41:58Z"
tags: ["方法学", "#type/method"]
related: []
source_raw: ""
growth_stage: "seedling"
confidence: 0.5
updated_at: "2026-10-17T06:41:58Z"
settled_count: 1
---

<!-- methods-settle:v1 -->

## 原理

闭环学习控制是源自飞秒化学脉冲整形传统的"教会激光器"式实验反馈优化范式：以实测目标信号为适应度迭代更新整形脉冲波形，从而在哈密顿量建模不准、无需精确系统模型的情况下仍能逼近最优控制场，被综述评价为最具实用价值的量子控制方法。

## 适用边界

其优势边界恰恰在系统模型不精确或缺失时仍可用，但前提是目标量可重复实验测量且反馈回路稳定；由于每轮迭代均为真实实验、且所得最优解往往是"黑箱"波形，实验成本与噪声敏感度高于基于模型的优化，物理解释性有限。

## 代表作

- arXiv:0912.5121
- arXiv:2205.12110

## 证据日志

- 2026-10-17｜r76｜仅简报｜[paper:2010-0912.5121-control-of-quantum-phenomena-past-present-and-future] 闭环学习控制（closed-loop learning control）：'教会激光器'式实验反馈优化范式，不依赖精确模型即可逼近最优波形，是本文总结的最具实用价值的方法。
- 2026-10-17｜r76｜仅简报｜[paper:2022-2205.12110-quantum-optimal-control-in-quantum-technologies-strategic-re] 闭环学习控制：以实验测量反馈迭代优化波形，可在哈密顿量建模不准时仍逼近最优，源自飞秒化学脉冲整形传统。

<!-- /methods-settle:v1 -->

<!-- linsai-wikilinks -->
## 关联概念

_暂无关联概念_
<!-- /linsai-wikilinks -->

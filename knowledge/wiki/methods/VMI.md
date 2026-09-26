---
title: "VMI"
type: "methods"
created: "2026-06-17T12:40:33Z"
updated: "2026-09-26T05:03:13Z"
tags: ["表征方法", "光电子", "动量成像", "type/method", "topic/HHG", "status/mature", "status/growing"]
related: ["2024-s41467-024-44775-5-spatiotemporal-imaging-and-shaping-of-electron-wave-function", "2026-2604_06703-strong-field-ionization-of-atoms-with-bright-squeezed-vacuum", "2604.06703", "COLTRIMS", "RABBITT"]
source_raw: ""
growth_stage: "mature"
confidence: 0.9
aliases: ["velocity-map-imaging", "速度映射成像"]
updated_at: "2026-09-19T16:40:03Z"
settled_count: 2
---

<!-- methods-settle:v1 -->

## 原理

VMI（速度映射成像，动量分辨电子谱探测，与COLTRIMS同类）利用静电透镜将光电子初速度矢量映射为位置灵敏探测器上的二维分布，测量二维光电子动量谱以提取电子波包干涉图样的角向/径向结构；新证据表明该类动量谱成像可分辨Xe强场电离的角向-能量分布及蜘蛛状全息条纹（间接电子轨迹与前向散射轨迹干涉所致），且该全息结构在亮压缩真空（BSV）驱动场的强量子涨落下依然稳健保持，提示存在对量子噪声韧性的干涉成像通道。

## 参数表

| 参数 | 数值 | 出处 |
| --- | --- | --- |
| BSV驱动场二阶关联函数g(2) | 2.18 / 1.97 / 1.83 / 1.78（随脉冲能量增大而减小） | paper:2026-2604.06703-strong-field-ionization-of-atoms-with-bright-squeezed-vacuum |
| q-QTMC模拟所用平均峰值光强 | 0.53 / 0.80 / 1.33 ×10^14 W/cm² | paper:2026-2604.06703-strong-field-ionization-of-atoms-with-bright-squeezed-vacuum |
| BSV平均脉冲能量 | 3.3 / 5.0 / 8.3 μJ | paper:2026-2604.06703-strong-field-ionization-of-atoms-with-bright-squeezed-vacuum |

## 适用边界

作为二维投影式测量通常需满足轴对称条件（或采用切片/符合技术）才能重构三维动量分布；新证据显示其径向能量分辨受驱动场噪声制约——强度涨落经ac-Stark位移模糊能量位置、径向抹平ATI环，但蜘蛛状全息干涉结构对量子涨落具有韧性；谱仪自身的能量/动量分辨本领数值本轮证据仍未提供。

## 代表作

- paper:2024-s41467-024-44775-5-spatiotemporal-imaging-and-shaping-of-electron-wave-function
- paper:2026-2604.06703-strong-field-ionization-of-atoms-with-bright-squeezed-vacuum

## 证据日志

- 2026-09-13｜r15｜仅简报｜[paper:2024-s41467-024-44775-5-spatiotemporal-imaging-and-shaping-of-electron-wave-function] 动量分辨电子谱探测（VMI/COLTRIMS类）：测量二维光电子动量分布以获取干涉图样及其角向/径向结构。
- 2026-09-19｜r25｜回原文｜[paper:2026-2604.06703-strong-field-ionization-of-atoms-with-bright-squeezed-vacuum] 光电子动量谱成像（VMI/COLTRIMS类测量）：分辨Xe电离的角向-能量分布及蜘蛛状全息结构随驱动场量子统计的变化。

<!-- /methods-settle:v1 -->

# VMI（速度映射成像）

## 林赛的理解

VMI 用静电透镜把光电子的初始速度映射到二维探测器位置，一次曝光就能获得完整的角度分辨光电子动量分布。是 RABBITT、COLTRIMS 等实验的标准探测方案。

## 核心要点

- 静电透镜聚焦 → 位置 = f(初始速度)
- 探测器：MCP + 荧光屏 + CCD
- 与 RABBITT 结合：角度分辨的阿秒时间延迟测量

## 来源

- arXiv: 0908.2575（动量空间层析）；`hhg-methods-report.md`

<!-- linsai-wikilinks -->
## 关联概念

- [[2024-s41467-024-44775-5-spatiotemporal-imaging-and-shaping-of-electron-wave-function]]
- [[2026-2604_06703-strong-field-ionization-of-atoms-with-bright-squeezed-vacuum]]
- [[2604.06703]]
- [[COLTRIMS]]
- [[RABBITT]]
<!-- /linsai-wikilinks -->

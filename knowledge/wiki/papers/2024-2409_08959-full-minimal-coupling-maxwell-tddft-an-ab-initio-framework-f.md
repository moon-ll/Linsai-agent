---
title: "Full minimal coupling Maxwell-TDDFT：超越偶极近似的从头算光—物质框架"
type: "papers"
created: "2026-10-29T18:50:55Z"
updated: "2026-10-31T11:42:59Z"
tags: ["Maxwell-TDDFT", "强场超快光学", "高次谐波", "光—物质耦合"]
related: ["TDDFT", "偶极近似", "强场超快", "强场超快光学", "时间依赖密度泛函理论", "最小耦合", "非线性光学"]
source_raw: "2024-2409.08959-full-minimal-coupling-maxwell-tddft-an-ab-initio-framework-f.md"
growth_stage: "growing"
confidence: 0.7
digest_level: "abstract"
auto_grown: true
review_status: "pending"
---

# Full minimal coupling Maxwell-TDDFT：超越偶强近似的光—物质从头算框架

## 林赛的理解

从强场超快光学 PI 的视角，我首先关注的是：在强驱动条件下，光场与物质之间的反馈是否仍然可以用弱扰动或偶极近似来描述。这篇工作将电磁场与多体体系置于同一个自洽的 Maxwell-TDDFT 框架中，目标是处理超越偶极近似的光—物质相互作用。

我将它理解为一篇“方法基准”论文，而不是对某个具体


## 研究方法（方法卡）
<!-- methods-backfill:v1 -->
**方法**：Full minimal coupling Maxwell-TDDFT 超越偶极近似的从头算光-物质框架

**原理**：将电磁场与多体体系置于同一自洽 Maxwell-TDDFT 框架（全最小耦合形式），处理强驱动下超越偶极近似的光-物质相互作用与反馈——作为方法基准型框架，适用于强场条件下偶极近似失效的光-物质耦合问题。

**适用边界**：摘要级且正文截断（'方法基准论文'一句中断）：框架数值实现/计算成本/基准体系与验证结果全部未给（无 PDF）。
**代表作**：Full minimal coupling Maxwell-TDDFT: an ab initio framework beyond the dipole approximation, arXiv:2409.08959 (2024)
*方法卡回补 2026-10-29*

<!-- linsai-wikilinks -->
## 研究问题

能否建立超越电偶极近似、无多极截断、光物质自洽耦合的第一性原理非相对论 QED 方法，是本文问题。

## 研究背景

需要描述超越偶极的光物质相互作用（如 X 射线区、纳米光子学）的自洽从头算方法。

## 研究方法

扩展 Maxwell-Pauli-Kohn-Sham 方法到完整最小耦合哈密顿量，时空依赖矢势与物质耦合、其反作用由完整电流密度产生辐射场；在开源 Octopus 中实现，用 Maxwell 与物质子系统不同网格间距做大规模并行多尺度模拟；应用于电子波包 Cherenkov 辐射重整化、非手性光在非手性分子中的磁光效应、纳米等离子体二聚体等离子体模式重整化。

## 主要发现与核心结论

实现首个从头算非相对论 QED 方法自洽耦合光物质（超越偶极、无多极截断）；若干情形中超越偶极效应无法用长度规范多极展开哈密顿量捕捉，展示多尺度自洽 QED 模拟能力。

## 潜在研究方向

该方法可用于强场/纳米光子/ X 射线区的光物质模拟；后续可推广到相对论与更复杂体系。

## 关联概念

- [[TDDFT]]
- [[偶极近似]]
- [[强场超快]]
- [[强场超快光学]]
- [[时间依赖密度泛函理论]]
- [[最小耦合]]
- [[非线性光学]]
<!-- /linsai-wikilinks -->

---
title: "2025-2508_13845-extraction-of-the-self-energy-and-eliashberg-function-from-arpes"
type: "concepts"
created: "2026-11-02T04:50:31Z"
updated: "2026-11-02T04:50:31Z"
tags: []
related: ["2508.13845", "ARPES", "Eliashberg-函数", "SrTiO3", "arpes", "moire-强场探测", "强场超快", "最大熵法", "石墨烯", "贝叶斯推断", "超快"]
source_raw: ""
growth_stage: "seedling"
confidence: 0.5
---

# Extraction of the self energy and Eliashberg function from angle resolved photoemission spectroscopy using the xARPES code

## 研究问题（Research Question）

能否从 [[ARPES]] 谱函数出发，系统性地一致提取自能 ΔΣ(ω)（电声子 / 电电子 / 电杂质各项贡献），而不是依赖线性化能带近似与手工参数赋值的旧有流程？本文以 xARPES 代码为工具，核心目标是实现 Eliashberg 函数（[[Eliashberg-函数]]，电声耦合谱函数 α²F(ω)）从实验数据中的自动化、可复现重构。

## 背景（Background）

[[ARPES]] 测得的谱函数隐含电子自能信息，但传统提取 ΔΣ(ω) 的方法受限于两处人为环节：能带需先线性化处理，各贡献项权重靠手工赋值，导致结果对操作者敏感、难以跨数据集比对。已有 [[最大熵法]]（maximum entropy method）用于谱分析，但推广到 curved dispersion（弯曲色散）真实能带体系的 Eliashberg 函数提取仍是空白。本文已发表于 npj Comput. Mater. 12, 172 (2026)。

## 方法（Data & Method）

作者将 [[最大熵法]] 推广到 curved dispersion 体系用于 Eliashberg 函数提取，并引入 [[贝叶斯推断]] 对提取流程做联合优化，消除线性化与手工赋值两处人为环节。方法在 xARPES 代码中实现，并在两组独立高质量实验数据上验证：[[SrTiO3]] 二维电子液与锂掺杂 [[石墨烯]]。

## 发现（Main Results & Findings）

- 提出从 ARPES 谱函数一致提取自能 ΔΣ(ω)（电声子/电电子/电杂质贡献）的系统性方法，摆脱线性化能带与手工赋值的旧局限。
- 在 [[SrTiO3]] 二维电子液和锂掺杂 [[石墨烯]] 两组独立实验数据上验证：两套数据各自提取出的 Eliashberg 函数达到前所未有的一致性，说明方法不依赖特定材料体系，可跨数据集复现。
- 该工作是 ΔΣ(ω) 重构精度方法论的最直接支撑。

## 局限与开放方向（Limitations & Open Questions）

本文为摘要级蒸馏，未含定量参数（温度、能量分辨率、动量网格等），如需按方法卡格式整理 xARPES 提取流程的装置/序列/参数表，须回到全文核对原值。方法当前针对平衡态 ARPES 谱；将其推广到 [[超快]] 时间分辨 ARPES 或强场扰动下的自能演化提取，是摘要中未覆盖的开放方向。与课题（[[强场超快]] / [[moire-强场探测]]）的关联点：ΔΣ(ω) 高精度重构方法可作为强场条件下电子关联信号定量反演的工具储备。

## 研究方法（方法卡）
<!-- methods-backfill:v1 -->
**方法**：xARPES 最大熵法 + 贝叶斯推断的 ARPES 自能与 Eliashberg 函数一致提取

**原理**：将最大熵法推广到 curved dispersion 真实能带体系，引入贝叶斯推断对提取流程联合优化，从 ARPES 谱函数系统性一致提取自能 ΔΣ(ω)（电声子/电电子/电杂质各项贡献）并自动重构 Eliashberg 函数 α²F(ω)——摆脱线性化能带近似与手工参数赋值两处人为环节；在 SrTiO₃ 二维电子液与锂掺杂石墨烯两组独立实验数据上验证，提取结果达到前所未有的跨数据集一致性（方法不依赖特定材料体系、可复现）。

**适用边界**：摘要级：温度/能量分辨率/动量网格等定量参数在全文；方法针对平衡态 ARPES 谱，推广到超快时间分辨 ARPES 或强场扰动下的自能演化提取为开放方向；ΔΣ(ω) 高精度重构可作为强场条件电子关联信号定量反演的工具储备。
**代表作**：Extraction of the self energy and Eliashberg function from ARPES using the xARPES code, npj Comput. Mater. 12, 172 (2026), arXiv:2508.13845
*方法卡回补 2026-11-01*

<!-- linsai-wikilinks -->
## 关联概念

- [[2508.13845]]
- [[ARPES]]
- [[Eliashberg-函数]]
- [[SrTiO3]]
- [[arpes]]
- [[moire-强场探测]]
- [[强场超快]]
- [[最大熵法]]
- [[石墨烯]]
- [[贝叶斯推断]]
- [[超快]]
<!-- /linsai-wikilinks -->

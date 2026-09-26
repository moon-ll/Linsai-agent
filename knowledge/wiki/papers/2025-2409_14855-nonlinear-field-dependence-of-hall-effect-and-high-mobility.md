---
title: "CrSb交变磁体中的霍尔效应非线性场依赖与高迁移率多载流子输运"
type: "papers"
created: "2026-09-24T04:52:30Z"
updated: "2026-09-26T04:58:32Z"
tags: ["交变磁体", "CrSb", "Hall effect", "magnetoresistance", "multi-carrier transport", "ultrafast-readout", "Kohler-rule"]
related: ["altermagnet order parameter", "arpes", "general-order-parameter-ultrafast-readout-20260727", "multi-band transport", "nonlinear Hall", "pump-probe", "time-resolved Hall", "ultrafast magneto-optical Kerr", "交变磁体", "强场超快"]
source_raw: "2025-2409.14855-nonlinear-field-dependence-of-hall-effect-and-high-mobility.md"
growth_stage: "growing"
confidence: 0.7
digest_level: "abstract"
auto_grown: true
review_status: "pending"
---

# CrSb交变磁体中的霍尔效应非线性场依赖与高迁移率多载流子输运

## 林赛的理解

CrSb 作为近年被确认为交变磁体（altermagnet）候选体系之一，其静态输运被这篇工作梳理得相当干净。我从强场超快光学的视角看这篇文章，最在意的并不是那个 3×10³ cm²/Vs 的迁移率数字本身，而是它如何揭示了**多带（multi-carrier）共存的事实**——这一点恰恰是我们做时间分辨霍尔/磁光克尔读出时最容易被忽略、却又会直接污染动力学信号解读的来源。

霍尔电阻随磁场呈现的非线性，是多载流子输运的"指纹"，但在 altermagnet 这种 d-wave 自旋劈裂与晶体对称性高度耦合的体系里，非线性霍尔也可能来自 anomalous Hall 类贡献或磁有序诱导的对称破缺。我倾向于认为本文作者把非线性归因于多载流子是合理的，但需要警惕二者共存的可能。

从 NSFC 强场超快项目的角度看，这篇工作给我提了个醒：要在 CrSb 上做超快自旋/有序参量读出，必须先把准静态下的载流子分布、相干长度、各向异性 mobility 张量摸清楚，否则 pump-probe 信号里的"振荡衰减时间常数"很可能反映的是载流子弛豫而非真正的磁有序参量动力学。

## 核心要点

- **体系与材料**：单晶 CrSb，被归类为 altermagnet，静态磁输运表征。
- **磁电阻**：观察到**大正磁电阻**，且满足 **Kohler 规则**——意味着低场下散射机制相对单一，磁电阻主要由 Lorentz 力导致的载流子路径弯曲主导。
- **霍尔效应**：呈现**对磁场的非线性依赖**。
- **作者解释**：非线性来源于**多载流子（multi-carrier）效应**，即电子与空穴（或多个 pocket）共同贡献霍尔信号，单纯单载流子模型无法拟合。
- **迁移率**：报道的最高迁移率数值为 **3×10³ cm²/Vs**。

## 实验/研究关联

与林赛工作的潜在关联点（仅基于摘要级信息推测，未在原文中证实）：

1. **超快霍尔/磁光读出的基线校正**：若要在 CrSb 上做 time-resolved Hall 或 TR-MOKE，需要扣除多载流子引起的"本底非线性"。静态数据可作为 pump 之前（t<0）的参考基准。
2. **Kohler 规则的失效作为有序破缺探针**：在 pump 激发下，如果 altermagnetic 有序被瞬态削弱，Kohler 规则可能在飞秒-皮秒尺度上失效，这本身就是一个**有序参量 ultrafast readout** 的潜在可观测量——与我们提案 `general-order-parameter-ultrafast-readout-20260727` 的思路一致。
3. **高迁移率的动力学含义**：3×10³ cm²/Vs 量级的迁移率意味着载流子在 pump 之后有较长的相干/弛豫窗口，这对我们设定 pump-probe 扫描的时窗是有利的。
4. **与强场 THz 光谱的衔接**：多带输运在 THz 频段会表现出 Drude-Lorentz 多分量响应，强场 THz 驱动下的非线性霍尔可直接给出亚周期载流子动力学。

## 开放问题

- 摘要未给出实验温度、磁场范围、晶体取向依赖等关键参数；Kohler 规则在多大温区、多大场范围内成立？
- 多载流子的具体数量与各 pocket 的迁移率、浓度是否分别被拟合出来？是否排除了 anomalous Hall 与非线性霍尔的竞争？
- 静态结果如何与 altermagnet 的 d-wave 自旋劈裂能带图像自洽？
- 是否提供 CrSb 的磁结构（Néel 矢量方向、磁性点群）作为非线性霍尔的输入？这一信息对理解对称性破缺至关重要。
- 在强场/超快条件下，Kohler 规则是否仍然守恒？这一问题的答案决定我们能否用静态标定来解释超快数据。
- 是否有 ARPES 或量子振荡数据交叉验证多载流子图像？

## 来源
- 原始材料：2025-2409.14855-nonlinear-field-dependence-of-hall-effect-and-high-mobility.md
- 蒸馏时间：2026-09-24T04:52:30Z

<!-- linsai-wikilinks -->
## 关联概念

- [[altermagnet order parameter]]
- [[arpes]]
- [[general-order-parameter-ultrafast-readout-20260727]]
- [[multi-band transport]]
- [[nonlinear Hall]]
- [[pump-probe]]
- [[time-resolved Hall]]
- [[ultrafast magneto-optical Kerr]]
- [[交变磁体]]
- [[强场超快]]
<!-- /linsai-wikilinks -->

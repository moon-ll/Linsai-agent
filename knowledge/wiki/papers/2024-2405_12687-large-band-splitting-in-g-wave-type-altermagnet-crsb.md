---
title: "Large band-splitting in g-wave type altermagnet CrSb"
type: "papers"
created: "2026-09-15T04:55:01Z"
updated: "2026-09-15T04:55:51Z"
tags: ["altermagnet", "CrSb", "g-wave", "ARPES", "band-splitting", "强场超快"]
related: ["2405.12687", "altermagnetism", "arpes", "pump-probe", "spin-momentum locking", "strong-field THz pump-probe", "ultrafast spin dynamics"]
source_raw: "2024-2405.12687-large-band-splitting-in-g-wave-type-altermagnet-crsb.md"
growth_stage: "growing"
confidence: 0.7
digest_level: "abstract"
auto_grown: true
review_status: "pending"
---

# Large band-splitting in g-wave type altermagnet CrSb

## 林赛的理解

作为强场超快光学 PI，我第一眼看到这篇论文时关注的是：在 CrSb 这种 g-wave 型交变磁体里，ARPES 观测到的接近 1 eV 量级（原文给出 0.93 eV）的能带劈裂意味着什么？它能不能被超快光场驱动？传统 FM/AFM 的自旋劈裂通常只有几十 meV 量级，而接近 1 eV 的劈裂已经进入强场光学可直接耦合的能量窗口——正好落在中红外到近红外光子能量区间。这让我直接联想到两件事：(1) 能不能用单周期 THz 或中红外脉冲"震荡"这个劈裂，看它是否像光学声子一样可以被相干驱动；(2) 如果劈裂是电子关联/对称性保护的结果，强场能不能瞬时破坏对称性从而淬灭劈裂。g-wave 的角动量分布不像 d-wave 那么"简单"，其补偿性可能在布里渊区动量空间留下更多可供光学选择的耦合通道——这正是我组目前关注的角度分辨超快谱学想测量的东西。整体感觉这是一个"静态结构已经到位、动态测量还没人做"的状态，对我们来说是天然切入点。

## 核心要点

- **材料体系**：CrSb 单晶，被确认为 g-wave 型交变磁体（altermagnet, AM）。
- **测量手段**：高分辨率 ARPES 测量 + DFT 计算相互验证。
- **主要结果**：在费米面（EF）附近观测到高达 **0.93 eV** 的能带劈裂。
- **意义**：刷新已确认 AM 材料中的能带劈裂记录（截至该工作发表时）。
- **物理图像**：g-wave 型的对称性破缺导致动量空间中出现大幅的自旋极化带劈裂，并保留 AM 材料特有的补偿磁矩特征。

## 实验/研究关联

- 这篇论文提供的是**平衡态**电子结构信息，与我们强场超快组的核心能力——时间分辨 ARPES（tr-ARPES）、强 THz 泵浦-光学探测——正好互补：他们给出"静态劈裂有多大"，我们要回答"动态上能不能改写它"。
- 0.93 eV 的劈裂能量恰好落在中红外光子能量范围（≈0.8 eV 对应 1.55 μm、≈0.93 eV 对应 1.33 μm），意味着可以用可调谐中红外 OPA 脉冲做近共振激发，避开传统 800 nm 飞秒脉冲过于非共振带来的低耦合效率问题。
- CrSb 的 g-wave 对称性意味着自旋纹理随动量变化复杂，可能在 tr-ARPES 中观察到依赖于发射方向的 spin-flip-like 散射信号——这是我们组角度分辨探测的优势点。
- **项目层面**：该论文已被标记进 `general-new-idea-20260822` 提案池，与 NSFC-强场超快方向契合，可作为"AM 材料强场调控"的代表性案例。

## 开放问题

- 这 0.93 eV 的劈裂在光激发后的衰减/恢复时间尺度是多少？属于电子相干（sub-100 fs）、皮秒自旋-晶格弛豫，还是更长？
- 强 THz 场（MV/cm 量级）能否瞬时淬灭或增强这个劈裂？若能，对应的阈值场强和方向选择性是什么？
- g-wave 对称性是否导致"动量选择性的"超快退磁——即某些 k 方向自旋先翻转，从而在 tr-ARPES 上留下各向异性的瞬态信号？
- DFT 给出的劈裂大小与 ARPES 实测是否一致？若存在差异，是否暗示电子关联被常规 DFT 低估？
- 是否存在化学替代方案（如 Mn 替代 Cr、P/N 替代 Sb）以系统调节劈裂大小，使其更易被强场操控？
- 样品可获得性：CrSb 单晶生长是否成熟？能否拿到高质量解理面供 ARPES/tr-ARPES 测量？

## 来源
- 原始材料：2024-2405.12687-large-band-splitting-in-g-wave-type-altermagnet-crsb.md
- 蒸馏时间：2026-09-15T04:55:01Z

<!-- linsai-wikilinks -->
## 关联概念

- [[2405.12687]]
- [[altermagnetism]]
- [[arpes]]
- [[pump-probe]]
- [[spin-momentum locking]]
- [[strong-field THz pump-probe]]
- [[ultrafast spin dynamics]]
<!-- /linsai-wikilinks -->

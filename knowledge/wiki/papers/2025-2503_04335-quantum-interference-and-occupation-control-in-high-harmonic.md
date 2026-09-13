---
title: "Quantum interference and occupation control in high harmonic generation from monolayer WS2"
type: "papers"
created: "2026-09-13T04:54:19Z"
updated: "2026-09-13T04:54:44Z"
tags: ["HHG", "TMD", "WS2", "quantum-interference", "strong-field", "ultrafast", "solid-state-HHG", "Brillouin-zone"]
related: ["2503.04335", "MoS2-HHG对比", "Neufeld-Rubio组", "Γ-M通道", "固体谐波机制", "强场高次谐波", "谷间相干"]
source_raw: "2025-2503.04335-quantum-interference-and-occupation-control-in-high-harmonic.md"
growth_stage: "growing"
confidence: 0.65
digest_level: "abstract"
auto_grown: true
review_status: "pending"
---

# Quantum interference and occupation control in high harmonic generation from monolayer WS2

## 林赛的理解

这篇 2503.04335 是 POSTECH（韩国浦项工大）和马普所的联合工作，通讯作者链条里能看到 Neufeld、Rubio 这条线——他们在 solid HHG 的全布里渊区计算上做得相当系统，所以我对这篇的期待值本来就比较高。deepxiv 给到 0.92 的分数，和我手上 NSFC 项目下 mos2 那条主线的契合度也很直观：WS2 跟 MoS2 同属第六族 TMD，价带顶部在 K/K' 谷，但导带底的全局极小在 Q（或 Σ）谷，这套多谷能带在强场下的电子布居动力学本来就是我关心的核心问题。

摘要级别只告诉我一件事：**他们观察到了 HHG 中的量子干涉，并且把这种干涉归因于"谷间 interband 共振"与"来自 Γ 和 M 点的 intraband 电流"之间的竞争，覆盖全 BZ**。这是一个非常强的 claim，因为它意味着 HHG 不再是简单的 intraband-vs-interband 二元图像，而是空间分辨的、能谷分辨的干涉图像。

## 核心要点

- **实验对象**：单层 WS2（封装在 hBN 里——这是从作者列表里 Watanabe/Taniguchi 推断的，标准 NIMS 提供的高质量封装样品）。
- **核心物理**：HHG 产额中可分辨出**量子干涉效应**，干涉的两条通道分别是：
  1. **Valley interband 共振**（K/K' 谷附近的带间跃迁贡献）；
  2. **来自 Γ 和 M 点的 intraband 电流**（即实空间高对称点的带内加速贡献）。
- **覆盖范围**：这种竞争不是某个高对称点附近的局域现象，而是**贯穿整个布里渊区**的强场过程。
- **"occupation control" 的含义**（标题暗示）：通过改变激光参数（场强、波长、椭偏等——具体没给）来调控不同 BZ 区域的电子布居，从而切换干涉的相位关系。
- **理论**：有 Rubio 组（Neufold 是他的学生辈）在背后，意味着用了一套基于 TDDFT 或半导体 Bloch 方程的全 BZ 计算来支撑。

## 实验/研究关联

- **与我组 MoS2 主线的直接对照**：MoS2 和 WS2 的能带拓扑非常接近（同族、同结构），Γ 点导带底的能量略有差别，Q 谷的位置稍有偏移。如果 WS2 里 Γ 和 M 的 intraband 已经能和 K 谷 interband 在 HHG 谱上"打架"，那 MoS2 里这套干涉大概率也存在，只是相位关系不同——这是可以立刻用来对比验证的。
- **Neufeld/Rubio 的方法论值得搬**：他们一直推的"全 BZ、强场、含 occupation dynamics"的 HHG 计算框架，对我组目前只做 Γ-K 简化模型的人来说，是一个升级路径。具体怎么算、用什么基组、是否包含 dephasing——这些**必须从正文里挖**，我现在不能瞎猜。
- **"occupation control" 这个词很关键**：如果他们真的演示了通过光场参数切换哪条通道占主导，那就意味着 HHG 不只是光谱诊断工具，而是可以反过来当**能谷/动量空间布居的控制器**用。这会直接强化我 NSFC 申请书里"用 HHG 读出+写入 BZ 布居"那条 motivation。
- **样品质量**：hBN 封装的单层 WS2 是目前最干净的 TMD 平台之一，这意味着他们观测到的干涉结构不太可能是 disorder 引起的假信号，置信度天然高。

## 开放问题

摘要只给了一句话级别的信息，下面这些**必须读正文/补 SI 才能回答**，我现在先列出来作为自己读这篇时的 checklist：

1. **驱动场参数是什么？** 波长（应该在中红外，800 nm 飞秒激光在 TMD HHG 里不太够驱动到 Γ 点）、场强、椭偏率、CEP？这些直接决定干涉相位。
2. **观测到的干涉调制周期是多少？** 是谐波阶次间的振荡，还是能量域的 beat？
3. **Γ vs M 两个 intraband 通道的相对权重**怎么分离？有没有用偏振选择定则？
4. **interband 共振的具体机制**：是 K-K' 的 valley exciton 共振，还是 K-Q 的散射辅助跃迁？
5. **occupation control 的"控制旋钮"到底有几个？** 是场强、椭偏，还是多束脉冲？
6. **理论 vs 实验的定量吻合程度**：全 BZ TDDFT 的谐波谱跟实验差几个数量级？差在哪个能量区间？
7. **跟同组之前 MoS2/WS2 工作的差异**：他们组之前发过几篇 TMD HHG，这篇相对前作的核心增量到底是方法还是物理？

## 来源
- 原始材料：2025-2503.04335-quantum-interference-and-occupation-control-in-high-harmonic.md
- 蒸馏时间：2026-09-13T04:54:19Z

<!-- linsai-wikilinks -->
## 关联概念

- [[2503.04335]]
- [[MoS2-HHG对比]]
- [[Neufeld-Rubio组]]
- [[Γ-M通道]]
- [[固体谐波机制]]
- [[强场高次谐波]]
- [[谷间相干]]
<!-- /linsai-wikilinks -->

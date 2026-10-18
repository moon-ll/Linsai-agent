---
title: "Quantum criticality of bandwidth-controlled Mott transition"
type: "papers"
created: "2026-10-07T10:53:10Z"
updated: "2026-10-07T10:55:46Z"
tags: ["Mott转变", "量子相变", "Hubbard模型", "变分蒙特卡洛", "带宽控制", "量子临界点", "强场超快关联"]
related: ["arpes", "带宽控制Mott转变", "强场超快", "电荷/自旋通道分离", "磁量子临界点", "量子几何反演", "非平衡Mott转变"]
source_raw: "2023-2302.14605-quantum-criticality-of-bandwidth-controlled-mott-transition.md"
growth_stage: "growing"
confidence: 0.6
digest_level: "abstract"
auto_grown: true
review_status: "pending"
---

# Quantum criticality of bandwidth-controlled Mott transition

## 林赛的理解

这篇是 Misawa 等人 2023 年的 VMC 工作,直接打到我的关注点上。Mott 转变的量子临界行为在带宽控制(bandwidth-controlled)和填充控制(filling-controlled)两种路径下一直是凝聚态里一个比较尖锐的问题——经验上大家觉得两者在临界点附近的标度行为应当不同,但具体如何不同、不同在哪些可观测量上,缺少干净的理论定标。

作者用变分蒙特卡洛(VMC)处理 2D Hubbard 模型,定位到磁量子临界点 U_MQCP ≈ 1.83,并从有限尺寸标度提取出 νz ≈ 1.13、δ ≈ 1 这套临界指数,与已有的标度理论一致。这意味着 2D Hubbard 在带宽控制这条路径上确实存在一个 well-defined 的量子临界点,而不是简单的 crossover。

对我而言最关键的一点是:**电荷通道不发散**。换句话说,在临界 U_MQCP 附近,自旋(磁)通道是发散的、critical 的,而电荷(电导、压缩率)通道并不显示出对应的临界发散。这是一个明确的可观测量层面的"通道分离"——光学、电输运看到的 Mott 转变图像,和磁化率、中子散射看到的图像,应该是不一样的。

## 核心要点

- **方法**:变分蒙特卡洛(VMC)数值求解 2D Hubbard 模型;通过有限尺寸标度提取临界指数。
- **相变点**:带宽控制路径上的磁量子临界点 U_MQCP ≈ 1.83。
- **临界指数**:νz ≈ 1.13, δ = 1,与标度理论预期一致。
- **通道分离**:磁(自旋)通道在临界点处发散,展现量子临界性;**电荷通道不发散**,即带宽控制 Mott 转变的电荷响应不表现出对应的 critical 标度。
- **物理含义**:带宽控制 Mott 转变主要由自旋涨落驱动,电荷自由度在该路径下"旁观"而非 critical;这与填充控制路径下电荷和磁通道通常共同 critical 的图像形成对比(此处的具体对比需进一步读正文确认)。

## 实验/研究关联

与我实验室的强场超快工作有几条直接接口:

1. **光驱动 Mott 转变 vs 带宽调节 Mott 转变**:强场激发(中红外泵浦)本质上是瞬时改变有效带宽/跃迁 t,等价于沿带宽控制路径驱动系统越过临界点。该论文告诉我们,光驱动穿越临界点后,系统应表现出**磁化率/自旋关联的非平衡 critical 行为**,但**电荷响应(瞬态光学电导、反射率)不应出现对应的 critical 散奇异**。这是我后续 time-resolved 光学测量中需要明确区分的。
2. **通道分辨诊断**:既然电荷通道不发散,那么用 trARPES 看到的准粒子峰恢复、能隙重整,和用时间分辨磁光克尔/自旋共振看到的信号,在临界点附近应该表现出**完全不同的非平衡动力学标度**。可以设计对照实验。
3. **量子几何反演方向**:这条 prop 路径需要的是"从可测量反推底层相变类型"的能力。Mott 转变里这种**通道分离**正好是一个天然指纹——磁 vs 电荷响应的差异是判断相变机制(bandwidth-controlled vs filling-controlled vs orbital-selective)的强约束。这篇工作给出了一个基准计算结果。

## 开放问题

- VMC 在 MQCP 附近的精度:临界指数 νz ≈ 1.13 与 DQMC、determinant QMC 在更小尺寸下的结果是否一致?VMC 受限于 trial wavefunction 选择,在强关联区可能系统性偏离。
- 临界 U_MQCP = 1.83 是零温结果;有限温度相图如何?对强场实验来说,初始温度的位置(在 vs 在临界扇区)决定淬火后的非平衡动力学类别。
- 电荷通道"不发散"具体是什么含义?是光滑穿过、还是带有弱的对数修正?这一点对光学测量很重要——若仅是不发散但有 cusp,瞬态谱仍可探测。
- 该工作未涉及**非平衡**驱动;若在 U_MQCP 附近用强场淬火,系统会落在哪个非平衡不动点?Kibble-Zurek 类标度是否仍成立?
- 论文是否讨论了**轨道选择**或**几何**因素?在量子几何反演的语境里,带几何结构的 Hubbard 模型(扭角摩尔、平带)上的 critical 行为会有什么修正?

## 来源
- 原始材料:2023-2302.14605-quantum-criticality-of-bandwidth-controlled-mott-transition.md
- 蒸馏时间:2026-10-07T10:53:10Z

<!-- linsai-wikilinks -->
## 关联概念

- [[arpes]]
- [[带宽控制Mott转变]]
- [[强场超快]]
- [[电荷/自旋通道分离]]
- [[磁量子临界点]]
- [[量子几何反演]]
- [[非平衡Mott转变]]
<!-- /linsai-wikilinks -->

## 研究方法（方法卡）
<!-- methods-backfill:v1 -->
**方法**：VMC 带宽控制 Mott 转变量子临界性（磁/电通道分离）

**原理**：变分蒙特卡洛求解 2D Hubbard 模型带宽控制 Mott 转变的量子临界行为：定位磁量子临界点 U_MQCP ≈ 1.83，有限尺寸标度提取临界指数 νz ≈ 1.13、δ = 1（与标度理论一致）。核心发现：通道分离——磁（自旋）通道在临界点发散呈现量子临界性，而电荷通道不发散（带宽控制 Mott 转变由自旋涨落驱动，电荷自由度'旁观'）。

**参数表**：

| 参数 | 数值 | 出处 |
| --- | --- | --- |
| 量子临界点 | U_MQCP ≈ 1.83（带宽控制路径） | 核心要点 |
| 临界指数 | νz ≈ 1.13、δ = 1（有限尺寸标度） | 核心要点 |
| 通道分离 | 磁通道发散/电荷通道不发散（电荷响应无 critical 标度） | 核心要点 |

**适用边界**：VMC 受 trial wavefunction 选择限制，与 DQMC 小尺寸结果的一致性未验证；U_MQCP 为零温结果，有限温相图与初始温度位置决定淬火后非平衡动力学类别；'电荷通道不发散'是光滑还是有弱对数修正对光学测量重要；未涉及非平衡驱动（Kibble-Zurek 标度是否成立开放）；扭角摩尔/平带几何修正未讨论。
**代表作**：T. Misawa et al., Quantum criticality of bandwidth-controlled Mott transition, arXiv:2302.14605 (2023)
*方法卡回补 2026-10-07*

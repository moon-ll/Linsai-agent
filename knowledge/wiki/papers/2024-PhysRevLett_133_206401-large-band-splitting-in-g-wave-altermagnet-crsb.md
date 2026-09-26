---
title: "Large Band Splitting in g-Wave Altermagnet CrSb"
type: "papers"
created: "2026-09-16T10:53:18Z"
updated: "2026-09-26T04:58:28Z"
tags: ["交变磁体", "g-wave", "CrSb", "spin-splitting", "ARPES", "DFT", "狄拉克点", "强场超快", "ultrafast-readout"]
related: ["altermagnetism", "arpes", "g-wave对称性", "general-order-parameter-ultrafast-readout-20260727", "k空间狄拉克点", "spin-splitting", "strong-field-driven-spin-dynamics", "time-resolved-ARPES", "交变磁体", "奈尔温度", "强场超快"]
source_raw: "2024-PhysRevLett.133.206401-large-band-splitting-in-g-wave-altermagnet-crsb.md"
growth_stage: "growing"
confidence: 0.5
digest_level: "abstract"
auto_grown: true
review_status: "pending"
---

# Large Band Splitting in g-Wave Altermagnet CrSb

## 林赛的理解

作为长期做强场超快光学的人，我读这篇 CrSb 的 PRL 时，第一反应不是再去拼 DFT 算带结构——这块他们做得已经很干净了——而是想：**这 1.2 eV 量级的 g-wave 自旋劈裂，能不能在光场里被"翻"或者"读"出来？** g-wave 交变磁体与传统的 d-wave 不同，它在动量空间的对称性意味着劈裂不是简单沿某条轴而是分布在整个 BZ 里，狄拉克点附近尤其有意思。700 K 以上的奈尔温度对超快实验来说是个福利：热预算宽，样品不会因为激光加热而轻易失序。我特别关心的是，如果未来我们做时间分辨 ARPES 或强场驱动的自旋动力学，CrSb 的高 Neel 温度与巨大劈裂会给我们多大的光学对比度窗口——这是它和 MnTe 等候选材料相比最直接的优势。

## 核心要点

- **材料体系**：CrSb，g-wave 交变磁体（altermagnet）。
- **关键数值**：最大自旋劈裂约 **1.2 eV**——这是一个很大的数值，比很多已知的交变磁体候选材料高出显著量级。
- **相变温度**：奈尔温度 T_N **> 700 K**，远高于室温，热稳定性优异。
- **理论计算**：DFT 层面确认了 g-wave 的对称特征。
- **实验验证**：ARPES 实验确认了 g-wave 对称性以及狄拉克点在动量空间中的分布。
- **物理图像**：自旋劈裂随 k 在 BZ 内呈 g-wave 型调制，狄拉克点处有特殊的能带交叉行为。

## 实验/研究关联

- **与强场超快方向的关联**：
  - 1.2 eV 的劈裂意味着自旋极化电子的能量窗口可达近红外到可见光波段，正好覆盖常规的 Ti:Sa 800 nm (1.55 eV) 与 OPA 产生的中红外脉冲，为强场激发提供了天然的"读出"对比度。
  - 高 Neel 温度允许在飞秒强场驱动时把瞬态电子温度推得很高而不破坏磁有序，为研究交变磁体在非平衡态下的鲁棒性提供了理想平台。
  - g-wave 对称性意味着对称性破缺-恢复动力学可能比 d-wave 更复杂，强场下的偶极/各向异性响应是一个尚未被探索的维度。

- **与现有 proposals 的对接**：
  - 该论文已被标记用于 `general-order-parameter-ultrafast-readout-20260727` 提案，说明它已经进入了我们"普适序参量超快读出"这条主线的文献池。
  - 可以作为"非传统对称性序参量的超快光读出"案例之一，与已有的 d-wave、p-wave 材料形成系统对照。

- **潜在实验想法（待评估可行性）**：
  - 时间分辨 ARPES（tr-ARPES）跟踪 g-wave 劈裂在光激发后的弛豫。
  - 强场 HHG 或高次谐波作为对称性探针，检验 g-wave 各向异性在非平衡态下的行为。
  - 圆偏 pump–probe 的磁圆二色性（TR-MCD）作为块体磁性的快速读出。

## 开放问题

- 1.2 eV 这个最大值是在 BZ 哪个高对称点/线上达到的？高对称点之间的色散路径是什么样的？摘要里只给了极大值，没给分布细节。
- ARPES 看到的狄拉克点是否具有拓扑保护性？g-wave 对称下狄拉克点的稳定性条件是什么？
- 强光场下 g-wave 序参量的"翻转"或"擦除"阈值是多少？是否存在类 d-wave 的光致超快消磁路径？
- CrSb 在 pump–probe 实验中自旋劈裂的恢复时间常数是多少？这决定了它能否作为室温自旋电子学候选材料。
- 与 MnTe、RbSe 等已知 altermagnet 相比，CrSb 在强场下的各向异性响应差异有多大？

## 来源
- 原始材料：2024-PhysRevLett.133.206401-large-band-splitting-in-g-wave-altermagnet-crsb.md
- 蒸馏时间：2026-09-16T10:53:18Z

<!-- linsai-wikilinks -->
## 关联概念

- [[altermagnetism]]
- [[arpes]]
- [[g-wave对称性]]
- [[general-order-parameter-ultrafast-readout-20260727]]
- [[k空间狄拉克点]]
- [[spin-splitting]]
- [[strong-field-driven-spin-dynamics]]
- [[time-resolved-ARPES]]
- [[交变磁体]]
- [[奈尔温度]]
- [[强场超快]]
<!-- /linsai-wikilinks -->

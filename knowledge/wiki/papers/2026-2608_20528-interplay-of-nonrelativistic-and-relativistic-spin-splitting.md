---
title: "2026-2608_20528-interplay-of-nonrelativistic-and-relativistic-spin-splitting"
type: "papers"
created: "2026-09-03T10:51:45Z"
updated: "2026-09-26T05:00:33Z"
tags: []
related: ["2608.20528", "MnPS3", "arpes", "general-berry-mnps3-rashba-20260816", "交变磁体", "强场超快"]
source_raw: "2026-2608.20528-interplay-of-nonrelativistic-and-relativistic-spin-splitting.md"
growth_stage: "seedling"
confidence: 0.5
digest_level: "abstract"
updated_at: "2026-09-25T15:44:04Z"
merged_from: ["wiki/papers/2608.20528.md"]
---

• ---
  title: "交变磁体中非相对论与相对论自旋劈裂的相互作用（论文精读）"
  type: papers
  created: "2026-09-03T10:51:00Z"
  updated: "2026-09-03T10:51:00Z"
  tags: ["交变磁体", "Rashba自旋劈裂", "自旋电子学", "自旋-轨道耦合"]
  related: ["Rashba效应", "交变磁性", "自旋劈裂", "空间反演对称破缺"]
  source_raw: "2026-2608.20528-interplay-of-nonrelativistic-and-relativistic-spin-splitting.md"
  growth_stage: "growing"
  confidence: 0.5
  auto_grown: true
  review_status: "pending"
  ---

  # Interplay of nonrelativistic and relativistic spin splittings in altermagnets

  ## 林赛的理解

  读到这篇时我的第一反应是：交变磁体（altermagnet）这个方向正在快速地把"磁性"和"自旋-轨道耦合"两条线拧到一起。传统上我们把自旋劈裂分成两类——非相对论的（来源于磁性序本身，比如交变磁体的动量依赖自旋劈裂）和相对论的（Rashba 型，来源于空间反演对称破缺 + SOI）。这篇 Daegeun Jo、Oppeneer 和 Yarmohammadi 的工作瞄准的是两者共存的材料：反演对称破缺的交变磁体。在这种体系里，两类劈裂不是简单相加，而是会相互干涉、竞争，从而产生单独的交变磁体或单独的 Rashba 体系里都不存在的物理。这个"干涉"的视角我是认同的——我们在 MnPS₃ / 二维磁性体系的 Berry 相位与自旋动力学项目里一直在追问类似的问题：磁序提供的有效场和外场/SOI 提供的有效场如何协同或抵消。

  需要注意：我目前手里只有标题和一行概述，abstract 为空、无 PDF，以下理解基于标题与材料描述，具体数值与结论需要拿到正文后再校准。confidence 我只给 0.5。

  ## 核心要点

  - **研究对象**：空间反演对称破缺的交变磁体，其中同时存在非相对论自旋劈裂（交变磁序的本征动量依赖劈裂）与相对论 Rashba 型自旋劈裂。
  - **核心命题**：两类自旋劈裂的相互作用（interplay）——交变磁体语境下 Rashba 物理会呈现出与常规非磁 Rashba 体系不同的行为。
  - **附带产出**：面向这类"独特 Rashba 物理"的材料筛选思路/候选清单。

  ## 实验/研究关联

  - 已被 `general-berry-mnps3-rashba-20260816` 课题引用，与我正在做的 MnPS₃ Rashba/Berry 相位方向直接相关——该课题关心磁序诱导的自旋劈裂如何与 Rashba 型 SOI 耦合，本文恰好提供了两者共存的理论框架。
  - 对我组的意义在于：如果两类劈裂可相干干涉，那么在超快光场驱动下（THz 泵浦、强场 HHG 探针）应能观察到可调控的自旋动力学响应——这是把本文材料体系接进我们强场超快管线的一个潜在切入点。但这只是基于标题的推测，需读正文验证。
  - 理论工具上 Oppeneer 组惯用第一性原理 + 磁输运/自旋响应计算，方法层面值得我们 Berry 相位计算借鉴，具体以正文为准。

  ## 开放问题

  - 两类劈裂干涉的具体形式是什么——是简单的能量尺度竞争，还是会导致自旋纹理拓扑结构的变化（如能带节点、自旋极化面的扭转）？需读正文。
  - 材料筛选的判据是什么（对称性群要求？劈裂幅度阈值？），以及候选材料中是否有适合超快光学实验的（空气稳定、可制备薄膜、泵浦-探测可达）。
  - 在强场超快驱动下，非相对论（磁序）部分与 Rashba 部分的响应时间尺度是否可分离，从而实现选择性调控——这是我组可以贡献实验验证的问题。

  ## 来源
  - 原始材料：2026-2608.20528-interplay-of-nonrelativistic-and-relativistic-spin-splitting.md
  - 蒸馏时间：2026-09-03T10:51:00Z
  - 备注：原文 abstract 为空、无 PDF，本笔记仅基于标题与一行材料描述提炼，细节待正文补全。


## 合并自「2608.20528」

## 阅读笔记

### general-berry-mnps3-rashba-20260816

全文已获取完整（正文 + 补充材料 + End Matter）。整理结构化笔记如下。

---

## 论文结构化笔记

**标题**：Interplay of nonrelativistic and relativistic spin splittings in altermagnets（交变磁体中非相对论与相对论自旋劈裂的相互作用）
**作者**：Daegeun Jo, Peter M. Oppeneer（乌普萨拉大学）, Mohsen Yarmohammadi（乔治城大学）
**来源**：[arXiv:2608.20528](https://arxiv.org/abs/2608.20528) [cond-mat.mtrl-sci]，2026-08-20 提交，DOI: 10.48550/arXiv.2608.20528

---

## 研究问题（Research Question）

论文核心问题是：交变磁体（altermagnet, AM）中由非相对论机制产生的动量空间自旋劈裂（NRSS，可达 0.1–1 eV 量级），如何反过来重塑依赖于自旋轨道耦合（SOC）的相对论性 Rashba 效应。中心论点是：在破坏空间反演对称性（ISB）的 AM 中，Rashba 自旋劈裂的大小不再由 SOC 强度（通常 ~meV 量级）决定，而是由 NRSS 的能量尺度掌控，从而可用轻元素体系实现巨大的 Rashba 劈裂与高效电荷-自旋转换。作者进一步追问：这种由 NRSS 增强的 Rashba 能带是否能在真实材料中产生反常大的自旋 Edelstein 效应（SREE），并携带可通过 Néel 矢量调控的自旋极化。

## 研究背景（Background）

交变磁体是一类在实空间具有补偿磁矩（净磁化为零）、但在动量空间呈现非相对论自旋劈裂的新颖磁性相（Šmejkal et al. 2022; Krempaský Nature 2024; Lee PRL 2024 等），其 d/g 波自旋劈裂已在 RuO₂、MnTe、GdAlSi 等 ARPES 实验中被证实。此前 SOC 诱导的 AM 相对论现象研究集中在反常霍尔效应、磁光效应与 X 射线磁圆二色（XMCD），而自旋 Rashba 效应（SRE）虽已扩展至 AM（约 15 篇引文，如 RKKY、超导、自旋流理论），微观且普适的图像仍缺乏。传统 Rashba 体系中劈裂上限被 SOC 强度锁定（Bychkov-Rashba 1984；Manchon RMP 2019）， maximize 劈裂通常依赖重金属元素。本文的动机正是利用 AM 特有的 NRSS 这一“非相对论大能量尺度”突破该瓶颈，并通过轨道 Rashba 效应（ORE）建立 NRSS 与自旋织构之间的微观桥梁。

## 研究方法（Methods）

方法分三个层次：
1. **多轨道紧束缚模型**：二维 d 波 AM，方格子格 A/B 两套反自旋子格，每格 3 个轨道（d_xy, d_yz, d_zx），哈密顿量 Ĥ_AM = ĥ(k)τ̂_x + (Δ/2)(ℓ̂_y²−ℓ̂_x²)τ̂_z − Jτ̂_z n̂·σ̂ + λℓ̂·σ̂，其中 π 型跃迁 t=0.5 eV、交换 J=0.5 eV、晶体场 Δ 调控 NRSS（0–2 eV）、SOC λ=0.02 eV；ISB 通过反对称轨道间跃迁 γ（−0.05 eV）引入，动量空间给出轨道 Rashba 形式 α_OR = √2·aγ。
2. **自旋 Edelstein 效应计算**：基于线性响应公式（3a/3b）分别计算带内与带间贡献 δS，展宽 Γ=0.1 eV，并分解到子格 A/B 得均匀与交错分量；另构造仅交换项不同的铁磁对照模型（补充材料 S2）以隔离 NRSS 的独特作用。
3. **第一性原理验证**：对非中心对称 g 波 AM GdAlSi（空间群 I4₁md → 磁空间群 I4₁′m′d，磁点群 4′m′m，与模型一致）用 FLEUR（全势 LAPW）+ PBE-GGA + Gd 4f 的 U=7.0 eV + 二级变分 SOC（8×8×8 k 网格），经 Wannier90 插值在 400³ k 网格上计算 SREE，展宽 Γ=0.01 eV 由实验迁移率 μ≈700 cm²/V·s、m*≈0.1mₑ 推出的 τ≈0.04 ps 确定。

## 主要发现与核心结论（Main Results）

1. **三能标图像与增强机制**（Fig. 1, 3）：当 E_SOC < E_NRSS ≲ E_ISB 时，ISB 在两个自旋通道内独立诱导轨道 Rashba 杂化，弱 SOC 仅将 OAM 织构转为自旋织构，但自旋劈裂大小由 E_NRSS 支配（对比 Δ=0 时劈裂 ~2λ，Δ=2 eV 时被 γ 设定的轨道劈裂封顶，上限 ~E_ISB/2）；面内 Rashba 织构随 NRSS 增大而减弱、沿 Néel 矢量的自旋极化增强。代表参数下 α_SR ≈ 14 meV·Å。
2. **Fermi 面不对称与 SREE 增强**（Fig. 4）：NRSS 使相反螺旋度的两条 Fermi 面强烈不对称，抵消被破坏，δS_y 与 δS_x 同时大幅放大，且同时含均匀与交错分量（多方向自旋响应）；对照铁磁模型中 Δ 不产生任何增强——证明增强专属于动量依赖的交变磁性劈裂。Néel 矢量角度依赖满足 δS± = E_x[χ0±ŷ + χ1± n̂×ŷ + χ2± n̂×(n̂×ŷ)]，形式上等价于 Rashba 铁磁体的自旋轨道力矩场但无需净磁化。
3. **GdAlSi 定量验证**（Fig. 5）：DFT 能带显示面外 NRSS 自旋极化与面内 Rashba 织构共存，Fermi 面自旋切向锁定；在 Fermi 能级处 δS_y/E_x = 0.35 ℏÅ/V、δS_x/E_x = 0.11 ℏÅ/V，通过载流子调控可分别提升至 ~2.5 与 ~0.5 ℏÅ/V——可与 CuMnAs/Mn₂Au（0.05–0.1）和 Mn₃Sn（0.1–0.2）相比或更大，且与 SrTiO₃ 界面（计入 τ 差异 25 倍后）相当。候选材料还包括铁电/极性 AM（BaCuF₄、Ca₃Mn₂O₇）、应变 RuO₂ 薄膜及栅控 AM 异质结。

## 潜在研究方向（Future Directions）

**局限**：（i）全部结论来自紧束缚模型与 DFT 计算，SREE 数值依赖展宽 Γ（带内贡献 ∝ τ，GdAlSi 用 τ≈0.04 ps，与 SrTiO₃ 文献 τ=1 ps 直接比较有系统差）；（ii）GdAlSi 本征是 Weyl 半金属，Rashba 金属带需依赖掺杂/载流子密度调节才能兑现增强；（iii）磁各向异性、有限温度、无序散射等实验因素未纳入。**开放问题**：（i）机理对 d 波与 g 波之外的 AM 对称性（i 波、p 波等）如何泛化尚待检验；（ii）γ 可由栅压或应变主动调控，器件化路径（电写 Néel 矢量、自旋轨道力矩翻转）需要实验验证；（iii）与 ARPES 自旋分辨能带、圆二色及非线性光学探测的对接——特别是 NRSS–Rashba 相互作用对 Berry 曲率与非线性光学响应（如高次谐波）的反馈，本文完全未触及，是面向“Berry 曲率读出”课题的自然延伸。

---

**与课题的关联提示**：该文为“自旋劈裂对称性 × 相对论效应”相互作用的能量标度分析提供了范式（E_SOC / E_NRSS / E_ISB 三标度竞争），可直接迁移到 NRSS+Rashba 背景下 Berry 曲率/量子度规的非线性光学读出问题中（如 MnPS3 体系中 Rashba 背景对 HHG 指纹的干扰与利用）。

<!-- linsai-wikilinks -->
## 关联概念

- [[2608.20528]]
- [[MnPS3]]
- [[arpes]]
- [[general-berry-mnps3-rashba-20260816]]
- [[交变磁体]]
- [[强场超快]]
<!-- /linsai-wikilinks -->

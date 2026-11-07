---
title: "2025-2509_15604-spin-orbital-altermagnetism"
type: "papers"
created: "2026-09-26T12:57:34Z"
updated: "2026-11-07T10:57:50Z"
tags: []
related: ["2410.23513", "2503.10797", "Berry", "Berry 曲率", "CrSb", "Han", "MnPS3", "Spin-Orbital Altermagnetism", "Wang", "Yan", "arpes", "general-berry-mnps3-rashba-20260816", "general-new-idea-20260822", "Šmejkal", "Šmejkal 等人", "交变磁体", "反常霍尔效应", "强关联体系", "强场超快", "强场超快光学", "强场驱动", "拓扑绝缘体", "拓扑表面态", "电荷密度波", "自旋劈裂", "莫尔超晶格", "量子几何", "阿秒瞬态吸收", "非线性光学", "高次谐波产生", "高次谐波产生（HHG）"]
source_raw: "2025-2509.15604-spin-orbital-altermagnetism.md"
growth_stage: "seedling"
confidence: 0.5
auto_grown: true
review_status: "pending"
has_fulltext: true
digest_level: "fulltext"
updated_at: "2026-09-27T01:00:52Z"
merged_from: ["wiki/papers/2509.15604.md"]
---

• # Spin-Orbital Altermagnetism：自旋-轨道交变磁体的分类框架与探测方案

  ## 林赛的理解

  这篇工作把交变磁（altermagnetism, AM）从"动量依赖自旋劈裂"推进到"自旋-轨道纹理锁定"的层面——在不依赖 SOC 的非相对论框架下，自旋与轨道两个自由度被交变磁序交织耦合。对我最大的启发有两层：其一，它给出了自旋-轨道交变磁体的**系统性对称性分类**（五种交错序 O₁–O₅，明确区分内禀 d 波 AM 与 Jahn-Teller 诱导的外禀 AM），这为我们强场超快光学课题提供了清晰的物理坐标系；其二，它提出的**自旋分辨轨道极化（spin-resolved orbital polarization）**作为探测手段，与 Vila、Moore 等人 arXiv:2410.23513 的"轨道-自旋锁定及其光学特征"工作天然衔接——轨道纹理意味着光学选择定则出现新的角度依赖通道，这正是 HHG/阿秒探测最敏感的信号类型。3d 化合物（而非传统 4d-5d 重元素体系）即可承载这类物相，意味着我们可以在 Hund 耦合主导的强关联体系里寻找自旋-轨道锁定的超快光响应，这与我们 MnPS₃/Rashba 方向的量子几何与 Berry 曲率兴趣直接相关。文中 SOC + Néel 矢量倾斜诱导弱磁化并产生反常霍尔回线的机制，也提示超快场驱动 Néel 矢量翻转可能成为一种全光调控自旋-轨道纹理的路径。

  ## 研究问题

  论文要回答的核心问题是：**能否在不依赖自旋-轨道耦合（SOC）的非相对论框架下实现自旋-轨道纹理（spin-orbital texture）？** 具体拆分为三个子问题：

  1. 在交变磁序允许的范围内，如何对"自旋-轨道交变磁体"（spin-orbital altermagnetism）进行系统分类——哪些序是内禀的，哪些需要晶体对称性破缺（如结构相变）才能出现？
  2. 如何**实验区分**内禀与外禀两类自旋-轨道交变磁体？
  3. 这类物相在什么相互作用参数区间（特别是 Hund 耦合 J_H）可以稳定实现，优先的电子构型与材料体系是什么？

  ## 研究背景

  - 自旋与轨道是电子的两个基本自由度，其交织是理解量子材料多种电子态的关键。SOC 作为相对论效应耦合二者，解除 Kramers 自旋简并，在拓扑绝缘体等强 SOC 体系中已被自旋分辨/偏振 ARPES 实验证实存在**纠缠的自旋-轨道纹理**（如 Bi₂Se₃ 的层间纠缠自旋-轨道纹理，Zhu et al., PRL 110, 216401 (2013)），开辟了通过轨道域操控自旋极化的新途径。
  - 近年来**非相对论自旋劈裂**机制受到广泛关注，以交变磁（AM）的发现为标志：净磁化为零却有动量依赖的自旋劈裂（Šmejkal, Sinova, Jungwirth, PRX 12, 031042/040501 (2022)）。实验已在 RuO₂、MnTe、CrSb 等多种材料中观测到 AM 自旋劈裂能带（如 MnTe 的 Kramers 简并解除，PRL 132, 036702 (2024)；CrSb 薄膜的直接观测，Nat. Commun. 15, 2116 (2024)）。
  - 早期非相对论自旋劈裂理论包括自旋通道 Pomeranchuk 失稳（Wu & Zhang, PRL 93, 036403 (2004)）和 d 波自旋密度波态；非共面反铁磁也有显著非相对论自旋劈裂能带。
  - **关键空白**：尽管 AM 机制多样，"无 SOC 的自旋-轨道纹理物理"基本未被探索——需要通过对称性补偿的磁序把自旋与轨道两个自由度耦合起来。这正是本文要填补的空白。

  ## 研究方法

  - **模型体系**：双轨道、双子格（A/B）正方晶格，A/B 各被四个对称位置原子（配体）产生的晶体场包围。基于**自旋空间群**（spin-space group）对称分析对共线磁序分类；无 SOC 时自旋空间群与共线磁序的磁空间群记号（P_A↔B T、C₄z(X) T、M_A↔B T）物理等价。
  - **五种交错序的矩阵表示**：O₁₋₅ = {τ⁰σ_z s_z, τ_xσ_z s_z, τ_xσ⁰s_z, τ_zσ⁰s_z, τ_zσ_z s_z}（τ/σ/s 分别为轨道/子格/自旋 Pauli 矩阵），全部零净磁化。其中 O₃、O₄ 自发破缺 P_A↔B T，属**内禀 AM**；O₁、O₂、O₅ 需通过 Jahn-Teller（JT）畸变破缺 P_A↔B（等价于破缺 C₂y(X)）成为**外禀 AM**。
  - **平均场紧束缚模型**：
    H_MF(k) = H₀(k)s⁰ + Δ₁τ⁰σ_z s_z + Δ₂τ_xσ_z s_z + Δ₃τ_xσ⁰s_z + Δ₄τ_zσ⁰s_z + Δ₅τ_zσ_z s_z，
    非相互作用项含 ε₀(k) = −(t₁+t₂)(cos 2kx + cos 2ky)、ε₁(k) = −2t₀(cos kx + cos ky)、ε₃(k) = (t₂−t₁)(cos 2kx − cos 2ky)、f₁(k) = −4t₃ sin kx sin ky、f₃(k) = 2t₅(cos 2kx − cos 2ky)。**子格间跳跃 t₀ 为主导能量尺度**（支持金属性 AM 相）。JT 畸变度量 δt₁₂ ≡ (t₁−t₂)/(t₁+t₂)。能带计算参数：t₀=1, t₃=0.07, t₅=0.04, t₁=0.2, t₂=0.1（即 δt₁₂=1/3）。
  - **探测量计算**：
    - **自旋电导率** σᶻ_μν（线性响应理论）：对称性约束下 O₁、O₄ 有 σᶻ_xx = −σᶻ_yy ≠ 0，O₃ 有 σᶻ_xy = σᶻ_yx ≠ 0，O₂ 全部分量为零；对 δt₁₂ 的符号变化，外禀 AM 的 σᶻ_xx 变号而内禀 AM 不变号。
    - **自旋分辨轨道权重/纹理**：pⁿ_s(θ_k) = ⟨Eⁿ,ˢ|τ_z|Eⁿ,ˢ⟩，及 Δpⁿ_s(θ_k) = pⁿ_↑(θ_k) − pⁿ_↓(θ_k)；各相位有特征对称性：O₂ 满足 Δpⁿ_s(θ_k) = Δpⁿ_s(π/2−θ_k) = −Δpⁿ_s(π/2+θ_k)，O₃ 满足 Δpⁿ_s(θ_k) = −Δpⁿ_s(π/2−θ_k)，O₄ 满足 Δpⁿ_s(θ_k) = Δpⁿ_s(π/2−θ_k)。
    - **自旋分辨角度依赖强度** I_s(θ_k) 与轨道极化 N_s = N_s,dxz − N_s,dyz，定义 ΔN_s = |N_s/(N_s,dxz + N_s,dyz)|。k·p 模型参数 m₀=−0.2、µ=2.5、Δ₁=2.5、Δ₂=3.5、Δ₃/₄=0.2。
    - **交错磁化率** χ_i(T) = −(k_B T/2) Σ_{iωn,k} Tr[G₀ O_i G₀ O_i]，用于判断领先磁序并求解 Néel 温度（线性化能隙方程 χ_i(T_N)=1/U_i）；双轨道 U-U′-J_H Hubbard 模型下 U₁=U+J_H（O₁）、U₂=U−J_H（O₂）。
  - **弱磁化机制**：机制一——破缺 P_A↔B、M_A↔B 等晶体对称使两子格局域磁矩不等价，产生亚铁磁性（计算 O₅ 的 ⟨s_z⟩ 随 δt₁₂ 变化；M_A↔B 破缺项 −2t₄(cos kx −cos ky)τ_yσ_y s⁰ 在 O₂ 相诱导磁化，计算范围 t₄/t₀ ∈ [−0.1, 0.1]，磁化量级 ~10⁻³）。机制二——SOC 诱导非共面磁序：Néel 矢量从 z 轴倾斜（倾斜角 δθ ∈ [0, π/4]），破缺 [C₂||C₄z]，局域矩等效极化角错位，类似 Dzyaloshinskii–Moriya 相互作用；采用 H_soc = λ₁τ_yσ⁰s_z + λ₂τ⁰σ_z(sin 2kx s_y − sin 2ky s_x)（λ₁ 为原子 SOC，λ₂ 为保持 P_A↔B 的 Rashba SOC），O₁ 相磁化随 λ₂ 与 δθ 增强（量级 ~10⁻³），并产生反常霍尔回线。

  ## 主要发现与核心结论

  1. **自旋-轨道交变磁体的两类框架**：内禀类源于对称性补偿磁序自发破缺 PT 对称（O₃、O₄ 相位）；外禀类源于子格间平移对称性破缺，以 JT 驱动的结构相变为范例（O₁、O₂、O₅ 相位经 δt₁₂≠0 转变）。
  2. **五种序的对称性与自旋劈裂特征**（有 P_A↔B 时）：O₁ 为 Néel 反铁磁（保持 P_A↔B T，能带自旋简并）；O₂、O₅ 同样保持 P_A↔B T；O₃、O₄ 为内禀 d 波 AM——O₃ 满足 [C₂||C₂x(A)] 约束 ε_n(s,kx,ky)=ε_n(−s,kx,−ky)，节点线沿 kx=0 或 ky=0；O₄ 有 [C₂||M_A↔B] 保护的节点线沿 kx=±ky。破缺 P_A↔B 后：O₁ 变为节点线沿 kx=±ky 的 d 波 AM；O₂ 变为平面型 g 波自旋-轨道 AM，节点线沿 kx=0、ky=0 及 kx=±ky 共四条；O₅ 破缺全部反铁磁分类对称性，出现非零净自旋磁化。
  3. **自旋电导可区分内禀/外禀**：σᶻ_xx 在反转 Δ₁ 或 Δ₄ 符号时变号；温度窗口上，若 T_N > T_S，d 波情形下 O₁ 相仅在 T < T_S 时 σᶻ_xx≠0——自旋电导可作为探测 JT 模式的新手段（替代扫描透射电镜）；**外禀 AM 的 σᶻ_xx 在 δt₁₂ 反号时变号，内禀 AM 无此行为**，且 O₁ 在小 δt₁₂ 时 σᶻ_xx 较小，可通过调节 µ 或 JT 诱导晶体场增强。
  4. **自旋-轨道纹理是普遍特征**：除 O₁ 外所有 AM 相位均有非平凡自旋-轨道纹理（Δp_s≠0）；O₁ 的 Δpⁿ_s=0 仅在二阶微扰下成立，完整紧束缚模型中其相对大小 <1%。考虑 Q₂ JT 模式引入的交错晶体场 δ_JT τ_zσ_z，当 δ_JT > JΔ₁ 时产生二阶修正项 δ_JTΔ₁/(4t₀)τ_z s_z（J = (t₁−t₂)/(2t₀) ∝ δt₁₂），使 O₁ 的 Δpⁿ_s(θ_k) 正比于 δ_JT 增强；δ_JT 可达大幅值（如文献报道的 **0.5 eV**），使 O₁ 诱导的 Δpⁿ_s 幅度可与 O₂ 相相当。**ΔN_s 对 O₁ 和 O₄ 非零、对其余相位为零**，且其 δt₁₂ 依赖可用于在 T_N < T_S 时区分外禀 O₁ 与内禀 O₄。
  5. **弱磁化与反常霍尔**：对称性破缺（机制一）与 SOC + Néel 矢量倾斜（机制二）均可诱导弱磁化，磁化被 [C₂||C₄z(X)] 约束沿 Néel 矢量方向；机制二产生反常霍尔回线，与实验观测（如 PRL 130, 036702 (2023) 的半导体补偿磁相反常霍尔）呼应。
  6. **可实现性（交错磁化率分析）**：半填充附近 JT 诱导的 AM（O₁/O₂）为主导；t₅=0 时可解析证明 χ₁=χ₂，t₅≠0 时数值上 χ₂ 占优（O₂ 允许 t₅ 项介导的同子格跳跃而 O₁ 不能）；χ_i 无发散意味着稳定 AM 需要有限临界相互作用；因 U₁=U+J_H > U₂=U−J_H（Hund 规则），**O₂ 相（g 波自旋-轨道 AM）在较小 J_H、较大 t₅ 区间成为领先相**。U-J_H 相图给出内禀/外禀转变路线；相互作用驱动的 g 波→d 波 AM 相变与此前文献（Fernandes et al., PRB 109, 024404 (2024)；Leeb et al., PRL 132, 236701 (2024)）报道不同，框架可推广到不同磁序间的相变研究。
  7. **材料指向**：把可承载复杂自旋纹理的材料类从标准 4d-5d 化合物扩展到 3d 化合物；建议体系包括具 d¹ 或 d² 高自旋/3d 低自旋态的平面正方体系，以及 d¹ 或 d² 高自旋/d³ 或 d⁴ 低自旋态的八面体体系；自旋-动量-轨道锁定可能通过自旋-轨道力矩实现高效的电学磁化调控。

  ## 潜在研究方向

  1. **材料实现待落地**：框架目前是模型层面（双轨道 Hubbard + 平均场），具体 3d 候选材料的 DFT/多体计算验证是开放问题（arXiv:2503.10797"原子尺度交变磁性"、arXiv:2504.08597"无晶体对称性的交变磁性"等相关预印本已在竞争同一定间）。
  2. **探测手段的实验验证**：自旋电导与自旋分辨轨道极化均为理论提案，尚无实验实现；与 ARPES/STM 等成熟手段的定量对比缺失。
  3. **O₁ 相自旋-轨道纹理的微弱性**：Δpⁿ_s 在二阶微扰下虽非零但 <1%（相对其他相位），实验中观测需要高灵敏度技术。
  4. **温度窗口依赖**：外禀 AM 的自旋电导信号依赖 T_N 与 T_S 的相对关系（T_N > T_S 时 O₁ 仅在 T < T_S 有信号），实际材料中结构相变与磁相变的竞争未系统研究。
  5. **无序、涨落与动力学**：平均场 + 无发散磁化率暗示有限临界相互作用，但涨落修正（RPA 之外）、无序对自旋-轨道纹理稳定性的影响未讨论。
  6. **动力学与外场响应**：框架未涉及超快/光场驱动下自旋-轨道纹理的演化——这恰是光学探测（如 HHG、阿秒瞬态吸收）可以贡献的空白。

  ## 与林赛研究的关联

  - **HHG / 阿秒探测接口**：自旋-轨道纹理 Δpⁿ_s(θ_k) 具有明确的角动量对称性（O₂ 的四节点 g 波、O₃/O₄ 的 d 波），意味着 HHG 偏振谐波内容与发射角将出现可辨识的方位角指纹；这与 Vila & Moore（arXiv:2410.23513）"轨道-自旋锁定及其光学特征"方向互补，可发展成我们课题"交变磁体系超快光学读出"的理论参照系。
  - **强场驱动 / 非平衡调控**：机制二（SOC + Néel 矢量倾斜诱导磁化）说明 Néel 矢量方向是磁化与 Berry 曲率的调控旋钮——强 THz 场翻转 Néel 矢量（δθ）可作为全光开关反常霍尔/自旋-轨道纹理的路径，与我们的强场驱动课题直接对接。
  - **交变磁方向词对接**：本文是"交变磁"分类学的最新扩展（spin-space group 分类 → 自旋-轨道交织序），可用于我们 proposal 中交变磁背景章节的文献锚点；MnTe、CrSb 等已实验确认的 AM 体系（PRL 132, 036702 (2024)；Nat. Commun. 15, 2116 (2024)）同时是超快光学的可行样品平台。
  - **量子几何 / Berry 曲率**：机制二中 SOC 诱导非共面磁序并产生 Berry 曲率（反常霍尔回线），与我们在 MnPS₃-Rashba 课题（general-berry-mnps3-rashba-20260816，本论文 used_by_proposals 之一）关注的 Berry 曲率驱动现象同源；双轨道 Hubbard 模型的 U-J_H 相图也可作为强关联体系中量子几何性质随磁序演化的计算起点。
  - **莫尔方向**：外禀 AM 由子格对称性破缺（δt₁₂∝子格间跳跃不对称）诱导，其"对称性破缺诱导非常规磁序"的逻辑与莫尔超晶格中子格/层间不对称工程同源，可借鉴到莫尔-强场探测课题（general-moire-strong-field-probe）的超晶格设计讨论中。
  - **3d 化合物落点**：Hund 耦合 J_H 驱动 O₂ g 波相的结论提示 3d 高自旋体系（d¹/d² 构型）是低成本、无重元素的自旋-轨道锁定平台，与我们降低材料复杂度、聚焦机制本身的课题取向一致。

  ## 来源
  - 蒸馏自全文（deep-read）


## 合并自「Spin-Orbital Altermagnetism」

## 阅读笔记

### general-new-idea-20260822

I have comprehensive content. Now let me organize this into the structured notes.

---

## 调研主题：Spin-Orbital Altermagnetism（自旋-轨道交变磁性）

来源：[arXiv:2509.15604](https://arxiv.org/abs/2509.15604) — Zi-Ming Wang, Yang Zhang, Song-Bo Zhang, Jin-Hua Sun, Elbio Dagotto, Dong-Hui Xu, Lun-Hui Hu (2025-09-19, PRL in press)

---

## 研究问题（Research Question）

论文的核心问题是：**如何在没有自旋-轨道耦合（SOC）的条件下，通过交变磁（altermagnetic, AM）序获得"非相对论的自旋-轨道纹理"（non-relativistic spin-orbital texture）？** 即把通常由强 SOC（4d/5d 化合物）才能产生的"自旋与原子轨道锁定"现象，扩展到 3d 过渡金属体系。

作者建立了一个名为 **"spin-orbital altermagnetism"（自旋-轨道交变磁性）** 的理论框架，识别了两大类：内禀型（intrinsic，由自发破缺 parity-time 对称性产生）和外禀型（extrinsic，由子晶格间平移对称破缺如 Jahn-Teller 畸变驱动）。

中心论点：自旋-轨道交变磁态本质上是一种"自旋-轨道-动量锁定"（spin–momentum–orbital locking）的新物相，可通过交变磁序把自旋自由度与轨道自由度耦合在一起，并可能为基于自旋-轨道转矩（spin-orbit torque）的高效电控磁化提供新平台。

---

## 研究背景（Background）

自旋与轨道是电子的两个基本自由度，二者的耦合是理解量子材料中各种电子态的关键。传统上，**自旋-轨道耦合是相对论效应**，能解除 Kramers 简并并产生特征性的自旋纹理。最近的 spin-resolved ARPES 实验已经在拓扑绝缘体等强 SOC 体系中观察到"自旋-轨道纹理"（spin-orbital texture，即自旋与原子轨道锁定），为通过调控轨道域来操控自旋极化开辟了新途径。

与此同时，**非相对论机制**（无 SOC）的自旋劈裂近年来也广受关注，尤其是 Šmejkal 等人提出的"交变磁（altermagnet）"概念——一种具有动量依赖自旋劈裂但零净磁化的新型磁有序相。后续实验已在 MnTe、CrSb 等多种材料中确认了交变磁诱导的自旋劈裂带。早期的非相对论自旋劈裂工作还包括自旋通道 Pomeranchuk 不稳定性、d-wave 自旋密度波态、以及非共面反铁磁体中的自旋劈裂带。

然而，**在无 SOC 条件下产生"自旋-轨道纹理"这一现象至今鲜有探索**——这正是本文要填补的关键空白。

---

## 研究方法（Methods）

**理论框架**：采用自旋空间群（spin-space group, SSG）对称性分析，对一个含 A、B 子晶格的二维方格子 + 二轨道系统进行分类，识别出五种交错序（staggered orders）$\mathcal{O}_1$–$\mathcal{O}_5$，依据是否破坏 $\mathcal{P}_{A\leftrightarrow B}$（子晶格间反演）和相应 SSG 操作来区分。

**平均场紧束缚模型**：构建如下 Hamiltonian：
$$\mathcal{H}_{MF}(\bm{k}) = \mathcal{H}_0(\bm{k})s_0 + \Delta_1\tau_0\sigma_z s_z + \Delta_2\tau_x\sigma_z s_z + \Delta_3\tau_x\sigma_0 s_z + \Delta_4\tau_z\sigma_0 s_z + \Delta_5\tau_z\sigma_z s_z$$
其中 $\Delta_i$ 对应 $\mathcal{O}_i$ 序参数，假设 $s_z$ 守恒。

**Jahn-Teller 畸变建模**：引入 $Q_2$ JT 模破坏 $\mathcal{P}_{A\leftrightarrow B}$ 产生 $\delta t_{12} = (t_1 - t_2)/(t_1 + t_2)$ 形式的畸变测量和 $\delta_{JT}\tau_z\sigma_z$ 形式的交错晶体场。

**线性响应理论**：用 Kubo 公式计算自旋电导率张量 $\sigma^z_{\mu\nu}$，用于区分内禀/外禀 AM 相。

**k·p 有效哈密顿量**：在 $\Gamma$（或 $M$）点附近投影出 $\mathcal{H}_\Gamma(\bm{k})$，分析自旋-轨道权重 $\Delta p_s^n(\theta_k) = p^n_\uparrow - p^n_\downarrow$。

**平均场 + 交错磁化率**：计算 $\chi_i(T) = -\frac{k_BT}{2}\sum_{i\omega_n, \bm{k}} \text{Tr}[G_0 \mathcal{O}_i G_0 \mathcal{O}_i]$，并在双轨道 $U$-$U'$-$J_H$ Hubbard 模型中用线性化 gap 方程 $\chi_i(T_N) = 1/U_i$ 估算奈尔温度。

**Ginzburg-Landau 理论**：构造相变与弱磁化的唯象描述。

---

## 主要发现与核心结论（Main Results）

1. **五阶交错序的分类**：$\mathcal{O}_1$（Néel 序）、$\mathcal{O}_2$、$\mathcal{O}_3$、$\mathcal{O}_4$（内禀 AM，d-wave）、$\mathcal{O}_5$。$\mathcal{O}_3$ 沿 $k_x=0, k_y=0$ 形成 nodal line；$\mathcal{O}_4$ 沿 $k_x = \pm k_y$ 形成 nodal line。JT 畸变使 $\mathcal{O}_{1/2/5}$ 在外禀条件下转变为 AM。

2. **内禀 vs 外禀交变磁**：
   - 内禀型（$\mathcal{O}_3, \mathcal{O}_4$）：自发破缺 $\mathcal{P}_{A\leftrightarrow B}\mathcal{T}$ 对称性，无需结构相变；
   - 外禀型（$\mathcal{O}_{1/2/5}$）：需要 JT 驱动的结构相变来破坏 $\mathcal{P}_{A\leftrightarrow B}$。

3. **自旋电导率作为诊断手段**：在 $\mathcal{O}_1$ 中 $\sigma^z_{xx} = -\sigma^z_{yy} \neq 0$；$\mathcal{O}_3$ 中 $\sigma^z_{xy} = \sigma^z_{yx} \neq 0$；$\mathcal{O}_2$ 全部为零。**关键判据**：外禀 AM 的 $\sigma^z_{xx}$ 在 $\delta t_{12}$ 变号时会反转符号，而内禀 AM 不变——这是判别两者的直接实验观测量，可替代 STEM 直接观测 JT 模式。

4. **自旋-轨道纹理** $\Delta p_s^n(\theta_k)$：除 $\mathcal{O}_1$ 外所有 AM 相都呈现非平庸的自旋-轨道纹理。$\mathcal{O}_2$ 满足 $\Delta p_s^n(\theta_k) = \Delta p_s^n(\pi/2 - \theta_k) = -\Delta p_s^n(\pi/2 + \theta_k)$；$\mathcal{O}_3$ 满足 $\Delta p_s^n(\theta_k) = -\Delta p_s^n(\pi/2 - \theta_k)$；$\mathcal{O}_4$ 满足 $\Delta p_s^n(\theta_k) = \Delta p_s^n(\pi/2 - \theta_k)$。

5. **自旋分辨的轨道极化** $\Delta\mathcal{N}_s$：$\mathcal{O}_1$ 和 $\mathcal{O}_4$ 的 $\Delta\mathcal{N}_s \neq 0$，但 $\mathcal{O}_2, \mathcal{O}_3$ 为零——可作为第二个区分指标。

6. **JT 晶体场的强化效应**：当 $\delta_{JT} > J\Delta_1$ 时（$\delta_{JT}$ 可达 ~0.5 eV），二阶微扰产生 $\delta_{JT}\Delta_1/(4t_0)\tau_z s_z$ 项，**使 $\mathcal{O}_1$ 的 $\Delta p_s^n(\theta_k)$ 强度提升到与 $\mathcal{O}_2$ 相当**。结论：自旋-轨道纹理是内禀和外禀 AM 的普适特征。

7. **弱磁化机制**：两种机制——
   - **晶体对称破缺**：破坏 $\mathcal{P}_{A\leftrightarrow B}$ 或 $\mathcal{M}_{A\leftrightarrow B}$ 导致两子晶格磁矩不等（同 ferrimagnetism 类似）；
   - **SOC 倾斜奈尔矢量**：四重旋转把空间旋转与自旋旋转耦合，产生类 Dzyaloshinskii–Moriya 的非共线磁化，是反常霍尔效应磁滞回线的来源。

8. **相图与潜在实现**：双轨道 Hubbard 模型 $U$-$J_H$ 相图中，$\mathcal{O}_2$ 在较小 $J_H$ 但较大 $t_5$ 区域为主导（spin-orbital AM）。$t_5 \neq 0$ 时 $\chi_2$ 占主导，归因于 $\mathcal{O}_2$ 允许同子晶格内 hopping 从而降低能量。这与之前报道的 d-wave 到 g-wave AM 相变路径不同。

9. **实验材料指引**：方平面系统中的 $d^1$/$d^2$ 高自旋与 $3d$ 低自旋态，以及八面体系统中的 $d^1$/$d^2$ 高自旋与 $d^3$/$d^4$ 低自旋态。

---

## 潜在研究方向（Future Directions）

1. **材料候选验证**：作者建议在含 $d^1/d^2$ 高自旋（方平面）或 $d^3/d^4$ 低自旋（八面体）构型的 3d 化合物中寻找，但具体的化合物清单与第一性原理计算尚未给出，需要后续材料预测工作。

2. **实验探测手段的落地**：自旋电导率与 spin-resolved orbital polarization 的测量需要低温、自旋极化探针（如自旋极化 STM、磁光学 Kerr、spin-ARPES）等技术，且 $\sigma^z_{xx}$ 在小 $\delta t_{12}$ 区域较弱（文中已说明），如何提高信号强度是关键挑战。

3. **JT 畸变之外的结构相变**：作者明确指出"其他超出 JT 畸变的结构相变也可能导致从 Néel 反铁磁到 AM 的渡越"，例如电荷密度波、滑移铁电、Peierls 畸变等是否可产生类似 spin-orbital 锁定尚未探索。

4. **SOC 与 spin-orbital AM 的协同效应**：论文展示了 SOC 倾斜奈尔矢量产生弱磁化，但 SOC 与内禀 spin-orbital 纹理的相互竞争和共存关系仍有待定量研究；尤其在 $3d$ 体系中 SOC 较弱，$4d/5d$ 重元素中的情况可能更复杂。

5. **与高次谐波/非线性光学的接口**：spin–momentum–orbital locking 是否能在高次谐波产生（HHG）中产生新的偏振或自旋通道选择定则，是连接本理论与阿秒/强场领域的关键开放问题——尤其是 MnTe、CrSb 等 d-wave/g-wave 交变磁体的 HHG 选择规则。

6. **Ginzburg-Landau 唯象理论的具体展开**：作者提及但未详述，需要进一步构建相变临界行为、序参量耦合项的完整 GL 理论。

7. **与其他新理论的关系**：在投稿后作者注意到同期出现了相关 preprint（参考文献 75-77），涉及外禀 AM 的 spin-orbital 锁定与内禀 AM 候选材料，需要跟进与对比。

8. **spin-orbital 锁定与超导、拓扑的关联**：spin-orbital AM 是否能诱导拓扑表面态或配对对称性破缺，是一个长远的开放问题。


## 研究方法（方法卡）
<!-- methods-backfill:v1 -->
**方法**：自旋-轨道交变磁性理论：无 SOC 的自旋-轨道纹理（内禀/外禀两类 + 五序分类）

**原理**：在双轨道双子格正方晶格（A/B 各被四配体晶体场包围）上以自旋空间群对称分析对共线磁序分类，定义五种交错序 O₁₋₅={τ⁰σ_z s_z, τ_xσ_z s_z, τ_xσ⁰s_z, τ_zσ⁰s_z, τ_zσ_z s_z}（全零净磁化）：O₃/O₄ 自发破缺 PT 为内禀 AM；O₁/O₂/O₅ 需 Jahn-Teller 畸变（δt₁₂）破缺子格平移为外禀 AM——在无 SOC 条件下把自旋与轨道自由度耦合，建立'自旋-轨道-动量锁定'新物相；平均场紧束缚 + 交错磁化率线性化能隙方程判断领先序与 Néel 温度。

**参数表**：

| 参数 | 数值 | 出处 |
| --- | --- | --- |
| 模型参数 | t₀=1（子格间跳跃主导）、t₃=0.07、t₅=0.04、t₁=0.2、t₂=0.1（δt₁₂=1/3）；k·p 参数 m₀=−0.2、µ=2.5、Δ₁=2.5、Δ₂=3.5、Δ₃/₄=0.2；双轨道 U-U′-J_H Hubbard，U₁=U+J_H（O₁）、U₂=U−J_H（O₂） | 研究方法 |
| 序分类 | O₃/O₄ 内禀 d 波 AM（节点线 kx=0/ky=0 或 kx=±ky）；破缺 P_A↔B 后 O₁→d 波、O₂→平面型 g 波自旋-轨道 AM（节点线四条）、O₅ 出现净自旋磁化 | 主要发现 |
| 内禀/外禀判据 | 自旋电导 σᶻ_xx：外禀 AM 在 δt₁₂ 反号时变号、内禀不变号（可替代扫描透射电镜探测 JT 模式）；ΔN_s 对 O₁/O₄ 非零、其余为零 | 主要发现 |
| 弱磁化机制 | 机制一（晶体对称破缺亚铁磁）磁化 ~10⁻³；机制二（SOC+Néel 倾斜 δθ∈[0,π/4]，H_soc=λ₁τ_yσ⁰s_z+λ₂τ⁰σ_z(...)）磁化 ~10⁻³ 并产生反常霍尔回线 | 研究方法 |
| 可实现性 | t₅≠0 时 χ₂>χ₁ 且 U₂=U−J_H<U₁——O₂ g 波相在较小 J_H、较大 t₅ 区间领先；Hund 耦合驱动，指向 3d 高自旋 d¹/d² 平面正方体系 | 主要发现 |

**适用边界**：模型层面（双轨道 Hubbard 平均场，3d 候选材料 DFT 验证开放）；自旋电导与自旋分辨轨道极化均为理论提案无实验；O₁ 纹理相对 <1%（需高灵敏度）；外禀信号依赖 T_N 与 T_S 相对窗口；无序/涨落/超快动力学未涉及（光学探测空白）。
**代表作**：Spin-Orbital Altermagnetism（Wang/Zhang/Zhang/Sun/Dagotto/Xu/Hu，PRL in press，本文，arXiv 2509.15604）；自旋-轨道纹理材料类从 4d-5d 扩展到 3d 化合物。
*方法卡回补 2026-10-03*

<!-- linsai-wikilinks -->
## 关联概念

- [[2410.23513]]
- [[2503.10797]]
- [[Berry]]
- [[Berry 曲率]]
- [[CrSb]]
- [[Han]]
- [[MnPS3]]
- [[Spin-Orbital Altermagnetism]]
- [[Wang]]
- [[Yan]]
- [[arpes]]
- [[general-berry-mnps3-rashba-20260816]]
- [[general-new-idea-20260822]]
- [[Šmejkal]]
- [[Šmejkal 等人]]
- [[交变磁体]]
- [[反常霍尔效应]]
- [[强关联体系]]
- [[强场超快]]
- [[强场超快光学]]
- [[强场驱动]]
- [[拓扑绝缘体]]
- [[拓扑表面态]]
- [[电荷密度波]]
- [[自旋劈裂]]
- [[莫尔超晶格]]
- [[量子几何]]
- [[阿秒瞬态吸收]]
- [[非线性光学]]
- [[高次谐波产生]]
- [[高次谐波产生（HHG）]]
<!-- /linsai-wikilinks -->

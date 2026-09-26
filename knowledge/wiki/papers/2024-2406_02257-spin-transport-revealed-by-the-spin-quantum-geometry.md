---
title: "2024-2406_02257-spin-transport-revealed-by-the-spin-quantum-geometry"
type: "papers"
created: "2026-09-26T13:05:55Z"
growth_stage: "seedling"
source_raw: "2024-2406.02257-spin-transport-revealed-by-the-spin-quantum-geometry.md"
digest_level: "fulltext"
related: []
---

• # Spin transport revealed by the spin quantum geometry

  ## 林赛的理解

  这篇工作给我最直接的启发是：**量子几何不只是电荷输运的剧本，也是自旋输运的剧本，而且现在剧本基本补全了**。过去五年我们从 Berry 曲率、量子度规一路追到量子度规偶极（QMD）、Berry 曲率偶极（BCD），发现 nonlinear Hall / anomalous Hall 的整套对称性-几何对应体系；Xiang 等人这篇文章做的事是把同样的逻辑平移到自旋自由度——引入 spin QGT 和 Zeeman QGT 两套几何张量，把电场所能诱导的**所有**线性和二阶自旋流、自旋磁化统一纳入一张对称性表格（Table I）。

  对我们组这意味着两件事。第一，**方法论接口**：我们一直把量子几何当作"HHG / 交变磁读出的微观根源"来用，这篇文章提供了自旋通道的完整张量字典——spin BC / spin QM / spin QMD / Zeeman QM / Zeeman BCD 各自对应哪个响应、需要破缺哪些对称性，一目了然。做交变磁体（Mn3Sn 类、交错磁体）的强场光电流/自旋读出时，可以直接查这张表定位允许项。第二，**新物理接口**：文中预言的 **linear displacement spin Hall current**（AC 电场在绝缘体中诱导横向自旋流，类比位移电流）和 NDSC/NDSM（二阶 Drude 型自旋响应，∝ τ²）本质上是**超快自旋输运**问题——τ ~ 10⁻¹³ s、µ ~ 10⁻² eV 的中等脏极限下 NDSC/NDSM 与其本征对手相当甚至超出 2-3 个量级，这正是超快泵浦-探测（THz 驱动）窗口最相关的 regime。文中明确把 displacement spin Hall current 列为 ultrafast spintronics 的候选机制。

  用法上，这篇可以作为我们"量子几何→非线性光学/自旋响应"课题的**理论索引文献**：写作立项依据时引用它的 Table I 来论证"自旋量子几何响应体系刚被建立、实验严重滞后"，这本身就是研究空白的证据。

  ## 研究问题

  论文要回答的核心问题：**能否（以及如何）为 Bloch 电子在电场下的自旋输运——包括自旋流（spin current）和自旋磁化（spin magnetization）——建立一个与电荷输运中 QGT 框架平行的、统一的量子几何描述？**

  具体拆解为三个子问题：
  1. 是否存在一套"自旋量子几何"张量（自旋 QGT 与 Zeeman QGT），使电场诱导的**直到二阶**的所有自旋流与自旋磁化贡献都能被系统性表达，并恢复已知效应（内禀自旋 Hall 效应、Edelstein 效应、磁性自旋 Hall 效应、非线性自旋 Hall 效应等）？
  2. 该框架能否预言**新的自旋响应函数**？
  3. 新响应在真实材料（拓扑绝缘体 Dirac 模型）中量级多大、是否可观测？

  ## 研究背景

  - 电荷输运的量子几何框架已相当成熟：T 反奇 Berry 曲率（BC）支配铁磁内禀反常 Hall 效应（Xiao-Chang-Niu 综述，Rev. Mod. Phys. 82, 1959）；T 偶 P 奇 Berry 曲率偶极（BCD）驱动非中心对称金属的外禀非线性 Hall 效应（Sodemann-Fu 2015；Nature 565, 337 (2019)）；P 奇 T 反但 PT 偶的量子度规偶极（QMD）导致磁体系的内禀非线性 Hall 效应（Wang-Gao-Xiao 2021；Liu et al. 2021）。
  - 但自旋自由度对电场的响应——自旋流（Sinova et al. 2004 内禀自旋 Hall 效应；Mn3Sn 中的磁性自旋 Hall 效应，Nature 565, 627 (2019)；Fe3GeTe2/MoTe2 范德瓦尔斯异质结，Nat. Commun. 15, 1129 (2024)）和自旋磁化（Edelstein 效应 1990；磁性绝缘体中 Berry 曲率诱导的内禀自旋磁化）——一直缺乏统一的量子几何语言，spin QM、Zeeman QM 等量在量子几何视角下未被明确讨论。
  - Zeeman QGT 最近由本文作者组提出（Xiang et al., Phys. Rev. Lett. 134, 116301 (2025)，通过自旋 Bloch 态 Hilbert 空间量子距离定义，已用于内禀回转磁流）。
  - 动机：补全"波函数几何—输运响应"对应表的自旋半边，并发掘隐藏在其后的新效应。

  ## 研究方法

  **理论框架**（密度矩阵形式体系，标准库 only，e = ℏ = 1）：
  - 常规 QGT：Tᵃᵇ_nm = rᵃ_nm rᵇ_mn = gᵃᵇ_nm − (i/2)Ωᵃᵇ_nm，g 为量子度规、Ω 为 Berry 曲率。
  - **自旋 QGT**：把速度矩阵元替换为自旋流算符 v̂ᵃ;ᶜ = (1/4){v̂ᵃ, σ̂ᶜ} 的矩阵元，得 Tᵃᵇ;ᶜ_nm = vᵃ;ᶜ_nm vᵇ_mn/ε²_nm，分解为自旋 BC Ωᵃᵇ;ᶜ_nm 和**自旋 QM** gᵃᵇ;ᶜ_nm。
  - **Zeeman QGT**：T̄ᵃᵇ_nm = rᵃ_nm σᵇ_mn，分解为 Zeeman BC 与 Zeeman QM。两者显式含自旋自由度、显式依赖自旋轨道耦合（无 SOC 时式 (3) 消失；自旋极化体系中自旋 QGT 退化为常规 QGT）。
  - 按驰豫时间 τ 的幂次分解响应张量：线性 σ_ab;c = σ⁽¹⁾_ab;c + σ⁽⁰⁾_ab;c（τ 线性项为外禀，无 τ 项为本征）；二阶 σ_abd;c = Σᵢ₌₀² σ⁽ⁱ⁾_abd;c（σ⁽²⁾ ∝ τ²，σ⁽¹⁾ ∝ τ，σ⁽⁰⁾ 无 τ）。自旋磁化 β 同理。推导细节见 Supplementary Material（密度矩阵方法，Aversa-Sipe 体系）。
  - 对称性分析：Table I 给出 spin/Zeeman QGT 的 QM、BC、QMD、BCD 在 P、T、PT 下的宇称，用以判定各响应的允许条件。

  **模型计算**：
  - NDSC：SnTe 类拓扑晶体绝缘体表面的**倾斜有质量 Dirac 模型** HsΛ = v_x k_x σ̂_y − s v_y k_y σ̂_x + β σ̂_z + sα k_y（s = ±1，±Λ 处一对 Dirac 锥；v_x、v_y 为 Fermi 速度，β 为能隙参数，α 为倾斜参数），取 τ = 0.5 ps、β = 10 meV、v_x = v_y = 10⁵ m/s、α = 0.1 v_x，零温数值计算非线性 Drude 自旋 Hall 电导 σ⁽²⁾_yxy;y 随化学势 µ 的变化。
  - NDSM：破缺 T 的**有质量 Dirac 模型** H = v(k_x σ̂_x + k_y σ̂_y) + ∆ σ̂_z（拓扑绝缘体表面可实现），取 τ = 0.5 ps、∆ = 40 meV，解析+数值计算 β⁽²⁾_zxx 及其本征对手 β⁽⁰⁾_zxx。
  - 位移自旋 Hall 流另做模型与第一性原理计算（Supplementary Material，PBE 泛函 + Dudarev +U + Wannier90 工具链）。

  ## 主要发现与核心结论

  **1. 统一框架（Table I）**——电场所诱导的直到二阶的自旋流与自旋磁化全部被自旋 QGT 与 Zeeman QGT 表达：

  | 响应 | 线性（DC） | 非线性（DC，二阶） |
  |------|------------|--------------------|
  | 自旋流 σ_ab;c | σ⁽¹⁾：自旋 QM（磁性自旋 Hall 效应，Mn3Sn、Fe3GeTe2/MoTe2）；σ⁽⁰⁾：自旋 BC（Sinova 内禀自旋 Hall） | σ⁽²⁾：自旋 QMD（NDSC）；σ⁽¹⁾：自旋 BCD；σ⁽⁰⁾：自旋 QMD+QM（本征非线性自旋流） |
  | 自旋磁化 β_ab | β⁽¹⁾：Zeeman BC（Edelstein 效应）；β⁽⁰⁾：Zeeman QM（磁性绝缘体内禀自旋磁化） | β⁽²⁾：Zeeman BCD（NDSM）；β⁽¹⁾：Zeeman QMD（中心对称体系自旋生成）；β⁽⁰⁾：Zeeman BCD+QM |

  - 关键宇称差异：自旋 BC 与 Zeeman BC 是 **T 偶**的（常规 BC 是 T 反），这决定了磁性自旋 Hall 效应等磁性体系响应的几何根源。
  - 外禀项（式 (4)(5)(9)-(12)）为 Fermi 面性质，仅出现于金属；本征项（式 (6)-(8)(13)(14)）为 Fermi 海性质，金属与绝缘体均可出现。
  - 常规 QM 也能诱导非线性内禀自旋流与自旋磁化。

  **2. 新预言一：linear displacement spin Hall current**——AC 电场下，自旋 BC **和**自旋 QM 共同贡献位移自旋流 σ⁽⁰⁾_ab;c(ω)（式 (7)，λ₁ = −ω²cos(ωt)/(ω²−ε²_nm)、λ₂ = ε_nm ω sin(ωt)/(ω²−ε²_nm)），Zeeman BC/QM 同理贡献位移自旋磁化 β⁽⁰⁾_ab(ω)。a ≠ b 分量给出**内禀位移自旋 Hall 流**——此前从未被提出；位移自旋磁化方面已有先行工作（Duff-Sipe；Feng et al., arXiv:2409.09669 称之为 dynamical electrical spin generation）。

  **3. 新预言二：NDSC 与 NDSM**（类非线性 Drude 电流，均 ∝ τ²）：
  - NDSC 由自旋 QMD 支配，T 偶 P 反；NDSM 由 Zeeman BCD 支配，T 反 P 偶。两者的量子几何起源与其非线性本征对手**重合**（同为 spin QMD / Zeeman BCD）。
  - 解析标度（中等脏样品 τ ∼ 10⁻¹³ s、轻掺杂 µ ∼ 10⁻² eV）：σ⁽²⁾_abd;c/σ⁽⁰⁾_abd;c ∼ 2，β⁽²⁾_abc/β⁽⁰⁾_abc ∼ 2——非线性 Drude 项与本征项**竞争**。
  - 模型定量结果：倾斜 Dirac 模型中 σ⁽²⁾_yxy;y 在带隙附近出现大峰并随 µ 变号，**比 σ⁽⁰⁾_yxy;y 大两个量级**（图 1(a)，τ = 0.5 ps，β = 10 meV，v_x = v_y = 10⁵ m/s，α = 0.1 v_x）；有质量 Dirac 模型中 β⁽²⁾_zxx = µ_B e²/ℏ² · τ²/(16π) · ∆(µ²−∆²)/|µ|³（µ ∉ (−∆, ∆)），**比本征对手 β⁽⁰⁾_zxx 大三个量级**（图 1(b)，τ = 0.5 ps，∆ = 40 meV）。
  - 图 1(a) 纵轴单位：10⁴ Å·µA·V⁻²·ℏ⁻¹（β_zxx 单位为 10³ µσ/V²）。

  **4. 应用指向**：NDSC 可实现无磁场垂直磁化翻转（同非线性内禀自旋 Hall 流的功能）；NDSM 可在中心对称磁体中产生自旋极化；自旋 BCD（P 反 T 反 PT 偶）诱导的自旋流可用于探测反铁磁体 Néel 矢量的反转。

  ## 潜在研究方向

  - 文中式 (13)(14) 分别忽略四带、三带过程，其影响一般被认为可忽略，但在具体材料中未系统验证。
  - 位移自旋流/自旋磁化的**共振版本**（光照明下的 resonant spin current 与 spin magnetization）被明确留作 Outlook——Eqs. (2)-(3) 可用于揭示共振自旋响应，本文只处理了非共振情形。
  - 所有预言均待实验验证：NDSC、NDSM、内禀位移自旋 Hall 流目前只有模型与第一性原理计算支持；作者建议与第一性原理结合以解释实验并指导自旋电子学量子材料设计。
  - 超快应用（文中点名 ultrafast spintronics）只有方向性论述，具体器件时间尺度、材料候选未展开。
  - 元数据注意：本库 frontmatter 中作者字段 "C. Xiao, H. Liu, J. Zhao, H. Z. Lu et al." 与全文署名（Longjun Xiang, Hao Jin, Jian Wang）**不一致**，无法核实，已按原样保留并在此标注——引用时应以全文实际作者 Xiang, Jin, Wang 为准。摘要字段为空，正文摘要性描述以全文 Introduction 为准。论文日期标注 August 6, 2025（arXiv v3，2025-08-05），年份字段 2024 为 arXiv 首版年份。

  ## 与林赛研究的关联

  - **量子几何 ↔ 非线性响应**是我们 "general-quantum-geometry-inversion" 课题的主线之一：本文 Table I 是自旋通道的完整响应-几何字典，可直接支撑立项依据中"自旋量子几何体系刚建立、实验与强场拓展是空白"的论证。该课题已引用本论文。
  - **强场/超快接口**：displacement spin current 与 NDSC/NDSM 都是 τ 与频率敏感的响应——NDSC/NDSM 在 τ ~ 10⁻¹³ s（即 ~0.1-1 ps 散射时间，对应 THz 至亚 ps 泵浦窗口）达到峰值竞争力，σ⁽⁰⁾_ab;c(ω) 的 λ₁,λ₂ 共振因子 ε²_nm − ω² 天然把光频与带间能隙联系起来。这给我们一个直接的问题：**HHG / 强 THz 场驱动拓扑绝缘体或交变磁表面时，自旋量子几何通道（spin QM、Zeeman BCD）贡献的高次谐波自旋流是否可以分离观测？** 目前 HHG 理论 mostly 走电荷/轨道通道，自旋几何通道是新角度。
  - **交变磁（altermagnet）接口**：Mn3Sn 的磁性自旋 Hall 效应已被本文确认为自旋 QM（T 反、P 反）驱动——交变磁体的 PT 对称性分类正好对应 Table I 的 Zeeman/spin BCD、QMD 各行，做交变磁超快读出时可按表挑选允许项。交错磁体中的量子几何非线性输运（Fang-Cano-Ghorashi 2024，文 ref 83）也与本文框架互补。
  - **莫尔体系接口**：tWTe2 / 莫尔平带中量子度规增强已被实验报道（Nature 621, 487 (2023)；Science 381, 181 (2023)），本文的 spin QM / spin QMD 在莫尔平带中同样可能被几何增强，是"莫尔 + 自旋输运"的潜在结合点（文献中 moiré-Berry 物理见 ref 37, 43）。
  - 方法论上，本文密度矩阵 + τ 幂次分解的套路与 Xiang-Wang 组此前位移电流（Phys. Rev. B 109, 115121 (2024)）、回转磁流（PRL 134, 116301 (2025)）工作一脉相承，可作为我们推导光诱导自旋响应的技术模板。

  ## 来源
  - 蒸馏自全文（deep-read）

<!-- linsai-wikilinks -->
## 关联概念

_暂无关联概念_
<!-- /linsai-wikilinks -->

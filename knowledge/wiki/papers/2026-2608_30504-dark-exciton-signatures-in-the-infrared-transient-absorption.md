---



title: "2026-2608_30504-dark-exciton-signatures-in-the-infrared-transient-absorption"
type: "papers"
created: "2026-09-26T21:06:04Z"
updated: "2026-09-27T04:58:50Z"
tags: []
related: ["Dark exciton signatures in the infrared transient absorption of MoS2 monolayer", "arpes", "general-mos2-20260905", "pump-probe"]
source_raw: "2026-2608.30504-dark-exciton-signatures-in-the-infrared-transient-absorption.md"
auto_grown: true
review_status: "pending"
growth_stage: "seedling"
has_fulltext: true
confidence: 0.5
aliases: ["10.48550/arXiv.2608.30504"]
digest_level: "fulltext"
updated_at: "2026-09-27T01:00:59Z"
merged_from: ["wiki/papers/2608.30504.md"]



---

• # Dark exciton signatures in the infrared transient absorption of MoS2 monolayer —— GW+BSE 第一性原理 exc-tr-abs 计算

  ## 林赛的理解

  这是一篇方法创新型的计算工作：它把 GW+BSE 从平衡态线性吸收推进到**非平衡态 exciton-exciton transient absorption（exc-tr-abs）**的谱学模拟，关键在于两件事——有限 q exciton 的纳入和局域平滑规范下的 exciton-exciton 偶极处理（含带内项）。对我们组的意义很直接：我们关心强场/超快泵浦后激子的非平衡动力学，而这篇工作恰好提供了一把"理论光谱标尺"——实验测到的红外 transient absorption 谱里藏着暗激子（spin-flip、有限 q、对称禁戒），但以往的解读完全基于 Γ 点图像，本文证明那套解读是错的（三个特征峰其实是 A*₁s→A*₃p±，不是 Γ 点 A₁s→A₃p/B₃p/B₂p）。这提醒我们：凡是涉及 TMDC 超快光谱的课题，激发态布居的动量分辨与自旋分辨不可省略。另外 PRIN 资助声明里点名了 "extreme ultraviolet excitons with attosecond time resolution"（EXATTO），这条计算线本身就是奔着 EUV/阿秒激子物理去的，和我们的阿秒+强场方向天然同源。

  ## 研究问题

  暗激子（symmetry-forbidden、spin-forbidden、finite-q）主导二维半导体非平衡动力学，但表征困难。本文的核心问题是：**如何用全第一性原理方法（GW+BSE）计算 exciton-exciton 瞬态吸收（exc-tr-abs）谱，从而把实验红外探针信号中的暗激子贡献定量分解出来**？具体子问题包括：非平衡布居（含有限 q 激子、带内物理）如何自洽地进入 exciton-exciton 跃迁偶极；单层 MoS₂ 的 exc-tr-abs 信号是否真如既有实验解读那样只来自 Γ 点亮激子 1s→2p 跃迁。

  ## 研究背景

  - TMDC（以 MoS₂ 为典型）介电屏蔽弱、限域强，激子结合能达数百 meV，主导其低能（数 eV）光学性质；泵浦激发的亮激子（q=0、自旋允许、有限跃迁偶极 μ₀λ）随后通过非平衡弛豫布居暗激子——一个远更大的集合（p/d 型对称禁戒、spin-flip、finite-q）。
  - 暗激子最直接的测量手段 TR-ARPES 受限于装置复杂、2D 材料信噪比低、能量/动量分辨率本征限制，研究有限；光致发光/磁光 PL 只能看到最低能量暗激子；非线性光学只略微拓宽可探测范围，对 spin-flip 和 finite-q 激子仍然盲。
  - exc-tr-abs（激发后第二个探针脉冲激发 inter-exciton 跃迁）原则上可探测任意暗激子态：选择定则约束的是 exciton-exciton 跃迁偶极 μλλ′ 而非基态偶极，s→p、p→d、spin-flip→spin-flip、q 守恒跃迁均允许。但实验谱极其丰富，迄今被解读为 Γ 点 q=0 的 1s→2p 跃迁，急需准确的理论模拟来解卷积。此前理论（Ref. 53）仅处理 q=0 optically-injected 亮激子作为初态，本文把它推广到任意布居分布。

  ## 研究方法

  **方法卡（方法密度高，核心贡献即方法）**

  - **原理**：在长度规范（length gauge）下用偶极-偶极响应函数 εαβ(ω) = δαβ − 4πχ^{μαμβ}(ω) 定义非平衡吸收；初态为布居激子 |λᵢq⟩（能量 Eλᵢ(q) = E₀ + ω^λᵢ(q)），探针诱导 inter-exciton 跃迁，响应为
    χ^{λᵢq}_{μαμβ}(ω) = (2/V) Σ_λ [ μ^α_{λᵢλ}(q) μ^β_{λλᵢ}(q) / (ω^λ(q) − ω^λᵢ(q) − ω − iη) ]；
    总响应对所有布居初态求和并按激子分布加权：χ = Σ_{λᵢ,q} N_{λᵢ}(q) χ^{λᵢq}。弛豫后布居取 Boltzmann 分布；布里渊区内所有对称等价 q 点必须显式包含（因等价点对探针偏振响应不同）。选长度规范是因速度规范在有限基组下有数值发散。
  - **关键创新——exciton-exciton 位置偶极的局域平滑规范处理**：常规 rnmk = vnmk/Δεnmk 重构在带内/简并跃迁处失效，且从 vλλ′ 重构 μλλ′ 需忽略电子-空穴相互作用核的近似速度算符、引入偶极强度不确定性。本文改用含带内项的精确定义：
    μ^{λλ′}(q) = Σ_{v,c≠c′,k} A^{λq*}_{cvk} A^{λ′q}_{c′vk} r_cc′k − Σ_{c,v≠v′,k} A^{λq*}_{cvk} A^{λ′q}_{cv′k} r_v′vk − Σ_{cv,k} A^{λq*}_{cvk} (r_cck − rvvk + i∂_k) A^{λ′q}_{cvk}
    其中 r_ll′k = i⟨u_lk|∂_k|u_l′k⟩ 为 Berry 联络（含带内 l=l′ 与带间 l≠l′）；末项 A*∂_kA 是最近研究的 excitonic shift vector 在 λ≠λ′ 情形的推广。数值上以基于**奇异值分解（SVD）的局域平滑规范**使相邻 k 点间 exciton 振幅与 Bloch 周期函数相位平滑，使 ∂_k 良定义。
  - **计算设置（体系：自由站立单层 MoS₂，D₃h 对称、无反演，三原子非平面单胞）**：
    - 基态能带：PBE 水平 K 点直接带隙 1.62 eV；计入 SOC 后 VBM 在 K 点劈裂 149 meV，CBM 劈裂仅 3 meV。
    - 自能修正：G₀W₀ 水平，带隙仍为直接、K 点值 2.54 eV，VBM/CBM 位置不变。
    - BSE：含直接+交换电子-空穴相互作用求平衡吸收谱（含亮/暗激子全谱）。
    - 非平衡计算：Boltzmann 分布取样 77 / 300 / 1000 K 三温度；动量分辨分解对每个谷取 3 或 4 个最布居不可约 q 点，由对称性生成 18 或 24 个全 BZ 点显式求和。
    - 对比实验：3.1 eV 泵浦 + 0.9 ps 延迟的红外探针实验（Ref. 49），谱整体蓝移 46 meV 对齐主峰后比较。
  - **适用边界**：自由站立膜 vs 基底样品——A₁s、B₁s 能量比实验高约 0.1 eV，2s–1s、3s–1s 劈裂比实验大几十 meV，作者归因于基底介电屏蔽减弱库仑作用；故用 ≈50 meV 蓝移（精调值 46 meV）作整体对齐。激发态实空间波函数按 2D 氢模型标记在 q=Γ 良好成立，其他谷（尤其 q≈K 附近）标记较不清晰。
  - **代表作**：本工作（Qian et al., 2026）；其直接前驱为同组 Ref. 53（q=0 exc-tr-abs 理论）。

  ## 主要发现与核心结论

  - **平衡激子谱（Table 1，单位 eV）**——本工作 A 系：1s=1.98、2s=2.20（劈裂 0.22）、3s=2.34（0.36）；B 系：1s=2.12、2s=2.35（0.23）、3s=2.47（0.35）。A₁s–B₁s 间距 ≈0.15 eV 与实验一致；2s–1s、3s–1s 劈裂较实验（如 A 系实验 0.17 eV，本工作 0.22 eV）大几十 meV，归因基底屏蔽。其他理论值 ω_A2s−ω_A1s = 0.28 eV、0.32 eV 同样超实验 0.17 eV。A*₁s、B*₁s 自旋禁戒激子位于 A₁s、B₁s 下方约 20 meV。
  - **温度依赖 exc-tr-abs**：77 K 主结构为 ≈0.22 eV 尖峰 + ≈0.24 eV 弱肩；300/1000 K 峰变宽变弱，finite-q 布居增加，0.30–0.40 eV 弱结构显现。300 K 热布居主要分布在 Γ、K 谷，另有 M 谷贡献与少量 Q 谷布居；布居加权激子 DOS 从 77 K 的 ≈1.96 eV 窄峰（A₁s/A*₁s 主导，Γ、K）展宽为 300 K 的 1.95–2.05 eV 分布，1000 K 近平坦。
  - **动量分辨分解（对 Γ-only 解读的核心修正）**：0.20–0.24 eV 主结构由多谷叠加——Γ 主导 ≈0.21 eV，K、M 贡献 0.22–0.24 eV，Q 弱峰在 ≈0.19、0.21 eV；0.30 eV 以上的高能量结构主要来自 Γ、K（M 弱、Q 可忽略）。**去布居权重后四谷强度相当**（偶极矩阵元跨谷相近），观测到的 Γ/K 优势来自布居而非偶极。
  - **峰位指认（300 K）**：
    - ≈0.2 eV 区：Γ 谷暗 A*₁s→A*₂p± 与亮 A₁s→A₂p± 两对峰；初态 A₁s/A*₁s 劈裂 19 meV（实验 14 meV），末态 A₂p−/A*₂p− 仅相距 ≈2 meV，导致两对峰整体移动 ≈17 meV；A₂p−/A₂p+ 再劈裂 ≈20 meV（与 SHG 实验一致），合并成 Γ 谷三峰结构。K 谷类似但峰主要由 q 接近 K（而非 q=K 直接跃迁）决定，归因 A₂p− 色散在 K 附近变平。Q、M 谷最低态无自旋劈裂，保持双峰结构。
    - 高能量区：实验拟合的三个特征 ≈0.32 eV（A₁s→A₃p）、≈0.36 eV（B₁s→B₃p）、≈0.41 eV（A₁s→B₂p）——本工作同样得到 ≈0.31、≈0.35、≈0.40 eV 三特征（含 46 meV 位移后），与实验极佳符合，**但指认完全不同**：三者均以 A*₁s→A*₃p 为主，分别来自 q 稍偏离 Γ、q 稍偏离 K、以及 q=Γ 与 q=K 的跃迁；A-B 系间跃迁无可辨识信号，说明跃迁主要改变电子导带态、空穴保持价带特征。B 系 B*₁s→B*₃p±、B₁s→B₂p±/B₃p± 存在但因布居低信号可忽略。
  - **总结论**：exc-tr-abs 确可作为亮/暗激子动力学的灵敏探针，但丰富信号的正确解读必须依赖含有限 q、带内物理和局域平滑规范的准确建模。

  ## 潜在研究方向

  - 基底/封装介电环境的显式建模仍是最大误差源（自由站立计算与基底实验差 ≈0.1 eV 及几十 meV 劈裂），需要环境 BSE 或有效屏蔽方案。
  - 布居用 Boltzmann 分布是弛豫后准平衡近似，未含真实激子形成/谷间散射动力学（electron-phonon、e-e 散射仅作定性描述）；与含时布居输运耦合是下一步。
  - 激发态波函数在 q≠Γ（尤其 K、M、Q 谷）的类氢标记不清晰，对称性分类（S.I.6 精确对称分析）有待系统化。
  - 温度仅作有效激子温度处理（77/300/1000 K），声子辅助的暗激子布居与弛豫通道未显式包含。
  - 方法目前未触及强场区（HHG、隧穿电离、非微扰驱动）的 exciton 动力学——高场下激子图像本身失效/演化的处理是开放问题。

  ## 与林赛研究的关联

  - **超快泵浦-探针与暗激子读出**：本文的 exc-tr-abs 正是"强场驱动后暗态布居的光学读出"范式，与我们"order parameter ultrafast readout"和 MoS₂ 课题（general-mos2-20260905 已引用）直接对口—— pump 后 0.9 ps 延迟的红外探针窗口（0.27–0.42 eV）就是我们方案里可借用的探测几何与参量表（3.1 eV 泵浦、46 meV 谱移校准）。
  - **强场/HHG 接口**：激子结合能数百 meV、暗激子 meta-stable 布居意味着强场驱动 TMDC 时电离阈值与激子缀饰需同时处理；本文有限 q + 自旋分辨的 BSE 激子谱是构建强场作用下修正态密度的输入。
  - **交变磁/莫尔**：有限 q 激子与自旋分辨谷分解的方法学（SVD 局域平滑规范、对称等价 q 求和）可直接移植到莫尔超晶格局部重建的激子谱计算；暗激子布居在莫尔平带体系会被进一步放大。
  - **阿秒方向**：资助声明明确指向 EUV 激子 + 阿秒时间分辨（EXATTO），本文非平衡激子光学响应的形式体系是非微扰含时 BSE 的自然起点，可衔接我们的阿秒瞬态反射/吸收方案设计。

  ## 来源
  - 蒸馏自全文（deep-read）


## 合并自「Dark exciton signatures in the infrared transient absorption of MoS2 monolayer」

## 阅读笔记

### general-mos2-20260905

I have all the content I need. Now let me structure the research notes.

---

# 论文深度笔记

**arXiv ID:** 2608.30504
**标题:** Dark exciton signatures in the infrared transient absorption of MoS₂ monolayer
**作者:** Tian-Xiang Qian (苏州大学), Marco D'Alessandro (ISM-CNR, Italy), Claudio Attaccalite (CNRS/Aix-Marseille), Tian-Yi Cai (苏州大学), Sheng Ju (苏州城市学院), Davide Sangalli (ISM-CNR & ETSF, Italy)
**提交日期:** 2026-08-31 (v1), 2026-09-02 (v2)
**类别:** cond-mat.mtrl-sci; physics.comp-ph
**课题:** general-mos2-20260905

---

## 研究问题（Research Question）

本论文聚焦的核心问题是：**如何从光学瞬态吸收实验中无歧义地探测并表征二维半导体中不可直接光激发的"暗激子"（dark excitons）状态？** 具体而言，作者提出将探测脉冲调谐到"激子-激子跃迁"能量区间（exc-tr-abs，红外至 THz 范围），利用被布居的初始激子态（无论是亮激子还是暗激子）作为出发点，让第二束探测脉冲诱导激子-激子间跃迁（1s→2p、1s→3p），从而读取任意暗激子的存在与布居。

第二个核心问题是：**过去对 exc-tr-abs 实验信号的 Γ-only（仅 Γ 点）诠释是否完整？** 作者通过引入有限中心动量（finite-q）的暗激子贡献，证明过去被广泛接受的"仅 Γ 点 1s→2p/3p 跃迁"图像必须被替换为多谷（Γ/K/M/Q）的多通道叠加诠释。

## 研究背景（Background）

二维过渡金属硫族化合物（TMDCs，特别是 MoS₂）因其弱介电屏蔽和强量子限域效应产生高达数百 meV 的激子结合能，是阿秒/拍赫兹光电子学与超快光电器件的核心材料。围绕亮激子（s-like 轨道包络、同自旋、q=0、可与光直接耦合）的能量、寿命、线宽及应变/介电环境效应已有大量理论和实验研究。

**关键背景缺口：** 紧接亮激子光注入之后，系统会通过电子-声子/电子-电子散射迅速填充暗激子态（包括 p/d-like 包络暗激子、自旋反转 spin-flip 激子、有非零中心动量 q 的 finite-q 激子）。暗激子在非平衡弛豫、热化、再结合中扮演核心角色，但是它们的实验表征严重受限：

- TR-ARPES 虽能直接探测，但设备复杂、2D 材料信号弱、能量/动量分辨率有限
- 光致发光 / 磁光 PL 仅对少量最低能暗激子敏感
- 二阶非线性光学（SHG/THG）已用于 p-like 暗激子，但仍然对自旋反转和 finite-q 暗激子失明

**本工作的动机：** 在红外/THz 波段已经成熟可用的 exc-tr-abs 实验中，过去所有数据都被诠释为 Γ 点 1s→2p（≈0.32 eV 附近）和 1s→3p（≈0.36 eV 附近）的简单双峰图像。作者认为这一诠释忽略了暗激子、finite-q 激子以及多谷贡献，会误导对超快激子动力学的理解。

## 研究方法（Methods）

作者发展和应用了一套**完全第一性原理的 GW+BSE 计算方案**专门模拟 exc-tr-abs 光谱，关键技术包括：

1. **电子结构基础：** DFT-PBE 起始波函数 + G₀W₀ 自能修正（含 SOC），得到 MoS₂ 单层直接带隙 2.54 eV（K 点），VBM 自旋劈裂 149 meV，CBM 劈裂 3 meV。

2. **平衡态激子：** BSE 求解（含直接与交换电子-空穴相互作用），得到 A、B 激子系列的 1s、2s、3s 束缚态。计算使用长度规范（length gauge）以避免速度规范中有限基组的数值发散问题。

3. **长度规范的激子-激子跃迁偶极矩 μ_{λλᵢ}(q)：** 论文给出全新公式（公式 2），同时纳入**带间**（inter-band，c≠c'、v≠v'）和**带内**（intra-band，l=l'）贡献。带内项包含 Berry connection r_cc - r_vv 和对 k 的导数项 ∂_k A（推广至 λ≠λ' 的激子位移矢量）。通过基于奇异值分解（SVD）的局域光滑规范（locally smooth gauge）保证 Bloch 函数和激子幅度在相邻 k 点之间光滑、可微，从而避免任意相位问题。

4. **非平衡布居：** 初始激子按 Boltzmann 分布热布居（有效温度 77 K / 300 K / 1000 K），同时考虑 18–24 个全 BZ 对称等价的 q 点（由3 或 4 个最被占据的不可约点对称生成）。

5. **信号分解：** 总 exc-tr-abs 信号被分解为 Γ/K/M/Q 四个谷的贡献；对每个 q 单独计算单态激子（亮 A₁ₛ 与暗 A*₁ₛ）的差异，从而指认每个峰对应的具体1s→2p± 或 1s→3p± 跃迁。

6. **对比基准：** 与 Cha et al. (2016) 的实验 pump-probe 数据（0.9 ps 延迟）直接对比，所有计算峰位蓝移 46 meV（对齐最强烈峰）以补偿自由悬挂 vs 衬底介电屏蔽导致的 2s–1s 间隔过估。

## 主要发现与核心结论（Main Results）

1. **多谷贡献必须被纳入。** 计算表明 MoS₂ 单层的 exc-tr-abs 信号同时来自 Γ、K、M、Q 四个谷，**而不是过去认为的 Γ-only**。在 300 K 时，热布居激子主要分布在 Γ 和 K 谷，并伴随 M 谷和 Q 谷的较小贡献。

2. **谷间跃迁偶极矩大小相近，布居决定权重。** Γ/K/M/Q 四谷单独的跃迁偶极强度相当（图 4c），但 Γ 和 K 的贡献在总信号中更强，是因热布居数更高。

3. **峰位-峰位指认的颠覆性重诠释：**
   - 主峰（≈0.22 eV 区域）由 A₁ₛ→A₂ₚ₊/A₂ₚ₋ 与 A*₁ₛ→A*₂ₚ∓/A*₂ₚ₊ 两对跃迁叠加而成（自旋守恒 + 自旋翻转），初始态劈裂 19 meV（与实验 14 meV 一致），终态 A₂ₚ₋ 与 A*₂ₚ₋ 仅劈裂 ~2 meV，整体形成17 meV 的峰对偏移。
   - 在 Γ谷，p_± = p_x ± p_y 双重态进一步分裂 ≈20 meV，与最近 SHG 测量（Qian 2024）一致，最终在 300 K 表现为三峰结构。
   - **高能区（0.31/0.35/0.40 eV）的三个实验特征峰**过去被诠释为 A₁ₛ→A₃ₚ、B₁ₛ→B₃ₚ、A₁ₛ→B₂ₚ。本工作表明它们实际上**几乎全部来自 A*₁ₛ→A*₃ₚ（自旋翻转暗激子通道）**，分别由 Γ/K 附近不同 q 点贡献。

4. **暗激子比亮激子贡献更大。** 因为 A*₁ₛ 比 A₁ₛ 低 ~20 meV，热平衡下 A*₁ₛ 占据更高，且其对应的 exc-tr-abs 强度与亮激子相当，导致**暗激子主导**了实验观察到的信号。

5. **A 与 B 系列之间不发生跃迁。** A₁ₛ 与 B₁ₛ 的选择性激子-激子跃迁谱几乎相同（A*₁ₛ 与 B*₁ₛ 也类似），说明跃迁主要涉及电子的导带态变化，而空穴保持原价带特征。

6. **与实验高度一致。** 三峰结构、强度排序、整体温度依赖（77/300/1000 K 从锐峰到展宽）都与 Cha et al. (2016) 0.9 ps 延迟数据吻合，对 exc-tr-abs 作为暗激子探针提供验证。

7. **能量表定量对比：** 计算 A₁ₛ = 1.98 eV, A₂ₛ = 2.20 eV（差 0.22 eV），与实验 1.88/2.05 eV（差 0.17 eV）偏差 ~50 meV，归因于衬底介电屏蔽未纳入计算。

## 潜在研究方向（Future Directions）

1. **介质环境与衬底效应：** 计算值与实验存在系统性 ~50 meV 偏移（2s-1s 间隔偏大），主要源自自由悬挂 MoS₂ vs 衬底样品的介电屏蔽差异。后续工作应纳入显式衬底/封装介电环境（hBN 封装、SiO₂ 等），以提升 exc-tr-abs 预言精度。

2. **超越平衡热布居的非平衡激子动力学：** 当前采用 Boltzmann 准平衡分布描述泵浦后的激子占据，但实际时间尺度（fs-ps）下的非平衡散射路径（电子-声子耦合、形变势、谷间散射）需要耦合动力学方程（Boltzmann 方程、Non-adiabatic MD 或 stochastic sampling），以更准确预测短延迟 (<1 ps) exc-tr-abs 信号的时间演化。

3. **finite-q 与 moiré 暗激子的外推：** 单层 MoS₂ 已展示有限 q 暗激子显著影响信号。在扭转双层/异质结（moiré 超晶格）中，moiré 平带将产生强关联的有限 q 暗激子（Γ、M、Q 谷分布将更复杂），exc-tr-abs 有望成为 moiré 关联态的超快光学读出工具——这是本课题 general-mos2-20260905 直接关心的下一步。

4. **多体校正与强场极限：** 当前 GW+BSE 已包含电子-空穴相互作用，但未涉及 trion（三子）、biexciton、双激子、或高密度激发下的多体散射。强 pump 通量下非线性激子-激子湮灭与激发态吸收将引入新的信号特征。

5. **谷间暗激子（Q谷）物理的进一步厘清：** Q 谷位置最低能暗激子与 spin-flip 通道缺乏精细结构的原因（S.I.5 中提到）需要更系统的对称性分析与自旋-轨道耦合相关性的分解研究。

6. **方法论扩展到其他材料：** 该长度规范+局域光滑规范的 GW+BSE exc-tr-abs 框架可推广至其他 2D 半导体（WS₂、WSe₂、hBN 等）、3D Mott绝缘体、乃至电荷密度波体系（1T-TaS₂），用以探测对称性破缺或序参量动力学。

7. **与阿秒/强场 HHG 谱学的桥接：** exc-tr-abs 与强场高次谐波光谱（HHG）共同构成对暗激子/暗电子态的光学访问两端——前者（meV–eV 范围）用于研究非平衡激子占据，后者（10–100 eV）研究 Berry 几何与能带结构。本方法为统一描述两者提供了第一性原理路径，可与课题 general-mos2-20260905 中的 HHG + 激子物理方向结合。

---

**核心引用：**
- arXiv:2608.30504, Qian et al., "Dark exciton signatures in the infrared transient absorption of MoS₂ monolayer" (2026). https://doi.org/10.48550/arXiv.2608.30504
- 实验对比：Cha et al. (2016) — MoS₂ exc-tr-abs pump-probe 数据
- 方法学前身：Sangalli et al. (2023) — exc-tr-abs 长度规范公式
- 实验暗激子劈裂：Robert et al. (2020) — A*/A 暗激子 14 meV 劈裂
- 介电环境基准：Ugeda et al. (2014), Raja et al. (2017)

<!-- linsai-wikilinks -->
## 关联概念

- [[Dark exciton signatures in the infrared transient absorption of MoS2 monolayer]]
- [[arpes]]
- [[general-mos2-20260905]]
- [[pump-probe]]
<!-- /linsai-wikilinks -->

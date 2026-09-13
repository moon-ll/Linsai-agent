---
title: "2023-2309_01021-higher-harmonic-generation-in-the-driven-mott-hubbard-model"
type: "papers"
created: "2026-08-29T05:11:51Z"
updated: "2026-09-13T04:54:42Z"
tags: []
related: ["高次谐波产生", "高次谐波产生（HHG）"]
source_raw: "2023-2309.01021-higher-harmonic-generation-in-the-driven-mott-hubbard-model.md"
growth_stage: "seedling"
confidence: 0.5
digest_level: "fulltext"
---

• # Higher-harmonic generation in the driven Mott-Hubbard model

  ## 林赛的理解

  这篇工作把 Floquet 理论和关联层次展开结合起来，处理强关联 Mott 绝缘体在周期光场下的非平衡动力学，并给出了一个可计算的 HHG 电流表达式。对我来说，它的价值在于把“强关联”真正嫁接到了“强场驱动 / HHG”的语言里：不是用单粒子能带去拟合非线性响应，而是直接从 doublon-holon 关联函数出发，追踪驱动场如何逐阶打开多光子通道。我们组如果要在莫尔超晶格、交变磁或量子几何材料里做 HHG，这篇文章提供了两个可直接借用的技术接口：一是把 Peierls 替换后的含时跃迁做 Floquet 通道分解，二是用关联层次在有限配位数下计算双点电流。特别是式 (26) 给出的近共振电流标度律和“三倍频处信号最强”这一结论，可以直接放进申请书的“物理图像”和“预期成果”里，用来论证强关联体系 HHG 的选择定则与半导体能带图像不同。

  ## 研究问题

  论文要回答的核心问题是：在强相互作用极限下的 Fermi-Hubbard 模型中，当 Mott 绝缘体受到谐振电场驱动时，高次谐波产生（HHG）的物理机制、选择定则和定量标度是什么？具体来说，作者追问：驱动频率与 Mott 能隙 U 之间的共振关系如何决定谐波阶数？电流响应随驱动场强、跃迁强度 T 和能隙 U 如何标度？以及，Floquet 指数如何刻画关联激发的特征时间尺度？

  ## 研究背景

  Fermi-Hubbard 模型被视为强关联多体系统的“果蝇”，其非平衡动力学在泵浦激光驱动下已展现出丰富的现象：光致 doublon-holon 对产生（介电击穿）、Floquet 工程抑制耗散、预热处理等。此前研究大多采用 Floquet + DMFT 或时间依赖微扰理论，但这些方法要么把系统映射到单格点（DMFT 的无限维极限），要么难以给出稳态下的非微扰电流响应。实验上，人们在 1T-TaS₂ 等 Mott 绝缘体中已观测到超快 doublon 动力学，但强场 HHG 的理论描述仍缺乏一个同时保留强关联和动量分辨的方法。在此背景下，作者提出将 Floquet 理论应用于含时关联函数（而非直接对量子态做 Floquet 展开），以研究 doublon-holon 准粒子激发的稳态高次谐波辐射。

  ## 研究方法

  - **理论框架**：Fermi-Hubbard 模型，哈密顿量如式 (1)，包含最近邻跃迁项（跃迁率 T，配位数 Z）和 on-site 库仑排斥 U，外场以标量势 Vμ(t) = qxμ·E(t) 引入，再通过 Peierls 替换转化为含时复跃迁 Tμν(t)，如式 (2)-(3)。
  - **近似方法**：采用 **hierarchy of correlations**（关联层次）展开，按 1/Z 展开约化密度矩阵。在强耦合极限 U ≫ T 下，取无自旋序的 Mott 绝缘体背景，ρμ⁰ = (|↑⟩⟨↑| + |↓⟩⟨↓|)/2，并保留 doublon-holon 两格点关联到 O(1/Z) 阶，如式 (4)-(7)。
  - **Floquet 技术**：对含时关联函数做 Fourier-Floquet 展开，定义 Floquet 指数 νk 和 Floquet 态，求解无限维 Floquet 矩阵 Mk 的本征值问题 (16)。
  - **材料/晶格示例**：主要给出二维方晶格（晶格常数 ℓ）的解析结果，电场沿主轴方向，跃迁矩阵元的 Floquet 系数用第一类 Bessel 函数 Jn(qE0ℓ/ω) 表示。
  - **观测量**：通过最近邻粒子流 J = i∑s⟨c†μ,s cν,s⟩ + h.c. (23) 计算辐射电流，其中对方晶格简化为式 (24)。

  ## 主要发现与核心结论

  1. **Floquet 指数标度律**：在强耦合与小跃迁极限 T/ω ≪ 1、T/U ≪ 1 下，Floquet 指数满足式 (21)：
     \[
     \sin^2(\pi\nu_k) = \sin^2\!\left(\frac{\pi U}{\omega}\right) + \sin\!\left(\frac{2\pi U}{\omega}\right)\frac{\pi^2}{2\omega}\left(\frac{(T_k^\perp)^2}{U} + \frac{2T_k^\perp T_{k,0}^\parallel}{U} + \sum_n \frac{|T_{k,n}^\parallel|^2 U}{U^2 - \omega^2 n^2}\right) + O(T^4)
     \]
     表观奇点 ω = U/n 被 sin(2πU/ω) 因子抵消。

  2. **n 阶共振附近的指数标度**：近第 n 阶共振 ω ≈ U/n 且小场 qE0ℓ ≪ U 时，Floquet 指数按场强的 n 次幂标度（式 22）：
     \[
     \nu_k \approx \frac{\sqrt{2n}T}{ZU}\frac{1}{2^n n!}\left(\frac{qE_0\ell n}{U}\right)^n
     \begin{cases}
     \cos(k_\parallel\ell), & n\ \text{even}\\
     \sin(k_\parallel\ell), & n\ \text{odd}
     \end{cases}
     \]
     关联建立的特征时间尺度 τk ∼ (ω/E0)^n (Z/T)。

  3. **HHG 选择定则**：对方晶格，电流表达式 (24) 的反对称性导致只有奇次谐波出现：
     \[
     J(t) = \sum_{n=1,3,5,\dots} J_n \sin(n\omega t)
     \]

  4. **近共振电流的主导 correlator**：在 ωn = U 附近，电流由单个 Floquet 关联分量主导（式 25）：
     \[
     F_{k,n}^{10} \approx -\frac{U T_{k,n}^\parallel}{2\sqrt{T_k^4 + 4U^2|T_{k,n}^\parallel|^2}}
     \]
     其他分量被 T/U 抑制。

  5. **三倍频处信号最强**：对小场 qE0ℓ/U ≪ 1，共振电流近似为式 (26)：
     \[
     J(t) \approx 1.4\sqrt{\frac{U}{2T}}\left(\frac{n qE_0\ell}{U}\right)^n \frac{1}{2^n n!}\sin(Ut)
     \]
     基频共振 ω = U 时电流按 √(qE0ℓ/U) 标度；要产生更高频率，可使用三次谐波 ω = U/3，但电流额外被 qE0ℓ/U 抑制。

  6. **方法学优势**：相比 DMFT 等将系统映射到单格点的方法，本文方法能直接计算涉及两个格点算符的双点关联函数和电流，保留了动量分辨和有限配位数效应。

  ## 潜在研究方向

  - **能量收支与稳态**：作者指出下一步应研究 Floquet 稳态的能量平衡——泵浦激光吸收如何被辐射（含高次谐波）补偿。这需要把电流结果与能量流、热化机制自洽耦合。
  - **从稳态到非稳态**：当前结果是绝热打开激光达到的 νk = 0 稳态。突然开启（quantum quench）会激发多个 Floquet 态的叠加，可用于研究预热处理（pre-thermalization）和更一般的非平衡弛豫。
  - **更高维度与不同晶格**：解析结果主要针对方晶格和电场沿主轴的情形。三角、蜂窝、莫尔超晶格等具有非平庸量子几何和 Berry 曲率的体系，其高次谐波选择定则和极化依赖仍是开放问题。
  - **自旋序的影响**：背景假设为自旋无序 Mott 绝缘体。有限温度或磁有序会如何改变 doublon-holon 关联和 Floquet 指数，进而调制 HHG 效率，尚未处理。
  - **与实验定量对接**：式 (26) 给出了具体数值系数 1.4 和标度指数，但实验上 1T-TaS₂、Ta₂NiSe₅ 等强关联材料的具体参数（U、T、ℓ、E0）是否落在本文假设的 T/U ≪ 1、qE0ℓ/U ≪ 1 区间，需要进一步校验。
  - **包含耗散与退相位**：当前理论未显式包含电子-声子、杂质散射等耗散通道，这些过程会改变稳态电流谱和谐波线宽。

  ## 与林赛研究的关联

  - **HHG / 阿秒 / 强场驱动**：本文直接给出 Mott 绝缘体 HHG 的电流表达式和奇次谐波选择定则，可作为我们设计强场超快泵浦-探测实验的理论参照。特别是“ω = U/3 处信号最强”可用于指导中红外驱动源的选择。
  - **莫尔（moiré）**：莫尔超晶格中的 Hubbard 模型具有可调 U/T 和 Berry 曲率 dipole。本文的 Floquet + 关联层次方法可作为起点，研究 moiré 平带中强关联如何调制 HHG 的极化和阶数。
  - **交变磁（altermagnetism）**：交变磁体的自旋-动量锁定会引入各向异性跃迁相位，可借鉴本文的 Peierls 替换和 Floquet 通道分解，分析自旋极化 doublon-holon 激发产生的高次谐波。
  - **量子几何**：方晶格结果中的 sin(k∥ℓ)、cos(k∥ℓ) 和 Bessel 函数依赖本质上由跃迁矩阵的几何相位决定。推广到具有非零 Berry 曲率和量子度规的能带，可望建立“量子几何 → Floquet 通道权重 → HHG 强度”的定量映射。

  ## 来源

  - 蒸馏自全文（deep-read）

<!-- linsai-wikilinks -->
## 关联概念

- [[高次谐波产生]]
- [[高次谐波产生（HHG）]]
<!-- /linsai-wikilinks -->

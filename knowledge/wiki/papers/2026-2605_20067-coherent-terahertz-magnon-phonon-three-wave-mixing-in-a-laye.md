---
title: "2026-2605_20067-coherent-terahertz-magnon-phonon-three-wave-mixing-in-a-laye"
type: "papers"
created: "2026-08-30T08:29:59Z"
updated: "2026-08-30T10:50:05Z"
tags: []
related: ["拓扑绝缘体"]
source_raw: "2026-2605.20067-coherent-terahertz-magnon-phonon-three-wave-mixing-in-a-laye.md"
growth_stage: "seedling"
confidence: 0.5
digest_level: "fulltext"
---

# Coherent THz Magnon-Phonon Three-Wave Mixing in FePS₃ — 研究笔记

## 林赛的理解

这篇工作对组里强场超快方向有直接借鉴价值。作者用 2.5 MV/cm 量级的单周期 THz 脉冲驱动反铁磁体 FePS₃，在单泵浦下就解析出 ωMag − ωPh3 = 3.7 − 3.25 = 0.45 THz 的差频模式，并在双泵浦 2D 谱里同时定位 SFG/DFG/整流/谐波/2Q/NR/R/PP 八条量子通路。这恰好是"在强场驱动下、集体激发之间的非线性耦合"在频域被完全分辨的一个范例。把 FePS₃ 这一类层状 vdW 反铁磁体（甚至包括我们关注的交变磁、莫尔超晶格）放进强场 THz 腔里，再用阿秒 XUV/soft-X 脉冲作为 readout，应当能进一步捕获自旋-晶格-电子自由度在亚周期尺度的强场非平衡动力学；同时 Liouville-Lindblad 框架对集体激发二阶/三阶响应的处理，对我们做 HHG 谱中电子-空穴关联非微扰建模也提供了方法学参考。**核心收获一句话：THz 强场是探针也是非线性源，TWM/SFG/DFG 把"集体激发之间的耦合矩阵元"直接投影到 2D 频谱坐标上**——这与阿秒-强场驱动的思路完全同构。

## 研究问题

本文要回答的核心问题：**能否在层状反铁磁绝缘体中直接、以相干方式观测到磁振子（magnon）与声子（phonon）之间的三波混频（three-wave mixing, TWM），即和频（SFG）与差频（DFG）过程，并把它们的完整量子通路在 2D 相干谱中分辨出来？**

具体目标：
1. 突破"集体激发非线性响应只能用线性谱间接推断"的局限，用双 THz 泵浦—光学探测 2D 相干谱直接分辨 magnon–phonon 的 SFG 与 DFG。
2. 厘清反铁磁 magnon 自身的二阶（整流 rect、二次谐波 SHG）与三阶（双量子相干 2Q、非重相 NR、重相 R、泵浦-探测 PP）非线性响应。
3. 探究这些非线性过程是否能在 THz 频段产生"自旋-晶格纠缠/双模压缩态"，并定量比较与 YIG 腔磁力学体系的优劣。

## 研究背景

- **集体激发的非线性前沿**：固体中的集体激发（magnon、phonon 等）是多体量子系统的基石。线性响应已有成熟理解，但非线性与非平衡动力学（尤其在低维关联材料中）远未充分探索。非线性过程编码了高阶相互作用，是线性谱无法触及的。
- **三波混频（TWM）的物理地位**：两个波耦合产生第三个波，频率为两者之和或之差。在磁学中，magnon 的 TWM 已被用于参数放大（parametric amplification）与谐波产生，是自旋波信息处理的核心。本工作将这一概念拓展到 hybrid 激发——coherent magnon–phonon TWM 是连接自旋与晶格子系统的基本非线性机制。
- **量子信息视角**：DFG 类比量子光学，是产生非经典态（squeezed magnon / phonon）的关键，是连续变量量子信息的根基。Hybrid magnon–phonon 纠缠有望实现 THz 频段的杂化量子架构。
- **既有实验空缺**：稀土正铁氧体（YFeO₃ 等）已观察到 magnon 谐波；复杂氧化物与拓扑绝缘体中有 phonon 非线性；CoF₂ 中有光介导 magnon-phonon 耦合迹象。但 magnon 与 phonon 之间的**元素性 SFG/DFG 过程一直未在相干层面被直接观测**。
- **材料平台：FePS₃**：范德华 AFM 绝缘体，Néel 温度 TN = 118 K，zigzag AFM 序，spins 面外取向，空间群 C2/m。Zigzag 序破缺面内旋转对称性 → 产生与磁序相关的线性二色性（LD）和线性双折射（LB），便于光学探测。增大原胞将布里渊区边界（M 点）的光学声子折叠到 Γ 点，得到 2.64 THz（Ph1）、2.83 THz（Ph2）、3.25 THz（Ph3）等模式。AFM magnon 与这些 Raman 活性声子线性杂化形成 magnon polaron，已被静 Raman 和 THz 谱证实。FePS₃ 的线性 magnon-phonon 耦合强度 g ≈ 83 GHz，cooperativity 约 15。
- **FePS₃ 与正铁氧体的本质差异**：FePS₃ 中 Dzyaloshinskii–Moriya 相互作用（DMI）被晶体对称性禁戒，沿 z 轴的旋转对称性本应抑制二阶 magnonic 响应。若在 FePS₃ 中仍观测到二阶信号，**必然源自一种额外的对称破缺机制**——本文将其归结为非线性 magnon–phonon 耦合。

## 研究方法

- **样品**：CVT 法（碘作输运剂）合成 FePS₃ 单晶，典型尺寸 10×10×0.5 mm³；沿 [0,0,1] 方向机械剥离出 **20 µm 厚**薄片。
- **激光与光源**：35 fs、1 kHz Ti:sapphire 再生放大器（Spectra-Physics Spitfire Ace）→ OPA（Light Conversion TOPAS-Prime）产生 1300 nm 泵浦（0.48 mJ），等分为两束（各 0.22 mJ）打 DSTMS（4-N,N-dimethylamino-4'-N'-methyl-stilbazolium 2,4,6-trimethylbenzenesulfonate）有机晶体，产生**双 THz 泵浦脉冲**，单泵浦配置峰值电场可达 **2.5 MV/cm**，双泵浦可达 **1.3 MV/cm**。
- **探测**：800 nm 线性偏振探测脉冲，透射过样品。利用 AFM 序的强 LB，THz 诱导的自由感应衰减把 magnon 振幅与相位编码到探测光的偏振态变化 ∆LB 上，∆LB 与 AFM magnon 振幅成正比。
- **低温与磁场**：自建低振动闭环低温恒温器（2.2–300 K），双 THz 路径充干燥空气；磁场实验在 SECUF 用 Oxford Spectromag-10T 超导磁体，Faraday 几何，磁场沿自旋方向与光传播方向，磁体内 E_THz 可达 200 kV/cm。
- **2D 相干谱方法**：两束近乎相同的 THz 泵浦 A、B 间隔 τ，系统扫描 τ 与探测延时 t，得到四个 2D 数据集；非线性通道定义为 **S_NL = S_AB − S_A − S_B**；对 τ 和 t 做 2D Fourier 变换得到 2D 谱（纵轴激发频率 ω_Exc、横轴探测频率 ω_Det）。
- **理论框架**：微观自旋-声子 Hamiltonian（包含张量交换 J_ij、单离子各向异性 Δ、声子动量 P_α 与位移 Q_α），交换张量按位移展开 J_ij(Q) ≈ J_ij − α_ij Q；Holstein–Primakoff 展开到三次方，给出 magnon–phonon 算符的立方耦合项；只保留 magnon 与 Ph3 模式的双模有效 Hamiltonian：
  H = ω_Mag a†a + ω_Ph3 b†b + g X_a X_b + β^bb_aa X²_a X_b + β^ab_bb X²_b X_a + µ X_a H(t)
  其中 ω_Mag = 3.7 THz、ω_Ph3 = 3.25 THz，立方耦合参数由第一性原理得到 **β^bb_aa ≈ 17 meV/Å**，而由自旋轨道耦合（α_SOC ∼ 0.1）与声子位移幅度 Q_b/l 共同抑制得 **β^ab_bb ≈ 0.017 meV/Å²**（约 β^bb_aa 的 10⁻³）。
- **Liouville-space Lindblad 模拟**：在 Liouville 空间中处理密度矩阵演化，从一开始即纳入耗散，显式分辨二阶与三阶响应函数，定性再现全部 TWM 与 magnonic 非线性特征。

## 主要发现与核心结论

1. **直接观测到 magnon–phonon DFG 模式**：单 THz 泵浦（2.5 MV/cm）时，在 1D 时域振荡中清晰地出现 **0.45 THz** 模式，严格等于 ω_Mag − ω_Ph3 = 3.7 − 3.25 = 0.45 THz；该模式在静 THz 与 Raman 谱中均不存在。
2. **温度依赖锁定 magnon 软化**：随温度升高，0.45 THz 模式红移，**始终锁定在 ω_Mag − ω_Ph3** 上，证明其来源于相干 Mag–Ph3 差频态而非光学探测的非线性伪迹。
3. **场强依赖确认非线性阶数**：在 2.2 K 下，magnon 与 Ph3 振幅对 THz 场**线性**标度；而 Mag–Ph3 DFG 振幅对 THz 场**二次方**标度，确认其为二阶非线性过程。低能 THz 光子、无宽带载流子响应、长寿命相干振荡、红外活性模的线性响应排除了多光子吸收、碰撞电离、Zener 隧穿等强场电致非线性。
4. **2D 谱解析 magnon 自身非线性通道**（零场）：
   - 二阶：magnon 整流 (0, ω_Mag)、SHG (2ω_Mag, ω_Mag)
   - 三阶：双量子相干 2Q (ω_Mag, 2ω_Mag)、NR (ω_Mag, ω_Mag)、PP (ω_Mag, 0)、R (ω_Mag, −ω_Mag)
   - 二阶信号场强**二次方**标度、三阶信号场强**三次方**标度。
5. **2D 谱直接定位 magnon–phonon TWM**：
   - **SFG** 出现在 (ω_Mag + ω_Ph3, ω_Ph3) = **(6.95, 3.25)** 与 **(6.95, 3.7)** THz，仅在 1.3 MV/cm 强场下被分辨，1D 谱中不可见。
   - **DFG** 出现在 **(0.45, 3.7)** THz（DFG I，非重相区）与 **(0.45, −3.25)** THz（DFG II，重相区），与单泵浦观测完全一致。
   - **未观察到 magnon 与 Ph1、Ph2 的 TWM 信号**。
6. **9 T 磁场下 Zeeman 分裂**：magnon 分裂为 Mag⁺ 与 Mag⁻，magnon 整流峰相应分裂；Mag–Ph3 DFG I 分裂为 (0.22, 3.45) 与 (0.65, 3.88) THz，DFG II 分裂为 (0.22, −3.23) 与 (0.65, −3.23) THz，峰位与静 magneto-THz 完全吻合；并出现 Mag⁺–Mag⁻ DFG（类比 YFeO₃ 中的 magnon-pair DFG）。
7. **二阶 magnonic 响应的对称性来源**：FePS 中 DMI 被晶体对称性禁戒，自旋进动本应保持绕 z 轴的旋转对称性；二阶 magnon 信号的存在**只能由非线性 magnon–phonon 耦合**导致。
8. **理论定量指认主导通道**：Liouville-Lindblad 模拟表明，仅含 X²_a X_b 项（β^bb_aa = 17 meV/Å）即可重现全部 DFG、SFG、整流、SHG、PP、2Q、NR、R 特征及场强依赖；而仅含 X²_b X_a 项（β^ab_bb = 0.017 meV/Å²）所给信号远小于实验值，并预言了 Ph3 整流——实验上未见。结论：**two-magnon-one-phonon 通道 X²_a X_b 是 FePS₃ 中 TWM 的主导机制**，微观上起源于声子对主导磁交换相互作用的调制。
9. **通向双模压缩与纠缠的路径**：DFG 的线性化 Hamiltonian 取得 (a†b† + ab) 规范形式，对应双模压缩算子——是连续变量量子信息的基础资源。证明性计算表明，在当前宽带 THz 条件下压缩效应仍较温和，但**采用窄带 THz 源即可显著增强**。
10. **与 YIG 腔磁力学的对比**：YIG 体系工作于微波频段（GHz magnon 与 ~10 MHz 声学声子），Fe

<!-- linsai-wikilinks -->
## 关联概念

- [[拓扑绝缘体]]
<!-- /linsai-wikilinks -->

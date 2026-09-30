---
title: "2024-2405_01351-high-harmonic-generation-from-electrons-moving-in-topologica"
type: "papers"
created: "2026-08-29T06:23:49Z"
updated: "2026-09-28T04:58:20Z"
tags: []
related: ["High harmonic generation from electrons moving in topological spin textures", "强场超快", "莫尔超晶格"]
source_raw: "2024-2405.01351-high-harmonic-generation-from-electrons-moving-in-topologica.md"
growth_stage: "seedling"
confidence: 0.5
auto_grown: true
review_status: "pending"
has_fulltext: true
digest_level: "fulltext"
---

• # High harmonic generation from electrons moving in topological spin textures

  ## 林赛的理解

  这项工作把 HHG 从“能带结构探针”进一步推向“Berry 曲率探针”。它利用自旋标量手性态提供了一个干净的对照实验：改变手性符号只翻转 Berry 曲率符号，而能带结构保持不变，因此任何 HHG 信号差异都可纯粹归因于量子几何。更反直觉的是，在光频远低于能隙的非微扰区，这种几何效应主要出现在**纵向**响应中，而非我们期待由反常速度主导的横向响应。对我们组而言，这意味着 HHG 不仅能探测实空间自旋纹理（莫尔、交变磁、skyrmion），还可能通过偏振角依赖与相位翻转来反演 Berry 曲率的符号；它是把强场超快光学与量子几何、拓扑磁性连接起来的一个直接接口。

  ## 研究问题

  论文要回答的核心问题是：**在自旋标量手性态（时间反演对称性破缺但空间反演对称性保持）中，HHG 如何反映 Berry 曲率等量子几何结构？** 具体而言，当 Berry 曲率符号因手性符号翻转而改变、但能带结构保持不变时，HHG 的横向与纵向响应分别受到怎样的影响？反常速度项在这里扮演什么角色？最终能否通过 HHG 光谱重建拓扑自旋纹理背后的几何信息？

  ## 研究背景

  HHG 作为探测电子超快动力学的强场光谱工具，近年来已被用于重建固体能带结构，并开始被拓展到 Berry 曲率、Berry 相等几何结构的探测。已有实验在 MoS₂、Bi₂Te₃ 表面态、Weyl 半金属 WP₂ 等空间反演破缺体系中观察到与 Berry 曲率相关的高次谐波，并通过光谱反演 Berry 曲率分布。然而，对于时间反演对称性破缺、由拓扑自旋纹理诱导 Berry 曲率的体系，HHG 中的几何效应研究还非常稀少。

  自旋标量手性态（scalar chiral state）是拓扑自旋纹理的最小单元，具有四子格磁有序，最近已在 CoTa₃S₆ 和 CoNb₃S₆ 中实验实现。该态具有量子化反常霍尔效应，其 Berry 曲率符号完全由标量手性 χ 的符号决定。由于其能带在改变 χ 符号时保持不变，它是研究“纯几何效应”的理想平台。

  ## 研究方法

  论文采用二维三角晶格上的铁磁 Kondo 晶格模型：

  $$H = \sum_{ij s} h_{ij} c_{is}^\dagger c_{js} - J_K \sum_{i s s'} \mathbf{S}_i \cdot \boldsymbol{\sigma}_{ss'} c_{is}^\dagger c_{is'}$$

  其中 $h_{ij} = -h_1$ 为最近邻跃迁，$J_K$ 为交换耦合，$\mathbf{S}_i$ 为冻结的经典局域自旋。四子格标量手性态由 $\mathbf{S}_1=(1,1,1)/\sqrt{3}$、$\mathbf{S}_2=(-1,-1,1)/\sqrt{3}$、$\mathbf{S}_3=(1,-1,-1)/\sqrt{3}$、$\mathbf{S}_4=(-1,1,-1)/\sqrt{3}$ 给出，标量手性 $\chi = \mathbf{S}_1 \cdot (\mathbf{S}_2 \times \mathbf{S}_3) + \mathbf{S}_4 \cdot (\mathbf{S}_3 \times \mathbf{S}_2) = 8/(3\sqrt{3}) \equiv \chi_0$。时间反演 $\mathbf{S}_m \to -\mathbf{S}_m$ 等价于 $J_K \to -J_K$，改变 Berry 曲率符号而保持能带不变。

  通过幺正变换 $U^\dagger h(\mathbf{k}) U = h_+(\mathbf{k}) \oplus h_-(\mathbf{k})$ 将 8×8 矩阵块对角化为两个 4×4 矩阵，实现高效实时演化。Berry 曲率由标准 Kubo 公式计算；Chern 数 $C_n = \int_{\text{BZ}} d^2k \, 2B_n(\mathbf{k})/(2\pi)$。

  电子实时动力学由含弛豫项的 von Neumann 方程描述：

  $$\frac{d\rho_{\mathbf{k}}}{dt} = -i[h(\mathbf{k}), \rho_{\mathbf{k}}] - \Gamma(\rho_{\mathbf{k}} - \rho_{0,\mathbf{k}})$$

  外场通过 Peierls 替换 $\mathbf{k}(t) = \mathbf{k} - \mathbf{A}(t)$ 引入，电场 $\mathbf{F}(t) = -\partial_t \mathbf{A}(t)$。矢量势采用连续波：

  $$A_\alpha(t) = -\frac{F_{0,\alpha}}{\Omega}\sin(\Omega t - \phi_\alpha) \times \begin{cases} e^{-t^2/(2\tau^2)} & (t<0) \\ 1 & (t \ge 0) \end{cases}$$

  线偏振由 $F_{0,x}=F_0\cos\psi$、$F_{0,y}=F_0\sin\psi$、$\phi_x=\phi_y=\phi$ 描述；左/右圆偏振由 $F_{0,x}=F_{0,y}=F_0$、$(\phi_x,\phi_y)=(-\pi/2,0)$ 或 $(+\pi/2,0)$ 描述。

  电流密度 $\mathbf{J}(t) = (1/NA)\sum_{\mathbf{k}} \text{Tr}[\rho_{\mathbf{k}} \mathbf{v}(\mathbf{k})]$，辐射强度 $I_\alpha(\omega) = \omega^2 |J_\alpha(\omega)|^2$。von Neumann 方程用四阶 Runge-Kutta 求解，时间步长 $\delta t = 0.01\hbar/h_1$，k 点数目 $N=502$（材料参数计算中用到 $N=1002$、$N=2002$）。

  论文中取 $h_1=\hbar=e=a=1$，能量单位为 $h_1$，时间单位为 $\hbar/h_1$，电流密度单位为 $eh_1/(\hbar a)$，电场单位为 $h_1/(ea)$。若 $h_1=1$ eV、$a=1$ nm，则 $\hbar/h_1=0.66$ fs，$eh_1/(\hbar a)=2.4$ kA cm⁻¹，$h_1/(ea)=10$ MV cm⁻¹。

  ## 主要发现与核心结论

  1. **平衡态几何结构**：在磁布里渊区中存在四条双重简并能带。当 $\chi=+\chi_0$ 时，四条能带的 Chern 数从下到上依次为 $C_1=-1$、$C_2=+1$、$C_3=+1$、$C_4=-1$；$\chi=-\chi_0$ 时符号全部翻转。改变 $\chi$ 符号只改变 Berry 曲率 $B_n(\mathbf{k})$ 的符号，不改变能带 $\varepsilon_n(\mathbf{k})$。

  2. **主要参数下的 HHG（$J_K=3$，$n_e=0.5$）**：
     - 光学间隙在 $\Gamma$ 点为 $\varepsilon_3(\mathbf{k})-\varepsilon_2(\mathbf{k})=4$，但此处跃迁偶极矩为零；显著吸收峰出现在 $\omega=4.6$，对应 K 点的带间跃迁。
     - 驱动光频率取 $\Omega=10\times 2\pi/500=0.126$，不足光学间隙的 1/30；弛豫率 $\Gamma=0.1$，升坡时间 $\tau=6$，相位 $\phi=0$。
     - 光周期 $T=2\pi/\Omega=50$，系统在几个光周期后达到稳态。
     - 纵向谱 $I_x(\omega)$ 与横向谱 $I_y(\omega)$ 覆盖相同频率范围，横向强度比纵向低数个量级；在 $\omega\lesssim 10$ 区域出现平台。
     - 由于空间反演对称性保持，只出现奇次谐波，偶次谐波消失。
     - 改变手性符号后，$I_y(\omega)$ 的强度不变，但相位翻转：$\delta_y = \arg J_y(\omega)|_{\chi=-\chi_0} - \arg J_y(\omega)|_{\chi=+\chi_0} = \pi$（奇次谐波），表明横向响应与 Berry 曲率/标量手性相关。

  3. **振幅依赖与阈值行为**：
     - 当 $F_0 \lesssim 0.1$ 时，$J_x(n\Omega) \propto F_0^n$，处于微扰区。
     - 非微扰转变发生在 $F_0 \sim 1$ 附近。
     - 基波振幅满足 $|J_x(\Omega)| = 52.02 \exp(-13.22/F_0)$，激发电子密度呈现类似行为，说明 $F_0 \gtrsim 1.5$ 时以带间隧穿激发为主；$F_0 \lesssim 1.5$ 时隧穿激发可忽略。
     - 图 5(a) 中白色虚线给出 Bloch 振荡频率上限 $\omega=F_0$（$\psi=0$ 时），该线以下主要包含带内电流贡献。

  4. **偏振角依赖的几何效应**：
     - 对基波（$n=1$），手性符号差异几乎可忽略，且近似不依赖偏振角 $\psi$，继承六重对称体系的连续旋转对称性。
     - 对三次及更高次谐波，谐波强度强烈依赖 $\psi$，并对 $\chi$ 符号表现出明显差异。
     - 将谱分解为平行于电场分量 $I_\parallel$ 和垂直分量 $I_\perp$ 后发现，对任意 $\psi$ 都有 $I_\parallel \approx I$，即反常速度在带内电流中的贡献无法解释观察到的手性符号依赖；主导贡献来自**带间电流**。

  5. **电子-空穴对实时轨迹分析**：
     - 半填充时主要激发第二价带到第三导带的电子-空穴对。
     - 电子-空穴相对位移 $\delta\mathbf{r}(t) = \int_0^t \delta\dot{\mathbf{r}}(t') dt'$，相对速度 $\delta\dot{\mathbf{r}} = \partial_{\mathbf{k}}[\varepsilon_3(\mathbf{k})-\varepsilon_2(\mathbf{k})] + \mathbf{F}(t)\times[\mathbf{B}_3(\mathbf{k})-\mathbf{B}_2(\mathbf{k})]$。
     - 在 $\mathbf{k}_0=(0,0)$、$\psi=32^\circ$、$F_0=1$、$\Omega=0.126$ 的代表性分析中：
       - 情况 (i)：对 $\chi=+\chi_0$，复合发生在 $\phi/\pi=0.344$、$t/T=0.800$；对 $\chi=-\chi_0$，复合发生在 $\phi/\pi=0.333$、$t/T=0.799$。两者轨迹接近时间反演，但反常速度导致复合能量有细微差别。
       - 情况 (ii)：在 $\phi/\pi=0.2416$、$t/T=0.344$ 处，电子-空穴对只在 $\chi=-\chi_0$ 时复合；$\chi=+\chi_0$ 时不返回原点，不对带间电流贡献。
     - 由此推断，手性符号依赖之所以表现为纵向响应，是因为反常速度调制了电子-空穴对的空间轨迹和复合条件。

  6. **贴近真实材料的参数（$J_K=0.4$，$n_e=0.75$）**：
     - 能带结构与 Berry 曲率如图 9(a) 所示；化学势 $\mu=2.137$；只在三分之四填充时体系为绝缘体。
     - 纵向电导 $\sigma_{xx}(\omega)$ 在 $\omega=0.42$ 处有显著吸收峰，对应 $\Gamma$–M 线上上两能带间的跃迁。
     - dc 极限下 $\sigma_{xy}(\omega)$ 达到量子化值 $+e^2/(2\pi\hbar)$。
     - 取 $F_0=0.1$、$\Omega=0.126$，横向响应 $I_y$ 出现，量级与纵向 $I_x$ 相同或低数个量级；由于总带宽约 9，截止能量约为 8。
     - 振幅依赖图 11(b) 中基波满足 $|J_x(\Omega)| = 0.3692 F_0 + 0.6032 \exp(-0.2177/F_0)$，虚线为线性分量。
     - 非微扰转变发生在更低的 $F_0$；在 $F_0=0.1$ 时，前五阶谐波尚未出现图 6 中那样显著的角度依赖。
     - 对任意 $\psi$ 仍有 $I_\parallel \approx I$，确认“纵向响应主导手性符号依赖”这一结论不依赖于模型参数或电子密度。

  7. **其他偏振与对照态**：
     - 附录 A 显示在近共振驱动下，横向响应可与纵向相当甚至更强，但纵向响应仍保留手性符号依赖。
     - 附录 B 总结圆偏振驱动结果。
     - 附录 C 对比 120° Néel 态（Berry 曲率为零），在线偏振沿高对称方向时无类似手性依赖，突出 Berry 曲率的必要性。

  ## 潜在研究方向

  1. **考虑载流子密度的时间演化与多 k 点干涉**：论文中的电子-空穴轨迹分析是简化的单 k 点图像，未包含激发后载流子密度随时间变化以及不同 $\mathbf{k}_0$ 激发对之间的干涉，需要更全面的非微扰分析。

  2. **真实材料的金属性与带内贡献**：CoTa₃S₆ 和 CoNb₃S₆ 中的标量手性态为金属态，会增强带内电流贡献。实验上需要在高于 Bloch 振荡频率的频段观测，才能更清晰地分离带间电流的几何信号。

  3. **单晶样品与畴结构**：由于六重对称性使线性响应呈现连续旋转对称，验证论文预测需要无晶界、单畴的单晶样品，畴壁或颗粒边界会引入额外的角度依赖噪声。

  4. **Berry 曲率的定量反演**：本文展示了手性符号导致的相位翻转与偏振角依赖，但尚未建立从 HHG 光谱到 Berry 曲率分布的完整反演算法；可借鉴 WP₂ 等体系的方法，发展针对时间反演破缺磁性体系的反演方案。

  5. **有限温度、 disorder 与弛豫机制的影响**：实际材料中存在热涨落、杂质散射和更复杂的弛豫通道，这些会如何改变纵向几何响应的辨识度，尚待研究。

  6. **与其他拓扑磁性结构（skyrmion、meron、交变磁）的对比**：将标量手性态的结论推广到更大磁单胞的拓扑自旋纹理，探索 HHG 对实空间自旋手性分布的分辨能力。

  7. **超快操控与动态磁有序**：论文假设局域自旋在电子动力学时间尺度内冻结；若考虑光场同时也能驱动自旋动力学，HHG 可能同时耦合电荷与自旋自由度，开辟新的非平衡拓扑磁探测通道。

  ## 与林赛研究的关联

  这项工作与我们组在 **HHG、强场驱动、量子几何、莫尔/交变磁** 方向高度相关：

  - **HHG 作为 Berry 曲率探针**：我们关注如何把强场超快光谱发展成量子几何结构的测量工具。本文提供了“保持能带不变、只翻转 Berry 曲率符号”的理想模型，为设计对照实验和反演算法提供了范式。
  - **交变磁与拓扑磁性**：标量手性态、skyrmion 等拓扑自旋纹理是交变磁/手性磁性的典型代表。本文表明 HHG 中的纵向响应能敏感反映这些体系的手性符号，可与我们的“强场超快光学探测量子磁性”课题对接。
  - **莫尔体系**：莫尔超晶格中可形成类似的自旋纹理与拓扑能带。把本文的 Kondo 晶格模型与莫尔 Hubbard/Kondo 模型结合，有望发展出探测莫尔平带 Berry 曲率与量子几何的 HHG 方案。
  - **阿秒时间分辨**：HHG 本身产生阿秒量级辐射，本文的实时演化方法与电子-空穴轨迹分析可直接用于我们阿秒泵浦-探测实验的模拟与解释。
  - **反常速度 vs 带间电流**：这一机制区分对我们的理论建模有直接影响——在构建强场驱动下的拓扑材料响应时，不能仅依赖带内反常速度图像，必须同时考虑带间复合条件被 Berry 曲率调制。

  ## 来源

  - 蒸馏自全文（deep-read）

<!-- linsai-wikilinks -->
## 关联概念

- [[High harmonic generation from electrons moving in topological spin textures]]
- [[强场超快]]
- [[莫尔超晶格]]
<!-- /linsai-wikilinks -->

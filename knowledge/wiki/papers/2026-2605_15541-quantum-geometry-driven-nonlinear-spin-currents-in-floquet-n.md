---
title: "2026-2605_15541-quantum-geometry-driven-nonlinear-spin-currents-in-floquet-n"
type: "papers"
created: "2026-08-30T08:28:51Z"
updated: "2026-09-12T04:56:00Z"
tags: []
related: ["arpes"]
source_raw: "2026-2605.15541-quantum-geometry-driven-nonlinear-spin-currents-in-floquet-n.md"
growth_stage: "seedling"
confidence: 0.5
digest_level: "fulltext"
---

# Quantum Geometry-Driven Nonlinear Spin Currents in Floquet Non-Hermitian Altermagnets — Deep Research Note

## 林赛的理解

作为强场超快光学 PI，我读这篇工作最直接的感受是：**它把"量子几何—量子几何驱动响应—Floquet/周期驱动—非厄米"这条逻辑链搬进了交变磁（altermagnet）自旋电子学里，并明确指出在 Floquet 工程后的 d-wave 交变磁体中，非线性自旋流是被 quantum metric（不是 Berry curvature、不是 Berry connection dipole）所主导**。这件事对我们组意义在于：(i) 它把"光学偏振（ϕ）作为主动旋钮"做了完整理论化——这是我们组在 HHG/阿秒/强场驱动实验中已经在玩的事，只是对象换成了自旋流而非谐波；(ii) 它给出的表达式是 band-renormalized quantum metric $G^{LR}_{\mu\nu}$、biorthogonal 态 $\psi^L/\psi^R$、covariant derivative $D_\nu$ 等一套完整几何语言，与我们目前 Berry-MnPS3-Rashba 课题里的强场相位/几何相位框架可以对接；(iii) 论文已经把参数拍定（$\omega=10$, $t_0=0.5$, $\alpha=0.2$ 等），数值复现门槛低，可以快速做 benchmark 与拓展。

具体地，这篇文章对我们正在进行的"berry-MnPS3-rashba"课题的接口有四条：(a) Floquet 展开的 Jacobi-Anger + 高频极限 $\omega\gg t_0$，几乎可以原样套到 MnPS3 的光驱动哈密顿量上；(b) 量子几何张量（QGT）分解 QM/BC/BCD 三块的思路与 Rashba/非中心对称体系中的非线性位移电流框架同构；(c) "upper band 稳态输运主导"的论据来自 Im$\xi_n$ 的 lifetime 论证，可以延伸到莫尔（moiré）平带等具有强虚部能谱的体系；(d) 文章建议的 RuO$_2$/Permalloy 异质结构 + 太赫兹发射实验，是我们做"光—自旋—THz"闭环的天然实验锚点。

## 研究问题

本文要回答的核心问题是：**如何在交变磁体（altermagnet）中实现自旋响应的动态调控，并把这种调控的物理根源归结为量子几何量？** 论文的中心论点可以分解为三层：

1. **框架问题**：在具有谱线隙（spectral line gap）的非厄米（non-Hermitian）相中，二阶非线性自旋电导率 $\sigma^{i\mu\nu}_{\alpha}$ 是否可以被解析地分解为三个量子几何贡献之和？
2. **物理问题**：对于 Floquet 驱动的 d-wave 交变磁体，这个非线性自旋流的三个分量（几何项 $\Gamma_{\rm geom}$、磁电自旋霍尔项 $\Gamma_{\rm magneto}$、极化项 $\Gamma_{\rm polar}$）哪个占主导？
3. **可控性问题**：周期光场的偏振参数（相位 $\phi$）能否作为主动旋钮，在不改变材料的前提下切换——甚至严格反转——纵向与横向自旋流的方向？

## 研究背景

**学术脉络**可以梳理为四条并行的线索，本文处于其交汇点。

1. **非厄米拓扑与对称性扩展**：传统 10 重 Altland-Zirnbauer 分类在非厄米下破裂，转座（transposition）和复共轭不等价，时间反演与粒子—空穴对称性解耦，扩展为 38 重 Bernard-LeClair 分类。点隙（point gap）拓扑由非厄米趋肤效应（NHSE）主导；而线隙（line gap）相虽可绝热连通厄米系统，但其非厄米性仍对响应函数有本质修正。

2. **量子几何张量（QGT）与量子度量（QM）的兴起**：QGT 是把 Berry curvature（BC, $\Omega$）和 quantum metric（QM, $G$）统一在一个复几何对象中的工具。QM 度量 Hilbert 空间中相邻态的距离，在拓扑相中被 BC 从下方界定、并与量子 Fisher 信息直接挂钩。近年 QM 被发现支配：超流权重、线性与非线性光学电导率、非线性量子谷霍尔效应等宏观可观测量。

3. **交变磁（altermagnet）作为第三类共线磁有序**：传统仅识别铁磁（全局破缺 $\mathcal{T}$，净磁矩）和反铁磁（净磁矩为零，亚晶格反平行）。Šmejkal–Sinova–Jungwirth 的对称性分类证明动量依赖的自旋劈裂对应第三类基础磁相。实验锚点：金属性 RuO$_2$、半导体 MnTe；ARPES 与输运测量已确认其标志性动量依赖自旋劈裂。

4. **Floquet 工程用于磁性体系**：周期性光场已在反铁磁中动态解除 Kramers 自旋简并、产生稳态纯自旋流、构造光致奇字称磁态。Floquet 提供了把"gapless 体系变成 line-gapped 体系"这一关键操作。

**研究动机**：上述四条线索天然地汇聚于一个未回答的问题——在交变磁体里，光学 Floquet 工程 + 非厄米（通过铁磁邻层耦合引入复自能）能否为非线性自旋输运提供量子几何级的解析控制？本文填补这一空缺。

## 研究方法

**数据/模型来源**：纯解析 + 数值计算。没有任何实验数据，但论文末尾给出了实验可行性方案。

**理论框架**：

- **Biorthogonal 基底**：非厄米系统需用左右本征态 $\psi^L_{n,k}, \psi^R_{n,k}$ 描述。Berry 连接 $A^{LR}_{mn,\mu}=i\langle\psi^L_{m,k}|\partial_\mu \psi^R_{n,k}\rangle$，量子度量 $G^{LR}_{\mu\nu}$。
- **Schrieffer-Wolff（SW）变换**：把含电场偶极相互作用 $-eE\cdot \hat r$ 的哈密顿量做块对角化，得到一阶 $S^{(1)}_{mn}=eE_\mu A^{LR}_{mn,\mu}$ 与二阶 $S^{(2)}_{mn}=-ie^2 E_\mu E_\nu D_\nu A^{LR}_{mn,\mu}/(\xi_n-\xi_m)$，其中 $D_\nu$ 为协变动量导数。
- **半经典自旋流**：$J^\alpha_i=\int_k f_k s_n \dot r_i$。Fermi-Dirac 分布采用 $f_k=[1+\exp({\rm Re}\,\xi_n/k_BT)]^{-1}$，$\hbar=k_B=e=1$。
- **Floquet 有效哈密顿量**：高频极限 $\omega\gg t_0$ 下，Jacobi-Anger 展开给出 $H_{\rm eff}(k,\phi)=H(k)+\frac{1}{\omega}[H_1(k,\phi),H_{-1}(k,\phi)]$。

**材料/模型体系**：2D 平方格子 d-wave 交变磁体，总哈密顿量
$$H(k)=H_0(k)+H^d_{\rm AL}(k)+H_R(k)+H_{\rm NH}-\mu\sigma_0,$$
具体分量：
- $H_0(k)=[-2t_0(\cos k_x+\cos k_y)-\mu]\sigma_0$
- $H^d_{\rm AL}(k)=\alpha[2\sin k_x\sin k_y\sin 2\theta+(\cos k_x-\cos k_y)\cos 2\theta]\sigma_z$
- $H_R(k)+H_{\rm NH}=\lambda_R(\sin k_y\sigma_x-\sin k_x\sigma_y)-i(\gamma\sigma_x+\Gamma\sigma_0)$

非厄米自能参数：$\gamma=(\Gamma_\uparrow-\Gamma_\downarrow)/2$、$\Gamma=(\Gamma_\uparrow+\Gamma_\downarrow)/2$，由 $x$ 极化铁磁邻层诱导。

**驱动场**：椭圆偏振矢势 $A(t)=A(\sin\omega t,\cos(\omega t+\phi))$，通过 Peierls 替换 $k_{x,y}(t)=k_{x,y}+A(\sin\omega t,\cos(\omega t+\phi))$ 引入时间依赖。

**数值参数**（贯穿全文）：
- $t_0=0.5$, $\alpha=0.2$, $\lambda_R=0.01$, $\Gamma=0.05$, $\gamma=0.25$, $\theta=\pi/4$（即 d$_{xy}$ 对称性）, $\omega=10$, $T=0.01$, $A=1$
- Fig. 1 用 $\phi=\pi/2$；Fig. 2 用同一参数；Fig. 3 用 $\mu=-0.3$。

**关键技术**：
1. SW 变换分两阶给出 $\Gamma_{\rm geom}$（Eq. 2）、$\Gamma_{\rm magneto}$（Eq. 3）、$\Gamma_{\rm polar}$（Eq. 4）三个分离的贡献项；
2. Floquet 展开把无隙的原始 d-wave 谱打开成 line gap，使整个 line-gapped 非厄米理论框架可应用；
3. 取目标带 $n$ 为上带（蓝带）——下带（灰带）因 ${\rm Im}\,\xi_n$ 更负、寿命显著更短，作为瞬态模式被忽略；
4. 数值分解三贡献（绿/黑/蓝）在 Fig. 2、3 中以颜色叠加于总响应（红圈）。

## 主要发现与核心结论

**核心解析结果（Eq. 1）**：线隙非厄米相中本征非线性自旋电导率分解为三部分
$$\sigma^{i\mu\nu}_\alpha=\int_k f_k\bigl(\Gamma^{i\mu\nu}_{\rm geom}+\Gamma^{i\mu\nu}_{\rm magneto}+\Gamma^{i\mu\nu}_{\rm polar}\bigr).$$
各分量的物理含义：
- $\Gamma_{\rm geom}$（Eq. 2）：平衡自旋 $s^\alpha_{nn}$ 被二阶异常速度搬运，物理上是 **non-Hermitian 自旋极化的位移电流**（shift current 模拟物）；
- $\Gamma_{\rm magneto}$（Eq. 3）：一阶场致自旋极化被一阶反常 Hall 速度横向推动，表现为 **intrinsic 非线性自旋霍尔效应**；
- $\Gamma_{\rm polar}$（Eq. 4）：二阶自旋极化被无扰群速度 ${\rm Re}[\partial_i\xi_n]$ 纵向搬运，包含 **quantum polarizability/Berry dipole**。

**数值结果**：

1. **QM 占主导**（Fig. 1、2、3 一致结论）：$\sigma^{yyy}_z$、$\sigma^{xxx}_z$、$\sigma^{xyy}_z$、$\sigma^{yxx}_z$ 四个分量在 $-0.5\lesssim\mu\lesssim 0.5$ 范围内都几乎完全跟着 $\Gamma_{\rm geom}$（绿色）走。$\mu\approx 0$ 附近 Berry curvature dipole（黑色）的极化项有少量贡献，但仍被 QM 压过。结论："the bare quantum metric predominantly dictates these nonlinear spin responses."

2. **化学势控制**：Figs. 1(b)–(f) 显示 $g_{xy}$（QM 实部）与 $\Omega$（Berry curvature）在不同 $\mu$ 下集中分布于动量空间不同位置；通过调节 $\mu$ 可以让 Fermi 海与高几何密度区重叠/不重叠，从而调控 INSC。

3. **偏振 $\phi$ 可反转自旋流方向**（Fig. 3 的最强结论）：$\sigma^{xxx}_z$ 与 $\sigma^{xyy}_z$ 随 $\phi$ 变化出现 **严格符号反转（strict sign reversal）**。总响应（红圈）与几何项（绿色）**完美贴合（perfectly track）**，而 $\sigma^{yyy}_z$、$\sigma^{yxx}_z$ 的总响应则与 $\Gamma_{\rm geom}$ 完全重合、且与 $\Gamma_{\rm magneto}$ 解耦。这意味着：**偏振 $\phi$ 是主动选向旋钮**，纵向与横向自旋流方向都可纯光控反转。

4. **重要细节**：
   - Floquet 工程把原始无隙 d-wave 谱打开为 line gap（Fig. 1(b)），从而使 line-gapped 框架适用；
   - 在低 $T=0.01$ 下，式 (1)–(4) 表明 INSC 取决于 Fermi 海内 QM 与 BC 的分布；
   - 实验建议：RuO$_2$/Permalloy 异质结构 + 飞秒激光脉冲 + time-resolved terahertz emission spectroscopy。

## 潜在研究方向

1. **波包宽度与弛豫时间 $\tau$ 的影响**：本文明确排除了 $E\tau$（电场—寿命）乘积效应，因为只考察 intrinsic 几何贡献。但在实验尺度，$\tau$ 与 wave-packet width 的耦合是真实存在的，理论与实验如何桥接需要进一步考虑。

2. **下带（低带）的贡献**：作者论证下带因 Im$\xi_n$ 更负、寿命更短，作为瞬态模式被忽略。这在长期稳态输运下成立，但对短脉冲（飞秒—阿秒）驱动的瞬态自旋流，下带的相干叠加可能产生可观修正。这是 **强场超快实验最直接的拓展方向**。

3. **非微扰强场区**：Floquet 有效哈密顿量建立在高频极限 $\omega\gg t_0$（论文取 $\omega=10$、$t_0=0.5$）和弱场 $A=1$ 上。向更高 $A$、更低 $\omega$（包含共振、非微扰 HHG 区）扩展会触及 non-perturbative 区域，与我们组强场方向的耦合点最深。

4. **3D / 莫尔扩展**：当前模型是 2D 平方格子 d-wave AM。莫尔（moiré

<!-- linsai-wikilinks -->
## 关联概念

- [[arpes]]
<!-- /linsai-wikilinks -->

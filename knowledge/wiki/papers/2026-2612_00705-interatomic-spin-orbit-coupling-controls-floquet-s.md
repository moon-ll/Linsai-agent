---
title: "2026-2612_00705-interatomic-spin-orbit-coupling-controls-floquet-s"
type: "papers"
created: "2026-12-15T11:11:49Z"
updated: "2026-12-15T11:32:46Z"
tags: []
related: ["光致反常霍尔效应", "光致拓扑相变", "反常霍尔效应", "强场超快"]
source_raw: "2026-2612.00705-interatomic-spin-orbit-coupling-controls-floquet-s.md"
growth_stage: "seedling"
confidence: 0.5
digest_level: "fulltext"
---

# 原子间自旋—轨道耦合调控 Floquet 自旋分裂与多重拓扑相变

## 林赛的理解

我把这篇工作的核心价值理解为：**不能用平衡态中“看起来足够好”的 SOC 描述，去代替 Floquet 驱动下真正起作用的微观 SOC。** 对原位 SOC 而言，模型通常可以正确给出 Bi/Sb  buckled honeycomb 单层的 HOTI–QSH 边界；但换成圆偏振光驱动后，原子间 SOC 会显著放大自旋分裂，并决定是否能出现连续两次拓扑转变。只保留原位 SOC 的模型可能给出正确的平衡拓扑，却会严重低估强场下的自旋分裂，甚至漏掉关键拓扑路径。

对我们而言，最可复用的不是某一个具体相图，而是一个可以用于强场超快实验的**参数指纹**：在弱 SOC、领先阶 \(1/\Omega\) 展开下，原位 SOC 对 Floquet 自旋分裂的贡献从 \(\lambda_{\mathrm{on}}^2\) 开始，而原子间 SOC 已经有线性 \(t_{\mathrm{soc}}\) 项；反转圆偏振手性会反转分裂符号。由此可以通过改变驱动场、拟合分裂标度，并结合 Floquet–Bloch 态或边缘态来区分两种 SOC，而不必只依赖平衡能带。

材料上，SbBi 单层对应约 \(0.38\ \mathrm{eV}\) 的带隙和 \(C=0\rightarrow1\rightarrow2\) 的连续转变路径，适合研究多重 Floquet 拓扑转变；Bi 单层则从 QSH 态直接进入 \(C=2\) 态，并且具有强本征 SOC，更适合研究强 SOC、QAH 边缘态和自旋分裂。不过，本文仍是单色圆偏振条件下的理论工作，没有处理少周期阿秒脉冲、HHG、非相干加热和材料耗散，因此应把它视为强场方案的**哈密顿量与判据基线**，而不是现成的实验处方。

## 研究问题

论文围绕以下三个层次的问题展开：

1. **SOC 的微观形式如何分别影响平衡拓扑与 Floquet 拓扑？**  
   将 SOC 区分为同一晶格位点上的原位 SOC 与不同原子间、显式依赖动量的自旋依赖跃迁，考察二者在平衡能带、光致自旋分裂和光致拓扑相变中的不同作用。

2. **初始平衡拓扑是否决定 Floquet 拓扑转变路径？**  
   对 buckled honeycomb 单层分别从 HOTI 和 QSH 初态出发，检验圆偏振光是否导致不同数量、不同拓扑类型的相变：
   - HOTI 是否能够依次进入 \(|C|=1\) 和 \(|C|=2\)；
   - QSH 是否直接进入 \(C=2\)。

3. **原子间 SOC 在 Floquet 自旋分裂中为何更有效？**  
   建立对称性约束的 \(k\cdot p\) 模型，在弱 SOC 和领先阶 \(1/\Omega\) 展开下比较两类 SOC 的最低阶贡献，并判断这种理论结论能否在 Bi 和 SbBi 单层的第一性原理计算中复现。

论文的中心论点是：**SOC 在平衡态中是否重要，与它在 Floquet 响应中是否重要并不等价；原子间 SOC 即使只轻微改变平衡拓扑，也可以重塑光致自旋分裂和拓扑相变路径。**

## 研究背景

周期光场可以通过 Floquet 工程打开能隙、诱导能带反转并产生拓扑相变。相关理论已经建立了有效哈密顿量、准能带和 Floquet 拓扑分类等基本框架；圆偏振光因能破坏时间反演对称性，被用于产生光致反常霍尔效应、旋向依赖光电流和自旋选择态。实验方面，黑磷中的赝自旋选择 Floquet 工程、graphene 中 Floquet–Bloch 态以及光致反常霍尔输运，已经证明周期驱动能够在真实二维材料中重塑电子态。

二维非磁性材料特别适合这一问题，因为不需要预先引入磁序，光场本身即可成为主要的拓扑控制手段。与此同时，二维材料的可调结构对称性、量子限域和轨道—自旋—谷自由度，使 HOTI、QSH、QAH 等拓扑态能够出现在同一类材料平台中。buckled group-V 单层尤其典型：

- Bi 基单层通常被视为大带隙 QSH 候选体系；
- Sb 基单层与结构起伏诱导的 HOTI 和角态密切相关；
- Bi、SbBi 等体系的多 \(p\) 轨道结构意味着 SOC 和光场之间的耦合不能简单视为单轨道模型。

既有紧束缚模型通常只包含原位 SOC。Kato 与 Ogata 在 2025 年提出的扩展 Slater–Koster 形式则可以统一描述多轨道、多原子体系中的原子间 SOC。原位 SOC 是局域的，而原子间 SOC 显式依赖动量，因此二者对周期电磁场的耦合方式并不相同。此前对光致拓扑相变的研究已经包括单层 Bi 的光致电子与自旋拓扑相变，但原子间 SOC 对 Floquet 自旋分裂和多重拓扑路径的独立作用仍缺少系统区分。

## 研究方法

本文为理论计算工作，没有实验光路或样品测量装置；方法密度较高，以下按方法卡整理其可复用模型、参数、计算序列、判据和适用边界。

### 1. 原理

#### 1.1 扩展 Slater–Koster 自旋紧束缚模型

论文在 buckled honeycomb 单层上构造包含 \(p_x,p_y,p_z\) 轨道的自旋ful TB 模型：

\[
\begin{aligned}
H={}&H_{\rm on}+H_0+H_{\rm SOC}^{o}+H_{\rm SOC}^{i}\\
={}&\sum_{j,\mu,\sigma}\epsilon_\mu c^\dagger_{j\mu\sigma}c_{j\mu\sigma}
+\sum_{j,j',\mu,\mu',\sigma}
t_{\mu\mu'}(\mathbf R_{jj'})c^\dagger_{j\mu\sigma}c_{j'\mu'\sigma}\\
&+\lambda_{\rm soc}\sum_j\mathbf S_j\cdot\mathbf L_j
+\sum_{j,j',\mu,\mu',\sigma,\sigma'}
c^\dagger_{j\mu\sigma}
\left[i\lambda_{\mu\mu'}(\mathbf R_{jj'})\cdot\boldsymbol{\sigma}\right]
\sigma_{\sigma\sigma'}c_{j'\mu'\sigma'}.
\end{aligned}
\]

其中：

- \(H_{\rm on}\)：两个子晶格的原位能；
- \(H_0\)：常规、自旋无关的 SK 跃迁；
- \(H_{\rm SOC}^{o}\)：原位 SOC；
- \(H_{\rm SOC}^{i}\)：由原子间 SOC 产生的自旋依赖跃迁。

仅保留最近邻跃迁时，模型包含 **8 个独立参数**：两个原位能、\(V_{pp\sigma}\)、\(V_{pp\pi}\)、\(\lambda_{\rm soc}\)、\(K_{pp\sigma}\)、\(K'_{pp\pi}\) 和 buckling 角 \(\theta\)。

#### 1.2 Floquet 驱动与拓扑计算

圆偏振光通过 Peierls 替换引入：

\[
\mathbf k\rightarrow\mathbf k+\frac{e\mathbf A(t)}{\hbar},
\]

\[
\mathbf A(t)=A[\cos(\omega t)\mathbf e_1+\sin(\omega t)\mathbf e_2]
\]

用于手性分析时写成

\[
\mathbf A(t)=A[\cos(\omega t)\mathbf e_1+\eta\sin(\omega t)\mathbf e_2],
\qquad \eta=\pm1,
\]

其中 \(\eta=+1\) 和 \(\eta=-1\) 分别对应右、左圆偏振。定义

\[
\mathcal A=\frac{eA}{\hbar},
\qquad
\Omega=\hbar\omega.
\]

在高频区保留领先修正：

\[
H_F\simeq H^0+\frac{[H_{+1},H_{-1}]}{\Omega}.
\]

#### 1.3 对称性约束 Floquet \(k\cdot p\) 模型

为解析两类 SOC 的最低阶贡献，论文在 \(\Gamma\) 点附近建立基为

\[
|\xi,p_\alpha,\sigma\rangle,
\]

其中 \(\xi=\pm1\) 为反演本征值，\(\alpha=x,y,z\) 为轨道，\(\sigma=\uparrow,\downarrow\) 为自旋的 **12-band** 模型：

\[
\begin{aligned}
H_{12}(\mathbf k)={}&
\Delta_{cf}L_z^2+\Delta_\mu\mu_z+\Delta_{\mu L}\mu_zL_z^2
+\lambda_{\rm on}\mathbf L\cdot\mathbf S\\
&+\mu_y\left[
v_1(k_xQ_{zx}+k_yQ_{zy})+
v_2(k_xQ_d-k_yQ_{xy})
\right]\\
&+t_{\rm soc}\mu_y\Big[
L_z(k_xS_x+k_yS_y)+S_z(k_xL_x+k_yL_y)\\
&\qquad\qquad
+k_x(L_xS_x-L_yS_y)-k_y(L_xS_y+L_yS_x)
\Big],
\end{aligned}
\]

其中

\[
Q_{xy}=\frac{\{L_x,L_y\}}2,\quad
Q_{zx}=\frac{\{L_z,L_x\}}2,\quad
Q_{zy}=\frac{\{L_z,L_y\}}2,\quad
Q_d=\frac{L_x^2-L_y^2}{2}.
\]

\(\mu_i\) 作用于反演扇区，\(L_i\) 和 \(S_i\) 分别为轨道与自旋角动量算符。将高频 Floquet 有效哈密顿量投影到低能导带、价带双重态后，得到 **4-band** 模型：

\[
H_F(\mathbf k)=
\operatorname{diag}(E_c,E_c,E

<!-- linsai-wikilinks -->
## 关联概念

- [[光致反常霍尔效应]]
- [[光致拓扑相变]]
- [[反常霍尔效应]]
- [[强场超快]]
<!-- /linsai-wikilinks -->

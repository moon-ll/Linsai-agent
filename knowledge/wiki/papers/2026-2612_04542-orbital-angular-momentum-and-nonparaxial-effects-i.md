---
title: "2026-2612_04542-orbital-angular-momentum-and-nonparaxial-effects-i"
type: "papers"
created: "2026-12-12T13:21:37Z"
updated: "2026-12-12T13:45:57Z"
tags: []
related: ["Orbital angular momentum and nonparaxial effects in the optical response of two-dimensional Dirac materials", "强场超快", "强场驱动"]
source_raw: "2026-2612.04542-orbital-angular-momentum-and-nonparaxial-effects-i.md"
growth_stage: "seedling"
confidence: 0.5
digest_level: "fulltext"
---

# Orbital angular momentum and nonparaxial effects in the optical response of two-dimensional Dirac materials

## 林赛的理解

这篇工作的核心价值对我们非常直接：它把"光场形状"从定性口号变成了一套**可解析、可计算、可实验对标的定量框架**。作者用矢量角谱表示（angular-spectrum representation, ASR）绕开傍轴近似，得到二维 Dirac 材料吸收的两个**无量纲场量**：

- $Q^{(1)}$ 只决定**总吸收**（对场的横向空间结构敏感）；
- $Q^{(2)}$ 只决定**能谷选择性**（在傍轴区等于平均纵向自旋角动量每光子 $\langle S_z\rangle_{\rm photon}/2\hbar$，非傍轴紧聚焦下对圆偏振 LG 光束仍保持 $s/2$）。

这对我们有两层意义。第一层是**方法论资产**：这是一套"任意单色传播光束 + 二维 Dirac 材料"的通用解析框架，可以直接移植到我们的能谷 HHG 建模中——把强场驱动产生的 HHG 光源看成具有特定角谱分布的发射场，用 $Q^{(1)}/Q^{(2)}$ 这类量来定量刻画"光场空间结构 → 吸收/能谷选择性"的耦合，而不必再做平面波假设。第二层是**实验策略**：论文明确指出，拓扑荷 $|\ell|$ 通过把角谱推向大角度（横向波矢 $q\to k_0$）来**增强**吸收，NA/n=0.95 时石墨烯吸收可达普适值的约 **1.5 倍**；而能谷选择性系数 $\delta\alpha$ 在聚焦下**不变**。这意味着：如果我们想用 LG 光束去"选择性调控"某个谷的响应，必须走**自旋–轨道耦合**（Appendix D）或非圆偏振/混合态路线，而不是简单调 $|\ell|$。对我们的强场超快实验而言，这是一个必须记住的边界条件：$\ell$ 是**吸收强度**的旋钮，不是**能谷选择性**的旋钮（除非同时改变偏振态结构）。

## 研究问题

论文要回答的核心问题：**二维 Dirac 材料（石墨烯、hBN、TMD）在任意单色传播光束（非平面波、非弱聚焦高斯）下的光学吸收与能谷选择性响应如何依赖光场的空间结构？**

具体拆分为三个子问题：

1. 能否建立一个**不依赖傍轴近似**的解析理论框架，把光场空间结构（振幅、相位、偏振）显式纳入二维 Dirac 材料的跃迁矩阵元？
2. 在**傍轴区**，圆偏振光的自旋角动量（SAM）如何决定能谷选择性？拓扑荷 $\ell$ 所携带的轨道角动量（OAM）是否改变这一结论？
3. 在**非傍轴区**（紧聚焦），光场的角谱结构（横向波矢分布 $q$）如何改变总吸收？LG 光的拓扑荷 $|\ell|$ 能否成为一种调控吸收的工具？聚焦产生的纵向分量 $A_z$ 与能谷选择性的相互作用如何？

中心论点：光的空间结构只在**横向波矢不可忽略于 $\omega/c$**（即偏离傍轴区）时才对材料响应产生实质影响；而在所研究的这一类（圆偏振、聚焦 LG）光束下，总吸收被拓扑荷**间接**调制（通过角谱重分布），而能谷选择性系数保持不变。

## 研究背景

**光学侧**：结构化光（structured light）通过空间工程化振幅、相位、偏振，获得超越平面波/高斯光束的性质。Laguerre–Gaussian（LG）光束具有螺旋相位，在傍轴近似下每光子携带确定 OAM $\ell\hbar$；OAM 传递可用于产生光学力矩、操控微观粒子旋转；不同 OAM 模式的正交性为高维量子信息处理与模式复用（mode-division multiplexing）经典光通信提供额外自由度。

**凝聚态侧**：石墨烯隔离与二维材料涌现提供了新的光–物质调控平台。石墨烯是典型的二维 Dirac 材料，其**普适吸收** $\pi\alpha_{fs}\approx 2.3\%$（$\alpha_{fs}$ 为精细结构常数，材料仅一个原子厚）。二维材料家族扩展到 hBN、TMD、黑磷、磁性范德华材料。与石墨烯不同，单层 TMD 具有直接带隙、由于介电屏蔽减弱而呈现显著激子共振；其反演对称性破缺导致**能谷选择光学选择定则**——相反圆偏振选择性地激发动量空间中相反的谷，构成 valleytronics 基础。

**矛盾点**：传统上二维材料的光–物质相互作用描述假设单色平面波照明或实验上弱聚焦高斯光束。而利用单层 TMD 的 $C_{3h}$ 对称性并**假设严格垂直光学跃迁**的理论工作（Refs. [20, 24, 25]）对 LG 照明推导了额外选择定则，预测在特定（谷指标 $\tau$、光子手性 $s$、拓扑荷 $\ell$）组合下**吸收被抑制**。但实验挑战了这一图景：单层 TMD 在 LG 照明下的光致发光测量显示，**所有所考察的拓扑荷都有激子发射**，且激子能量随 $|\ell|$ 增大**系统性蓝移**（Ref. [26]）。

**作者提出的可能根源**：严格垂直跃迁假设有问题。增大拓扑荷会把光场的横向动量分布推向更大动量，从而**允许非垂直光学跃迁**，激发具有有限质心动量、能量更高的激子——这自然解释了蓝移，也可能解释了为何未出现理论预言的跃迁抑制。

## 研究方法

方法密度高（核心贡献即方法创新），按方法卡格式整理。

### 原理

- **矢量角谱表示（ASR）**：真空中的单色电磁场用矢量势 $\mathbf A_{\rm phys}(\boldsymbol\rho,z,t)=\Re[\mathbf A(\boldsymbol\rho,z)e^{-i\omega t}]$ 描述，取 Coulomb 规范 $\nabla\cdot\mathbf A=0$、标势为零；$\mathbf E=i\omega\mathbf A$、$\mathbf B=\nabla\times\mathbf A$，满足矢量 Helmholtz 方程 $\nabla^2\mathbf A=-(k_0^2)\mathbf A$，$k_0=\omega/c$。前向传播解由参考面 $z=z_0$ 上的横向分量完全确定（Eq. 7-8）：
  $$A_\perp(\boldsymbol\rho,z)=\int\frac{d^2q}{(2\pi)^2}\tilde A_\perp(\mathbf q,z_0)e^{ik_z(q)(z-z_0)}e^{i\mathbf q\cdot\boldsymbol\rho},\quad k_z(q)=\sqrt{k_0^2-q^2}$$
  纵向分量由 Coulomb 规范给出 $A_z=-\int\frac{\mathbf q\cdot\tilde A_\perp}{k_z}e^{ik_z(z-z_0)}e^{i\mathbf q\cdot\boldsymbol\rho}$。限制 $q<k_0=\omega/c$（排除倏逝波与 $k_z=0$ 模式）。
- **光–物质相互作用**：最小耦合代换 $-i\hbar\nabla\to-i\hbar\nabla+e\mathbf A_{\rm phys}$；因 Dirac 哈密顿量只依赖面内梯度 $\nabla_\rho$，只有 $\mathbf A_\perp$ 参与耦合，$V_\tau(\boldsymbol\rho)=\frac{e v_F}{2}\mathbf A_\perp\cdot\boldsymbol\sigma_\tau$。跃迁矩阵元直接由面内矢量势的傅里叶变换 $\tilde A_\perp(\mathbf q,z_0)$ 给出（Eq. 34），因此**天然包含非垂直跃迁**。
- **费米黄金规则**：$T(\mathbf k,\mathbf q)=\frac{2\pi}{\hbar}|\langle+,\mathbf k+\mathbf q|V_\tau|-\rangle|^2\delta(E^+_{\mathbf k+\mathbf q}-E^-_\mathbf k-\hbar\omega)$；假设费米能级位于带隙中间（价带满、导带空），吸收功率 $\langle P^\tau_{\rm abs}\rangle=g_s\hbar\omega\sum_{\mathbf k,\mathbf q}T$，$g_s=2$。
- **解析化简**：因 $v_F\ll c$，横向动量转移对电子能量与自旋态的改变可忽略（$E^\sigma_{\mathbf k+\mathbf q}\approx E^\sigma_{\mathbf k}$、$\hat\chi_{\tau,\mathbf k+\mathbf q}\approx\hat\chi_{\tau,\mathbf k}$，有效性在 Appendix B 数值检验），从而 $k$ 积分可解析完成，得到两个场量 $Q^{(1)}$、$Q^{(2)}$。
- **紧聚焦场**：用 Richards–Wolf 衍射积分描述焦区矢量场（材料位于焦平面），入瞳处 LG 光束视为傍轴（这正是非傍轴性的来源）。

### 参数表

**材料/电子模型**

| 参数 | 取值/定义 | 出处 |
|---|---|---|
| 有效哈密顿量 | $H_0^\tau(\boldsymbol\rho)=-i\hbar v_F\nabla_\rho\cdot\boldsymbol\sigma_\tau+\frac{\Delta}{2}\sigma_z$，忽略自旋–轨道耦合 | Eq. 20 |
| 谷指标 | $\tau=\pm 1$（$K$ / $K'$），$\boldsymbol\sigma_\tau=\tau\sigma_x\hat x+\sigma_y\hat y$ | Eq. 20-21 |
| 能带 | $E^\sigma_{\mathbf k}=\sigma\sqrt{\frac{\hbar^2v_F^2|\mathbf k|^2+\Delta^2}{2}}$，$\sigma=+1$（导带）/$-1$（价带） | Eq. 23 |
| 自旋简并 | $g_s=2$ | Eq. 36 |
| 精细结构常数 | $\alpha_{fs}=e^2/(4\pi\hbar\epsilon_0c)$ | Eq. 41 |
| 普适石墨烯吸收 | $\alpha_0=\pi\alpha_{fs}\approx2.3\%$（$\Delta=0$，傍轴） | Eq. 50, 85 |
| 谷选择性极限 | $\hbar\omega\to\Delta^+$：$\alpha_\tau\approx2\pi\alpha_{fs}\delta_{\tau,s}\approx4.6\%\delta_{\tau,s}$ | Eq. 59 |

**光场/几何参数**

| 参数 | 取值/定义 | 出处 |
|---|---|---|
| LG 模式 | 径向指标 $p=0$，$A_{\rm pupil}(\boldsymbol\rho')=(\hat x+is\hat y)\sqrt2 e^{i\ell\varphi'}LG_{0,\ell}(\boldsymbol\rho')$ | Eq. 60 |
| LG 强度环半径 | $r_\ell=w_0\sqrt{|\ell|/2}$ | Eq. 62 |
| 振幅归一 | $1/\sqrt{|\ell|!}$，保证固定 $A_0,w_0$ 时总功率与 $\ell$ 无关 | Eq. 61 |
| Abbe 正弦条件 | $\rho'=f\sin\theta$，波矢 $\mathbf k=k_0\hat s$ | Eq. 63-64 |
| 数值孔径 | $\mathrm{NA}=n\sin\theta_0$ | Eq. 65 |
| 入瞳半径 | $R_{\rm pupil}=f\sin\theta_0$ | Eq. 66 |
| 傍轴入瞳条件 | $w_0>10\lambda$（典型） | Sec. V.B |
| 数值算例波长 | $\lambda=0.532\,\mu m$，$f/w_0=3.5$ | Fig. 3 |
| 数值算例 NA | $\mathrm{NA}/n=0.95$（高 NA 商用物镜）与 $\mathrm{NA}/n=0.50$ | Fig. 5 |
| 强度最大/入瞳比 | $\dfrac{r_\ell}{R_{\rm pupil}}=\dfrac{\sqrt{|\ell|/2}}{(f/w_0)\sin\theta_0}$ | Eq. 79 |
| 焦面功率 | $P_{\rm focal}=|T_{\rm obj}|^2\dfrac{\omega^2\epsilon_0c}{2}\int_{\rho'\le R_{\rm pupil}}d^2\rho'|A_{\rm pupil}|^2$；闭式：$P_{\rm focal}=\dfrac{\pi w_0^2|T_{\rm obj}|^2\omega^2\epsilon_0c|A_0|^2}{4|\ell|!}\gamma\!\left(|\ell|+1,\dfrac{2f^2\sin^2\theta_0}{w_0^2}\right)$（$\gamma$ 下不完全伽马函数） | Eq. 77-78 |
| 焦区场分量 | $A_x=C_0^\ell e^{i\ell\varphi}[I_0^{(\ell)}+e^{i2s\varphi}I_{2s}^{(\ell)}]$，$A_y=isC_0^\ell e^{i\ell\varphi}[I_0^{(\ell)}-e^{i2s\varphi}I_{2s}^{(\ell)}]$，$A_z=-2isC_0^\ell e^{i(\ell+s)\varphi}I_s^{(\ell)}$，$C_0^\ell=(-i)^{\ell+1}\pi fT_{\rm obj}\sqrt2\lambda/\sqrt{|\ell|!}\,A_0$ | Eq. 69-72 |
| Bessel 积分 | $I_m^{(\ell)}=\sqrt{2f/w_0}^{|\ell|}\int_0^{\theta_0}d\theta(\sin\theta)^{|\ell|+1}/\sqrt{\cos\theta}\cdot e^{-f^2\sin^2\theta/w_0^2+ik_0z\cos\theta}\,f^{|m|}(\theta)J_{\ell+m}(k_0\rho\sin\theta)$，$f_0=1+\cos\theta$、$f_1=\sin\theta$、$f_2=1-\cos\theta$ | Eq. 73-74 |
| 横向波矢–入瞳映射 | $q=k_0\sin\theta=k_0\rho'/f$ | Eq. 75 |

**计算设置（解析结果的关键参数）**

| 量 | 表达式 | 出处 |
|---|---|---|
| 傍轴功率 | $P_{\rm paraxial}(z_0)=\dfrac{\omega^2\epsilon_0c}{2}\int d^2\rho|A_\perp(\rho,z_0)|^2$（Parseval 等价于 $\tilde A_\perp$ 形式） | Eq. 18-19 |
| 非傍轴功率（精确） | $P_{\rm total}(z_0)=\dfrac{\omega c^2\epsilon_0}{2}\int\frac{d^2q}{(2\pi)^2}k_z(q)\left[|\tilde A_\perp|^2+\dfrac{q^2}{k_z^2}|\hat q\cdot\tilde A_\perp|^2\right]$ | Eq. 16 |
| 总吸收 | $\alpha=\pi\alpha_{fs}Q^{(1)}\sqrt{1+\Delta^2/(\hbar^2\omega^2)}\,\Theta(\hbar\omega-\Delta)$ | Eq. 46 |
| 谷差 | $\delta\alpha=\pi\alpha_{fs}Q^{(2)}\dfrac{4\Delta}{\hbar\omega}\Theta(\hbar\omega-\Delta)$ | Eq. 47 |
| 场量定义 | $Q^{(1)}=\dfrac{\omega^2\epsilon_0c}{2P_{\rm total}}\int\frac{d^2q}{(2\pi)^2}|\tilde A_\perp(\mathbf q,z_0)|^2$；$Q^{(2)}=\dfrac{\omega^2\epsilon_0c}{2P_{\rm total}}\int\frac{d^2q}{(2\pi)^2}\mathrm{Im}[\tilde A_x^*\tilde A_y]$ | Eq. 42-43 |
| 傍轴判据 | $q\ll k_0=\omega/c$，$k_z\simeq k_0$，纵向分量相对横向被 $q/k_z(q)$ 抑制；$Q^{(1)}\simeq1$ | Eq. 17, 49 |
| SAM 密度 | $s_z=\dfrac{\epsilon_0}{4\omega}\mathrm{Im}\{\mathbf E^*\times\mathbf E\}\cdot\hat z+\dfrac{1}{4\mu_0\omega}\mathrm{Im}\{\mathbf B^*\times\mathbf B\}\cdot\hat z$；傍轴化为 $s_z=\omega\epsilon_0\mathrm{Im}\{A_x^*A_y\}$ | Eq. 51-52 |
| $Q^{(2)}$ 物理含义 | $Q^{(2)}=\dfrac{1}{2\hbar}\dfrac{\Phi_{s_z}}{\Phi_{\rm photon}}=\dfrac{\langle S_z\rangle_{\rm photon}}{2\hbar}$，$\Phi_{s_z}=c\int d^2\rho\,s_z$，$\Phi_{\rm photon}=P_{\rm total}/\hbar\omega$ | Eq. 53-56 |
| 非傍轴修正 | $C_\ell=\dfrac{\int_0^{\theta_0}d\theta\,W_\ell(\theta)(1-\cos\theta)^2/2}{\int_0^{\theta_0}d\theta\,W_\ell(\theta)\cos\theta}$，$W_\ell(\theta)=(\sin\theta)^{2|\ell|+1}e^{-2f^2\sin^2\theta/w_0^2}$；$Q^{(1)}=1+C_\ell$，$Q^{(2)}=s/2$ | Eq. 80-83 |
| 石墨烯结果 | $\alpha_\ell(\theta_0,f/w_0)=\pi\alpha_{fs}(1+C_\ell)\approx2.3\%\,(1+C_\ell)$ | Eq. 85 |

### 适用边界

- **傍轴区**：$Q^{(1)}\simeq1$，总吸收与场的横向结构无关；$Q^{(2)}$ 完全由平均纵向 SAM 每光子决定，圆偏振 $\langle S_z\rangle_{\rm photon}=s\hbar$ 时 $Q^{(2)}=s/2$。在傍轴、SAM 与 OAM 解耦的常规光束中，**能谷选择性与 OAM 无关**；要通过 OAM 调控选择性需借助光学系统引入 SAM–OAM 自旋–轨道耦合（Appendix D）。
- **非傍轴区（聚焦 LG 类光束）**：$Q^{(1)}=1+C_\ell$ 显式依赖 $\ell$、$\theta_0$、$f/w_0$；$C_\ell\ge0$，即非傍轴效应**增强**吸收；$C_\ell\to0$ 当 $\theta_0\to0$ 或 $f/w_0\to\infty$。$Q^{(2)}$ 仍为 $s/2$，与 $\ell$、聚焦条件无关。
- **失配条件**：需 $v_F\ll c$（横向动量转移引起的能量/自旋态改变可忽略）；需 $q<k_0$（只考虑传播分量）；需 $w_0>10\lambda$ 保证入瞳处 LG 光束傍轴（Richards–Wolf 形式主义的前提）。
- **未纳入**：激子效应（excitonic effects）被忽略；自旋–轨道耦合在哈密顿量中被忽略；材料放置于参考面 $z=z_0$（聚焦情形置于焦平面）。
- **实验限制**：当 $r_\ell>R_{\rm pupil}$ 时入射束大部分落在入瞳之外，焦面功率显著下降；虽然吸收系数数学上仍有定义，但**吸收增强可能难以被实验探测**（尤其当吸收通过光致发光或光电导间接测量时）。
- **统计/分辨率限制**：文中未涉及噪声与散粒噪声层面；其"分辨率"由 NA 与 $f/w_0$ 决定可及横向波矢范围。

### 代表作

- G. D. Fernandes, T. G. Rappoport, N. M. R. Peres, *Orbital angular momentum and nonparaxial effects in the optical response of two-dimensional Dirac materials*, arXiv:2612.04542 (2026)：给出 $Q^{(1)}/Q^{(2)}$ 双场量框架，傍轴石墨烯 $\pi\alpha_{fs}\approx2.3\%$、非傍轴最高约 $1.5$ 倍增强、$Q^{(2)}=s/2$ 保持不变。
- T. G. Rappoport 等相关工作（Refs. [20, 24, 25]）：单层 TMD $C_{3h}$ 对称性 + 严格垂直跃迁假设下 LG 光照的额外选择定则（吸收抑制）；与本文的"非垂直跃迁"机制形成对照。

## 主要发现与核心结论

1. **通用解析框架**：用矢量角谱表示描述任意前向传播单色光束，完整包含光场空间结构而不依赖傍轴近似。二维 Dirac 材料的响应由两个无量纲量完全刻画：$Q^{(1)}$（总吸收）、$Q^{(2)}$（能谷选择性）。

2. **傍轴极限复现经典结果**：对任意傍轴光束（无论横向空间结构如何），$Q^{(1)}\simeq1$，总吸收
   $$\alpha_0=\pi\alpha_{fs}\sqrt{1+\Delta^2/(\hbar^2\omega^2)}\,\Theta(\hbar\omega-\Delta)$$
   对无带隙石墨烯 $\Delta=0$ 给出**普适吸收 $\alpha_0=\pi\alpha_{fs}\approx2.3\%$**；对带隙材料在 $\hbar\omega\to\Delta^+$ 给出 $\alpha_\tau\approx2\pi\alpha_{fs}\delta_{\tau,s}\approx4.6\%\delta_{\tau,s}$，即圆偏振光近带边选择性激发 $\tau=s$ 的谷、相反谷被抑制——复现了常规能谷选择定则。

3. **傍轴区的 OAM 无能谷选择性作用**：$\delta\alpha$ 完全由平均纵向自旋角动量每光子决定（$Q^{(2)}=\langle S_z\rangle_{\rm photon}/2\hbar$）。对 SAM 与 OAM 解耦的常规傍轴光束，能谷选择性与 OAM 无关；只有通过精心设计的光学系统引入自旋–轨道耦合，才能用 OAM 调控能谷选择性（Appendix D 给出示例，指向 OAM 传感器方向）。

4. **非傍轴区的吸收增强**：当 $q$ 不再可忽略于 $\omega/c$ 时，吸收对光场空间结构敏感。总吸收变为
   $$\alpha_\ell(\theta_0,f/w_0)=\pi\alpha_{fs}\big(1+C_\ell(\theta_0,f/w_0)\big)\sqrt{1+\Delta^2/(\hbar^2\omega^2)}\,\Theta(\hbar\omega-\Delta)$$
   其中 $C_\ell\ge0$，即非傍轴效应**相对傍轴值增强**吸收。

5. **拓扑荷 $\ell$ 的作用机制**：$|\ell|$ 增大使 LG 强度环半径 $r_\ell=w_0\sqrt{|\ell|/2}$ 外移，把角谱推向更大横向波矢（$q=k_0\rho'/f$，大 $q$ 即大传播角），从而增强非傍轴性；紧聚焦（减小 $f/w_0$）进一步强化。**这是通过角谱重分布的间接调制，而非"OAM 特有的吸收机制"**。

6. **定量增强幅度**：石墨烯（$\Delta=0$）在 $\lambda=0.532\,\mu m$、$\mathrm{NA}/n=0.95$ 的商用高 NA 物镜下，吸收可达普适傍轴值的**约 1.5 倍**（约 $2.3\%\times1.5$），具体取决于 $|\ell|$ 与 $f/w_0$；在 $\mathrm{NA}/n=0.50$ 下增强明显更小（可及横向波矢范围受限）。两种情况下 $f/w_0$ 增大均回归普适傍轴吸收。

7. **能谷选择性在聚焦下不变**：对所考虑的圆偏振聚焦 LG 光束，焦平面仍给出 $Q^{(2)}=s/2$，与拓扑荷和聚焦条件无关。因此在强聚焦下，尽管电磁场被重分布且出现纵向分量 $A_z$，能谷选择性系数 $\delta\alpha$ 保持不变。

8. **对前期理论与实验矛盾的解释**：严格垂直光学跃迁的假设是理论预言"特定 $(\tau,s,\ell)$ 组合吸收抑制"与实验（所有 $\ell$ 均有激子发射、且激子能量随 $|\ell|$ 系统性蓝移）不一致的可能根源——增大 $|\ell|$ 把横向动量分布推向更大动量，允许非垂直跃迁，激发具有有限质心动量、能量更高的激子。

9. **实验可行性提示**：$\mathrm{NA}/n\simeq0.95$ 可用商用高数值孔径物镜实现；但若 $r_\ell>R_{\rm pupil}$，焦面功率大幅下降，吸收增强在以光致发光或光电导间接探测时可能难以显现。

## 潜在研究方向

1. **激子与 excitonic effect 的纳入**：本文完全忽略激子（excitonic effects）。而实验中的蓝移正是激子级问题。要真正解释 TMD 中的 $\ell$ 依赖发光，需要把激子质心动量、有限 $q$ 跃迁与 Bethe–Salpeter/含时 GW 框架结合，这是最直接的延伸。

2. **紧聚焦下的自旋–轨道耦合与 $Q^{(2)}$ 修正**：本文的 $Q^{(2)}=s/2$ 结论只在"圆偏振、傍轴入瞳、Richards–Wolf"这一类光束内成立。若在聚焦过程中引入 SAM–OAM 耦合（如涡旋波前/柱面透镜、偏振涡旋器），$Q^{(2)}$ 是否会偏离 $s/2$？这是把 OAM 真正用作能谷选择工具的必经之路，也是 OAM 传感器方向的核心问题。

3. **非傍轴极限的系统扫描**：文中只给出 $\ell=2$ 的 $C_\ell(\theta_0,f/w_0)$ 图与 $\mathrm{NA}/n=0.95/0.50$ 两条曲线。系统地扫描 $\theta_0$、$f/w_0$、$|\ell|$、$\Delta$（不同 TMD）以给出吸收增强的普适标度律，以及是否存在比 1.5 倍更高的上限，仍待完成。

4. **入瞳截断与功率归一化**：当 $r_\ell>R_{\rm pupil}$ 时焦面功率显著下降，吸收系数虽仍良定义但实验可探测性受限。需要建立"吸收增强 vs 绝对吸收功率"的优化判据，并给出定量可探测阈值。

5. **横向动量修正的适用范围**：$E_{\mathbf k+\mathbf q}\approx E_\mathbf k$ 的近似的数值检验（Appendix B）需要更系统的量化边界（例如在极大 NA 或极大 $|\ell|$ 下何时失效），以及二阶修正对 $Q^{(1)}$ 的影响。

6. **其他 Dirac 材料与各向异性体系**：本文限于等方二维 Dirac 体系（石墨烯、hBN、TMD）。hBN 的各向异性双谷 Dirac、黑磷的各向异性谷间跃迁、磁性与激子效应下的材料，均需要推广 $Q^{(1)}/

... [蒸馏输出超长截断]

<!-- linsai-wikilinks -->
## 关联概念

- [[Orbital angular momentum and nonparaxial effects in the optical response of two-dimensional Dirac materials]]
- [[强场超快]]
- [[强场驱动]]
<!-- /linsai-wikilinks -->

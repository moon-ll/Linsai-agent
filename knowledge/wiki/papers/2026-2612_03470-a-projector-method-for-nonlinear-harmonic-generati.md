---
title: "2026-2612_03470-a-projector-method-for-nonlinear-harmonic-generati"
type: "papers"
created: "2026-12-12T13:16:15Z"
updated: "2026-12-12T13:45:57Z"
tags: []
related: ["A projector method for nonlinear harmonic generation in solids", "量子几何", "量子几何张量"]
source_raw: "2026-2612.03470-a-projector-method-for-nonlinear-harmonic-generati.md"
growth_stage: "seedling"
confidence: 0.5
digest_level: "fulltext"
---

# A projector method for nonlinear harmonic generation in solids

## 林赛的理解

这篇工作的核心贡献不是提出一种新的材料或观察到新的谐波谱，而是给出一条更稳健的**固体非线性谐波极化第一性原理计算路径**：以含时占据态投影算符代替逐带、逐态的显式能级求和，从本质上降低所需密度响应阶数，并避开带间简并处容易出现的能量差除法奇异。

对我们的研究而言，这套方法最直接的可用之处有三点：

1. **可直接用于固体 HHG 的极化与电流计算。**  
   SHG 只需一阶密度响应，THG 只需到二阶密度响应；而此前依赖完整三阶密度矩阵或高阶带间相干的方法，在高阶谐波、长程时间传播以及 Brillouin-zone 积分中往往成本更高、对采样更敏感。

2. **适合构建强场 HHG 的“谐波—Berry 几何”接口。**  
   论文以占据态 Berry phase 表示极化，把极化、投影算符和量子几何量放进同一个长度规范框架。对阿秒或强场 HHG 而言，可以进一步考察谐波极化与 Berry curvature、shift current、极化累积量、量子几何张量之间的关系，而不必把所有物理量都化约为逐带相干项。

3. **适合推广到具有不同对称性或序态的二维材料。**  
   方法直接处理绝缘体、整数占据和同一占据子空间中的能级简并，因此对莫尔异质结、反向堆垛层状材料以及磁有序材料具有潜在接口。当前模型忽略自旋–轨道耦合，且以固定单电子 Hamiltonian 和单自旋分量为基础，因此用于交变磁或强磁耦合体系时仍需补充自旋分辨的占据投影、自旋–轨道耦合和必要的交换关联处理。

从实验角度看，该方法尤其适合为 HHG 实验建立可检验的预测量：不仅预测谐波强度，还应输出复数极化张量、不同偏振分量的相对相位以及纵向电流。论文在硅中已经显示，即使不同理论实现得到几乎相同的谱线，Brillouin-zone 网格偏移仍能造成显著的复数差异；因此该方法的价值不能只用谱峰位置判断，必须同时检查相位和网格收敛性。

---

## 研究问题

论文要回答的核心计算问题是：

> 对具有整数占据、能隙打开且由单粒子 Hamiltonian 描述的晶体，在计算第 \(n\) 阶非线性谐波极化时，最低需要求到多高的密度矩阵响应阶数，才能同时避免对同一占据子空间内小能量差或零能量差的反演？

作者采用长度为规范的长度规范动力学，并以含时占据态投影算符 \(P(t)\) 描述电子态。核心结论是：

- 对 \(n\ge 2\)，第 \(n\) 阶谐波极化可以由截至 \(n-1\) 阶的密度响应构造；
- SHG 只需一阶密度响应；
- THG 只需到二阶密度响应；
- 因为占据投影满足
  \[
  P^2=P,
  \]
  同一占据子空间内的响应块可由幂等性直接确定，不必除以两个占据带之间或两个未占据带之间的能量差；
- 需要使用受限 resolvent 的部分只保留占据—未占据交叉块，因而有限频率下仍保留真实带间共振。

长度规范下的基本递推为

\[
(\mathcal L-nz)\rho_n=iD_b\rho_{n-1},\qquad \rho_0=P,
\]

其中 \(\mathcal L M=[H,M]\)、\(z=\omega+i\eta\)、\(D_b=\partial_{k_b}-i[A_b,\cdot]\)。对任意谐波阶数，论文给出

\[
K_n=
-i\left\langle
\operatorname{Tr}\left\{
D_b[P,Y_a(-nz)]\rho_{n-1}
\right\}
\right\rangle_{\mathrm{BZ}}
+i\sum_{\substack{r+s+t=n\\r,t\ge0,\;1\le s<n}}
s\left\langle
\operatorname{Tr}\left\{
\rho_r[\rho_s,D_a\rho_t]
\right\}
\right\rangle_{\mathrm{BZ}}.
\]

该式的重要性在于：第 \(n\) 阶极化不再显式依赖 \(\rho_n\)，而是通过投影算符的幂等性把问题降为至 \(n-1\) 阶响应。

---

## 研究背景

非线性谐波产生不仅扩展激光波长范围，也是探测晶体对称性和内部序态的重要手段。电偶极 SHG 要求破坏反演对称性，因此可用于研究半导体和氧化物界面，以及扭转范德华界面的对称性；磁有序还会改变二阶极化，使 SHG 能够成像反铁磁畴并区分层状磁体中的自旋构型。THG 允许出现在具有反演对称性的晶体中，因而在非线性显微成像和超短脉冲表征中具有独特价值。

在理论层面，早期半导体 SHG 计算主要使用经验赝势，将 \(\mathrm{GaAs}\)、\(\mathrm{InAs}\)、\(\mathrm{InSb}\) 的二次色散与带间跃迁联系起来；随后独立粒子方法把色散写成 Bloch 带求和，使 SHG 的第一性原理谱计算成为可能。但是，这类方法存在两个核心困难。

### 1. 低频发散与带间简并

在绝缘体中，个别 Bloch 带求和项仍可能出现表观低频发散。已有工作利用时间反演对称性或构造正则表达式消除这些问题，并使表达式能够扩展到磁性绝缘体。

在带简并处，单独带本征矢会随简并子空间内基底选择而改变。已有 Wannier 插值工作通过选择合适简并基底，并保留简并态之间的 Berry connection，使 SHG 结果对基底选择保持不变。

对于 THG，已有长度规范表达式将带间项和带内项组合，以消除虚假低频极点。但在体硅 THG 中，低于 \(0.5\ \mathrm{eV}\) 时曾发现 Brillouin-zone 采样收敛性很差，其来源之一是带内贡献中的小带分裂。换言之，常规带求和表达式中的有限小分母会把数值采样误差放大。

在更高阶谐波方面，已有工作分别使用协变导数、速度规范、图展开或 Berry phase 方法。任意阶长度规范密度矩阵递推需要处理动量协变导数，而有限带截断可能破坏长度规范与速度规范之间的等价性。

### 2. 从“逐带分辨”到“占据子空间整体描述”

另一条路线是不再逐个分辨所有带，而是整体描述占据态。占据态 Berry phase 决定体极化变化，也可以在外场下通过实时传播追踪。由此可以获得体硅两个独立 THG 分量的幅度和相对相位。

相关工作还包括：

- 有限场 Floquet 计算；
- 基于时变密度泛函作用量的 \(2n+1\) 定理，从一阶轨道得到二次色散；
- Berry-phase 扰动理论；
- 利用密度矩阵幂等性或谱投影处理静态高阶响应；
- 用谱投影描述 shift current 和极化累积量；
- 量子动理学识别 SHG 和 THG 中的几何贡献。

这些工作共同提出一个尚未充分解决的问题：对于具有整数占据的能隙打开晶体，如何在给定谐波阶数时只需求到必要的最低密度响应阶数，并彻底避开同一占据子空间内的能量差反演？

---

## 研究方法

### 方法卡一：含时占据投影与长度规范谐波极化

#### 原理

该方法以投影算符

\[
P=\sum_{v\in\mathrm{occ}}|u_{vk}\rangle\langle u_{vk}|,
\qquad Q=1-P
\]

整体表示平衡占据子空间。谐波响应由 \(P(t)\) 的含时演化决定，而体极化由占据态 Berry phase 给出：

\[
\frac{dp_a}{dh}
=i\left\langle
\operatorname{Tr}\left(\rho[\partial_h\rho,D_a\rho]\right)
\right\rangle_{\mathrm{BZ}}.
\]

幂等关系 \(P^2=P\) 在每个响应阶数给出同占据块：

\[
P\rho_mP=-PC_mP,\qquad
Q\rho_mQ=QC_mQ,
\]

其中

\[
C_m=\sum_{j=1}^{m-1}\rho_j\rho_{m-j},\qquad C_1=0.
\]

因此：

- 占据—占据和未占据—未占据块不需要显式反演带内能量差；
- 只有占据—未占据交叉块通过受限 resolvent
  \[
  R(w)=(L-w)^{-1}O
  \]
  处理；
- resolvent 中只出现带间能量差，并保留有限频率下的三光子等谐振共振；
- 第 \(n\) 阶谐波只依赖截至 \(n-1\) 阶的密度响应。

对于 SHG，论文得到

\[
S^{(2)}_{abb}
=-i\left\langle
\operatorname{Tr}\left(
-[P,Y_a(-2z)]D_bY
+\frac12[P,Y]D_aY
\right)
\right\rangle_{\mathrm{BZ}},
\qquad q=-1.
\]

对于 THG，

\[
S^{(3)}_{abbb}
=-i\left\langle\operatorname{Tr}(B_{ab}X)\right\rangle_{\mathrm{BZ}},
\qquad q^4=1,
\]

其中

\[
X=\rho_2,\qquad
B_{ab}=D_b[P,Y_a(-3z)]+[P,D_aY].
\]

#### 参数表：理论对象与数值约定

| 参数/配置 | 原文数值或定义 | 出处 |
|---|---:|---|
| 最低响应阶数 | 第 \(n\) 阶谐波只需截至 \(n-1\) 阶密度响应，\(n\ge2\) | Eq. (8) 与 Sec. II C |
| SHG 所需密度响应 | 一阶 | Sec. II D，Eq. (9) |
| THG 所需密度响应 | 二阶 | Sec. II D，Eq. (10) |
| 驱动场 | 单色、空间均匀电场 | Sec. II A |
| 复频率 | \(z=\omega+i\eta\) | Sec. II A |
| 绝热开启率 | \(\eta>0\) | Sec. II A |
| 谐波能量展宽 | 第 \(n\) 阶为 \(n\hbar\eta\) | Sec. III B c 与 Fig. 4 说明 |
| 电子电荷 | \(q=-1\) | Eq. (1) |
| 占据投影 | \(P^2=P\) | Sec. II B |
| 哈密顿量能量平移 | \(\hat H=\hat H_0+s\hat Q\) | Sec. II E |
| 混合方向 Hessian | \((D_iD_j\hat H_0+D_jD_i\hat H_0)/2\) | Sec. II E |
| 体材料 Brillouin-zone 归一化 | 除以原胞体积 | Eq. (16) 说明 |
| 单层材料归一化 | 除以原胞面积 | Eq. (16) 说明 |
| 自旋简并因子 | 三种材料均为 2 | Sec. III C |
| 余弦场正频振幅 | \(E_b=E_0/2\) | Sec. III C |
| 峰值场约定下的 THG 振幅 | \(2P_{a,3}\) | Sec. III C |
| Cartesian THG 谱的峰值场换算 | \(2\times(1/2)^3=1/4\) 倍 Eq. (16) 定义的色散 | Sec. III C |
| GaAs 体 SHG 单位 | pm/V | Sec. III C |
| Cartesian 体 THG 谱单位 | \(10^{-10}\ \mathrm{esu}\) | Sec. III C |

### 方法卡二：单层 hBN 有限带模型

#### 原理

作者直接复用 Taghizadeh 等人的经验赝势 Hamiltonian，在有限平面波基底中求占据投影的一阶、二阶响应和极化。用 projector 结果与同一 Hamiltonian 的已发表长度规范带求和谱比较，检验投影公式是否保持 SHG、THG 幅度。

#### 参数表

| 参数/配置 | 原文数值 | 出处 |
|---|---:|---|
| 平面波基底 | 43 个平面波 | Sec. III A |
| 保留光学响应能带 | 最低 2 条带 | Sec. III A |
| 每自旋占据带数 | 1 | Sec. III A |
| 基底展宽 | \(\hbar\eta=30\ \mathrm{meV}\) per input | Sec. III A、Fig. 1 |
| 直接跃迁能量 | \(K\) 点 \(7.78\ \mathrm{eV}\)，\(M\) 点 \(9.04\ \mathrm{eV}\) | Sec. IV A |
| 精细计算网格 | \(768\times768\times1\) | Fig. 1 与 Sec. IV A |
| 粗网格 | \(384\times384\times1\) | Sec. IV A |
| 网格细化前后谱变化 | SHG \(0.045\%\)，THG \(0.50\%\)，relative \(L^2\) norm | Sec. IV A |
| B–N 键长 | \(a_0=1.45\ \text{Å}\) | Eq. (17) 说明 |
| 面内晶格常数 | \(a=\sqrt3a_0\simeq2.51\ \text{Å}\) | Eq. (17) 说明 |
| \(\gamma_0\) | \(2.33\ \mathrm{eV}\) | Eq. (17) 说明 |
| SHG 电导尺度 | \(\sigma_2=e^3a/(8\gamma_0\hbar)\simeq3.28\times10^{-15}\ \mathrm{S\,m/V}\) | Eq. (17) |
| THG 电导尺度 | \(\sigma_3=e^4a^2/(16\gamma_0^2\hbar)\simeq1.77\times10^{-25}\ \mathrm{S\,m^2/V^2}\) | Eq. (17) |

hBN 对比中，Taghizadeh 等人使用 \(E(\omega)=2E_b\)。为与其约定一致，论文将 SHG、THG 片电导分别取为电流中 \(E_b^2\)、\(E_b^3\) 系数除以 4、8 后的量。

### 方法卡三：Wannier 化的 GaAs 与 Si 第一性原理计算

#### 原理

两种材料均先用 Quantum ESPRESSO 自洽计算电子结构，再通过 disentanglement 和最小化 Wannier 函数二次扩展构造平滑 Bloch 子空间与 Wannier Hamiltonian。投影方法、带求和和完整密度矩阵电流法使用相同的 Hamiltonian、位置矩阵、光学矩阵元、复频率和展宽，从而隔离数值实现差异。

#### 参数表：GaAs

| 参数/配置 | 原文数值/设置 | 出处 |
|---|---:|---|
| 晶格常数 | \(a=5.652\ \text{Å}\) | Sec. III B a |
| 交换关联泛函 | PBE | Sec. III B a |
| 赝势 | scalar-relativistic norm-conserving PseudoDojo | Sec. III B a |
| 波函数截断 | \(82\ \mathrm{Ry}\) | Sec. III B a |
| 电荷密度截断 | \(328\ \mathrm{Ry}\) | Sec. III B a |
| 自洽 k 网格 | \(\Gamma\)-centered \(8\times8\times8\) | Sec. III B a |
| Wannier 插值 k 网格 | \(6\times6\times6\)，34 bands | Sec. III B a |
| 排除半芯带 | 最低 10 条 | Sec. III B a |
| Wannier 轨道数 | 18 | Sec. III B a |
| 轨道初始化 | Ga、As 上的 \(s,p,d\) trial orbitals | Sec. III B a |
| 每自旋占据带数 | 4 | Sec. III B a |
| 冻结窗上边界 | 价带顶以上 \(7.18\ \mathrm{eV}\) | Sec. III B a |
| scissors shift | \(0.896\ \mathrm{eV}\) | Sec. III B a |
| \(\Gamma\) 直接带隙变化 | \(0.524\ \mathrm{eV}\rightarrow1.42\ \mathrm{eV}\) | Sec. III B a |
| 展宽 | \(\hbar\eta=50\ \mathrm{meV}\) | Sec. III B |
| SHG 网格 | \(48\times48\times48\)、\(60\times60\times60\) | Sec. IV C、Fig. 3 |
| THG 对比网格 | half-shifted \(48\times48\times48\)、half-shifted \(96\times96\times96\) | Sec. IV C |
| 完整三阶电流对比网格 | \(\Gamma\)-centered \(60\times60\times60\) | Sec. IV C |

#### 参数表：Si

| 参数/配置 | 原文数值/设置 | 出处 |
|---|---:|---|
| 晶格常数 | \(a=5.43\ \text{Å}\) | Sec. III B b |
| 交换关联泛函 | LDA | Sec. III B b |
| 赝势 | norm-conserving pseudopotential | Sec. III B b |
| 自洽 k 网格 | \(8\times8\times8\)，沿每个倒格矢方向偏移半个网格间距 | Sec. III B b |
| Wannier 插值 k 网格 | \(\Gamma\)-centered \(20\times20\times20\)，15 bands | Sec. III B b |
| Wannier 轨道数 | 14 | Sec. III B b |
| 冻结窗上边界 | 价带顶以上 \(4.00\ \mathrm{eV}\) | Sec. III B b |
| scissors shift | \(0.69\ \mathrm{eV}\) | Sec. III B b |
| 初始权重 | complementary-error-function，中心 \(22.0\ \mathrm{eV}\)，宽度 \(2.5\ \mathrm{eV}\) | Sec. III B b |
| 主谱网格 | half-shifted \(96\times96\times96\) | Fig. 4 |
| 频率采样间距 | \(25\ \mathrm{meV}\)，零实部附近另加频率 | Sec. IV D |
| band-sum 能量截断 | \(1\ \mathrm{meV}\) | Sec. IV D、Fig. 4 |
| 完整响应对比网格 | \(\Gamma\)-centered \(80\times80\times80\)、\(80\times80\times80\)、\(128\times128\times128\)、\(192\times192\times192\)，含 centered 与 half-shifted 组合 | Sec. III B b、Table I |
| 展宽 | \(\hbar\eta=50\ \mathrm{meV}\) | Sec. III B、Sec. IV D |

### 方法卡四：参照计算与一致性检验

#### 原理

作者设置三类参照：

1. **已发表带求和谱**：验证 projector 在相同有限带 Hamiltonian 上能否复现实验相关理论谱。
2. **Aversa–Sipe THG 带求和**：将 interband polarization 与 intraband current 组合，检验投影表达式的谱等价性。
3. **完整 \(n\) 阶密度矩阵电流**：直接计算 \(\rho_2\)、\(\rho_3\)，以速度 trace 获得纵向电流，检验降阶表达式的数值等价性。

THG 带求和采用

\[
\chi^{(3)}_{abcd}(-3z;z,z,z)
=
S_{bcd}
\left[
\chi^{\chi}_{abcd}
+\sigma^{\mathrm{intra}}_{abcd}(-3iz\epsilon_0)
\right],
\]

其中 \(S_{bcd}\) 对固定输出指标 \(a\) 的全部 6 种输入指标排列求平均。

完整电流法使用

\[
J^{\mathrm{full}}_{b,n}
=
\frac{g_s(qE_b)^n}{V_{\mathrm{cell}}}
\sum_k w_k
\operatorname{Tr}\left[
(qD_b\hat H)\rho_n
\right],
\]

\[
P^{\mathrm{full}}_{b,n}
=
\frac{J^{\mathrm{full}}_{b,n}}{-inz}.
\]

#### 适用边界

- 主推导适用于**能隙打开、独立电子、单粒子 Hamiltonian、整数占据**的绝缘体；
- 长度规范计算假定空间均匀电场；
- 复频率中的 \(\eta\) 来自绝热开启，因此方法并非直接包含耗散或实验弛豫；
- projector 公式使用固定单电子 Hamiltonian，不包含 self-consistent local field；
- 现有显式推导与验证集中在 SHG、THG；虽然给出一般 \(n\) 阶形式，但更高阶的数值成本、稳定性未系统展示；
- Brillouin-zone 积分仍必须充分收敛，因为有限网格下总动量导数的残差不会自动为零；
- 与材料数据库或已发表实验谱的比较同时包含赝势、泛函、scissors shift、网格和展宽差异，不能全部归因于响应方法。

#### 代表作

- Ventura 等人，任意阶长度规范协变密度矩阵递推，本文递推框架的直接基础；
- Aversa 与 Sipe，带间极化与带内电流组合的 THG 长度规范表达式；
- Mitscherling、Avdoshkin 与 Moore，谱投影和量子几何响应框架；
- Dal Corso、Mauri 与 Rubio，基于时变密度泛函作用量的 SHG \(2n+1\) 定理。

---

## 主要发现与核心结论

### 1. 方法学结论：谐波极化可以降阶计算

论文证明，对 \(n\ge2\)，第 \(n\) 阶谐波极化只需截至 \(n-1\) 阶的密度响应：

- SHG 只需 \(\rho_1\)；
- THG 只需 \(\rho_1,\rho_2\)；
- 更一般地，第 \(n\) 阶只需 \(\rho_{n-1}\)。

这意味着 THG 不再必须显式构造完整三阶密度矩阵。其直接原因是占据投影的幂等性使同占据块可以由代数关系确定，而无需反演带内能量差。

### 2. 简并与近简并处理结论

当两个占据带或两个未占据带接近或交叉时，普通逐带公式可能出现小能量差除法奇异。投影方法将这类块从 resolvent 中移除，因此在

\[
\eta\to0^+
\]

时仍可有限地处理。

需要强调的是，该方法并没有消除真实带间共振：占据—未占据交叉块中的能量差仍然保留，这也是 THG 表达式中 \(Y_a(-3z)\) 保留三光子共振的原因。

### 3. 单层 hBN：与已发表 SHG、THG 谱高度一致

在 \(768\times768\times1\) k 点网格上，projector 结果相对已发表谱幅度的 RMS 偏差为：

- SHG：**1.38%**；
- THG：**2.34%**。

偏差分别以各阶参考谱峰值为归一化。网格从 \(384\times384\times1\) 加密到 \(768\times768\times1\) 后，谱幅度变化为：

- SHG：**0.045%**；
- THG：**0.50%**；
- 指标：relative \(L^2\) norm。

在共同的 \(48\times48\times1\) 网格上，band sum 与 projector THG 电导的逐点相对差不超过

\[
2\times10^{-11}.
\]

这表明在有限带模型中，投影形式与原长度规范带求和在数值上高度等价。

### 4. Wannier 插值精度

冻结窗内，直接 Kohn–Sham 特征值与 Wannier 插值值的 RMS 差为：

- GaAs：**13.3 meV**；
- Si：**6.57 meV**。

冻结窗外，插值带可以显著偏离直接计算结果，GaAs 尤其明显。Si 沿测试路径得到的间接带隙为：

- 直接 LDA：**0.527 eV**；
- Wannier 插值：**0.524 eV**。

因此，Wannier Hamiltonian 的可信区间必须与目标谐波能量和光学矩阵元覆盖范围一起判断。

### 5. GaAs SHG

在基频光子的能量 \(0.40\ \mathrm{eV}\) 下，该能量低于剪刀修正直接带隙的一半，即

\[
0.40\ \mathrm{eV}<0.71\ \mathrm{eV}.
\]

projector 计算得到：

- \(48\times48\times48\) 网格：\(\lvert\chi^{(2)}_{xyz}\rvert=196.8\ \mathrm{pm/V}\)；
- \(60\times60\times60\) 网格：\(\lvert\chi^{(2)}_{xyz}\rvert=196.5\ \mathrm{pm/V}\)。

由 Wang 等人已发表谱插值得到约

\[
213\ \mathrm{pm/V}.
\]

首个明显峰值方面：

- 本工作精细网格：约 \(580\ \mathrm{pm/V}\)，位于 \(1.60\ \mathrm{eV}\)；
- 已发表曲线：约 \(670\ \mathrm{pm/V}\)，位于 \(1.5\text{–}1.6\ \mathrm{eV}\)。

由于 Wang 等人使用不同赝势及 \(250\times250\times250\) 光学 k 点网格，这一外部比较不能完全隔离投影方法本身的影响。

在复输入能量

\[
0.40+0.05i\ \mathrm{eV}
\]

和 \(60\times60\times60\) 网格上，完整二阶密度矩阵电流法与 projector SHG 色散的复数范数差为

\[
0.010\%.
\]

### 6. GaAs THG：projector 与 band sum 高度一致，但与完整电流法存在明显差异

在半偏移 \(48\times48\times48\) 网格、21 个能量点上：

- \(\chi^{(3)}_{xxxx}\)：band sum 与 projector 的相对复数差 **0.00044%**；
- 输入对称化的 \(\chi^{(3)}_{xxyy}\)：**0.031%**。

在半偏移 \(96\times96\times96\) 网格、5 个能量点上：

- \(\chi^{(3)}_{xxxx}\)：**0.075%**；
- \(\chi^{(3)}_{xxyy}\)**0.114%**。

同一组能量上，将 projector 从 \(48\times48\times48\) 加密到 \(96\times96\times96\) 后，两分量分别变化：

- \(\chi^{(3)}_{xxxx}\)：**11.0%**；
- \(\chi^{(3)}_{xxyy}\)：**2.0%**。

这说明 GaAs THG 对 Brillouin-zone 采样非常敏感，即使两种方法在相同网格上几乎一致，也不能据此判断绝

... [蒸馏输出超长截断]

<!-- linsai-wikilinks -->
## 关联概念

- [[A projector method for nonlinear harmonic generation in solids]]
- [[量子几何]]
- [[量子几何张量]]
<!-- /linsai-wikilinks -->

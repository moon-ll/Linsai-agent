---
title: "2025-2512_01200-role-of-quantum-geometry-in-the-competition-between-higgs-mo"
type: "papers"
created: "2026-08-30T08:26:39Z"
updated: "2026-09-16T10:54:50Z"
tags: []
related: ["2512.01200"]
source_raw: "2025-2512.01200-role-of-quantum-geometry-in-the-competition-between-higgs-mo.md"
growth_stage: "seedling"
confidence: 0.5
digest_level: "fulltext"
---

# 量子几何调控超导体三倍频产生中 Higgs 模式与准粒子激发竞争（arXiv:2512.01200 深度笔记）

## 林赛的理解

这篇工作对强场超快光学 PI 视角的核心价值在于：**它把超导体非线性光学中长期悬而未决的"Higgs vs 准粒子"竞争问题，归结为 Bloch 态内禀的量子度量（quantum metric）**，从而提供了一个不依赖材料细节（杂质、声子推迟）的、普适的几何放大机制。

对我们组的直接意义有三点：
1. **方法学接口**：他们推导的"光学核 $K_{ijkl}(\omega)=K^{qp}_{ijkl}+K^{Higgs}_{ijkl}$"形式与 HHG/阿秒电离中常见的"单粒子通道 vs 多体/集体模式通道"分解在数学结构上同构，可以移植到我们用 THz/中红外驱动的强场非线性谱中。
2. **材料选择**：论文预言量子度量大的体系（莫尔平带、扭转多层石墨烯、kagome、twisted cuprate）应当展现"几何增强的 Higgs 三倍频"，这为我们设计实验平台（莫尔超晶格、扭转超导）提供了具体判据。
3. **可观测量**：Higgs 关联长度 $\xi_H$ 与关联刚度 $A_{ij}$ 都被量子度量增强，这意味着我们在泵浦-探测实验中看到的振幅模式恢复时间、振幅-相位动力学，将直接成为量子度量的探针。

换句话说，这篇论文让我们意识到：**过去我们常常归咎于杂质、推迟相互作用的多体非线性"反常"，可能根本就是布洛赫波函数几何结构的体现**。

---

## 研究问题

论文要回答的核心问题是：

> **在 clean limit（无杂质散射极限）下，BCS 标准理论预言超导体三倍频产生（THG）由准粒子（pair-breaking）激发主导；但 NbN 等单晶实验中却发现 Higgs（振幅）模式主导 THG 共振——是哪一个普适的、与材料细节无关的物理机制，决定了 Higgs 模式与准粒子在 THG 中的胜负？**

具体地：
- 目标：识别并证明**量子几何（特别是 quantum metric $g_{ij}(\mathbf{k})$）** 是这一竞争的关键调控参数；
- 中心论点：量子度量可以**非对称地**放大 Higgs 通道相对于准粒子通道的非线性光-物质耦合，从而在 clean、散射弱的体系中让 Higgs 模式在 THG 中反超准粒子。

---

## 研究背景

学术脉络分三条线：

1. **集体模式与 Higgs 物理**：Anderson (1958, 1963)、Schmid (1968) 与 Pekker-Varma、C. M. Varma 等人奠定振幅（Higgs）/相位（Nambu-Goldstone）模式的基础；Anderson-Higgs 机制把相位模式推到等离子体频率，Higgs 模式留在 $\sim 2\Delta$ 的能隙处。综述见 Pekker & Varma, Annu. Rev. Condens. Matter Phys. **6**, 269 (2015)；Shimano & Tsuji, Annu. Rev. Condens. Matter Phys. **11**, 103 (2020)。

2. **THG 作为 Higgs 探针的实验与理论张力**：
   - 实验：Matsunaga et al., Science **345**, 1145 (2014)；Phys. Rev. B **96**, 020505 (2017) — NbN 中偏振依赖 THG 显示 Higgs 主导；Chu et al., Nat. Commun. **11**, 1793 (2020) — 铜氧化合物；Kovalev et al., PRB **104**, L140505 (2021) — MgB₂；Wang et al., PRB **105**, L100508 (2022) — NbN 高阶非线性；Kim et al., Sci. Adv. **10**, eadi7598 (2024) — 瞬态 THG。
   - 标准 BCS 理论（Cea-Castellani-Benfatto, PRB **93**, 180507 (2016)）在 clean 单带极限预言准粒子主导 THG —— 即"puzzle"。
   - 已有解释机制：杂质辅助（Jujo 2018; Murotani-Shimano 2019; Silaev 2019; Seibold et al. 2021; Derendorf et al. 2024）、多带声子推迟耦合（Tsuji-Murakami-Aoki, PRB **94**, 224519 (2016)）、多带-声子+杂质（Tsuji-Nomura, PRR **2**, 043029 (2020)）。但这些都依赖材料具体参数。

3. **量子几何的兴起**：量子度量在 Peotta-Törmä, Nat. Commun. **6**, 8944 (2015) 的 flat-band 超流、超流刚度（PRB **95**, 024515 (2017); Nat. Rev. Phys. **4**, 528 (2022)）、非线性光学（Cook et al. 2017; De Juan et al. 2017; Ahn et al. Nat. Phys. **18**, 290 (2022); Bhalla et al. PRL **129**, 227401 (2022)）、磁学（Oh-Rhim-Yang, PRB **110**, 155412 (2024); Kitamura-Daido-Yanase, PRL **132**, 036001 (2024)）中的应用陆续建立。最近 Xiao-Hao, PRB **111**, 134502 (2025) 在 **flat-band** 超导体中发现几何效应对 Higgs 的强烈影响——但**色散带（dispersive band）的几何效应在 THG 中仍属空白**。

研究动机正是要填补 **"色散带超导体中量子几何对 Higgs 模式非线性响应的普适作用"** 这一空白，并提供"几何工程"这一独立于杂质的判据。

---

## 研究方法

**形式化框架（单带投影的多带超导）**：
- 多带 Hamiltonian $H_0+H_{\text{int}}$，$\hbar=e=c=1$；
- 通过 Hubbard-Stratonovich 在配对通道解耦，引入序参量场 $\Delta_{\alpha\beta}(\tau)$；
- 在均匀矢势 $\mathbf{A}(\tau)$ 下做最小耦合 $\mathbf{k}\to\mathbf{k}-\mathbf{A}$，假设 **local pairing**，则只有动能项被规范场修改；
- 通过对角化得到能带 $|u_{l\sigma}(\mathbf{k})\rangle$ 与色散 $\epsilon_{l\sigma}(\mathbf{k})$；
- 三条假设：(i) 正常态有时间反演与反演对称性、(ii) 单带（记为 $m$，下省略）主导 Fermi 面、(iii) 均匀同轨道配对 $\Delta_{\alpha\beta}=\Delta\delta_{\alpha\beta}$（这一条件对几何贡献的显现至关重要，源自 Peotta-Törmä 与 Törmä-Peotta-Bernevig）；
- 等效低能作用量：

$$S=\int_0^\beta d\tau\left\{\frac{N_b|\Delta|^2}{U}+\sum_{\mathbf{k},\sigma}c_\sigma^\dagger(\mathbf{k})\left[\partial_\tau+\epsilon_\sigma(\mathbf{k}-\mathbf{A})-\mu\right]c_\sigma(\mathbf{k})-\sum_\mathbf{k}\left[\Delta f(\mathbf{k},\mathbf{A})c_\uparrow^\dagger(\mathbf{k})c_\downarrow^\dagger(-\mathbf{k})+\text{h.c.}\right]\right\}$$

其中**配对重叠** $f(\mathbf{k},\mathbf{A})=\langle u_{\mathbf{k}+\mathbf{A}}|u_{\mathbf{k}-\mathbf{A}}\rangle=\sum_\alpha u_\alpha^*(\mathbf{k}+\mathbf{A})u_\alpha(\mathbf{k}-\mathbf{A})$。

- 在长波极限下展开 $f(\mathbf{k},\mathbf{A})$，并利用时间反演与反演对称性导致 Berry 曲率为零，得到

$$|f(\mathbf{k},\mathbf{A})|\approx 1-2g_{ij}(\mathbf{k})A_iA_j+\mathcal{O}(A^4)$$

其中**量子度量** $g_{ij}(\mathbf{k})=\text{Re}\langle\partial_i u_\mathbf{k}|(1-P_\mathbf{k})|\partial_j u_\mathbf{k}\rangle$，$P_\mathbf{k}=|u_\mathbf{k}\rangle\langle u_\mathbf{k}|$。

- 引入 Nambu 旋量 $\psi_\mathbf{k}=(c_\uparrow(\mathbf{k}),\,c_\downarrow^\dagger(-\mathbf{k}))^T$，逆格林函数展开到 $\mathcal{O}(A^2)$，得到包含 $\rho(\tau)$（Higgs 振幅涨落）与 $\mathbf{A}$ 的自能 $\Sigma(\mathbf{k},\tau)$；扩展的费米子行列式对场展开到四次，并积出费米子与 Higgs 场，得到**有效电磁作用**

$$S[\mathbf{A}]=\sum_{ijkl}\int d\omega\, A_{ij}^2(-\omega)K_{ijkl}(\omega)A_{kl}^2(\omega)$$

- **核心结果：THG 光学核分解**：

$$K_{ijkl}(\omega)=\underbrace{K^{qp}_{ijkl}(\omega)}_{\text{quasiparticle}}+\underbrace{K^{Higgs}_{ijkl}(\omega)}_{\text{Higgs mode}}$$

其中每个又分为常规 band 贡献与新的 geom 贡献：

$$K^{qp}_{ijkl}=\sum_\mathbf{k}\frac{1}{4}\partial_{ij}^2\xi_\mathbf{k}\partial_{kl}^2\xi_\mathbf{k}\chi_{33}(k,\omega)\quad(\text{band})\;+\;2\Delta_0\partial_{ij}^2\xi_\mathbf{k}\,g_{kl}(\mathbf{k})\chi_{13}(k,\omega)+4\Delta_0^2 g_{ij}(\mathbf{k})g_{kl}(\mathbf{k})\chi_{11}(k,\omega)\quad(\text{geom})$$

$$K^{Higgs}_{ijkl}(\omega)=-V_{ij}(\omega)G_H^0(\omega)V_{kl}(\omega),\quad V_{ij}(\omega)=\underbrace{\frac{1}{2}\sum_\mathbf{k}\partial_{ij}^2\xi_\mathbf{k}\chi_{13}(k,\omega)}_{V^{band}_{ij}}+\underbrace{2\Delta_0\sum_\mathbf{k}g_{ij}(\mathbf{k})\chi_{11}(k,\omega)}_{V^{geom}_{ij}}$$

- 泡图函数 $\chi_{\alpha\beta}(k,i\omega_m)=\frac{1}{\beta}\sum_{i\omega_n}\text{Tr}[G_0(k,i\omega_n)\tau_\alpha G_0(k,i\omega_n+i\omega_m)\tau_\beta]$。
- 对单色驱动 $A_i(t)=a_i e^{-i\Omega t}+a_i^* e^{i\Omega t}$ 做泛函微分，得到谐波电流 $j_m(3\Omega)=-4\sum_{jkl}[K^{qp}_{mjkl}(2\Omega)+K^{Higgs}_{mjkl}(2\Omega)]a_j a_k a_l$。

**可调二次能带接触（QBT）模型**：
- 设计两带模型使能带色散固定在 $E_+(\mathbf{k})=-2t(\cos k_x+\cos k_y)$ 与 $E_-(\mathbf{k})=-2t_b(\cos k_x+\cos k_y)+4(t_b-t)$；
- Bloch 态几何结构通过参数 $d_{\max}\in[0,1]$ 连续可调，$d_{\max}$ 物理上等于 Brillouin 区中**同一能带内 Bloch 态的最大量子距离**，并直接控制 $g_{ij}(\mathbf{k})\propto d_{\max}^2$；
- $d_{\max}=0$ 为几何平凡，$d_{\max}=1$ 为几何最大；
- 这一构造使**色散与量子几何可独立调节**，从而系统隔离几何效应；
- 取 Fermi 能足够远离 $\Gamma$ 点（$\Delta_0,\hbar\Omega,k_BT\ll\min_{\mathbf{k}\in\text{FS}}|E_+-E_-|$），可忽略带间配对与虚带间跃迁，单带有效理论自洽。

**定量计算参数**：$t=10$，$t_b=-5$，$\mu=-3t$，能带宽度 $W=8t=80$，取 $\Delta_0/W=0.1$，化学势 $\mu=-3t$，主要结果在 $d_{\max}\in[0,1]$ 上扫描。

**关联长度方案**：在 $A=0$ 下，将 Higgs 涨落有效作用展开到 $\mathbf{q}$ 二阶，得到 Ginzburg-Landau 型传播子 $\langle\rho(\mathbf{q})\rho(-\mathbf{q})\rangle\propto(r_\rho+A_{ij}q_iq_j)^{-1}$，定义 **Higgs 关联长度张量** $\xi_{H,ij}^2=A_{ij}/r_\rho$；类似地分解为 $\xi_{H,ij}^2=\xi_{\text{band},ij}^2+\xi_{\text{geom},ij}^2$，$\xi_{\text{geom},ij}^2\propto g_{ij}$。超流刚度 $D_{ij}=D_{ij}^{\text{band}}+D_{ij}^{\text{geom}}$。

---

## 主要发现与核心结论

> 注：所有数值与单位均严格保留原文。

### 1. THG 中 Higgs vs 准粒子的"几何相图"（Fig. 1(b)）

对 $\mu=-3t$，扫描 $(\Delta_0/W,\,d_{\max})$ 的 THG 强度比 $|J_{\text{tot}}^H|/|J_{\text{tot}}^{qp}|$：
- 在 $d_{\max}$ 小（$\lesssim 0.7$）时，体系为准粒子主导（蓝色区域）；
- $d_{\max}$ 增大进入 Higgs 主导（红色区域）；
- **$\Delta_0/W$ 越大（能带越平，几何效应越显著），Higgs 主导所需的临界 $d_{\max}$ 越小**，与 flat-band 极限自然衔接（Xiao-Hao 2025 已在理想 flat-band 中给出 Higgs 几乎全主导的结论，本工作把这一极限延拓到**色散带**）。

### 2. 几何诱发的"几个数量级"放大（Fig. 1(c)）

固定 $\Delta_0/W=0.1$，当 $d_{\max}\to 0$（几何平凡极限）时，THG 共振峰高比 $|J^H|/|J^{qp}|\sim 10^{-3}$，与常规 BCS 理论预期一致（准粒子主导）。

随 $d_{\max}$ 增加，该比值增长**几个数量级**（"several orders of magnitude"），将 THG 由准粒子反转为 Higgs 主导。

### 3. THG 谱中几何贡献的归属（Fig. 1(d)，$\Delta_0/W=0.1$，$d_{\max}=1$）

- 在共振点 $2\Omega/2\Delta_0\approx 1$，$J_{\text{tot}}^H$ 显著大于 $J_{\text{tot}}^{qp}$；
- **关键对比**：将"仅 band 部分"的 Higgs 贡献 $J_{\text{band}}^H$ **放大 500 倍**（"magnified by $\times 500$ for visibility"）后才能在谱中可见，这直接证明：Higgs 在 THG 中的放大**几乎完全来自几何项**；
- 几何项的具体来源：$V^{geom}_{ij}\propto \Delta_0\sum_\mathbf{k} g_{ij}(\mathbf{k})\chi_{11}(k,\omega)$，与 $\chi_{11}$ 通道相连。

### 4. Higgs 模式的空间刚性被几何放大（Fig. 2

<!-- linsai-wikilinks -->
## 关联概念

- [[2512.01200]]
<!-- /linsai-wikilinks -->

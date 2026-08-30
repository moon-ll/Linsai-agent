---
title: "2026-2603_07490-spin-selective-elliptic-optical-dichroism-and-perfectly-spin"
type: "papers"
created: "2026-08-30T08:27:18Z"
growth_stage: "seedling"
source_raw: "2026-2603.07490-spin-selective-elliptic-optical-dichroism-and-perfectly-spin.md"
digest_level: "fulltext"
related: []
---

# Spin-selective elliptic optical dichroism and perfectly spin-polarized third-order nonlinear photocurrent in altermagnets — Deep Read Notes

## 林赛的理解

这篇工作把 *d*-波交替磁体（altermagnet）从"被动能带材料"提升为"主动光学自旋电子学平台"：通过把椭圆度（ellipticity *ϑ*）当作自旋通道选择器，把椭圆光二向色性（elliptic dichroism）与 jerk current 串联起来，给我呈现了一条 *完全光子驱动的、无需磁场或自旋轨道耦合的自旋极化电流* 路线。对我们组而言，最关键的洞察不是"又一个磁体"而是 ——**量子度量 g_{μν}(k) 与 Berry 曲率 Ω(k) 不仅决定了光学吸收，也决定了 *j* ∝ *E*³ 的非线性光电流**，即"量子几何量"统一层化了光的线性吸收与三阶电荷流响应。这意味着同一个 δ 函数选律（同时制约着椭圆光二向色性与 jerk 电流）可以成为我们 HHG/阿秒研究中谱滤波、阿秒电流生成的素材库。从应用角度，*绝缘的 d-波交替磁体* 由于 inversion 屏蔽了所有二阶响应（injection/shift），jerk 上升为 *leading-order*——这与我们在 Mott/charge-order 绝缘体看到的"high-harmonic 在 gap 边缘增强"机制高度同构。结合我们组正在做的一般-band-touching/d-wave 几何工程，把这篇工作视为"光-自旋界面"的指南针：自旋通道来自 C₄zT 动量-自旋锁，能流密度由量子几何大小（quantum geometry）控制。

## 研究问题

论文聚焦的核心问题有三：

1. **d-波交替磁体的低能描述**：C₄zT 对称下 spin-split 能带能否用一对耦合的各向异性 Dirac 锥（X 与 Y 点）来描写？
2. **椭圆光二向色性自旋选择**：在具有 C₄zT 自旋-动量锁的体系里，能否通过 *调入射光的椭圆度* 实现 *完全自旋选择性*（只激发上自旋或下自旋）的光吸收？
3. **完全自旋极化的领头光电流**：在 *绝缘的* d-波交替磁体中（inversion 屏蔽掉 injection/shift 等二阶响应），三阶 jerk 电流在椭圆偏振光 + 静电场同施加时是否为 leading 阶响应、能否成为 *完全* 自旋极化的电流？

作者给出的中心论点是肯定的，并通过 *g(k;ϑ) = g_xx cos²ϑ + g_yy sin²ϑ + Ω_xy sinϑ cosϑ* 公式将椭圆光二向色性与 jerk 电流都用同一组量子几何量表达，建立了"自旋选择 = 几何投影"的统一图像。

## 研究背景

- **Alternmagnets 的范式提出**：Šmejkal/Sinova/Jungwirth 2022（Phys. Rev. X 12, 031042 及 040501）确立"共线反铁磁体但破缺时间反演"的第三类磁体。Naka et al. (Nat. Commun. 10, 4305, 2019；Phys. Rev. B 103, 125114, 2021) 与 Šmejkal et al. (Phys. Rev. Lett. 126, 127701, 2021) 演示了 *d*-波 alternmagnet 中的电场驱动自旋流（spin splitter）。Bose et al. (Nature Electronics 5, 267, 2022) 在 RuO₂ 中观测到 tilted spin current。
- **d-波 alternmagnet 关键对称性**：spin-split 关系受 C₄zT = (4-fold rotation) ∘ (time reversal) 保护 —— 90° 动量旋转将自旋翻转。文献 [9]（Fu et al., arXiv:2507.22474）给出的四方格子 Lieb 衍生模型已经通过 DFT 验证，Ezawa（Appl. Phys. Express 19, 030101, 2026；Phys. Rev. B 111, L201405, 2025；112, 045302, 2025；112, 155308, 2025）把 *p/f/g/i* 等多极交替磁体与量子几何统一语言连接起来。
- **Circular → elliptic dichroism 的演化**：W. Yao/Xiao/Niu (Phys. Rev. B 77, 235406, 2008)、Xiao et al. (Phys. Rev. Lett. 108, 196802, 2012)、Ezawa (Phys. Rev. B 86, 161407(R), 2012; 89, 195413, 2014) 在 honeycomb 与拓扑晶体绝缘体表面确立了 *用椭圆偏振光实现谷选择的* 椭圆光二向色性公式。本工作就是这条思路在 *d*-波 alternmagnet 的再定式。
- **二阶光电流被 inversion 屏蔽**：Sipe & Shkrebtii (Phys. Rev. B 61, 5337, 2000) 框架下 injection (Phys. Rev. B 61 等) 和 shift (Kraut & von Baltz, Phys. Rev. B 19, 1548, 1979; Young & Rappe, Phys. Rev. Lett. 109, 116601/236601, 2012) 在具有 inversion 的体系中消失，因此 alternmagnet 中 *二阶 bulk photovoltaic effect（BPE）= 0*。
- **三阶 jerk current**：Fregoso, Muniz, Sipe (Phys. Rev. Lett. 121, 176604, 2018; Phys. Rev. B 100, 064301, 2019) 引入 jerk current（*j* ∝ *E*³），Ezawa (Phys. Rev. B 112, 155308, 2025) 将高阶 BPE 与量子几何结合（之前仅限线偏振）。本文是 *首次把 jerk current 推广到椭圆偏振*。
- **量子几何形式**：Bleu/Solnyshkov/Malpuech (Phys. Rev. B 97, 195422, 2018)、Matsuura & Ryu (Phys. Rev. B 82, 245113, 2010)、Chen (J. Phys. Cond. Matt. 37, 025605, 2025)、Onishi & Fu (Phys. Rev. X 14, 011052, 2024) 等给出 *g_μν = ±(1/4) ∂_μ n · ∂_ν n* 和 *Ω_xy = ∓(1/2) n · (∂_{k_x} n × ∂_{k_y} n)* 的实空间/动量空间表达。

## 研究方法

1. **四带紧束缚模型**：四方格子 Lieb-derived Hamiltonian（Eq. 1）：
   *H(k_x, k_y) = A (cos a k_x + cos a k_y) τ_0 σ_0 + B (cos a k_x − cos a k_y) τ_z σ_0 + t cos(a k_x/2) cos(a k_y/2) τ_x σ_0 + λ sin(a k_x/2) sin(a k_y/2) τ_y σ_z + C (cos a k_x − cos a k_y) τ_0 σ_z + (u + D (cos a k_x + cos a k_y)) τ_z σ_z*。参数意义：*A*、*B* = 各向同/异向次近邻跳跃；*t*、*λ* = 最近邻普通/自旋依赖跳跃；*C*、*D* = 次近邻普通/自旋依赖跳跃；*u* ∝ 自旋序。设定 *t* > 0，*λ* > 0。
2. **C₄zT 对称性显式实现**：C₄zT H(k_x, k_y) C₄zT⁻¹ = H(−k_y, k_x)，其中 *C₄zT = (i/√2)(σ_y − σ_x) τ_x K*。
3. **低能展开**：*σ_z* 是好量子数，将 *H* 分解为 *H_↑ ⊕ H_↓*。在 X 点 (*k'_x ≡ k_x − π/a*) 得到 *H^X_↑ = −4C + t a k'_x τ_x + λ a k_y τ_y − (4B − 2u) τ_z*，在 Y 点得到 *H^Y_↓ = −4C + t a k'_y τ_x − λ a k_x τ_y + (4B − 2u) τ_z*。两者互为 *C₄zT* 旋转下的对应物，自旋相反。
4. **量子几何显式公式**：以 *∆ ≡ 4B − 2u* 作为 Dirac 质量，得到：
   - *g^X_xx (k'_x, k_y) = a²t²((λ a k_y)² + ∆²) / [4 ((t a k'_x)² + (λ a k_y)² + ∆²)²]* (Eq. 6)
   - *g^X_yy (k'_x, k_y) = a²λ²((t a k'_x)² + ∆²) / [4 ((t a k'_x)² + (λ a k_y)² + ∆²)²]* (Eq. 7)
   - *Ω^X_xy (k'_x, k_y) = a²∆tλ / [2 ((t a k'_x)² + (λ a k_y)² + ∆²)^{3/2}]* (Eq. 8)
   - 在 Y 点：*g^Y_xx(k_x, k'_y) = g^X_xx(k'_x, k_y)*，*g^Y_yy(k_x, k'_y) = g^X_yy(k'_x, k_y)*，*Ω^Y_xy (k_x, k'_y) = Ω^X_xy (k'_x, k_y)*。
5. **拓扑指标**：*∫ Ω^X_xy dk / 2π = ∫ Ω^Y_xy dk / 2π = ∆/(2|∆|)* ⇒ 半量子化 Chern 数；两者相加给出 *∫ (Ω^X_xy + Ω^Y_xy) dk / 2π = ∆/|∆|*（Eq. 13）⇒ 体系在 *∆* > 0 时为 Chern 数 +1、在 *∆* < 0 时为 −1 的 Chern 绝缘体，伴随 quantum anomalous Hall。
6. **椭圆偏振光参数化**：*E(ω) = E(ω) (e_x cos ϑ + i e_y sin ϑ)*，*ϑ* 为椭圆度；*ϑ = π/4* 对应右圆，*ϑ = −π/4* 对应左圆。
7. **椭圆光二向色性公式（Eq. 16）**：*g(k;ϑ) ≡ g_xx(k) cos²ϑ + g_yy(k) sin²ϑ + Ω_xy(k) sinϑ cosϑ*；光导 *σ(ω; ϑ) = ℏ σ_H ∫ dk f(k) g(k; ϑ) δ[ε_+(k) − ε_−(k) − ℏω]*，其中 *σ_H ≡ e²/ℏ*。
8. **零温 + 化学势在 Dirac gap 内**：*µ = −4C*，故系统为绝缘体，光学边带 *ℏω = 2|∆|*。
9. **光电流推广公式（Eq. 29）**：*J^{x;x^ℓ}_{ω} = [(ℓ−1) / (iω₀ + 1/τ)^{ℓ−1}] × (2π e^{ℓ+1} / ℏ^ℓ V) ∫ dk g(k;ϑ) δ(ω_{+−} − ω) ∂^{ℓ−1} ω_{+−}/∂k^{ℓ−1}_x × E(ω) E(−ω) [E_x(0)]^{ℓ−2}*。对 *ℓ = 3* 得 jerk current：*J^{x;x^3}*。
10. **关键参数数值**：作图取 *t = 4*、*λ = 0.5*、*B = −1*、*u = −2.2*。
11. **椭圆度零点设计**：通过解 *g^Y(0; ϑ_Y) = 0* 得 *ϑ_Y = η arccos(t/√(λ² + t²))*，*η = ±1*，当 *λ∆ > 0* 取 *η = +1*，*λ∆ < 0* 取 *η = −1*。类似得 *ϑ_X = η arccos(λ/√(λ² + t²))*。

## 主要发现与核心结论

1. **低能理论 = 各向异性 Dirac 锥对**：
   - 自旋向上：*H^X_↑*（在 X 点），*k_x* 方向由 *t* 控制、*k_y* 方向由 *λ* 控制；
   - 自旋向下：*H^Y_↓*（在 Y 点），两个方向的角色互换；
   - C₄zT

<!-- linsai-wikilinks -->
## 关联概念

_暂无关联概念_
<!-- /linsai-wikilinks -->

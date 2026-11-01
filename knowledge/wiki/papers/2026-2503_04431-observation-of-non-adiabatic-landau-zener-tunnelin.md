---
title: "2026-2503_04431-observation-of-non-adiabatic-landau-zener-tunnelin"
type: "papers"
created: "2026-08-29T16:04:02Z"
updated: "2026-10-31T11:48:16Z"
tags: []
related: ["2503.04431", "Berry", "Berry 曲率", "MnPS3", "Observation of non-adiabatic Landau-Zener tunneling among Floquet states", "Wang", "arpes", "光波电子学", "固体高次谐波", "固体高次谐波产生", "强场超快", "强场超快光学", "强场驱动", "拓扑表面态", "相干控制", "莫尔超晶格", "量子几何", "量子度规", "高次谐波产生"]
source_raw: "2026-2503.04431-observation-of-non-adiabatic-landau-zener-tunnelin.md"
growth_stage: "seedling"
confidence: 0.5
auto_grown: true
review_status: "pending"
has_fulltext: true
digest_level: "fulltext"
updated_at: "2026-10-25T01:00:39Z"
merged_from: ["wiki/papers/2503.04431.md"]
---

• # Observation of non-adiabatic Landau-Zener tunneling among Floquet states

  ## 林赛的理解

  这篇工作把强场超快光学里两个我非常关心的概念——Floquet 工程与 Landau-Zener（LZ）非绝热隧穿——直接接起来了。过去在 HHG、阿秒电子发射和光波电子学里，我们习惯把强场驱动下的能带 dressing 当成一个绝热过程：光场 slowly turn on，电子就待在 dressed Floquet 态上。但 Cu(111) 表面的 ITR-4PP 实验清楚显示，当场强超过 ~7 V/nm（模拟值）或实验上 ~3.7 V/nm 时，单纯的 Floquet 准能图像会崩塌，出现中心 π 相位反转的多重劈裂。作者用瞬时 Floquet 态（IFS）+ LZ 转移矩阵把这个现象解释为 dressed 态之间的非绝热隧穿。对我来说，这意味着光波电子学和固体 HHG 里常见的非微扰响应，可能大量存在这种“Floquet-LZ”混合机制；它也为理解量子几何、交变磁序、莫尔超晶格等体系在强场下的非绝热动力学提供了一个可直接借鉴的实验-理论框架。

  ## 研究问题

  论文要回答的核心问题是：在强场极限下，金属表面态的 Floquet dressing 何时失效？失效后出现的额外谱学结构（多重劈裂、中心峰 π 相位反转）能否被理解为 Floquet 态之间的非绝热 Landau-Zener 隧穿？更进一步，如何用干涉时间分辨多光子光电子能谱（ITR-mPP）在真实时间尺度上追踪这些 dressed 态的布居转移路径？

  ## 研究背景

  强场超快光学和阿秒电子物理推动了固体非微扰光-物质相互作用的研究。在半导体和绝缘体中，价电子被光场提升、加速并与空穴再散射，产生高次谐波（HHG）。然而金属由于 Re(ε)<0，自由电子屏蔽与光场纠缠，导致表面场在阿秒时间尺度上非局域增强，表现为镜面反射。Cu(111) 的 Shockley 表面态（SS）和第一像势态（IP1）构成一个理想的两能级系统，已有大量超快光电子能谱研究基础。

  Floquet 工程作为周期性光场 dressing 电子态的范式，已被用于调控能带结构、对称性和拓扑性质。此前在较低场强下，ITR-mPP 已观测到 SS-IP1 耦合导致的 Autler-Townes（AT）劈裂。本工作则把场强进一步推高，进入非微扰区，研究 dressed 态之间的非绝热动力学。

  ## 研究方法

  **实验**
  - 样品：单晶 Cu(111)，通过溅射-退火在 <10⁻¹⁰ mbar 超高真空中制备。
  - 技术：干涉时间分辨四光子光电子能谱（ITR-4PP），在匹兹堡大学超快光电子能谱实验室完成。
  - 光源：非共线光学参量放大器（NOPA）产生 20 fs 红外脉冲，光纤激光振荡-放大系统 1 MHz 重复频率（Clark MXR Impulse）。
  - 光子能量：ω_p = 1.54 eV，调到 Γ 点 SS→IP1 三光子共振，以增强四光子激发越过真空能级。
  - 脉冲对：Mach-Zehnder 干涉仪产生相位锁定脉冲对，p 偏振，45° 入射。
  - 场强：真空电场强度 F₀^exp 在 0.1–4 V/nm 范围可调，通过调节聚焦透镜与样品距离、保持平均功率不变实现。
  - 时间延迟：以 50 as 精度扫描两脉冲延迟，并以 100 as 步长记录能量-动量谱。
  - 信号分析：对 ITR-4PP 干涉图做移动窗傅里叶变换，提取 2ω_p 谐波分量的振幅与相位。

  **理论**
  - 时间依赖非平衡格林函数（td-NEGF）：一维实空间 Chulkov 型势 V̂_c(z) 描述 Cu(111) 表面，速度规范最小耦合 Ĥ(z,t) = ½[-i∂/∂z − A(t)]² + V̂_c(z)。
  - 光电子最终态取时间反演低能电子衍射（LEED）态。
  - 嵌入自能 Σ 与 Volkov 格林函数描述光电子连续态；光电子流由瞬态 Meir-Wingreen 公式给出。
  - 瞬时 Floquet 态（IFS）：把 Floquet 准能量与模式跟随脉冲包络作为实时参数，定义 |ψ_α(F₀(t_r), ω(t_r), t)⟩。
  - 在 avoided crossing 附近用 Landau-Zener 转移矩阵 T̂ 描述非绝热布居转移，其中 P = exp(−2πδ)，δ = Δ²/(4v)，并包含 Stokes 相位 φ^s。

  ## 主要发现与核心结论

  1. **弱场区（F₀^sim < 5 V/nm）**：4PP 谱遵循费米黄金定则下的 SS→IP1 共振激发，未出现显著 dressing。

  2. **中间场区（5 V/nm < F₀^sim < 7 V/nm）**：SS 与 IP1 发生微扰性 dressing，出现二重 AT 劈裂的 Floquet 态。实验在 F₀^exp ∼ 2.2 V/nm 时看到 2ω_p 分量的清晰二重劈裂，两侧峰与驱动场同相。

  3. **强场区（F₀^sim > 7 V/nm）**：4PP 谱出现无法单独用 Floquet 物理解释的多重劈裂。实验在 F₀^exp ∼ 3.7 V/nm 时，2ω_p 分量从二重劈裂转为三重结构，中心峰相对于两侧 AT 峰出现 π 相位反转。

  4. **IFS + LZ 机制解释**：作者把动力学分解为 IFS1（SS）、IFS2（IP1）、IFS3（最终光电子态）三态流形。在 BZ5 区域，当 IFS2 与 IFS3 形成 avoided crossings（AC1、AC2）时，布居通过 LZ 隧穿“跳跃”到最终态。没有 LZ 隧穿时（star 情况，E_final ∼ 5.05 eV），IFS3 布居极小；存在 LZ 隧穿时（circle 情况，E_final ∼ 5.0 eV，延迟 0.1 周期），IFS3 在脉冲结束后保留有限布居，产生 4PP 信号。

  5. **π 相位反转的来源**：LZ 诱导的非绝热通道使 ITR-4PP 在 E_final−延迟平面上呈三角形边界，中心区域出现 π 相位反转。模拟在 F₀^sim = 1.8 V/nm 与 3.5 V/nm 两个场强下复现了该行为，与实验一致。

  6. **模拟与实验定量对应**：
     - 实验 ITR-4PP 干涉图：F₀^exp ∼ 2.2 V/nm、3.2 V/nm、3.7 V/nm。
     - NEGF 模拟对应场强：F₀^sim ∼ 2 V/nm、3 V/nm、4 V/nm。
     - 能量参考：理论工作函数 4.5 eV，能量轴相对费米能。
     - 振荡周期：驱动频率 ω_p 对应 2.7 fs。

  ## 潜在研究方向

  1. **量子几何与非绝热隧穿的联系**：论文提到 LZ 机制与 Bloch 电子量子几何在 HHG 中的关键作用。把 Cu(111) 表面态模型推广到具有非平庸 Berry 曲率或量子度规的体系（如石墨烯、过渡金属硫族化合物、莫尔超晶格），可望建立 Floquet-LZ-HHG 的统一图像。

  2. **更低维与关联体系**：Cu(111) 是近自由电子气型的两能级模型。在强关联材料或拓扑表面态中，多体屏蔽、电子-声子退相干和激发子效应可能显著改变 LZ 概率，需要引入退相干时间的有效模型或含时 DFT+NEGF 处理。

  3. **相干控制与光波电子学应用**：IFS 框架说明通过精确调控脉冲包络、载波-包络相位和延迟，可以开关特定 avoided crossing 处的 LZ 隧穿。这为亚周期光波电子器件中的电流注入与态选择提供了新路径。

  4. **实验技术延伸**：当前实验在 Γ 点进行，未来可拓展到动量分辨的完整布里渊区，结合角分辨 ITR-mPP 直接成像 Floquet-LZ 通道的动量依赖性和带间干涉。

  5. **HHG 微观机制**：论文末尾指出固体 HHG 中复杂能带色散、拓扑和动态 Bloch 振荡与 LZ 相关。将该实验-理论方法用于 HHG 产额和偏振依赖测量，可厘清非微扰谐波发射中的非绝热通道贡献。

  ## 与林赛研究的关联

  这篇工作与本组“强场驱动”和“光波电子学”方向直接相关。Cu(111) 的 ITR-4PP 平台提供了一个可控的两能级强场系统，其 IFS/LZ 分析框架可以移植到：

  - **HHG 与阿秒产生**：把 dressed 态之间的非绝热隧穿视为固体 HHG 的电子波包分裂来源之一，与我们的强场超快光学实验接口；
  - **交变磁与量子几何**：LZ 转移概率 P = exp(−2πδ) 与能带交叉附近的量子度规、Berry 曲率耦合，可用来设计量子几何响应的强场探针；
  - **莫尔体系与关联电子态**：在莫尔超晶格中，扁平带和强关联效应会放大非微扰响应，IFS/LZ 图像有助于理解光波驱动下的层间相干隧穿；
  - **超快序参量读出**：通过 π 相位反转等干涉特征，可以把 Floquet-LZ 动力学作为材料瞬态电子结构变化的灵敏探针，服务于“强场驱动下的序参量超快读出”课题。

  简言之，这篇论文把“Floquet dressing 什么时候会坏掉”这个基础问题回答得很清楚，并给出了 LZ 隧穿这一替代语言；这正是我们设计下一代强场-量子材料实验时需要的底层机制参考。

  ## 来源

  - 蒸馏自全文（deep-read）


## 研究方法（方法卡）
<!-- methods-backfill:v1 -->
**方法**：非绝热 Landau-Zener 隧穿的干涉 TR-4PPE 观测（Cu(111) SS→IP1 三光子共振 + 50 as 扫描）

**原理**：干涉时间分辨四光子光电子能谱（ITR-4PP）：NOPA 20 fs IR（ω_p=1.54 eV 调到 Γ 点 SS→IP1 三光子共振增强四光子激发越真空能级）+ Mach-Zehnder 相位锁定脉冲对（p 偏振 45° 入射），F₀^exp=0.1–4 V/nm 可调，50 as 精度扫描/100 as 步长记录能量-动量谱；移动窗傅里叶变换提取 2ω_p 分量振幅与相位——观测非绝热 Landau-Zener 隧穿。

**参数表**：

| 参数 | 数值 | 出处 |
| --- | --- | --- |
| 光源 | NOPA 20 fs；1 MHz（Clark MXR）；ω_p=1.54 eV（SS→IP1 三光子共振） | §实验 |
| 扫描 | 50 as 精度；100 as 步长记录 | §实验 |

**适用边界**：页面提取限实验方法（LZ 隧穿信号结果在正文）；Cu(111) 单体系；页面提取不完整处不虚构。
**代表作**：本文（arXiv:2503.04431）；平台：匹兹堡大学超快光电子能谱实验室
*方法卡回补 2026-09-28*


## 合并自「2503.04431」

## 深度解析

（来自简报深度分析）

## 阅读笔记

### general-berry-mnps3-rashba-20260816

Observation of non-adiabatic Landau-Zener tunneling among Floquet states — Yun Yen, Marcel Reutzel, Andi Li, Zehua Wang, Hrvoje Petek, Michael Schüler (PSI/EPFL, Göttingen/Marburg, Pittsburgh, Fribourg; arXiv 2025-03-06; Phys. Rev. X 16, 021004, published 2026-04-03)

### 研究问题（Research Question）
强场驱动下，光致 Floquet（ dressed）态的演化何时偏离微扰式的"绝热跟随"图像？作者追问：当驱动场强提高到使光-物质耦合本身成为非微扰量时，是否还能用 Floquet 工程这套准静态语言描述电子态的演化，还是必须引入非微扰的轨道间跃迁机制。核心目标是判定这一转变的物理图像，并在实时间尺度上直接分辨跃迁路径。

### 研究背景（Background）
Floquet 工程通过周期光场修饰能带、对称性与拓扑，是调控电子结构的重要范式；但 Floquet 态因强度低、易受散射与退相干、以及与激光辅助光电子发射（LAPE）的竞争而难以直接探测。此前工作（作者引用的 Ref. 12/13/14）已在 Cu(111) 用干涉式时间分辨多光子光电子谱（ITR-mPP）观察到 SS–IP1 二能级体系的 Autler-Townes（AT）分裂，但仅限于较低场强、停留在微扰修饰区。强场下光电子发射本身高度非线性，微扰与非线性多光子过程在频率与时间上重叠，使得常规泵浦-探测无法分离"电子耦合"与"光电子发射"两类贡献——这正是本文要解决的实验学障碍。

### 研究方法（Methods）
实验在匹兹堡大学自建 TR-ARPES 实验室进行：单晶 Cu(111) 在超高真空下反复溅射退火，用 Mach-Zehnder 干涉仪产生相位锁定脉冲对，20 fs（2.7 fs 载波周期）NOPA 脉冲，扫描延迟精度 50 as，s偏振、45° 入射，能量-动量谱由半球能量分析器以 100 as 步长记录。光子能量取 ω_p = 1.54 eV（约 SS–IP1 能隙的三分之一），在 Γ 点利用 IP1–SS 三光子共振实现四光子光发射（4PP）。理论用时域非平衡格林函数（td-NEGF）+ Chulkov 势一维实空间模型哈密顿量（速度规范最小耦合），可涵盖过阈光发射（ATP）与 LAPE；并辅以"瞬时 Floquet 态"（IFS）三点本征基展开，在每个 Floquet Brillouin 区以 Landau-Zener 转移矩阵描述布居转移（含 Stokes 相位与 Gamma 函数），对照连续正弦场下的 Floquet 准能量计算。

### 主要发现与核心结论（Main Results）
随场强增大，光谱发生明确的相变：场强 2.2 V/nm（实验估计值，理论对应 2 V/nm）时 2ω_p 相干分量的 Fourier 幅度呈现清晰的两重劈裂，即光-物质耦合 Floquet 态的 AT 分裂，且两个分支与驱动场同相振荡；场强提高到 3.2、3.7 V/nm（理论 3、4 V/nm）时，双峰劈裂偏离，谱中在两个 AT 侧峰之间长出一个占主导的中央峰，并相对侧峰出现明确的 π 相移——该相移是 LZ 跃迁的可观测指纹。机制上区分两种动力学：末态能量远离 Floquet 复制体（BZ5）时为 I 型绝热演化（IFS1/IFS2 简并但不解耦）；末态能量靠近时 IFS2 与 IFS3 形成两个避免交叉点（AC1/AC2），发生非绝热布居跳变。4PP 有限强度区的边界大致由 IFS3 与 IFS1/IFS2 的"接触点"勾画，与有效 Floquet 准能量给出的边界线一致；更强场增强准能量劈裂从而拓宽 4PP 范围。关键结论：非绝热 LZ 隧穿是强场非线性光-物质相互作用中非微扰响应的普遍特征，并可通过调谐双脉冲延迟主动控制，从而建立了"光的修饰启动 → 非微扰超快光波电子学 → 固体高次谐波产生"三者的直接联系。

### 潜在研究方向（Future Directions）
当前范式限制在闭式二能级 SS–IP1 平台与有限 Floquet 复制体数目内，且强场下光电子发射过程本身的非微扰性（ATP、LAPE 混合）使信号解读仍有歧义，需依赖 IFS 展开中"三态对角化"的绝热近似。可自然延伸的方向包括：向多能级、强关联或拓扑体系推广 LZ–Floquet 图景；将其与固体 HHG 中的 Bloch 振荡、Landau-Zener-Stückelberg-Majorana 干涉（石墨烯光波电流）及 Bloch 电子量子几何联系起来，用 IFS 语言解析真实时间动力学。作者亦指出，把相干动力学与热化/退相干竞争过程分离，是设计可用 Floquet 工程工作区的关键。


## 研究方法（方法卡）
<!-- methods-backfill:v1 -->
**方法**：ITR-mPP 观测 Floquet 态间非绝热 Landau-Zener 隧穿（Cu(111) SS–IP1 平台）

**原理**：用 Mach-Zehnder 相位锁定脉冲对的干涉式时间分辨多光子光电子谱（ITR-mPP）在 Cu(111) Γ 点经 IP1–SS 三光子共振实现四光子发射，跟踪 2ω_p 相干分量的傅里叶幅度随场强演化：低场为 Autler-Townes 分裂（两分支与驱动同相），提高场强后 AT 双峰间长出占主导的中央峰并出现 π 相移——LZ 非绝热跃迁的可观测指纹；理论用时域非平衡格林函数 + 瞬时 Floquet 态（IFS）三态本征基展开，以含 Stokes 相位的 LZ 转移矩阵描述避免交叉点（AC1/AC2）布居跳变，区分 I 型绝热演化与 II 型非绝热隧穿；非绝热 LZ 隧穿可通过双脉冲延迟主动控制。

**参数表**：

| 参数 | 数值 | 出处 |
| --- | --- | --- |
| 实验装置 | 自建 TR-ARPES：Mach-Zehnder 相位锁定脉冲对，20 fs NOPA（2.7 fs 载波周期），延迟扫描精度 50 as，s 偏振 45° 入射，谱以 100 as 步长记录 | 研究方法 |
| 光子能量与共振 | ω_p = 1.54 eV（约 SS–IP1 能隙的三分之一），Γ 点三光子共振四光子发射（4PP） | 研究方法 |
| AT 分裂阈值场强 | 2.2 V/nm（实验估计值，理论对应 2 V/nm） | 主要发现与核心结论 |
| LZ 相移出现场强 | 3.2、3.7 V/nm（理论 3、4 V/nm） | 主要发现与核心结论 |
| 理论框架 | td-NEGF + Chulkov 势一维实空间（速度规范最小耦合）；IFS 三态本征基 + LZ 转移矩阵（含 Stokes 相位与 Γ 函数） | 研究方法 |

**适用边界**：限于闭式二能级 SS–IP1 平台与有限 Floquet 复制体数目；强场下 ATP/LAPE 混合使信号解读依赖 IFS 三态对角化的绝热近似；相干动力学与热化/退相干竞争的分离是 Floquet 工程工作区设计的关键遗留问题；多能级/强关联/拓扑推广待做。
**代表作**：Yen, Reutzel, Li, Wang, Petek & Schüler, Observation of non-adiabatic Landau-Zener tunneling among Floquet states, Phys. Rev. X 16, 021004 (2026)（arXiv:2503.04431）
*方法卡回补 2026-10-22*

<!-- linsai-wikilinks -->
## 关联概念

- [[2503.04431]]
- [[Berry]]
- [[Berry 曲率]]
- [[MnPS3]]
- [[Observation of non-adiabatic Landau-Zener tunneling among Floquet states]]
- [[Wang]]
- [[arpes]]
- [[光波电子学]]
- [[固体高次谐波]]
- [[固体高次谐波产生]]
- [[强场超快]]
- [[强场超快光学]]
- [[强场驱动]]
- [[拓扑表面态]]
- [[相干控制]]
- [[莫尔超晶格]]
- [[量子几何]]
- [[量子度规]]
- [[高次谐波产生]]
<!-- /linsai-wikilinks -->

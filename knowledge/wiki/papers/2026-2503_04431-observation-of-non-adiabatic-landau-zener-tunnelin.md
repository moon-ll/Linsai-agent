---


title: "2026-2503_04431-observation-of-non-adiabatic-landau-zener-tunnelin"
type: "papers"
created: "2026-08-29T16:04:02Z"
updated: "2026-09-26T04:59:27Z"
tags: []
related: ["Observation of non-adiabatic Landau-Zener tunneling among Floquet states", "强场超快"]
source_raw: "2026-2503.04431-observation-of-non-adiabatic-landau-zener-tunnelin.md"
auto_grown: true
review_status: "pending"
growth_stage: "seedling"
has_fulltext: true
confidence: 0.5
digest_level: "fulltext"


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

<!-- linsai-wikilinks -->
## 关联概念

- [[Observation of non-adiabatic Landau-Zener tunneling among Floquet states]]
- [[强场超快]]
<!-- /linsai-wikilinks -->

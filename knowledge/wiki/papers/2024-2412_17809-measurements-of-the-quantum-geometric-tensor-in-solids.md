---
title: "2024-2412_17809-measurements-of-the-quantum-geometric-tensor-in-solids"
type: "papers"
created: "2026-09-26T12:52:10Z"
updated: "2026-09-28T04:58:34Z"
tags: []
related: ["2412.17809", "arpes", "强场超快", "拓扑绝缘体"]
source_raw: "2024-2412.17809-measurements-of-the-quantum-geometric-tensor-in-solids.md"
growth_stage: "seedling"
confidence: 0.5
auto_grown: true
review_status: "pending"
has_fulltext: true
digest_level: "fulltext"
---

• # 固体中量子几何张量（QGT）的测量：偏振-自旋-角分辨光电子能谱框架与 CoSn 演示

  ## 林赛的理解

  这项工作把"量子几何"从理论量变成了一张可以实测的动量-能量分辨图谱。过去 QGT（量子度量 + 贝里曲率）只在超导量子比特、金刚石 NV 色心、量子阱微腔这类人工二能级系统里测过；本文第一次给出了在真实多能带晶体中用 ARPES 重建 QGT 的完整协议。对我们组的意义非常直接：量子度量是决定莫尔平带超流、非线性霍尔效应、反常朗道能级等"几何驱动"现象的核心量，而强场超快光学恰恰是最有希望探测这些几何响应的手段——如果我们能把 QGT 的动量分布测出来，就把它与强场驱动下的非线性光学响应、HHG 光谱直接挂钩。kagome 金属 CoSn 在这里是个完美的"校准样品"：干净的二维 kagome 平带、76 ± 5 meV 的 SOC 拓扑能隙、弱关联，理论模型可以完全对账。我们的 general-quantum-geometry-inversion 课题正需要这种"几何量可测量、可与 HHG 信号对比"的标杆体系。

  ## 研究问题

  核心问题：如何在真实的多能带晶体固体中，实验测量作为动量与能量函数的量子几何张量 QGT——即同时获得其实部量子度量（quantum metric, QM）与虚部贝里曲率（Berry curvature, BC）？此前 QGT 的实验测量仅限于人造二能级体系（超导比特、NV 色心、量子阱微腔），而固体能带结构复杂、多能带混杂，直接测量 QGT 一直是未解决的挑战。论文的中心论点：引入一个新的几何张量——准量子几何张量（quasi-QGT），其两个分量（能带 Drude 权重 BDW 与轨道角动量 OAM）都具有明确的物理意义且可被 ARPES 实验获取，从而间接重建 QGT。

  ## 研究背景

  - QGT 是刻画量子态几何性质的中心物理对象：虚部为贝里曲率，是拓扑磁电与光电子现象（量子反常霍尔效应、磁拓扑绝缘体中的量子化法拉第/克尔旋转、单层过渡金属硫族化合物中的谷霍尔效应、拓扑绝缘体表面圆偏振光伏效应等）的根基；实部量子度量近年才受到重视，驱动了一系列新的量子几何现象：反常朗道能级（Rhim et al., Nature 584, 59–63, 2020）、平带超流（Peotta & Törmä, Nat. Commun. 6, 8944, 2015）、莫尔平带超导中量子度量效应的实验证据（Tian et al., Nature 614, 440–444, 2023）、激子 Lamb 位移、以及量子度量非线性霍尔效应（Gao et al., Science 381, 181–186, 2023）。
  - 关键空白：尽管 QGT 地位核心，实验测量此前只在工程化的二能级系统中实现（超导比特 PRL 122, 210401, 2019；金刚石耦合比特 Natl. Sci. Rev. 7, 254–260, 2020；量子阱微腔 Nature 578, 381–385, 2020）。固体中 QGT 随电子能量与动量的直接测量仍是挑战，需要适用于多能带体系的新策略。
  - 体系背景：CoSn 属于二元金属间化合物 TmXn 家族，是 frustrated kagome 晶格中实现拓扑平带的原型材料（Kang et al., Nat. Commun. 11, 4004, 2020），具有高度二维的 kagome 层、可忽略磁性与电子关联，能带可被非相互作用模型很好描述，3d 轨道自由度解耦使其适合两能带近似。

  ## 研究方法

  - **理论框架**：定义 Bloch 本征态的 QGT $Q_{\mu\nu}(\mathbf{k})=\langle\partial_\mu\psi_n|(1-P_n)|\partial_\nu\psi_n\rangle$，实部为 QM $G_{\mu\nu}$、虚部（带 -2 因子）为 BC $F_{\mu\nu}$。引入准 QGT $q_{\mu\nu}(\mathbf{k})=\langle\partial_\mu\psi_n|(H-E_n)|\partial_\nu\psi_n\rangle$：其实部 $g_{\mu\nu}$ 为能带 Drude 权重（BDW），虚部 $f_{\mu\nu}$ 为波包轨道角动量（OAM）。QGT 与准 QGT 结构相似仅差 $(E_m-E_n)$ 因子：两能带体系严格成正比 $Q_{\mu\nu}=q_{\mu\nu}/\Delta E$；多能带体系中当能带对与其他能带充分分离时近似成立 $Q_{\mu\nu}\approx q_{\mu\nu}/\Delta E$。
  - **BDW 的实验获取——能带曲率分析**：对 $E_n=\langle\psi_n|H|\psi_n\rangle$ 求二阶导得 $g_{\mu\nu}=\frac{1}{2}[\langle\psi_n|\partial_\mu\partial_\nu H|\psi_n\rangle-\partial_\mu\partial_\nu E_n]$；在近邻跃迁主导等条件下 trace 可近似为有效 BDW $g'_n=\frac{1}{2}[-a^2(E_n-E_0)-(\partial_x^2+\partial_y^2)E_n]$（$a$ 为近邻间距，$E_0$ 为在位势），全部项可由 ARPES 能带数据获得。
  - **OAM/BC 的实验获取——自旋分辨 CD-ARPES**：圆二色 ARPES（右/左旋圆偏振光强度差 $I_{CR}-I_{CL}$）主要探测 $m_l=\pm 1$ 的轨道极化，其纹理与 OAM 相似；除以能差 $\Delta E=E_{flat}-E_{Dirac}$ 即近似 BC。
  - **模型验证**：kagome 晶格 s 轨道紧束缚模型 + Kane-Mele 型 SOC（镜面对称 $M_z=i\sigma_z$ 使自旋解耦，可对每自旋通道用阿贝尔 QGT）；并推广至 hBN、单层黑磷等二维体系（Supplementary Discussion 5）。
  - **样品与实验**：CoSn 单晶用 Sn 自熔剂法生长（Co:Sn 摩尔比 1:9，950 °C 保温 5 h，以 2–3 °C/h 缓冷至 650 °C），晶体六方棱柱形，典型尺寸 1×1×5 ~ 2×2×10 mm³。高分辨 ARPES 在 ALS 光束线 7.0.2（MAESTRO）完成（R4000 半球分析器，LV 偏振 70 eV / 128 eV 光子，$k_z=0$ 面，7 K，超高真空优于 4×10⁻¹¹ torr）。自旋 CD-ARPES 在 Elettra APE-LE 光束线完成（DA30 分析器 + 双 VLEED 自旋探测器，可同时测面内与面外自旋极化，70 eV 光子，78 K；76 eV 与 83 eV 重复测量排除末态效应）。二维能带重构：21×21 的 $k_x$-$k_y$ 网格（-0.26 ~ 0.26 Å⁻¹）拟合 Dirac 能带 $E_{Dirac}(k_x,k_y)$，用六阶多项式去噪后求曲率。DFT 用 VASP-PAW，PBE-GGA，平面波截断 350 eV，Γ 中心 13×13×10 k 网格；实验晶体结构 $a=5.308(6)$ Å、$c=4.237(4)$ Å。

  ## 主要发现与核心结论

  - **QGT 重建协议建立**：证明了准 QGT（BDW + OAM）是 QGT 的可靠代理——两能带体系严格、多能带体系在能带分离条件下近似成立；BDW 由能带曲率获得、OAM 由 CD-ARPES 获得，两者均可由 ARPES 实验提取，从而首次在晶体固体中实现动量-能量分辨的 QGT（QM 与 BC）重建。
  - **CoSn 的能带与拓扑能隙**：ARPES 证实 CoSn 低能电子结构是 kagome 晶格标准能带的干净实现（特征平带 + Dirac 能带二次带底）；DFT 显示平带与 Dirac 带均源自 Co $d_{xz}$ 轨道；Dirac 与平带在 Γ 点的接触简并被 3d 电子内禀 SOC 打开，形成显著的 SOC 能隙 **Δ ≈ 76 ± 5 meV**，赋予两带非平庸拓扑。
  - **量子度量的实验重建**：SOC 使 Dirac 带底在 Γ 附近显著压平、曲率（正比于有效质量 $m^*$）被强烈抑制并呈现非平庸动量依赖；由六阶多项式拟合的二维能带曲率算得有效 BDW $g'$ 与 QM 近似 $g'/\Delta E$，与 {dxz, dyz} 轨道 kagome 紧束缚模型的理论 BDW/QM 高度一致，验证了测量方法。Dirac 带的量子度量与 SOC 能隙附近平带的量子度量几乎相同，即重建的 QM 直接携带平带拓扑信息。
  - **隐藏 OAM 与自旋贝里曲率的观测**：CoSn 同时具有反演与时间反演对称，总 OAM/BC 在整个布里渊区为零，但各自旋通道存在隐藏的 OAM 与 BC。自旋分辨 CD-ARPES 观测到：自旋分辨二色信号集中在 SOC 能隙附近、随远离 Γ 衰减；自旋翻转时 CD 信号反号（符合时间反演对称）；面内自旋通道（↑ₓ）信号消失——证实 OAM 面外主导，符合体系二维本性。该信号非几何二色（geometric CD）与光电子末态效应可被实验几何与各向异性排除（76 eV、83 eV 光子能量重复测量定性一致）。
  - **与理论对比的定量细节**：实验 CD-ARPES 正确捕捉 OAM/BC 向 zone 边界 M 点的衰减；但在 zone 中心存在可注意的差异——CD-ARPES 强度在 Γ 附近最大而 OAM/BC 在 Γ 为零（源于 kagome 晶格的位点中心反演对称）；差异还来自 CD-ARPES 主要探测 $m_l=\pm 1$ 投影而 OAM 含全部 $m_l$ 贡献，模型显示 Γ 附近 $|m_l|\geq 2$ 态贡献显著（与 kagome 能带非平庸 C₃ 旋转本征值有关），补充材料给出了差异消失的条件。
  - **普适性**：方法在 hBN、单层黑磷等其他二维模型体系同样适用；并讨论了三带及以上近简并情形的推广方法，重建的 QM 能忠实反映真实 QM 极大/极小位置（即量子态在动量空间变化率的信息）。所得 QGT 可用于判定能带非线性响应与 Chern 数（Supplementary Discussion 10）。

  ## 潜在研究方向

  - **CD-ARPES 与 OAM 的非一一对应**：CD-ARPES 只投影到 $m_l=\pm 1$ 分量，OAM 需全部 $m_l$ 贡献；Γ 附近 $|m_l|\geq 2$ 态贡献显著导致系统差异，需要模型先验才能定量换算 BC，方法在 $m_l$ 成分复杂的体系中精度受限。
  - **两能带近似的适用边界**：$Q_{\mu\nu}\approx q_{\mu\nu}/\Delta E$ 要求目标能带对与其他能带充分分离；对布里渊区内多处近简并（>2 带混杂）的体系需用扩展方法，目前只验证了极值位置保真，定量精度待检验。
  - **样品适用范围**：演示限于高度二维、弱关联、镜面对称解耦自旋的体系；对强关联、强混杂、三维性显著的材料，BDW 近似公式（近邻跃迁主导等假设）与自旋解耦前提都可能失效。
  - **温度与能量分辨率**：自旋 CD-ARPES 在 78 K 进行，对能量尺度 meV 级的几何特征，热展宽与仪器分辨率的定量影响未系统评估。
  - **未解决的问题**：CD-ARPES 差异的微观判据（Supplementary Discussion 7 给出的消失条件）在真实材料中如何先验判定；QGT 重建与非线性输运/光学响应之间的定量桥梁尚未建立——这正是强场超快手段可以切入的空档。

  ## 与林赛研究的关联

  - **HHG / 强场驱动接口**：量子度量是近年提出的强场非线性光学与 HHG 中"几何贡献"（如 quantum metric nonlinear Hall effect，Science 381, 181–186, 2023）的核心量。本文给出 QM/BC 的动量分辨实测协议，可为我们课题（general-quantum-geometry-inversion）提供"几何量基线"：在同一材料（kagome 平带体系）上对比 QGT 分布与强场驱动非线性响应，检验几何-动力学反演思路。
  - **莫尔 / 平带关联**：平带超流与莫尔平带超导中量子度量的实验证据（Nature 614, 440–444, 2023）正是 QGT 物理；CoSn 的拓扑平带是干净的 kagome 对应物，其 76 ± 5 meV SOC 能隙与平带 QM 的实测数据，可作为我们莫尔体系几何分析的参照标尺。
  - **交变磁 / 自旋分辨维度**：自旋分辨 CD-ARPES 测隐藏 BC 的思路（破缺对称体系中各自旋通道几何量反号）与交变磁（altermagnet）体系的动量依赖自织构直接相关，方法可移植。
  - **阿秒 / 超快视角**：QGT 的动量分布是瞬态几何响应（强场诱导贝里曲率、光致拓扑相变）的"静态基准图"；未来可将此静态 QGT 图谱与阿秒/超快时间分辨测量结合，追踪强场驱动下几何量的实时演化。
  - **实验可行性**：ARPES + 自旋 CD-ARPES 是成熟同步辐射技术，合作门槛低于新建超快光源；可作为我们强场超快实验（HHG 谱学与太赫兹发射谱）的互补静态表征，形成"静态几何 + 动态响应"的完整证据链。

  ## 来源
  - 蒸馏自全文（deep-read）


## 研究方法（方法卡）
<!-- methods-backfill:v1 -->
**方法**：固体量子几何张量的实验测量方案（BDW 能带曲率分析 + CD-ARPES OAM/BC + CoSn 验证）

**原理**：定义准 QGT q_μν=⟨∂_μψ|(H−E_n)|∂_νψ⟩：实部 g_μν=能带 Drude 权重（BDW）、虚部 f_μν=波包轨道角动量（OAM）；两能带严格 Q=q/ΔE、多能带近似成立——把 QGT 测量转化为可实验获取的量。BDW 获取：能带二阶导 g_μν=½[⟨∂∂H⟩−∂∂E_n]，近邻跃迁主导下 trace 近似为有效 BDW g′=½[−a²(E_n−E₀)−∇²E_n]（全部可由 ARPES 数据算出）；OAM/BC 获取：自旋分辨 CD-ARPES（I_CR−I_CL 探测 m_l=±1 轨道极化纹理），除以能差 ΔE 近似 BC。验证体系：kagome TB+Kane-Mele SOC（镜面对称自旋解耦）；CoSn 实验：Sn 自熔剂法单晶 + ALS MAESTRO 高分辨 ARPES + Elettra APE-LE 自旋 CD-ARPES（双 VLEED 三分量），21×21 k 网格六阶多项式去噪求曲率，VASP-PBE 对照。

**参数表**：

| 参数 | 数值 | 出处 |
| --- | --- | --- |
| CoSn 生长 | Sn 自熔剂 Co:Sn=1:9；950 °C 保温 5 h；2–3 °C/h 缓冷至 650 °C；晶体 1×1×5 ~ 2×2×10 mm³ | §样品与实验 |
| ARPES | ALS 7.0.2 MAESTRO：R4000，LV 偏振 70/128 eV，k_z=0，7 K，真空 <4×10⁻¹¹ torr；APE-LE：DA30+双 VLEED 三分量，70 eV，78 K（76/83 eV 重复排除末态效应） | §样品与实验 |
| 二维重构 | 21×21 k_x-k_y 网格（±0.26 Å⁻¹）拟合 Dirac 带 + 六阶多项式去噪求曲率 | §样品与实验 |
| DFT | VASP-PAW PBE；截断 350 eV；13×13×10 Γ 中心；实验晶格 a=5.308(6)、c=4.237(4) Å | §样品与实验 |

**适用边界**：近邻跃迁主导条件下的 trace 近似（多近邻体系需修正）；CD-ARPES 探测 m_l=±1 轨道极化为 OAM 的近似代理；两能带比例关系在多能带中需能带分离判据。
**代表作**：本文（arXiv:2412.17809）；束线：ALS MAESTRO + Elettra APE-LE
*方法卡回补 2026-09-28*

<!-- linsai-wikilinks -->
## 关联概念

- [[2412.17809]]
- [[arpes]]
- [[强场超快]]
- [[拓扑绝缘体]]
<!-- /linsai-wikilinks -->

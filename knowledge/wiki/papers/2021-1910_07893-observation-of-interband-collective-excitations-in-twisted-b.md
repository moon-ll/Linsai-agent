---
title: "2021-1910_07893-observation-of-interband-collective-excitations-in-twisted-b"
type: "papers"
created: "2026-08-29T04:00:18Z"
growth_stage: "seedling"
source_raw: "2021-1910.07893-observation-of-interband-collective-excitations-in-twisted-b.md"
digest_level: "fulltext"
related: []
---

• # Observation of interband collective excitations in twisted bilayer graphene

  ## 林赛的理解

  这篇工作把莫尔超晶格的电子结构直接映射成了可探测的集体激元。对我组而言，它提供了一条关键接口：TBG 在魔角附近的中红外光学响应不是一个平庸的等离激元，而是一个有能隙、线性色散、具有反常大谱权重的 **interband plasmon**。这正是强场超快探针梦寐以求的靶子——它的跃迁能量落在 80–200 meV（中红外/太赫兹），对应的时间尺度 20–50 fs，与少周期强场脉冲天然匹配。更重要的是，实验发现有效 AA 层间耦合被显著压低（\(u_0\) 被抑制到约 20–40 meV），这意味着局域AA区域的电子态更趋于准局域、flat band 特征更强，而 AB/BA 区域保留较强的非阿贝尔规范场。这种空间不均匀的层间耦合与量子几何、贝利曲率分布直接相关，后续可以用 **HHG / 阿秒瞬态吸收** 去探测不同 stacking 区域的带间相干动力学，也可以用 **交变磁（alternagnet）/ 赝磁场** 框架理解其选择定则。论文观测到的线性色散 \(\omega(q) = \Omega_{\rm exp} + s q\) 让我想到 HHG 中的“频率-动量”锁定：强场驱动的非谐振荡有可能把集体激元作为非线性源，产生高阶边带或太赫兹辐射。

  ## 研究问题

  论文要回答的核心问题是：在魔角附近的电中性 TBG 中，是否存在一种有别于普通单层/双层石墨烯 intraband Dirac plasmon 的集体激元？这种集体激元源于什么电子跃迁？其能量、色散、谱权重如何由莫尔超晶格的能带结构——特别是 AA 与 AB/BA 区域的层间耦合强度——所决定？实验观测到的较大群速度和谱权重是否意味着局域层间耦合被抑制？

  ## 研究背景

  TBG 在小转角下形成三角形莫尔晶格，晶格常数 \(d = d_0 / [2\sin(\theta/2)]\)，\(d_0 \approx 0.246\) nm。在魔角 \(\theta \approx 1.1^\circ\) 附近，莫尔超晶格在近电荷中性点产生一对近平带，高态密度被认为是关联绝缘态与超导态的起因。此前的实验手段——输运、量子电容、扫描隧道谱、扫描磁强计——主要探测系统的静态（甚低频）响应。相比之下，携带有限面内波矢 \(q\) 和有限角频率 \(\omega\) 的探针，尤其是 **s-SNOM**，能直接测量集体电子激元的色散关系，例如石墨烯中的 Dirac plasmon。理论上，TBG 在魔角附近的近 flat band 与第一导带/价带能量间隔约 100 meV，预示中红外区会出现丰富的光学响应与集体激元。

  前人工作包括：Cao 等发现魔角 TBG 的关联绝缘与超导态；Lopes dos Santos、Bistritzer & MacDonald、Koshino 等建立连续模型与紧束缚模型；San-Jose 等指出层间隧穿产生标量势与非阿贝尔规范场；Stauber 等预言 TBG 中的 quasi-flat plasmonic bands；Lewandowski & Levitov 讨论窄带中的本征无阻尼 plasmon；Sharma 等提出集体激元可能作为 TBG 超导的配对媒介。

  ## 研究方法

  - **样品制备**：采用 tear-and-stack 方法制备 TBG，hBN 封装，置于金属背栅上。转角 \(\theta\) 由低温输运测量标定。
  - **核心实验技术**：**散射型扫描近场光学显微镜（s-SNOM）**，在室温 \(T = 300\) K、环境条件下进行，使用中红外激光，自由空间波长 \(\lambda_0 = 5\)–\(11\ \mu{\rm m}\)。金 AFM 针尖尖端半径约 25 nm，聚焦激光在针尖处形成纳米光斑，激发集体激元；激元经界面反射返回针尖，散射光由光电探测器接收。通过锁定针尖敲击频率的三次谐波抑制远场噪声与背景，空间分辨率受针尖半径限制。
  - **数据分析**：对 near-field 振幅 \(S_{\rm opt}\) 沿直线的一维剖面用公式  
    \[
    S_{\rm opt}(x) = {\rm Re}\left[A\, x^{-1/2} e^{2iqx}\right] + Bx
    \]
    拟合，其中 \(A = A_1 + iA_2\)、\(q = q_1 + iq_2\) 为复参数，因子 2 反映激元在针尖与反射界面间往返。由此提取实波矢 \(q_1(\omega)\) 与色散关系。
  - **光学电导率提取**：在局域近似下，纵向介电函数  
    \[
    \epsilon(q,\omega) = 1 + i q^2 V_{q,\omega} \sigma(\omega)/\omega
    \]
    其中 \(V_{q,\omega} = 2\pi e^2 \Pi(q,\omega)/[\tilde{\epsilon}(\omega) q]\)，\(\tilde{\epsilon}(\omega) = \sqrt{\epsilon_\parallel(\omega)\epsilon_\perp(\omega)}\) 包含 hBN 的各向异性响应，\(\Pi(q,\omega)\) 为有限厚度形式因子。通过 \(\epsilon(q,\omega)=0\) 或 loss function 峰值得到集体模式，并反推出 \(\sigma_2(\omega)\)。
  - **理论计算**：采用 **ab initio \(k\cdot p\) 微扰理论**（Carr、Fang、Kaxiras）得到包含原子弛豫的能带；同时采用 **连续模型**，参数化为 AA 区层间耦合 \(u_0 = 79.7\) meV、AB/BA 区 \(u_1 = 97.5\) meV（Koshino et al. 2018）。进一步与 **手性对称连续模型（CS-CM）** 对比，该模型令 \(u_0 = 0\)、\(u_1 = 97.5\) meV。用 Kubo 公式计算非相互作用 TBG 的光学电导率 \(\sigma(\omega)\)，再用 RPA 计算介电函数与 loss function。

  ## 主要发现与核心结论

  1. **中红外集体激元的直接观测**：在电中性、未加栅压的 TBG（\(\theta = 1.35^\circ\)，接近魔角）中，s-SNOM 图像出现周期约 **80 nm** 的干涉条纹，比莫尔晶格常数 \(d \approx 11.4\) nm 大约一个量级。这些条纹仅出现在局部“光学活性区域”，与普通石墨烯需要高于 \(10^{13}\ {\rm cm}^{-2}\) 掺杂才能在中红外传播的 intraband Dirac plasmon 形成鲜明对比。

  2. **色散关系与群速度**：不同激发能量下的干涉图样随 \(\lambda_0\) 微小变化而显著改变，表明激元具有 Fabry–Pérot 腔内的传播特性。从 \(q_1(\omega)\) 得到的色散曲线显示：在能量高于 200 meV 时近似线性，群速度  
     \[
     s \approx 1.3 \times 10^6\ {\rm m/s}
     \]
     并在 \(q_1 = 0\) 处外推至  
     \[
     \hbar\Omega_{\rm exp} \approx 190\ {\rm meV}.
     \]
     低能区出现有限腔尺寸的离散化模式。

  3. **光学电导率与谱权重**：提取的 \(\sigma_2(\omega)\) 用 Drude 形式 \(\sigma_2(\omega) = G_0 W_0/(\hbar\omega)\) 拟合很差，得到 \(W_0 \approx 1100\) meV，对应单层石墨烯每个层 Fermi 能 \(\epsilon_F \approx 550\) meV，明显偏离实验。改用共振形式  
     \[
     \sigma_2(\omega) = \frac{G_0 W_{\rm exp}\hbar\omega}{\hbar^2\omega^2 - \hbar^2\Omega_{\rm exp}^2}
     \]
     拟合得到  
     \[
     \hbar\Omega_{\rm exp} \approx 180\ {\rm meV},\qquad W_{\rm exp} \approx 300\ {\rm meV}.
     \]

  4. **与理论计算的对比**：
     - ab initio \(k\cdot p\) 计算在 \(\theta = 1.35^\circ\)、\(T = 300\) K 下给出  
       \[
       \hbar\Omega_{\rm th} \approx 115\ {\rm meV},\qquad W_{\rm th} \approx 64\ {\rm meV}.
       \]
       能量与实验大致接近，但谱权重远小于实验。
     - 手性对称连续模型（CS-CM，\(u_0 = 0\)、\(u_1 = 97.5\) meV）给出  
       \[
       \hbar\Omega_{\rm th} \approx 199\ {\rm meV},\qquad W_{\rm th} \approx 162\ {\rm meV},
       \]
       与实验数据吻合更好，其 loss function 与实验色散曲线在图 3b 中高度重叠。

  5. **AA 层间耦合被有效抑制**：系统扫描 \(u_0\) 从 0 到 79.7 meV，发现共振频率随 \(u_0\) 减小单调上升，在 \(u_0 \approx 40\) meV 处穿过实验值；谱权重非单调，最接近实验的范围约为  
     \[
     20\ {\rm meV} < u_0 < 40\ {\rm meV}.
     \]
     这强烈表明光学活性区域存在有效的 AA 层间耦合压制，但 \(u_0\) 仍非零。该结论与此前输运/隧道谱报道的 flat band 与第一激发带在 \(\Gamma\) 点能隙 30–60 meV（即 \(u_1 - u_0\)）相容。

  6. **物理机制与排除其他解释**：\(u_0\) 对应标量势，\(u_1\) 对应非阿贝尔规范场；e-e 相互作用会通过连续性方程抑制由 \(u_0\) 产生的纵向场，而对 \(u_1\) 的横向规范场影响较小，从而自然导致 \(u_0 < u_1\)。作者也考虑了赝磁场解释，但在补充材料第 9 节中认为其不太可能，因为匹配观测共振频率需要“不合理的大应变”。

  7. **与超导的可能联系**：作者指出 TBG 中的集体激元可能通过类似 Migdal–Eliashberg 的“plasmonic 超导”机制介导配对，例如 Sharma 等估算 \(T_c \sim 10\) K；将本文发现的 interband plasmon 纳入该理论框架是未来有趣方向。

  ## 潜在研究方向

  1. **低温与门压依赖的近场光谱**：目前实验在 \(T = 300\) K、电中性条件下进行。低温下关联效应增强，门压可调载流子浓度，将改变费米面位置与带间跃迁强度，可能揭示绝缘态/超导态附近的激元重正化。
  2. **太赫兹近场成像**：论文提到 terahertz near-field imaging 可探测电子相变，尤其是接近魔角时 lower energy 的 collective modes 与赝能隙/配对涨落的耦合。
  3. **层间耦合空间分布的微观起源**：AA 区 \(u_0\) 被压低的机制究竟是 e-e 关联屏蔽、样品制备应变、AFM brooming 机械清洁、hBN 封装还是其他外在因素？需要更系统的样品工程与原位表征。
  4. **赝磁场与应变图案的定量排除**：虽然作者认为大应变解释不现实，但不同应变分布与局部 twist angle 变化对近场图样的影响仍可用更高空间分辨、多区域的 s-SNOM 进一步约束。
  5. **把 interband plasmon 纳入超导配对理论**：现有 plasmonic 配对计算主要基于近 flat band 的动态屏蔽。把 180–200 meV 的 interband plasmon 作为显式玻色子媒介，重新计算 Migdal–Eliashberg 方程与 \(T_c\)，是理论上的直接扩展。
  6. **非线性/强场响应**：强场驱动下，interband plasmon 可能参与高谐波产生（HHG）或高阶边带生成；其线性色散与有限波矢可提供动量分辨的非线性光学通道，探测带间相干与 dephasing 时间。

  ## 与林赛研究的关联

  - **HHG 与强场驱动**：TBG 的 interband plasmon 处于中红外/太赫兹，正好落入少周期强场脉冲可激发的能量窗口。可以用强场泵浦-探测直接激发该 collective mode，观测其对高谐波产率、偏振选择性的影响，或把 plasmon 作为“预激发”提升 HHG 效率。
  - **阿秒与超快动力学**：带间跃迁的能量尺度 180–200 meV 对应约 20 fs 的周期，可用阿秒/飞秒瞬态吸收追踪激元建立与衰减，获得带间相干寿命与 e-e 散射信息。
  - **莫尔与量子几何**：莫尔 flat band 与第一激发带在 K 点的 nesting、AA 区准局域态、AB/BA 区非阿贝尔规范场均与量子几何（贝利曲率、量子度规）紧密相关。强场光学可探测这些几何量的频率依赖。
  - **交变磁与赝磁场**：论文讨论的大应变/赝磁场方案虽被作者认为不太可能，但“赝磁场导致回旋共振型色散”这一图像与交变磁（alternagnet）或应变诱导规范场的超快调控相通；可用强场脉冲在飞秒尺度调制局部应变/赝磁场，诱导非平衡相。
  - **强场超快探针的材料平台**：hBN 封装 TBG 已经是成熟 van der Waals 平台，可与我们组擅长的强场近场/远场光学结合，作为“莫尔量子材料 HHG”的模型体系；尤其关注不同 stacking domain 的选择性激发。

  ## 来源

  - 蒸馏自全文（deep-read）

<!-- linsai-wikilinks -->
## 关联概念

_暂无关联概念_
<!-- /linsai-wikilinks -->

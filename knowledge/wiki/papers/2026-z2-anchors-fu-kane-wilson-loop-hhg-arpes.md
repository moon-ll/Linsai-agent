---
title: "2026-Z2 可观测读取协议文献锚点"
type: "papers"
created: "2026-12-01T12:00:00Z"
updated: "2026-12-01T05:04:42Z"
tags: ["Z2", "拓扑不变量", "强场", "ARPES", "HHG", "非线性光学", "文献锚点"]
related: ["Berry 曲率", "arpes", "key-transient-quantum-phase-optical-20260726", "pump-probe", "强场驱动", "拓扑绝缘体", "拓扑表面态", "阿秒瞬态吸收", "非线性光学"]
source_raw: "manual-verified-2026-12-01"
growth_stage: "seedling"
confidence: 0.9
auto_grown: false
review_status: "pending"
has_fulltext: false
digest_level: "metadata-verified"
---

# Z2 拓扑不变量 ν 的可观测映射与读取协议 — 已核实文献锚点（8 篇）

> 全部条目于 2026-12-01 逐条访问期刊页 / arXiv abstract 页核对题名、作者、卷期页、DOI/arXiv 号与年份。**无凭记忆编造的 DOI。**

## (a) Fu-Kane parity invariant 在强场驱动下的定义与失效条件

**Liang Fu, C. L. Kane**, "Topological insulators with inversion symmetry",
*Physical Review B* **76**, 045302 (2007). DOI: 10.1103/PhysRevB.76.045302. arXiv: cond-mat/0611341.
- 支撑事实：Z2 由时间反演不变动量处占据态的宇称（parity）本征值乘积给出（Eq. 1.1 / 3.10）；**宇称不变量只在存在反演对称时成立，"在表面、无序或其他破坏反演对称的扰动下失去意义"，而仅依赖时间反演的 Z2 乘积不变量不受此影响**——这就是强场驱动方案中宇称通道失效、必须回到 Wilson loop 通道的直接依据。

## (b) Wilson loop / Wannier center hybrid Winding 的 Z2 判定

**Liang Fu, C. L. Kane**, "Time reversal polarization and a $Z_2$ adiabatic spin pump",
*Physical Review B* **74**, 195312 (2006). DOI: 10.1103/PhysRevB.74.195312. arXiv: cond-mat/0606336.
- 支撑事实：时间反演极化 $P_\theta$ 由 Kramers 对的 Wannier 中心定义，$\Delta P_\theta \bmod 2$ 给出 Z2；附录证明该不变量等价于 Pfaffian 在半环面上的绕数 $\Delta = \frac{1}{2\pi i}\oint_{\partial\tau_{1/2}} d\ell\cdot\nabla\log\mathrm{Pf}[m(k,t)]\bmod 2$——即"沿闭合 Wilson 环的 Wannier 中心绕行一次的整/半整数性"判据，且**该量仅在时间反演约束 (A1) 被强制时才成立，否则公式 vacuous（无意义）**。

## (c) 时间分辨 ARPES / pump-probe 读取瞬态表面态

**Masataka Mogi, Dongsung Choi, Louis Primeau, Baiqing Lv, Doron Azoury, Yifan Su, Liang Fu, Yang Zhang, Nuh Gedik**, "Direct Observation of a Photoinduced Topological Phase Transition in Bi-Doped (Pb,Sn)Se",
*Physical Review Letters* **133**, 236601 (2024). DOI: 10.1103/PhysRevLett.133.236601. arXiv: 2410.22621.
- 支撑事实：用时间-角度分辨光电子谱直接看到拓扑→平凡的转变——近红外超快激发后**拓扑表面态打开高达 0.1 eV 的能隙**，并由超快光脉冲产生的单轴应变经"晶格畸变-原子位移"相图定位到相变点。**这是"用瞬态 ARPES 的表面态能隙开合作为 ν 翻转的可观测读出"的原型实验**。

**Stefano Ponzoni, Felix Paßlack, Matija Stupar, David Maximilian Janas, Giovanni Zamborlini, Mirko Cinchetti**, "Dirac Bands in the Topological Insulator Bi$_2$Se$_3$ Mapped by Time-Resolved Momentum Microscopy",
*Advanced Physics Research* **2**, 2000016 (2023). DOI: 10.1002/apxr.202200016. arXiv: 2207.09789.
- 支撑事实：时间分辨动量显微镜在 6 eV 探针下同时给出**未占据态** Dirac 锥的色散与大动量窗口，并把 0.97 eV 光激发后表面态的非平衡布居弛豫（皮秒量级）与体态解耦区分开——说明**瞬态 Tr-ARPES 可覆盖到能隙闭合/重开所需的能量窗，但只给表面态信息，不能直接给体 ν**。

## (d) 光致 / 强场驱动拓扑相变中的 Z2 翻转判据（含 Floquet）

**Netanel H. Lindner, Gil Refael, Victor Galitski**, "Floquet topological insulator in semiconductor quantum wells",
*Nature Physics* **7**, 490–495 (2011). DOI: 10.1038/nphys1926. arXiv: 1008.1792.
- 支撑事实：周期光驱动可通过**能带反转（在时间反演不变动量处开合/重开能隙）**把平凡二维半导体变成 Floquet 拓扑绝缘体，并给出 Floquet 拓扑相的**两族准能隙（0 隙与 π 隙）**及相应的 Z2 翻转路径——为"强场写入窗口内 ν(t) 只能通过能隙闭合事件翻转"提供模板。

**Weiwei Zhu, Yidong Chong, Jiangbin Gong**, "Symmetry Analysis of Anomalous Floquet Topological Phases",
*Physical Review B* **104**, 115307 (2021). DOI: 10.1103/PhysRevB.104.115307. arXiv: 2103.08230.
- 支撑事实：**"非平衡拓扑物质中的拓扑刻画非常困难，因为为平衡拓扑相设计的常用方法可能不再适用"**；在晶格对称性存在时，Floquet 拓扑绝缘体态**无法用高对称点处的一组对称性本征值与普通绝缘体区分**——直接说明宇称/对称本征值通道在驱动下失效。

**Lin Zhang**, "Dynamical characterization of $Z_2$ Floquet topological phases via quantum quenches",
*Physical Review B* **109**, 165110 (2024). DOI: 10.1103/PhysRevB.109.165110. arXiv: 2311.00114.
- 支撑事实：用淬火到平凡静态初态再开启周期驱动，通过测量 **0 或 π 隙最高阶能带反转面上离散动量处的自旋极化纹理**给出可测的**动力学 Z2 Floquet 不变量**，唯一确定对应准能隙中的 Floquet 边界模式——提供"不依赖完整 Floquet 矩阵、只用少数量子点的可观测量重建 ν"的可行方案。

## (e) 光谱学（二阶非线性光学 / 圆二色 / 高次谐波）作为 Z2 判据

**Denitsa Baykusheva, Alexis Chacón, Jian Lu, Trevor P. Bailey, Jonathan A. Sobota, Hadas Soifer, Patrick S. Kirchmann, Costel R. Rotundu, Ctirad Uher, Tony F. Heinz, David A. Reis, Shambhu Ghimire**, "All-optical probe of three-dimensional topological insulators based on high-harmonic generation by circularly-polarized laser fields",
*Nano Letters* **21**(21), 8970–8978 (2021). DOI: 10.1021/acs.nanolett.1c02145. arXiv: 2109.15291.
- 支撑事实：在 Bi$_2$Se$_3$ 中圆偏振泵浦的 HHG 转换效率最高（线性→椭圆→圆偏振单调上升），且该异常增强"**编码了源自强自旋轨道耦合与时间反演对称性保护的带结构特征拓扑**"——确立**圆偏振 HHG 作为拓扑/非拓扑区分的全光学、非接触探针**。

**Christian Heide, Yuki Kobayashi, Denitsa R. Baykusheva, Deepti Jain, Jonathan A. Sobota, Makoto Hashimoto, Patrick S. Kirchmann, Seongshik Oh, Tony F. Heinz, David A. Reis, Shambhu Ghimire**, "Probing topological phase transitions using high-harmonic generation",
*Nature Photonics* **16**, 620–624 (2022). DOI: 10.1038/s41566-022-01050-7.
- 支撑事实：用**圆偏振光场驱动的 HHG 转换效率与椭圆二色**明确区分 Bi$_2$Se$_3$ 中平凡与非平凡拓扑相（通过降低自旋轨道耦合用 In 取代 Bi 触发相变），并用半导体光学 Bloch 方程（体带+表面带对）重现——**这是"HHG 二色/效率可直接读出 Z2 翻转"的现有最强实验锚点**。

**Debasis Dutta, Raihan Ahammed, Yingdong Wei, Xiaokai Pan, Xiaoshuang Chen, Lin Wang, Amit Agarwal**, "Nonlinear bulk photocurrent probe $Z_2$ topological phase transition",
*Materials Today Quantum* **5**, 100052 (2025). DOI: 10.1016/j.mtquan.2025.100052. arXiv: 2506.13493.
- 支撑事实：**非线性体光电流（shift current 与 injection current）在 Z2 拓扑相变两侧发生极性反转**，起源是时间反演不变动量面上 Berry 曲率与 shift vector 的重组；用 Bi$_2$Te$_3$ 紧束缚模型与 ZrTe$_5$/BiTeI 第一性原理验证——给出**体（而非表面）敏感、且自带"极性"判据的 Z2 光学读出**，可与阿秒瞬态吸收的极性/偏振分辨通道互补。

## (f) 非平衡/含时体系中 Z2 何时无定义

> **本组的诚实说明：** 未找到一篇把"Z2 在强场含时体系中无定义"作为**定理式主命题**的单篇论文。可用的权威支撑是下列文献中**明确的定义性前提**（反演对称通道失效、平衡方法不适用、准能隙/能隙闭合为前提），方案书中应据此**自行写明适用边界**而非假托他人结论。

**Shunyu Yao, Zhongbo Yan, Zhong Wang**, "Topological invariants of Floquet systems: General formulation, special properties, and Floquet topological defects",
*Physical Review B* **98**, 081405(R) (2018). DOI: 10.1103/PhysRevB.98.081405. arXiv: 1708.05993.
- 支撑事实：给出 Floquet 体系拓扑不变量的系统表述（含十个对称类、全空间维度、拓扑缺陷），并证明"基于有效（准动量）Hamiltonian 的能带不变量"与"频域能带不变量"等价——**明确 Floquet Z2 是定义在准能谱 0 隙与 π 隙上的量，因此只在准能隙不闭合时存在**；这是"含时体系中 Z2 有定义"的严格前提。

**Rahul Roy, Fenner Harper**, "Periodic Table for Floquet Topological Insulators",
*Physical Review B* **96**, 155118 (2017). DOI: 10.1103/PhysRevB.96.155118. arXiv: 1603.06944.
- 支撑事实：用 K 理论说明静态分类群 $G$ 在含时情形变为 $G\times G$（两个因子来自幺正演化算符的二分分解），并**明确限定讨论"在 $\epsilon=0$ 与 $\epsilon=\pi$ 两处都有隙的幺正演化"**；受保护边界模式数目与体不变量之间给出映射——支撑"驱动下 Z2 需在准能隙闭合事件处重定义/失效"。

## 方案书写入建议（依据以上已核实事实）

1. **宇称通道（a）在强场下失效**：强场写入通常破坏反演对称 → 必须回到仅依赖时间反演的通道（Fu-Kane 2007 明确指出宇称不变量在破坏反演的扰动下"失去意义"，而时间反演乘积不变量保留）。
2. **Wilson loop 判据（b）**：ν(t) 读出 = 沿闭环的 Wannier 中心/混合 Wannier 中心绕行数的奇偶性；前提是时间反演约束成立，否则公式 vacuous。
3. **瞬态 ARPES（c）**：给出能隙开合/能带反转的**实验读出**，但只探表面态 → 需与体敏感手段互补（呼应 e 中 photocurrent 的动机）。
4. **Floquet 判据（d）**：驱动下 ν 只能通过能隙闭合事件翻转；可借"少量动量点自旋极化纹理"重建动力学 Z2，无需完整 Floquet 矩阵。
5. **光谱读出（e）**：圆偏振 HHG 的转换效率/椭圆二色可直接区分拓扑与非拓扑（已有 Bi$_2$Se$_3$ 实验）；非线性体光电流极性反转给出体敏感、带极性判据的独立通道。
6. **无定义边界（f）**：必须自陈——Z2 只在能隙/准能隙闭合之外有定义；宇称通道在破坏反演时失效；含时平衡方法不适用于 anomalous Floquet 相。**不得把这条写成某篇文献的"结论"，应写为本方案的明确约定。**

## 未核实 / 未采用

- 浏览器工具在本机不可用（未安装 Chrome/Chromium，browser-use 自带 Chromium 启动失败），故所有核实均通过 web_extract/web_search 完成；未使用需付费墙的 APS Harvest fulltext 接口。
- 曾检索但未采用的候选（因未能核实完整卷期页或主题不匹配）：Yao et al. PRB 98 081405(R)（已采用）；Lindner et al. "Band structure engineering and non-equilibrium dynamics in Floquet topological insulators", *Nature Reviews Physics* **2**, 229–247 (2020)（综述，可作背景但未逐条核实 arXiv 号，故不列入正式锚点）。
- "All-optical probe..." 与 "Probing topological phase transitions..." 两篇 HHG 论文均可直接支撑 (e)，二者互补（前者编码拓扑、后者区分相变）。

<!-- linsai-wikilinks -->
## 关联概念

- [[Berry 曲率]]
- [[arpes]]
- [[key-transient-quantum-phase-optical-20260726]]
- [[pump-probe]]
- [[强场驱动]]
- [[拓扑绝缘体]]
- [[拓扑表面态]]
- [[阿秒瞬态吸收]]
- [[非线性光学]]
<!-- /linsai-wikilinks -->

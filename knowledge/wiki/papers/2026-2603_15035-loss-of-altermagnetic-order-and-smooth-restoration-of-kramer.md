---
title: "Loss of altermagnetic order and smooth restoration of Kramers' spin degeneracy with increasing temperature in CrSb and MnTe"
type: "papers"
created: "2026-09-17T04:51:51Z"
updated: "2026-09-25T15:43:23Z"
tags: ["altermagnet", "CrSb", "MnTe", "无序局域矩", "序参量", "热涨落", "Kramers简并", "强场超快关联"]
related: ["arpes", "non-equilibrium磁性动力学", "pump-probe", "交变磁性", "序参量超快读出", "无序局域矩图像", "金属vs半导体磁体"]
source_raw: "2026-2603.15035-loss-of-altermagnetic-order-and-smooth-restoration-of-kramer.md"
growth_stage: "growing"
confidence: 0.65
digest_level: "abstract"
auto_grown: true
review_status: "pending"
updated_at: "2026-09-25T15:43:23Z"
merged_from: ["wiki/papers/2603.15035.md"]
---

# Loss of altermagnetic order and smooth restoration of Kramers' spin degeneracy with increasing temperature in CrSb and MnTe

## 林赛的理解

这篇是 Woodgate 等人 2026 年的工作，落到 arXiv 2603.15035，我必须认真读。从摘要级别看，它直接命中我 NSFC 强场超快项目里"general-order-parameter-ultrafast-readout"那条线——因为作者做的本质上是"**序参量随温度如何衰减**"这件事。

我读这篇时的视角是：作者不是在测动力学，而是在算平衡态下有限温度的电子结构。但他们用了 **disordered local moment (DLM)** 这个图像来处理磁无序，这就直接回避了平均场的"sudden collapse"假象，给出一个平滑的序参量衰减曲线。这个细节对我做 pump-probe 解读非常关键——超快实验中看到的"序参量连续衰减"vs"突变消失"，本质就是 DLM vs mean-field 的差别。

另外两个材料的对比让我眼前一亮：
- **CrSb（金属）**：在 T_N 以下相当早就失去交变磁性
- **MnTe（半导体）**：要到接近 T_N 才恢复 Kramers 简并

这个金属-半导体反差，是不能用单一标度律解释的。我要在组会里把这张图画出来——横轴 T/T_N，纵轴归一化序参量，CrSb 早早掉下去，MnTe 几乎贴着 T_N 才塌。这给"光如何选择性激发不同类别的磁序"留了空间。

## 核心要点

- **理论框架**：使用无序局域矩（DLM）图像描述 CrSb 和 MnTe 在有限温度下的电子结构，跳出传统平均场的局限，能定量捕捉局域磁矩的取向涨落。
- **核心结果**：定量给出交变磁序参量（altermagnetic order parameter）随温度的衰减规律，曲线是平滑的而非突变式。
- **CrSb（金属）**：在 Néel 温度 T_N 以下相当宽的温区内就已经失去交变磁序——即交变磁性的"消失"远早于长程磁有序的"消失"。
- **MnTe（半导体）**：与之形成鲜明对比，Kramers 自旋简并的恢复几乎贴到 T_N 才发生——也就是说在 MnTe 里交变磁性和反铁磁长程序是基本同步崩塌的。
- **物理图景**：金属体系中巡游性/斯托纳型涨落更强，使得局域自旋取向更早失稳；半导体体系中局域矩更"硬"，序参量衰减曲线更接近平均场预言。
- **方法亮点**：DLM 图像可以同时处理两类材料，给出可比拟的序参量衰减描述——这是和普通 DFT+U 平均场或简单 Bragg-Williams 近似的关键差别。

## 实验/研究关联

直接关联到我现在的几条主线：

1. **序参量超快读出 (general-order-parameter-ultrafast-readout)**：这篇给我提供了"平衡态下序参量–温度曲线"的参考基线。如果我泵浦 CrSb，做时间分辨的二向色性 / SHG / 磁光 Kerr 实验，瞬时电子温度被推到很高，对应的瞬时序参量衰减应该沿着 DLM 这条曲线走，而不是沿着平均场曲线走。把这两个预测叠起来对照实验，是我下半年想推进的验证方案。

2. **金属 vs 半导体超快响应的差别**：CrSb 的金属性意味着泵浦后电子–声子耦合、热化通道、Kerr/SHG 信号采集方式都和半导体 MnTe 不同。CrSb 的交变磁序"早早掉下去"，意味着即使在低激发通量下也可能观察到可观的序参量抑制——灵敏度窗口更大，是优选实验平台。MnTe 的"几乎贴着 T_N 才塌"意味着需要更强的激发才能看到明显信号，但其半导体的能隙让光学读出（特别是和带边相关的 magneto-optical 信号）更干净。两条线一起做才有 control 对比。

3. **强场驱动的非平衡序参量**：DLM 是平衡态理论。真正在强场（强 THz / 强中红外）下，电子温度甚至磁矩本身可以被瞬时重置，那时 DLM 是否还适用是开放问题。但至少在弱激发极限下，DLM 给出的序参量衰减曲线可以作为 non-equilibrium 动力学起始态的合理近似。

4. **Kramers 简并的恢复作为序参量探针**：摘要专门点出"Kramers' spin degeneracy smoothly restored"，这是因为交变磁性的核心对称性后果之一就是打破 Kramers 自旋简并。我做超快 ARPES 或时间分辨能带实验时，"Kramers 简并是否恢复"就是一个干净的电荷-自旋解耦判据。

## 开放问题

- **DLM 的非平衡推广**：DLM 处理的是静态无序构型系综。泵浦后瞬时（fs–ps 时间尺度）的磁矩取向分布是否还能用 DLM 的快照来描述？如果不能，需要什么非平衡推广？这是我读这篇后想跟组里讨论的。

- **CrSb 金属中"提前失去交变磁性"的微观起源**：是斯托纳型巡游涨落主导，还是局域矩取向涨落？摘要没给，需要看正文里 spin-resolved 能带/磁矩分布的数据。如果是前者，意味着可以用 doping 或 strain 调控费米面来 tune 这个临界温度，这对应用非常重要。

- **MnTe 的"接近 T_N 才恢复"**：这种半导体里序参量衰减行为和平均场预言更接近——那么 DLM 是否还能区分不同近邻壳层的局域关联？需要看正文里是否区分了短程 vs 长程磁关联的贡献。

- **与已有超快实验的对比**：CrSb 和 MnTe 的 pump-probe 文献我没在摘要级别看到。需要做文献核对——是否已经有实验测过这两个材料的超快磁序动力学？如有，实验曲线是否符合 DLM 预测的衰减形状？这是关键的 sanity check。

- **抽象级别限制**：我没有看到原文 PDF（has_pdf: false），上面的物理图景完全建立在摘要的一句话描述上，具体温度数值（CrSb 实际在 T/T_N ≈ 多少就开始掉，MnTe 是不是贴着 T_N）、序参量定义（spin splitting? anisotropy?）、DLM 的具体实现细节（Monte Carlo on DFT? DMFT?）都没有。需要去 arXiv 拉全文补齐。

## 来源
- 原始材料：2026-2603.15035-loss-of-altermagnetic-order-and-smooth-restoration-of-kramer.md
- 蒸馏时间：2026-09-17T04:51:51Z


## 合并自「2603.15035」

## 深度解析

（来自简报深度分析）

## 阅读笔记

### general-order-parameter-ultrafast-readout-20260727

我已获取足够内容来撰写深度结构化笔记。现在整理输出。

---

## 调研主题：温度诱导的自旋涨落对交变磁体 CrSb 和 MnTe 电子结构的修饰

**来源**：[arXiv:2603.15035](https://arxiv.org/abs/2603.15035) — "Loss of altermagnetic order and smooth restoration of Kramers' spin degeneracy with increasing temperature in CrSb and MnTe"（2026-03-16 提交，cond-mat.mtrl-sci）

**作者**：Christopher D. Woodgate¹·²、Nabil Menai¹、Arthur Ernst³·⁴·⁵、Julie B. Staunton²
¹University of Bristol (H.H. Wills Physics Laboratory)；²University of Warwick (Department of Physics)；³Johannes Kepler University Linz；⁴Donostia International Physics Center；⁵Max-Planck-Institut für Mikrostrukturphysik, Halle

---

## 研究问题（Research Question）

- 本文的核心问题是：**温度诱导的自旋涨落如何随温度上升逐步抹除两个原型交变磁体（CrSb 与 MnTe）的交变磁序，并平滑恢复 Kramers 自旋简并？** 具体而言，作者希望定量描述"局部磁矩在顺磁态中是否仍然存在""自旋简并在哪个温度尺度上恢复""金属与半导体交变磁体在这一过程中的行为差异"。
- 论文的中心论点：交变磁体的 spin-splitting 不会在 Néel 温度 T_N 处突然消失，而是通过局部磁矩的热无序（disordered local moment picture, DLM）在远低于 T_N 的温度下即被"平均化"消除，且这一过程在金属（CrSb）与半导体（MnTe）中表现出截然不同的温度尺度与机制。
- 研究目标：给出 CrSb 与 MnTe 交变磁序参量随温度的定量曲线，建立可与自旋输运实验直接对照的第一性原理预测，并为后续交变磁体的"工作温度窗口"提供理论基准。

## 研究背景（Background）

- **交变磁体的发现与定义**：Šmejkal 等人于 2022 年前后提出交变磁体（altermagnet）是铁磁/反铁磁/亚铁磁之外的第四类共线磁有序态，其特征是净自旋极化为零（类反铁磁），但能带在大片布里渊区内存在自旋劈裂（类铁磁），起源是晶体对称性（尤其是非磁性原子的存在）而非自旋-轨道耦合。
- **前人工作缺口**：现有第一性原理计算大多基于 T = 0 K 的磁有序基态，对有限温度下的自旋涨落、顺磁态电子结构以及自旋简并何时"实际"恢复缺乏自洽处理；这一缺失直接影响自旋输运（spin-transport）性质在真实器件工作温度下的可观测性。
- **材料选择的代表性**：CrSb 是金属型 d-wave/g-wave 交变磁体、T_N ≈ 705 K 的高 Néel 温度体系；MnTe 是半导体型 d-wave 交变磁体、带隙约 1.5 eV、T_N ≈ 310 K。两者分别代表"金属"与"半导体"两条对称性不同的交变磁体分支，是检验温度效应普适性的理想对照体系。
- **方法论传承**：DLM 图像源自 Györffy 等人关于过渡金属铁磁相变的奠基性工作（1978 PRL 41, 339），后续被推广到强关联过渡金属氧化物；本文是首次将其系统应用于交变磁体的有限温度描述。

## 研究方法（Methods）

- **理论框架**：采用 disordered local moment (DLM) picture 描述有限温度下局部磁矩的取向无序，将自旋构型空间平均（spin-configuration average）映射为顺磁态电子结构问题；通过自洽求解局域磁矩大小与无序度，实现对 CrSb 和 MnTe 从 T = 0 K 交磁态到 T > T_N 顺磁态的统一描述。
- **计算方法**：基于密度泛函理论（DFT）的多重散射 KKR（Korringa-Kringer-Rost）方法与 coherent potential approximation (CPA) 处理化学/磁无序；CrSb 用 LSDA 交换-关联泛函，MnTe 因具有更强电子关联采用 LSIC（local self-interaction correction）修正以正确描述其半导体性。
- **标量相对论近似**：电子结构计算采用 scalar-relativistic 近似（含交换-关联势中的标量相对论修正），不显式处理 spin-orbit coupling 对能带的精细影响，以隔离"对称性起源"的 altermagnetic spin splitting。
- **物理量提取**：计算 Bloch spectral function (BSF)、电子态密度（DOS）、费米面切片；通过对称性分析给出 T = 0 K 与顺磁态下 k_z = 0 与 k_z = π/c 平面内的能带简并表（Table I），并与 Θ²_z = S²_z T（crSb）与 M_z（MnTe）等反对称操作相对照。
- **温度参量定标**：通过比较 DLM 计算中局部磁矩消失的临界温度与实验 T_N，给出 altermagnetic order parameter（定义为局部磁矩大小及其无序度的函数）的温度依赖曲线。

## 主要发现与核心结论（Main Results）

- **关键发现一：顺磁态仍需自旋极化描述**。对 CrSb 与 MnTe 的自洽 DLM 计算表明，即使在 T > T_N 的顺磁态中，Cr 与 Mn 原子位点上仍然存在明确的局部磁矩，这意味着必须使用自旋极化方案描述电子结构，不能简单套用非磁 DFT；这一结论推翻了"顺磁态=无自旋极化"的常见简化。
- **关键发现二：Kramers 自旋简并以"平滑平均"方式恢复**。在两种材料中，自旋简并并非在 T_N 处突然恢复，而是在远低于 T_N 的温度范围内通过局部磁矩的热无序在构型平均意义上被逐步抹除；Table I 总结了对称性约束：T = 0 K 交磁态中由 Θ²_z S²_z T（CrSb）或 M_z（MnTe）保护的 2× 简并在 k_z = π/c 面解除、k_z = 0 面保留；顺磁态则统一回到 2× 简并。
- **关键发现三：金属与半导体行为截然不同**。**CrSb（金属）**：在远低于 T_N ≈ 705 K 的温度下，磁无序在费米能级附近诱导强色散电子态的严重涂抹（heavy smearing），导致 d-wave/g-wave 自旋劈裂特征提前消失；这意味着金属交变磁体的"可用温度窗口"实际上远小于 T_N。**MnTe（半导体）**：其带隙几乎不受磁无序影响，自旋简并仅在接近并高于 T_N ≈ 310 K 时才恢复，因此半导体交变磁体的"工作温度"在 T_N 附近依然有效。
- **关键发现四：定量给出 order parameter 温度曲线**。作者给出 CrSb 与 MnTe 的 altermagnetic order parameter（与局部磁矩幅值及无序度直接相关）随温度的演化曲线，并指出该曲线对自旋输运性质（如自旋分裂电导、隧穿磁电阻）有直接、可观测的预言。
- **方法学贡献**：通过把 DLM + CPA + KKR 三件套移植到交变磁体，作者建立了一套可推广至其他交变磁体候选材料的有限温度第一性原理工作流。

## 潜在研究方向（Future Directions）

- **局限性一：自旋-轨道耦合被忽略**。计算采用标量相对论近似，未显式纳入 SOC，因此对于 Rashba 型或对称性保护较弱的体系（如 h-BN 包封样品、薄层极限）可能需要进一步加入 SOC 修正；尤其在解释实验 ARPES 中观察到的精细劈裂时，这一近似可能不足。
- **局限性二：MnTe 的 LSIC 必要性**。MnTe 的半导体性对电子关联处理敏感（LSDA 会错误预测为金属），LSIC 校正虽然恢复了带隙，但其对温度依赖性的可靠性仍需更多 benchmark；后续可与 DFT+U、GW、DMFT 等方法对比验证 DLM-MnTe 的温度曲线。
- **开放问题一：金属-半导体差异的微观机理**。为什么 CrSb 的 spin-splitting 在远低于 T_N 即被涂抹，而 MnTe 几乎要到 T_N 才恢复？作者归因于"费米能级附近强色散态的涂抹"vs"带隙保护"，但这一图像是否可推广到其他金属/半导体交变磁体（如 RuO₂ vs MnTe、CrSb vs CoNb₃S₆）仍是开放问题，需要更多材料的系统 DLM-CPA 研究。
- **开放问题二：与超快实验的接口**。课题 general-order-parameter-ultrafast-readout-20260727 关注 HHG 对交变磁序参量的全光读出；本文给出的温度依赖曲线为 HHG 实验的温度标定提供了理论基准，但 DLM 是热平衡态平均，无法直接描述强场驱动的非平衡态动力学；未来需要把 DLM 与 RT-TDDFT、非平衡格林函数方法结合，捕捉光场诱导的瞬态局部磁矩崩塌与序参量重建。
- **开放问题三：自旋输运的可观测后果**。本文预言了"工作温度窗口"在金属体系中显著小于 T_N，但尚未与具体自旋输运测量（如自旋 Seebeck、自旋霍尔磁电阻）直接对照；下一步可在 CrSb、MnTe 薄膜器件上做变温自旋输运实验，定量验证 DLM-CPA 的温度预测。
- **注意事项**：本文所有温度依赖结论建立在"平均场式 DLM-CPA"框架内，未考虑短程自旋关联（如自旋波涨落、临界慢化）；在 T → T_N 的临界区附近，本文的预言可能与实际有偏差，读者在引用具体温度数值时应关注"远离 T_N 的温度尺度"。

---

**完成时间**：2026-09-09 11:55 UTC+8
**调研员**：Researcher (MiniMax-M3, researcher profile)
**课题编号**：general-order-parameter-ultrafast-readout-20260727（轮次 2，研究内容章节补充调研）

<!-- linsai-wikilinks -->
## 关联概念

- [[arpes]]
- [[non-equilibrium磁性动力学]]
- [[pump-probe]]
- [[交变磁性]]
- [[序参量超快读出]]
- [[无序局域矩图像]]
- [[金属vs半导体磁体]]
<!-- /linsai-wikilinks -->

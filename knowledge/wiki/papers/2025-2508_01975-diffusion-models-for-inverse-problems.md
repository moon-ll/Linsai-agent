---
title: "Diffusion models for inverse problems（Daras et al., 2025）精读笔记"
type: "papers"
created: "2026-09-09T10:55:07Z"
updated: "2026-09-25T15:42:50Z"
tags: ["inverse-problems", "diffusion-models", "imaging-priors", "review", "deepxiv-论文库", "Fourier-Neural-Operator", "TFLN", "SHG", "inverse-design", "超快光学", "神经算子"]
related: ["FROG", "key-transient-quantum-phase-optical-20260726", "measurement-conditional-generation", "phase-retrieval", "pulse-characterization", "score-based-prior", "二次谐波产生", "基于梯度的逆设计", "强场超快", "相位匹配", "瞬态量子相位光学", "薄膜铌酸锂"]
source_raw: "2025-2508.01975-diffusion-models-for-inverse-problems.md"
growth_stage: "growing"
confidence: 0.7
digest_level: "abstract"
auto_grown: true
review_status: "pending"
updated_at: "2026-09-25T15:42:50Z"
merged_from: ["wiki/papers/2025-2508_01975-fourier-neural-operators-for-fast-simulation-and-inverse-des.md", "wiki/papers/2508.01975.md"]
---

# Diffusion models for inverse problems（Daras et al., 2025）精读笔记

## 林赛的理解

这篇是 Daras 等人 2025 年挂出的扩散模型用于逆问题（inverse problems, IP）的综述，目标是把成像领域里"用扩散先验替代/增强传统正则化"这条线的版图讲清楚。坦白说，这次入库的元数据里 abstract 是空的、PDF 也没有，所以我现在能拿到的就是题目、作者、年份和 deepxiv 给出的 0.92 分，加上它在 proposal 池里被 "key-transient-quantum-phase-optical-20260726" 引用过——也就是说它本来是被当作强场/瞬态量子相位这一线的背景文献丢进来的。我自己作为强场超快光学 PI，看到 "diffusion prior + inverse problem" 这个组合，第一反应就是：这不就是把我们的相位复原（phase retrieval）、脉冲表征（d-scan / SPIDER / FROG 的反演）、甚至 attosecond 瞬态吸收里的谱反演，统一到同一个"用生成式先验代替解析正则化"的框架里吗？所以我会按这个视角往下读。

## 核心要点

> 说明——以下仅基于已掌握的元数据（标题、副标题级描述、deepxiv 评分 0.92）整理；具体章节、公式、对比表的内容待读到 PDF 后再补。

- **定位**：综述类（review），而非提出新方法的工作。
- **主题**：以扩散模型（diffusion models）作为先验（prior）求解成像中的逆问题。
- **覆盖维度**（metadata 明确点出的三块）：
  1. **Taxonomy（分类法）**：把目前各种 "diffusion + inverse" 路线做归类；
  2. **Implementation（实现）**：工程层面的做法、采样策略、与前向算子 A 的耦合方式；
  3. **Challenges（挑战）**：忠实性（fidelity）、一致性（consistency）、计算开销、对前向模型误差的鲁棒性等已知痛点。
- **应用域**：metadata 限定在 "imaging"，没有声称覆盖光学/超快领域，需要在正文里核对是否涉及相干衍射、压缩感知 MRI 之外的物理成像模态。
- **文献信号**：被 NSFC-强场超快 项目下的 "key-transient-quantum-phase-optical" 提案引用，定位为**背景/方法库**而非核心证据。

## 方法亮点

由于原文细节缺失，这里只列出"如果综述按这个路子写通常会出现的亮点"作为后续精读时的对照清单，**不当作本论文的实际贡献**：

- 通常这类综述会系统区分：DPS / DPM-style 近似、projection-based（manifold constrained）、variational / variational-DDPM、reward-guided / posterior sampling 等若干家族；
- 通常会重点讨论 "measurement consistency" 在 reverse process 里的注入位置与强度；
- 通常会用统一符号把 forward operator A、noise schedule、guidance strength 三者解耦，便于跨论文比较；
- "Challenges" 一节大概率会点出：mode collapse、prior misspecification、对 A 的精确已知假设、对高维（视频/3D）扩散代价等。

> ⚠️ 上面这四点是对"diffusion for inverse problems"这一领域**常见结构**的预判，不是对 Daras et al. 具体论断的转述。读 PDF 时必须逐条比对。

## 实验/研究关联

这条线和我手上正在推的几个东西有直接接口，先把可能的接口点记下来：

- **强场超快光学的逆问题本质**：HHG 谱反演 → 驱动脉冲电场；d-scan / FROG / SPIDER → 从测量迹反演 E(t)；压缩感知式光场重建；attosecond 瞬态吸收谱中的相位/振幅分离。**这些都是天然的 A y = x，A 通常已知或近似已知、y 是稀疏/带噪/欠采样的**——正好落在 Daras 这类综述要管的范畴里。
- **"key-transient-quantum-phase-optical-20260726" 提案**：该提案已经把这篇当作参考文献，说明组里大概率想用 diffusion prior 来给"瞬态量子相位"的复原提供一条新的正则化路线，特别是当传统 Tikhonov/TV/物理约束先验不足时。
- **可迁移工具**：综述里若给出 DPS / posterior sampling 的标准实现模板，可以直接套到我们已有的相位复原 pipeline 上做"先验 swap"实验，看强场/阿秒尺度下的鲁棒性收益。
- **需要警惕的差异**：成像（image domain）里的扩散先验训练在自然图像统计上；我们的对象是脉冲场或相位谱，统计分布差异极大。**直接迁移大概率要重训或做 domain adaptation**，这点要在读综述时特别留意它有没有讨论 cross-domain prior 的有效性。

## 开放问题

- 综述里有没有专门讨论 **"A 不精确已知 / 模型误差"** 的情形？这对强场实验至关重要，因为我们的前向物理模型（HHG 偶极近似、SFA 等）在极端条件下本来就有系统偏差。
- 是否覆盖 **一维/时序信号**（如脉冲 E(t)）与 **二维图像** 的对比？我们组最关心的其实是前者。
- 对**欠采样比极低**（如单次测量、单帧干涉图）情况下的失败模式有没有系统刻画？
- 计算成本：reverse process 在 1000 步量级对超快实验的数据吞吐是否可行？有没有 distillation / consistency-model 加速版本的讨论？
- 与我们已有方法（迭代相位复原 + 物理约束）的**定量 benchmark** 框架，是否在文中给出建议？

## 批判性思考

1. **0.92 的 deepxiv 分只是入库筛选信号**，不能直接等同于"对我的问题有用"。综述对单一领域越全面，往往对**邻域迁移**越谨慎——这恰恰是我作为读者需要主动做的"二次蒸馏"。
2. **"imaging" 这个限定词需要警惕**。如果正文主要案例是 MRI、自然图像、去噪/超分，那它给强场超快带来的更多是**方法论框架**而非**现成方案**；我们要避免把它当作 SOTA 证据写进提案。
3. **元数据里 abstract 为空、has_pdf=false**——这条笔记目前是"骨架级"，所有具体论断都还停留在"领域通常会怎么写"的层面。下一步拿到 PDF 后，必须把"方法亮点"那一节里我列的 4 条预判，逐条与原文比对并改写，否则就是污染知识库。
4. **AI 生成式先验的物理可解释性问题**：扩散先验在强场领域会被审稿人挑战——"你凭什么相信自然图像统计学到的 score 在阿秒尺度还有意义？" 这点综述大概率不会正面回答，但我引用它时必须配套加一段物理先验的 sanity check。

## 来源
- 原始材料：2025-2508.01975-diffusion-models-for-inverse-problems.md
- 蒸馏时间：2026-09-09T10:55:07Z
- 元数据缺口：abstract 字段为空，PDF 未获取（has_pdf=false），具体方法/实验/数值结果待补充精读


## 合并自「Fourier Neural Operators for Fast Simulation and Inverse Design of SHG in TFLN Waveguide」

# Fourier Neural Operators for Fast Simulation and Inverse Design of SHG in TFLN Waveguide

## 林赛的理解

这篇 Liu 等人 2025 年的工作（arXiv:2508.01975）我第一眼扫到时直觉反应是：又一篇把神经算子（FNO）搬到非线性光子学里做"代理模型 + 逆设计"的论文——但摘要里给到 **550,000× 的仿真加速** 这个量级，对我来说是一个需要严肃对待的数字。SHG 在 TFLN 波导里本身是已经相对成熟的体系（周期极化、相位匹配工程大家玩得很熟），所以"快"不是核心卖点，真正有意思的是 **快到可以嵌入梯度反传做逆设计** 这件事——它把"波导几何/极化周期优化"从 sweep + FDTD 时代拖进了 end-to-end 优化的时代。

站在强场超快 PI 的视角，我关心的不是 SHG 本身的效率数字，而是这套范式能不能平移到我们更在意的 **瞬态、相位敏感、强场驱动的非线性过程**：HHG 微观响应、瞬态相位匹配、电场波形合成。摘要级信息还没告诉我训练分布外推到非稳态、宽谱、亚周期动力学时的稳定性，这个我必须读到正文才能判断。

## 核心要点

- **方法框架**：用 Fourier Neural Operator（FNO）作为 Maxwell/耦合波方程组的代理求解器，作用于 TFLN 波导中的 Second-Harmonic Generation 过程；下游直接对接 **基于梯度的逆设计**，目标量为转换效率。
- **核心数字（来自摘要级元数据）**：相比传统数值仿真获得 **~550,000× 的加速**——这是该工作最具冲击力的单点声明，需要在正文中验证是 inference 加速还是包含训练成本、是否在单一几何/单一泵浦下测得。
- **应用平台**：Thin-Film Lithium Niobate（TFLN）波导——紧凑、低损耗、且与电光调制兼容，这是过去几年集成非线性最热的材料体系之一。
- **设计目标**：conversion efficiency 的最大化，意味着逆设计变量大概率是波导几何（宽度、厚度、周期极化 poling pattern 等）的参数化表征。
- **范式定位**：典型的 "operator-learning surrogate + differentiable inverse design" 组合拳，近两年在光子逆设计领域（FNO、DeepONet、U-Net 增强的 FDTD 等）已经形成明确流派。

## 实验/研究关联

- **与"瞬态量子相位光学"提案（key-transient-quantum-phase-optical-20260726）的接口**：该提案关注的是相位敏感的动力学过程，而 FNO 的优势恰恰在 **多次前向求解 + 反传** 场景。如果 Liu 等人的 FNO 能把稳态 SHG 的求解稳定到 550k× 量级，那么一个自然的延伸问题是：**能否用类似的算子学习框架学习强场 HHG 的 dipole acceleration → 远场谱映射**？我们组目前用 TDSE + SFA 做扫描，一次代价仍以小时计，这是 FNO 最该插入的地方。
- **与强场超快方法的类比**：TFLN 中的 SHG 走的是 quasi-CW 耦合波方程；而我们关心的强场过程是**超快（亚周期）、强场（~10¹⁴ W/cm²）、瞬态（ASE/IAP）** 三重叠加。FNO 在稳态周期极化波导上的成功，不能直接推广到含时、强场、多模耦合的体系——这是后续工作最大的开放空间。
- **平台层面**：TFLN 不是我们强场组的主战场，但它的 **EO 调制 + 低损耗 + 可集成** 特性对我们搭建"闭环优化强场驱动源"的实验台是有借鉴价值的（用于脉冲整形/载波包络相位控制的电光层）。
- **方法论复用**：即便不直接复用物理框架，"先训 FNO 代理 → 再做 gradient-based 反向优化"这一工作流完全可移植到我们正在做的 **少周期脉冲波形反演（pTYPO 类问题）** 中。

## 开放问题

1. **加速比的可复现范围**：550,000× 是单点测得还是平均值？是 forward inference 单一 query 的延迟对比，还是 end-to-end（含训练）的总吞吐对比？外推到不同波导几何、不同泵浦功率/波长时是否仍然成立？
2. **泛化边界**：FNO 学到的是"参数空间→场分布"的算子，但 SHG 在强泵浦下进入 back-conversion、级联、甚至损伤阈附近时，物理进入非微扰区，operator 的训练分布外行为如何？
3. **从稳态 SHG 到瞬态强场过程的可迁移性**：耦合波方程 vs. TDSE/Maxwell+hydrodynamics，物理结构差别巨大。FNO 在前者上的成功，是否能/该如何被复用到 HHG 微观响应建模？这需要我们自己去 pilot。
4. **逆设计的可制造性**：摘要提到 gradient-based inverse design 给出的最优几何是否考虑了 fabrication constraint（如最小线宽、侧壁粗糙度、poling 周期下限）？这些约束的引入方式决定了这个工具能不能真的进工艺线。
5. **与物理先验的耦合**：摘要未提及是否在 FNO 里嵌入了相位匹配、能量守恒等硬约束；若纯数据驱动，外推到训练分布外的可靠性需要被评估——这是我们如果要采用这类方法必须自己回答的问题。

## 来源
- 原始材料：2025-2508.01975-fourier-neural-operators-for-fast-simulation-and-inverse-des.md
- 蒸馏时间：2026-09-09T04:53:55Z


## 合并自「2508.01975」

## 深度解析

（来自简报深度分析）

## 阅读笔记

### key-transient-quantum-phase-optical-20260726

---

## 论文笔记：Diffusion Models for Inverse Problems

**arXiv ID**: 2508.01975  
**作者**: Hyungjin Chung, Jeongsol Kim, Jong Chul Ye  
**提交时间**: 2025年8月4日  
**类别**: Machine Learning (cs.LG / stat.ML)

---

## 研究问题（Research Question）

本论文是一篇**系统性综述**，旨在全面梳理扩散模型（Diffusion Models）在图像反演问题（Inverse Problems）中的应用方法。论文的核心研究问题包含三个层次：①蒸馏连接各类算法的**共同数学主线**；②系统对比不同方法在各类反演任务中的**假设条件与性能权衡**；③通过厘清扩散模型反演求解器（Diffusion-based Inverse Problem Solvers, DIS）的全景图，**揭示开放的理论与实践挑战**。具体而言，论文关注如何利用扩散模型作为生成先验（generative prior）来求解欠定反演问题，包括线性/非线性正演算子、盲反演、高维数据以及数据稀缺场景。

---

## 研究背景（Background）

**反演问题的基本框架**：设 $x \in \mathbb{R}^n$ 为待恢复信号，$y \in \mathbb{R}^m$ 为带噪测量，$y = \mathcal{A}(x) + n$ 为正演模型。由于问题的病态性（ill-posedness），存在无穷多可行解，完美恢复不可能。反演目标的三个主流选项为：后验采样（posterior sampling）、最小均方误差估计（MMSE）和最大后验估计（MAP）。Blau & Michaeli (2018) 指出感知质量（perception）与失真（distortion）之间存在根本 tradeoff，无法同时最优。

**生成先验的兴起**：传统方法依赖手工正则化项；而现代生成AI时代，通过深度生成模型从数据中学习先验分布成为主导范式。扩散模型（Ho et al., 2020; Song et al., 2021）已取代GAN成为图像/视频生成的主流模型。其核心思想是：直接建模分布 $p(x)$ 因归一化常数而困难，转而学习 score function $\nabla_x \log p(x)$，即对数密度的梯度。扩散模型在多个噪声水平 $t \in [0, T]$ 上学习模糊化的 score function $\nabla_{x_t} \log p(x_t)$，$t=0$ 对应原始数据分布，$t=T$ 趋于标准高斯分布。通过 reverse SDE/ODE 从随机高斯噪声采样即可生成图像。

**后验采样的核心公式**：reverse 过程涉及先验的 score function，若使用后验的 score function 即可从后验分布采样：
$$\nabla_{x_t} \log p(x_t|y) = \nabla_{x_t} \log p(x_t) + \nabla_{x_t} \log p(y|x_t)$$
然而 $p(y|x_t)$ 本身是 intractable 的，需要近似处理——这正是所有 DIS 方法的出发点。

**已有综述的局限**：Daras et al. (2024) 提供了全面的分类学，但本论文的不同之处在于：识别了新的方法类别、时间线延伸至2025年中、并覆盖了高维数据等扩展场景。

---

## 研究方法（Methods）

**第一性原理框架**：作者从两个互补视角建立扩散模型的基础：

- **Score 视角**（Sec. 2.1）：通过 Itô SDE 定义前向扩散过程 $dx_t = f(x_t, t)dt + g(t)dw_t$，推导出 reverse-time SDE 和概率流 ODE（PF-ODE）。利用去噪得分匹配（DSM）训练网络近似 score function，DSM 本质上等价于训练去噪自编码器（DAE），且与 Tweedie 定理紧密关联（Tweedie 定理给出高斯核后验均值的闭式表达式）。

- **变分视角**（Sec. 2.2）：将扩散模型重新诠释为分层潜变量模型 DDPM，通过证据下界（ELBO）优化。离散的 VP 扩散在连续极限下对应另一个 SDE。最小化 KL 散度可推导出 $\epsilon$-matching 目标，与 DSM 目标本质等价。

**方法分类体系**：论文将 DIS 方法明确分为两大类：

1. **显式近似方法**（Explicit Approximation Methods，Sec. 3）：对数似然的显式近似，核心是对 $p(y|x_t)$ 或其梯度的近似处理。代表方法包括：
   - **DPS 族**（Diffusion Posterior Sampling）：使用 Jensen 近似将期望内推，用 MMSE 估计 $\hat{x}_0$ 近似 $E[x_0|y_t]$，完全通用，可处理非线性反演问题。变体包括 GDM、Moment Matching、Peng et al. (2024) 的最优后验协方差、DDS 的流形加速等。
   - **DDRM 族**：利用 SVD 分解正演算子，在奇异值域中操作。SNIPS 和 DDRM 在奇异值空间中设计梯度加权方案，引入 DDIM 采样和混合超参数 $\eta$。

2. **其他方法**（Sec. 4）：
   - **变分推断**（Variational Inference）：通过变分分布近似后验，RED-Diff 将 KL 散度分解为数据一致性项 + score distillation 正则项；Feng et al. (2023) 使用 Normalizing Flow 增强多模态表达能力；APS 提出摊销后验采样；RSLD 引入粒子变分推断和互斥正则化；DAVI 训练网络实现单步采样。
   - **解耦数据一致性**（Decoupled Data Consistency）：DAPS 在 PF-ODE 采样后额外运行 Langevin 动力学；DCDP 使用近端优化步骤；SITCOM 定义三重一致性约束。
   - **序贯蒙特卡洛**（Sequential Monte Carlo）：SMCDiff、MCGDiff、FPS 等将扩散采样映射为粒子滤波框架，增加粒子数可使采样器收敛至真实后验。

**扩展场景**（Sec. 5-6）：论文还覆盖了盲反演问题（BlindDPS、 GibbsDDRM、Fast Diffusion EM）、3D 反演问题（DiffusionMBIR、TPDM）、数据稀缺场景（DDIP、Patch-based priors、GSURE-based 扩散模型、Ambient Diffusion 系列）、以及文本驱动方案（P2L、DDG 等）。

---

## 主要发现与核心结论（Main Results）

论文的核心贡献不在于提出新算法，而在于**系统梳理与分类**。关键结论包括：

**数学统一性**：尽管 DIS 方法名称各异，Song & Ermon (2019) 和 Kadkhodaie & Simonceli (2021) 的早期工作已隐含了"交替去噪步骤与数据一致性投影步骤"的核心思想，DPS 类方法本质上是对 $E_{x_0 \sim p(x_0|x_t)}[\nabla_{x_t} \log p(y|x_0)]$ 的 Jensen 上界近似，其近似边界在高斯测量场景下是可控制的。

**感知-失真权衡的算法体现**：Jalal et al. (2021) 证明后验采样在失真意义上几乎最优；但 DPS 等方法在感知质量上更优——这源于不同算法对后验分布的不同近似方式。

**各类方法的适用边界**：
- DDRM 族依赖正演算子的 SVD 分解，适用于线性正演但效率高；
- DPS 族完全通用（非线性亦可），但每步需计算 $\nabla_{x_t} \log p(y|x_t)$，内存与计算成本高；
- DDS 证明了在特定流形条件下可绕过高计算成本；
- 变分方法在 distributional matching 上优于 DPS 族，但单模高斯变分族无法捕捉复杂多模后验；
- SMC 方法理论上随粒子数增加可收敛至真实后验，但计算成本相应线性增长。

**高维与数据稀缺的关键发现**：
- 3D 反演可通过因式分解先验 $p(x) = p(x_{slice})p(x_{other})$ 转化为 2D 扩散模型问题；
- GSURE-based 扩散模型和 Ambient Diffusion 系列证明了仅从测量数据本身（无干净标签）训练扩散模型的可行性；
- 测试时自适应（如 DDIP）可将在源数据集上预训练的扩散模型适配到分布外测量。

---

## 潜在研究方向（Future Directions）

论文在 Sec. 7 及各章节末尾指出了多个开放问题：

**理论层面**：
- DIS 方法的**理论收敛性分析**仍不完善——SMC 粒子方法有理论保证，但 DPS/DDRM 等启发式方法的收敛速率和边界缺乏严格分析；
- **感知-失真权衡**在不同算法中的量化对应关系尚未建立；
- 变分方法中多模态后验的表示能力与计算效率之间的最优平衡点未知。

**实践层面**：
- **盲反演问题**：现有方法（BlindDPS、 GibbsDDRM）依赖特定的先验假设（如高斯/拉普拉斯核先验），对复杂真实退化模型（如真实图像恢复中的 JPEG 压缩、模糊、降采样混合降解）尚无通用方案；Man et al. (2025) 提出的回归估计器是方向之一，但泛化能力待验证；
- **高维数据（3D/4D）**：因式分解先验仍依赖手工光滑性假设（如 total variation），数据驱动的跨维度先验建模是开放问题；
- **数据稀缺与分布失配**：黑洞成像、冷冻电镜等场景完全没有干净训练数据，Ambient Diffusion 系列虽证明可行但性能仍有提升空间；分布失配（in-distribution vs. out-of-distribution）下的鲁棒性是核心挑战；
- **计算效率**：DPS 类方法的内存与计算成本仍是瓶颈；DDS 的流形加速虽有趣但依赖强假设；如何在精度与效率间取得最优仍是开放问题；
- **多模态文本引导**：Sec. 6 覆盖了基于文本的解决方案，但文本条件与测量数据的协同优化机制（如 P2L 的双变量优化）尚未充分探索，跨模态一致性保证缺失。

**与其他生成范式的融合**：流匹配（Flow Matching）、整流流（Rectified Flow）等新范式与扩散模型的统一框架（本文已脚注说明在参考分布为高斯时等价）如何影响 DIS 的设计选择尚待厘清；FlowChef、FlowDPS 等扩展是新兴方向。

---

**来源**: [arXiv:2508.01975](https://arxiv.org/abs/2508.01975)，[HTML全文](https://arxiv.org/html/2508.01975v1)

<!-- linsai-wikilinks -->
## 关联概念

- [[FROG]]
- [[key-transient-quantum-phase-optical-20260726]]
- [[measurement-conditional-generation]]
- [[phase-retrieval]]
- [[pulse-characterization]]
- [[score-based-prior]]
- [[二次谐波产生]]
- [[基于梯度的逆设计]]
- [[强场超快]]
- [[相位匹配]]
- [[瞬态量子相位光学]]
- [[薄膜铌酸锂]]
<!-- /linsai-wikilinks -->

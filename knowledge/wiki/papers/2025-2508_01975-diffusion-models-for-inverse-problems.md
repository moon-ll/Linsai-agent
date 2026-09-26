---
title: "2025-2508_01975-diffusion-models-for-inverse-problems"
type: "papers"
created: "2026-09-25T18:36:26Z"
updated: "2026-09-26T04:58:55Z"
tags: []
related: ["arpes", "强场超快"]
source_raw: "2025-2508.01975-diffusion-models-for-inverse-problems.md"
growth_stage: "seedling"
confidence: 0.5
digest_level: "fulltext"
---

• # Diffusion Models for Inverse Problems：以扩散模型为先验求解成像逆问题的方法谱系综述

  ## 林赛的理解

  这是一篇站在方法学制高点上的系统性综述，把过去几年"用扩散模型解逆问题"这条线的数学骨架彻底理清了。对我个人而言，这篇工作的价值不在于某个具体算法，而在于它揭示了一个普适结构：**所有逆问题求解器本质都是在逼近后验 score $\nabla_{x_t}\log p(y|x_t)$**，而这一项是不可解的，各家方法的分野只在于"用什么近似、在哪个空间近似、付出多少计算代价"。这个视角直接可移植到强场超快领域——我们的阿秒反演、光电子谱重建、莫尔体系散射信号解卷积，本质上都是病态逆问题 $y=A(x)+n$，而 HHG 光谱与高次谐波图像天然具有强先验结构（已训练好的数据分布），扩散先验正是把"物理直觉先验"换成"数据学习先验"的标准化工具。文中 DPS 家族、SMC 粒子滤波、解耦数据一致性三条路线，恰好对应我们在实验反演中关心的三种需求：快速单次重建、不确定度量化、多解共存（比如交变磁多个可能序参量构型）。

  ## 研究问题

  论文的核心问题是：**如何利用扩散模型学到的数据先验 $p(x)$，对成像逆问题 $y=A(x)+n$ 进行后验采样 $x\sim p(x|y)$，并且如何系统分类、对比和评估现有的各类求解器（Diffusion model based Inverse problem Solvers, DIS）**。具体分解为三个子目标（原文明确列出）：(i) 提炼连接这些算法的共同数学主线；(ii) 在代表性逆问题上系统对比各方法的假设与性能权衡；(iii) 通过澄清 DIS 方法版图，指出开放的理论与实践挑战。

  论文关注的三种典型求解目标：后验采样（posterior sampling，$x\sim p(x|y)$）、MMSE 估计（$\hat{x}=\mathbb{E}[x|y]$）、MAP 估计（$\hat{x}=\arg\max_x p(x|y)$），并强调 Blau & Michaeli (2018) 指出的**感知-失真权衡**——感知质量与失真不能同时最优（尽管 Jalal et al. 2021 证明后验采样在失真意义上近乎最优）。

  ## 研究背景

  逆问题 $y=A(x)+n$（$A:\mathbb{R}^n\to\mathbb{R}^m$，$m<n$）因欠定性存在无穷多可行解，Bayes 公式 $p(x|y)=p(x)p(y|x)/p(y)$ 将求解归结为指定先验。传统正则化方法依赖人工设计的先验，而 Bora et al. (2017) 开创的生成先验（generative prior）思路用深度生成模型从数据中学习先验。扩散模型（Ho et al. 2020; Song et al. 2021）已成为图像/视频分布建模的主流范式（flow matching、rectified flow 等变体在原理上等价，Gao et al. 2024 证明了参考分布为高斯时二者等价），其核心是学习一族模糊化的 score 函数 $\nabla_{x_t}\log p(x_t)$，通过反向 SDE 或概率流 ODE（PF-ODE）采样。

  逆问题求解的关键在于后验 score 分解：
  $$\nabla_{x_t}\log p(x_t|y)=\nabla_{x_t}\log p(x_t)+\nabla_{x_t}\log p(y|x_t)$$
  其中 $\nabla_{x_t}\log p(y|x_t)$ **不可解**——这是整个领域的中心难点，也是所有方法分类的轴心。早期工作（Song & Ermon 2019; Kadkhodaie & Simoncelli 2021）以退火-去噪与数据一致性投影交替的形式隐式处理；本文与 Daras et al. (2024) 的综述共享部分版式，但推进了时间线至 2025 年中，并新增方法类别（如高维数据扩展）与盲逆问题、文本多模态控制等新挑战的覆盖。

  ## 研究方法

  **理论框架**：全文以 score 视角（SDE/ODE、Tweedie 定理：$\mathbb{E}[x_0|x_t]=\frac{1}{s_t}(x_t+\sigma_t^2\nabla_{x_t}\log p(x_t))$）与变分视角（DDPM 的 ELBO 推导、VE/VP 两种噪声日程、DDIM 以参数 $\eta\in[0,1]$ 插值随机性，$\eta=0$ 等价于 VP 的 PF-ODE）双线并行，证明两框架殊途同归。

  **方法分类**（论文的核心组织贡献）：
  - **显式近似法**：对 $p(y|x_t)$ 做显式逼近。Score-ALD（Jalal et al. 2021，$\nabla_{x_t}\log p(y|x_t)\approx-\frac{A^\top(y-Ax_t)}{\sigma_y^2+\gamma_t^2}$，用于压缩感知 MRI）；Score-SDE（正交 $A$ 的噪声投影）；SNIPS 与 DDRM 家族（基于 SVD $A=U\Sigma V^\top$，在谱空间逐奇异值分量按 $\sigma_t$ 与 $\sigma_y$ 大小关系切换处理分支）；DPS 家族（Jensen 近似 $p(y|x_t)\approx p(y|\hat{x}_{0|t})$，全通用、可解非线性问题），及其改进谱系——ΠGDM（各向同性高斯近似，协方差 $r_t^2 I$）、Moment Matching（协方差 $\mathrm{Var}[x_0|x_t]=\sigma_t^2\nabla_{x_t}\hat{x}_{0|t}$，用 JVP 高效计算）、Peng et al. 2024（DDPM 框架下最优对角后验协方差，最大似然估计、免 JVP、全场景提升鲁棒性）、DDS（利用流形约束梯度 MCG，在仿射子空间流形假设下 $\frac{\partial\hat{x}_{0|t}}{\partial x_t}=\frac{1}{\sqrt{\bar{\alpha}_t}}P_{\mathcal{M}}$，单次 NFE 后接共轭梯度/Krylov 子空间多次投影，大幅提速降存）、MPGD/DSG/DMAP/DPPS 等梯度投影与多步改进；以及向 flow 模型的扩展（FlowChef 引入通用 guidance 项 $\nabla_{\hat{x}_{0|t}}\ell$；FlowDPS 借广义 Tweedie 公式将后验采样理论推广到一般仿射流）。
  - **变分推断**：最小化 $\mathrm{KL}(q_\phi(x_0|y)\|p(x_0|y))$，分解为数据一致性项 + 先验正则项 + 常数。RED-Diff（各向同性高斯变分族，第二项化为 score-distillation 损失，等价于 regularization by denoising；FLAIR 将其推广至 flow 模型，用 Tweedie 公式构造确定+随机混合噪声保证中间态处于高似然区）；Feng et al. 2023（RealNVP 正态化流表示多峰后验，免调步长超参）；APS（条件化 RealNVP 摊销，单网络服务所有 $y$）；RSLD（粒子变分推断 + 排斥正则 $\sum_j\log[k(x_t^{(i)},x_t^{(j)})^r]$，经 Wasserstein 梯度流推导，$n$ 个粒子联合更新）；DA VI（一步采样，但面临 $q_\phi$ 与 $p(x_0)$ 支撑集不重叠导致的训练不稳，改用隐式 score $s_\psi$ 交替优化）。
  - **解耦数据一致性**：DAPS（先沿 PF-ODE 采样 $\tilde{x}_{0|t}^{(j)}\sim p(x_0|x_t)$，再跑 $N$ 步 Langevin 动力学施加数据一致性，$p(x_0|x_t,y)\propto p(x_0|x_t)p(y|x_0)$，对 Fourier 相位恢复等难题显著改善）；DCDP（用近端优化步替代 Langevin）；SITCOM（定义前向/后向/测量三重一致性，优化扩散模型输入 $x_t'=\arg\min\|A(D_\theta(x_t))-y\|_2^2$ 加近端约束）。
  - **序贯蒙特卡洛（SMC）**：粒子滤波框架，粒子数 $\to\infty$ 时逼近真实后验采样。SMCDiff（motif 支架生成，噪声补全特例）；MCGDiff（提议核 $p_\theta^y(x_t|x_{t+1})\propto p_\theta(x_t|x_{t+1})q(x_t|y)$）；FPS（构造耦合扩散过程 $y_t=a_ty_{t-1}+b_tA\epsilon_t$，使 $y_t\sim\mathcal{N}(Ax_t,c_t^2\sigma_y^2 I)$，$c_t=a_1a_2\cdots a_t$，得闭式 $p_\theta(y_{t-1}|x_{t-1})=\mathcal{N}(Ax_{t-1},c_{t-1}^2\sigma_y^2 I)$ 作为提议核）；并与推理时 scaling 建立联系（Singhal et al. 2025 的 FK-steering，粒子数成为可扩展计算轴；Park et al. 2025 扩展至视频扩散的 3D/4D 物理一致性奖励）。
  - **盲逆问题**：前向算子含未知参数 $\phi$（如盲解卷积 $y=k*x+n$），需联合后验 $p(x,k|y)\propto p(x)p(k)p(y|x,k)$。BlindDPS（双并行 PF-ODE 耦合采样 $x$ 与 $\phi$，共享似然梯度）；GibbsDDRM（SVD 依赖 $\phi$ 时用 Langevin 更新 $\phi\leftarrow\phi+\frac{\xi}{2}\nabla_\phi\log p(\phi|x_{t:T},y)+\sqrt{\xi}\epsilon$，Laplace 先验 $-\lambda\|\phi\|_1$，避免训练第二个 score 网络）。

  ## 主要发现与核心结论

  1. **统一数学主线**：所有 DIS 都在以不同方式处理不可解项 $\nabla_{x_t}\log p(y|x_t)$——显式近似法直接逼近它，变分法绕开它转而在分布空间匹配，SMC 用粒子加权逐步逼近真实后验，解耦法把数据一致性与无条件采样分离。Tweedie 定理（$\mathbb{E}[x_0|x_t]=\frac{1}{s_t}(x_t+\sigma_t^2\nabla_{x_t}\log p(x_t))$）是所有方法共享的支点：扩散网络既是 score 估计器也是后验均值估计器。

  2. **各类别的定量与定性权衡**：显式近似法（DPS 家族）实现简单、对非线性前向模型完全通用，但单次点近似导致多样性不足且计算重（需反向传播穿过 score 网络）；变分推断在分布匹配上更优、多样性好，但每换一个观测 $y$ 就要重新优化（APS 摊销缓解）；SMC 有粒子数 $\to\infty$ 收敛到真实后验的渐近保证，是唯一能严格宣称后验采样的框架，且粒子数构成推理时 scaling 的新轴（FK-steering）；解耦法（DAPS/DCDP）在 Fourier 相位恢复等极端病态问题上显著更稳，代价是更多计算。

  3. **盲问题的可行路径**：BlindDPS 证明双扩散先验 + 耦合似然梯度可联合恢复信号与算子参数；GibbsDDRM 证明在 SVD 参数化框架内用 Langevin 交替更新 $\phi$（步长 $\xi$、Laplace 先验 $-\lambda\|\phi\|_1$）可省去训练第二个 score 网络的成本。

  4. **开放挑战**（综述明确点出的方向）：高维数据扩展、数据稀缺与分布失配下的稳健性、多模态（文本）控制、以及 flow matching/rectified flow 变体下的统一理论（Gao et al. 2024 仅在高斯参考分布下证明等价）。

  ## 潜在研究方向

  - **理论缺口**：DPS 的点近似（Jensen 近似）误差界仅在 Gaussian 测量下可控；非高斯噪声、非线性 $A$ 下的逼近质量缺乏系统理论。DMAP（Xu et al. 2025）指出 DPS 实际行为更接近 MAP 而非后验采样，说明"我们以为在做后验采样、实际在做点估计"的错位普遍存在。
  - **计算成本**：DPS 家族的 $\nabla_{x_t}\hat{x}_{0|t}$ 反向传播在大尺度问题上昂贵；DDS 的流形假设（仿射子空间 + Krylov 子空间）是否对真实数据流形成立、在非图像数据（光谱、谱图）上如何验证，尚无答案。
  - **分布失配与数据稀缺**：训练分布与真实测量分布不一致时性能退化缺乏量化刻画；小数据体系的扩散先验训练本身仍是难题。
  - **多解性与不确定度量化**：变分和 SMC 方法虽能给出多峰后验，但粒子坍缩、repulsive 正则的强度选择（RSLD 中 $r$ 指数）、变分族表达力不足（各向同性高斯 vs 真实多峰后验）都是实践痛点。
  - **向其他领域的迁移**：综述全部以成像为战场；对非图像信号（谱学、时间序列反演）的适配——噪声日程、score 网络架构、数据一致性投影的形式——基本空白，是明显的扩展机会。

  ## 与林赛研究的关联

  这篇综述给我们组提供了直接的方法学武器库，接口非常具体：

  - **HHG/阿秒光谱反演**：高次谐波谱 $\to$ 发射时间结构（如 streaking 或 spectrogram 反演 attosecond 脉冲串）是典型病态逆问题。DPS 框架只需可微前向模型（我们的强场近似传播子完全可微），即可在单次网络前向的成本下做重建；若需评估脉冲重建的不确定度（多解可能对应不同的电子轨道贡献权重），SMC/RSLD 粒子框架是现成方案。
  - **强场驱动 + 交变磁**：太赫兹泵浦后磁化动力学的时间分辨衍射/谱学重建，前向算子含未知参数（磁结构因子、阻尼系数），正是盲逆问题（5.1 节）的设置——BlindDPS 的双流耦合 PF-ODE 思路可直接映射到"信号=磁化分布、参数=动力学系数"的联合重建。
  - **莫尔体系**：莫尔超晶格的 STEM/ARPES 图像去噪与超分辨重建属于线性逆问题，DDRM 的 SVD 谱空间分解路线（按 $\sigma_t$ 与 $\sigma_y$ 关系分三分支处理）天然适配傅平面测量；量子几何相关的动量分辨信号重建可从分布匹配的多样性中获益。
  - **实验设计闭环**：综述强调"先验指定决定恢复类型"（后验采样 vs MMSE vs MAP 的感知-失真权衡），这与我们设计探测方案时的可分辨性分析直接相关——选择哪种重建目标应服务于具体的物理量提取，而非默认 MMSE。
  - **执行建议**：短期可在组内已有的可微 HHG 模拟器上复现 DPS（~数百行代码）；中期对交变磁动力学反演试点 BlindDPS；若遇多解严重的体系（莫尔平带关联态多个候选序参量），切换到 DAPS 或 SMC 路线。

  ## 来源
  - 蒸馏自全文（deep-read）

<!-- linsai-wikilinks -->
## 关联概念

- [[arpes]]
- [[强场超快]]
<!-- /linsai-wikilinks -->

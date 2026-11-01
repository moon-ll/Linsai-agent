---
title: "bayesian-inference"
type: "methods"
created: "2026-09-12T23:20:39Z"
updated: "2026-11-01T04:55:12Z"
tags: ["方法学", "type/method"]
related: ["2026-2608_09378-parameter-dimension-aware-reconstruction-of-hhg-spectra-via", "2402.08151", "2404.05671", "2407.11288", "2506.18802", "2508.13845", "2608.09378", "Holder", "Perturbative adaptive importance sampling for Bayesian LOO cross-validation", "Trans-dimensional Hamiltonian 模型选择与参数估计笔记", "arXivID", "协方差矩阵", "混合几何自适应MCMC在高阶Ising模型贝叶斯推断中的应用", "物理信息神经网络（PINN）"]
source_raw: ""
growth_stage: "mature"
confidence: 0.8
updated_at: "2026-10-30T23:25:08Z"
settled_count: 13
aliases: ["Bayesian inference", "Bayesian", "MCMC", "贝叶斯推断", "贝叶斯"]
---

<!-- methods-settle:v1 -->

## 原理

贝叶斯推断以概率视角统一不确定性量化与优化：将 PINN 损失重释为负对数后验并对反演参数/函数输出后验分布与置信区间，可将超参数贝叶斯化（ZAPS 对扩散后验采样的引导系数 ζ_t 施先验并在噪声水平未知时零样本稳健选择引导强度）、将聚类模型贝叶斯化（BDMC 为含间断 PDE 反问题的界面分类与混合成分数选择提供不确定性量化）、经拉格朗日乘子把约束并入目标函数使约束 BO 退化为标准 BO，并推广到泊松逆问题（泊松似然×先验与计数统计严格一致 + 经验贝叶斯由数据自动确定正则强度 + NUTS 输出不确定性带）；其采样与模型比较工具箱持续扩展：混合几何自适应 MCMC 在噪声观测下对耦合参数输出完整后验并以 ESS/R-hat 诊断采样混合效率与后验估计可靠性，RJMCMC 经细致平衡跳转在不同维数参数空间间迁移、把模型选择本身纳入后验采样，贝叶斯证据（含 Occam 因子的边际似然）在稀疏数据下自动实现简约性-拟合度权衡，异构数据（如熔化温度与声子稳定性）可融合进统一后验相图并量化相边界位置不确定度，可复现基准套件可对其他反演算法（含超快光学重建）做对照评测，bayes_spec 以 MCMC/NUTS 输出自定义谱线模型完整后验并内建先验敏感性与模型比较、McFine 以 emcee 仿射不变系综 MCMC 输出超精细拟合 Tex/τ/v/σ 完整后验并显式量化参数简并，Bhattacharyya 距离/贝叶斯误差界可免训练预测光电混合系统下游分类精度，扰动自适应重要性采样免重新采样/拟合获得可信留一预测密度（ELPD）估计，贝叶斯顺序更新支持新评测证据增量并入后验实现连续学习、BayesFlow 把离散工作流搜索空间统一为后验分布上的采样问题、自适应序贯蒙特卡洛以 MCMC 重生核在重采样后恢复粒子多样性、贝叶斯层次建模的组间条件独立似然结构使数据删除可解析分解；摊销贝叶斯推理（仿真式推断/神经后验估计）在模拟器数据上一次性离线训练后对新观测毫秒级输出完整后验、k-hat 超阈值（分布外数据或模型错设）时回退到针对精确后验的 MCMC，AXE 类近似交叉验证以一次全数据 MCMC 拟合的后验均值与协方差替代固定效应+随机效应层次回归的逐簇重拟合；Gelman–Vehtari 贝叶斯工作流提供“问题构建→先验预测→SBC→拟合→后验预测→模型比较”的完整可复用流水线并以层次贝叶斯部分池化建模各事故年损失发展给出含尾部不确定度的准备金后验，高斯过程/核岭回归方差与核方法+贝叶斯线性回归的预测不确定度为力场能量/力预测提供误差棒、作为不确定性驱动主动学习（预测方差超阈值即触发 DFT 标注与再训练）的判据；本轮新增：贝叶斯联合参数优化/后验采样把自能与 Eliashberg 函数提取中电声、电电子、电杂质各通道参数与谱形状纳入统一后验联合反演，替代各通道手工赋值并量化不确定度。

## 参数表

| 参数 | 数值 | 出处 |
| --- | --- | --- |
| 实验噪声水平 σ（高斯与运动去模糊、图像修复、超分辨率四类噪声逆问题） | 0.05（无量纲） | arXiv:2407.11288 |
| LDMOS 功率晶体管 FOM 物理极限探索的目标击穿电压（BV）范围 | 30–50 V | arXiv:2308.09612 |

**库内方法卡回补参数**（2026-11-01，出处锚见行内 paper:/[[]] 标注）：
| 谐波数相对于偶极响应矩阵秩的条件 | N_HHG-r ≥ 1（无量纲计数；N_HHG 为谐波数，r 为偶极响应矩阵秩，摘要未分别给出二者数值） | arXiv 2608.09378 |
| arXiv 编号 | 2608.09378（编号） | arXiv 2608.09378 |
| 发表信息 | Phys. Rev. B 108, 174103 (2023), arXiv:2309.01271 | 核心要点 |
<!-- src:2026-2608_09378-parameter-dimension-aware-reconstruction-of-hhg-spectra-via -->
<!-- src:2023-2309_01271-bayesian-inference-of-composition-dependent-phase-diagrams -->

**库内方法卡回补参数**（2026-11-01，[[arXivID]] 均可验证）：
| 发表信息 | Phys. Rev. B 108, 174103 (2023), arXiv:2309.01271 | 核心要点 |
| 谐波数相对于偶极响应矩阵秩的条件 | N_HHG-r ≥ 1（无量纲计数；N_HHG 为谐波数，r 为偶极响应矩阵秩，摘要未分别给出二者数值） | arXiv 2608.09378 |
| 发表年份 | 2026 年 | [[2608.09378]] |
| 作者人数 | 3 人 | [[2608.09378]] |
| arXiv 编号 | 2608.09378（编号） | arXiv 2608.09378 |
<!-- src:2023-2309_01271-bayesian-inference-of-composition-dependent-phase-diag -->
<!-- src:2026-2608_09378-parameter-dimension-aware-reconstruction-of-hhg-spectr -->

## 适用边界

推断与优化结果依赖先验分布与似然/代理模型的选择，后验采样与超参数贝叶斯化的计算成本显著高于确定性方法；去卷积类泊松逆问题中前向算符病态致发射谱亚分辨高频分量仅被弱约束且经验贝叶斯对 Richardson-Lucy 参考谱先验构造敏感，扩散后验采样假定已知前向算符且 ζ_t 需固定采样步数做零样本微调，拉格朗日乘子约束 BO 的有效性依赖乘子自适应策略，BDMC 界面分类建立在 GMM 混合建模假设之上，跨维 RJMCMC 与边际似然模型比较的可靠性依赖采样混合效率（需 ESS/R-hat 类收敛诊断保障），基准套件结论仅在受控正向算子/噪声/先验失配设定下可迁移，谱线建模后验（bayes_spec、McFine）对先验规范敏感且参数简并的边缘后验解读依赖采样器混合质量，Bhattacharyya 距离/贝叶斯误差界给出的是贝叶斯误差的界而非精确分类精度，免重拟合 ELPD 估计的可信度依赖扰动自适应重要性采样对留一后验偏移的近似质量，贝叶斯顺序更新依赖各轮评测间似良模型的一致性，BayesFlow 式工作流后验采样以代理后验对离散搜索空间的充分覆盖与训练分布代表性为前提，SMC 重生核的效果依赖变异核选择且强似然偏移下权重退化仍可能发生，层次建模数据删除解析分解严格以组间条件独立的似然结构为前提，摊销贝叶斯毫秒级即时后验以模拟器生成数据对真实观测分布的覆盖为前提、k-hat 超阈值时须回退 MCMC 而重担小时级采样成本，AXE 类近似的可信度依赖其对逐簇重拟合结果的逼近质量；Gelman–Vehtari 工作流的可复用性依赖全流程逐阶段执行及其仿真与多次拟合的计算成本，层次贝叶斯准备金模型结论目前仅在 ILS 证券化场景系统验证，GP/KRR 方差与核方法+贝叶斯线性回归误差棒作为主动学习触发判据时跨相区外推可靠性取决于不确定度估计的校准质量且 DFT 标注与再训练成本显著；本轮新增边界：自能/Eliashberg 函数提取的多通道联合贝叶斯优化建立在电声/电电子/电杂质的通道分解模型假设之上、后验对谱形状参数化与各通道耦合建模方式敏感，且该工作流、层次准备金模型、力场主动学习与多通道自能提取证据均为简报级线索，细节待回原文核实。

## 代表作

- arXiv:2512.02495
- arXiv:2407.11288
- arXiv:2308.09612
- arXiv:2606.24971
- arXiv:2510.14656
- arXiv:2503.03007
- arXiv:2404.05671
- arXiv:2506.18802

## 证据日志

- 2026-09-26｜r38｜回原文｜[paper:2024-2407.11288-zero-shot-adaptation-for-approximate-posterior-sampling-of-d] 超参数贝叶斯化（引导系数随机化+先验）：对 ζ_t 引入先验并维持近似后验，实现噪声水平未知时稳健的引导强度选择。
- 2026-09-27｜r43｜回原文｜[paper:2023-2308.09612-constrained-bayesian-optimization-using-a-lagrange-multiplie] 拉格朗日乘子约束贝叶斯优化：把约束以乘子并入目标函数，使约束 BO 退化为标准 BO，可直接调用现成 BO 库而无需约束专用采集函数。
- 2026-09-27｜r44｜回原文｜[paper:2026-2606.24971-empirical-bayes-unfolding-of-γ-ray-spectra] 贝叶斯泊松逆问题框架：把谱去卷积写成泊松似然×先验的后验推断，使噪声模型与计数统计严格一致，可直接迁移到任何光子计数型测量。
- 2026-09-27｜r44｜回原文｜[paper:2026-2606.24971-empirical-bayes-unfolding-of-γ-ray-spectra] 经验贝叶斯（边际似然超参数估计）：由数据自动确定正则/先验强度，回避传统去卷积中依赖人为调参与交叉验证的痛点。
- 2026-10-02｜r48｜仅简报｜[paper:2025-2510.14656-inverse-problems-for-partial-differential-equations-with-jum] 贝叶斯混合聚类 (BDMC)：GMM的贝叶斯变体，为界面分类与成分数选择提供不确定性量化。
- 2026-10-03｜r53｜仅简报｜[paper:2025-2503.03007-benchmarking-diffusion-annealing-based-bayesian-inverse-prob] 贝叶斯逆问题基准套件构建方法：给出统一控制正向算子、噪声与先验失配的可复现评测管线，可作为其他反演算法（含超快光学重建）的对照标准。
- 2026-10-03｜r53｜仅简报｜[paper:2024-2404.05671-hybrid-geometry-adaptive-mcmc-for-bayesian-inference-in-high] 贝叶斯参数反演框架：对耦合参数给出完整后验分布与不确定性量化，适用于噪声观测下的格点模型参数估计。
- 2026-10-03｜r53｜仅简报｜[paper:2024-2404.05671-hybrid-geometry-adaptive-mcmc-for-bayesian-inference-in-high] MCMC收敛诊断（ESS/R-hat）：用于量化混合采样器的混合效率与后验估计可靠性。
- 2026-10-03｜r53｜仅简报｜[paper:2025-2506.18802-trans-dimensional-hamiltonian-model-selection-and-parameter] Reversible-jump MCMC (RJMCMC)：实现不同维数参数空间（不同哈密顿项数）间的细致平衡跳转，把'模型选择'本身纳入后验采样，而非先验固定模型。
- 2026-10-03｜r53｜仅简报｜[paper:2025-2506.18802-trans-dimensional-hamiltonian-model-selection-and-parameter] Bayesian evidence / marginal likelihood 模型比较：以边缘似然（含 Occam 因子）对不同维数模型定量打分，在稀疏数据下自动实现简约性-拟合度的权衡。
- 2026-10-03｜r53｜仅简报｜[paper:2023-2309.01271-bayesian-inference-of-composition-dependent-phase-diagrams] 贝叶斯相图推断/模型校准：把熔化温度与声子稳定性两类异构数据统一到后验相图中，并量化相边界位置的不确定度
- 2026-10-03｜r54｜仅简报｜[paper:2024-2411.00924-bayes_spec-a-bayesian-spectral-line-modeling-framework-for-a] 贝叶斯参数推断（MCMC/NUTS）：对自定义谱线模型参数给出完整后验分布与置信区间，替代传统点估计拟合。
- 2026-10-03｜r54｜仅简报｜[paper:2024-2411.00924-bayes_spec-a-bayesian-spectral-line-modeling-framework-for-a] 先验规范与贝叶斯模型比较：框架内建先验敏感性与模型比较能力，可用于量化参数简并与模型选择。
- 2026-10-03｜r54｜仅简报｜[paper:2024-2409.03835-mcfine-python-based-monte-carlo-multi-component-hyperfine-st] MCMC 贝叶斯参数估计（emcee 仿射不变系综采样）：给出 Tex/τ/v/σ 的完整后验分布与不确定度，显式量化超精细拟合中的参数简并。
- 2026-10-10｜r63｜仅简报｜[paper:2026-2608.10304-what-should-a-linear-optical-frontend-compute-assessing-the] Bhattacharyya距离/贝叶斯误差界：作为免训练度量预测光电混合系统下游分类精度，直接量化光学前端的特征提取质量。
- 2026-10-18｜r82｜仅简报｜[paper:2024-2402.08151-perturbative-adaptive-importance-sampling-for-bayesian-loo-c] 免重拟合贝叶斯模型比较（ELPD 估计）：在不再采样的前提下获得可信的留一预测密度，可用于低成本的模型选择与验证。
- 2026-10-18｜r83｜仅简报｜[paper:2025-2504.15211-position-bayesian-statistics-facilitates-stakeholder-partici] 贝叶斯更新/顺序推断：新评测证据可增量并入后验，实现评估的连续学习而无需从头重跑评测。
- 2026-10-18｜r83｜仅简报｜[paper:2026-2601.22305-bayesflow-a-probability-inference-framework-for-meta-agent-a] 贝叶斯后验采样：把离散的工作流搜索空间统一为后验分布上的采样问题，提供了区别于贪心生成与网格搜索的概率视角。
- 2026-10-18｜r83｜仅简报｜[paper:2025-2501.07685-adaptive-sequential-monte-carlo-for-structured-cross-validat] MCMC rejuvenation核：重采样后对粒子施加变异更新，恢复样本多样性、抑制SMC路径上的权重退化。
- 2026-10-18｜r83｜仅简报｜[paper:2025-2501.07685-adaptive-sequential-monte-carlo-for-structured-cross-validat] 贝叶斯层次建模：组间条件独立的层次似然结构使数据删除可解析分解，是桥接方案高效可行的前提。
- 2026-10-18｜r84｜仅简报｜[paper:2026-2409.04332-amortized-bayesian-workflow] 摊销贝叶斯推理（仿真式推断 / 神经后验估计）：在模拟器生成的数据上一次性离线训练，之后对新观测即时输出完整后验分布，把贝叶斯推断成本从小时级采样降到毫秒级前向传播。
- 2026-10-18｜r84｜仅简报｜[paper:2026-2409.04332-amortized-bayesian-workflow] MCMC 回退采样：当 k-hat 超阈值（摊销结果不可信，典型为分布外数据或模型错设）时切换到针对精确后验的 MCMC，保证最坏情况下的统计正确性。
- 2026-10-18｜r84｜仅简报｜[paper:2024-2407.19779-approximate-cross-validated-mean-estimates-for-bayesian-hier] 贝叶斯层次回归模型（固定效应+随机效应）：本文建模框架，其分层/聚类结构正是精确交叉验证必须逐簇重拟合、成本高昂的根源。
- 2026-10-18｜r84｜仅简报｜[paper:2024-2407.19779-approximate-cross-validated-mean-estimates-for-bayesian-hier] MCMC 后验抽样：只需一次全数据 MCMC 拟合即可提取 AXE 所需的后验均值与协方差矩阵。
- 2026-10-18｜r85｜仅简报｜[paper:2024-2407.14666-a-bayesian-workflow-for-securitizing-casualty-insurance-risk] Gelman–Vehtari 贝叶斯工作流：提供'问题构建→先验预测→SBC→拟合→后验预测→模型比较'的完整可复用流水线，本文首次系统应用于 ILS 证券化场景。
- 2026-10-18｜r85｜仅简报｜[paper:2024-2407.14666-a-bayesian-workflow-for-securitizing-casualty-insurance-risk] 层次贝叶斯损失发展/准备金模型：以部分池化刻画各事故年损失发展的共性与个体差异，给出最终损失与准备金的后验分布（含尾部不确定度）。
- 2026-10-18｜r85｜仅简报｜[paper:2019-1903.09613-phase-transitions-of-hybrid-perovskites-simulated-by-machine] 贝叶斯推断不确定度估计（高斯过程/核岭回归方差）：为力场的能量/力预测提供误差棒，作为触发在线采样的判据，是保证跨相区外推可靠性的关键。
- 2026-10-18｜r85｜仅简报｜[paper:2024-2203.03824-uncertainty-aware-molecular-dynamics-from-bayesian-active-le] 不确定性驱动的贝叶斯主动学习：MD中预测方差超阈值即触发DFT标注与再训练，使训练集自动聚焦于相变等罕见关键构型。
- 2026-10-18｜r85｜仅简报｜[paper:2024-2402.13450-on-the-fly-machine-learned-force-fields-for-warm-dense-matte] 核方法 + 贝叶斯线性回归力场：以核描述符映射能量/力并天然输出预测不确定性，作为主动学习的触发判据
- 2026-10-30｜r102｜仅简报｜[paper:2025-2508.13845-extraction-of-the-self-energy-and-eliashberg-function-from-a] 贝叶斯推断（联合参数优化/后验采样）：对电声、电电子、电杂质各通道参数与谱形状联合优化，替代手工赋值并量化不确定度。

<!-- /methods-settle:v1 -->

<!-- linsai-wikilinks -->
## 关联概念

- [[2026-2608_09378-parameter-dimension-aware-reconstruction-of-hhg-spectra-via]]
- [[2402.08151]]
- [[2404.05671]]
- [[2407.11288]]
- [[2506.18802]]
- [[2508.13845]]
- [[2608.09378]]
- [[Holder]]
- [[Perturbative adaptive importance sampling for Bayesian LOO cross-validation]]
- [[Trans-dimensional Hamiltonian 模型选择与参数估计笔记]]
- [[arXivID]]
- [[协方差矩阵]]
- [[混合几何自适应MCMC在高阶Ising模型贝叶斯推断中的应用]]
- [[物理信息神经网络（PINN）]]
<!-- /linsai-wikilinks -->

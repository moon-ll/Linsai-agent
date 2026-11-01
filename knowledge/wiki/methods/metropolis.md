---
title: "Metropolis-Hastings within-model sampling"
type: "methods"
created: "2026-10-03T16:45:50Z"
updated: "2026-11-01T04:55:12Z"
tags: ["方法学", "#type/method"]
related: ["1804.09583", "2404.05671", "2506.18802", "HHG反演方法学", "TDSE", "Trans-dimensional Hamiltonian 模型选择与参数估计笔记", "arXivID", "bayesian-inference", "混合几何自适应MCMC在高阶Ising模型贝叶斯推断中的应用", "贝叶斯反演"]
source_raw: ""
growth_stage: "seedling"
confidence: 0.5
updated_at: "2026-10-03T16:45:50Z"
settled_count: 1
---

<!-- methods-settle:v1 -->

## 原理

在固定模型维数下用 Metropolis-Hastings 类 MCMC 采样更新参数后验，为参数估计提供置信区间与不确定度量化；其全局探索效率可由基于链历史协方差自适应构造提议分布的自适应 Metropolis-Hastings（AMH）提升，以应对高维耦合参数空间。

## 参数表

**库内方法卡回补参数**（2026-11-01，[[arXivID]] 均可验证）：
| DFT 设置 | GPAW + PAW + 平面波，截断 600 eV，PBE+U，Γ-centered 6×12 k 网格，SOC 非自洽包含；弛豫至力 <0.05 eV/Å；U ∈ [0,5] eV 施加于 TM d 轨道 | 研究方法 
| MC 设置 | Metropolis，2 原子最小胞，100,000 MC 步（后 20,000 步取平均），比热有限差分，Lorentzian 拟合峰位取 T_N | 研究方法 
| 最佳拟合交换参数 | FePS₃（U=2 eV）J₁/J₂/J₃ = 2.1/−0.21/−2.6 meV（实验 2.92/−0.08/−1.92）；NiPS₃（U=3 eV）2.6/0.32/−14 meV（实验 3.8/−0.2/−13.8）；MnPS₃（U=3 eV）−1.42/−0.081/−0.52 meV（实验 −1.54/−0.14/−0.36） | 主要发现 
| 各向异性低估 | DFT 预测 A = 0.101/−0.018/−0.0035 meV vs 实验 2.66/0.3/0.009 meV（低 1–2 个数量级，符号仅 FePS₃ 正确）；改用实验晶格几乎不变（FePS₃ A=0.116 meV） | 主要发现 
| U 依赖 | J 随 U 单调下降（FePS₃ J₂ 从 U=1 eV 的 ~16 meV 降至 U=5 eV 的 ~2.3 meV）；MnPS₃ 的 T_N 可在数 K 到 >100 K 间浮动；MnPS₃ 磁振子带宽 U=3 eV 时 ~12 meV（与 Wildes 1998 一致） | 主要发现 
| He 基准 | 75–110 eV 范围 shake-down/shake-up 相对延迟与 TDSE+实验误差棒内一致；单 Dyson 2s 轨道 vs 完整 n=2+3 壳层差 <1 as | 主要发现·氦 benchmark 
| 5CH₃EtI 演示 | 4d I 轨电离 @93 eV；12 分子取向+20° 探测器锥；取向依赖延迟显著（沿 I-C 连线 > 垂直方向） | 主要发现·5CH₃EtI 演示 
| 数值细节 | 分子用 Gamess/QChem HF/CIS/EOM-CCSD；4d I 轨 cc-pVTZ+MCP 描 36 内核电子；Metropolis 采样（|值|接受概率/符号权重） | 研究方法·数值实现 
| 采样器设置 | Gaussian 滤波窗 f(t) = e^(−σ_E²t²/2)·√(σ_E√(2/π))；速率 Metropolis 型或 Gaussian 型（KMS 型细致平衡）；基准模型：周期/全连接横场 Ising，J = 1、h = 0.5；σ_E = 1（C = −β/2） | 研究方法·体系与对象 / 数值基准 
| 数值协议 | 基准网格 n ∈ {3,5,7}、β ∈ {0.5,1.0,1.5}；纯态轨迹法、每条独立 Haar 随机初态、δ = 10⁻²；每 10³ 步评估规则、需 ≥50 新接受跃迁；N_runs = 100、95% Student-t 区间；容差 I 族 P_Λ = 2.0×10⁻²、FC 族 1.3×10⁻²（族内不随 n、β 变化） | 研究方法·数值基准 / 容差标定 
<!-- src:2103.04474 -->
<!-- src:1804.09583 -->
<!-- src:2026-2608_02038-floquet-topological-state-induced-by-light-driven-band -->

**canonical 升级**（2026-11-01，教科书级方法要素，引用已核实）：
Metropolis-Hastings 采样以接受概率 α = min(1, p(x′)/p(x)) 构造马尔可夫链，使链的平稳分布即目标分布——贝叶斯反演（[[HHG反演方法学]]）后验采样的基础算法。

| 要素 | 内容 | 出处 |
| --- | --- | --- |
| 接受率 | α = min(1, p(x′)L(x′)/p(x)L(x)) | [1] |
| 提议 | 对称提议分布（高斯随机步）最简；步长调到接受率 ~25-50% | [1] |
| 收敛诊断 | 链长/自相关时间/Gelman-Rubin R̂ | [1] |

✅ 后验采样、参数不确定度报告。
❌ 高维（>10 参数）效率低（需 HAMC/NUTS 或代理模型）；多峰后验需多链。

- N. Metropolis, A. W. Rosenbluth, M. N. Rosenbluth, A. H. Teller, E. Teller, "Equation of state calculations by fast computing machines," J. Chem. Phys. 21, 1087 (1953). https://doi.org/10.1063/1.1699114

## 适用边界

仅在固定模型维数内更新参数后验，不能进行跨模型比较与选择（需转维/trans-dimensional 方法）；标准 MH 在高维强耦合参数下混合缓慢、需大量后验评估、计算成本高，需自适应提议或混合几何策略缓解。

## 代表作

- arXiv:2506.18802
- arXiv:2404.05671

## 证据日志

- 2026-10-03｜r53｜仅简报｜[paper:2025-2506.18802-trans-dimensional-hamiltonian-model-selection-and-parameter] Metropolis-Hastings within-model sampling：在固定模型维数下更新参数后验，为参数估计提供置信区间与不确定度量化。
- 2026-10-03｜r53｜仅简报｜[paper:2024-2404.05671-hybrid-geometry-adaptive-mcmc-for-bayesian-inference-in-high] 自适应Metropolis-Hastings（AMH）：基于链历史协方差自适应提议分布，为高维耦合参数提供高效全局探索。

<!-- /methods-settle:v1 -->

<!-- linsai-wikilinks -->
## 关联概念

- [[1804.09583]]
- [[2404.05671]]
- [[2506.18802]]
- [[HHG反演方法学]]
- [[TDSE]]
- [[Trans-dimensional Hamiltonian 模型选择与参数估计笔记]]
- [[arXivID]]
- [[bayesian-inference]]
- [[混合几何自适应MCMC在高阶Ising模型贝叶斯推断中的应用]]
- [[贝叶斯反演]]
<!-- /linsai-wikilinks -->

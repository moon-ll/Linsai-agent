---
title: "Berry 曲率偶极（BCD）分析"
type: "methods"
created: "2026-10-04T10:21:49Z"
updated: "2026-11-08T05:06:52Z"
tags: ["方法学", "#type/method"]
related: ["2024-2411.16675-fully-nonequilibrium-hall-response-from-berry-curvature", "2026-2607.01519-nonperturbative-nonlinear-hall-effect-in-nonequilibrium-stea", "2026-2607_13863-ultrafast-altermagnetophononics", "2505.16999", "2510.01727", "2510.16672", "2603.29106", "Berry", "Berry 曲率", "Berry曲率", "Berry曲率偶极", "Han", "Wang", "arXivID", "arpes"]
source_raw: ""
growth_stage: "mature"
confidence: 0.5
updated_at: "2026-10-30T19:40:50Z"
settled_count: 2
---

<!-- methods-settle:v1 -->

## 原理

Berry 曲率偶极（BCD）分析以动量空间中 Berry 曲率分布的一阶矩描述非中心对称体系的二阶响应，解析框架可推广至温度梯度驱动的横向非线性能斯特/热输运并与电学非线性霍尔形成互补读出通道，光驱动体系亦存在 Berry 曲率闭式公式可定位能隙处曲率热点；新证据进一步将其明确定位为弱场半经典基准理论——该基准在强场完全非平衡区被非微扰理论对照检验并证明失效。

## 参数表

**库内方法卡回补参数**（2026-11-01，[[arXivID]] 均可验证）：
| 关键数据 | hBN 五次谐波（5ω）转换效率 ~4×10⁻⁵（作者称该谐波次数纪录值）；纯圆偏振发射 | 核心要点 
| 发表信息 | PRL 135, 166902 (2025)；arXiv:2510.16672；北大刘开辉/洪昊团队 | 来源 |
| 计算设置 | VASP PAW；PBE+D3（校验 r2SCAN+rVV10 meta-GGA）；15×15×3 Monkhorst-Pack（含 Γ）；Gaussian smearing 0.05 eV；截断 400 eV；晶格 a = 2.461 Å、c = 10.061 Å（实验值）；层间 vdW 距离 3.354 Å（比石墨 3.473 Å 小 3.5%） | 研究方法·计算设置 
| DSS 曲率定量 | L=18 平板弯曲深度 20 meV；L=60 平板 34 meV（PBE）；r2SCAN+rVV10 L=60 为 36 meV；半无限 (001) 表面 38 meV——与 ARPES 实验 32 meV（Zhang et al., PNAS 121, e2410714121）符合良好 | 主要发现与核心结论 
| IQG 空间分辨 | |Ω|/TrG 呈凸形分布：K̄ 中心 ≈0.96（r2SCAN+rVV10 下 0.958，泛函差异极小、稳健）；DSS 内环严格 = 1；偏离机理：TrG 峰比 |Ω| 峰更宽（外环贡献）、近 K 点 |Ω| 衰减更快；+0.03 Å⁻¹ 朝 M 方向比 −0.03 Å⁻¹ 朝 Γ 方向更接近 1（节线投影为三角非圆）；K′ 谷行为相同但旋转 30° | 主要发现与核心结论 
| 拓扑与表面态 | 无 SOC：K 点附近沿 kz 螺旋手性节线、(001) 投影为环绕 K̄ 三角扭曲节线环；含 SOC 节线带隙仅 0.03 meV；Wilson loop：kz=0.0 与 0.5 平面均非平凡（奇数绕数）→ Z2w3 = 1、Z4 = 0（石墨烯层 QSH 态堆垛）；侧表面 E_F−1.5 eV 两个表面狄拉克点（Γ̄N 与 ȲN，TRS 保护、偶数个确认弱 TI 体边对应） | 主要发现与核心结论 
| 定量结果 | tMoTe₂ 轨道磁化 ~1 μB/莫尔胞，非单调转角依赖 | 主要发现与核心结论 
| 发表 | Liu, Wang, Zhang, Cao & Xiao, Phys. Rev. Lett. 136, 166606 (2026) | 阅读笔记 
| 双色 THz 频率 | ω₁ = 1.37 THz，ω₂ = 5.00 THz（满足 ω₁ = Ω_E2g/2 与 ω₁+ω₂ = Ω_E2g+Ω_B1g 和频共振） | 研究方法 4 
| 泵浦偏振 | 两束分别沿 [100] 与 [001] | 研究方法 4 
<!-- src:2025-2510_16672-phase-matching-of-high-harmonic-generation-in-twisted- -->
<!-- src:2026-2607_28491-drumhead-surface-states-of-rhombohedral-graphite-with- -->
<!-- src:2510.01727 -->
<!-- src:2026-2607_13863-ultrafast-altermagnetophononics -->

## 适用边界

BCD 仅在空间反演破缺（时间反演可保持）体系中非零；其电场与温度梯度驱动的解析表达均基于半经典小扰动弱场展开，新证据将其失效边界明确定位于强场完全非平衡区、Berry 曲率热点附近以及弛豫时间动量依赖的情形（需非微扰/完全非平衡处理替代），光驱动闭式曲率结果另依赖特定能带模型近似。

## 代表作

- paper:2025-2505.16999-nonlinear-thermal-and-thermoelectric-transport-from-quantum
- paper:2026-2603.29106-exploring-non-trivial-band-structure-and-spin-polarizations
- paper:2024-2411.16675-fully-nonequilibrium-hall-response-from-berry-curvature
- paper:2026-2607.01519-nonperturbative-nonlinear-hall-effect-in-nonequilibrium-stea

## 证据日志

- 2026-10-04｜r58｜仅简报｜[paper:2025-2505.16999-nonlinear-thermal-and-thermoelectric-transport-from-quantum] Berry 曲率偶极（BCD）分析：给出温度梯度驱动下横向非线性能斯特/热输运信号的解析表达，与电学非线性霍尔形成互补读出通道。
- 2026-10-04｜r58｜仅简报｜[paper:2026-2603.29106-exploring-non-trivial-band-structure-and-spin-polarizations] Berry 曲率解析计算：给出光驱动体系 Berry 曲率的闭式公式，定位能隙处的曲率热点及其随光场演化。
- 2026-10-30｜r101｜仅简报｜[paper:2024-2411.16675-fully-nonequilibrium-hall-response-from-berry-curvature] Berry曲率偶极（BCD）二阶响应框架：作为弱场基准被对照检验，并被证明在强场完全非平衡区失效。
- 2026-10-30｜r101｜仅简报｜[paper:2026-2607.01519-nonperturbative-nonlinear-hall-effect-in-nonequilibrium-stea] Berry 曲率偶极（BCD）半经典理论：作为本文对照与超越的基准，其失效边界（强场、热点附近、弛豫时间动量依赖）被明确定位。

<!-- /methods-settle:v1 -->

<!-- linsai-wikilinks -->
## 关联概念

- [[2024-2411.16675-fully-nonequilibrium-hall-response-from-berry-curvature]]
- [[2026-2607.01519-nonperturbative-nonlinear-hall-effect-in-nonequilibrium-stea]]
- [[2026-2607_13863-ultrafast-altermagnetophononics]]
- [[2505.16999]]
- [[2510.01727]]
- [[2510.16672]]
- [[2603.29106]]
- [[Berry]]
- [[Berry 曲率]]
- [[Berry曲率]]
- [[Berry曲率偶极]]
- [[Han]]
- [[Wang]]
- [[arXivID]]
- [[arpes]]
<!-- /linsai-wikilinks -->

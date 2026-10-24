---
title: "统一Hamiltonian框架的rt-TDDFT"
type: "methods"
created: "2026-08-22T06:00:35Z"
updated: "2026-10-23T23:42:04Z"
tags: []
related: ["1711.05783", "1809.06264", "2024）", "2025-2508_12563-enhancing-cutoff-energy-of-solid-high-harmonic-generation-fr", "2025-2512_01712-effects-of-zero-point-motion-in-the-high-harmonic-generation", "2026-2604_25483-probing-sliding-ferroelectricity-in-bilayer-t-_-ma", "2109.07693", "2307.14090", "2401.09884", "2401.12929", "2407.16350", "2407.17917", "2505.19894", "2508.12563", "2510.15207", "2512.01712", "2603.05346", "2603.19875", "2604.25483", "2610.19967", "66", "Berry曲率", "Floss et al. 2021: Si与金刚石在近/中红外驱动下的高次谐波产生（TDDFT研究）", "Many-body enhancement of high-harmonic generation in monolayer MoS2", "Nature 626", "Unveiling the Role of Electron-Phonon Scattering in Dephasing High-Order Harmonics in Solids", "拓扑绝缘体", "激光驱动晶体中 interband Berry 相位的实验观测（Uzan-Narovlansky et al.", "相位匹配", "高次谐波产生"]
source_raw: ""
growth_stage: "mature"
confidence: 0.9
source_reliability: "reliable"
sources: ["{"title": "briefing-2026-08-02.md", "source_type": "briefing"}"]
updated_at: "2026-10-23T23:42:04Z"
settled_count: 31
aliases: ["rt-TDDFT", "real-time TDDFT", "TDDFT", "time-dependent density functional theory", "含时密度泛函", "实时含时密度泛函"]
---

<!-- methods-settle:v1 -->

## 原理

统一Hamiltonian框架的rt-TDDFT通过实时传播含时Kohn-Sham/TDSE方程追踪强场电子动力学【原有要点保留】，通道完备性要点依然成立——实时传播Kohn-Sham轨道直接给出含时宏观电流的傅里叶谱，带内与带间HHG发射通道同时天然包含而无需通道分离假设，与需人为分解电流通道的SBE/两带模型路线互补；Floquet拓扑分支——TDDFT含时模拟在双色（ω–2ω）圆偏振强场下第一性原理重现光修饰能带结构与光电子谱，把光致Floquet拓扑绝缘体态的亚周期响应拆分为Floquet杂化隙贡献与多光子边带贡献并予以区分，与既有Floquet-Bloch激光缀饰PDOS路线（瞬时成键分析）、拓扑诊断分支及谷电子学分支互补；本轮新增交错磁自旋动力学分支——RT-TDDFT直接模拟线偏激光脉冲下RuO2的飞秒级自旋动力学，给出光致净磁化随时间的完整演化与幅值（约0.2 μB/晶胞），把该框架从电荷/谐波动力学扩展至光致磁化的时域量化层（新分支为简报级证据未回原文；关联/退相/强场定量外推性未明）。

## 参数表

| 参数 | 数值 | 出处 |
| --- | --- | --- |
| ω 光子能量（实验基准） | 0.8 eV（1550 nm，213 fs FWHM） | paper:2024-2407.17917 |
| 2ω 光子能量（实验基准） | 1.6 eV（775 nm，110 fs FWHM） | paper:2024-2407.17917 |
| 重复率（实验基准） | 80 MHz | paper:2024-2407.17917 |
| 材料体系（Floquet分支实验对标） | 外延单层石墨烯/碳化硅 | paper:2024-2407.17917 |
| 库仑关联诱导的离共振HHG谱增强 | 约2个数量级（离共振条件下，含关联相对不含关联设置） | paper:2026-2603.19875-influence-of-coulomb-correlations-on-high-harmonic-generatio |
| 光致净磁化幅值（线偏激光脉冲下RuO2飞秒自旋动力学模拟） | 约0.2 μB/晶胞 | paper:2025-2502.01258-magnetizing-altermagnets-by-ultrafast-asymmetric-spin-dynami |

## 适用边界

Floquet TI分支仅在石墨烯单一材料、0.8/1.6 eV双色圆偏振实验条件下确证，其判据精度依赖绝热交换关联近似在Floquet态含时微扰谱中的可靠性（未回原文核验），向其他材料、强场极限、亚周期分辨量与含关联/退相效应外推未明；通道完备性要点仅简报级（arXiv:2008.07131），'无需通道分离假设'意味着谱中带内/带间贡献天然混合、逐谐波通道归因仍需额外分解分析；本轮新增交错磁自旋动力学分支亦仅简报级（arXiv:2502.01258），仅在RuO2、线偏激光脉冲条件下确证，净磁化幅值精度依赖自旋极化交换关联近似与自旋-轨道耦合的处理，向其他交错磁体、圆/椭圆偏振场及更强场极限的外推未明，且该分支尚未与拓扑诊断分支的强场HHG谱/偏振对比层衔接；其余边界保留（绝热平均场缺关联/退相、X射线波段需全极小耦合速度规范、宏观传播需TDDFT×麦克斯韦单向方程多尺度耦合、态密度路线依赖Floquet周期驱动与10–15光周期假设、核量子效应一/三维差异、缺陷/掺杂/异质界面等简报级分支泛函与外场参数未核验）。

## 代表作

- arXiv:2407.17917
- arXiv:2508.00610
- arXiv:2606.10701
- arXiv:1908.10941
- arXiv:1705.10707
- arXiv:2609.16441
- arXiv:2609.11138
- arXiv:2502.01258

## 证据日志

- 2026-10-04｜r56｜仅简报｜[paper:2018-1711.05783-high-harmonic-generation-in-solids-with-and-without-topologi] 含时密度泛函理论（一维实空间 TDDFT）：直接传播激光驱动下有限链的全非线性 Kohn-Sham 动力学并输出谐波谱，绕开微扰论与两带近似的局限。
- 2026-10-04｜r56｜仅简报｜[paper:2026-260929284-strong-field-driven-non-linear-electron-dynam] real-time time-dependent density functional theory (RT-TDDFT)：实时传播含时Kohn-Sham轨道，直接模拟共轭分子在非微扰强场下的非线性电子动力学与强度依赖响应。
- 2026-10-04｜r57｜回原文｜[paper:2026-2603.05346-pulse-duration-sensitive-high-harmonics-and-attosecond-local] 含时固体电子动力学模拟（TDDFT/半导体布洛赫方程/Houston基轨迹分析）：可复现脉宽敏感性与局部手性光起源，并分离带内电流、带间极化与量子相位的贡献。
- 2026-10-04｜r57｜仅简报｜[paper:2024-2407.16350-many-body-enhancement-of-high-harmonic-generation-in-monolay] TDDFT绝热局域近似基线对比：独立粒子基线凸显缺失的激子增强，量化多体修正对谐波谱形与强度的影响。
- 2026-10-04｜r58｜仅简报｜[paper:2026-2603.29641-pulse-duration-sensitive-high-harmonics-in-chiral-topologica] 含时密度泛函理论（TDDFT）：在第一性原理层面复现并解释RhSi的HHG截止扩展至43–59 eV，量化多带耦合的贡献。
- 2026-10-09｜r61｜仅简报｜[paper:2026-qnxw-xh8m-phonon-induced-lattice-modulation-for-high-order-harmonic-ge] 固态HHG实时演化模拟（TDDFT或半导体布洛赫方程/Houston基，据摘要推断）：量化不同声子振幅与模式下谐波产率、截止阶次的系统变化。
- 2026-10-10｜r65｜仅简报｜[paper:2024-2307.14090-observation-of-interband-berry-phase-in-laser-driven-crystal] 第一性原理含时模拟（TDDFT）：为实验重构的几何相位与谐波偏振结构提供无参数对照。
- 2026-10-10｜r65｜仅简报｜[paper:2024-2409.10745-a-snapshot-of-time-dependent-density-functional-theory] 含时密度泛函理论（TDDFT, Runge-Gross/van Leeuwen框架）：本文厘清TDDFT作为含时多体电子动力学的精确原理框架，其全部精度瓶颈集中在交换关联近似上。
- 2026-10-10｜r66｜仅简报｜[paper:2024-2409.04904-a-meta-generalized-gradient-approximation-based-time-depende] mBSE-f 核（修正 Bethe-Salpeter-TDDFT 核）：以静态余项 f 加裸交换核近似 BSE，在 TDDFT 框架内重现激子峰与局域场效应
- 2026-10-10｜r66｜仅简报｜[paper:2024-2409.04904-a-meta-generalized-gradient-approximation-based-time-depende] TDDFT 线性响应光吸收：计算复介电函数与吸收谱的直接框架，可与实验光谱逐峰对比
- 2026-10-10｜r67｜仅简报｜[paper:2022-2204.05290-enhanced-high-order-harmonics-through-periodicity-breaks-fro] 含时密度泛函理论（TDDFT）：在一维链上实时传播强场下电子动力学并计算谐波谱，是识别两种增强机制的基准工具。
- 2026-10-10｜r67｜仅简报｜[paper:2021-2109.07693-high-order-harmonic-generation-in-semiconductors-driven-at-n] 含时密度泛函理论（td-Kohn-Shan传播）：为Si与金刚石HHG提供从头算谐波谱与能带分辨的强场载流子动力学，可直接对标简化模型。
- 2026-10-10｜r67｜仅简报｜[paper:2024-2401.12929-unveiling-the-role-of-electron-phonon-scattering-in-dephasin] TDDFT（含时密度泛函理论）：提供无自由参数的完全相干 HHG 基准，证明纯相干动力学无法再现波长依赖的产率标度。
- 2026-10-11｜r69｜回原文｜[paper:2025-2510.15207-solid-state-high-order-harmonic-generation-emerging-frontier] 含时密度泛函理论（TDDFT）：第一性原理验证谐波谱、偏振与材料依赖，校准紧束缚/二能级模型。
- 2026-10-11｜r70｜仅简报｜[paper:2019-2603.21549-high-harmonic-generation-from-spin-polarised-defects-in-soli] 含时密度泛函理论（TDDFT）：在含缺陷超胞中传播 Kohn-Sham 态并计算强场偶极/电流，直接给出缺陷对 HHG 谱的调制。
- 2026-10-11｜r73｜回原文｜[paper:2025-2506.10701-time-dependent-gaussian-basis-sets-for-many-body-systems-usi] TDHF/TDDFT 均场传播：在均场多体框架下验证方法对非微扰强场动力学的稳定性与收敛性。
- 2026-10-11｜r73｜回原文｜[paper:2024-2408.10806-high-purity-valley-polarized-currents-induced-by-bichromatic] 实时含时密度泛函理论（real-time TDDFT）：第一性原理直接模拟双色强场下单层两谷的带间激发与谷分辨电流，给出谷极化纯度的定量结果。
- 2026-10-16｜r74｜仅简报｜[paper:2024-1809.06264-enhanced-high-order-harmonic-generation-in-donor-doped-band] 含时密度泛函理论（TDDFT）：提供掺杂带隙材料中带隙内杂质态与全谐波谱的第一性原理模拟证据，是量化数个量级增强的核心工具。
- 2026-10-17｜r75｜仅简报｜[paper:2026-aea1b4-high-harmonic-generation-in-topological-materials-a-comprehe] TDDFT第一性原理模拟：在Bi2Se3等拓扑绝缘体中实现表面态与体相谐波贡献的分离，是检验拓扑特异性的关键理论工具。
- 2026-10-17｜r75｜仅简报｜[paper:2024-s41524-024-01399-z-enhanced-high-harmonic-efficiency-through-phonon-assisted-ph] 实时含时密度泛函理论（real-time TDDFT）：提供hBN强场下电子动力学与谐波发射的第一性原理全场模拟框架。
- 2026-10-17｜r75｜仅简报｜[paper:2024-s41524-024-01399-z-enhanced-high-harmonic-efficiency-through-phonon-assisted-ph] Ehrenfest动力学（TDDFT+经典核运动）：显式包含相干光学声子对电子结构的实时调制，是揭示声子-电子耦合效应的最小自洽方案。
- 2026-10-17｜r76｜仅简报｜[paper:2025-s41598-025-24538-y-controlling-isolated-attosecond-pulse-generation-in-mose2-us] 实时含时密度泛函理论（Octopus）：从头算模拟单层 MoSe2 强场谐波与阿秒发射，自洽包含带间极化与带内电流，避开 SFA 近似
- 2026-10-17｜r77｜仅简报｜[paper:2026-2610.19967-high-harmonic-generation-probes-quantum-nuclear-fl] 核快照系综上的实时 TDDFT 谱计算与系综平均：对每个构型计算 HHG 再非相干平均，建立“氢键几何分布→谐波谱”的定量映射。
- 2026-10-17｜r77｜仅简报｜[paper:2026-2603.19875-influence-of-coulomb-correlations-on-high-harmonic-generatio] 实时含时密度泛函理论：在含与不含库仑关联两种设置下实时传播，直接量化关联对HHG谱的影响（离共振下约两个数量级增强）。
- 2026-10-17｜r80｜仅简报｜[paper:2025-2402.16501-beyond-electric-dipole-treatment-of-light-matter-interaction] 实时含时密度泛函理论（real-time TDDFT，从头算实时传播）：在完整最小耦合哈密顿量下求解强场固体动力学，直接给出包含横向分量的偏振分辨谐波谱。
- 2026-10-17｜r80｜仅简报｜[paper:2024-2408.04690-the-attoscience-of-strong-field-driven-solids] 含时密度泛函理论（TDDFT）：在第一性原理层面对SBE结果及多体/关联效应进行校验，支撑理论-实验定量比对。
- 2026-10-17｜r81｜仅简报｜[paper:2026-2608.21493-all-optical-control-of-interfacial-polarization-in-mos2wse2] 实时含时密度泛函理论（RT-TDDFT）：直接模拟强场下异质双层的含时偶极与层间电荷转移动力学，预言脉冲后持久面外极化。
- 2026-10-18｜r82｜回原文｜[paper:2024-2407.17917-optical-control-of-electrons-in-a-floquet-topological-insula] TDDFT含时密度泛函模拟：第一性原理重现光修饰能带与光电子谱，区分Floquet杂化隙与多光子边带的贡献
- 2026-10-23｜r87｜仅简报｜[paper:2020-2008.07131-a-real-time-tddft-study-of-femtosecond-laser-driven-monolaye] 实时TDDFT（rt-TDDFT）传播Kohn-Sham轨道：直接给出含时宏观电流的傅里叶谱，同时包含带内与带间HHG通道而无需通道分离假设。
- 2026-10-23｜r88｜仅简报｜[paper:2025-2502.01258-magnetizing-altermagnets-by-ultrafast-asymmetric-spin-dynami] 实时含时密度泛函理论（RT-TDDFT）：直接模拟线偏激光脉冲下RuO2的飞秒级自旋动力学，给出光致净磁化随时间的完整演化与幅值（约0.2 μB/晶胞）。

<!-- /methods-settle:v1 -->

在同一综述中统一1c / 2c amfX2C / 4c Dirac-Coulomb三种Hamiltonian处理瞬态吸收(TAS)与瞬态圆二色性(TCD)

<!-- linsai-wikilinks -->
## 关联概念

- [[1711.05783]]
- [[1809.06264]]
- [[2024）]]
- [[2025-2508_12563-enhancing-cutoff-energy-of-solid-high-harmonic-generation-fr]]
- [[2025-2512_01712-effects-of-zero-point-motion-in-the-high-harmonic-generation]]
- [[2026-2604_25483-probing-sliding-ferroelectricity-in-bilayer-t-_-ma]]
- [[2109.07693]]
- [[2307.14090]]
- [[2401.09884]]
- [[2401.12929]]
- [[2407.16350]]
- [[2407.17917]]
- [[2505.19894]]
- [[2508.12563]]
- [[2510.15207]]
- [[2512.01712]]
- [[2603.05346]]
- [[2603.19875]]
- [[2604.25483]]
- [[2610.19967]]
- [[66]]
- [[Berry曲率]]
- [[Floss et al. 2021: Si与金刚石在近/中红外驱动下的高次谐波产生（TDDFT研究）]]
- [[Many-body enhancement of high-harmonic generation in monolayer MoS2]]
- [[Nature 626]]
- [[Unveiling the Role of Electron-Phonon Scattering in Dephasing High-Order Harmonics in Solids]]
- [[拓扑绝缘体]]
- [[激光驱动晶体中 interband Berry 相位的实验观测（Uzan-Narovlansky et al.]]
- [[相位匹配]]
- [[高次谐波产生]]
<!-- /linsai-wikilinks -->

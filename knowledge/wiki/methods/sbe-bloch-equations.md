---
title: "sbe-bloch-equations"
type: "methods"
created: "2026-09-20T03:03:21Z"
updated: "2026-09-28T04:57:59Z"
tags: ["方法学", "type/method"]
related: ["2023-2310_17007-unambiguous-discrimination-of-high-harmonic-generation-mecha", "2024-s41567-024-02640-8-ultrafast-high-harmonic-spectroscopy-of-solids", "2310.17007", "2408.09364", "2504.01640", "2602.22463", "2604.13901", "固体高次谐波", "固体高次谐波产生", "波形控制", "莫尔超晶格", "高次谐波产生"]
source_raw: ""
growth_stage: "mature"
confidence: 0.9
updated_at: "2026-09-27T03:07:57Z"
settled_count: 8
aliases: ["SBE", "半导体布洛赫方程"]
---

<!-- methods-settle:v1 -->

## 原理

半导体布洛赫方程（含时密度矩阵传播，动量空间 Houston 基组或长度规范表述）演化带间极化与载流子布居（含自旋），定量给出光泵浦下偏振—自旋极化映射、亚周期分解带间/带内电流以实现固体 HHG 的瞬态机制归属并解析失相时间 T2 与场强对谐波谱形的影响，亦可计算莫尔体系相干光学响应（偏压 TBG 莫尔激子、扭转双层石墨烯谐波），长度规范形式便于在低对称性/平带莫尔超晶格能带下显式分离两电流分量；TD-HSEX 扩展显式纳入 e—h 库仑关联并将框架推广至强驱动金属（2H-NbSe2）与无能隙 Weyl/多 Weyl 半金属的 HHG；二阶微扰弱场极限下结合从头多体重整化（G0W0 准粒子修正、BSE 派生动态长程 A_LRC 与静态二次长程 B_LRC 核）可定量复现单层 MoS2 的 χ(2)/SHG 谱峰位与强度并证明三体 trion 关联与二体激子贡献量级相当；SBE 可与 Floquet 周期驱动工程结合（两带紧束缚驱动 SSH 模型含时演化含唯象退相的密度矩阵并同时收集带内/带间电流），导出由时空对称性决定的 HHG 选择定则并通过驱动—探测场频率混频在低场幅下增强高次谐波；新证据表明含时 SBE 强场模拟（结合第一性原理或紧束缚能带）可延伸至偏振整形强场下的谷自由度操控，复现椭圆率—谷极化映射并确认非绝热隧穿加波形控制的谷选择性机制。

## 参数表

| 参数 | 数值 | 出处 |
| --- | --- | --- |
| 失相时间 T2 (MoS2) | 100 fs | paper:2026-2604.13901-contrasting-ultrafast-light-driven-electron-hole-interaction |
| 失相时间 T2 (NbSe2) | 10 fs | paper:2026-2604.13901-contrasting-ultrafast-light-driven-electron-hole-interaction |
| 驱动波长 (MoS2/NbSe2 TD-HSEX) | 3400 nm | paper:2026-2604.13901-contrasting-ultrafast-light-driven-electron-hole-interaction |
| 驱动脉冲宽度 (MoS2/NbSe2, 高斯包络 FWHM) | 50 fs | paper:2026-2604.13901-contrasting-ultrafast-light-driven-electron-hole-interaction |
| 驱动强度 (MoS2, 两档) | 180 GW/cm2 与 500 GW/cm2 | paper:2026-2604.13901-contrasting-ultrafast-light-driven-electron-hole-interaction |
| 传播带数 (含自旋轨道耦合) | 22 | paper:2026-2604.13901-contrasting-ultrafast-light-driven-electron-hole-interaction |
| MoS2 A/B 激子能量 (TD-HSEX 工作) | 1.7 eV / 1.9 eV | paper:2026-2604.13901-contrasting-ultrafast-light-driven-electron-hole-interaction |
| 驱动波长 (多 Weyl 半金属 HHG) | 3.2 µm | paper:2025-2501.10293-intense-laser-driven-phenomena-in-weyl-semimetals |
| 驱动脉冲宽度 (多 Weyl 半金属 HHG) | 100 fs | paper:2025-2501.10293-intense-laser-driven-phenomena-in-weyl-semimetals |
| 驱动强度 (多 Weyl 半金属 HHG, 线偏振沿 x) | 10^11 W/cm2 | paper:2025-2501.10293-intense-laser-driven-phenomena-in-weyl-semimetals |
| 失相时间 T2 (多 Weyl 半金属, 唯象) | 1.5 fs | paper:2025-2501.10293-intense-laser-driven-phenomena-in-weyl-semimetals |
| 多 Weyl 半金属拓扑荷扫描 | n = 1, 2, 3 | paper:2025-2501.10293-intense-laser-driven-phenomena-in-weyl-semimetals |

## 适用边界

基础形式依赖给定能带结构与相干平均场泵浦近似，散射/退相（T2）仅唯象处理且数值强烈材料依赖（MoS2 取 100 fs、金属 NbSe2 取 10 fs、无能隙多 Weyl 半金属短至 1.5 fs），22 带含 SOC 传播计算成本显著，带内—带间电流的带投影分解不唯一且非规范不变；TD-HSEX 仅达含时屏蔽交换层级且金属 NbSe2 借用 MoS2 的 Rytova-Keldysh 屏蔽参数、只保证定性趋势；Weyl 体系推广依赖节点近线性色散极简模型与唯象退相、仅再现趋势特征；莫尔激子演示限于弱场；线性激子效应可由 BSE 第一性导出 A_LRC 核，但三体（trion）关联的 B_LRC 无第一性计算途径、只能对实验谱反推拟合（最优 B^xxy_LRC = −3.5 a.u.），定量结论仅验证于弱场二阶微扰 SHG 谱、计算峰位存在 ~0.1 eV 量级的 GW/BSE 典型不确定度，二维体系绝对响应幅值还受有效厚度选取（~8 Å 与 6.15 Å）差异影响；Floquet-SBE 谐波增强演示限于一维两带紧束缚驱动 SSH 极简模型（Floquet 带占据取理想/热投影假设，高频近似下的解析电流表达式仅在足够大频率时与全数值吻合），结论偏向机制与选择定则而非真实材料定量预测；扭转双层石墨烯长度规范 SBE 的证据目前仅简报层级且此前原文定位片段内容错配、无可核数值待回原文验证；本轮偏振整形强场谷极化控制的新证据同为仅简报层级，椭圆率—谷极化映射与非绝热隧穿加波形控制的机制结论无可核数值、待回原文验证。

## 代表作

- paper:2025-2504.01640-controlling-photoexcited-electron-spin-by-light-polarization
- paper:2023-2310.17007-unambiguous-discrimination-of-high-harmonic-generation-mecha
- paper:2024-s41567-024-02640-8-ultrafast-high-harmonic-spectroscopy-of-solids
- paper:2024-PhysRevB.110.035405-moiré-excitons-in-biased-twisted-bilayer-graphene-under-a-se
- paper:2026-2604.13901-contrasting-ultrafast-light-driven-electron-hole-interaction
- paper:2025-2501.10293-intense-laser-driven-phenomena-in-weyl-semimetals
- paper:2026-2602.22463-quantitative-study-of-many-body-effects-including-the-three
- paper:2022-2207.02830-enhancement-of-high-harmonic-generation-in-bulk-floquet-syst

## 证据日志

- 2026-09-20｜r28｜仅简报｜[paper:2025-2504.01640-controlling-photoexcited-electron-spin-by-light-polarization] 非平衡载流子动力学模拟（密度矩阵/布洛赫方程类）：求解泵浦过程中动量分辨的自旋布居演化，给出偏振-自旋极化映射的定量结果与时间演化。
- 2026-09-20｜r30｜回原文｜[paper:2023-2310.17007-unambiguous-discrimination-of-high-harmonic-generation-mecha] 含时密度矩阵/半导体布洛赫方程传播：给出两电流分量的亚周期时间演化，实现瞬态机制归属而非仅频谱归属
- 2026-09-20｜r30｜仅简报｜[paper:2024-s41567-024-02640-8-ultrafast-high-harmonic-spectroscopy-of-solids] 半导体布洛赫方程 / Houston 态模拟：提供带间与带内电流的定量分解，明确失相时间 T2 与场强参数对谐波谱形的影响。
- 2026-09-20｜r31｜仅简报｜[paper:2024-PhysRevB.110.035405-moiré-excitons-in-biased-twisted-bilayer-graphene-under-a-se] 半导体Bloch方程（SBE）：计算偏压TBG的相干光学响应并解析分辨莫尔激子共振，形式上可直接推广到强场与泵浦-探测情形。
- 2026-09-25｜r32｜回原文｜[paper:2026-2604.13901-contrasting-ultrafast-light-driven-electron-hole-interaction] TD-HSEX 多带密度矩阵方程（含时屏蔽交换的半导体布洛赫方程）：在固态 HHG 框架内显式分离库仑关联对谐波产率、相位与角分布的净贡献，证明 e-h 相互作用是材料依赖的主导修正项。
- 2026-09-26｜r35｜回原文｜[paper:2025-2501.10293-intense-laser-driven-phenomena-in-weyl-semimetals] 带内/带外机制分离的固态HHG建模（半导体布洛赫方程/密度矩阵）：为无能隙体系提供区分带内电流与带间极化对谐波贡献的分析框架，解释无截止、低阈值等'反常'谐波特征。
- 2026-09-26｜r40｜回原文｜[paper:2026-2602.22463-quantitative-study-of-many-body-effects-including-the-three] 密度矩阵运动方程 / 半导体布洛赫方程框架：在二阶微扰下从头计算含多体重整化的单层 MoS2 χ(2) 谱。
- 2026-09-26｜r41｜回原文｜[paper:2022-2207.02830-enhancement-of-high-harmonic-generation-in-bulk-floquet-syst] 半导体Bloch方程（SBE）含时求解：在两带紧束缚上数值演化含退相干的密度矩阵，同时收集带内/带间电流，直接给出谐波谱及产率增强因子对驱动参数的依赖。
- 2026-09-26｜r41｜回原文｜[paper:2021-2408.09364-high-order-harmonic-generation-from-twisted-bilayer-graphene] 长度规范半导体布洛赫方程 (length-gauge SBE)：在莫尔超晶格能带下求解密度矩阵动力学，可显式分离带间与带内电流对谐波谱的贡献，是处理低对称性/平带体系的规范便捷框架。
- 2026-09-27｜r42｜回原文｜[paper:2022-2209.04928-polarization-shaped-strong-field-control-over-valley-polariz] 含时半导体布洛赫方程/密度矩阵强场模拟（结合第一性原理或紧束缚能带）：复现椭圆率-谷极化映射，确认非绝热隧穿加波形控制的谷选择性机制。

<!-- /methods-settle:v1 -->

<!-- linsai-wikilinks -->
## 关联概念

- [[2023-2310_17007-unambiguous-discrimination-of-high-harmonic-generation-mecha]]
- [[2024-s41567-024-02640-8-ultrafast-high-harmonic-spectroscopy-of-solids]]
- [[2310.17007]]
- [[2408.09364]]
- [[2504.01640]]
- [[2602.22463]]
- [[2604.13901]]
- [[固体高次谐波]]
- [[固体高次谐波产生]]
- [[波形控制]]
- [[莫尔超晶格]]
- [[高次谐波产生]]
<!-- /linsai-wikilinks -->

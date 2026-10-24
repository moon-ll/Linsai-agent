---
title: "sbe-bloch-equations"
type: "methods"
created: "2026-09-20T03:03:21Z"
updated: "2026-10-23T18:57:31Z"
tags: ["方法学", "type/method"]
related: ["1409.2725", "2021-2112_01745-high-harmonic-spectroscopy-of-light-driven-nonlinear-anisotr", "2023-2310_17007-unambiguous-discrimination-of-high-harmonic-generation-mecha", "2024-s41567-024-02640-8-ultrafast-high-harmonic-spectroscopy-of-solids", "2025-2510_12443-self-attention-enabled-quantum-path-analysis-of-high-harmoni", "2025-2512_01712-effects-of-zero-point-motion-in-the-high-harmonic-generation", "2109.04508", "2112.01745", "2310.17007", "2401.12929", "2405.17673", "2408.09364", "2410.11542", "2501.06885", "2504.01640", "2508.07869", "2508.16494", "2510.12443", "2510.15207", "2510.22064", "2512.01712", "2602.22463", "2604.13901", "2610.15251", "Nodal-Line Semimetals 的非线性光学谱学：NbSi_xTe_2 二维节线半金属的 HHG 理论", "Unveiling the Role of Electron-Phonon Scattering in Dephasing High-Order Harmonics in Solids", "固体高次谐波", "固体高次谐波产生", "带内/带间电流分解", "带内载流子动力学对二维材料光学性质的影响：I. 一般理论", "扭曲双层石墨烯中高次谐波产生的激光椭圆率依赖", "波形控制", "莫尔超晶格", "高次谐波产生"]
source_raw: ""
growth_stage: "mature"
confidence: 0.9
updated_at: "2026-10-23T16:50:36Z"
settled_count: 29
aliases: ["SBE", "半导体布洛赫方程"]
---

<!-- methods-settle:v1 -->

## 原理

半导体布洛赫方程（k空间含时密度矩阵传播，Houston 基或长度/Wannier 规范，亦可实现为含时紧束缚+密度矩阵模拟）在强场下以长度规范非微扰时间演化直接获得含高阶谐波成分的电流、绕开微扰展开阶数限制（扭曲双层石墨烯高阶非线性光学响应，2003.03201），演化带间极化与载流子布居（含自旋与谷分辨），统一描述带间极化—带内电流耦合与退相干，定量分解带内/带间电流以实现固体 HHG（含椭圆率、偏振角、谷分辨与对称性破缺探测）的瞬态机制归属、偏振—自旋/谷极化映射与 T2/γ(k) 退相假设检验，并可量化唯象去相干 T2 对产率与截止的限制，同时作为连接 HHG 与 ATAS/ATRS（阿秒瞬态吸收/反射）的主流理论桥梁，多带/含 e-h 关联扩展推广至莫尔、节线/Weyl/磁性 WSM、Haldane 拓扑等体系，长度规范相对速度规范收敛所需带数更少、退相干植入最透明且带内/带间电流分解唯一自然（2510.22064 原文确认）；新证据进一步将长度规范求解扩展到含倾斜与劈裂的 Weyl 锥（提取带内电流与带间极化的纵、横分量及相位关系，成为桌面可调谐手性光发射计算的底层工具）与自旋-动量锁定的 massive Dirac 拓扑表面态（偶次谐波源于带内自旋织构非线性电流），并确立 k 空间 SBE 作为新提出的半导体万尼尔方程（SWE：局域 Wannier 基约化密度矩阵的实空间-实时演化、TD-HSEX 电子-电子相互作用、纯退相+布居弛豫+距离依赖实空间退相三通道阻尼）的等价性交叉验证基准，同时暴露 k 空间表述在带数收敛与结构规范（Bloch 函数随机相位规范自由度）处理上的局限，需以扭曲平行输运规范、规范不变 SBE 或最大局域化 Wannier 函数构建光滑规范来规避。

## 参数表

| 参数 | 数值 | 出处 |
| --- | --- | --- |
| 磁性WSM两带d·σ模型晶格常数 a=b | 3.437 Å | paper:2021-2112.01745 |
| 磁性WSM两带d·σ模型晶格常数 c | 11.646 Å | paper:2021-2112.01745 |
| 磁性WSM模型跃迁积分 tx/ty/tz | 1.88 / 0.49 / 0.16 eV | paper:2021-2112.01745 |
| 磁性WSM模型Weyl点位置 | (±0.2 rad/au, 0, 0) | paper:2021-2112.01745 |
| MoS2 唯象退相时间 T2 | 100 fs | 方法页存档摘要（早期证据，出处待回原文回溯） |
| NbSe2 唯象退相时间 T2 | 10 fs | 方法页存档摘要（早期证据，出处待回原文回溯） |
| 多Weyl体系唯象退相时间 T2 | 1.5 fs | 方法页存档摘要（早期证据，出处待回原文回溯） |

## 适用边界

非微扰优势依赖给定能带结构与相干平均场泵浦近似，唯象退相 T2 取值材料依赖（MoS2 100 fs、NbSe2 10 fs、多 Weyl 1.5 fs；TBG 中 T2 对产率与截止的限制为简报级、无数值待回原文）且常用飞秒级 T2 实为光学声子零点运动非均匀退相干的等效唯象描述，新原文证据表明实空间 SWE 以三通道（纯退相、布居弛豫、距离依赖）提供物理接地的阻尼替代唯象 T2；k 空间长度规范 SBE 中位置算符在周期边界下不适定、需热力学极限对 k 求导定义，且结构规范歧义与带数收敛问题显著（实空间 SWE 即为规避此局限的规范清洁替代方案），CDO 在带简并/交叉处不适定且不满足规范不变性、SDO 仅边际改变谐波谱；Weyl/磁性 WSM/节线/莫尔及倾斜-劈裂 Weyl 锥、massive Dirac 拓扑表面态等扩展均依赖近线性色散或两带/紧束缚极简模型与唯象退相、仅再现趋势（磁性 WSM 非线性反常霍尔结论系两带 d·σ 模型晶格级数值验证而非真实材料从头定量预测），且倾斜-劈裂 Weyl 锥与 massive Dirac 表面态两项证据仍为简报级、无可核数值待回原文；TD-HSEX 限于含时 Hartree 加静态屏蔽交换且金属计算借用 MoS2 屏蔽参数；22 带含 SOC 计算成本高且带内—带间带投影分解不唯一非规范不变；谷分辨 HHG 与偏振角差分信号需 k 空间全 BZ 积分与严格偏振角差分以排除数值伪影；多项简报级证据（层间距干涉、Pauli 阻塞、γ(k)、全谱差分验证、TBG T2 限制等）仍无可核数值待回原文，HHG↔ATAS/ATRS 桥梁定位亦为简报级线索；MoS2 χ(2) 二阶微扰仅弱场定量、峰位 ~0.1 eV GW/BSE 不确定度且二维有效厚度选取敏感。

## 代表作

- paper:2025-2510.22064-semiconductor-wannier-equations-a-real-time-real-space-appro
- paper:2025-2504.01640-controlling-photoexcited-electron-spin-by-light-polarization
- paper:2023-2310.17007-unambiguous-discrimination-of-high-harmonic-generation-mecha
- paper:2024-s41567-024-02640-8-ultrafast-high-harmonic-spectroscopy-of-solids
- paper:2024-2405.17673-ultrafast-high-harmonic-spectroscopy-of-solids
- paper:2024-PhysRevB.110.035405-moiré-excitons-in-biased-twisted-bilayer-graphene-under-a
- paper:2026-2604.13901-contrasting-ultrafast-light-driven-electron-hole-interaction
- paper:2025-2501.10293-intense-laser-driven-phenomena-in-weyl-semimetals

## 证据日志

- 2026-10-03｜r49｜回原文｜[paper:2025-2512.01712-effects-of-zero-point-motion-in-the-high-harmonic-generation] 半导体布洛赫方程与唯象退相干时间 T2：本文通过对照论证：常用的飞秒级 T2 不是散射时间，而是零点运动非均匀退相干的等效唯象描述。
- 2026-10-03｜r51｜仅简报｜[paper:2025-2501.06885-the-impact-of-intraband-carrier-dynamics-on-the-optical-prop] 半导体Bloch方程（SBE）：作为核心动力学框架，给出强场下带间极化与载流子布居的相干演化。
- 2026-10-04｜r56｜仅简报｜[paper:2022-2206.11935-characterizing-anomalous-high-harmonic-generation-in-solids] 含 Berry 曲率的半导体布洛赫方程/两带模型模拟：数值确认异常速度项是谐波垂直偏振分量的来源，并复现波长与强度标度。
- 2026-10-04｜r57｜仅简报｜[paper:2024-2410.11542-dependence-of-high-harmonic-generation-in-twisted-bilayer-gr] 含时密度矩阵/半导体布洛赫方程（紧束缚基）：在AA/AB/扭曲双层的紧束缚能带上传播密度矩阵并分解带内-带间电流，定量区分各堆垛的谐波产生机制。
- 2026-10-04｜r58｜仅简报｜[paper:2018-1805.12370-high-harmonic-generation-with-circularly-polarized-fields-in] 半导体布洛赫方程（SBEs）模拟：分离带内与带间电流，直接定位双平台各自的电流来源及其不同的偏振响应。
- 2026-10-04｜r58｜仅简报｜[paper:2023-2306.10001-high-harmonic-generation-in-solids-particle-and-wave-perspec] 半导体布洛赫方程（SBE）：给出带内/带间电流分离的统一框架，是本文所有机制讨论的数值与解析基础。
- 2026-10-04｜r59｜回原文｜[paper:2025-2508.07869-semiconductor-bloch-equations-in-wannier-gauge-with-well-beh] 半导体布洛赫方程（SBE）密度矩阵形式：提供含带间相干-布居耦合的完整相干动力学框架，是固态 HHG 与载流子动力学模拟的标准载体。
- 2026-10-09｜r62｜仅简报｜[paper:2025-2508.16494-nonlinear-optical-spectroscopy-of-nodal-line-semimetals] 含时密度矩阵 / 半导体布洛赫方程类固态 HHG 模拟：在节线半金属真实能带上求解强场演化，分离间带极化与带内电流对各阶谐波的贡献。
- 2026-10-10｜r64｜回原文｜[paper:2021-2112.01745-high-harmonic-spectroscopy-of-light-driven-nonlinear-anisotr] 含时紧束缚/半导体布洛赫方程强场模拟：在模型晶格上数值验证强场区非线性反常霍尔的偶次谐波谱及其对场强、晶体取向的依赖。
- 2026-10-10｜r64｜仅简报｜[paper:2024-2412.13311-non-perturbative-nonlinear-optical-responses-in-weyl-semimet] 含时密度矩阵/半导体布洛赫方程（Houston基）：求解强场下Weyl体系的带内/带间电流并合成非微扰谐波谱，是拆分谐波来源机制的标准框架。
- 2026-10-10｜r65｜仅简报｜[paper:2025-2504.17335-high-order-harmonic-generation-and-its-ellipticity-in-gapped] 紧束缚密度矩阵 / 半导体布洛赫方程（含唯象T2退相干）：在真实石墨烯能带（含三角翘曲）上非微扰地同时给出HHG谱与谐波偏振椭圆度。
- 2026-10-10｜r65｜仅简报｜[paper:2025-111.184314-theoretical-investigations-of-high-harmonic-generation-in-th] Wannier 规范半导体 Bloch 方程（SBE）：在含 Berry 连接矩阵元的形式下自洽演化 3D 实际能带的占据与极化，自然纳入 Berry 曲率与反常速度对 HHG 的贡献。
- 2026-10-10｜r65｜回原文｜[paper:2025-2510.12443-self-attention-enabled-quantum-path-analysis-of-high-harmoni] 半导体布洛赫方程（两带模型）：作为训练数据生成器提供带间极化与带内电流的真值标签，使网络可被监督训练并验证。
- 2026-10-10｜r67｜仅简报｜[paper:2024-2401.12929-unveiling-the-role-of-electron-phonon-scattering-in-dephasin] 半导体布洛赫方程（SBE）/密度矩阵动力学：作为植入动量依赖退相干 γ(k) 的载体，重现单层与体相的波长标度，区分带内/带间电流与耗散通道。
- 2026-10-11｜r69｜回原文｜[paper:2025-2510.15207-solid-state-high-order-harmonic-generation-emerging-frontier] 半导体布洛赫方程（SBE）/ Houston基传播：统一描述带内-带间电流及其干涉，是解析谐波偏振与选择定则的标准理论框架。
- 2026-10-11｜r73｜仅简报｜[paper:2014-1409.2725-theoretical-analysis-of-high-harmonic-generation-in-solids] 双带半导体布洛赫方程（密度矩阵）：给出带内/带间电流的严格分解，揭示被忽略的带间极化通道主导 plateau 谐波发射。
- 2026-10-11｜r73｜仅简报｜[paper:2024-2401.00099-strong-ultrafast-demagnetization-due-to-the-intraband-transi] 速度规范 TD-Liouville / 半导体布洛赫方程：以密度矩阵全量子演化描述含 SOC 的相干退磁动力学，可分辨自旋分辨的带间跃迁与退相干缺失下的磁化衰减。
- 2026-10-17｜r75｜仅简报｜[paper:2024-110.115415-dependence-of-high-harmonic-generation-in-twisted-bilayer-gr] 半导体布洛赫方程（密度矩阵，长度规范）：在任意偏振（含椭圆）驱动下自洽演化带内/带间电流，直接给出谐波谱与偏振。
- 2026-10-17｜r75｜仅简报｜[paper:2024-109.043102-angle-dependent-high-order-harmonic-generation-in-a-topologi] 含时强场固体HHG模拟（半导体布洛赫方程/含时密度泛宗类方法）：对不同偏振角做全谱演化计算，是定量验证差分信号消失、排除数值伪信号的核心工具。
- 2026-10-17｜r77｜仅简报｜[paper:2025-s10043-025-01020-8-tuning-high-harmonic-generation-via-interlayer-spacing-in-aa] 多带半导体布洛赫方程（SBE）：在多带框架下同时演化带间极化与带内电流，定量给出层间距依赖的谐谱及其干涉结构。
- 2026-10-17｜r77｜仅简报｜[paper:2022-2109.04508-probing-electron-hole-coherence-in-strongly-driven-solids] 半导体Bloch方程（SBE）密度矩阵模拟：区分相干带间极化与非相干载流子布居，复现Pauli阻塞导致的阶数依赖抑制并约束T2。
- 2026-10-17｜r78｜仅简报｜[paper:2024-2405.17673-ultrafast-high-harmonic-spectroscopy-of-solids] 半导体布洛赫方程(SBE)模拟：定量再现谐波谱及其椭圆率、偏振依赖，可用于检验两带/多带模型与退相干假设
- 2026-10-17｜r79｜仅简报｜[paper:2026-2610.15251-valley-resolved-high-harmonics-probe-symmetry-brea] 半导体布洛赫方程/含时密度矩阵 k 空间传播：模拟强场下带内-带间电流分解的谐波发射，是定位各阶修正贡献的主力数值工具。
- 2026-10-17｜r80｜仅简报｜[paper:2024-2408.04690-the-attoscience-of-strong-field-driven-solids] 半导体布洛赫方程（SBE）：统一描述带间极化-带内电流耦合与退相干的主流微观框架，是连接HHG与ATAS/ATRS两种信号的理论桥梁。
- 2026-10-17｜r81｜仅简报｜[paper:2021-2104.03311-high-order-harmonic-generation-from-twisted-bilayer-graphene] 含时紧束缚 + 密度矩阵（半导体布洛赫方程型）模拟：给出带内/带间电流分解的谐波谱，并量化去相干 T2 对高阶谐波产率与截止的限制。
- 2026-10-18｜r82｜仅简报｜[paper:2020-2003.03201-high-order-nonlinear-optical-response-of-a-twisted-bilayer-g] 密度矩阵/半导体布洛赫方程非微扰时间演化（长度规范）：在强场下直接演化密度矩阵获得含高阶谐波成分的电流，绕开微扰展开阶数限制。
- 2026-10-18｜r84｜仅简报｜[paper:2024-2407.09700-non-perturbative-nonlinear-optical-responses-in-weyl-semimet] 含时密度矩阵/半导体布洛赫方程（长度规）：在含倾斜与劈裂的Weyl锥上求解强场响应，分别提取带内电流与带间极化对谐波的贡献。
- 2026-10-18｜r84｜仅简报｜[paper:2024-2408.13760-tabletop-tunable-chiral-photonic-emitter-based-on-two-planar] 含倾斜项的两带外尔哈密顿量强场动力学（密度矩阵/半导体布洛赫方程求解）：给出强场下带内电流与带间极化的纵、横分量及其相位关系，是谐波偏振态计算的底层工具。
- 2026-10-18｜r84｜仅简报｜[paper:2020-2009.10378-high-harmonic-generation-from-topological-surface-states] 半导体布洛赫方程（密度矩阵）强场含时模拟：基于自旋-动量锁定 massive Dirac 表面模型的含时模拟确认偶次谐波来源于带内自旋织构非线性电流。
- 2026-10-23｜r86｜回原文｜[paper:2025-2510.22064-semiconductor-wannier-equations-a-real-time-real-space-appro] 半导体布洛赫方程（k空间密度矩阵）：作为基准方法交叉验证万尼尔实空间表述的等价性，同时暴露k空间方法在带数收敛与规范处理上的局限。

<!-- /methods-settle:v1 -->

<!-- linsai-wikilinks -->
## 关联概念

- [[1409.2725]]
- [[2021-2112_01745-high-harmonic-spectroscopy-of-light-driven-nonlinear-anisotr]]
- [[2023-2310_17007-unambiguous-discrimination-of-high-harmonic-generation-mecha]]
- [[2024-s41567-024-02640-8-ultrafast-high-harmonic-spectroscopy-of-solids]]
- [[2025-2510_12443-self-attention-enabled-quantum-path-analysis-of-high-harmoni]]
- [[2025-2512_01712-effects-of-zero-point-motion-in-the-high-harmonic-generation]]
- [[2109.04508]]
- [[2112.01745]]
- [[2310.17007]]
- [[2401.12929]]
- [[2405.17673]]
- [[2408.09364]]
- [[2410.11542]]
- [[2501.06885]]
- [[2504.01640]]
- [[2508.07869]]
- [[2508.16494]]
- [[2510.12443]]
- [[2510.15207]]
- [[2510.22064]]
- [[2512.01712]]
- [[2602.22463]]
- [[2604.13901]]
- [[2610.15251]]
- [[Nodal-Line Semimetals 的非线性光学谱学：NbSi_xTe_2 二维节线半金属的 HHG 理论]]
- [[Unveiling the Role of Electron-Phonon Scattering in Dephasing High-Order Harmonics in Solids]]
- [[固体高次谐波]]
- [[固体高次谐波产生]]
- [[带内/带间电流分解]]
- [[带内载流子动力学对二维材料光学性质的影响：I. 一般理论]]
- [[扭曲双层石墨烯中高次谐波产生的激光椭圆率依赖]]
- [[波形控制]]
- [[莫尔超晶格]]
- [[高次谐波产生]]
<!-- /linsai-wikilinks -->

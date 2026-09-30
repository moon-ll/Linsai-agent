---
title: "floquet-engineering"
type: "methods"
created: "2026-09-06T07:31:00Z"
updated: "2026-09-28T04:57:58Z"
tags: ["方法学", "type/method"]
related: ["2026-2608_11192-floquet-engineering-of-topological-phases-and-magneto-optica", "2026-s41567-026-03429-7-optical-control-of-electrons-in-a-floquet-topological-insula", "2502.11967", "2503.21698", "2504.00122", "2505.19894", "2506.02238", "2510.02452", "2602.20862", "2607.02717", "2607.19483", "2607.19897", "2608.11192", "2609.06480", "2609.17500", "Berry曲率", "Berry曲率热点处的非绝热Hall效应（Floquet-Bloch Wilson loop有效性相关）", "Chern数", "arpes", "交变磁体", "光致反常霍尔效应", "拓扑绝缘体"]
source_raw: ""
growth_stage: "mature"
confidence: 0.9
updated_at: "2026-09-27T10:22:33Z"
settled_count: 12
aliases: ["Floquet 工程化", "Floquet工程", "Floquet理论"]
---

<!-- methods-settle:v1 -->

## 原理

Floquet工程以周期性光场（以非共振高频为主，并已扩展到与带隙能量相当的共振带反转方案）缀饰布洛赫能带形成Floquet-Bloch准能带，可在狄拉克点打开手征/Haldane型质量隙并诱导非平庸Berry曲率与光致自旋纹理，该光缀饰能带/光致Berry曲率同时是光伏霍尔效应（垂直于偏置电场、极性随光螺旋度变化的光电流）中光致反常霍尔效应的微观来源，但统一理论（长度规范密度矩阵）揭示偏置电场会修饰带间跃迁偶极矩（表现为电场诱导Berry曲率）、跃迁能量（由shift向量决定）与带内速度，在非磁材料中生成须与光致AHE平等竞争处理的场致CPGE，且当光与带间跃迁共振时场致CPGE贡献可超过光致Berry曲率；经贝塞尔函数重整化跃迁或Floquet-Magnus/van Vleck高频展开（陡峭平带与近共振情形改用作为van Vleck展开重求和的Brillouin-Wigner自洽高阶微扰——圆偏振离共振驱动下在kagome格子上解析给出Bessel重整化NN与手征NN、手征NNN双通道并存的低能有效哈密顿量及反复拓扑转变判据）压缩为等效静态有效哈密顿量，其中一阶对易项Σ[H₊ₙ,H₋ₙ]/(nω)（Peierls替换下n=±2分量形式相同、对易为零，领头自旋修正来自n=±1道）在椭圆偏振光驱动下于交变磁体/奇宇称磁体中生成动量无关的光致Zeeman类项与阶数受k^(2n)型自旋劈裂对称性约束、至k^(2n−1)阶的高阶奇k自旋轨道耦合（d/g/i波分别至线性/三次/五次k，奇宇称磁体领头为动量无关项，把零净磁化p波态切换为自旋极化态，f波圆偏振留下纯面外平均自旋极化），由此实现螺旋度变号的磁化与Chern符号切换（d/g/i波ΔC=±1/2/3）、临界场下（d波λ′=λ）的长效自旋纹理及光控拓扑与能带几何工程；据此提取光致质量项判定拓扑转变、映射拓扑相图——van Vleck高频展开与低能k·p模型结合已在单层1T′-MoS2中解析导出自旋与谷依赖的光致Haldane型质量修正（重塑Berry曲率分布、移动带反转条件），随Floquet耦合强度与电场参数经明确定义的带隙闭合在平衡量子自旋霍尔（QSH）态与自旋极化量子霍尔绝缘体（S-QHI）、量子谷霍尔/能带绝缘体（QVH/BI）及光致量子霍尔绝缘体（P-QHI）之间实现序列化光控拓扑转变，并以准能带、Berry曲率、霍尔电导与自旋/谷分辨Chern数表征，确立过渡金属硫族化合物中自旋与谷自由度的选择性光操纵平台——并实现双色宇称选择自旋劈裂、光控RKKY与THz自旋阀等光控功能：在2D d波交变磁体中圆偏振光经Floquet-Magnus高频展开可严格映射为有效Rashba自旋轨道耦合项并与顶/底双栅压诱导的Rashba自旋轨道耦合协同，实现无加热（离共振、无真实吸收）的等效哈密顿量重构，进而对磁性杂质间各向异性振荡RKKY交互作用作非侵入、超快、空间精确的剪裁（椭圆偏振下调制结构保持不变、仅幅度改变并附加可忽略的质量项）；双色（ω与2ω）弱激光场驱动下，一光子与双光子过程干涉产生仅存在于交变磁体的Floquet修正——附加ac Stark位移、光致磁化、自旋轨道耦合重整与涌现的面内Zeeman场（单色驱动与非交变磁体系中均不出现），并诱导有限z分量Dzyaloshinskii–Moriya交互作用以稳定Rashba交变磁体中的面内手征磁性及相关织构，经Lifshitz型费米面调制对Heisenberg、Ising与DM各分量实现可调的近完整on–off开关切换，其调控高度敏感于两束光的手征组合，且可在Rashba耦合—交变磁序参数平面上绘出杂质铁磁/反铁磁对齐及顺/逆时针倾斜的相图——且当光子能量与带隙相当时价带Floquet复制带与导带杂化交换能带字符、经光致带反转把平庸半导体变为拓扑绝缘体——该共振方案已在SnTe中借飞秒脉冲经tr-ARPES首次实验观测到瞬态Floquet拓扑态；Floquet-Bloch形式还可与DFT(LAPW+lo)第一性原理结合计算激光缀饰的位点/轨道分辨部分态密度（PDOS，含时间平均与含时部分），以边带与ac Stark位移解释场致能带重构并支持亚周期分辨实验解读，其缀饰态图像并延伸到强驱动量子光学：准能级近似跟随非共振Stark位移、脉冲包络的动态Stark位移把缀饰态扫过多光子共振，从而把谐波间非经典关联溯源到多光子共振与级联波混频，并进一步把Floquet工程推进为体材料非线性光学的主动调控平台——周期驱动体系的体光电流可表为Floquet-Bloch带占据及其非绝热Berry联络与曲率并计入驱动场—探针场频率混合引起的谐波谱展宽，据此建立驱动体系时空对称性和电流谐波选择定则的对应（辅助驱动破坏时间对称即解锁未驱动体系中禁戒的谐波），并以准能带的nħΩ边带结构解析定位m光子共振于带隙处的增强峰位，使高次谐波在低探针场幅下亦获显著增强，构成Floquet辅助驱动+线偏振HHG探针双场方案下经驱动频率、幅度与偏振设计谐波增强窗口的实验可行路线；在强关联侧，honeycomb/正方/三角等单通道体系中Mott相自旋子拓扑忠实继承无相互作用Floquet带拓扑，而kagome型双通道几何阻挫体系中关联会定性重构拓扑（自旋子带拓扑异于无相互作用Floquet带，Mott转变随驱动幅度强非单调、出现反复金属-绝缘体转变，并涌现驱动或相互作用单独无法实现的平带自旋子绝缘体），表明等效单粒子拓扑判据在含相互作用驱动相中失效；在拓扑表征层面，常规Chern数不足以刻画Floquet系统，准能隙内（正则+反常）边缘模计数须由完整时间演化算符构造的时空缠绕数（Rudner不变量）给出，Středa公式经Sambe表示（把时间作为附加维度的扩展希尔伯特空间/Floquet格林函数）推广到周期驱动系统后，无界Floquet态密度对磁扰动的响应经Cesàro求和正则化在谱隙内给出量子化结果，把Floquet缠绕数与Floquet态轨道磁化密度及可测响应（量子化边缘—体电荷流与系统—驱动间反常能量流）严格联系，'周期演化+绕数类诊断'方法学已移植到k回路Wilson line分析以捕捉'隐藏'拓扑；该描述以绝热（高频）近似为基础，在Berry曲率热点处失效须作非绝热修正，而在偏置场下的光伏霍尔测量中共振区观测到的螺旋度依赖霍尔电流可能由场致CPGE主导而非Floquet光致AHE。

## 参数表

| 参数 | 数值 | 出处 |
| --- | --- | --- |
| 圆偏振场在Dirac点打开的手征质量隙宽标度律 | ∝ E²/Ω³（E为驱动场强，Ω为驱动频率，瞬态实现Chern绝缘体） | paper:2026-2609.17500-visualizing-berry-curvature-in-a-floquet-chern-insulator |
| 含相互作用体系驱动响应区划分（驱动频率与在位相互作用之比） | 低频区 ℏΩ≪U；中间区 ℏΩ∼U；高频非共振区 ℏΩ≫U | paper:2026-2607.02717-correlation-induced-topological-reconstruction-in-a-periodic |
| d/g/i波交变磁体光致高阶SOC导致的低能带Chern数改变 | ΔC = ±1 / ±2 / ±3（分别对应d/g/i波，无量纲） | paper:2025-2504.00122-dynamical-generation-of-higher-order-spin-orbit-couplings-to |
| Floquet周期驱动假设成立所需强场脉冲的最少光周期数 | 10–15个光周期（对应数十飞秒或更长的激光脉冲） | paper:2025-2505.19894-laser-dressed-partial-density-of-states |
| 强驱动JC模型中驱动强度（Rabi频率/跃迁频率之比，示例参数） | Ω_L = 0.2 ω_eg（此时主要产生H3与H5谐波） | paper:2026-2609.06480-quantum-optics-of-harmonic-generation-in-the-strongly-driven |
| 单层1T′-MoS2平衡QSH态带隙（Floquet光控拓扑转变的初态，第一性原理预言） | 0.1–0.3 eV | paper:2025-2511.15268-photoinduced-topological-phase-transition-in-monolayer-1t-mo |
| 2D d波交变磁体RKKY光剪裁模型示例：交变磁强度β（无量纲，理论取值范围0<β<1） | 0.5 | paper:2025-2503.21698-anisotropic-light-tailored-rkky-interaction-in-two-dimension |
| 2D d波交变磁体RKKY光剪裁模型示例：顶/底双栅诱导Rashba自旋轨道耦合λ | 0.5 eV·Å | paper:2025-2503.21698-anisotropic-light-tailored-rkky-interaction-in-two-dimension |

## 适用边界

适用于周期驱动情形——脉冲驱动下周期性假设要求强场包含约10–15个光周期（数十飞秒或更长的脉冲），稳态类占据与解析有效哈密顿量均限于高频（非共振、无真实吸收）近似成立的参数区，而共振区（光子能量与带隙相当）虽可经光致带反转实现瞬态Floquet拓扑态（SnTe/tr-ARPES已首次验证）但该态仅在脉冲作用期间存在且要求晶体结构未被扰动；含相互作用体系须按ℏΩ与U之比划分低频（ℏΩ≪U）、中间（ℏΩ∼U）与高频非共振（ℏΩ≫U）三区分别处理；van Vleck有效哈密顿化拓扑相图映射、双频宇称选择性调控与THz自旋阀重整均在高频框架内以贝塞尔重整/Floquet-Magnus展开解析描述——其中交变磁体RKKY光剪裁的'无加热等效哈密顿量重构'前提即离共振高频条件，d波模型中的栅压Rashba（λ~0.5 eV·Å）与交变磁强度（β~0.5）仅为示例参数而非材料实测值；双色ω+2ω近完整RKKY开关虽以两束弱激光场规避单色强场方案可能失稳/不实用的强场需求，但一/双光子干涉修正通道（附加ac Stark位移、光致磁化、SOC重整、面内Zeeman场及有限z分量DMI）仅在交变磁体中出现、单色驱动或非交变磁体系均不产生，且开关质量对两束光的相对强度、相位与手征组合高度敏感、光频/光强/栅压的精确协同控制仍是实验挑战；交变磁体中光致效应依赖自旋轨道耦合（理想λ=0极限下光驱动效应完全消失，需0<λ<J），d波长效自旋纹理须临界场λ′=λ且拓扑转变的带隙闭合发生在远离k=0的孤立点、低能模型失效须用晶格模型描述；强场下Berry曲率热点附近绝热Floquet准能带描述失效、Hall响应等需作非绝热修正；Mott相自旋子对无相互作用Floquet带拓扑的继承仅在honeycomb/正方/三角等单通道体系成立，kagome型双通道（手征NN+手征NNN）几何阻挫体系中关联可定性重构拓扑，等效单粒子哈密顿量拓扑判据失效、须辅以隶转子（团簇）平均场等强关联方法，且Mott转变随驱动幅度强非单调、出现反复金属-绝缘体转变，实现平台目前限于冷原子晶格提案；等效（绝热）哈密顿量会遗漏反常边缘态与'隐藏'拓扑，常规Chern数不足以给出准能隙边缘模计数，完整拓扑表征须借助完整时间演化算符的缠绕数、Wilson line绕数类诊断或Floquet-Středa响应——后者因准能谱无界必须经Cesàro求和正则化，实验提取依赖与工程库耦合系统的粒子密度测量；强驱动量子光学延伸中多光子共振条件依赖脉冲包络动态Stark位移的扫掠（ω_L≪ω_eg的深度非共振驱动），且Floquet能带稳态类热占据难以制备仍构成量化探测的主要瓶颈；体材料Floquet-HHG增强中电流谐波的解析表达式仅在高频、低探针场幅近似下成立，数值增强结论基于Floquet-Bloch带理想（投影）占据假设，谐波解锁与增强窗口的实验实现依赖辅助驱动对相应时间对称性的破坏及其频率、幅度与偏振对带隙m光子共振（nħΩ边带）的精确调谐；在光伏霍尔效应（偏置电场+圆偏振光共驱）场景中，光致Berry曲率（Floquet光缀饰态AHE）并非唯一机制——偏置电场破缺空间反演生成的场致CPGE（经修饰的带间跃迁偶极矩/跃迁能量/带内速度，即电场诱导Berry曲率与shift向量效应）与之竞争，当光与带间跃迁共振时场致CPGE可占主导，故螺旋度依赖霍尔电流的机理解读须在长度规范密度矩阵统一框架内区分两机制，不能单凭Floquet缀饰带图像归因；1T′-MoS2类TMD的非共振van Vleck/k·p方案同样限于高频离共振近似区，其光控相变序列（QSH↔S-QHI/QVH(BI)/P-QHI）以明确定义的带隙闭合点界定、相图依赖Floquet耦合强度与电场参数的联合调节，且平衡初态QSH带隙（0.1–0.3 eV量级）出自第一性原理预言而非直接测量。

## 代表作

- paper:2026-s41567-026-03429-7-optical-control-of-electrons-in-a-floquet-topological-insula
- paper:2025-2506.02238-non-adiabatic-hall-effect-at-berry-curvature-hot-spot-relate
- paper:2025-2511.23471-wilson-loops-symmetries-and-selective-bulk-boundary-correspo
- paper:2026-2609.17500-visualizing-berry-curvature-in-a-floquet-chern-insulator
- paper:2026-2607.27335-parity-selective-spin-splitting-in-coplanar-antiferromagnets
- paper:2026-2602.20862-efficient-two-color-floquet-control-of-the-rkky-interaction
- paper:2025-2503.21698-anisotropic-light-tailored-rkky-interaction-in-two-dimension
- paper:2025-2510.02452-spin-polarization-engineering-in-d-wave-altermagnets

## 证据日志

- 2026-09-06｜r1｜仅简报｜[paper:2026-s41567-026-03429-7-optical-control-of-electrons-in-a-floquet-topological-insula] Floquet-Bloch能带工程：用周期驱动缀饰狄拉克带并打开带隙，给出光致Haldane型质量与非平庸Berry曲率的定量图像
- 2026-09-06｜r1｜仅简报｜[paper:2025-2506.02238-non-adiabatic-hall-effect-at-berry-curvature-hot-spot-relate] Floquet-Bloch理论：本文揭示其在贝里曲率热点处因绝热失效而需非绝热修正，为强场Floquet准能带描述提供了明确的适用边界判据。
- 2026-09-06｜r2｜仅简报｜[paper:2025-2511.23471-wilson-loops-symmetries-and-selective-bulk-boundary-correspo] 周期性 Wilson line（Floquet 拓扑方法移植）：把 k 回路上的 Wilson 演化类比 Floquet 周期演化，用绕数类诊断量捕捉有效（绝热）哈密顿量无法直接给出的'隐藏'拓扑。
- 2026-09-19｜r21｜仅简报｜[paper:2026-2602.20862-efficient-two-color-floquet-control-of-the-rkky-interaction] Floquet 高频展开 / 周期驱动有效哈密顿量：给出光场重整化能带与费米面的解析框架，是定位 Lifshitz 临界点的工具。
- 2026-09-19｜r21｜仅简报｜[paper:2026-2607.27335-parity-selective-spin-splitting-in-coplanar-antiferromagnets] 双频 Floquet 理论 (ω–nω 驱动)：利用两色场奇偶阶分量在时间反演下的不同变换性质，选择性破坏保护自旋简并的组合反单元对称性。
- 2026-09-19｜r21｜仅简报｜[paper:2026-2607.27335-parity-selective-spin-splitting-in-coplanar-antiferromagnets] Floquet 高频近似与有效哈密顿量重整：给出贝塞尔函数重整跃迁的解析形式，说明劈裂幅度与宇称选择性对场强、谐波阶数、相对相位的参数依赖。
- 2026-09-19｜r21｜仅简报｜[paper:2026-2607.27335-parity-selective-spin-splitting-in-coplanar-antiferromagnets] Floquet 能带自旋纹理计算：通过光子缀饰能带的自旋期望值展示驱动诱导的非对称自旋纹理的形成与调控。
- 2026-09-19｜r21｜仅简报｜[paper:2025-2503.21698-anisotropic-light-tailored-rkky-interaction-in-two-dimension] Floquet高频（离共振）光工程：将圆偏振光压缩为静态有效哈密顿量，给出贝塞尔重整化的d波自旋劈裂与光致类Zeeman项，使含时问题可解析求解。
- 2026-09-19｜r21｜仅简报｜[paper:2025-2510.02452-spin-polarization-engineering-in-d-wave-altermagnets] Floquet 光驱动工程：周期性光场对能带与自旋劈裂做非共振高频修饰，实现超快时间尺度动态调控自旋织构。
- 2026-09-19｜r21｜仅简报｜[paper:2026-2607.19897-thz-driven-floquet-spin-valve-modulator] 非共振Floquet工程（Floquet-Magnus高频展开）：将THz驱动折叠为对有效Rashba耦合/自旋干涉条件的周期性重整，无需真实吸收即可实现自旋阀开关。
- 2026-09-19｜r21｜仅简报｜[paper:2026-2609.17500-visualizing-berry-curvature-in-a-floquet-chern-insulator] Floquet能带工程（非共振圆偏振驱动Dirac系统）：证明圆偏振场可在Dirac点打开手征质量隙，瞬态实现Chern绝缘体，隙宽可用 E²/Ω³ 定标调节。
- 2026-09-19｜r23｜仅简报｜[paper:2026-2607.19483-optical-magnetic-switching-in-odd-parity-magnets-with-spin-o] Floquet理论（高频/非共振展开）：将圆偏振光驱动化为等效静态哈密顿量，提取光致质量项并判定拓扑转变。
- 2026-09-19｜r23｜仅简报｜[paper:2026-2608.11192-floquet-engineering-of-topological-phases-and-magneto-optica] Floquet高频展开（van Vleck有效哈密顿量）：给出驱动重整化有效跃迁（Bessel依赖）与自旋分辨带反转的解析判据，把拓扑相图映射为驱动参数的函数。
- 2026-09-20｜r30｜仅简报｜[paper:2026-2607.02717-correlation-induced-topological-reconstruction-in-a-periodic] Brillouin-Wigner微扰理论（Floquet有效哈密顿量）：自洽高阶微扰比标准高频展开更适合陡峭平带与近共振情形，给出反复拓扑转变与可调平带的有效模型。
- 2026-09-25｜r34｜回原文｜[paper:2025-2408.13576-středa-formula-for-floquet-systems-topological-invariants-an] Floquet/Sambe 表示与 Floquet 格林函数：把时间作为附加维度，使驱动系统的线性响应与 Středa 型推导可在扩展希尔伯特空间中形式化。
- 2026-09-25｜r34｜回原文｜[paper:2025-2408.13576-středa-formula-for-floquet-systems-topological-invariants-an] Floquet 缠绕数（Rudner 不变量）：量化准能隙内驱动循环的绕数，联系异常边缘态计数与本文的量子化反常项。
- 2026-09-26｜r35｜回原文｜[paper:2026-2607.02717-correlation-induced-topological-reconstruction-in-a-periodic] Brillouin-Wigner微扰理论 / Floquet有效哈密顿量（van Vleck高频展开重求和）：在圆偏振驱动下解析给出含Bessel重整化跃迁与Haldane型复次近邻跃迁的kagome低能有效哈密顿量，直接给出反复拓扑转变的解析判据。
- 2026-09-26｜r35｜回原文｜[paper:2026-2607.02717-correlation-induced-topological-reconstruction-in-a-periodic] 圆偏振离共振周期驱动（Floquet调控平台）：以圆偏振光作为时间反演破缺的调控手段，将驱动幅度/频率作为连续旋钮实现能隙开合与平带带宽调节。
- 2026-09-26｜r36｜回原文｜[paper:2025-2505.19894-laser-dressed-partial-density-of-states] Floquet/光子修饰能带图像：以边带与 ac Stark 位移为参照，解释激光修饰 PDOS 中场致能带重构的来源。
- 2026-09-26｜r36｜回原文｜[paper:2025-2504.00122-dynamical-generation-of-higher-order-spin-orbit-couplings-to] Floquet-Magnus高频展开：通过对易项[H₋₁,H₊₁]/ħΩ解析导出光诱导高阶SOC的有效哈密顿量形式，可直接移植到其它无SOC磁性体系的驱动工程。
- 2026-09-26｜r36｜回原文｜[paper:2026-2607.19483-optical-magnetic-switching-in-odd-parity-magnets-with-spin-o] Floquet高频展开（van Vleck有效哈密顿量）：给出光致等效Zeeman/磁电耦合项及其随螺旋度变号的解析结构，是切换机制的定量基础。
- 2026-09-26｜r36｜回原文｜[paper:2025-2502.11967-floquet-topological-state-induced-by-light-driven-band-inver] Floquet-Bloch理论 / Sambe扩展空间缀饰哈密顿量：用周期驱动有效哈密顿量拟合实验能隙与缀饰带序，给出带反转条件与拓扑相边界。
- 2026-09-26｜r36｜回原文｜[paper:2026-2609.06480-quantum-optics-of-harmonic-generation-in-the-strongly-driven] Floquet/多光子共振缀饰态分析：确定N光子共振条件及驱动强度对有效耦合与可达谐波阶次的调控规律。
- 2026-09-26｜r39｜回原文｜[paper:2025-2505.07189-unified-theory-of-the-photovoltaic-hall-effect-by-field-and] Floquet光缀饰能带（光致Berry曲率）：用圆偏振光对能带的有效缀饰描述螺旋度依赖的曲率修正，给出CPGE型霍尔电流的微观来源。
- 2026-09-26｜r40｜回原文｜[paper:2025-2511.15268-photoinduced-topological-phase-transition-in-monolayer-1t-mo] Floquet理论+van Vleck高频展开：对非共振圆偏振驱动生成等效静态哈密顿量修正，解析导出光致Haldane型质量项及其自旋/谷符号结构。
- 2026-09-26｜r41｜回原文｜[paper:2022-2207.02830-enhancement-of-high-harmonic-generation-in-bulk-floquet-syst] Floquet理论与准能带边带分析：以nħΩ边带结构解析定位增强峰位（m光子共振于带隙），为数值结果提供机制解释。
- 2026-09-26｜r41｜回原文｜[paper:2022-2207.02830-enhancement-of-high-harmonic-generation-in-bulk-floquet-syst] 双场驱动方案（Floquet驱动+线偏振HHG探针）：给出实验可行的主动调控路线：通过选择辅助驱动的频率、幅度与偏振设计谐波增强窗口。
- 2026-09-27｜r44｜回原文｜[paper:2025-2503.21698-anisotropic-light-tailored-rkky-interaction-in-two-dimension] Floquet 高频展开（Floquet-Magnus）：将圆偏振光严格映射为有效 Rashba 自旋轨道耦合项，实现无加热的等效哈密顿量重构。
- 2026-09-27｜r44｜回原文｜[paper:2026-2602.20862-efficient-two-color-floquet-control-of-the-rkky-interaction] Floquet 非微扰能带工程：将周期驱动映射为等效静态哈密顿量，给出 Floquet 准能带及其重构费米面，作为 RKKY 调控的载体。

<!-- /methods-settle:v1 -->

<!-- linsai-wikilinks -->
## 关联概念

- [[2026-2608_11192-floquet-engineering-of-topological-phases-and-magneto-optica]]
- [[2026-s41567-026-03429-7-optical-control-of-electrons-in-a-floquet-topological-insula]]
- [[2502.11967]]
- [[2503.21698]]
- [[2504.00122]]
- [[2505.19894]]
- [[2506.02238]]
- [[2510.02452]]
- [[2602.20862]]
- [[2607.02717]]
- [[2607.19483]]
- [[2607.19897]]
- [[2608.11192]]
- [[2609.06480]]
- [[2609.17500]]
- [[Berry曲率]]
- [[Berry曲率热点处的非绝热Hall效应（Floquet-Bloch Wilson loop有效性相关）]]
- [[Chern数]]
- [[arpes]]
- [[交变磁体]]
- [[光致反常霍尔效应]]
- [[拓扑绝缘体]]
<!-- /linsai-wikilinks -->

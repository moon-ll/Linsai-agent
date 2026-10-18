---
title: "floquet-engineering"
type: "methods"
created: "2026-09-06T07:31:00Z"
updated: "2026-10-18T10:25:50Z"
tags: ["方法学", "type/method"]
related: ["2026-2608_11192-floquet-engineering-of-topological-phases-and-magneto-optica", "2026-s41567-026-03429-7-optical-control-of-electrons-in-a-floquet-topological-insula", "2311.13309", "2407.17917", "2502.11967", "2503.21698", "2504.00122", "2505.19894", "2506.02238", "2507.03791", "2508.14212", "2510.02452", "2602.14875", "2602.20862", "2603.28725", "2603.29106", "2606.31867", "2607.02717", "2607.19483", "2607.19897", "2608.11192", "2609.06480", "2609.17500", "2609.28293", "Berry曲率", "Berry曲率热点处的非绝热Hall效应（Floquet-Bloch Wilson loop有效性相关）", "Chern数", "Dynamic moiré-like band modulation in Dirac materials via multi-beam optical interference", "Floquet边带", "Lewenstein模型", "MnPS3", "Observation of Floquet-induced gap in graphene", "arpes", "交变磁体", "光致反常霍尔效应", "双色调Floquet驱动在2D补偿磁体中产生巨垂直Edelstein极化", "拓扑绝缘体", "相位匹配"]
source_raw: ""
growth_stage: "mature"
confidence: 0.9
updated_at: "2026-10-18T10:25:50Z"
settled_count: 27
aliases: ["Floquet 工程化", "Floquet工程", "Floquet理论"]
---

<!-- methods-settle:v1 -->

## 原理

Floquet工程以周期性光场（以非共振高频为主，并已扩展到与带隙能量相当的共振带反转方案、各向异性线偏振光驱动以及moiré方向——时间周期驱动可映射为等效静态超晶格哈密顿量从而在Dirac材料中实现动态moiré型能带调制、成为光学moiré能带计算的核心工具，圆偏振光可经Floquet-Magnus/van Vleck等效哈密顿量构造扭转MoTe2同质双层的静态光缀饰moiré能带，且后者暴露出该高频展开的收敛性依赖于是否计入导带等远程能带的虚跃迁）缀饰布洛赫能带形成Floquet-Bloch准能带，可在狄拉克点打开手征/Haldane型质量隙并诱导非平庸Berry曲率与光致自旋纹理，该光缀饰能带同时是光伏霍尔效应中光致反常霍尔效应的微观来源，但统一理论（长度规范密度矩阵）揭示偏置电场会修饰带间跃迁偶极矩、跃迁能量与带内速度而生成须与之平等竞争、共振时可占主导的场致CPGE，且经贝塞尔函数重整化跃迁或Floquet-Magnus/van Vleck高频展开（陡峭平带与近共振情形改用作为van Vleck展开重求和的Brillouin-Wigner自洽高阶微扰）压缩为等效静态有效哈密顿量——其中Floquet-Magnus高频展开作为给出光修饰能带高频近似的基准方法，其适用边界及向低频与moiré体系的拓展已由综述系统界定且moiré方向现已获得等效哈密顿量构造的具体实现——其中一阶对易项Σ[H₊ₙ,H₋ₙ]/(nω)在椭圆偏振光驱动下于交变磁体/奇宇称磁体中生成动量无关光致Zeeman类项与阶数受k^(2n)型自旋劈裂对称性约束的高阶奇k自旋轨道耦合，实现螺旋度变号的磁化与Chern符号切换（d/g/i波ΔC=±1/2/3）、1T′-MoS2中QSH↔S-QHI/QVH(BI)/P-QHI序列化光控拓扑转变、应变石墨烯中经van Vleck高频展开在非共振高频极限下解析给出准能谱与光致质量项并确立角模出现的参数判据从而实现Floquet二阶拓扑绝缘体（把光控拓扑调控由一阶拓扑相拓展至高阶/二阶拓扑相的隅态）、光控RKKY、THz自旋阀与双色宇称选择自旋劈裂等功能；同一高频Magnus展开进一步在共线反铁磁体中解析导出周期驱动诱导的自旋依赖极化项并给出Floquet自旋反铁电相出现的对称性判据，Floquet-DFT第一性原理计算在单层MnPS3上定量证实自旋分辨面内极化可实现并界定实验可及的光场参数窗口，把Floquet工程的功能维度从拓扑/磁化/相互作用调控拓展到光控自旋反铁电极化序，并进一步作为对称性类别转换的核心工具——周期驱动改变宿主对称性类别、把交变磁体的动量反对称自旋分裂转化为有效净自旋劈裂（交变磁Kondo逻辑的对称性工程基础）；双色（ω–nω）Floquet驱动更把对称性工程推进到响应函数层面——经Floquet-Kubo/非平衡格林函数在驱动稳态中计算直流Edelstein响应张量（捕捉Floquet能带重构与边带共振增强），双线偏振/双圆偏振/圆-线等双频构型中两光频间的非线性干涉与Rashba自旋轨道耦合及磁宇称的相互作用诱导无杂散场的面内Zeeman类场、动态破缺C2z二重旋转对称性，从而激活平衡态与单色驱动下被自旋群对称性严格禁戒的巨垂直Edelstein极化（轨道主导、0.5–1.5 µB，覆盖2D补偿/交变磁体及p/d/f/g波非常规自旋极化磁体类），其普适选择定则由磁宇称与第二束光谐波阶数决定，为垂直磁存储的无场写入提供全光学机制；当光子能量与带隙相当时光致带反转可把平庸半导体变为拓扑绝缘体（SnTe中经tr-ARPES首次实验观测到瞬态Floquet拓扑态，且石墨烯中亦已借助扩展区图像的Floquet-Bloch理论——以准能量ħω折叠与交叉处avoided crossing为分析框架——从实验数据定量拟合出241±18 meV的Floquet光致能隙并提取耦合强度，并经'谐波Floquet谱学'——以圆偏振基频（1550 nm）在石墨烯中光缀饰生成FTI、再以相位锁定二次谐波（2ω）驱动该FTI内的相干超快电子动力学——首次观测到光电流圆二色性、全光反常霍尔效应与FTI谷极化电流，且这些光电流呈强亚光周期相位敏感性、揭示出Floquet拓扑态的亚光周期微运动与准静态被缀饰能带图像的耦合，而石墨烯中太赫兹驱动诱导的拓扑相变与边界态出现进一步以Floquet准能谱理论——准能级边带复制与能隙打开——为解释框架并经超快探测检验），而tr-ARPES对Floquet-Bloch带的实验解读须借助Floquet-Bloch/Volkov缀饰态理论分析区分固体内的真实Floquet副带与真空中的激光辅助光发射旁带、并提取瞬态能隙与失相时间——其中亚周期tr-ARPES已在Bi2Te3三维拓扑绝缘体的自旋-动量锁定Dirac型拓扑表面态上以25 THz中红外强场（光子能量0.1 eV）直接成像了Floquet-Bloch准能带在单一光周期内的出现、带内加速在多个副带内同时进行、随后高能电子散射入体态导致耗散并摧毁Floquet带的完整动力学图像，Floquet边带谱学则进一步把边带占据序列确立为实验可测的量、构成检验关联核结构与边沿统计（边带谱边沿普适性）的直接窗口，且Floquet-Bloch缀饰态的探测手段现已由tr-ARPES拓展到高次谐波谱学——宽禁带MgO经少周期近红外脉冲驱动下谐波产率的晶体取向依赖直接揭示Floquet-Bloch态：其弧形特征起源于布里渊区边缘Floquet缀饰态与导带间的非绝热耦合（强激光场瞬态破缺时间反演对称），经含动态Stark位移修正的Floquet复制能带共振条件定量指认并由含时薛定谔方程数值解复现确证其Floquet起源、证明FBS非绝热动力学在强场区持续存在，把HHG谱学确立为探测超快光致能带杂化（局域能带重整化与Floquet型杂化）与Floquet工程的直接窗口；Floquet-Bloch形式还可与DFT(LAPW+lo)结合计算激光缀饰PDOS（边带与ac Stark位移解释场致能带重构）、在黑磷中经Floquet-Bloch能带理论模拟复现光致避免交叉与能带重整化并定量验证杂化强度由带间跃迁矩阵元决定、实现赝自旋选择性能带工程，并延伸到强驱动量子光学（准能级缀饰态跟随动态Stark位移扫过多光子共振、溯源谐波间非经典关联，且量子光学/光子缀饰态框架进一步以缀饰态间光子跃迁统一描述气体与固体的谐波发射——谐波发射由半经典电流乘以真空电场给出（半经典理论所缺失的要素），其频率标度使谐波功率随阶数的衰减快于既有半经典理论，气体中带内电流主导低阶HHG而带间/带内谐波的交叉阶对应一个与泵浦波长无关的特定光子能量，量子光学Lewenstein模型经鞍点积分后可高效嵌入宏观相位匹配模型、实现可扩展的近定量实验描述与设计）与体材料非线性光学主动调控（Floquet辅助驱动+线偏振HHG探针的电流谐波时空对称性选择定则与带隙m光子共振增强窗口），在强关联侧honeycomb/正方/三角单通道体系Mott相自旋子拓扑忠实继承无相互作用Floquet带拓扑而kagome型双通道几何阻挫体系关联会定性重构拓扑（等效单粒子拓扑判据失效），拓扑表征须由完整时间演化算符构造的时空缠绕数（Rudner不变量）、经Sambe表示推广并Cesàro求和正则化的Floquet-Středa公式或k回路Wilson line绕数诊断给出，且强驱动下周期演化带的拓扑响应还可归结为边带分辨陈数C_n——为量子化频率转换给出选择定则与幅值公式（菱方多层体系），整个描述以绝热（高频）近似为基础、在Berry曲率热点处失效须作非绝热修正，且光伏霍尔共振区观测到的螺旋度依赖霍尔电流可能由场致CPGE而非Floquet光致AHE主导。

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
| 石墨烯中实验观测的Floquet光致能隙 | 241±18 meV | paper:2026-2603.28725-observation-of-floquet-induced-gap-in-graphene |
| 气体HHG量子光学缀饰态模型数值计算中电子返回轨迹截断 | 电离后半个驱动光周期（half-cycle）内的返回轨迹 | paper:2025-2508.14212-a-unified-perspective-of-high-harmonic-generation-in-gases-a |
| 双色(ω–nω)Floquet驱动在2D Rashba非常规/补偿磁体中激活的垂直Edelstein极化幅值 | 0.5–1.5 µB | paper:2026-2606.31867-giant-perpendicular-edelstein-polarization-in-2d-compensated |
| Bi2Te3拓扑表面态亚周期tr-ARPES实验中驱动Floquet-Bloch准能带的MIR光子能量 | ℏΩ_MIR = 0.1 eV（对应Ω_MIR/2π = 25 THz） | paper:2023-2311.13309-buildup-and-dephasing-of-floquet-bloch-bands-on-subcycle-tim |

## 适用边界

适用于周期驱动情形——脉冲驱动下周期性假设要求强场包含约10–15个光周期（但Bi2Te3拓扑表面态以25 THz中红外强场经亚周期tr-ARPES已表明Floquet-Bloch副带可在单一光周期内出现而后被体态电子散射所摧毁、且MgO中经HHG谱学探测FBS已表明少周期近红外脉冲即可在强场区呈现Floquet特征、该指认不依赖稳态周期性假设而依赖晶体取向依赖指纹与数值解对照），稳态类占据与解析有效哈密顿量均限于高频（非共振、无真实吸收）近似成立的参数区，Floquet-Magnus高频展开作为光修饰能带的基准方法其适用边界已由综述界定、低频Floquet工程须越出该高频基准另行处理，而moiré方向现已由等效静态超晶格/等效哈密顿量构造获得具体实现（Dirac材料动态moiré型能带调制、扭转MoTe2圆偏振光缀饰moiré能带）但其高频展开的收敛性依赖于是否计入导带等远程能带的虚跃迁、缺省远程能带的极小模型下收敛性不保故相关结论须以包含远程带虚跃迁的计算为准，共振区虽可经光致带反转实现瞬态Floquet拓扑态（SnTe/tr-ARPES已验证）且石墨烯中亦经谐波Floquet谱学（圆偏振1550 nm基频生成FTI、相位锁定2ω驱动被缀饰能带内相干超快电子动力学）首次观测到光电流圆二色性、全光反常霍尔效应与谷极化电流、且这些电流呈强亚光周期相位敏感性——但该态仅在脉冲作用期间存在且要求晶体结构未被扰动、其时间寿命受限于体态散射等耗散通道（Bi2Te3亚周期tr-ARPES已直接捕获副带建立到被体态散射摧毁的完整单一光周期过程，其中高能电子经体态散射构成Floquet带的耗散机制），Floquet-Bloch副带在实验上是有限寿命的瞬态构建、存在亚周期时间尺度的建立与失相过程（瞬态能隙与失相时间须经Floquet-Bloch/Volkov缀饰态理论分析提取），石墨烯中新观测的241±18 meV Floquet光致能隙及耦合强度以扩展区图像准能量ħω折叠与交叉处avoided crossing的Floquet-Bloch拟合框架为前提、属共振区瞬态构建的定量提取而非稳态能带参数，石墨烯太赫兹驱动诱导拓扑相变与边界态的解读亦以Floquet准能谱的准能级边带复制与能隙打开图像为前提、属瞬态周期驱动构建且须满足脉冲含足够光周期的周期性假设，tr-ARPES观测须先区分固体内的真实Floquet副带与真空中的激光辅助（Volkov）光发射旁带方能可靠归因，谐波Floquet谱学（ω+2ω相位锁定双频）所观测光电流的亚光周期相位敏感性表明稳态准能带图像须与亚光周期微运动联合方能完整描述FTI内电子动力学，Floquet边带谱学虽把边带占据序列确立为实验可测的诊断量、但其对关联核结构与边沿统计的推断以边带谱边沿普适性的成立为前提，HHG谱学对Floquet-Bloch态的直接探测以MgO（宽禁带、少周期近红外强场驱动）中谐波产率的晶体取向依赖为指纹、其指认须联合含动态Stark位移修正的Floquet复制能带共振条件分析与含时薛定谔方程数值解——且HHG的动量积分本性会平均掉Floquet特征并可能经通道闭合效应抑制之、单色驱动场限制按波长谱分解Floquet贡献的能力，故向其他体系外推须以同样的取向依赖分析与数值对照为据（其结论表明FBS非绝热动力学在强场区持续存在、与tr-ARPES弱激发近平衡条件形成互补但属非绝热强场区结果），含相互作用体系须按ℏΩ与U之比划分低频/中间/高频非共振三区处理，交变磁体中光致效应依赖自旋轨道耦合（理想λ=0极限下消失，需0<λ<J）且d波长效自旋纹理须临界场λ′=λ、双色RKKY开关对光强/相位/手征组合高度敏感，黑磷中赝自旋选择的光致避免交叉与能带重整化结论来自Floquet-Bloch能带理论模拟、其杂化强度由带间跃迁矩阵元决定故外推至其他材料须以相应矩阵元计算为据，各向异性线偏振光驱动下的准能带结构与光致能隙参数依赖目前为解析Floquet周期驱动理论结果、其光致能隙的定量数值窗口尚无实验或第一性原理标定且结论限于该解析近似成立的参数区，应变石墨烯Floquet二阶拓扑绝缘体的角模出现判据与光致质量项同样来自非共振高频极限下van Vleck有效哈密顿量的解析结果、限于该近似成立的参数区且其定量参数窗口尚无实验或第一性原理标定、属高阶（二阶）拓扑方向的理论预言，强场下Berry曲率热点附近绝热Floquet准能带描述失效须作非绝热修正（而MgO HHG与Bi2Te3亚周期tr-ARPES结果均表明非绝热FBS动力学本身可在强场区持续并被亚周期时间域探测捕获），kagome型双通道几何阻挫体系中等效单粒子拓扑判据失效须辅以隶转子（团簇）平均场等强关联方法，完整拓扑表征须借助缠绕数、Wilson line绕数或Floquet-Středa响应（后者须经Cesàro求和正则化），而边带分辨陈数C_n给出的量子化频率转换选择定则与幅值公式目前为强驱动下周期演化带的理论结果（以菱方多层体系为载体）、尚待实验标定，光伏霍尔共振区螺旋度依赖霍尔电流的机理解读须在统一框架内区分光致AHE与场致CPGE，而新预言的Floquet自旋反铁电相由高频Magnus展开给出的对称性判据界定、其自旋分辨面内极化的定量结论限于满足该判据的共线反铁磁体（Floquet-DFT以单层MnPS3为载体）且驱动光场参数须落在第一性原理界定的实验可及窗口内、属理论预言尚待实验验证，Floquet对称性转换（周期驱动改变宿主对称性类别、把动量反对称自旋分裂转化为有效净自旋劈裂）目前为高频有效哈密顿量展开的理论结果、限于高频非共振近似成立的参数区，其定量参数窗口尚无实验或第一性原理标定，双色Floquet驱动激活巨垂直Edelstein极化（0.5–1.5 µB）的结论来自Floquet-Kubo/非平衡格林函数驱动稳态响应计算、属理论预言尚待实验验证——高阶d/f/g波非常规磁体须真双色驱动（n≥2）、单色驱动（含代表椭圆偏振的n=1情形）仅能覆盖低阶类且单色驱动在2D Rashba非常规磁体中产生的面外Zeeman类场保持C2z对称性故无法诱导垂直Edelstein极化，该响应的存在与否及幅值受Rashba自旋轨道耦合、磁宇称与第二束光谐波阶数及驱动构型（双线偏振/双圆偏振/圆-线）共同决定的普适选择定则约束，而量子光学/光子缀饰态HHG统一框架的近定量描述以强场与偶极近似、对电离计入Coulomb修正因子、束缚态可忽略为前提，且其气体谐波数值计算须截断电离后长于半周期的电子返回轨迹（以短轨迹占主导的近似），其谐波功率随阶数衰减更快于半经典理论的频率标度及带间/带内交叉谐波对应与泵浦波长无关特定光子能量的结论均限于该量子光学框架近似成立的体系。

## 代表作

- paper:2026-s41567-026-03429-7-optical-control-of-electrons-in-a-floquet-topological-insula
- paper:2025-2506.02238-non-adiabatic-hall-effect-at-berry-curvature-hot-spot-relate
- paper:2025-2511.23471-wilson-loops-symmetries-and-selective-bulk-boundary-correspo
- paper:2026-2609.17500-visualizing-berry-curvature-in-a-floquet-chern-insulator
- paper:2026-2602.14875-probing-topological-floquet-states-in-graphene-with-ultrafas
- paper:2024-2403.09935-topological-frequency-conversion-in-rhombohedral-multilayer
- paper:2026-2607.27335-parity-selective-spin-splitting-in-coplanar-antiferromagnets
- paper:2026-2602.20862-efficient-two-color-floquet-control-of-the-rkky-interaction

## 证据日志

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
- 2026-10-03｜r50｜仅简报｜[paper:2026-2609.16758-floquet-spin-antiferroelectric-phase-in-collinear-antiferrom] Floquet有效哈密顿量理论（高频Magnus展开）：解析给出周期驱动诱导的自旋依赖极化项及该相出现的对称性判据
- 2026-10-03｜r50｜仅简报｜[paper:2026-2609.16758-floquet-spin-antiferroelectric-phase-in-collinear-antiferrom] 第一性原理Floquet计算（Floquet-DFT）：在单层MnPS3上定量证实自旋分辨面内极化可实现，并界定实验可及的光场参数窗口
- 2026-10-03｜r52｜仅简报｜[paper:2024-2501.03798-build-up-and-dephasing-of-floquet-bloch-bands-on-subcycle-ti] Floquet-Bloch / Volkov 缀饰态理论分析：用于区分固体内的真实 Floquet 副带与真空中的激光辅助光发射旁带，并提取瞬态能隙与失相时间。
- 2026-10-03｜r53｜仅简报｜[paper:2026-2604.05244-edge-universality-in-floquet-sideband-spectra] Floquet边带谱学：边带占据序列是实验可测的量，构成检验关联核结构与边沿统计的直接窗口。
- 2026-10-04｜r56｜仅简报｜[paper:2024-1906.12135-low-frequency-and-moiré-floquet-engineering-a-review] Floquet-Magnus高频展开：作为基准方法给出光修饰能带的高频近似，并界定其适用边界。
- 2026-10-04｜r56｜仅简报｜[paper:2023-2302.00604-pseudospin-selective-floquet-band-engineering-in-black-phosp] Floquet-Bloch能带理论模拟：复现光致避免交叉与能带重整化，定量验证杂化强度由带间跃迁矩阵元决定。
- 2026-10-04｜r58｜仅简报｜[paper:2026-2603.29106-exploring-non-trivial-band-structure-and-spin-polarizations] Floquet 周期驱动理论：将各向异性线偏振光作为周期驱动，解析给出准能带结构与光致能隙的参数依赖。
- 2026-10-09｜r60｜仅简报｜[paper:2026-2609.28293-dynamic-moiré-like-band-modulation-in-dirac-materials-via-mu] Floquet高频展开/缀饰态方法：将时间周期驱动映射为等效静态超晶格哈密顿量，是光学moiré能带计算的核心工具
- 2026-10-09｜r60｜仅简报｜[paper:2026-2601.03104-floquet-engineering-of-twisted-mote2-homobilayer-with-circul] Floquet高频展开（Floquet-Magnus/van Vleck等效哈密顿量）：构造光缀饰莫尔能带的静态等效哈密顿量，并暴露出展开收敛性依赖于是否包含导带等远程能带的虚跃迁。
- 2026-10-10｜r63｜仅简报｜[paper:2026-2609.28680-altermagnetic-kondo-logic-via-floquet-symmetry-conversion] Floquet理论/高频有效哈密顿量展开：周期驱动改变宿主对称性类别，把动量反对称自旋分裂转化为有效净自旋劈裂，是全文核心对称性工程工具。
- 2026-10-10｜r66｜仅简报｜[paper:2024-2403.09935-topological-frequency-conversion-in-rhombohedral-multilayer] Floquet 边带分辨陈数理论：把强驱动下周期演化带的拓扑响应归结为边带分辨陈数 C_n，为量子化频率转换给出选择定则与幅值公式。
- 2026-10-10｜r67｜仅简报｜[paper:2026-2603.28725-observation-of-floquet-induced-gap-in-graphene] Floquet-Bloch理论（扩展区图像）：提供准能量ħω折叠与交叉处avoided crossing的分析框架，定量拟合出241±18 meV能隙并提取耦合强度。
- 2026-10-11｜r69｜回原文｜[paper:2025-2508.14212-a-unified-perspective-of-high-harmonic-generation-in-gases-a] 量子光学/光子缀饰态（Floquet）框架：以缀饰态间光子跃迁统一描述气体与固体谐波发射，为跨体系机制对照提供同一形式语言
- 2026-10-11｜r71｜仅简报｜[paper:2026-2602.14875-probing-topological-floquet-states-in-graphene-with-ultrafas] Floquet准能谱理论：用周期驱动下的准能级边带复制与能隙打开来解释太赫兹驱动诱导的拓扑相变与边界态出现。
- 2026-10-11｜r72｜回原文｜[paper:2025-2507.03791-floquet-engineering-unveiled-by-high-harmonic-generation] Floquet缀饰态理论分析：以含动态Stark位移修正的Floquet复制能带共振条件定量指认弧形特征的起源。
- 2026-10-17｜r76｜回原文｜[paper:2026-2606.31867-giant-perpendicular-edelstein-polarization-in-2d-compensated] Floquet-Kubo/非平衡格林函数响应计算：在驱动稳态中计算直流Edelstein响应张量，捕捉Floquet能带重构与边带共振增强
- 2026-10-18｜r82｜回原文｜[paper:2023-2311.13309-buildup-and-dephasing-of-floquet-bloch-bands-on-subcycle-tim] Floquet-Bloch 理论：用于刻画周期性驱动下晶体准能带结构，揭示其在亚周期尺度上的瞬态建立
- 2026-10-18｜r82｜回原文｜[paper:2023-2311.13309-buildup-and-dephasing-of-floquet-bloch-bands-on-subcycle-tim] Floquet 工程光谱学：通过光场参数调控瞬态准能带，连接能带形貌与可观测的退相动力学
- 2026-10-18｜r82｜回原文｜[paper:2024-2407.17917-optical-control-of-electrons-in-a-floquet-topological-insula] Floquet-Bloch准能带理论：把周期驱动下的能带折叠为含边带的准能谱，定量预言杂化隙位置、深度与拓扑变化
- 2026-10-18｜r84｜仅简报｜[paper:2026-2605.07190-floquet-second-order-topological-insulator-in-strained-graph] Floquet高频展开（van Vleck有效哈密顿量）：在非共振高频极限下解析给出准能谱与光致质量项，确立角模出现的参数判据。

<!-- /methods-settle:v1 -->

<!-- linsai-wikilinks -->
## 关联概念

- [[2026-2608_11192-floquet-engineering-of-topological-phases-and-magneto-optica]]
- [[2026-s41567-026-03429-7-optical-control-of-electrons-in-a-floquet-topological-insula]]
- [[2311.13309]]
- [[2407.17917]]
- [[2502.11967]]
- [[2503.21698]]
- [[2504.00122]]
- [[2505.19894]]
- [[2506.02238]]
- [[2507.03791]]
- [[2508.14212]]
- [[2510.02452]]
- [[2602.14875]]
- [[2602.20862]]
- [[2603.28725]]
- [[2603.29106]]
- [[2606.31867]]
- [[2607.02717]]
- [[2607.19483]]
- [[2607.19897]]
- [[2608.11192]]
- [[2609.06480]]
- [[2609.17500]]
- [[2609.28293]]
- [[Berry曲率]]
- [[Berry曲率热点处的非绝热Hall效应（Floquet-Bloch Wilson loop有效性相关）]]
- [[Chern数]]
- [[Dynamic moiré-like band modulation in Dirac materials via multi-beam optical interference]]
- [[Floquet边带]]
- [[Lewenstein模型]]
- [[MnPS3]]
- [[Observation of Floquet-induced gap in graphene]]
- [[arpes]]
- [[交变磁体]]
- [[光致反常霍尔效应]]
- [[双色调Floquet驱动在2D补偿磁体中产生巨垂直Edelstein极化]]
- [[拓扑绝缘体]]
- [[相位匹配]]
<!-- /linsai-wikilinks -->

---
title: "pump-probe"
type: "methods"
created: "2026-09-12T06:40:22Z"
updated: "2026-10-26T10:59:48Z"
tags: ["方法学", "type/method"]
related: ["1005.1253", "2010-1005_1253-electronic-correlations-in-double-ionization-of-atoms-in-pum", "2022-s41598-022-12348-5-attosecond-stable-dispersion-free-delay-line-for-easy-ultraf", "2024-PMC10881040-compact-realization-of-all-attosecond-pump-probe-spectroscop", "2024-s41567-024-02640-8-ultrafast-high-harmonic-spectroscopy-of-solids", "2025-s41467-025-62162-6-attosecond-spectroscopy-of-molecular-charge-transfer-uncover", "2026-2607_18421-coherent-magnons-driven-by-photomodulated-anisotropy-in-alte", "2405.17673", "2408.04136", "2412.02991", "2509.11722", "2601.09608", "2607.18421", "2609.17500", "2609.20085", "2610.12136", "Berry曲率", "Dynamical many-body control of high harmonic generation in a Mott insulator", "ELI ALPS SYLOS Compact 高强度阿秒光源：紧凑几何下的毫焦级 XUV 阿秒脉冲串", "Mott转变", "R-WSe₂/MoSe₂ 异质双层中 1s–2p 层间激子超快跃迁的贝里曲率贡献", "TDSE", "交变磁体", "光致相变", "固体超快高次谐波光谱学", "拓扑表面态", "相干声子", "相干控制", "超快自旋动力学", "阿秒脉冲串", "非线性光学", "高次谐波光谱学"]
source_raw: ""
growth_stage: "mature"
confidence: 0.9
updated_at: "2026-10-25T06:42:55Z"
settled_count: 28
aliases: ["pump-probe", "pump probe", "pumped-probe", "transient reflectivity", "time-resolved reflectivity", "泵浦探测", "抽运探测", "泵浦-探测"]
---

<!-- methods-settle:v1 -->

## 原理

泵浦脉冲（或驱动场）将样品激发到非平衡态，经可控延迟后由探测脉冲读取瞬态信号——飞秒波段读取瞬态光谱/显微衬度以追踪光激发后手性畴布居随延迟时间的演化，或以平衡探测的瞬态偏振旋转对序参量成像（如共线泵浦-探测构型下同时时空分辨MnTe奈尔矢量取向与相干磁振子振荡，并可通过光致各向异性调制使高温下磁振子频率随泵浦注量升高），也可采用时间分辨磁光Kerr谱（TR-MOKE）在同一MnTe交替磁体系于亚皮秒-纳秒尺度读取奈尔序的瞬态退磁与恢复动力学——且TR-MOKE已被证明在净磁矩为零的反铁磁/交变磁体中仍可时域读出自旋序参量动力学（净磁矩为零并非Kerr读出的限制）——还可在驱动开启后的飞秒-皮秒窗口内直接读取非平衡拓扑性质（如Floquet陈绝缘体中的Berry曲率）并可推广至器件级超快调制测量——以瞬态聚焦效率为读出通道提取非线性超透镜的超快调制（ps量级响应时间与约30%调制深度），或以飞秒时间分辨反射率为读出通道跟踪激发后电子布居与晶格（相干声子）动力学的超快演化、标定电子不稳定性的时间窗口——还可用泵浦-探测瞬态高次谐波（transient HHG）为读出通道，以时间分辨谐波强度与谱形追踪光致相变、载流子与声子动力学的演化，谐波对Mott转变、声子、自旋/磁序动力学呈亚周期响应，可在激发态或非平衡相中跟踪载流子、激子与序参量的亚周期演化及瞬态电子结构与有序相演化，且激发能在材料内弥散使退相干率随延迟时间改变、瞬态谐波强度因此构成这些特征寿命的探针，并可采用预泵浦-探测延迟扫描方案、以预泵浦产生的瞬态多体激发对探测场HHG做时间门控，读出doublon-holon布居的弛豫时间尺度，且可在双色泵浦-探测操控下以泵浦脉冲激活内壳层电子、强场探测脉冲读出高次谐波，实现芯极化分量的时间分辨开关控制，还可将HHG拓展为能量色散软X射线衍射读出：以HHG脉宽限定的时间窗在K边能段进行飞秒泵浦-探测时间分辨衍射、直接追踪样品超快结构/电子动力学，还可借助半导体高次谐波'自探测'叠层成像（self-probed ptychography）拓展读出方式：纳米图案化晶体同时充当成像物体与谐波产生介质，空间相干的固体HHG作为内在自探针，在紧聚焦、低平均功率飞秒光纤激光条件下即可对物体实现含结构信息的相干衍射成像与相位重构，而泵浦-探测时间分辨谐波谱在延迟维度扩展扫描，把单次相位重构推广为瞬态相位随时间演化的轨迹测量——亦可用时间分辨二次谐波（trSHG）为读出通道，同时实时读取铁电极化（反演对称性破缺）与相干滑移声子振荡、实现序参量级的时间分辨探测，且可通过同步强场泵浦与SHG探测在亚皮秒时间窗口内追踪χ^(2)随占据分布的瞬态演化（超快巨增强），表明trSHG的χ(2)读出对非平衡载流子占据分布的调制同样敏感、并不限于反演破缺序参量，还可用Δχ(2)为观测量跟踪表面态载流子注入与弛豫的时间演化、给出皮秒量级表面动力学的光学读取（χ(2)读出对拓扑表面态载流子动力学亦敏感、具表面敏感性），并可扩展为双泵浦-探测构型（同时扫描双泵浦脉冲间延迟与泵浦-探测延迟），通过同相顺序激发（'冷驱动'，要求振动相干性持续超过电子激发）突破单脉冲相干声子振幅饱和、在等总光能下显著提升滑移声子振幅，从而实现激发态大振幅相干振动谱学——并可将旋转各向异性SHG（RA-SHG）推广到非平衡态的时间分辨泵浦-探测（时间分辨RA-SHG）：以SHG强度随方位角/偏振旋转的角依赖约束对称性允许的非线性极化率张量分量并区分候选点群（正入射几何用平行/交叉偏振通道，斜入射几何经SS/SP/PS/PP四通道中P偏振的面内-面外混合场可选测含z指标的张量元），从而在超快时间尺度追踪对称性与序参量演化，且与SHG显微互补——后者可视化管理对称性相关畴的空间组织——还可用太赫兹时域光谱（THz-TDS）泵浦-探测为低能读出通道：直接测量瞬态复电导率/介电函数随延迟时间的演化，定量读出超导凝聚、声子软化与序参量动力学——还可用THz泵浦-探测/太赫兹发射谱为读出通道：利用THz频段交换场驱动的超快自旋进动，实现皮秒级序参量读出与自旋动力学表征（尤其面向交变磁等自旋电子学体系的超快自旋动力学）——还可用微波激励时间分辨铁磁共振（TR-FMR）泵浦-探测：以CPW交变磁场驱动磁化进动为泵浦、EUV脉冲时间采样为探测，实现元素特异的高带宽磁谱读出，单套装置一次覆盖0–62 GHz宽带磁谱——还可采用拓扑频率转换（Nathan–Rudner量子化泵浦-探测混合）读出通道：在泵浦驱动修饰能带的前提下，以弱探测场的线性响应产生频率转换电流，直接读取驱动修饰能带的陈数，其电流幅值以Ce²/h量子化且不依赖弛豫时间与驱动强度（拓扑主导的量子化响应）——阿秒波段则以双色XUV间的可变延迟扫描电子/离子产额直接读取阿秒尺度超快动力学，并可经分束-延迟-合束的束线设计构成XUV-XUV泵浦-探测构型、以两臂同步XUV脉冲实现非线性泵浦-探测布局（XUV非线性光学的关键束线设计，将阿秒读出从电子/离子产额拓展至XUV非线性响应），还可用XUV+IR阿秒泵浦-探测结合Fano自电离线型分析：借助自电离态Fano参数解读信号线型随延迟的调制、区分共振与非共振成分，把阿秒延迟扫描读出与谱线型定量分析相结合，还可用阿秒XUV-IR泵浦-探测以双电离（DI）产率对延迟的剧烈依赖为读出通道：XUV泵浦光电离引发的shake-up效应（XUV光子能在出射电子与剩余电子间经电子-电子关联共享）与强场IR探测的再散射机制经电子能量转移紧密耦合、共同主导非顺序双电离，从而以延迟扫描时间分辨原子内电子-电子关联（shake-up）动力学，并可经延迟与强度直接控制DI产率及双/单电离相对强度，还可在XUV+IR泵浦-探测构型下以双光子干涉/相干控制为读出通道：干涉项对路径间相对相位的敏感性被用作放大非偶极响应、甚至反转表观手性不对称的手段，使阿秒泵浦-探测读出延伸至非偶极与手性光发射不对称的相干操控——还可用光泵浦-探测（optical pump-probe）超快光谱为读出通道、在时域分辨光激发后质子诱导集体动力学的产生与弛豫（该简报显示此读出与另一手段联用，但其名称在摘要中截断、待原文核实）——还可用超快THz/中红外瞬态泵浦-探测（瞬态带内光谱）为读出通道：在时间域分辨1s–2p层间激子跃迁中几meV量级的贝里曲率劈裂，把对Berry曲率类拓扑量的时域读出从驱动开启的非平衡瞬态延伸至激子低能标度（目前为提出的实验途径）——并借助免逐点重对准的宽范围延迟线逐点/连续扫描延迟轴以分辨跨越阿秒至纳秒多个量级的超快动力学。

## 参数表

| 参数 | 数值 | 出处 |
| --- | --- | --- |
| 双电子1D模型原子势阱深度 v0（氦-like原子TDSE模拟） | 1.6 a.u. | paper:2010-1005.1253-electronic-correlations-in-double-ionization-of-atoms-in-pum |
| 双电子1D模型原子势阱全宽 2a（氦-like原子TDSE模拟） | 5.6 a.u. | paper:2010-1005.1255-electronic-correlations-in-double-ionization-of-atoms-in-pum |
| TR-FMR单套装置宽带磁谱覆盖范围 | 0–62 GHz | paper:2024-2402.00783-element-specific-and-high-bandwidth-ferromagnetic-resonance |
| 固体HHG典型驱动波长范围 | 约1–5 μm（近-中红外，800 nm Ti:sapphire及更短波长亦已演示） | paper:2026-2609.20085-transient-high-harmonic-generation-from-solids-fro |
| 固体HHG典型驱动脉宽 | 数十飞秒至数个光学周期 | paper:2026-2609.20085-transient-high-harmonic-generation-from-solids-fro |
| 固体HHG典型驱动脉冲能量 | μJ量级（中等紧聚焦下一般即足够） | paper:2026-2609.20085-transient-high-harmonic-generation-from-solids-fro |
| 1s–2p层间激子贝里曲率劈裂量级（超快THz/中红外瞬态带内光谱拟在时域分辨的目标） | 几 meV | paper:2024-2408.04136-berry-curvature-contribution-towards-1s-2p-interlayer-excito |

## 适用边界

时间分辨本领受限于泵浦/探测脉宽与时间抖动，在阿秒/XUV波段还须依赖亚飞秒级延迟轴标定与XUV色散（啁啾）管理才能获得fs级时延定量不确定度；XUV-XUV非线性泵浦-探测构型还须依托分束-延迟-合束束线设计（如紧凑几何高强度阿秒光源）在两臂提供同步且峰值强度足够的XUV脉冲、方能驱动XUV非线性过程作为读出通道；XUV+IR阿秒泵浦-探测的Fano线型分析读出则要求体系存在具有明确Fano参数的自电离态、且信号线型随延迟的调制可解析并分解为共振与非共振成分；序参量成像、非平衡拓扑读取与器件级调制测量均要求样品/器件具有与目标量耦合的可测瞬态信号且光激发动力学可重复——不同读出通道的时域覆盖与前提不同：磁光Kerr读出可覆盖亚皮秒-纳秒的退磁/恢复动力学且不要求净磁矩（但需目标自旋序与可测瞬态Kerr信号耦合），时间分辨反射率读出可跟踪电子布居与相干声子动力学（需反射率变化与目标电子/晶格动力学耦合），瞬态HHG读出可实现亚周期响应（需固体样品在强场条件下可产生HHG且谐波信号与激发态/非平衡相中的载流子、激子、有序相/电子结构等目标量耦合），但其解读受传播效应与机制指认双重限制：相位失配、吸收与驱动强度空间变化会筛选发射轨迹并以貌似短微观T2的方式压制远场信号、而局域电子-空穴相干仍完好，二者无法仅凭谐波产率区分；带间/带内电流分解依赖于基组选择且仅总电流为可观测量，单一主导微观机制（如电子-空穴再碰撞 vs 无再碰撞的Kerr型响应/非闭合轨迹）的指认只能基于模型解读而非唯一实验观测，且与给定谐波阶数关联的压制不必随阶数单调增长；双色HHG中驱动与控制束时间重叠的方案多用于波形整形以优化谐波产率（或以非公度场抑制谐波、偏向波混频）而非探测材料；固体HHG驱动波长须折中选取（长波长在固定场强下增大有质动力能与倒空间偏移、有利于高阶谐波与降低截止所需场强，故多为约1–5 μm近-中红外、数十飞秒至数个光学周期脉宽、μJ量级脉冲能量，800 nm Ti:sapphire及更短波长亦已演示），双色芯极化操控读出则进一步要求泵浦可选择性激活目标内壳层电子且强场探测谐波读出与芯极化分量耦合，HHG能量色散软X射线衍射读出的时间窗由HHG脉宽限定且限于K边能段（需软X射线衍射信号与目标结构/电子动力学耦合、依赖HHG光源在相应能段的可用性），自探测HHG叠层成像读出则进一步要求样品本身为可在强场（~0.2 TW/cm²量级峰值强度）下产生空间相干谐波的固体、纳米图案化晶体兼作物体与产生介质（2-in-1构型），且瞬态相位轨迹测量须在每一延迟点重复叠层扫描与重构、依赖衍射图样信噪比与重构收敛，非线性超透镜聚焦效率调制读出覆盖~ps量级响应，Berry曲率等非平衡拓扑性质仅在驱动开启后的飞秒-皮秒瞬态窗口内可读——trSHG读出需体系具反演对称性破缺及可测瞬态SHG响应，而占据分布敏感的χ(2)超快巨增强读出进一步要求强场泵浦与SHG探测严格同步、其可追踪窗口限于亚皮秒量级且需瞬态SHG/χ(2)响应与载流子占据分布演化明确耦合，Δχ(2)表面态读出则进一步要求样品表面态（拓扑表面态）载流子注入/弛豫动力学对瞬态χ(2)有可测调制、可读时标为皮秒量级（属表面动力学的光学读取而非体相反转破缺序参量读出），时间分辨RA-SHG进一步受SHG对称性分析的固有局限约束：单一几何测得的角度依赖只是完整非线性极化率张量在该几何下的投影，不同点群在未触及区分性张量元时可产生相同或相近图样、故不唯一确定点群，消歧需多偏振通道（斜入射SS/SP/PS/PP）、变入射角、正/斜入射组合、不同晶面及光子能量依赖、相位敏感或畴分辨SHG；斜入射下仅旋转偏振一般不等价于旋转样品方位（除非散射面同步旋转），解读角依赖须谨慎，并须标定偏振光学（对准、偏振依赖透射/延迟、正交通道泄漏）、抑制杂散背景光、并以跨相变跟踪对称破缺分量的出现来增强指派置信度；正入射几何无法触及含z指标的面外张量元（需斜入射）——单脉冲相干声子驱动还受振幅饱和限制：WTe2滑移声子振幅在吸收注量约1.6 mJ cm⁻²（对应ab initio电子温度3100 K）处饱和、更高注量下反而下降（线性DECP模型失效，须态分辨描述：高能载流子布居产生的均匀电荷分布反制滑移模驱动力），泵浦脉冲重叠导致的振幅抑制可持续约2 ps（与载流子寿命一致），突破该极限需振动相干性长于电子激发的双脉冲同相顺序激发（'冷驱动'）方案；结合WTe2/MoTe2瞬态反射率与时间分辨X射线衍射结果，该饱和行为可能是此类体系的一般特征，更高频声子模振幅仍随注量单调增长；MnTe中奈尔矢量振荡仅低温钉扎于平衡取向、高温则位移到非平衡取向且频率随注量上升（与常规加热软化相反），解读频率移动须区分光致各向异性与热效应——THz-TDS泵浦-探测读出要求低能THz探测与目标瞬态复电导率/介电函数演化明确耦合、方能定量读取超导凝聚、声子软化与序参量动力学，THz泵浦-探测/太赫兹发射谱读出则要求THz频段交换场可有效驱动目标体系（如交变磁体系）的超快自旋进动、且THz发射/探测信号与序参量明确耦合，其时域读出限于皮秒量级，预泵浦门控HHG读出则要求预泵浦可产生瞬态多体激发、其门控窗口受doublon-holon布居弛豫时间限定且探测场HHG对该多体激发敏感——拓扑频率转换（量子化泵浦-探测混合）读出则要求泵浦驱动下形成具有明确陈数的驱动修饰能带、且仅在弱探测场线性响应区间内读出，其量子化电流幅值不依赖弛豫时间与驱动强度（对非拓扑因素稳健）但读出的是驱动修饰能带拓扑而非一般瞬态动力学，对无驱动修饰能带拓扑可言的体系不适用——阿秒XUV-IR双电离产率读出则要求对电子-电子关联（shake-up与再散射及其经电子能量转移的耦合）做含时双电子层面的完整描述：单活性电子（SAE）近似与XUV突变近似在强探测脉冲等许多泵浦-探测情景下失效，且XUV泵浦强度弱、通常需强IR探测脉冲方可读出DI延迟依赖；现有DI延迟依赖与可控性结论出自一维模型原子（软势阱近似氦-like原子）TDSE模拟的理论预言，其时间分辨实验观测在当时尚属'实验可及的预言'、须经实验验证——XUV+IR双光子干涉/相干控制读出则要求可相干叠加的双光子路径及其相对相位可控，且非偶极响应与手性不对称可被干涉项放大乃至反转符号，故测得的'表观手性不对称'依赖路径间相对相位、并非体系内禀固定量，解读须结合对相对相位的表征与控制——微波激励TR-FMR泵浦-探测读出则要求CPW交变磁场能有效驱动样品磁化进动、并以EUV脉冲作时间采样（需元素特异EUV探测光源），其泵浦为微波交变磁场而非光脉冲激发，单套装置一次覆盖0–62 GHz宽带磁谱——质子诱导集体动力学的光泵浦-探测读出目前仅见简报线索（摘要显示其与另一手段联用但该手段名称被截断），探测信号与集体动力学的具体耦合机制及适用条件待回读原文核实后方宜定量解读——超快THz/中红外瞬态带内光谱读出则要求THz/中红外带内探测与激子内跃迁（1s–2p）及其贝里曲率劈裂明确耦合、且时域测量灵敏度足以分辨几meV量级劈裂，该方案目前仅见简报、属提出的实验途径，可行性与适用条件待回读原文核实与实验演示——对不可逆/单次过程及无瞬态响应体系不适用。

## 代表作

- paper:2026-2603.22921-chemical-and-optical-control-of-chiral-domain-dynamics-in-1t
- paper:2024-PMC10881040-compact-realization-of-all-attosecond-pump-probe-spectroscop
- paper:2022-s41598-022-12348-5-attosecond-stable-dispersion-free-delayline-for-easy-ultraf
- paper:2025-s41567-025-62162-6-attosecond-spectroscopy-of-molecular-charge-transfer-uncover
- paper:2026-2607.18421-coherent-magnons-driven-by-photomodulated-anisotropy-in-alte
- paper:2026-2609.17500-visualizing-berry-curvature-in-a-floquet-chern-insulator
- paper:2026-PhysRevLett.136.256702-ultrafast-magneto-optical-fingerprints-of-altermagnetism-in
- paper:2026-2608.24633-ultrafast-tuning-of-the-focusing-efficiency-of-a-nonlinear-a

## 证据日志

- 2026-09-13｜r15｜仅简报｜[paper:2024-PMC10881040-compact-realization-of-all-attosecond-pump-probe-spectroscop] 阿秒泵浦-探测光谱学：以双色 XUV 间的可变延迟扫描电子/离子产额，直接读取阿秒尺度超快动力学
- 2026-09-13｜r15｜仅简报｜[paper:2022-s41598-022-12348-5-attosecond-stable-dispersion-free-delay-line-for-easy-ultraf] 宽范围延迟扫描泵浦-探测计量：演示该延迟线可直接用于超快泵浦-探测计时测量，省去逐点重对准。
- 2026-09-13｜r15｜仅简报｜[paper:2025-s41467-025-62162-6-attosecond-spectroscopy-of-molecular-charge-transfer-uncover] 阿秒泵浦-探测延迟扫描与啁啾管理：亚飞秒延迟轴标定与XUV色散控制是获得fs级时延定量不确定度的关键技术环节。
- 2026-09-18｜r20｜回原文｜[paper:2026-2607.18421-coherent-magnons-driven-by-photomodulated-anisotropy-in-alte] 时间分辨泵浦-探测成像（序参量成像）：在时空上同时分辨奈尔矢量取向与相干磁振子振荡，实现交磁序非平衡动力学的直接可视化。
- 2026-09-19｜r21｜仅简报｜[paper:2026-2609.17500-visualizing-berry-curvature-in-a-floquet-chern-insulator] 泵浦-探测超快测量架构：Berry曲率在驱动开启的飞秒-皮秒窗口内被读取，说明非平衡拓扑性质可在 transient 时标上直接测量。
- 2026-09-19｜r22｜仅简报｜[paper:2026-PhysRevLett.136.256702-ultrafast-magneto-optical-fingerprints-of-altermagnetism-in] 时间分辨泵浦-探测磁光Kerr谱（TR-MOKE）：在亚皮秒-纳秒尺度追踪MnTe交替磁Néel序的瞬态退磁与恢复动力学
- 2026-09-19｜r27｜仅简报｜[paper:2026-2608.24633-ultrafast-tuning-of-the-focusing-efficiency-of-a-nonlinear-a] 泵浦-探测超快调制测量：用于提取~ps量级聚焦效率调制的响应时间与调制深度（~30%）。
- 2026-09-20｜r28｜仅简报｜[paper:2024-2504.05020-time-resolved-magneto-optical-kerr-effect-in-the-altermagnet] 时间分辨磁光Kerr效应（TR-MOKE）泵浦-探测：证明在净磁矩为零的反铁磁/交变磁体中仍可时域读出自旋序参量动力学，是实现零磁矩体系超快磁读出的直接技术证据。
- 2026-09-20｜r29｜仅简报｜[paper:2025-2509.11722-ultrafast-cooperative-electronic-structural-and-magnetic-swi] 飞秒泵浦-探测时间分辨反射率：跟踪激发后电子布居与晶格（相干声子）动力学的超快演化，标定电子不稳定性的时间窗口。
- 2026-09-20｜r30｜仅简报｜[paper:2024-s41567-024-02640-8-ultrafast-high-harmonic-spectroscopy-of-solids] 泵浦-探测瞬态高次谐波（transient HHG）：演示谐波对 Mott 转变、声子、自旋/磁序动力学的亚周期响应，可跟踪瞬态电子结构与有序相演化。
- 2026-09-26｜r35｜回原文｜[paper:2025-2508.16422-coherent-phonon-control-beyond-amplitude-saturation-in-a-sli] 时间分辨SHG（泵浦-探测二次谐波）：同时实时读取铁电极化（反演对称性破缺）与相干滑移声子振荡，是序参量级的时间分辨探测手段。
- 2026-09-26｜r41｜回原文｜[paper:2026-2605.30584-symmetry-resolved-second-harmonic-generation-in-quantum-and] 时间分辨泵浦-探测SHG（路线图）：将 RA-SHG 推广到非平衡态，追踪超快时间尺度上的对称性与序参量演化。
- 2026-09-27｜r42｜回原文｜[paper:2022-2206.08333-self-probed-ptychography-from-semiconductor-high-harmonic-ge] 泵浦-探测时间分辨谐波谱：在延迟维度扩展扫描，把单次相位重构推广为瞬态相位随时间演化的轨迹测量。
- 2026-10-02｜r47｜仅简报｜[paper:2024-2407.05964-ultrafast-energy-dispersive-soft-x-ray-diffraction-in-the-wa] 飞秒泵浦-探测时间分辨衍射：以HHG脉宽限定的时间窗在K边能段追踪样品超快结构/电子动力学。
- 2026-10-04｜r58｜仅简报｜[paper:2024-2408.02310-laser-induced-core-polarization-effects-in-high-order-harmon] 双色泵浦-探测操控：泵浦脉冲激活内壳层电子、强场探测脉冲读出谐波，实现芯极化分量的时间分辨开关控制。
- 2026-10-04｜r59｜仅简报｜[paper:2024-2412.02991-ultrafast-giant-enhancement-of-second-harmonic-generation-th] 泵浦-探测时间分辨二次谐波测量：通过同步强场泵浦与 SHG 探测，在亚皮秒时间窗口内追踪 χ^(2) 随占据分布的瞬态演化
- 2026-10-09｜r60｜仅简报｜[paper:2026-2610.11126-probing-and-manipulating-quantum-materials-with-st] 太赫兹时域光谱（THz-TDS）泵浦-探测：直接测量瞬态复电导率/介电函数随延时的演化，定量读出超导凝聚、声子软化与序参量动力学。
- 2026-10-09｜r60｜仅简报｜[paper:2026-2610.12136-dynamical-many-body-control-of-high-harmonic-gener] 泵浦-探测延迟扫描方案：以预泵浦产生的瞬态多体激发对探测场 HHG 做时间门控，读出 doublon-holon 布居的弛豫时间尺度。
- 2026-10-10｜r66｜仅简报｜[paper:2024-2403.09935-topological-frequency-conversion-in-rhombohedral-multilayer] 拓扑频率转换（Nathan–Rudner 量子化泵浦-探测混合）：提供用弱探测场线性响应读取驱动修饰带陈数的通道，电流幅值以 Ce²/h 量子化且与弛豫时间、驱动强度无关。
- 2026-10-11｜r69｜仅简报｜[paper:2026-2601.09608-a-high-intensity-attosecond-light-source-in-compact-geometry] XUV-XUV泵浦-探测构型（分束-延迟-合束）：实现两臂同步XUV脉冲的非线性泵浦-探测布局，是XUV非线性光学的关键束线设计。
- 2026-10-11｜r72｜仅简报｜[paper:2025-2507.03845-non-resonant-coherent-amplitude-transfer-in-attosecond-four] XUV+IR 阿秒泵浦-探测结合Fano自电离线型分析：借助自电离态Fano参数解读信号线型随延迟的调制，区分共振与非共振成分。
- 2026-10-17｜r75｜仅简报｜[paper:2025-1nbk-9khj-topological-surface-states-dominated-second-harmonic-generat] 时间分辨泵浦-探测SHG：以Δχ(2)为观测量跟踪表面态载流子注入与弛豫的时间演化，给出皮秒量级表面动力学的光学读取。
- 2026-10-17｜r77｜回原文｜[paper:2010-1005.1253-electronic-correlations-in-double-ionization-of-atoms-in-pum] 阿秒XUV–IR泵浦-探测延迟扫描：以双电离产率对延迟的剧烈依赖作为shake-up关联动力学的时间分辨探针
- 2026-10-17｜r78｜仅简报｜[paper:2024-2405.17673-ultrafast-high-harmonic-spectroscopy-of-solids] 泵浦-探测瞬态HHG：在激发态或非平衡相中跟踪载流子、激子与序参量的亚周期演化
- 2026-10-23｜r87｜仅简报｜[paper:2024-2402.00783-element-specific-and-high-bandwidth-ferromagnetic-resonance] 微波激励时间分辨铁磁共振（TR-FMR）泵浦-探测：CPW 交变磁场驱动磁化进动、EUV 脉冲时间采样，单套装置一次覆盖 0–62 GHz 宽带磁谱。
- 2026-10-24｜r92｜仅简报｜[paper:2026-2607.00598-nondipole-contributions-to-attosecond-chiral-photoionization] 双光子干涉/相干控制（XUV+IR泵浦-探测构型）：干涉项对路径间相对相位的敏感性被用作放大非偶极响应、甚至反转表观手性不对称的手段。
- 2026-10-24｜r93｜回原文｜[paper:2026-2609.20085-transient-high-harmonic-generation-from-solids-fro] 泵浦-探测瞬态HHG谱学：以时间分辨的谐波强度与谱形追踪光致相变、载流子与声子动力学的演化。
- 2026-10-25｜r95｜仅简报｜[paper:2026-2610.26387-ultrafast-proton-induced-collective-dynamics-regul] 光泵浦–探测（optical pump–probe）超快光谱：在时域分辨光激发后质子诱导集体动力学的产生与弛豫；摘要显示与另一手段联用但其名称被截断。
- 2026-10-25｜r96｜仅简报｜[paper:2025-2508.09748-altermagnetic-spintronics] THz泵浦-探测/THz发射谱：利用THz频段交换场驱动的超快自旋进动，实现皮秒级序参量读出与动力学表征。
- 2026-10-25｜r97｜仅简报｜[paper:2024-2408.04136-berry-curvature-contribution-towards-1s-2p-interlayer-excito] 超快THz/中红外瞬态泵浦-探测方案：提出以瞬态带内光谱在时间域分辨几meV贝里曲率劈裂的实验途径。

<!-- /methods-settle:v1 -->

<!-- linsai-wikilinks -->
## 关联概念

- [[1005.1253]]
- [[2010-1005_1253-electronic-correlations-in-double-ionization-of-atoms-in-pum]]
- [[2022-s41598-022-12348-5-attosecond-stable-dispersion-free-delay-line-for-easy-ultraf]]
- [[2024-PMC10881040-compact-realization-of-all-attosecond-pump-probe-spectroscop]]
- [[2024-s41567-024-02640-8-ultrafast-high-harmonic-spectroscopy-of-solids]]
- [[2025-s41467-025-62162-6-attosecond-spectroscopy-of-molecular-charge-transfer-uncover]]
- [[2026-2607_18421-coherent-magnons-driven-by-photomodulated-anisotropy-in-alte]]
- [[2405.17673]]
- [[2408.04136]]
- [[2412.02991]]
- [[2509.11722]]
- [[2601.09608]]
- [[2607.18421]]
- [[2609.17500]]
- [[2609.20085]]
- [[2610.12136]]
- [[Berry曲率]]
- [[Dynamical many-body control of high harmonic generation in a Mott insulator]]
- [[ELI ALPS SYLOS Compact 高强度阿秒光源：紧凑几何下的毫焦级 XUV 阿秒脉冲串]]
- [[Mott转变]]
- [[R-WSe₂/MoSe₂ 异质双层中 1s–2p 层间激子超快跃迁的贝里曲率贡献]]
- [[TDSE]]
- [[交变磁体]]
- [[光致相变]]
- [[固体超快高次谐波光谱学]]
- [[拓扑表面态]]
- [[相干声子]]
- [[相干控制]]
- [[超快自旋动力学]]
- [[阿秒脉冲串]]
- [[非线性光学]]
- [[高次谐波光谱学]]
<!-- /linsai-wikilinks -->

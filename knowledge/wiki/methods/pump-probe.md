---
title: "pump-probe"
type: "methods"
created: "2026-09-12T06:40:22Z"
updated: "2026-11-02T04:50:31Z"
tags: ["方法学", "type/method"]
related: ["1005.1253", "2010-1005_1253-electronic-correlations-in-double-ionization-of-atoms-in-pum", "2022-s41598-022-12348-5-attosecond-stable-dispersion-free-delay-line-for-easy-ultraf", "2024-2402.00783-element-specific-and-high-bandwidth-ferromagnetic-resonance", "2024-PMC10881040-compact-realization-of-all-attosecond-pump-probe-spectroscop", "2024-s41567-024-02640-8-ultrafast-high-harmonic-spectroscopy-of-solids", "2025-2501.05121-improving-signal-to-noise-ratios-in-pump-probe-spectroscopy", "2025-2504.03999-automated-polarization-rotation-for-multi-axis-rotational-an", "2025-s41467-025-62162-6-attosecond-spectroscopy-of-molecular-charge-transfer-uncover", "2026-2607_18421-coherent-magnons-driven-by-photomodulated-anisotropy-in-alte", "2026-2609.20085-transient-high-harmonic-generation-from-solids-fro", "2402.12764", "2405.17673", "2408.04136", "2412.02991", "2501.05121", "2504.03999", "2504.06130", "2509.11722", "2511.14678", "2601.09608", "2607.18421", "2609.17500", "2609.20085", "2610.12136", "Berry", "Berry曲率", "Dynamical many-body control of high harmonic generation in a Mott insulator", "ELI ALPS SYLOS Compact 高强度阿秒光源：紧凑几何下的毫焦级 XUV 阿秒脉冲串", "Han", "Mott转变", "R-WSe₂/MoSe₂ 异质双层中 1s–2p 层间激子超快跃迁的贝里曲率贡献", "TDSE", "交变磁体", "光致相变", "固体超快高次谐波光谱学", "拓扑表面态", "相干声子", "相干控制", "超快自旋动力学", "阿秒脉冲串", "非线性光学", "高次谐波光谱学"]
source_raw: ""
growth_stage: "mature"
confidence: 0.9
updated_at: "2026-10-31T16:53:41Z"
settled_count: 32
aliases: ["pump-probe", "pump probe", "pumped-probe", "transient reflectivity", "time-resolved reflectivity", "泵浦探测", "抽运探测", "泵浦-探测"]
---

<!-- methods-settle:v1 -->

## 原理

泵浦脉冲（或驱动场）将样品激发到非平衡态，经可控延迟后由探测脉冲读取瞬态信号——飞秒波段读取瞬态光谱/显微衬度以追踪光激发后手性畴布居随延迟时间的演化，或以平衡探测的瞬态偏振旋转对序参量成像（如共线泵浦-探测构型下同时时空分辨MnTe奈尔矢量取向与相干磁振子振荡，并可通过光致各向异性调制使高温下磁振子频率随泵浦注量升高），也可采用时间分辨磁光Kerr谱（TR-MOKE）于亚皮秒-纳秒尺度读取奈尔序的瞬态退磁与恢复动力学（净磁矩为零并非Kerr读出的限制）；可在驱动开启后的飞秒-皮秒窗口内直接读取非平衡拓扑性质（如Floquet陈绝缘体中的Berry曲率）并可推广至器件级超快调制测量，以瞬态聚焦效率为读出通道提取非线性超透镜的ps量级、约30%调制深度的超快调制，或以飞秒时间分辨反射率跟踪激发后电子布居与晶格（相干声子）动力学、标定电子不稳定性的时间窗口；还可用泵浦-探测瞬态高次谐波（transient HHG）以时间分辨谐波强度与谱形追踪光致相变、载流子与声子及自旋/磁序动力学的亚周期响应（激发能在材料内弥散使退相干率随延迟改变、瞬态谐波强度构成特征寿命探针，并可在相变演化中实时追踪谐波谱与电离产额、区分结构无序与热/等离子体瞬态效应；巨增强的阿秒隧穿电离与随之增强的退相干相互竞争、退相干印刻于HHG谱roll-off，使固体表面HHG谱学能在深亚波长尺度探测介质中程有序，并可延伸至声子零点运动等动态无序及液相阿秒量子动力学），并可以预泵浦-探测延迟扫描以瞬态多体激发门控探测场HHG、读出doublon-holon布居弛豫时间尺度，在双色泵浦-探测操控下以泵浦激活内壳层电子、强场探测读出高次谐波实现芯极化分量的时间分辨开关，将HHG拓展为能量色散软X射线衍射读出（光学泵浦+软X射线衍射探测，谐波由驱动被动产生故泵浦-探测定时抖动极小，以HHG脉宽限定时间窗在K边能段做飞秒时间分辨衍射），及半导体HHG'自探测'叠层成像（纳米图案化晶体兼充成像物体与谐波介质，泵浦-探测延迟扫描把单次相位重构推广为瞬态相位随时间演化的轨迹测量）；亦可用时间分辨二次谐波（trSHG）同时实时读取铁电极化（反演对称性破缺）与相干滑移声子振荡、实现序参量级探测，通过同步强场泵浦与SHG探测在亚皮秒窗口追踪χ^(2)随占据分布的瞬态演化（χ(2)读出不限于反演破缺序参量），以Δχ(2)为观测量跟踪拓扑表面态载流子注入与弛豫的皮秒表面动力学，并可扩展为双泵浦-探测构型以同相顺序激发（'冷驱动'）突破单脉冲相干声子振幅饱和、在等总光能下显著提升滑移声子振幅，以及时间分辨RA-SHG以SHG角依赖约束非线性极化率张量分量、区分候选点群、在超快时间尺度追踪对称性与序参量演化（与SHG显微互补，并可经自动化偏振旋转逐延迟采集完整RA图样、跟踪光致对称性与张量元动力学，已在GaAs演示）；还可将泵浦-探测型参量信号读出推广到飞秒尺度分辨相干带隙调制的瞬态演化及其在SH信号中的映射——A激子共振附近光致OS/BS位移引起的强度依赖能级蓝移使SH强度偏离标准二次定标，经半导体布洛赫方程（SBE）模型解读并可提取退相干时间与跃迁偶极元等基本材料参数，微扰区光学带隙工程调制有望与超表面/光腔联用在更低激发强度获得可观非线性调制；还可用THz-TDS泵浦-探测直接测量瞬态复电导率/介电函数演化、定量读出超导凝聚、声子软化与序参量动力学，用THz泵浦-探测/太赫兹发射谱以THz频段交换场驱动超快自旋进动实现皮秒级序参量读出（面向交变磁自旋电子学体系），用微波激励TR-FMR泵浦-探测以CPW交变磁场驱动磁化进动、EUV脉冲时间采样实现元素特异高带宽磁谱读出（单套装置一次覆盖0–62 GHz），用拓扑频率转换（Nathan–Rudner量子化泵浦-探测混合）以弱探测场线性响应的频率转换电流直接读取驱动修饰能带陈数（幅值以Ce²/h量子化、不依赖弛豫时间与驱动强度）；阿秒波段以双色XUV间可变延迟扫描电子/离子产额读取阿秒动力学，可经分束-延迟-合束构成XUV-XUV非线性泵浦-探测构型，可用XUV+IR结合Fano自电离线型分析区分共振与非共振成分，以双电离产率对延迟的依赖读出原子内电子-电子关联（shake-up与再散射）动力学并经延迟与强度控制DI产率，及以双光子干涉/相干控制放大非偶极响应乃至反转表观手性不对称，X射线端还可依托X-FEL单发阿秒脉冲产生（如LCLS的XLEAP方案）与泵浦-探测同步实现亚飞秒级时间分辨（如X射线分子电离的阿秒延时测量，该同步能力为此类测量的可行实验前提）；还可用光泵浦-探测光谱在时域分辨光激发后质子诱导集体动力学的产生与弛豫（与另一手段联用、其名称截断待核实），用超快THz/中红外瞬态带内光谱在时域分辨1s–2p层间激子跃迁中几meV量级贝里曲率劈裂（目前为提出的实验途径），还可用飞秒泵浦-探测光谱为读出通道测量范德华体系中相干激子极化激元布居弛豫的失谐依赖行为、区分光子型与激子型寿命差异——并借助免逐点重对准的宽范围延迟线逐点/连续扫描延迟轴以分辨跨越阿秒至纳秒多个量级的超快动力学，系统层面还可经脉冲选择在同一激光系统内独立调节重复频率与单脉冲能量、以实测（而非理论外推）SNR随重复频率定标优化测量信噪比。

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
| 硅表面瞬态HHG驱动波长（MIR-OPA输出） | 3.6 μm | paper:2025-2511.14678-giant-enhancement-of-attosecond-tunnel-ionization-competes-w |
| 硅表面瞬态HHG驱动脉宽（FWHM） | 约50 fs | paper:2025-2511.14678-giant-enhancement-of-attosecond-tunnel-ionization-competes-w |
| 泵浦激光放大器单脉冲能量（100 kHz Yb放大器） | 0.8 mJ | paper:2025-2511.14678-giant-enhancement-of-attosecond-tunnel-ionization-competes-w |
| 泵浦激光放大器重复频率 | 100 kHz | paper:2025-2511.14678-giant-enhancement-of-attosecond-tunnel-ionization-competes-w |
| 样品表面e⁻²光束半径 | 约30 μm | paper:2025-2511.14678-giant-enhancement-of-attosecond-tunnel-ionization-competes-w |

## 适用边界

时间分辨本领受泵浦/探测脉宽与时间抖动限制（阿秒/XUV波段还须亚飞秒级延迟轴标定与XUV啁啾管理方可获得fs级时延定量不确定度，XUV-XUV非线性构型须依托分束-延迟-合束束线提供同步且峰值强度足够的双臂XUV脉冲，X-FEL路线的亚飞秒级分辨须以LCLS XLEAP等大型设施的单发阿秒脉冲产生与泵浦-探测同步为实验前提，Fano线型分析读出要求存在具明确Fano参数的自电离态，DI产率读出须含时双电子层面完整描述——SAE与XUV突变近似在强探测脉冲情景下失效、现有结论出自一维模型原子TDSE理论预言待实验验证，双光子干涉读出的表观手性不对称依赖路径相对相位而非内禀固定量），各读出通道另有前提：序参量成像、非平衡拓扑读取与器件级调制测量要求样品/器件具与目标量耦合的可测瞬态信号且光激发动力学可重复；TR-MOKE不要求净磁矩但需自旋序与可测瞬态Kerr信号耦合；瞬态反射率读出需反射率变化与电子/晶格动力学耦合；瞬态HHG解读受传播效应与机制指认双重限制——相位失配、吸收与驱动强度空间变化会筛选发射轨迹并以貌似短微观T2的方式压制远场信号而局域电子-空穴相干仍完好、二者无法仅凭谐波产率区分，带间/带内电流分解依赖基组选择且仅总电流可观、单一主导微观机制指认只能基于模型解读，电离增强以退相干增加为代价（roll-off可作中程有序深亚波长探针但须区分结构无序与热/等离子体瞬态效应），谐波可测范围受探测器灵敏度与光路传输截止限制（如3.6 μm驱动下h3（1200 nm）因像增强器不敏感未测、h19及以上（λ≤190 nm）因约2 m空气传播与UV-Al反射镜截止不可见），驱动波长须折中选取（多为约1–5 μm近-中红外、数十飞秒至数个光学周期脉宽、μJ量级能量），双色芯极化操控要求泵浦可选择性激活目标内壳层且谐波读出与芯极化分量耦合，软X射线衍射读出限于K边能段、时间窗由HHG脉宽限定且其飞秒时间分辨依赖光学泵浦与同源被动产生的谐波探测之间极小的定时抖动，自探测叠层成像要求样品为~0.2 TW/cm²量级强场下可产生空间相干谐波的纳米图案化固体（2-in-1构型）且每延迟点须重复叠层扫描与重构、依赖信噪比与重构收敛；trSHG需反演对称性破缺及可测瞬态SHG响应（占据敏感χ(2)巨增强读出需强场泵浦与SHG探测严格同步、窗口限亚皮秒，Δχ(2)表面态读出限皮秒量级），RA-SHG单一几何角依赖只是完整张量在该几何下的投影、不唯一确定点群，消歧需多偏振通道（斜入射SS/SP/PS/PP）、变入射角、多晶面、光子能量依赖、相位敏感或畴分辨SHG等组合且正入射无法触及含z指标面外张量元、斜入射下仅旋转偏振一般不等价于旋转样品方位，逐延迟完整RA图样采集（自动化偏振旋转）以采集时间为代价换取全图样信息；相干带隙调制的参量（SH）读出限于微扰激发区、A激子共振附近SH强度对标准二次定标的偏离须以光致OS/BS位移致强度依赖蓝移解读并配合SBE模型，所提取退相干时间与跃迁偶极元依赖能带模型（Haldane型两能级假设）且联用超表面/光腔在更低激发强度获得增强调制目前为预期；单脉冲相干声子驱动受振幅饱和限制（WTe2滑移声子在吸收注量约1.6 mJ cm⁻²、对应ab initio电子温度3100 K处饱和、更高注量反降，线性DECP模型失效，泵浦重叠导致的抑制可持续约2 ps，突破需振动相干性长于电子激发的双脉冲同相'冷驱动'），MnTe奈尔矢量振荡高温位移到非平衡取向且频率随注量上升、解读频率移动须区分光致各向异性与热效应；THz-TDS读出要求低能THz探测与瞬态复电导率/介电函数演化明确耦合，THz泵浦-探测/发射谱读出限于皮秒量级且要求交换场可有效驱动目标体系自旋进动，预泵浦门控HHG读出窗口受doublon-holon布居弛豫时间限定；拓扑频率转换读出要求驱动修饰能带具明确陈数且仅限弱探测线性响应区间、读出的是驱动修饰能带拓扑而非一般瞬态动力学，对无此拓扑可言的体系不适用；TR-FMR泵浦为微波交变磁场而非光脉冲、需元素特异EUV探测光源；质子诱导集体动力学读出与超快THz/中红外瞬态带内光谱读出目前仅见简报、待回读原文核实；飞秒泵浦-探测激子极化激元读出则要求样品（如范德华体系）支持相干激子极化激元形成、探测瞬态信号与极化激元布居明确耦合，且光子型与激子型寿命差异的解读须沿失谐轴扫描分辨（该证据目前仅见简报）；脉冲选择调节重复频率优化SNR须与样品激发态寿命及热累积权衡（实测定标为特定体系所得、不可直接外推）——对不可逆/单次过程及无瞬态响应体系不适用。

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
- 2026-10-30｜r100｜回原文｜[paper:2025-2511.14678-giant-enhancement-of-attosecond-tunnel-ionization-competes-w] 泵浦-探测（时间分辨）HHG：在相变演化中实时追踪谐波谱与电离产额，区分结构无序效应与热/等离子体瞬态效应。
- 2026-10-30｜r101｜仅简报｜[paper:2025-2510.03052-ultrafast-dynamics-of-coherent-exciton-polaritons-in-van-der] 飞秒泵浦-探测光谱：测得极化激元布居弛豫的失谐依赖行为，区分光子型与激子型寿命差异。
- 2026-10-30｜r102｜回原文｜[paper:2026-2504.06130-ultrafast-coherent-bandgap-modulation-probed-by-pa] 泵浦-探测型超快光谱：用于在飞秒时间尺度上分辨带隙调制的瞬态演化及其在参量信号中的映射。
- 2026-10-30｜r102｜仅简报｜[paper:2025-2504.03999-automated-polarization-rotation-for-multi-axis-rotational-an] 时间分辨 RA-SHG（泵浦-探测）：逐延迟采集完整 RA 图样，跟踪光致对称性/张量元动力学，在 GaAs 上完成演示。
- 2026-10-30｜r102｜仅简报｜[paper:2025-2501.05121-improving-signal-to-noise-ratios-in-pump-probe-spectroscopy] 重复频率可调泵浦-探测系统（脉冲选择）：在同一激光系统内独立改变 f_rep 与单脉冲能量，实测 SNR 随重复频率的定标而非仅理论外推。
- 2026-10-31｜r107｜仅简报｜[paper:2024-2407.05964-ultrafast-energy-dispersive-soft-x-ray-diffraction-in-the-wa] 飞秒泵浦-探测软X射线衍射：光学泵浦+软X射线衍射探测，且因谐波被动产生抖动极小，实现飞秒时间分辨。
- 2026-10-31｜r107｜仅简报｜[paper:2024-2402.12764-attosecond-delays-in-x-ray-molecular-ionization] X-FEL 单发阿秒脉冲产生与泵浦-探测同步：利用 LCLS 的 attosecond 脉冲生成（XLEAP）实现亚飞秒级时间分辨，是该类测量可行的实验前提。

<!-- /methods-settle:v1 -->

<!-- linsai-wikilinks -->
## 关联概念

- [[1005.1253]]
- [[2010-1005_1253-electronic-correlations-in-double-ionization-of-atoms-in-pum]]
- [[2022-s41598-022-12348-5-attosecond-stable-dispersion-free-delay-line-for-easy-ultraf]]
- [[2024-2402.00783-element-specific-and-high-bandwidth-ferromagnetic-resonance]]
- [[2024-PMC10881040-compact-realization-of-all-attosecond-pump-probe-spectroscop]]
- [[2024-s41567-024-02640-8-ultrafast-high-harmonic-spectroscopy-of-solids]]
- [[2025-2501.05121-improving-signal-to-noise-ratios-in-pump-probe-spectroscopy]]
- [[2025-2504.03999-automated-polarization-rotation-for-multi-axis-rotational-an]]
- [[2025-s41467-025-62162-6-attosecond-spectroscopy-of-molecular-charge-transfer-uncover]]
- [[2026-2607_18421-coherent-magnons-driven-by-photomodulated-anisotropy-in-alte]]
- [[2026-2609.20085-transient-high-harmonic-generation-from-solids-fro]]
- [[2402.12764]]
- [[2405.17673]]
- [[2408.04136]]
- [[2412.02991]]
- [[2501.05121]]
- [[2504.03999]]
- [[2504.06130]]
- [[2509.11722]]
- [[2511.14678]]
- [[2601.09608]]
- [[2607.18421]]
- [[2609.17500]]
- [[2609.20085]]
- [[2610.12136]]
- [[Berry]]
- [[Berry曲率]]
- [[Dynamical many-body control of high harmonic generation in a Mott insulator]]
- [[ELI ALPS SYLOS Compact 高强度阿秒光源：紧凑几何下的毫焦级 XUV 阿秒脉冲串]]
- [[Han]]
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

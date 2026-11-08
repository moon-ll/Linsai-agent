---
title: "pump-probe"
type: "methods"
created: "2026-09-12T06:40:22Z"
updated: "2026-11-08T05:06:52Z"
tags: ["方法学", "type/method"]
related: ["1005.1253", "2010-1005_1253-electronic-correlations-in-double-ionization-of-atoms-in-pum", "2022-s41598-022-12348-5-attosecond-stable-dispersion-free-delay-line-for-easy-ultraf", "2024-2402.00783-element-specific-and-high-bandwidth-ferromagnetic-resonance", "2024-PMC10881040-compact-realization-of-all-attosecond-pump-probe-spectroscop", "2024-s41567-024-02640-8-ultrafast-high-harmonic-spectroscopy-of-solids", "2025-2501.05121-improving-signal-to-noise-ratios-in-pump-probe-spectroscopy", "2025-2504.03999-automated-polarization-rotation-for-multi-axis-rotational-an", "2025-s41467-025-62162-6-attosecond-spectroscopy-of-molecular-charge-transfer-uncover", "2026-2607_18421-coherent-magnons-driven-by-photomodulated-anisotropy-in-alte", "2026-2609.20085-transient-high-harmonic-generation-from-solids-fro", "2026-2609_20085-transient-high-harmonic-generation-from-solids-from-spectros", "2402.12764", "2405.17673", "2408.04136", "2412.02991", "2501.05121", "2504.03999", "2504.06130", "2509.11722", "2511.14678", "2601.09608", "2605.06233", "2607.18421", "2609.17500", "2609.20085", "2610.12136", "Berry", "Berry曲率", "Dynamical many-body control of high harmonic generation in a Mott insulator", "ELI ALPS SYLOS Compact 高强度阿秒光源：紧凑几何下的毫焦级 XUV 阿秒脉冲串", "Han", "Mott转变", "R-WSe₂/MoSe₂ 异质双层中 1s–2p 层间激子超快跃迁的贝里曲率贡献", "TDSE", "交变磁体", "光致相变", "固体超快高次谐波光谱学", "拓扑表面态", "相干声子", "相干控制", "自由电子激光", "超快自旋动力学", "阿秒脉冲串", "非线性光学", "高次谐波光谱学"]
source_raw: ""
growth_stage: "mature"
confidence: 0.9
updated_at: "2026-11-08T03:42:01Z"
settled_count: 37
aliases: ["pump-probe", "pump probe", "pumped-probe", "transient reflectivity", "time-resolved reflectivity", "泵浦探测", "抽运探测", "泵浦-探测"]
---

<!-- methods-settle:v1 -->

## 原理

泵浦脉冲（或驱动场）将样品激发到非平衡态，经可控延迟后由探测脉冲读取瞬态信号——飞秒波段读取瞬态光谱/显微衬度以追踪光激发后手性畴布居随延迟时间的演化，或以平衡探测的瞬态偏振旋转对序参量成像（如共线泵浦-探测构型下同时时空分辨MnTe奈尔矢量取向与相干磁振子振荡，并可通过光致各向异性调制使高温下磁振子频率随泵浦注量升高），也可采用时间分辨磁光Kerr谱（TR-MOKE）于亚皮秒-纳秒尺度读取奈尔序的瞬态退磁与恢复动力学（净磁矩为零并非Kerr读出的限制），并可同场同步测量瞬态反射率与Kerr类信号双通道读出（如Mn3NiN/Mn3GaN薄膜），以分离磁性贡献与声学/热（光学）贡献、获得ps–ns尺度的磁性与声学/热动力学时间序列；可在驱动开启后的飞秒-皮秒窗口内直接读取非平衡拓扑性质（如Floquet陈绝缘体中的Berry曲率）并可推广至器件级超快调制测量，以瞬态聚焦效率为读出通道提取非线性超透镜的ps量级、约30%调制深度的超快调制，或以飞秒时间分辨反射率跟踪激发后电子布居与晶格（相干声子）动力学、标定电子不稳定性的时间窗口，且飞秒瞬态反射/透射光谱能在载流子热化完成前即捕捉相干声子振荡的起始时刻与幅度（显示声子由预热线载流子布居驱动）；还可用泵浦-探测瞬态高次谐波（transient HHG）以时间分辨谐波强度与谱形追踪光致相变、载流子与声子及自旋/磁序动力学的亚周期响应（激发能在材料内弥散使退相干率随延迟改变、瞬态谐波强度构成特征寿命探针，并可在相变演化中实时追踪谐波谱与电离产额、区分结构无序与热/等离子体瞬态效应；巨增强的阿秒隧穿电离与随之增强的退相干相互竞争、退相干印刻于HHG谱roll-off，使固体表面HHG谱学能在深亚波长尺度探测介质中程有序，并可延伸至声子零点运动等动态无序及液相阿秒量子动力学），并可以预泵浦-探测延迟扫描以瞬态多体激发门控探测场HHG、读出doublon-holon布居弛豫时间尺度，在双色泵浦-探测操控下以泵浦激活内壳层电子、强场探测读出高次谐波实现芯极化分量的时间分辨开关，将HHG拓展为能量色散软X射线衍射读出（光学泵浦+软X射线衍射探测，谐波由驱动被动产生故泵浦-探测定时抖动极小，以HHG脉宽限定时间窗在K边能段做飞秒时间分辨衍射），及半导体HHG'自探测'叠层成像（纳米图案化晶体兼充成像物体与谐波介质，泵浦-探测延迟扫描把单次相位重构推广为瞬态相位随时间演化的轨迹测量）；亦可用时间分辨二次谐波（trSHG）同时实时读取铁电极化（反演对称性破缺）与相干滑移声子振荡、实现序参量级探测，通过同步强场泵浦与SHG探测在亚皮秒窗口追踪χ^(2)随占据分布的瞬态演化（χ(2)读出不限于反演破缺序参量），以Δχ(2)为观测量跟踪拓扑表面态载流子注入与弛豫的皮秒表面动力学，并可扩展为双泵浦-探测构型以同相顺序激发（'冷驱动'）突破单脉冲相干声子振幅饱和、在等总光能下显著提升滑移声子振幅，以及时间分辨RA-SHG以SHG角依赖约束非线性极化率张量分量、区分候选点群、在超快时间尺度追踪对称性与序参量演化（与SHG显微互补，并可经自动化偏振旋转逐延迟采集完整RA图样、跟踪光致对称性与张量元动力学，已在GaAs演示）；还可将泵浦-探测型参量信号读出推广到飞秒尺度分辨相干带隙调制的瞬态演化及其在SH信号中的映射——A激子共振附近光致OS/BS位移引起的强度依赖能级蓝移使SH强度偏离标准二次定标，经半导体布洛赫方程（SBE）模型解读并可提取退相干时间与跃迁偶极元等基本材料参数，微扰区光学带隙工程调制有望与超表面/光腔联用在更低激发强度获得可观非线性调制；还可用THz-TDS泵浦-探测直接测量瞬态复电导率/介电函数演化、定量读出超导凝聚、声子软化与序参量动力学，用THz泵浦-探测/太赫兹发射谱以THz频段交换场驱动超快自旋进动实现皮秒级序参量读出（面向交变磁自旋电子学体系），用微波激励TR-FMR泵浦-探测以CPW交变磁场驱动磁化进动、EUV脉冲时间采样实现元素特异高带宽磁谱读出（单套装置一次覆盖0–62 GHz），亦可以事件触发与激光/微波脉冲序列严格同步的泵浦-探测式延迟扫描由量子磁力计对瞬态磁场波形做时间切片测量，用拓扑频率转换（Nathan–Rudner量子化泵浦-探测混合）以弱探测场线性响应的频率转换电流直接读取驱动修饰能带陈数（幅值以Ce²/h量子化、不依赖弛豫时间与驱动强度）；阿秒波段既可用双色XUV间可变延迟扫描电子/离子产额读取阿秒动力学，也可以时间分辨电子圆二色（TR-ECD）泵浦-探测、以延迟圆偏阿秒脉冲的左右旋差分吸收读取手性波包的亚周期振荡、提供手性动力学的时间域读出，可经分束-延迟-合束构成XUV-XUV非线性泵浦-探测构型，可用XUV+IR结合Fano自电离线型分析区分共振与非共振成分，以双电离产率对延迟的依赖读出原子内电子-电子关联（shake-up与再散射）动力学并经延迟与强度控制DI产率，及以双光子干涉/相干控制放大非偶极响应乃至反转表观手性不对称，X射线端还可依托X-FEL单发阿秒脉冲产生（如LCLS的XLEAP方案）与泵浦-探测同步实现亚飞秒级时间分辨（如X射线分子电离的阿秒延时测量，该同步能力为此类测量的可行实验前提），亦可由XFEL飞秒硬X射线脉冲同时充当泵浦源与衍射探测源、实现芯能级选择性激发与时间分辨测量；还可用光泵浦-探测光谱在时域分辨光激发后质子诱导集体动力学的产生与弛豫（与另一手段联用、其名称截断待核实），用超快THz/中红外瞬态带内光谱在时域分辨1s–2p层间激子跃迁中几meV量级贝里曲率劈裂（目前为提出的实验途径），还可用飞秒泵浦-探测光谱为读出通道测量范德华体系中相干激子极化激元布居弛豫的失谐依赖行为、区分光子型与激子型寿命差异，以及以超快泵浦-探测瞬态光谱在时间-能量双域分解缺陷束缚激子与自由激子布居、直接给出两通道的超快俘获、衰变与相干相互作用时序——并借助免逐点重对准的宽范围延迟线逐点/连续扫描延迟轴以分辨跨越阿秒至纳秒多个量级的超快动力学，系统层面还可经脉冲选择在同一激光系统内独立调节重复频率与单脉冲能量、以实测（而非理论外推）SNR随重复频率定标优化测量信噪比。

## 参数表

| 参数 | 数值 | 出处 |
| --- | --- | --- |
| 磁性与声学/热动力学时间序列窗口（Mn3NiN/Mn3GaN薄膜，瞬态反射率+Kerr类信号双通道读出） | ps–ns | 2026-2605.06233 |

## 适用边界

以瞬态可被逐发重复制备（可逆过程、shot-to-shot 稳定）为前提，不可逆相变或累积损伤型动力学须改用单发探测架构；时间分辨下限受限于脉宽与泵浦-探测定时抖动，探测脉冲须弱到不扰动被测瞬态，读出通道须与目标序参量存在已标定的映射关系，且当磁性、声学、热（光学）贡献在同一读出信号中混杂时，须以多通道联合测量（如瞬态反射率与Kerr类信号并测）或建模分离方可提取纯磁性动力学。

## 代表作

- 2025-2503.16986
- 2026-2610.18279
- 2026-2608.23080
- 2026-2605.06233

## 证据日志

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
- 2026-11-06｜r115｜仅简报｜[paper:2026-2603.18230-direct-observation-of-ultrafast-defect-bound-and-free-excito] 超快泵浦-探测瞬态光谱：在时间-能量双域分解缺陷束缚激子与自由激子布居，直接给出两通道的超快俘获、衰变与相干相互作用时序。
- 2026-11-07｜r118｜仅简报｜[paper:2024-2411.05542-quantum-magnetometry-of-transient-signals-with-a-time-resolu] 触发同步的泵浦-探测式延迟扫描：事件触发与激光/微波脉冲序列严格同步并扫描延迟，实现磁场波形的时间切片测量。
- 2026-11-07｜r119｜仅简报｜[paper:2026-2610.18279-coherent-phonon-generation-from-prethermal-carrier-populatio] 飞秒泵浦-探测瞬态反射/透射光谱：以高时间分辨捕捉相干声子振荡的起始时刻与幅度，显示声子在载流子热化完成前即被驱动。（fallback：LLM 融合失败，附录式追加）
- 2026-11-07｜r119｜仅简报｜[paper:2026-2608.23080-x-ray-driven-displacive-excitation-of-coherent-phonons] X射线自由电子激光（XFEL）泵浦-探测：提供飞秒硬X射线脉冲同时充当泵浦源与衍射探测源，实现芯能级选择性激发与时间分辨测量。（fallback：LLM 融合失败，附录式追加）
- 2026-11-07｜r122｜仅简报｜[paper:2025-2503.16986-light-induced-persistent-electronic-chirality-in-achiral-mol] 阿秒时间分辨电子圆二色（TR-ECD）泵浦-探测：以延迟圆偏阿秒脉冲的左右旋差分吸收读取手性波包的亚周期振荡，提供了手性动力学的时间域读出方案。
- 2026-11-08｜r124｜仅简报｜[paper:2026-2605.06233-disentangling-magnetic-and-optical-contributions-in-ultrafas] 时间分辨泵浦-探测光谱：测量 Mn3NiN/Mn3GaN 薄膜瞬态反射率与克尔类信号，获得 ps–ns 尺度的磁性与声学/热动力学时间序列。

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
- [[2026-2609_20085-transient-high-harmonic-generation-from-solids-from-spectros]]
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
- [[2605.06233]]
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
- [[自由电子激光]]
- [[超快自旋动力学]]
- [[阿秒脉冲串]]
- [[非线性光学]]
- [[高次谐波光谱学]]
<!-- /linsai-wikilinks -->

---
title: "pump-probe"
type: "methods"
created: "2026-09-12T06:40:22Z"
updated: "2026-11-09T05:32:46Z"
tags: ["方法学", "type/method"]
related: ["1005.1253", "2010-1005_1253-electronic-correlations-in-double-ionization-of-atoms-in-pum", "2022-s41598-022-12348-5-attosecond-stable-dispersion-free-delay-line-for-easy-ultraf", "2024-2402.00783-element-specific-and-high-bandwidth-ferromagnetic-resonance", "2024-PMC10881040-compact-realization-of-all-attosecond-pump-probe-spectroscop", "2024-s41567-024-02640-8-ultrafast-high-harmonic-spectroscopy-of-solids", "2025-2501.05121-improving-signal-to-noise-ratios-in-pump-probe-spectroscopy", "2025-2504.03999-automated-polarization-rotation-for-multi-axis-rotational-an", "2025-s41467-025-62162-6-attosecond-spectroscopy-of-molecular-charge-transfer-uncover", "2026-2607_18421-coherent-magnons-driven-by-photomodulated-anisotropy-in-alte", "2026-2609.20085-transient-high-harmonic-generation-from-solids-fro", "2026-2609_20085-transient-high-harmonic-generation-from-solids-from-spectros", "2402.12764", "2405.17673", "2408.04136", "2412.02991", "2501.05121", "2504.03999", "2504.06130", "2507.12430", "2509.11722", "2511.14678", "2512.16014", "2601.09608", "2605.06233", "2607.18421", "2609.17500", "2609.20085", "2610.12136", "Berry", "Berry曲率", "Dynamical many-body control of high harmonic generation in a Mott insulator", "ELI ALPS SYLOS Compact 高强度阿秒光源：紧凑几何下的毫焦级 XUV 阿秒脉冲串", "Han", "Mott转变", "R-WSe₂/MoSe₂ 异质双层中 1s–2p 层间激子超快跃迁的贝里曲率贡献", "TDSE", "arpes", "交变磁体", "光致相变", "固体超快高次谐波光谱学", "拓扑表面态", "时间分辨磁光克尔", "时间分辨磁光克尔效应（TR-MOKE）", "相干声子", "相干控制", "自由电子激光", "超快自旋动力学", "阿秒脉冲串", "非线性光学", "高次谐波光谱学"]
source_raw: ""
growth_stage: "mature"
confidence: 0.9
updated_at: "2026-11-08T14:02:14Z"
settled_count: 40
aliases: ["pump-probe", "pump probe", "pumped-probe", "transient reflectivity", "time-resolved reflectivity", "泵浦探测", "抽运探测", "泵浦-探测"]
---

<!-- methods-settle:v1 -->

## 原理

泵浦脉冲（或驱动场）将样品激发到非平衡态，经可控延迟后由探测脉冲读取瞬态信号——飞秒波段读取瞬态光谱/显微衬度以追踪光激发后手性畴布居随延迟时间的演化，或以平衡探测的瞬态偏振旋转对序参量成像（如共线泵浦-探测构型下同时时空分辨MnTe奈尔矢量取向与相干磁振子振荡，并可通过光致各向异性调制使高温下磁振子频率随泵浦注量升高），也可采用时间分辨磁光Kerr谱（TR-MOKE）于亚皮秒-纳秒尺度读取奈尔序的瞬态退磁与恢复动力学（净磁矩为零并非Kerr读出的限制），并可同场同步测量瞬态反射率与Kerr类信号双通道读出（如Mn3NiN/Mn3GaN薄膜）以分离磁性贡献与声学/热（光学）贡献、获得ps–ns尺度的磁性与声学/热动力学时间序列；TR-MOKE读出进一步获得由微观多带模型直接正演瞬态克尔转角的一般理论框架支撑定量解读，可在非磁性金属中飞秒时间分辨读出瞬态自旋极化与角动量动力学（观测反常自旋动力学的核心手段）、对Co/Pt多层膜磁化序参量做亚皮秒分辨的去磁动力学读出、在时域直接分辨磁化进动并同时提取有效各向异性场Hk,eff与Gilbert阻尼α，宽窗口TR-MOKE还可在fs–ns单一实验中同时捕获超快去磁瞬态与GHz阻尼进动、实现双时间尺度动力学的连续观测，亦可经时间分辨法拉第旋转以磁光法拉第角在飞秒级直接读取NiCo2O4净磁化的非平衡演化；可在驱动开启后的飞秒-皮秒窗口内直接读取非平衡拓扑性质（如Floquet陈绝缘体中的Berry曲率）并可推广至器件级超快调制测量（以瞬态聚焦效率为读出通道提取非线性超透镜ps量级、约30%调制深度的超快调制），或以飞秒时间分辨反射率跟踪激发后电子布居与晶格（相干声子）动力学、标定电子不稳定性的时间窗口，且飞秒瞬态反射/透射光谱能在载流子热化完成前即捕捉相干声子振荡的起始时刻与幅度（声子由预热线载流子布居驱动）；还可用泵浦-探测瞬态高次谐波（transient HHG）以时间分辨谐波强度与谱形追踪光致相变、载流子与声子及自旋/磁序动力学的亚周期响应（激发能在材料内弥散使退相干率随延迟改变、瞬态谐波强度构成特征寿命探针，并可在相变演化中实时追踪谐波谱与电离产额、区分结构无序与热/等离子体瞬态效应；巨增强的阿秒隧穿电离与随之增强的退相干相互竞争、退相干印刻于HHG谱roll-off，使固体表面HHG谱学能在深亚波长尺度探测介质中程有序，并可延伸至声子零点运动等动态无序及液相阿秒量子动力学），并可以预泵浦-探测延迟扫描以瞬态多体激发门控探测场HHG、读出doublon-holon布居弛豫时间尺度，在双色泵浦-探测操控下以泵浦激活内壳层电子、强场探测读出高次谐波实现芯极化分量的时间分辨开关，将HHG拓展为能量色散软X射线衍射读出（光学泵浦+软X射线衍射探测，谐波由驱动被动产生故泵浦-探测定时抖动极小，以HHG脉宽限定时间窗在K边能段做飞秒时间分辨衍射），及半导体HHG'自探测'叠层成像（纳米图案化晶体兼充成像物体与谐波介质，延迟扫描把单次相位重构推广为瞬态相位随时间演化的轨迹测量），还可用HHG极紫外泵浦-探测ARPES型时间分辨EUV动量显微术以单次成像覆盖整个布里渊区、同步追踪背折叠带与CDW能隙的动量分辨超快演化；亦可用时间分辨二次谐波（trSHG）同时实时读取铁电极化（反演对称性破缺）与相干滑移声子振荡、实现序参量级探测，通过同步强场泵浦与SHG探测在亚皮秒窗口追踪χ^(2)随占据分布的瞬态演化（χ(2)读出不限于反演破缺序参量），以Δχ(2)为观测量跟踪拓扑表面态载流子注入与弛豫的皮秒表面动力学，并可扩展双泵浦-探测构型以同相顺序激发（'冷驱动'）突破单脉冲相干声子振幅饱和、在等总光能下显著提升滑移声子振幅，以及时间分辨RA-SHG以SHG角依赖约束非线性极化率张量分量、区分候选点群、在超快时间尺度追踪对称性与序参量演化（可经自动化偏振旋转逐延迟采集完整RA图样，已在GaAs演示），更一般地可用时间分辨旋转各向异性光谱（TR-RA泵浦-探测）把瞬态光学响应按方位角对称性分解、实现对称性通道分辨的非平衡动力学测量；还可将泵浦-探测型参量信号读出推广到飞秒尺度分辨相干带隙调制的瞬态演化及其在SH信号中的映射——A激子共振附近光致OS/BS位移引起的强度依赖能级蓝移使SH强度偏离标准二次定标，经半导体布洛赫方程（SBE）模型解读可提取退相干时间与跃迁偶极元等基本材料参数，微扰区光学带隙工程调制有望与超表面/光腔联用在更低激发强度获得可观非线性调制；还可用THz-TDS泵浦-探测直接测量瞬态复电导率/介电函数演化、定量读出超导凝聚、声子软化与序参量动力学，用THz泵浦-探测/太赫兹发射谱以THz频段交换场驱动超快自旋进动实现皮秒级序参量读出（面向交变磁自旋电子学体系），用微波激励TR-FMR泵浦-探测以CPW交变磁场驱动磁化进动、EUV脉冲时间采样实现元素特异高带宽磁谱读出（单套装置一次覆盖0–62 GHz），亦可由事件触发与激光/微波脉冲序列严格同步的泵浦-探测式延迟扫描以量子磁力计对瞬态磁场波形做时间切片测量，用拓扑频率转换（Nathan–Rudner量子化泵浦-探测混合）以弱探测场线性响应的频率转换电流直接读取驱动修饰能带陈数（幅值以Ce²/h量子化、不依赖弛豫时间与驱动强度）；阿秒波段既可用双色XUV间可变延迟扫描电子/离子产额读取阿秒动力学，也可以时间分辨电子圆二色（TR-ECD）泵浦-探测、以延迟圆偏阿秒脉冲的左右旋差分吸收读取手性波包的亚周期振荡，可经分束-延迟-合束构成XUV-XUV非线性泵浦-探测构型，可用XUV+IR结合Fano自电离线型分析区分共振与非共振成分，以双电离产率对延迟的依赖读出原子内电子-电子关联（shake-up与再散射）动力学并经延迟与强度控制DI产率，及以双光子干涉/相干控制放大非偶极响应乃至反转表观手性不对称，X射线端可依托X-FEL单发阿秒脉冲产生（LCLS XLEAP方案）与泵浦-探测同步实现亚飞秒级时间分辨（如X射线分子电离的阿秒延时测量），亦可由XFEL飞秒硬X射线脉冲同时充当泵浦源与衍射探测源、实现芯能级选择性激发与时间分辨测量；还可用光泵浦-探测光谱在时域分辨光激发后质子诱导集体动力学的产生与弛豫，用超快THz/中红外瞬态带内光谱在时域分辨1s–2p层间激子跃迁中几meV量级贝里曲率劈裂（目前为提出的实验途径），还可用飞秒泵浦-探测光谱测量范德华体系中相干激子极化激元布居弛豫的失谐依赖行为、区分光子型与激子型寿命差异，以超快泵浦-探测瞬态光谱在时间-能量双域分解缺陷束缚激子与自由激子布居、直接给出两通道的超快俘获、衰变与相干相互作用时序，并借助免逐点重对准的宽范围延迟线逐点/连续扫描延迟轴以分辨跨越阿秒至纳秒多个量级的超快动力学，系统层面可经脉冲选择在同一激光系统内独立调节重复频率与单脉冲能量、以实测（而非理论外推）SNR随重复频率定标优化信噪比；泵浦端还可采用共振选择激发——将泵浦波长对准C60激子跃迁，实现界面近邻功能的选择性光调控并与纯热激发通道区分；飞秒泵浦-探测还可在激光驱动磁化中以亚皮秒时间分辨区分瞬态光学响应与延迟声学回波（应变贡献）的不同时序，以时域磁光克尔类磁化动力学测量分辨退磁时间常数随温度、通量、磁场的'三者同向加速'反常标度关系，以飞秒泵浦-探测MOKE/法拉第瞬态测量分辨RE-Co与RE-Fe体系中单步（亚皮秒）与两步退磁的时间常数差异、建立自旋-轨道耦合强度与退磁路径的对应关系，以时间分辨MOKE/MCD在亚皮秒尺度追踪稀土磁体各亚晶格磁化的退磁与恢复、提取共振激发下被加速的退磁时间常数，可在自旋累积的瞬态寿命窗口内采样读取自旋流注入与弛豫的时间动力学，还可以时间分辨磁光泵浦-探测在亚皮秒尺度读取线偏振泵浦诱导的非共线反铁磁序变化；并可用多模态泵浦-探测联合分析对衍射强度/峰位/峰宽与能隙的多通道演变做联合拟合、解耦读出序参量幅度、相位涨落、关联长度与周期性。

## 参数表

| 参数 | 数值 | 出处 |
| --- | --- | --- |
| 磁性与声学/热动力学时间序列窗口（Mn3NiN/Mn3GaN薄膜，瞬态反射率+Kerr类信号双通道读出） | ps–ns | 2026-2605.06233 |
| Co/Pt多层膜磁化序参量TR-MOKE读出时间分辨 | 亚皮秒 | 2024-2412.04892 |
| 宽窗口TR-MOKE单一实验连续观测窗口（同时捕获超快去磁瞬态与GHz阻尼进动） | fs–ns | 2025-2505.08490 |
| 非磁性金属瞬态自旋极化/角动量动力学的磁光（TR-MOKE）读出时间分辨 | 飞秒 | 2025-2505.06225 |
| NiCo2O4净磁化非平衡演化的泵浦-探测法拉第角读出时间尺度 | 飞秒级 | 2026-2604.17916 |
| 激光驱动磁化中瞬态光学响应与延迟声学回波的时序区分时间分辨 | 亚皮秒 | 2025-2505.21211 |
| RE-Co/RE-Fe体系单步退磁时间尺度（与两步退磁路径对照） | 亚皮秒 | 2026-2606.11591 |
| 稀土磁体各亚晶格磁化退磁/恢复的时间分辨MOKE/MCD追踪时间分辨 | 亚皮秒 | 2026-2607.09413 |
| 线偏振泵浦诱导非共线反铁磁序变化的时间分辨磁光读出时间分辨 | 亚皮秒 | 2026-2601.07753 |
| 时间分辨EUV动量显微（HHG极紫外泵浦-探测ARPES）单次成像动量覆盖 | 整个布里渊区 | 2025-2507.12430 |

## 适用边界

以瞬态可被逐发重复制备（可逆过程、shot-to-shot稳定）为前提，不可逆相变或累积损伤型动力学须改用单发探测架构；时间分辨下限受限于脉宽与泵浦-探测定时抖动，探测脉冲须弱到不扰动被测瞬态，且读出通道须与目标序参量存在已标定的映射关系——瞬态克尔/法拉第角与磁化（或自旋极化）的映射一般需经微观多带模型正演或标定、不可默认线性正比，磁性、声学、热（光学）贡献混杂时须以多通道联合测量或建模分离方可提取纯磁性动力学，瞬态光学响应与延迟声学回波（应变贡献）时序不同、须以足够时间分辨与建模辨识方可正确归因磁化动力学，退磁时间常数随温度、通量、磁场的标度及单步/两步退磁路径均为体系特异（受自旋-轨道耦合强度约束）、不可跨体系单一外推，自旋累积类瞬态信号仅在其寿命窗口内可采样，热/非共振激发通道须与目标共振选择激发（如激子选择泵浦）区分；fs–ns双时间尺度连续观测依赖跨量级宽范围延迟扫描，测量成本随所需时间窗与光谱/偏振通道数上升；对称性通道分辨（TR-RA）依赖对方位角的完整采样与对称性分解假设、动量分辨EUV动量显微需HHG极紫外光源支撑，多模态联合拟合解耦序参量幅度/相位涨落/关联长度/周期性要求衍射与能隙等各通道共享一致时间基准且联合模型可辨识。

## 代表作

- 2025-2503.16986
- 2026-2610.18279
- 2026-2608.23080
- 2026-2605.06233
- 2025-2512.16014
- 2025-2505.06225
- 2024-2412.04892
- 2025-2505.08490

## 证据日志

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
- 2026-11-08｜r125｜仅简报｜[paper:2025-2512.16014-magneto-optical-kerr-effect-in-pump-probe-setups] 时间分辨泵浦-探测MOKE：为该实验构型提供了从微观多带模型直接正演瞬态克尔转角的一般理论框架。
- 2026-11-08｜r125｜仅简报｜[paper:2025-2505.06225-anomalous-spin-dynamics-after-dual-optical-excitation] 时间分辨磁光（TR-MOKE/磁光探测）飞秒泵浦-探测：在非磁性金属中实现对瞬态自旋极化与角动量动力学的飞秒时间分辨读出，是观测反常自旋动力学的核心手段。
- 2026-11-08｜r125｜仅简报｜[paper:2024-2412.04892-near-and-mid-infrared-excitation-of-ultrafast-demagnetizatio] 时间分辨磁光克尔效应（TR-MOKE）泵浦-探测：对Co/Pt多层膜的磁化序参量实现亚皮秒时间分辨读出，是去磁动力学的核心探测手段。
- 2026-11-08｜r125｜仅简报｜[paper:2025-2505.08490-dynamic-interfacial-effects-in-ultrathin-ferromagnetic-bilay] 宽窗口时间分辨磁光克尔（TR-MOKE）泵浦-探测：在fs–ns单一实验中同时捕获超快去磁瞬态与GHz阻尼进动，实现双时间尺度动力学的连续观测。
- 2026-11-08｜r125｜仅简报｜[paper:2026-2604.17916-type-ii-like-ultrafast-demagnetization-behavior-in-nico2o4-t] 时间分辨法拉第旋转（pump-probe Faraday）：以磁光法拉第角飞秒级直接读取NiCo2O4净磁化的非平衡演化。
- 2026-11-08｜r125｜仅简报｜[paper:2025-2504.00551-light-driven-modulation-of-proximity-enhanced-functionalitie] 共振泵浦-探测（分子激子选择激发）：泵浦波长对准C60激子跃迁，实现对界面近邻功能的选择性光调控，与纯热激发通道区分。
- 2026-11-08｜r125｜仅简报｜[paper:2025-2506.16595-optimizing-time-resolved-magneto-optical-kerr-effect-for-hig] 时间分辨磁光克尔效应（TR-MOKE 泵浦-探测）：核心测量手段，直接在时域分辨磁化进动，同时给出 Hk,eff 与 α。
- 2026-11-08｜r126｜仅简报｜[paper:2025-2505.21211-large-strain-contribution-to-the-laser-driven-magnetization] 飞秒泵浦-探测技术：提供亚皮秒时间分辨，区分瞬态光学响应与延迟声学回波的不同时序。
- 2026-11-08｜r126｜仅简报｜[paper:2026-2607.02224-ultrafast-demagnetization-governed-by-spin-fluctuations-in-c] 飞秒泵浦-探测磁化动力学测量（时域磁光克尔类技术）：分辨退磁时间常数随温度、通量、磁场的变化，直接给出'三者同向加速'的反常标度关系。
- 2026-11-08｜r126｜仅简报｜[paper:2026-2606.11591-unveiling-orbital-mediated-ultrafast-demagnetization-in-rare] 飞秒泵浦-探测磁光（MOKE/法拉第）瞬态测量：分辨 RE-Co 与 RE-Fe 体系中单步亚皮秒与两步退磁的时间常数差异，建立 SOC 强度—退磁路径的对应关系。
- 2026-11-08｜r126｜仅简报｜[paper:2026-2607.09413-unlocking-ultrafast-spin-dynamics-in-a-rare-earth-magnet] 飞秒泵浦-探测磁光光谱（时间分辨 MOKE/MCD）：以亚皮秒时间分辨追踪各亚晶格磁化的退磁与恢复过程，提取共振激发下被加速的退磁时间常数。
- 2026-11-08｜r126｜仅简报｜[paper:2025-2511.13468-spin-accumulation-based-deep-moke-microscopy] 泵浦-探测超快时间分辨测量：在自旋累积的瞬态寿命窗口内采样，可获得自旋流注入与弛豫的时间动力学。
- 2026-11-08｜r126｜仅简报｜[paper:2026-2601.07753-ultrafast-control-of-spin-order-by-linearly-polarized-light] 时间分辨磁光泵浦-探测：以亚皮秒时间分辨读取线偏振泵浦诱导的非共线反铁磁序变化
- 2026-11-08｜r127｜仅简报｜[paper:2025-2507.12430-electron-phonon-dominated-charge-density-wave-fluctuations-i] 时间分辨EUV动量显微术（HHG极紫外泵浦-探测ARPES）：单次成像覆盖整个布里渊区，同步追踪背折叠带与CDW能隙的动量分辨超快演化。
- 2026-11-08｜r127｜仅简报｜[paper:2025-2505.04855-a-versatile-setup-for-symmetry-resolved-ultrafast-dynamics-o] 时间分辨旋转各向异性光谱（TR-RA / rotational anisotropy pump-probe）：本文核心方法，把瞬态光学响应按方位角对称性分解，实现对称性通道分辨的非平衡动力学测量。
- 2026-11-08｜r127｜仅简报｜[paper:2025-2509.16493-dynamics-of-a-jointly-commensurate-moiré-charge-density-wave] 多模态泵浦-探测联合分析：通过衍射强度/峰位/峰宽与能隙多通道演变的联合拟合，实现序参量幅度、相位涨落、关联长度与周期性的解耦读出。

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
- [[2507.12430]]
- [[2509.11722]]
- [[2511.14678]]
- [[2512.16014]]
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
- [[arpes]]
- [[交变磁体]]
- [[光致相变]]
- [[固体超快高次谐波光谱学]]
- [[拓扑表面态]]
- [[时间分辨磁光克尔]]
- [[时间分辨磁光克尔效应（TR-MOKE）]]
- [[相干声子]]
- [[相干控制]]
- [[自由电子激光]]
- [[超快自旋动力学]]
- [[阿秒脉冲串]]
- [[非线性光学]]
- [[高次谐波光谱学]]
<!-- /linsai-wikilinks -->

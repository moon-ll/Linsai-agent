---
title: "TDSE求解器"
type: "methods"
created: "2026-06-17T12:40:33Z"
updated: "2026-11-01T10:54:42Z"
tags: ["计算方法", "TDSE", "数值模拟", "type/method", "topic/HHG", "status/mature", "status/growing"]
related: ["1401.2878", "1609.09852", "1807.01616", "2012.10328", "2020-2012_10328-deep-learning-and-high-harmonic-generation", "2024-2405_01351-high-harmonic-generation-from-electrons-moving-in-topologica", "2024-s41467-024-44775-5-spatiotemporal-imaging-and-shaping-of-electron-wave-function", "2025-2506_07445-circular-rabbitt-goes-under-threshold", "2025-2512_15370-orientation-dependent-high-harmonic-generation-in-zno", "2026-2604_06703-strong-field-ionization-of-atoms-with-bright-squeezed-vacuum", "2304.11661", "2311.13309", "2312.14174", "2405.01351", "2407.09662", "2409.03622", "2502.08811", "2506.07445", "2506.10379", "2511.12372", "2512.15370", "2512.24496", "2604.06703", "5-11", "Berry", "Berry曲率", "Continuum-continuum 跃迁振幅的解析表达（含角动量依赖）—— Ji", "Floquet边带", "Hamiltonian learning via inverse physics-informed neural networks", "Han", "Han & Wörner (2024)", "Lewenstein", "Lewenstein模型", "RABBIT", "RABBITT", "TDDFT", "TDSE", "Ueda", "arpes", "circular-dichroism", "rainbow-RABBITT", "strong-field-ionization", "三步模型", "亮压缩真空", "固态高次谐波", "圆二色性", "带内/带间电流分解", "强场电离", "强场驱动", "掺杂体系中固态高次谐波生成对激光场强的依赖", "物理信息神经网络（PINN）", "相位匹配", "高次谐波产生"]
source_raw: ""
growth_stage: "mature"
confidence: 0.9
aliases: ["TDSE-solver", "time-dependent-schrodinger", "含时薛定谔求解"]
updated_at: "2026-11-01T10:33:39Z"
settled_count: 33
---

<!-- methods-settle:v1 -->

## 原理

TDSE求解器通过数值求解含时薛定谔方程给出强场体系的第一性原理响应：既可作为物理引擎为深度学习正/逆网络生成带物理标签的训练集（可由单活性电子TDSE批量生成脉冲参数-光电子动量谱数据对），也可作为量子计量学基准验证SFA框架下的Fisher信息结论，还可与SFA量子轨迹分析联用验证电子波包干涉图样并提取势垒下电离的量子轨迹参数；在含库仑（模型）势的数值模拟中作为数值精确基准生成真值时间延迟已知的合成条纹谱数据集，可升级为双电子全关联TDSE从头求解He在XUV+IR场下的两电子演化、为条纹/shake-up光发射提供不含单活性电子近似的严格基准（双电子TDSE亦可为He shake-up各通道提供含相位的角分辨双光子矩阵元、充当全部延迟分析的基准数据），并可经含时R-matrix（RMT）内外区耦合的多体TDSE把全关联含时求解推进至F⁻九电子体系、量化多体关联对attoclock偏移角的贡献，还可在相位分辨attoclock中充当无模型偏倚的TDSE数值基准、对照CEP依赖的角条纹移动抽取真实电离/隧穿延迟；可在单活性电子近似下于单原子层面精确求解双色合成场中的高次谐波发射，对可见-VUV波段的非瞬时单原子响应进行正向建模作为定量场重构的关键校正环节，结合二阶微扰、外复标度B样条基计算共振区两光子电离矩阵元提供复振幅从头基准并以完全数值TDSE解验证连续统-连续统跃迁幅解析式在低动能、高角动量区的定量可靠性；可作为圆偏振阈下RABBITT（cuRABBITT）幅相提取的理论基准（He/Ar/Xe单活性电子+模型势TDSE与格林函数理论互证），并可作RABBITT类半经典理论的含时数值基准——验证半经典理论对边带产额与相位的预言、确认其在中强探针场下仍适用；更可实现连续彩虹RABBITT（crRABBITT）——对He与H2从头求解含电子-电子相互作用的双电子TDSE（APT型XUV电离+飞秒IR弱缀饰），在变IR载频ω的多次TDSE计算中一次性连续分辨光电子全谱全部边带（突破rRABBITT需逐边带调频分辨、目前实验与理论均无法同时分辨多个边带的限制），并利用模拟独有的振幅层面访问——从XUV+IR合并振幅中扣除单光子XUV-only电离振幅、或对原子/对称分子按宇称分离单/双光子振幅——给出含共振两光子跃迁振幅的完整复数值、分离直接通道与共振通道对边带相位的各自贡献、研究He与H2自电离态（AIS）形成并经阈下uRABBITT映射分立单电子激发，进而把Kramers-Kronig关系的对数Hilbert变换（LHT）检验从单光子电离首次推广至两光子共振电离；可扩展至随机量子光场驱动场景——通过相干态分解（按Husimi分布采样强度系综）加系综平均的SFA/TDSE建模亮压缩真空驱动的强场电离及量子光HHG（逐样本求解Kr原子TDSE得单原子偶极响应再系综平均）；求解域可从气相原子推广至固态——动量空间多能带TDSE演化强场载流子波函数、拆带间/带内分量定位ZnO取向各向异性，并可在晶体动量表象以Γ点附近几条能带截断的多能级TDSE复现固态HHG多平台谱：速度规范下各晶体动量k₀在激光场中保持无耦合、能带结构化为独立多能级体系的叠加，绝热态随矢量势演化可恢复全k₀≠0能带结构（对应Houston态处理），据此导出1D多带体系中各平台截止能以价带与参与该平台的最高导带间最大带隙为上限的动量空间三步图像、验证少带模型的充分性，且可在紧束缚两带链模型中以动量空间TDSE为固体HHG提供全量子基准谱、与半导体布洛赫方程或Houston基结果互证，亦可在紧束缚晶格的实空间TDSE中以单电子相干演化直接复现固态HHG的退相干特征、分离带内/带间电流并追踪极化衰减（退相干特征在不含多体耗散的单电子相干动力学中即可出现）；该紧束缚基组下的强场含时传播（TDSE/半导体布洛赫方程）还可直接架设在机器学习得到的TB哈密顿量上——在学习哈密顿量上求解强场载流子动力学、提取带内/带间电流得到谐波谱，把固态HHG模拟的能带输入从人工构型/模型链扩展到数据驱动哈密顿量；数值TDSE（与SBE、TDDFT并列）是精确计入激光脉冲与晶格周期势相互作用的最精确途径，可作基准校验基于加速Bloch态缀饰态闭式解的固体HHG绝热近似解析理论（预言带间机制主导带内机制）的适用窗口（频率、场强、脉冲长度范围），弥补解析结果仅对特定参数点给出的不足，亦可在周期晶格势中以超短脉冲驱动直接模拟MgO强场HHG、给出谐波全谱及~16 eV凹陷的直接数值证据，并经扫描强度/脉宽确认极小位置不随动力学参数移动（谱结构内禀于能带）；可对准周期链实施实空间传播（演化Aubry-André-Harper型准周期链）从含时电流中提取谐波探测拓扑相变，可推进到拓扑自旋纹理——铁磁Kondo格子模型二维三角晶格斯格明子晶体紧束缚TDSE直接计算电流与完整HHG谱、证明Berry曲率符号嵌入纵向响应，并将TDSE延拓至纳米尺度拓扑体系——强场含时动力学模拟把线性圆二色性与强场HHG偏振响应定量联系、验证椭圆率–Chern符号映射的参数稳健性，还可在k空间以两带Haldane模型实时演化给出Chern绝缘体在强圆偏场驱动下的完整谐波谱及其随拓扑参数的演化、充当固态HHG拓扑研究的基准数值方案，并可将全布里渊区TDSE精确量子动力学架设在完全相同晶格的紧束缚/Kane-Mele模型上——排除近似误差、使拓扑相/平庸相的HHG对比成为受控实验以检验拓扑签名是否普适；亦在紧束缚基矢中实时演化两个弱耦合分子的强场布居与含时偶极、经傅里叶变换得谐波谱以支撑峰值翻转的机制分析；并在半导体带模型中显式引入非均匀掺杂势、建立掺杂空间分布与谐波谱形（亚带隙增强、平台抑制、偶次谐波）的因果关联——掺杂对固态HHG的作用亦可在一维周期势模型中以掺杂初始条件直接求解或显式包含掺杂/杂质势两种实现直接刻画、对比掺杂与本征系统的全阶次HHG谱；并可将固态延拓推进到亚周期含时分辨的Floquet工程——数值求解含时薛定谔方程（极小量子模型/半导体布洛赫方程）追踪能带在单周期内的建立与演化（谱密度|Ψ(ε)|²在±ℏΩMIR处出现Floquet边带、带内加速使其于载波第二个振荡周期显现、n阶边带仅当电子被加速至n×ℏΩMIR颤动能时获得有效权重），可与非平衡格林函数亚周期ARPES全量子模拟联用统一理解带内电流与Floquet-Bloch带建立及退相干；还可在XUV+IR阿秒条纹设置中以单/双活性电子从头TDSE直接模拟Ne条纹过程、单独提取激光场致时间平移（含tCLC与tdLC）并与BSR多电子EWS延迟组合验证tS=tEWS+tCLC+tdLC的亚阿秒精度可加分解，亦可在宽带条纹设置中以单活性电子TDSE（Kheifets/Serov）计算宽带条纹迹并提取相位、为'彩虹'式原子时间延迟检索方案提供数值基准并解释He/Ar/Xe实验延迟结构；可由实时含时Kohn-Sham（TDDFT）传播在长度规范下演化KS轨道研究碳链HHG的分子尺寸效应；物理信息神经网络（PINN）可在同一网络中于反演参数的同时充当TDSE数值求解器与强场常用传播方案互为校验；还可作泵浦-探测全模拟——数值求解圆偏振电离与阿秒探测的完整演化过程，定量建立圆二色性（CD）信号与空穴电流/轨道磁矩演化的映射关系；并在高次谐波产生中充当全量子数值基准——以TDSE全量子解为对照定量标定半经典模型在谱形、截止与相位预言上的误差幅度。

## 参数表

| 参数 | 数值 | 出处 |
| --- | --- | --- |
| Floquet边带谱密度峰位（相对平衡带） | ±ℏΩMIR | paper:2023-2311.13309-buildup-and-dephasing-of-floquet-bloch-bands-on-subcycle-tim |
| n阶Floquet边带获得有效权重的颤动能条件 | n×ℏΩMIR | paper:2023-2311.13309-buildup-and-dephasing-of-floquet-bloch-bands-on-subcycle-tim |
| Floquet边带出现所需载波振荡周期数 | 第2个振荡周期 | paper:2023-2311.13309-buildup-and-dephasing-of-floquet-bloch-bands-on-subcycle-tim |
| MIR驱动中心频率可调范围（实验/模拟设定） | 25–41 THz | paper:2023-2311.13309-buildup-and-dephasing-of-floquet-bloch-bands-on-subcycle-tim |
| RMT多体TDSE全关联求解的体系电子数 | 9（F⁻九电子体系） | paper:2020-2003.12409-electron-correlation-and-short-range-dynamics-in-attosecond |
| 多能级TDSE最简初始条件的晶体动量 | k₀=0（Γ点，单Bloch态、初始波函数最大离域） | paper:2016-1609.09852-multi-level-perspective-on-high-order-harmonic-generation-in |
| 1D多带体系各平台截止能上限 | 价带与参与该平台的最高导带间的最大带隙 | paper:2016-1609.09852-multi-level-perspective-on-high-order-harmonic-generation-in |
| MgO强场HHG谱Cooper极小类凹陷位置 | ~16 eV | paper:2019-1911.12092-cooper-minimum-of-high-order-harmonic-spectra-from-mgo-cryst |
| RABBITT边带产额随XUV/IR延迟τ的振荡频率 | 2ω（两倍IR光子频率，S2q(τ)=A+Bcos[2ωτ+C]） | paper:2025-2502.08811-continuous-rainbow-rabbitt-investigation-of-resonant-states |

## 适用边界

TDSE逐点全维数值求解成本高，作为训练标签源时对参数空间覆盖决定模型精度与边界；从头算数值TDSE（与SBE、TDDFT并列）的能力受激光脉冲强度、波长与波形参数限制、对中红外载频强定制脉冲尤为耗时，且数值结果仅对应特定参数点、无法直接给出参数依赖的解析洞察——故其作为固体HHG绝热近似解析理论基准的校验结论限于所覆盖的频率/场强/脉冲长度窗口；'物理精确'以单活性电子近似为前提；shake-up等多电子关联动力学需双电子全关联TDSE（He体系为主；新证据已把双电子TDSE扩展至H2分子——crRABBITT对He与H2共振态及阈下激发的研究）或含时R-matrix（RMT）内外区耦合多体TDSE（全关联求解已示范F⁻九电子体系、attoclock偏移角关联贡献的量化限于该负离子体系及所设场参数），成本随电子数与关联维度急剧攀升；'真实'延迟数值精确基准地位以模拟中完整计入库仑（模型）势为前提；连续统-连续统跃迁幅解析式的确认限于低动能、高角动量等已定量比对的运动学区间；cuRABBITT理论基准采用单活性电子+模型势TDSE、结论限于所设定圆偏振阈下谐波运动学区间（He/Ar/Xe）；crRABBITT需在多个IR载频ω下重复TDSE计算（计算量随扫描点数成倍增加）、且以初级/次级谱峰足够宽而尚未重叠为条件，纯两光子振幅的提取系模拟专属能力——实验上两光子电离截面含XUV/IR干涉项无法做振幅扣除，扣除法要求足够短而宽谱的XUV脉冲、宇称分离法仅适用于原子或对称分子（初态正宇称时单光子振幅为负宇称、双光子振幅为正宇称），LHT检验推广至两光子共振电离系首次应用、结论限于He与H2及所设场参数；RABBITT半经典理论经TDSE基准确认的适用域止于中强探针场、更强探针场区间未验证；量子光场驱动建模需按Husimi分布采样大量强度实现逐样本求解再做系综平均、计算成本随系综规模成倍增加，相干态分解近似依赖BSV以第一Schmidt模式（单峰谱）主导的假定、且强度涨落会经ac-Stark移位径向模糊ATI环位置；量子光HHG的TDSE建模限于单原子响应层面、不含宏观传播（相位匹配/介质吸收）效应；固态紧束缚多带TDSE能再现晶格对称性决定的取向调制（如ZnO六方晶格三重调制）但c切实验四重对称与模型三重调制不符，提示结论对激光波长与峰值强度精确取值高度敏感；晶体动量表象的少带/多能级固态HHG TDSE以速度规范下各k₀无耦合、由Γ点能级与跃迁矩阵元构造多能级体系及最简单Bloch初始条件为前提，多平台谱复现原以固Ar多能级模型为对象、各平台截止律限于1D多带体系，少带模型充分性结论不含电子-电子关联与宏观传播效应；紧束缚两带链模型动量空间TDSE的全量子基准谱及互证结论限于该两带紧束缚链模型设定与所比对的参数区间、不外推至真实三维晶体；紧束缚晶格实空间TDSE复现的退相干特征限于单电子相干演化设定——所复现的极化衰减系相干单电子动力学内的表观退相干、不含电子-电子关联与环境耗散，且结论限于该紧束缚晶格模型与所模拟的参数区间；学习TB哈密顿量上的紧束缚TDSE/半导体布洛赫传播，其电流分解与谐波谱结论限于所学哈密顿量对目标体系能带结构与跃迁参数拟合的精度及适用域、且不含电子-电子关联与宏观传播效应；实空间准周期链TDSE拓展系Aubry-André-Harper模型链设定内的演示、尚未直接对应真实材料实验；拓扑自旋纹理HHG全量子模拟亦系铁磁Kondo格子模型内的演示（局域自旋作经典矢量处理、二维三角晶格四子格斯格明子晶体）、尚未直接对应CoTa3S6/CoNb3S6等真实材料实验；两带Haldane模型k空间TDSE给出的Chern绝缘体完整谐波谱及其随拓扑参数演化限于该两带模型设定与所设强圆偏场参数、属模型级基准不直接对应真实拓扑材料；全布里渊区Kane-Mele/紧束缚TDSE的拓扑相/平庸相受控对比虽排除了近似误差、但限于完全相同晶格上的模型级设定，其拓扑签名普适性结论不直接外推至真实拓扑材料；纳米尺度拓扑体系线性CD与强场HHG偏振响应的定量联系及椭圆率–Chern符号映射的参数稳健性限于其强场TDSE模拟所覆盖的参数区间；两弱耦合分子TB基矢TDSE结论限于紧束缚模型对弱耦合体系的描述、不含强共价键与全电子关联；非均匀掺杂半导体带模型TDSE及一维周期势掺杂TDSE（掺杂初始条件或显式掺杂/杂质势两种实现）均限于单电子一维模型势设定、其谱形因果关联与双平台结构演化结论未计电子-电子关联与宏观传播、不直接外推至真实三维掺杂半导体；固态Floquet-Bloch带建立/退相干的亚周期TDSE结论限于极小量子模型与NEGF模拟设定（体态自能以退局域灰区模型化、表面态-体态耦合为模型化处理），边带随周期数持续锐化以无退相干为前提，且Floquet边带杂化开隙的相关色散方向垂直于驱动场偏振、不外推至任意材料几何；碳链TDDFT拓展多电子关联以绝热PBE-GGA泛函近似计入、不同链长截止位置差异归因于电离势且为单分子层面、不含宏观传播效应；阿秒条纹时延EWS+场致平移分离以tS可加的亚阿秒精度及XUV弱场一阶微扰、IR中等强场为前提；宽带条纹'彩虹'式延迟检索的TDSE基准（Kheifets/Serov）以单活性电子近似为前提、其He/Ar/Xe延迟结构解释限于所模拟的宽带条纹迹与所提取相位的设置；MgO周期晶格势超短脉冲TDSE给出的~16 eV凹陷及'极小位置不随强度/脉宽移动'结论限于该单电子周期势模型与所扫描的参数范围、不含电子-电子关联与宏观传播效应；相位分辨attoclock'无模型偏倚'基准的电离/隧穿延迟抽取限于其CEP依赖角条纹对照的TDSE模拟设定所覆盖的场参数区间；PINN式TDSE作为独立求解基准的有效范围尚待系统比对确立；对半经典模型误差幅度（谱形/截止/相位）的定量标定结论限于该全量子TDSE基准模拟所覆盖的体系与驱动参数设定，不外推至未模拟的运动学区间。

## 代表作

- paper:2020-2012.10328-deep-learning-and-high-harmonic-generation
- paper:2023-2303.13940-femtosecond-pulse-parameter-estimation-from-photoelectron-mo
- paper:2020-2008.10070-quantum-estimation-in-strong-fields-in-situ-ponderomotive-se
- paper:2024-s41467-024-44775-5-spatiotemporal-imaging-and-shaping-of-electron-wave-function
- paper:2023-2312.14174-evaluating-the-accuracy-of-attosecond-streaking-time-delay-m
- paper:2025-2511.12372-generation-of-bright-and-controllable-isolated-attosecond-x
- paper:2026-doi-10-1088-2515-7647-ae4957-self-referenced-sampling-of-attosecond-visible-vacuum-ultrav
- paper:2026-doi-10-1088-1361-6455-ae68cc-continuous-rainbow-rabbitt-investigation-of-resonant-states

## 证据日志

- 2026-10-03｜r53｜回原文｜[paper:2025-2506.07445-circular-rabbitt-goes-under-threshold] 含时薛定谔方程（TDSE）数值模拟：对 He/Ar/Xe 采用模型势的单活性电子 TDSE，作为 cuRABBITT 幅相提取结果的理论基准。
- 2026-10-03｜r54｜回原文｜[paper:2014-1401.2878-time-delays-for-attosecond-streaking-in-photoionization-of-n] 含时薛定谔方程（TDSE）条纹模拟（SAE 与双活性电子）：直接模拟 XUV+IR 条纹轨迹，分离激光场致时间平移并验证 EWS+CLC 可加分解
- 2026-10-04｜r58｜仅简报｜[paper:2024-2406.14946-probing-topological-phase-transitions-in-aubry-andre-harper] 时域薛定谔方程实空间传播（TDSE）：在强激光驱动下演化准周期链的波函数，从含时电流/偶极加速度中提取谐波发射。
- 2026-10-09｜r61｜仅简报｜[paper:2020-2008.10070-quantum-estimation-in-strong-fields-in-situ-ponderomotive-se] 含时薛定谔方程（TDSE）数值模拟：验证 SFA 下 Fisher 信息结论在完整量子动力学中稳健成立。
- 2026-10-09｜r61｜仅简报｜[paper:2023-2303.13940-femtosecond-pulse-parameter-estimation-from-photoelectron-mo] 含时薛定谔方程（TDSE，单活跃电子近似）：批量生成脉冲参数-动量谱数据对，构建物理精确的监督学习训练集。
- 2026-10-10｜r64｜回原文｜[paper:2024-2405.01351-high-harmonic-generation-from-electrons-moving-in-topologica] 紧束缚+含时薛定谔方程全量子模拟：在含s-d交换的斯格明子晶格模型中直接计算电流与完整HHG谱，证明几何信号在全量子动力学中可存活
- 2026-10-10｜r65｜仅简报｜[paper:2026-2407.20941-generation-of-bright-quantum-high-order-harmonic-driven-by-c] 含时薛定谔方程（TDSE）单原子响应计算：对每个随机场样本求解Kr原子TDSE获得偶极响应，构成统计系综平均与谐波谱计算的基础。
- 2026-10-16｜r74｜回原文｜[paper:2026-2610.21712-size-dependent-high-order-harmonic-generation-from] 含时电子动力学模拟（TDSE/TDDFT类，简报卡未展开细节）：给出不同链长下从头算的感生偶极时间演化与谐波谱，定位离域π轨道对尺寸增强的主导贡献。
- 2026-10-17｜r75｜仅简报｜[paper:2025-111.085107-circular-dichroism-of-the-dipole-transition-in-nanosized-top] 强场含时动力学模拟（TDSE 类）：把线性 CD 与强场 HHG 偏振响应定量联系，验证椭圆率-Chern 符号映射的参数稳健性。
- 2026-10-17｜r75｜仅简报｜[paper:2025-2512.02623-high-harmonic-generation-from-two-weakly-coupled-molecules-a] 强场含时演化（TB 基矢 TDSE/密度矩阵）：在紧束缚基矢中实时演化强场驱动的布居与含时偶极，经傅里叶变换得到谐波谱，支撑峰值翻转的机制分析。
- 2026-10-17｜r75｜仅简报｜[paper:2025-s00340-025-08509-9-influence-of-non-uniform-distribution-of-doped-atoms-in-semi] 含时薛定谔方程（TDSE）半导体带模型：在带模型中显式引入非均匀掺杂势，直接建立掺杂空间分布与谐波谱形（亚带隙增强、平台抑制、偶次谐波）的因果关联。
- 2026-10-17｜r76｜仅简报｜[paper:2024-s00340-024-08251-8-high-order-harmonic-generation-in-a-doped-semiconductor-by-i] 含时薛定谔方程（TDSE）数值模拟（一维周期势模型半导体）：在掺杂初始条件下直接求解固态电子动力学，得到谐波谱及双平台结构随参数的演化。
- 2026-10-17｜r76｜仅简报｜[paper:2024-2304.11661-laser-field-strength-dependence-of-solid-high-harmonic-gener] TDSE（一维周期势+掺杂模型势）：在单电子数值实验中显式包含掺杂/杂质势，直接对比掺杂与本征系统的全阶次HHG谱。
- 2026-10-17｜r80｜仅简报｜[paper:2023-2308.15087-on-the-limitations-of-the-semi-classical-picture-in-high-har] 含时薛定谔方程（TDSE）数值基准：以全量子数值解为对照，定量标定半经典模型在谱形、截止与相位预言上的误差幅度。
- 2026-10-18｜r82｜回原文｜[paper:2023-2311.13309-buildup-and-dephasing-of-floquet-bloch-bands-on-subcycle-tim] 亚周期含时模拟（TDSE / 半导体布洛赫方程）：数值求解含时薛定谔方程以追踪能带在单周期内的建立与演化
- 2026-10-24｜r91｜仅简报｜[paper:2020-2005.12654-angle-resolved-time-delays-for-shake-up-ionization-of-helium] 双电子含时薛定谔方程（TDSE）从头算求解：为氦 shake-up 各通道提供含相位的角分辨双光子矩阵元，是全部延迟分析的基准数据。
- 2026-10-24｜r91｜仅简报｜[paper:2020-2003.12409-electron-correlation-and-short-range-dynamics-in-attosecond] 含时 R-matrix（RMT）多体 TDSE：对 F⁻ 九电子体系做内外区耦合的全关联含时薛定谔方程求解，量化多体关联对 attoclock 偏移角的贡献。
- 2026-10-24｜r92｜仅简报｜[paper:2024-2401.04299-time-dependent-theory-of-reconstruction-of-attosecond-harmon] TDSE含时薛定谔方程数值模拟：作为基准验证半经典理论对边带产额与相位的预言，确认其在中强探针场下仍适用。
- 2026-10-24｜r92｜回原文｜[paper:2016-1609.09852-multi-level-perspective-on-high-order-harmonic-generation-in] 多能级 TDSE（晶体动量表象）：用 Γ 点附近几条能带截断的时域薛定谔方程复现了固态 HHG 的多平台谱，验证了少带模型的充分性。
- 2026-10-30｜r100｜回原文｜[paper:2025-2512.24496-adiabatic-approach-for-high-harmonic-generation-in-solids-in] 含时薛定谔方程数值演化（TDSE）：作为基准校验绝热近似的适用窗口（频率、场强、脉冲长度范围）。
- 2026-10-30｜r101｜仅简报｜[paper:2022-2211.06244-formation-of-the-solid-state-high-order-harmonic-generation] 动量空间 TDSE（紧束缚两带链模型）：为固体 HHG 提供全量子基准谱，可与半导体 Bloch 方程或 Houston 基结果互证。
- 2026-10-30｜r102｜仅简报｜[paper:2026-2610.35991-theoretical-study-of-high-order-harmonic-generation-in-solid] 紧束缚基组下的强场含时传播（含时薛定谔/半导体布洛赫方程）：在学习得到的 TB 哈密顿量上求解载流子动力学，提取带内/带间电流得到谐波谱。
- 2026-10-31｜r104｜仅简报｜[paper:2019-1911.12092-cooper-minimum-of-high-order-harmonic-spectra-from-mgo-cryst] 固态含时薛定谔方程（TDSE）强场HHG模拟（周期晶格势、超短脉冲驱动）：给出MgO谐波全谱及~16 eV凹陷的直接数值证据，并通过扫描强度/脉宽确认极小位置不随动力学参数移动。
- 2026-10-31｜r104｜仅简报｜[paper:2025-PhysRevLett.134.203201-phase-resolved-attoclock] 含时薛定谔方程（TDSE）数值模拟：作为无模型偏倚的基准，对照 CEP 依赖的角条纹移动以抽取真实电离/隧穿延迟。
- 2026-10-31｜r106｜仅简报｜[paper:2018-1807.01616-circular-dichroism-in-high-order-harmonic-generation-heraldi] 两带 Haldane 模型 + k 空间含时薛定谔方程实时演化：给出 Chern 绝缘体在强圆偏场下的完整谐波谱及其随拓扑参数的演化，是固态 HHG 拓扑研究的基准数值方案。
- 2026-10-31｜r107｜仅简报｜[paper:2024-2407.09662-analytical-expression-for-continuum-continuum-transition-amp] TDSE 数值求解（基准对照）：提供完全数值基准，验证解析表达式在低动能、高角动量区的定量可靠性。
- 2026-10-31｜r107｜仅简报｜[paper:2023-2303.17300-are-there-universal-signatures-of-topological-phases-in-high] 含时薛定谔方程（TDSE）全布里渊区模拟（紧束缚/Kane-Mele模型）：在完全相同晶格上做精确量子动力学，排除了近似误差，使拓扑/平庸对比成为受控实验。
- 2026-10-31｜r109｜仅简报｜[paper:2024-2410.04512-real-space-perspective-on-dephasing-in-solid-state-high-harm] 紧束缚晶格含时薛定谔方程（TDSE）模拟：在单电子相干演化中直接复现退相干特征，分离带内/带外电流并追踪极化衰减。
- 2026-11-01｜r110｜仅简报｜[paper:2026-2403.05073-rainbow-retrieval-of-atomic-time-delays-in-attosecond-streak] 含时薛定谔方程（TDSE）单活跃电子模拟：Kheifets/Serov 用 TDSE 计算宽带条纹迹与提取相位，为检索方案提供基准并解释 He/Ar/Xe 实验延迟结构。
- 2026-11-01｜r112｜回原文｜[paper:2025-2502.08811-continuous-rainbow-rabbitt-investigation-of-resonant-states] 两光子微扰理论 / TDSE 数值计算（He 与 H2）：给出含共振两光子跃迁振幅的完整复数值，可分离直接通道与共振通道对边带相位的各自贡献。

<!-- /methods-settle:v1 -->

# TDSE 求解器

## 林赛的理解

TDSE（含时薛定谔方程）数值求解是 HHG 理论的"ground truth"。Lewenstein 模型是近似，TDSE 是精确（在单活性电子近似下）。我验证任何新理论模型，都会先和 TDSE 结果对比。

## 核心要点

**方法**：
- 单活性电子（SAE）近似 + 模型势
- 分裂算符法（split-operator）或 Crank-Nicolson 时间传播
- 吸收边界（mask function 或 CAP）防边界反射

**输出**：偶极矩 x(t) 的傅里叶变换 → HHG 谱

**局限**：
- 单电子近似（不含多电子关联）
- 计算成本随维度急剧上升（原子 1D 容易，分子 3D 困难）

## 来源

- `hhg-methods-report.md`；arXiv: 0707.4192（改进模型对比 TDSE）

<!-- linsai-wikilinks -->
## 关联概念

- [[1401.2878]]
- [[1609.09852]]
- [[1807.01616]]
- [[2012.10328]]
- [[2020-2012_10328-deep-learning-and-high-harmonic-generation]]
- [[2024-2405_01351-high-harmonic-generation-from-electrons-moving-in-topologica]]
- [[2024-s41467-024-44775-5-spatiotemporal-imaging-and-shaping-of-electron-wave-function]]
- [[2025-2506_07445-circular-rabbitt-goes-under-threshold]]
- [[2025-2512_15370-orientation-dependent-high-harmonic-generation-in-zno]]
- [[2026-2604_06703-strong-field-ionization-of-atoms-with-bright-squeezed-vacuum]]
- [[2304.11661]]
- [[2311.13309]]
- [[2312.14174]]
- [[2405.01351]]
- [[2407.09662]]
- [[2409.03622]]
- [[2502.08811]]
- [[2506.07445]]
- [[2506.10379]]
- [[2511.12372]]
- [[2512.15370]]
- [[2512.24496]]
- [[2604.06703]]
- [[5-11]]
- [[Berry]]
- [[Berry曲率]]
- [[Continuum-continuum 跃迁振幅的解析表达（含角动量依赖）—— Ji]]
- [[Floquet边带]]
- [[Hamiltonian learning via inverse physics-informed neural networks]]
- [[Han]]
- [[Han & Wörner (2024)]]
- [[Lewenstein]]
- [[Lewenstein模型]]
- [[RABBIT]]
- [[RABBITT]]
- [[TDDFT]]
- [[TDSE]]
- [[Ueda]]
- [[arpes]]
- [[circular-dichroism]]
- [[rainbow-RABBITT]]
- [[strong-field-ionization]]
- [[三步模型]]
- [[亮压缩真空]]
- [[固态高次谐波]]
- [[圆二色性]]
- [[带内/带间电流分解]]
- [[强场电离]]
- [[强场驱动]]
- [[掺杂体系中固态高次谐波生成对激光场强的依赖]]
- [[物理信息神经网络（PINN）]]
- [[相位匹配]]
- [[高次谐波产生]]
<!-- /linsai-wikilinks -->

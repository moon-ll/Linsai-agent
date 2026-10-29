---
title: "TDSE求解器"
type: "methods"
created: "2026-06-17T12:40:33Z"
updated: "2026-10-26T18:55:34Z"
tags: ["计算方法", "TDSE", "数值模拟", "type/method", "topic/HHG", "status/mature", "status/growing"]
related: ["1401.2878", "1609.09852", "2012.10328", "2020-2012_10328-deep-learning-and-high-harmonic-generation", "2024-2405_01351-high-harmonic-generation-from-electrons-moving-in-topologica", "2024-s41467-024-44775-5-spatiotemporal-imaging-and-shaping-of-electron-wave-function", "2025-2506_07445-circular-rabbitt-goes-under-threshold", "2025-2512_15370-orientation-dependent-high-harmonic-generation-in-zno", "2026-2604_06703-strong-field-ionization-of-atoms-with-bright-squeezed-vacuum", "2304.11661", "2311.13309", "2312.14174", "2405.01351", "2407.09662", "2409.03622", "2506.07445", "2506.10379", "2511.12372", "2512.15370", "2604.06703", "5-11", "Berry曲率", "Continuum-continuum 跃迁振幅的解析表达（含角动量依赖）—— Ji", "Floquet边带", "Hamiltonian learning via inverse physics-informed neural networks", "Han & Wörner (2024)", "Lewenstein模型", "RABBIT", "RABBITT", "TDDFT", "TDSE", "Ueda", "arpes", "circular-dichroism", "rainbow-RABBITT", "strong-field-ionization", "三步模型", "亮压缩真空", "固态高次谐波", "圆二色性", "强场电离", "强场驱动", "掺杂体系中固态高次谐波生成对激光场强的依赖", "物理信息神经网络（PINN）", "相位匹配", "高次谐波产生"]
source_raw: ""
growth_stage: "mature"
confidence: 0.9
aliases: ["TDSE-solver", "time-dependent-schrodinger", "含时薛定谔求解"]
updated_at: "2026-10-24T14:23:34Z"
settled_count: 24
---

<!-- methods-settle:v1 -->

## 原理

TDSE求解器通过数值求解含时薛定谔方程给出强场体系的第一性原理响应：既可作为物理引擎为深度学习正/逆网络生成带物理标签的训练集（与SFA类方法并列，可由单活性电子TDSE批量生成脉冲参数-光电子动量谱数据对），也可作为量子计量学基准验证SFA框架下的Fisher信息结论，还可与SFA量子轨迹分析联用验证电子波包干涉图样并提取势垒下电离的量子轨迹参数；在含库仑（模型）势的数值模拟中作为数值精确基准生成真值时间延迟已知的合成条纹谱数据集，可升级为双电子全关联TDSE从头求解He在XUV+IR场下的两电子演化、为条纹/shake-up光发射提供不含单活性电子近似的严格基准（双电子TDSE亦可为He shake-up各通道提供含相位的角分辨双光子矩阵元、充当全部延迟分析的基准数据），并可经含时R-matrix（RMT）内外区耦合的多体TDSE把全关联含时求解推进至F⁻九电子体系、量化多体关联对attoclock偏移角的贡献；可在单活性电子近似下于单原子层面精确求解双色合成场中的高次谐波发射，对可见-VUV波段的非瞬时单原子响应进行正向建模作为定量场重构的关键校正环节，结合二阶微扰、外复标度B样条基计算共振区两光子电离矩阵元提供复振幅从头基准并验证连续统-连续统跃迁幅解析式；可作为圆偏振阈下RABBITT（cuRABBITT）幅相提取的理论基准（He/Ar/Xe单活性电子+模型势TDSE与格林函数理论互证），并可作RABBITT类半经典理论的含时数值基准——验证半经典理论对边带产额与相位的预言、确认其在中强探针场下仍适用；可扩展至随机量子光场驱动场景——通过相干态分解（按Husimi分布采样强度系综）加系综平均的SFA/TDSE建模亮压缩真空驱动的强场电离及量子光HHG（逐样本求解Kr原子TDSE得单原子偶极响应再系综平均）；求解域可从气相原子推广至固态——动量空间多能带TDSE演化强场载流子波函数、拆带间/带内分量定位ZnO取向各向异性，并可在晶体动量表象以Γ点附近几条能带截断的多能级TDSE复现固态HHG多平台谱：速度规范下各晶体动量k₀在激光场中保持无耦合、能带结构化为独立多能级体系的叠加，绝热态随矢量势演化可恢复全k₀≠0能带结构（对应Houston态处理），据此以绝热/非绝热动力学导出1D多带体系中各平台截止能以价带与参与该平台的最高导带间最大带隙为上限的动量空间三步图像、验证少带模型的充分性；可对准周期链实施实空间传播（演化Aubry-André-Harper型准周期链）从含时电流中提取谐波探测拓扑相变，可推进到拓扑自旋纹理——铁磁Kondo格子模型二维三角晶格斯格明子晶体紧束缚TDSE直接计算电流与完整HHG谱、证明Berry曲率符号嵌入纵向响应；新作又将TDSE延拓至纳米尺度拓扑体系——强场含时动力学模拟把线性圆二色性与强场HHG偏振响应定量联系、验证椭圆率–Chern符号映射的参数稳健性；亦在紧束缚基矢中实时演化两个弱耦合分子的强场布居与含时偶极、经傅里叶变换得谐波谱以支撑峰值翻转的机制分析；并在半导体带模型中显式引入非均匀掺杂势、建立掺杂空间分布与谐波谱形（亚带隙增强、平台抑制、偶次谐波）的因果关联——掺杂对固态HHG的作用亦可在一维周期势模型中直接刻画：或以掺杂初始条件直接求解固态电子动力学、得到谐波谱及双平台结构随参数的演化，或在一维周期势+掺杂模型势的单电子数值实验中显式包含掺杂/杂质势、直接对比掺杂与本征系统随激光场强变化的全阶次HHG谱；并可将固态延拓推进到亚周期含时分辨的Floquet工程——数值求解含时薛定谔方程（极小量子模型/半导体布洛赫方程）追踪能带在单周期内的建立与演化：MIR场周期性调制电子波函数相位，一个振荡周期后同相位振幅相干叠加使谱密度|Ψ(ε)|²在±ℏΩMIR处出现Floquet边带，带内加速使边带在载波第二个振荡周期即显现、无退相干时随周期数持续锐化，n阶边带仅当驱动场将电子加速至n×ℏΩMIR颤动能时才获得有效权重，可与非平衡格林函数亚周期ARPES全量子模拟联用统一理解带内电流与Floquet-Bloch带建立及退相干（含表面态-体态耦合对Floquet表面态布居动力学的影响）；还可在XUV+IR阿秒条纹设置中以单/双活性电子从头TDSE直接模拟Ne条纹过程、单独提取激光场致时间平移（含tCLC与tdLC）并与BSR多电子EWS延迟组合验证tS=tEWS+tCLC+tdLC的亚阿秒精度可加分解；可由实时含时Kohn-Sham（TDDFT）传播在长度规范下演化KS轨道研究碳链HHG的分子尺寸效应；物理信息神经网络（PINN）可在同一网络中于反演参数的同时充当TDSE数值求解器与强场常用传播方案互为校验；还可作泵浦-探测全模拟——数值求解圆偏振电离与阿秒探测的完整演化过程，定量建立圆二色性（CD）信号与空穴电流/轨道磁矩演化的映射关系；并在高次谐波产生中充当全量子数值基准——以TDSE全量子解为对照定量标定半经典模型在谱形、截止与相位预言上的误差幅度。

## 参数表

| 参数 | 数值 | 出处 |
| --- | --- | --- |
| Floquet边带谱密度峰位（相对平衡带） | ±ℏΩMIR | paper:2023-2311.13309-buildup-and-dephasing-of-floquet-bloch-bands-on-subcycle-tim |
| n阶Floquet边带获得有效权重的颤动能条件 | n×ℏΩMIR | paper:2023-2311.13309-buildup-and-dephasing-of-floquet-bloch-bands-on-subcycle-tim |
| Floquet边带出现所需载波振荡周期数 | 第2个振荡周期 | paper:2023-2311.13309-buildup-and-dephasing-of-floquet-bloch-bands-on-subcycle-tim |
| MIR驱动中心频率可调范围（实验/模拟设定） | 25–41 THz | paper:2023-2311.13309-buildup-and-dephasing-of-floquet-bloch-bands-on-subcycle-tim |
| RMT多体TDSE全关联求解的体系电子数 | 9（F⁻ 九电子体系） | paper:2020-2003.12409-electron-correlation-and-short-range-dynamics-in-attosecond |
| 多能级TDSE最简初始条件的晶体动量 | k₀=0（Γ点，单Bloch态、初始波函数最大离域） | paper:2016-1609.09852-multi-level-perspective-on-high-order-harmonic-generation-in |
| 1D多带体系各平台截止能上限 | 价带与参与该平台的最高导带间的最大带隙 | paper:2016-1609.09852-multi-level-perspective-on-high-order-harmonic-generation-in |

## 适用边界

TDSE逐点全维数值求解成本高，作为训练标签源时对参数空间覆盖决定模型精度与边界；'物理精确'以单活性电子近似为前提；shake-up等多电子关联动力学需双电子全关联TDSE（He shake-up含相位角分辨双光子矩阵元基准即属此类、限于He体系）或含时R-matrix（RMT）内外区耦合多体TDSE（全关联求解已示范F⁻九电子体系、attoclock偏移角关联贡献的量化限于该负离子体系及所设场参数），成本随电子数与关联维度急剧攀升；'真实'延迟数值精确基准地位以模拟中完整计入库仑（模型）势为前提；双光子矩阵元比对所确认的连续统-连续统跃迁幅解析式正确性限于低动能、高角动量等已定量比对的运动学区间；cuRABBITT理论基准采用单活性电子+模型势TDSE不含多电子关联与真实原子势细节，结论限于所设定圆偏振阈下谐波运动学区间（He/Ar/Xe）；RABBITT边带产额与相位的半经典理论经TDSE基准确认的适用域止于中强探针场、更强探针场区间未验证；量子光场驱动建模需按Husimi分布采样大量强度实现逐样本求解再做系综平均、计算成本随系综规模成倍增加，相干态分解近似依赖BSV以第一Schmidt模式（单峰谱）主导的假定、且强度涨落会经ac-Stark移位径向模糊ATI环位置；量子光HHG的TDSE建模限于单原子响应层面、不含宏观传播（相位匹配/介质吸收）效应；固态紧束缚多带TDSE能再现晶格对称性决定的取向调制（如ZnO六方晶格三重调制）但c切实验四重对称与模型三重调制不符，提示结论对激光波长与峰值强度精确取值高度敏感；晶体动量表象的少带/多能级固态HHG TDSE以速度规范下各k₀无耦合、由Γ点（k₀=0）能级与跃迁矩阵元构造多能级体系及最简单Bloch初始条件为前提，多平台谱复现原以固Ar多能级模型为对象、各平台截止能以价带-最高参与导带最大带隙为上限的截止律限于1D多带体系，少带模型充分性结论不含电子-电子关联与宏观传播效应；实空间准周期链TDSE拓展系Aubry-André-Harper模型链设定内的演示，尚未直接对应真实材料实验；拓扑自旋纹理HHG的全量子模拟亦系铁磁Kondo格子模型内的演示（局域自旋作经典矢量处理在电子实时演化中冻结、二维三角晶格四子格斯格明子晶体），'几何信号在全量子动力学中存活'与'Berry曲率符号嵌入纵向响应'限于该模型及所设驱动条件，尚未直接对应CoTa3S6/CoNb3S6等真实材料实验；CD信号与空穴电流/轨道磁矩的映射关系系在模拟设定内定量建立；线性CD与强场HHG偏振响应的定量联系及椭圆率–Chern符号映射的参数稳健性目前限于纳米尺度拓扑体系强场TDSE模拟所覆盖的参数区间、尚未外推至真实材料实验；两弱耦合分子TB基矢TDSE结论限于紧束缚模型对弱耦合体系的描述、不含强共价键与全电子关联；非均匀掺杂半导体带模型TDSE局限于所设定的带模型与掺杂势构造、谐波谱特征（亚带隙增强/平台抑制/偶次谐波）的因果关联系该模型设定内的数值结论，一维周期势掺杂TDSE（掺杂初始条件或显式掺杂/杂质势两种实现）亦限于单电子一维模型势设定、其双平台结构演化与掺杂-本征全阶次谱差异结论未计电子-电子关联与宏观传播、不直接外推至真实三维掺杂半导体；固态Floquet-Bloch带建立/退相干的亚周期TDSE结论限于极小量子模型（单Dirac电子谱图追踪）与NEGF模拟设定（体态自能以退局域灰区模型化、表面态-体态耦合为模型化处理），边带随周期数持续锐化以无退相干为前提，且Floquet边带杂化开隙的相关色散方向垂直于驱动场偏振、不同于该实验的平行偏振几何，不外推至任意材料几何；碳链TDDFT拓展多电子关联以绝热PBE-GGA交换关联泛函近似计入、不同链长截止位置系统差异仍归因于电离势且为单分子层面、不含宏观传播效应；阿秒条纹时延EWS+场致平移分离以tS可加的亚阿秒精度及XUV弱场一阶微扰、IR中等强场为前提；PINN式TDSE作为独立求解基准的有效范围尚待系统比对确立；对半经典模型误差幅度（谱形/截止/相位）的定量标定结论限于该全量子TDSE基准模拟所覆盖的体系与驱动参数设定，不外推至未模拟的运动学区间。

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

- 2026-09-18｜r18｜仅简报｜[paper:2023-2312.14174-evaluating-the-accuracy-of-attosecond-streaking-time-delay-m] 含库仑势的 TDSE 数值模拟：作为数值精确基准给出条纹谱与“真实”延迟，用于标定各类系统误差的绝对大小。
- 2026-09-18｜r19｜仅简报｜[paper:2026-doi-10-1088-2515-7647-ae4957-self-referenced-sampling-of-attosecond-visible-vacuum-ultrav] TDSE单原子响应建模与校正：对可见-VUV波段的非瞬时原子响应（共振与电离动力学）进行正向建模，是定量场重构的关键环节。
- 2026-09-18｜r19｜仅简报｜[paper:2026-doi-10-1088-1361-6455-ae68cc-continuous-rainbow-rabbitt-investigation-of-resonant-states] 二阶微扰/TDSE 两光子电离矩阵元计算（外复标度 B 样条基）：提供共振区复振幅（Fano 幅形+相位）的从头基准，用于检验连续重建的保真度与角度依赖
- 2026-09-19｜r25｜回原文｜[paper:2026-2604.06703-strong-field-ionization-of-atoms-with-bright-squeezed-vacuum] 随机量子场驱动的强场建模（相干态分解+系综平均的SFA/TDSE）：解释涨落平均后干涉条纹为何存活，给出强度门控与相位锁定的理论图像。
- 2026-09-25｜r33｜回原文｜[paper:2024-2409.03622-photoelectronresidual-ion-entanglement-in-streaked-shake-up] 双电子含时薛定谔方程(TDSE)从头计算：全关联求解He在XUV+IR场下的两电子演化，为条纹谱提供不含单活性电子近似的严格基准。
- 2026-09-27｜r42｜回原文｜[paper:2023-2312.14174-evaluating-the-accuracy-of-attosecond-streaking-time-delay-m] 基准条纹谱全数值模拟（TDSE/含库仑模型势）：生成真值时延已知的合成数据集，使各系统误差可被逐项定量分离。
- 2026-09-27｜r42｜回原文｜[paper:2025-2511.12372-generation-of-bright-and-controllable-isolated-attosecond-x] 含时薛定谔方程（TDSE）数值模拟：在单原子层面精确求解双色合成场下的谐波发射，定量验证方案的可行性与产率提升。
- 2026-10-02｜r46｜回原文｜[paper:2025-2512.15370-orientation-dependent-high-harmonic-generation-in-zno] 动量空间多能带含时薛定谔方程（TDSE）：在紧束缚多带基底中演化强场载流子波函数，并将宏观电流拆分为带间/带内分量，逐阶定位取向各向异性的来源。
- 2026-10-02｜r47｜仅简报｜[paper:2024-2407.09662-analytical-expression-for-continuum-continuum-transition-amp] TDSE 数值求解对比验证：通过与直接数值解含时薛定谔方程的双光子矩阵元定量比对，确认解析式在低动能、高角动量区的正确性。
- 2026-10-02｜r48｜仅简报｜[paper:2025-2506.10379-hamiltonian-learning-via-inverse-physics-informed-neural-net] PINN 求解含时薛定谔方程：同一网络在反演参数的同时充当 TDSE 数值求解器，提示可与强场常用的 TDSE 传播方案互为校验。
- 2026-10-03｜r50｜仅简报｜[paper:2026-2609.36621-attosecond-circular-dichroism-spectroscopy-of-hole] 含时薛定谔方程（TDSE）泵浦-探测模拟：计算圆偏振电离与阿秒探测全过程，定量建立 CD 信号与空穴电流/轨道磁矩演化的映射关系。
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
- [[2506.07445]]
- [[2506.10379]]
- [[2511.12372]]
- [[2512.15370]]
- [[2604.06703]]
- [[5-11]]
- [[Berry曲率]]
- [[Continuum-continuum 跃迁振幅的解析表达（含角动量依赖）—— Ji]]
- [[Floquet边带]]
- [[Hamiltonian learning via inverse physics-informed neural networks]]
- [[Han & Wörner (2024)]]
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
- [[强场电离]]
- [[强场驱动]]
- [[掺杂体系中固态高次谐波生成对激光场强的依赖]]
- [[物理信息神经网络（PINN）]]
- [[相位匹配]]
- [[高次谐波产生]]
<!-- /linsai-wikilinks -->

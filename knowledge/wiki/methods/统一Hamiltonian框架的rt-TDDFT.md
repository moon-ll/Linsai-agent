---
title: "统一Hamiltonian框架的rt-TDDFT"
type: "methods"
created: "2026-08-22T06:00:35Z"
updated: "2026-11-01T10:54:42Z"
tags: []
related: ["1711.05783", "1809.06264", "2024）", "2025-2502.01258-magnetizing-altermagnets-by-ultrafast-asymmetric-spin-dynami", "2025-2508_12563-enhancing-cutoff-energy-of-solid-high-harmonic-generation-fr", "2025-2512_01712-effects-of-zero-point-motion-in-the-high-harmonic-generation", "2026-2604_25483-probing-sliding-ferroelectricity-in-bilayer-t-_-ma", "2109.07693", "2304.09459", "2307.14090", "2401.09884", "2401.12929", "2407.16350", "2407.17917", "2505.09387", "2505.19894", "2508.12563", "2510.15207", "2512.01712", "2603.05346", "2603.19875", "2604.25483", "2607.17265", "2610.19967", "66", "Berry", "Berry曲率", "CrSb", "Floss et al. 2021: Si与金刚石在近/中红外驱动下的高次谐波产生（TDDFT研究）", "HHG in solids with and without topological edge states — Bauer & Hansen (2018)", "Han", "Many-body enhancement of high-harmonic generation in monolayer MoS2", "Nature 626", "PLAN", "Probing Phonon Dynamics and Electron-Phonon Coupling by High Harmonic Generation in Solids", "TDDFT", "TDSE", "Unveiling the Role of Electron-Phonon Scattering in Dephasing High-Order Harmonics in Solids", "dmft", "nonlinear-optics", "pump-probe", "含时密度泛函", "圆二色性", "实时含时密度泛函理论", "库仑关联对单层TMDC高次谐波生成的影响", "强场驱动", "拓扑绝缘体", "施主掺杂带隙材料中的高次谐波增强", "时变密度泛函理论", "液态水中的高次谐波生成探测核量子涨落", "激光驱动晶体中 interband Berry 相位的实验观测（Uzan-Narovlansky et al.", "相位匹配", "谷极化", "载波包络相位", "阿秒瞬态吸收", "非线性光学", "面向阿秒物理的时变密度泛函理论技术综述：从气相到固体", "高次谐波产生"]
source_raw: ""
growth_stage: "mature"
confidence: 0.9
source_reliability: "reliable"
sources: ["{"title": "briefing-2026-08-02.md", "source_type": "briefing"}"]
updated_at: "2026-11-01T10:25:52Z"
settled_count: 44
aliases: ["rt-TDDFT", "real-time TDDFT", "TDDFT", "time-dependent density functional theory", "含时密度泛函", "实时含时密度泛函"]
---

<!-- methods-settle:v1 -->

## 原理

统一Hamiltonian框架的rt-TDDFT通过实时传播含时Kohn-Sham/TDSE方程追踪强场电子动力学，通道完备性要点依然成立——实时传播Kohn-Sham轨道直接给出含时宏观电流的傅里叶谱，带内与带间HHG发射通道同时天然包含而无需通道分离假设（rt-TDDFT第一性原理同时含带内与带间电流，全谱量化键长-截止能量关系，避免紧束缚/两带模型对能带结构的简化误差）；Floquet拓扑分支——TDDFT含时模拟在双色（ω–2ω）圆偏振强场下第一性原理重现光修饰能带结构与光电子谱，区分Floquet杂化隙与多光子边带贡献；交错磁自旋动力学分支——RT-TDDFT直接模拟线偏激光脉冲下RuO2飞秒自旋动力学，给出光致净磁化约0.2 μB/晶胞；二维全光磁控分支（简报级）——实时TDDFT直接给出强场下自旋/磁矩与光电流的逐时刻微观演化，作为二维材料面内光控磁态与全光磁控验证的第一性原理工具；频率混合谱学分支——多外场实时TDSE/TDDFT传播为非微扰区非线性光学提供不依赖微扰展开的模拟框架；磁-晶格动力学分支——非共线自旋rt-TDDFT耦合核运动同时演化电子与晶格自由度，把超快退磁拆分为电子贡献与声子-自旋耦合贡献两阶段（前20 fs电子驱动）；对称性验证分支——RT-TDDFT在保持规范与体系对称性的前提下数值验证选择定则、谐波偏振分布与二色信号，桥接对称性理论与实验谐波谱；Maxwell-TDDFT全极小耦合分支——时域麦克斯韦方程与KS-TDDFT双向自洽耦合传播，以全最小耦合形式实现超越偶极近似的光-物质第一性原理动力学（周期体系KS含时传播，octopus类实空间实现）；键长-截止能量分支——各向同性应变调制键长，7.5%键长压缩使固体HHG截止能量提升近三分之一，机制为带隙展宽诱导带间截止能量增强；周期体系基准与多尺度缺失环节分支——周期体系rt-TDDFT直接积分时变KS方程为硅等晶体强场电子动力学与HHG谱的第一性原理基准，单胞微观响应需与宏观相位匹配/传播耦合方能复现实验峰结构；动态U(t)分支——时间依赖DFT+U（RT-TDDFT+U）揭示强场动力学中在位Hubbard U随屏蔽电子演化，非平衡模拟需动态更新在位关联参数而非取固定U；拓扑相HHG对比分支——实空间网格、绝热LDA的实时TDDFT直接模拟强场驱动的有限长一维离子链，给出拓扑与平庸两相完整谐波谱与产率差异；DMFT关联核分支（简报级）——将DFT+DMFT的含频局域自能映射为时间非局域TDDFT交换关联核，使实时传播在强场动力学中包含电子关联重整，而无关联核的TDDFT实时传播（BaTiO3强场电流/偶极HHG谱）作为对照基准时不出现超谐波，表明超谐波为关联诱导，与库仑关联离共振增强约两个数量级的证据共同指向绝热平均场核对关联敏感谱特征的系统缺失；激子HHG谱学分支（简报级）——TDDFT+长程修正交换关联核在一维模型固体中同时演化强场能带动力学与电子-空穴相互作用，重现强束缚激子并观测其对HHG谱的调制；声子动力学-电声耦合分支（简报级）——real-time TDDFT从第一性原理同时演化电子态与强场响应，无先验模型地给出固体HHG谱及其时间演化，用以以HHG探测声子动力学与电子-声子耦合；各向异性泛函-含时杂化分支（简报级）——针对二维材料体系的各向异性泛函在正确带隙与交换的基础上做含时DFT光学响应，为非线性/强场模拟提供一致的含时DFT框架，与长程修正XC核、动态U(t)、DMFT时间非局域核并列构成修正半局域绝热核带隙/交换误差的候选XC基础路径；耗散-电声散射分支（简报级）——耗散型rt-TDDFT在标准相干rt-TDDFT传播中加入第一性原理碰撞积分（电子-声子散射），使真实晶体超快电子动力学模拟首次带上微观退相位与弛豫，为相干rt-TDDFT缺退相/弛豫的已知局限提供碰撞项补充路径（与动态U(t)、DMFT时间非局域核针对关联误差的修正方向互补，分别对应退相与关联两类平均场缺失）；泵浦-探测瞬态谱学分支（简报级）——RT-TDDFT在不引入唯象参数的前提下实时传播泵浦驱动的非平衡电子态，作为整套超快泵浦-探测瞬态谱计算的动力学内核，把统一框架适用域从强场谐波拓展到非平衡瞬态谱学；阿秒瞬态吸收分支（简报级）——TDDFT从头算模拟单层hBN的阿秒瞬态吸收谱，作为同时包含多体与局域场效应的阿秒时间分辨基准，与泵浦-探测瞬态谱分支共同把方法推向超快/阿秒瞬态谱学应用；多尺度传播耦合分支（本轮新增，简报级）——rt-TDDFT从头算求解强场下单胞内带内电流与带间极化，作为不含经验参数的微观谐波源项；TDDFT–Maxwell多尺度耦合把该微观电流源项逐薄片嵌入麦克斯韦传播方程并考虑局域场反馈，实现纳米-微米跨尺度自洽模拟，为单胞微观响应与宏观相位匹配/传播耦合间的缺失环节提供除全极小耦合Maxwell-TDDFT之外的另一条（2017年即有的）耦合传播实现路径

## 参数表

| 参数 | 数值 | 出处 |
| --- | --- | --- |
| ω 光子能量（实验基准） | 0.8 eV（1550 nm，213 fs FWHM） | paper:2024-2407.17917 |
| 2ω 光子能量（实验基准） | 1.6 eV（775 nm，110 fs FWHM） | paper:2024-2407.17917 |
| 重复率（实验基准） | 80 MHz | paper:2024-2407.17917 |
| 材料体系（Floquet分支实验对标） | 外延单层石墨烯/碳化硅 | paper:2024-2407.17917 |
| 库仑关联诱导的离共振HHG谱增强 | 约2个数量级（离共振条件下，含关联相对不含关联设置） | paper:2026-2603.19875-influence-of-coulomb-correlations-on-high-harmonic-generatio |
| 光致净磁化幅值（线偏激光脉冲下RuO2飞秒自旋动力学模拟） | 约0.2 μB/晶胞 | paper:2025-2502.01258-magnetizing-altermagnets-by-ultrafast-asymmetric-spin-dynami |
| 电子驱动退磁阶段时长（二维CrSBr磁-晶格动力学模拟） | 前20 fs | paper:2025-2506.05058-ultrafast-magneto-lattice-dynamics-in-two-dimensional-crsbr |
| 键长压缩幅度（HHG截止能量调控，各向同性应变） | 7.5% | paper:2025-2508.12563-enhancing-cutoff-energy-of-solid-high-harmonic-generation-fr |
| 键长压缩7.5%下HHG截止能量提升 | 近1/3（约三分之一） | paper:2025-2508.12563-enhancing-cutoff-energy-of-solid-high-harmonic-generation-fr |
| 驱动激光波长（键长-截止分支） | 3000 nm（0.60 eV） | paper:2025-2508.12563-enhancing-cutoff-energy-of-solid-high-harmonic-generation-fr |
| 驱动激光峰值强度（键长-截止分支） | 1.0 TW/cm²（真空取值，忽略表面反射，低于材料损伤阈值） | paper:2025-2508.12563-enhancing-cutoff-energy-of-solid-high-harmonic-generation-fr |
| 激光脉宽（键长-截止分支） | 20 fs（sine平方包络FWHM，无载波包络相位） | paper:2025-2508.12563-enhancing-cutoff-energy-of-solid-high-harmonic-generation-fr |

## 适用边界

多尺度传播耦合分支仅简报级（arXiv:1705.10707，该文已列代表作但本轮仅简报未回原文），'微观电流作为不含经验参数的谐波源项逐薄片嵌入麦克斯韦传播方程并考虑局域场反馈实现纳米-微米跨尺度自洽'未回原文核验，其薄片划分与局域场反馈迭代细节、单胞TDDFT所用规范/偶极近似层级、计算成本与可模拟厚度及向实验宏观传播谱（相位匹配/吸收/色散）定量对标的程度未核验，其与全极小耦合Maxwell-TDDFT（arXiv:2409.08959）在耦合方式（逐薄片传播嵌入 vs 双向全极小耦合自洽）上的分工与适用域划分未明，综述指认的单胞—实验缺失环节由此新增一条2017年即有的候选实现（与全极小耦合方案并列，两者成本/规模/宏观外推均未核验）；其余边界保留：二维全光磁控分支仅简报级（arXiv:2512.14328），'强场下自旋/磁矩与光电流的逐时刻微观演化作为全光磁控验证的第一性原理工具'未回原文核验，其具体二维材料体系、面内光控磁态的场强/偏振/脉冲构型、磁态与光电流的判据定义及向全光磁控实验谱/磁控效率定量的外推未明，且继承相干传播缺退相与XC核关联/激子误差；其余边界保留：泵浦-探测瞬态谱学分支仅简报级（arXiv:2509.07612），'不引入唯象参数的实时传播作为整套瞬态谱计算动力学内核'未回原文核验，其泵浦-探测脉冲构型、瞬态响应提取方式、非平衡载流子退相/弛豫处理（相干传播本身缺退相，与耗散碰撞项分支的组合未明）及向具体泵浦-探测实验谱定量的外推未核验；阿秒瞬态吸收分支仅简报级（arXiv:2505.10813），仅在单层hBN单一体系确证，'包含多体与局域场效应的基准'地位依赖所用XC核对关联/激子误差的处理程度（绝热半局域核的系统缺失依然存在），向其他二维材料、更强泵浦及含核运动情形外推未核验；其余边界保留：耗散-电声散射分支仅简报级（arXiv:2607.17265），'碰撞积分使真实晶体超快电子动力学模拟首次带上微观退相位与弛豫'的领先性主张与碰撞积分的第一性原理构造细节（电子-声子矩阵元等级、Markov/记忆效应与密度泛函误差的耦合处理）未回原文核验，其计算成本、数值稳定性（耗散项与酉 KS 传播的耦合方式）及与 Ehrenfest 核运动/磁-晶格分支等相干方案的组合相容性未明，且仅针对电子-声子退相/弛豫、不解决绝热核关联与激子误差；其余边界保留：各向异性泛函-含时杂化分支仅简报级（arXiv:2504.01684），'正确带隙与交换基础上的一致含时DFT框架'仅在二维材料体系光学响应层面提出，其向强场非线性/HHG实时传播的实现细节、计算成本与定量外推未核验（但为PBE等半局域绝热核低估带隙的已知局限提供各向异性泛函/含时杂化这一候选XC修正路径，与长程修正XC核、动态U(t)、DMFT时间非局域核互补而组合相容性未明）；其余边界保留：DMFT关联核分支仅简报级（PhysRevB.110.205136），仅在BaTiO3体系与DMFT含频局域自能映射时间非局域XC核的框架下确证，超谐波为关联诱导意味着常规绝热/无关联XC核的rt-TDDFT原则上不能复现此类关联诱导谱特征，该映射的时间非局域核实现成本、收敛性与向其他材料/更强场极限外推未核验；Floquet TI分支仅在石墨烯单一材料、0.8/1.6 eV双色圆偏振实验条件下确证，其判据精度依赖绝热交换关联近似在Floquet态含时微扰谱中的可靠性，向其他材料、强场极限、亚周期分辨量与含关联/退相效应外推未明（新耗散分支为该退相缺口的候选补充但未核验）；通道完备性要点仅简报级（arXiv:2008.07131，由2508.12563回原文间接支撑），'无需通道分离假设'意味着谱中带内/带间贡献天然混合、逐谐波通道归因仍需额外分解分析；交错磁自旋动力学分支仅简报级（arXiv:2502.01258），仅在RuO2、线偏激光脉冲条件下确证，向其他交错磁体、圆/椭圆偏振场及更强场极限外推未明；频率混合谱学分支仅简报级（arXiv:2503.07095），仅在两束不同频率外场双场驱动条件下确证，向三场及以上多场混频与更强场极限外推未明；磁-晶格动力学分支仅简报级（arXiv:2506.05058），仅在二维CrSBr、非共线自旋与经典核运动（Ehrenfest类）条件下确证，其Ehrenfest类核运动本身缺退相，向更长时标晶格热化/退相过程外推未明（与耗散碰撞项分支的组合未明）；对称性验证分支仅简报级（arXiv:2503.19433），数值验证精度依赖规范处理与体系对称性保持的实现细节，向对称性破缺体系与更强场极限外推未明（未回原文核验）；Maxwell-TDDFT全极小耦合分支仅简报级（arXiv:2409.08959），其计算成本、体系规模与向实验可对比宏观传播的外推边界未核验；键长-截止分支已回原文（arXiv:2508.12563），仅在体Si与立方相AlAs、3000 nm（0.60 eV）、1.0 TW/cm²、[111]偏振、20 fs脉宽条件下确证，PBE绝热泛函低估带隙（自相互作用与激子效应未含）、忽略自旋、晶格/杂质散射退相、载流子寿命、自聚焦与传播效应，'材料无关'的带隙展宽机制仅在两种闪锌矿原型材料验证，向其他晶系、强应变极限与更短波长驱动外推未明；综述证据（arXiv:2505.09387）指认单胞rt-TDDFT微观响应与实验峰结构间的缺失环节为宏观相位匹配/传播耦合，即单胞级谱不能直接对标实验峰结构，全极小耦合Maxwell-TDDFT与逐薄片TDDFT–Maxwell多尺度传播（arXiv:1705.10707，简报级）为该方向的两条候选实现但其成本/规模/宏观外推未核验；动态U(t)分支仅简报级（arXiv:2604.06927），U随屏蔽电子演化、非平衡模拟需动态更新在位关联参数的结论仅在方法示意层面提出，动态U(t)方案的计算成本、收敛性与向具体材料定量的外推未核验，且DFT+U在位修正仍是静态泛函误差的局部修补而非系统关联处理；拓扑相HHG对比分支仅简报级（arXiv:1711.05783），仅在有限长一维离子链模型体系、实空间网格与绝热LDA近似下确证，绝热LDA缺关联/退相，一维模型体系向真实三维拓扑材料（如Bi2Se3等）的拓扑/平庸产率差异定量外推未核验；激子HHG谱学分支仅简报级（arXiv:2104.07366），仅在一维模型固体与长程修正交换关联核下确证，强束缚激子对HHG调制的定量结论向真实三维激子材料外推未核验，长程修正核的计算成本、收敛性及与其他含关联方案（DMFT时间非局域核、动态U(t)）的组合/相容性未明；声子动力学-电声耦合分支仅简报级（arXiv:2304.09459），以无先验模型HHG谱及其时间演化探测声子动力学与电声耦合的结论未回原文核验，其体系、外场参数、声子模式分辨与核运动处理细节及向定量电声耦合参数提取的外推未明；其余边界保留（绝热平均场缺关联/退相与激子效应——针对关联/带隙误差有动态U(t)、DMFT映射时间非局域XC核、长程修正XC核与各向异性泛函/含时杂化四条候选XC改进路径，针对退相/弛豫有耗散碰撞项分支一条候选路径，五者均未核验且相互组合相容性未明，新瞬态谱学两分支与二维全光磁控分支同样继承相干传播缺退相与XC核关联/激子误差并继承上述修正路径的未定组合关系，多尺度传播耦合分支的单胞级TDDFT亦继承相干传播缺退相与XC核误差、X射线波段需全极小耦合速度规范——现有全极小耦合Maxwell-TDDFT简报级实现支撑但未核验、态密度路线依赖Floquet周期驱动与10–15光周期假设、核量子效应一/三维差异、缺陷/掺杂/异质界面等简报级分支泛函与外场参数未核验）

## 代表作

- arXiv:2407.17917
- arXiv:2508.00610
- arXiv:2606.10701
- arXiv:1908.10941
- arXiv:1705.10707
- arXiv:2609.16441
- arXiv:2609.11138
- arXiv:2502.01258

## 证据日志

- 2026-10-17｜r77｜仅简报｜[paper:2026-2610.19967-high-harmonic-generation-probes-quantum-nuclear-fl] 核快照系综上的实时 TDDFT 谱计算与系综平均：对每个构型计算 HHG 再非相干平均，建立“氢键几何分布→谐波谱”的定量映射。
- 2026-10-17｜r77｜仅简报｜[paper:2026-2603.19875-influence-of-coulomb-correlations-on-high-harmonic-generatio] 实时含时密度泛函理论：在含与不含库仑关联两种设置下实时传播，直接量化关联对HHG谱的影响（离共振下约两个数量级增强）。
- 2026-10-17｜r80｜仅简报｜[paper:2025-2402.16501-beyond-electric-dipole-treatment-of-light-matter-interaction] 实时含时密度泛函理论（real-time TDDFT，从头算实时传播）：在完整最小耦合哈密顿量下求解强场固体动力学，直接给出包含横向分量的偏振分辨谐波谱。
- 2026-10-17｜r80｜仅简报｜[paper:2024-2408.04690-the-attoscience-of-strong-field-driven-solids] 含时密度泛函理论（TDDFT）：在第一性原理层面对SBE结果及多体/关联效应进行校验，支撑理论-实验定量比对。
- 2026-10-17｜r81｜仅简报｜[paper:2026-2608.21493-all-optical-control-of-interfacial-polarization-in-mos2wse2] 实时含时密度泛函理论（RT-TDDFT）：直接模拟强场下异质双层的含时偶极与层间电荷转移动力学，预言脉冲后持久面外极化。
- 2026-10-18｜r82｜回原文｜[paper:2024-2407.17917-optical-control-of-electrons-in-a-floquet-topological-insula] TDDFT含时密度泛函模拟：第一性原理重现光修饰能带与光电子谱，区分Floquet杂化隙与多光子边带的贡献
- 2026-10-23｜r87｜仅简报｜[paper:2020-2008.07131-a-real-time-tddft-study-of-femtosecond-laser-driven-monolaye] 实时TDDFT（rt-TDDFT）传播Kohn-Sham轨道：直接给出含时宏观电流的傅里叶谱，同时包含带内与带间HHG通道而无需通道分离假设。
- 2026-10-23｜r88｜仅简报｜[paper:2025-2502.01258-magnetizing-altermagnets-by-ultrafast-asymmetric-spin-dynami] 实时含时密度泛函理论（RT-TDDFT）：直接模拟线偏激光脉冲下RuO2的飞秒级自旋动力学，给出光致净磁化随时间的完整演化与幅值（约0.2 μB/晶胞）。
- 2026-10-24｜r89｜仅简报｜[paper:2025-2503.07095-a-real-time-approach-to-frequency-mixing-spectroscopies-appl] 多外场实时TDSE/TDDFT传播：以两束不同频率外场直接驱动时域演化，为非微扰区非线性光学提供了不依赖微扰展开的模拟框架。
- 2026-10-24｜r90｜仅简报｜[paper:2025-2506.05058-ultrafast-magneto-lattice-dynamics-in-two-dimensional-crsbr] 实时含时密度泛函理论（rt-TDDFT，非共线自旋）：给出时间分辨的磁矩与电子态演化，识别出前20 fs电子驱动退磁阶段的微观来源。
- 2026-10-24｜r90｜仅简报｜[paper:2025-2506.05058-ultrafast-magneto-lattice-dynamics-in-two-dimensional-crsbr] 电子-离子耦合实时动力学（rt-TDDFT + 核运动）：同时演化电子与晶格自由度，从而把退磁拆分为电子贡献与声子-自旋耦合贡献两个阶段。
- 2026-10-24｜r91｜仅简报｜[paper:2024-2409.08959-full-minimal-coupling-maxwell-tddft-an-ab-initio-framework-f] Maxwell-TDDFT 自洽耦合传播：时域麦克斯韦方程与 KS-TDDFT 双向耦合，首次以全最小耦合形式实现超越偶极的光-物质第一性原理动力学。
- 2026-10-24｜r91｜仅简报｜[paper:2024-2409.08959-full-minimal-coupling-maxwell-tddft-an-ab-initio-framework-f] 周期体系 KS 含时传播（octopus 类实空间 TDDFT）：为固体强场响应提供可与解析模型对标的数值实现基础。
- 2026-10-24｜r91｜仅简报｜[paper:2025-2503.19433-lights-symmetry-asymmetry-and-their-role-in-nonlinear-optics] 实时含时密度泛函理论（RT-TDDFT）模拟：在保持规范与体系对称性的前提下数值验证选择定则、谐波偏振分布与二色信号，桥接对称性理论与实验谐波谱。
- 2026-10-24｜r91｜回原文｜[paper:2025-2508.12563-enhancing-cutoff-energy-of-solid-high-harmonic-generation-fr] 实时含时密度泛函理论（rt-TDDFT）：第一性原理同时包含带内与带间电流，全谱量化键长—截止能量关系，避免紧束缚/两带模型对能带结构的简化误差。
- 2026-10-24｜r92｜仅简报｜[paper:2026-2604.06927-development-of-ab-initio-hubbard-parameter-calculation-schem] 时间依赖DFT+U（RT-TDDFT+U, U(t)）：揭示强场动力学中U随屏蔽电子演化，提示非平衡模拟需动态更新在位关联参数。
- 2026-10-24｜r92｜仅简报｜[paper:2025-2505.09387-technical-review-time-dependent-density-functional-theory-fo] 实时含时密度泛函理论（real-time TDDFT）：周期体系下直接积分时变Kohn-Sham方程，给出硅等晶体强场电子动力学与HHG谱的第一性原理基准。
- 2026-10-24｜r92｜仅简报｜[paper:2025-2505.09387-technical-review-time-dependent-density-functional-theory-fo] Maxwell-TDDFT多尺度传播耦合：本文指出的缺失环节：单胞微观响应需与宏观相位匹配/传播耦合才能复现实验峰结构，指明多尺度建模方向。
- 2026-10-24｜r94｜仅简报｜[paper:2018-1711.05783-high-harmonic-generation-in-solids-with-and-without-topologi] 实时 TDDFT（实空间网格、绝热 LDA）：直接模拟强场驱动的有限长一维离子链，给出拓扑/平庸两相的完整谐波谱与产率差异。
- 2026-10-25｜r95｜仅简报｜[paper:2024-PhysRevB.110.205136-correlation-induced-generation-of-superharmonics-in-the-high] TDDFT实时传播（固体HHG模拟）：实时演化强场驱动下BaTiO3的电流/偶极得到HHG谱，作为无关联核时的对照基准（此时不出现超谐波）。
- 2026-10-25｜r95｜仅简报｜[paper:2024-PhysRevB.110.205136-correlation-induced-generation-of-superharmonics-in-the-high] DMFT自能导出的TDDFT交换关联核（DFT+DMFT→TDDFT映射）：将动力学平均场的含频局域自能映射为时间非局域XC核，使TDDFT在强场动力学中包含电子关联重整——本文核心技术。
- 2026-10-25｜r96｜仅简报｜[paper:2024-2104.07366-high-harmonic-spectroscopy-of-strongly-bound-excitons-in-sol] 含时密度泛函理论（TDDFT + 长程修正交换关联核）：在一维模型固体中同时演化强场能带动力学与电子-空穴相互作用，是重现强束缚激子并观测其对 HHG 调制的关键工具。
- 2026-10-25｜r97｜仅简报｜[paper:2023-2304.09459-probing-phonon-dynamics-and-electron-phonon-coupling-by-high] 实时含时密度泛函理论（real-time TDDFT）：从第一性原理同时演化电子态与强场响应，无先验模型地给出固体HHG谱及其时间演化。
- 2026-10-25｜r99｜仅简报｜[paper:2025-2504.01684-an-anisotropic-functional-for-two-dimensional-material-syste] TDDFT光学/含时杂化计算：在正确带隙与交换基础上做含时DFT光学响应，为非线性/强场模拟提供一致框架。
- 2026-10-30｜r100｜仅简报｜[paper:2026-2607.17265-first-principles-electron-phonon-scattering-in-real-time-tdd] 耗散型 rt-TDDFT（含碰撞项的实时 TDDFT）：在标准相干 rt-TDDFT 中加入第一性原理碰撞积分，使真实晶体超快电子动力学模拟首次带上微观退相位与弛豫
- 2026-10-31｜r105｜仅简报｜[paper:2025-2509.07612-first-principles-approach-to-ultrafast-pump-probe-spectrosco] 实时含时密度泛函理论（RT-TDDFT）：在不引入唯象参数的前提下实时传播泵浦驱动的非平衡电子态，是整套瞬态谱计算的动力学内核。
- 2026-10-31｜r105｜仅简报｜[paper:2025-2505.10813-attosecond-transient-absorption-spectroscopy-in-monolayer-he] 含时密度泛函理论（TDDFT）：从头算模拟单层hBN的阿秒瞬态吸收谱，作为包含多体与局域场效应的基准。
- 2026-10-31｜r106｜仅简报｜[paper:2025-2512.14328-in-plane-optically-tunable-magnetic-states-in-2d-materials-v] 实时含时密度泛函理论（real-time TDDFT）：直接给出强场下自旋/磁矩与光电流的逐时刻微观演化，是全光磁控验证的第一性原理工具。
- 2026-11-01｜r112｜仅简报｜[paper:2017-1705.10707-ab-initio-multi-scale-simulation-of-high-harmonic-generation] 实时 TDDFT（含时密度泛函理论）：从头算求解强场下单胞内带内电流与带间极化，提供不含经验参数的微观谐波源项。
- 2026-11-01｜r112｜仅简报｜[paper:2017-1705.10707-ab-initio-multi-scale-simulation-of-high-harmonic-generation] TDDFT–Maxwell 多尺度耦合传播：将微观电流作为源项逐薄片嵌入麦克斯韦传播方程并考虑局域场反馈，实现纳米-微米跨尺度自洽模拟。

<!-- /methods-settle:v1 -->

在同一综述中统一1c / 2c amfX2C / 4c Dirac-Coulomb三种Hamiltonian处理瞬态吸收(TAS)与瞬态圆二色性(TCD)

<!-- linsai-wikilinks -->
## 关联概念

- [[1711.05783]]
- [[1809.06264]]
- [[2024）]]
- [[2025-2502.01258-magnetizing-altermagnets-by-ultrafast-asymmetric-spin-dynami]]
- [[2025-2508_12563-enhancing-cutoff-energy-of-solid-high-harmonic-generation-fr]]
- [[2025-2512_01712-effects-of-zero-point-motion-in-the-high-harmonic-generation]]
- [[2026-2604_25483-probing-sliding-ferroelectricity-in-bilayer-t-_-ma]]
- [[2109.07693]]
- [[2304.09459]]
- [[2307.14090]]
- [[2401.09884]]
- [[2401.12929]]
- [[2407.16350]]
- [[2407.17917]]
- [[2505.09387]]
- [[2505.19894]]
- [[2508.12563]]
- [[2510.15207]]
- [[2512.01712]]
- [[2603.05346]]
- [[2603.19875]]
- [[2604.25483]]
- [[2607.17265]]
- [[2610.19967]]
- [[66]]
- [[Berry]]
- [[Berry曲率]]
- [[CrSb]]
- [[Floss et al. 2021: Si与金刚石在近/中红外驱动下的高次谐波产生（TDDFT研究）]]
- [[HHG in solids with and without topological edge states — Bauer & Hansen (2018)]]
- [[Han]]
- [[Many-body enhancement of high-harmonic generation in monolayer MoS2]]
- [[Nature 626]]
- [[PLAN]]
- [[Probing Phonon Dynamics and Electron-Phonon Coupling by High Harmonic Generation in Solids]]
- [[TDDFT]]
- [[TDSE]]
- [[Unveiling the Role of Electron-Phonon Scattering in Dephasing High-Order Harmonics in Solids]]
- [[dmft]]
- [[nonlinear-optics]]
- [[pump-probe]]
- [[含时密度泛函]]
- [[圆二色性]]
- [[实时含时密度泛函理论]]
- [[库仑关联对单层TMDC高次谐波生成的影响]]
- [[强场驱动]]
- [[拓扑绝缘体]]
- [[施主掺杂带隙材料中的高次谐波增强]]
- [[时变密度泛函理论]]
- [[液态水中的高次谐波生成探测核量子涨落]]
- [[激光驱动晶体中 interband Berry 相位的实验观测（Uzan-Narovlansky et al.]]
- [[相位匹配]]
- [[谷极化]]
- [[载波包络相位]]
- [[阿秒瞬态吸收]]
- [[非线性光学]]
- [[面向阿秒物理的时变密度泛函理论技术综述：从气相到固体]]
- [[高次谐波产生]]
<!-- /linsai-wikilinks -->

---


title: "2025-2507_15853-optimized-fabrication-procedure-for-high-quality-graphene-ba"
type: "papers"
created: "2026-08-29T11:18:36Z"
updated: "2026-09-26T04:58:53Z"
tags: []
related: ["强场超快"]
source_raw: "2025-2507.15853-optimized-fabrication-procedure-for-high-quality-graphene-ba.md"
auto_grown: true
review_status: "pending"
growth_stage: "seedling"
has_fulltext: true
confidence: 0.5
digest_level: "fulltext"


---

• # Optimized Fabrication Procedure for High-Quality Graphene-based Moiré Superlattice Devices：石墨烯莫尔超晶格器件高均匀性扭转角制备优化方案

  ## 林赛的理解
  这项工作不是一篇提出新物理的论文，而是麻省理工 Jarillo-Herrero 组把“如何稳定做出高质量 tBLM/TBG 器件”的 tacit knowledge 显式写成 protocol。对我组的意义在于：强场超快光学实验对莫尔样品的要求和电输运不同——我们需要**大面积均匀、无气泡、少褶皱、 twist angle 空间涨落尽可能小**的 hBN 包封堆栈，否则强场驱动 HHG/阿秒发光会被局部无序平均掉，量子几何信号也会被杂散应变掩盖。这篇 protocol 给出的 submicron 速度拾取、激光切割分离、室温扭叠、无气泡底栅和 AFM tip-cleaning，正是把电输运级器件工艺迁移到强场光学探针样品上的工艺基础。特别值得借鉴的是：他们用 2 μrad 分辨率旋转台在 ±1.13° 目标角叠第二层，最终成品约 1.06°；这种“目标角要比魔角略大 ~0.05°”的经验，对我们设计魔角双层/三层石墨烯强场实验的初始样品参数有直接参考价值。

  ## 研究问题
  如何系统优化石墨烯基莫尔超晶格器件的干法转移工艺，以在魔角区间（1°~1.2°）实现高均匀、低无序、目标 twist angle 可控的器件？核心是要抑制 fabrication 过程中引入的 heterostrain、twist angle disorder 与 lattice/angle relaxation，从而提高器件成功率与可重复性。

  ## 研究背景
  自魔角双层石墨烯（MATBG）中发现关联绝缘态与超导以来，扭转石墨烯莫尔体系成为强关联与拓扑交汇的平台，陆续报道了非常规超导、向列相、轨道铁磁、反常霍尔等涌现现象。这些物态高度依赖小扭角（魔角约 1.08°），而扭角并非热力学基态，制造过程中极易引入应变、扭角无序和晶格弛豫，导致样品质量参差、实验结果难以复现。现有 dry transfer 技术虽已成熟，但缺乏把“经验参数”固化为可重复 protocol 的系统性方案。本文即基于改良干法转移，给出从 exfoliation、flake 筛选、PC/PDMS 印章制作、激光切割、扭叠到封装的全流程优化。

  ## 研究方法
  - **材料体系**：机械剥离石墨烯与 hBN，Si/SiO₂（285 nm SiO₂）衬底；PC/PDMS 印章；Cr/Au 一维边接触。
  - ** exfoliation 条件**：石墨烯在 250 °C 热剥离；hBN 在 160 °C 加热 2 min，随后 350 °C、10 h、 forming gas（50% H₂–50% Ar）退火去残胶。
  - **印章制备**：PDMS 基材与固化剂按 10:1 质量比混合，厚度 1–2 mm；6% w/w 聚碳酸酯（PC）氯仿溶液制备 PC 薄膜。
  - **激光切割**：集成超连续激光，切割功率 60 mW–150 mW（分束器前测量），把石墨烯切割成至少 20 µm × 30 µm 的独立小片，便于 hBN 直边对准并隔离裂纹/褶皱区。
  - **转移台**：定制六自由度转移台，含 2×/10×/50× 长工作距物镜、CMOS 相机；直驱旋转台实现 360° 连续旋转、2 μrad 角分辨率、带水冷和真空吸附；XYZ 微位移台 + 两个测角仪调节印章倾角。
  - **关键工艺参数**：
    - 顶 hBN 拾取：Stage 50 °C 预接触，逐步升温至 60–120 °C，拾取速度最后降至 2 µm/s；上限 120 °C 防止 PC 膜脱离 PDMS。
    - 石墨烯莫尔扭叠：室温下进行；机械法最终 engage 速度 0.02 µm/s；若 Z 轴存在 hysteresis，改用直流加热法，温升 0.5–1 °C/min；拾取速度 0.02 µm/s；目标角通常比魔角略大 ~0.05°，即 MATBG 目标 ±1.13°。
    - 封装：160 °C（高于 PC 玻璃化转变温度 ~147 °C）热释放，底栅 Ti/PdAu 金属指预先图案化。
    - 底栅清洁：AFM tapping mode 选定无气泡区域后，用同一 tip 以 contact mode、512 lines/scan、法向力几十 nN、速度约 20 µm/s 进行 tip-cleaning，去除聚合物残留。
  - **器件完成**：EBL + RIE（CHF₃/O₂）定义 Hall bar 与边接触。

  ## 主要发现与核心结论
  - 通过严格控制位置、角度与温度，所得 MATBG 器件表现出高均匀性与目标扭角：典型器件的 Landau fan 显示四重简并的平带填充因子 ν = 4n/nₛ，其中 nₛ = 8θ²/(√3 a²)，a = 0.246 nm；由 superlattice gap 对应的载流子密度估算全局扭角约为 **1.06°**。
  - 另一类似扭角（**1.05°**）器件在空穴掺杂超导区出现两个超导穹顶，最优临界温度 **T_c ≈ 1.7 K**。
  - 对 14 个 MATBG 器件的统计表明，T_c 峰值位于 **1.08°**，与 TBG 理论魔角相符；但同一扭角下的 T_c 也受器件质量显著影响，两个近魔角无序器件（M3、M8）的 T_c 明显压低，凸显了优化制备协议的必要性。
  - 最终成品扭角通常比转移时设定目标角小约 **0.05°**，因此 protocol 把目标角设为 **±1.13°** 以补偿该偏差。
  - 关键成功因素包括：严格的 flake 筛选、无气泡预清洁底栅、石墨烯激光消融、以及室温下以亚微米速度平滑拾取预切割石墨烯片。

  ## 潜在研究方向
  - **工艺-无序-物态映射**：把该 protocol 中各参数（拾取速度、温度、激光功率 60–150 mW、扭角目标偏移 ~0.05°）与局部 twist angle 涨落、heterostrain、气泡密度做定量关联，建立质量预测模型。
  - **大尺度均匀性提升**：当前 protocol 聚焦电输运级小 Hall bar；对强场光学需更大光学通光区，需扩展无气泡区域尺寸，并发展非接触式扭角全场表征（如近场光学、Raman mapping）。
  - **扭角热稳定性**：封装热释放 160 °C 及后续退火是否引起扭角弛豫，对在强场泵浦下样品的温升与应力演化有重要意义。
  - **与强场/阿秒探针集成**：hBN 包封后上表面光学访问受限，如何设计透明栅极或背入射几何，实现少周期中红外/THz 泵浦 + 高次谐波/阿秒探测。
  - **自动化与机器学习**：把 Inkscape 对准、wavefront 平行度判断、接触点识别等步骤自动化，减少人工差异，提高魔角样品产率。
  - **向更多层/更多转角体系迁移**：trilayer、helical trilayer、moiré quasicrystal 等多转角结构的 transfer 参数仍缺乏系统优化。

  ## 与林赛研究的关联
  - **HHG 与阿秒尺度量子几何**：强场驱动下莫尔平带的 HHG 产率对 local twist angle 和应变极为敏感。该 protocol 提供低无序、扭角空间均匀（全局约 1.06°、目标 ±1.13°）的样品基础，可让我们把 HHG 测量与电输运 Landau fan 中的填充因子 ν 精确对应，提取量子几何贡献。
  - **强场驱动莫尔超晶格**：要观察交变磁（altermagnetism）、轨道磁性、向列相等物态在强场下的非线性光学响应，需要大面积、无气泡的 hBN/石墨烯/hBN 三明治，并保留顶栅/底栅电学调控能力。本文的 PC/PDMS 拾取与无气泡底栅工艺正是先决条件。
  - **莫尔 + 量子几何接口**：平带附近 Berry 曲率与量子度规可通过强场非线性光学读取，但任何 local strain 都会引入赝规范场。protocol 中 AFM tip-cleaning 与室温慢速扭叠旨在最小化这种无序，提高量子几何信号的可信度。
  - **样品制备-实验设计闭环**：目标角 ±1.13° 最终收敛到 ~1.06°–1.08° 的经验，可直接纳入我们“general-moire-strong-field-probe”课题的样品委托单；同时其低 T_c（~1.7 K）提醒我们强场实验需在低温下进行，或选择更高 T_c 的 tTLG 体系。

  ## 来源
  - 蒸馏自全文（deep-read）

<!-- linsai-wikilinks -->
## 关联概念

- [[强场超快]]
<!-- /linsai-wikilinks -->

---
title: "2025-s41524-025-01715-1-technical-review-time-dependent-density-functional-theory-fo"
type: "papers"
created: "2026-09-25T15:57:52Z"
growth_stage: "seedling"
source_raw: "2025-s41524-025-01715-1-technical-review-time-dependent-density-functional-theory-fo.md"
digest_level: "abstract"
related: []
---

• ---
  title: "TDDFT 用于阿秒物理：从气相到固体的技术综述（Sato, Hübener, De Giovannini, Rubio, 2025）"
  type: papers
  created: "2026-09-25T15:57:13Z"
  updated: "2026-09-25T15:57:13Z"
  tags: ["TDDFT", "阿秒物理", "固体高次谐波", "第一性原理计算", "瞬态光学性质", "RABBIT"]
  related: ["固体HHG", "含时密度泛函理论", "强场超快过程", "第一性原理模拟"]
  source_raw: "2025-s41524-025-01715-1-technical-review-time-dependent-density-functional-theory-fo.md"
  growth_stage: "growing"
  confidence: 0.5
  auto_grown: true
  review_status: "pending"
  ---

  # TDDFT 用于阿秒物理：从气相到固体的技术综述（Sato, Hübener, De Giovannini, Rubio, 2025）

  ## 林赛的理解

  这是一篇方法学综述，作者阵容本身就是信号：Sato、Hübener、De Giovannini、Rubio 是固体 TDDFT 与强场模拟方向的核心作者群。综述把 TDDFT 作为贯穿气相与固体的统一计算框架来讨论，覆盖 RABBIT 测量分析、瞬态光学性质、固体 HHG 第一性原理模拟三条线。对我们组的直接价值在于：它是评估"固体 HHG 模拟该用哪套含时方法"的入口文献，也提示了从气相直觉（三步模型、半经典轨道）迁移到固体（布洛赫电子、能带间/内带贡献纠缠）时 TDDFT 扮演的角色与代价。

  需要明确：当前手头只有题录级信息（摘要为空、无全文），具体方程、数值基准、计算成本对比都未掌握。下面的笔记以"这篇综述大概覆盖什么、我们为什么要读全文"为主，所有定量结论待读全文后回填。

  ## 核心要点

  - **定位**：TDDFT 在阿秒物理中的应用综述，统一处理气相到固体两个体系。
  - **覆盖的物理场景**：
    - RABBIT（reconstruction of attosecond beating by interference of two-photon transitions）类测量的理论分析；
    - 阿秒时间分辨的瞬态光学性质（强场或泵浦驱动下的含时响应）；
    - 固体 HHG 的第一性原理含时模拟。
  - **方法主线**：以 TDDFT（含时 Kohn–Sham 方程）为核心计算框架，相比多体含时方法（如 BSE 实时演化、TDHF）主打可扩展性，代价是交换关联近似的精度问题。
  - 注意：以上为基于标题与一句话摘要的推断框架，综述实际章节结构、是否包含 Octopus/ELK/SALMON 等代码实操建议、是否给出气相-固体对比基准，需读全文确认。

  ## 实验/研究关联

  - **固体 HHG 课题**：我们的强场超快主线直接对口综述的固体 HHG 第一性原理部分。可用来对照我们目前对 HHG 谱的解释依赖哪些近似（例如是否用到实空间传播 TDDFT、是否处理电子-声子/退相干）。
  - **与 transient quantum phase 课题**：RABBIT 与瞬态光学性质部分涉及相位分辨的含时响应，可能为"瞬态量子相的光学读出"提供方法论参照。
  - **被引关系**：该文献已被 key-transient-quantum-phase-optical 课题使用，精读后可反向充实该课题的方法学论证。
  - **实操价值**：若综述给出开源代码与工作流，可作为我们组搭建固体 HHG 计算管线的起点，避免重复踩坑。

  ## 开放问题

  - 综述对 TDDFT 在固体 HHG 中的已知缺陷（交换关联近似的自相互作用误差、带隙低估对谐波位置的影响、退相干机制的唯象处理）给出何种评价？这决定我们能否直接依赖其结论。
  - 是否给出气相 vs 固体的定量基准对比（如同一脉冲参数下的谱形、截止位置）？
  - 对 RABBIT/瞬态吸收类实验，TDDFT 与更简单模型（SFA、半导体布洛赫方程）各自的适用边界如何划分？
  - 计算成本：固体体系实空间 TDDFT 的体系规模与传播时长极限在哪？对我们硬件条件是否现实？
  - 待办：获取全文（当前 has_pdf=false，未入库 PDF），按章节精读并回填本节。

  ## 来源
  - 原始材料：2025-s41524-025-01715-1-technical-review-time-dependent-density-functional-theory-fo.md
  - 蒸馏时间：2026-09-25T15:57:13Z

<!-- linsai-wikilinks -->
## 关联概念

_暂无关联概念_
<!-- /linsai-wikilinks -->

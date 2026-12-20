---
title: "2025-2506.10336-field-free-perpendicular-magnetization-switching-by-altermag"
type: "papers"
created: "2026-11-01T08:10:24Z"
updated: "2026-12-10T17:46:49Z"
tags: []
related: ["altermagnet", "anomalous-spin-hall-effect", "boltzmann-transport-equation", "density-functional-theory", "field-free-switching", "perpendicular-magnetic-anisotropy", "spin-hall-effect", "spin-splitting", "symmetry-analysis", "交变磁体", "共线自旋流", "强场超快", "自旋劈裂"]
source_raw: "2025-2506.10336-field-free-perpendicular-magnetization-switching-by-altermag.md"
growth_stage: "growing"
confidence: 0.5
digest_level: "fulltext"
read_status: "skimmed"
---

# Field-free perpendicular magnetization switching by altermagnet with collinear spin current

  ## 研究问题（Research Question）

  如何高效产生[[共线自旋流]]（collinear spin current, CSC）——即自旋极化方向与传播方向均垂直于驱动电荷电流的自旋流——以实现高密度磁存储中垂直磁各向异性（[[perpendicular-magnetic-anisotropy|PMA]]）体系的无场垂直磁化翻转？该问题对[[altermagnet|交变磁体]]自旋电子器件走向实用化是关键瓶颈。

  ## 背景（Background）

  CSC 是高效操控垂直磁化方向的理想载体，但其高效产生一直缺乏可行方案。常规[[spin-hall-effect|自旋霍尔效应]]产生的自旋流极化方向受限于对称性，难以同时满足"垂直于电流且垂直于磁化"的几何要求；[[anomalous-spin-hall-effect|反常自旋霍尔效应]]的自旋霍尔角通常小于 0.1，效率不足以支撑实用化器件。

  ## 方法（Data & Method）

  基于[[symmetry-analysis|对称性分析]]提出物理机制：当电荷电流沿特定晶向时，[[spin-splitting|自旋劈裂]]依赖的对称性破缺可使[[altermagnet|交变磁体]]有效产生 CSC。以[[density-functional-theory|密度泛函理论]]（DFT）与[[boltzmann-transport-equation|玻尔兹曼输运方程]]（BTE）计算验证，材料体系涵盖 RuO2、Mn5Si3、KRu4O8、CuF2 四种交变磁体。引入"自旋劈裂角"（spin-splitting angle）作为量化 CSC 产生效率的物理量。

  ## 发现（Findings）

  - 上述四种交变磁体在特定晶向的电荷电流下均产生异常大的 CSC。
  - 自旋劈裂角范围为 0.24 至 0.57，显著大于反常自旋霍尔效应中通常小于 0.1 的自旋霍尔角——效率提升至少 2 倍以上量级。
  - 结果为[[field-free-switching|无场磁化翻转]]提供了有效的自旋流操控途径，对交变磁体自旋电子器件（如垂直磁存储）的研制有直接价值。

  ## 开放方向（Open Questions）

  - 本工作为理论预言，实验上能否在真实薄膜/器件中观测到同等量级的自旋劈裂角尚需验证。
  - 自旋劈裂角对晶向的高度依赖意味着器件取向工程不可回避，最优晶向的选取需结合具体材料生长条件。
  - 与现有 PPA 存储架构的集成路径、室温稳定性及耐久性问题未在摘要层面涉及。


## 研究方法（方法卡）
<!-- methods-backfill:v1 -->
**方法**：对称性分析 + DFT/BTE 计算交变磁体共线自旋流产生效率（自旋劈裂角，四材料体系）

**原理**：基于对称性分析提出机制：电荷电流沿特定晶向时，自旋劈裂依赖的对称性破缺使交变磁体有效产生共线自旋流（CSC，自旋极化与传播方向均垂直于驱动电流）；以密度泛函理论（DFT）与玻尔兹曼输运方程（BTE）在 RuO₂、Mn₅Si₃、KRu₄O₈、CuF₂ 四种交变磁体中验证，引入「自旋劈裂角」量化 CSC 产生效率——为无场垂直磁化翻转提供自旋流操控途径。

**参数表**：

| 参数 | 数值 | 出处 |
| --- | --- | --- |
| 自旋劈裂角（CSC 效率） | 0.24 至 0.57（四种交变磁体，特定晶向） | 发现（Findings） |
| 对比基准：反常自旋霍尔角 | 通常小于 0.1（效率提升至少 2 倍以上量级） | 背景（Background）/发现（Findings） |

**适用边界**：理论预言层面，真实薄膜/器件中能否观测到同量级自旋劈裂角待实验验证；效率对晶向高度依赖，器件取向工程不可回避；与 PPA 存储架构集成、室温稳定性与耐久性未涉及；摘要级。
**代表作**：Field-free perpendicular magnetization switching by altermagnet with collinear spin current, arXiv:2506.10336 (2025)
*方法卡回补 2026-11-01*

<!-- linsai-wikilinks -->
## 研究问题（Research Question）
共线自旋流（CSC，传播方向与自旋极化方向都垂直于所加电荷电流）对操控具垂直磁各向异性的高密度磁记录体系至关重要，但高效产生 CSC 仍是挑战。本文追问：能否利用交变磁体的自旋依赖对称性破缺，在电荷电流沿特定晶向时高效产生 CSC？ efficiency 如何量化，能否超过传统反常自旋霍尔效应？

## 研究背景（Background）
产生垂直于电荷流的自旋流通常依赖自旋霍尔效应（SOC 相关）或反常自旋霍尔效应。交变磁体兼具反铁磁（零净磁化）与铁磁（动量空间自旋分裂）特征，其晶体旋转对称连接的 sublattice 与相反自旋，提供了无需强 SOC 的自旋依赖对称性破缺新机制。近年来交变磁体自旋输运研究兴起，但"共线自旋流"这一对磁存储尤为关键的构型尚未系统探索。

## 研究方法（Data & Method）
先做对称性分析，判定交变磁体中电荷电流沿哪些晶向可因自旋依赖对称性破缺产生非零 CSC；再以密度泛函理论（DFT）与玻尔兹曼输运方程（BTE）对一系列交变磁体材料（RuO₂、Mn₅Si₃、KRu₄O₈、CuF₂）做第一性原理计算，验证并定量 CSC；引入"自旋分裂角"（spin-splitting angle）作为电荷→共线自旋流效率的度量。全文为理论/第一性原理，无新实验。

## 主要发现与核心结论（Findings）
对称性分析表明：在 RuO₂、Mn₅Si₃、KRu₄O₈、CuF₂ 等交变磁体中，电场沿特定方向时，自旋依赖对称性破缺可诱导非零 CSC；DFT+BTE 证实横向与纵向 CSC 都可显著大。自旋分裂角在 0.24–0.57 之间，显著大于反常自旋霍尔效应所达到的值。结论：交变磁体提供了一条高效产生共线自旋流的新途径，有利于探索"无外场垂直磁化翻转"的交变磁自旋电子器件。

## 潜在研究方向（Open Questions）
其一，实验上以自旋力矩/磁光测量验证这些材料中自旋分裂角的预测值；其二，把材料筛选扩展到更多交变磁体，寻找自旋分裂角更大的候选；其三（强场超快关联），交变磁体中"超快电场脉冲驱动共线自旋流"尚未被研究——CSC 的飞秒时间尺度产生与探测（如 THz 发射）可能成为超快自旋电子学的新方向；本工作为静态输运计算，超快动力学需另建模型。

## 关联概念

- [[altermagnet]]
- [[anomalous-spin-hall-effect]]
- [[boltzmann-transport-equation]]
- [[density-functional-theory]]
- [[field-free-switching]]
- [[perpendicular-magnetic-anisotropy]]
- [[spin-hall-effect]]
- [[spin-splitting]]
- [[symmetry-analysis]]
- [[交变磁体]]
- [[共线自旋流]]
- [[强场超快]]
- [[自旋劈裂]]
<!-- /linsai-wikilinks -->

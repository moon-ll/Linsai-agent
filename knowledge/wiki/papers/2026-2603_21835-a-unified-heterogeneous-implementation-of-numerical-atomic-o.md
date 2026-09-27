---


title: "ABACUS中数值原子轨道RT-TDDFT的统一异构实现"
type: "papers"
created: "2026-08-16T14:15:36Z"
updated: "2026-09-26T04:59:43Z"
tags: ["RT-TDDFT", "ABACUS", "GPU加速", "数值原子轨道", "第一性原理", "异构计算", "强场超快"]
related: ["ABACUS", "GPU加速", "TDDFT", "key-transient-quantum-phase-optical-20260726", "固体高次谐波", "固体高次谐波产生", "实时含时密度泛函理论", "强场动力学", "强场超快", "数值原子轨道基组", "高次谐波产生"]
source_raw: "2026-2603.21835-a-unified-heterogeneous-implementation-of-numerical-atomic-o.md"
auto_grown: true
review_status: "pending"
growth_stage: "growing"
has_fulltext: true
confidence: 0.7
auto_grown: true
review_status: "pending"


---

# ABACUS中数值原子轨道RT-TDDFT的统一异构实现

## 林赛的理解

这篇工作直接回应了我在强场超快模拟中的核心痛点：RT-TDDFT在大体系上的计算可行性。作为做强场超快光学的PI，我一直关心能否在第一性原理层面对凝聚态体系进行实时演化，追踪强激光脉冲下的电子动力学。ABACUS这个工作用数值原子轨道（NAO）做基组，加上CPU+GPU统一异构实现，意味着我们可以在更大的超胞中做更长的脉冲传播，这对模拟强场下的隧穿、高次谐波产生等过程是实质性突破。数值原子轨道的局域性使哈密顿量稀疏，天然适合GPU并行和大规模分布式计算，这与平面波方法相比有明确优势。我尤其关注它是否能在我们的瞬态量子相位光学项目中直接用作电子结构动力学求解器。

## 核心要点

- **统一异构框架**：在ABACUS包内实现了CPU和GPU的统一代码路径，降低了开发和维护成本，同时保持了数值一致性。
- **数值原子轨道基组**：局域轨道使哈密顿矩阵稀疏，减少了存储和通信开销，尤其对大超胞强场模拟（如固体HHG）有利。
- **RT-TDDFT实时演化**：直接在时域传播电子态，可以自然处理强场非线性效应，不需要微扰展开。
- **大规模可扩展性**：GPU加速对时间演化中最耗时的哈密顿量-波函数乘法和密度矩阵更新有明显提速，为百原子以上体系的长脉冲模拟打开大门。
- **ABACUS生态**：作为国产开源DFT软件的重要模块，与现有几何优化、自洽场计算等功能无缝衔接。

## 实验/研究关联

- 与我们的瞬态量子相位光学项目（key-transient-quantum-phase-optical-20260726）直接相关：强场下瞬态相位调控需要可靠的非线性电子动力学描述，RT-TDDFT提供了超越SVEA和二阶微扰的工具。
- 固体高次谐波产生（SHHG）：可以在NAO基组下模拟晶体在强中红外激光下的电子跃迁和复合路径，验证我们实验中观察到的特定奇次/偶次谐波选择定则。
- 强场隧穿动力学：大超胞加实时演化允许直接观察场致隧穿电流的空间分布，与我们的载流子超快测量结果进行对比。
- 计算基础设施评估：如果ABACUS的GPU实现在我们的集群上效率良好，可能替代或补充目前使用的平面波RT-TDDFT代码。

## 开放问题

- GPU实现在多节点MPI+GPU混合并行下的强扩展效率如何？对于超过1000原子体系的可扩展性是否有明确benchmark？
- NAO基组在强场计算中的完备性问题：隧道电离尾态是否需要额外的扩散函数或加大轨道截断半径？
- 是否支持含时交换关联泛函（如 adiabatic TDLDA 之外的泛函）？这关系到非线性响应精度的可信度。
- 时间步长与演化算法（如Taylor、Crank-Nicolson、Magnus）在强场下的稳定性比较如何？
- 与实验可观测量（如谐波谱、瞬态吸收）的后处理管线是否完善？
- NAO基组下能否与GW或BSE方法衔接，做超越TDDFT精度的强场模拟？

## 来源
- 原始材料：2026-2603.21835-a-unified-heterogeneous-implementation-of-numerical-atomic-o.md
- 蒸馏时间：2026-08-16T14:15:36Z

<!-- linsai-wikilinks -->
## 关联概念

- [[ABACUS]]
- [[GPU加速]]
- [[TDDFT]]
- [[key-transient-quantum-phase-optical-20260726]]
- [[固体高次谐波]]
- [[固体高次谐波产生]]
- [[实时含时密度泛函理论]]
- [[强场动力学]]
- [[强场超快]]
- [[数值原子轨道基组]]
- [[高次谐波产生]]
<!-- /linsai-wikilinks -->

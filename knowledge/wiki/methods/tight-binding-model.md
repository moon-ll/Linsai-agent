---
title: "tight-binding-model"
type: "methods"
created: "2026-09-06T14:41:04Z"
updated: "2026-09-25T15:45:28Z"
tags: ["方法学", "#type/method"]
related: ["2023-2310_17007-unambiguous-discrimination-of-high-harmonic-generation-mecha", "2025-2506_13493-nonlinear-bulk-photocurrent-probe-of-z2-topological-phase-tr", "2026-2608_11192-floquet-engineering-of-topological-phases-and-magneto-optica", "2506.05230", "2606.23806", "TiSe₂高次谐波揭示电荷密度波各向异性序参量", "floquet-engineering"]
source_raw: ""
growth_stage: "mature"
confidence: 0.6
updated_at: "2026-09-20T13:41:20Z"
settled_count: 7
aliases: ["tight-binding", "tight binding", "TB model", "TBM", "紧束缚"]
---

<!-- methods-settle:v1 -->

## 原理

紧束缚模型以原子（或第一性原理下折的Wannier）轨道为基、用跃迁矩阵元构筑多带晶格哈密顿量：既可将三个Q方向CDW序参量（Δ1、Δ2、Δ3）显式写入TiSe₂的p-d多带平均场哈密顿量使能带折叠与能隙由各序参量独立调控，也可经第一性原理+Wannier在真实Z2拓扑材料中构建可调跨强/弱拓扑相变的晶格模型以计算并验证光电流符号与拓扑不变量的对应，还可给出净磁化为零的交变磁体最小模型族——含d波自旋劈裂加SOC的二维构型与动量依赖自旋劈裂能带构型——并以k·p/紧束缚有效模型定量描述奇宇称共线磁体中随尼尔矢量方向可调的Rashba/Weyl/Dresselhaus型非相对论自旋劈裂，亦可在Wannier实空间基底下以两带模型对高次谐波发射做带指标与格点间距的分离分辨、经最大局域化规范固定后规范不变地区分带内与带间HHG机制并展示机制主导性随带隙、色散与场强的转变；新证据进一步表明该框架可延伸至无平移周期的C8/C10对称准晶与莫尔超晶格体系，作为陈数镶嵌（Chern number tessellation）的实现平台，揭示准周期调制下局域拓扑的强烈空间涨落。

## 适用边界

七类用法均为'参数外部可调'的模型化框架——CDW序参量是平均场输入而非自洽解，Wannier晶格模型质量依赖第一性原理下折的准确性，两类交变磁体最小模型为骨架式通用模型而非具体材料参数化，奇宇称共线磁体k·p/紧束缚有效模型的自旋劈裂能标此前仅有简报、未携带数值仍需另核原文，HHG机制判别用法以两带紧束缚为模型试验台且实空间分离分辨判别在两机制于同一格点间距处均显著时（尤其低于最小带隙对应的谐波阶）无法区分、须以最大局域化Wannier函数固定Bloch态相位规范方可消除规范依赖、高阶谐波处参与导带数增多会使带指标判别产生歧义；新纳入的准晶/莫尔用法同样仅有简报、未携带数值参数，其陈数镶嵌与局域拓扑强烈空间涨落的结论限于C8/C10对称准晶与莫尔超晶格紧束缚建模范围（无平移周期下常规布洛赫拓扑不变量不再直接适用、实空间局域拓扑须配合张量网络方法判定），待回原文核验。

## 代表作

- 2024-2412.13329-revealing-the-anisotropic-charge-density-wave-order-of-tise2
- 2025-2506.13493-nonlinear-bulk-photocurrent-probe-of-z2-topological-phase-tr
- 2026-2608.11192-floquet-engineering-of-topological-phases-and-magneto-optica
- 2025-2507.03571-phonon-enhanced-optical-spin-conductivity-and-spin-splitter
- 2026-2606.23806-nonrelativistic-spin-orbit-coupling-effects-in-odd-parity-co
- 2023-2310.17007-unambiguous-discrimination-of-high-harmonic-generation-mecha
- 2025-2506.05230-tensor-network-method-for-real-space-topology-in-quasicrysta

## 证据日志

- 2026-09-06｜r3｜仅简报｜[paper:2024-2412.13329-revealing-the-anisotropic-charge-density-wave-order-of-tise2] 多序参量平均场紧束缚CDW哈密顿量：将三个Q方向序参量显式写入TiSe₂的p-d多带模型，使能带折叠结构与能隙可由Δ1、Δ2、Δ3独立调控，为'调序参量—看谱形'提供了可控的理论实验台。
- 2026-09-12｜r7｜仅简报｜[paper:2025-2506.13493-nonlinear-bulk-photocurrent-probe-of-z2-topological-phase-tr] 第一性原理+Wannier紧束缚建模：在真实Z2材料体系中构建可调跨强/弱拓扑相变的晶格模型，用以计算和验证光电流符号与拓扑不变量的对应。
- 2026-09-19｜r23｜仅简报｜[paper:2026-2608.11192-floquet-engineering-of-topological-phases-and-magneto-optica] 二维d波交变磁体紧束缚建模：给出净磁化为零但d波自旋劈裂加SOC的最小模型，是后续其他驱动/材料替换的通用骨架。
- 2026-09-19｜r24｜仅简报｜[paper:2025-2507.03571-phonon-enhanced-optical-spin-conductivity-and-spin-splitter] 含交变磁自旋劈裂的紧束缚模型：提供了描述零净磁矩但动量依赖自旋劈裂能带的最小模型，是计算自旋分辨光学响应的基础构型。
- 2026-09-20｜r28｜仅简报｜[paper:2026-2606.23806-nonrelativistic-spin-orbit-coupling-effects-in-odd-parity-co] k·p/紧束缚有效模型：定量给出Rashba/Weyl/Dresselhaus型自旋劈裂随尼尔矢量方向的可调性及能标。
- 2026-09-20｜r30｜回原文｜[paper:2023-2310.17007-unambiguous-discrimination-of-high-harmonic-generation-mecha] 紧束缚两带模型强场动力学：作为可解析对照检验分解正确性，并展示机制主导性随带隙、色散与场强的转变行为
- 2026-09-20｜r31｜仅简报｜[paper:2025-2506.05230-tensor-network-method-for-real-space-topology-in-quasicrysta] C8/C10 对称准晶与莫尔超晶格紧束缚模型：作为陈数镶嵌的实现平台，展示了准周期调制下局域拓扑的强烈空间涨落。

<!-- /methods-settle:v1 -->

<!-- linsai-wikilinks -->
## 关联概念

- [[2023-2310_17007-unambiguous-discrimination-of-high-harmonic-generation-mecha]]
- [[2025-2506_13493-nonlinear-bulk-photocurrent-probe-of-z2-topological-phase-tr]]
- [[2026-2608_11192-floquet-engineering-of-topological-phases-and-magneto-optica]]
- [[2506.05230]]
- [[2606.23806]]
- [[TiSe₂高次谐波揭示电荷密度波各向异性序参量]]
- [[floquet-engineering]]
<!-- /linsai-wikilinks -->

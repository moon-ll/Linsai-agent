---
title: "circular-dichroism"
type: "methods"
created: "2026-09-12T06:40:34Z"
updated: "2026-10-23T18:57:30Z"
tags: ["方法学", "type/method"]
related: ["1807.01616", "2024-s41567-024-02640-8-ultrafast-high-harmonic-spectroscopy-of-solids", "2402.13947", "2503.02533", "2510.16672", "2607.08829", "2610.15251", "Circular dichroism in high-order harmonic generation: Heralding topological phases and transitions in Chern insulators", "arpes", "交变磁体", "强场超快", "扭转范德华晶体中高次谐波生成的相位匹配", "相位匹配", "系统化映射交变磁体的磁振子：圆偏振共振非弹性 X 射线的圆二色方法", "自由电子激光", "量子度规", "高次谐波产生"]
source_raw: ""
growth_stage: "mature"
confidence: 0.7
updated_at: "2026-10-23T16:52:56Z"
settled_count: 12
aliases: ["circular dichroism", "CD spectroscopy", "圆二色", "圆二色谱", "圆偏振二色"]
---

<!-- methods-settle:v1 -->

## 原理

圆二色/偏振分辨探测通过左右旋圆偏振光响应差异读出结构手性畴占据比、元素选择磁序（MCD/XMCD）与磁振子手性（CD-RIXS）、晶体对称性与拓扑不变量（螺旋度分辨 CD-HHG、HG-CD 普适对称性公式、纳米有限尺度偶极跃迁 CD 编码陈数符号）及谷自由度（Weyl 半金属 CPGE、圆偏驱动谷选择谐波）；新增：光二色（线二色与圆二色）可写成量子几何张量（QGT）的解析函数——线偏跃迁由量子度规（QGT 实部）、圆偏跃迁由 Berry 曲率 Ω_n(k) 与轨道磁矩 m_n(k)（QGT 虚部相关量）支配，其动量空间极值受晶体对称性约束，故圆二色及其动量依赖测量成为 Bloch 电子量子几何的直接判读与定量预测探针，并已在群-IV 单硫族化合物 SnSe 中结合时间/角度分辨 XUV 光电子能谱（tr-ARPES）与实时从头算演示圆偏照明破缺时间反演对称导致的螺旋度依赖谷布居失衡、经电子-声子谷间散射亚皮秒衰减的谷极化以及螺旋度可逆的瞬态光电流。

## 参数表

| 参数 | 数值 | 出处 |
| --- | --- | --- |
| IR 泵浦光子能量 | 1.2 eV | 2610.30930 |
| IR 泵浦脉宽 | 135 fs | 2610.30930 |
| IR 泵浦通量 | ~0.48 mJ/cm² | 2610.30930 |
| XUV 探针光子能量 | 21.6 eV（p 偏振） | 2610.30930 |
| 谷极化衰减时间 | 亚皮秒量级（电子-声子耦合谷间散射） | 2610.30930 |
| 单层 MX2 K/K′ 谷选择圆二色度 | 近 1（nearly unity） | 2610.30930 |

## 适用边界

除 2610.30930 给出泵浦/探针参数外，其余证据仍多为摘要卡层面定性线索，未提供 CD 衬比度、灵敏度、磁场范围、HG-CD 公式具体形式及适用 (N, l, q) 范围等可核参数；量子几何圆二色解读须注意谷选择激发与螺旋度依赖光电流并非必然并存（单层 MX2 的 D3h 水平镜面在近单位谷 CD 下仍禁戒面内螺旋度光电流），且 QGT 判读需动量分辨探测（tr-ARPES/XUV）与从头算实时模拟交叉验证、依赖样品对称破缺类型（隐藏/瞬态对称破缺）；CD 的拓扑解读最易被带不对称等平凡机制混淆，须配合对称性匹配对照；HG-CD 普适公式提示非手性结构借结构光亦能诱导 CD，须区分光场结构诱导与材料本征手性；XMCD 信号可能来自缺陷等非本征来源，须高品质样品元素选择验证；CD-HHG/CPGE/谷分辨圆二色谐波依赖强场或微扰谐波产生及 Weyl 节点相对费米面位置、谷间对称破缺程度等调控条件；CD-RIXS/XMCD 依赖共振边选择与圆偏 X 射线束线（同步辐射/XFEL），成本高；实空间畴读出受光学衍射极限与 CD 信号强度限制；偶极跃迁 CD—陈数判据限于有限尺度体系分立跃迁，外推体相连续谱需查原文核实。

## 代表作

- 2018-1807.01616-circular-dichroism-in-high-order-harmonic-generation-heraldi
- 2024-2402.13947-achiral-nanostructures-perturbative-harmonic-generation-and
- 2024-s41567-024-02640-8-ultrafast-high-harmonic-spectroscopy-of-solids
- 2025-2501.10293-intense-laser-driven-phenomena-in-weyl-semimetals
- 2025-2503.02533-systematic-mapping-of-altermagnetic-magnons-by-resonant-inel
- 2025-2510.16672-phase-matching-of-high-harmonic-generation-in-twisted-van-de
- 2025-111.085107-circular-dichroism-of-the-dipole-transition-in-nanosized-top
- 2026-2603.22921-chemical-and-optical-control-of-chiral-domain-dynamics-in-1t

## 证据日志

- 2026-09-12｜r8｜仅简报｜[paper:2026-2603.22921-chemical-and-optical-control-of-chiral-domain-dynamics-in-1t] 手性分辨光学表征（偏振分辨/圆二色探测）：区分并读出左右手性畴占据比，是手性序参量光学读出的关键手段（依摘要卡推断）。
- 2026-09-18｜r19｜仅简报｜[paper:2026-2607.08829-magnetic-field-control-of-the-néel-vector-and-magnon-visibil] 磁光响应测量（Kerr/法拉第或磁圆二色）：（推断）用于独立监测奈尔矢量取向随外场的演化，与磁振子可见性交叉验证。
- 2026-09-20｜r30｜仅简报｜[paper:2024-s41567-024-02640-8-ultrafast-high-harmonic-spectroscopy-of-solids] 偏振/椭圆率分辨 HHG 与圆二色测量：作为晶体对称性、valley 选择定则与 Berry 曲率的选择性探针，是几何量读出的实验通道。
- 2026-09-26｜r35｜回原文｜[paper:2025-2501.10293-intense-laser-driven-phenomena-in-weyl-semimetals] 圆偏振手性选择激发（圆二色性/CPGE）：利用手性光与Weyl节点手性的选择耦合实现谷选择性泵浦，是谷电子学操作与反常HHG螺旋依赖分析的关键手段。
- 2026-10-02｜r46｜仅简报｜[paper:2018-1807.01616-circular-dichroism-in-high-order-harmonic-generation-heraldi] 螺旋度分辨HHG与圆二色性（CD-HHG）谱分析：将各阶谐波按发射螺旋度分解并构造CD谱，把宏观拓扑不变量与可测谱学特征直接关联。
- 2026-10-03｜r50｜仅简报｜[paper:2025-2503.02533-systematic-mapping-of-altermagnetic-magnons-by-resonant-inel] 圆二色RIXS（CD-RIXS）：左右圆偏振磁振子谱差分直接分辨磁振子手性，并作为Néel矢取向的读出量。
- 2026-09-12｜r8｜仅简报｜[paper:2026-2603.22921-chemical-and-optical-control-of-chiral-domain-dynamics-in-1t] 手性分辨光学表征（偏振分辨/圆二色探测）：区分并读出左右手性畴占据比，是手性序参量光学读出的关键手段（依摘要卡推断）。
- 2026-09-18｜r19｜仅简报｜[paper:2026-2607.08829-magnetic-field-control-of-the-néel-vector-and-magnon-visibil] 磁光响应测量（Kerr/法拉第或磁圆二色）：（推断）用于独立监测奈尔矢量取向随外场的演化，与磁振子可见性交叉验证。
- 2026-09-20｜r30｜仅简报｜[paper:2024-s41567-024-02640-8-ultrafast-high-harmonic-spectroscopy-of-solids] 偏振/椭圆率分辨 HHG 与圆二色测量：作为晶体对称性、valley 选择定则与 Berry 曲率的选择性探针，是几何量读出的实验通道。
- 2026-09-26｜r35｜回原文｜[paper:2025-2501.10293-intense-laser-driven-phenomena-in-weyl-semimetals] 圆偏振手性选择激发（圆二色性/CPGE）：利用手性光与Weyl节点手性的选择耦合实现谷选择性泵浦，是谷电子学操作与反常HHG螺旋依赖分析的关键手段。
- 2026-10-02｜r46｜仅简报｜[paper:2018-1807.01616-circular-dichroism-in-high-order-harmonic-generation-heraldi] 螺旋度分辨HHG与圆二色性（CD-HHG）谱分析：将各阶谐波按发射螺旋度分解并构造CD谱，把宏观拓扑不变量与可测谱学特征直接关联。
- 2026-10-03｜r50｜仅简报｜[paper:2025-2503.02533-systematic-mapping-of-altermagnetic-magnons-by-resonant-inel] 圆二色RIXS（CD-RIXS）：左右圆偏振磁振子谱差分直接分辨磁振子手性，并作为Néel矢取向的读出量。
- 2026-10-04｜r57｜仅简报｜[paper:2025-2510.16672-phase-matching-of-high-harmonic-generation-in-twisted-van-de] 偏振分辨谐波探测（圆二色/斯托克斯测量）：确认扭转堆叠晶体中纯圆偏振谐波发射的手性选择行为。（fallback：LLM 融合失败，附录式追加）
- 2026-10-11｜r70｜仅简报｜[paper:2026-2607.21803-intrinsic-single-crystals-of-mnte-altermagnet] X射线磁圆二色（XMCD）：元素选择的磁探测显示高品质样品中磁性信号同样显著减小，佐证此前信号的缺陷来源。
- 2026-10-16｜r74｜仅简报｜[paper:2024-2402.13947-achiral-nanostructures-perturbative-harmonic-generation-and] 谐波圆二色性（HG-CD）普适对称性公式：将 CD 与（N, l, q, 偏振）写成封闭解析关系，可直接用作结构光实验与对称性读出的设计工具。
- 2026-10-17｜r75｜仅简报｜[paper:2026-aea1b4-high-harmonic-generation-in-topological-materials-a-comprehe] 螺旋性分辨/圆二色性HHG测量：综述指出CD是拓扑HHG最常用却最易被带不对称等平凡机制混淆的观测量，需配合对称性匹配对照使用。
- 2026-10-17｜r75｜仅简报｜[paper:2025-111.085107-circular-dichroism-of-the-dipole-transition-in-nanosized-top] 偶极跃迁圆二色性（CD）分析：证明有限尺度体系中分立跃迁的 CD 旋向直接编码陈数符号，可作为纳米体系拓扑判据。
- 2026-10-17｜r79｜仅简报｜[paper:2026-2610.15251-valley-resolved-high-harmonics-probe-symmetry-brea] 圆偏振/螺旋度分辨谐波（圆二色性）：利用圆偏振驱动的谷选择性响应，把谷自由度与谐波螺旋度关联以实现选择性读出。
- 2026-10-23｜r86｜回原文｜[paper:2026-2610.30930-chiroptical-valleytronic-in-snse] 量子几何光跃迁公式（贝里曲率+轨道磁矩的圆二色理论）：把圆偏选择定则写成Ω_n(k)与m_n(k)的解析函数，使手性响应可由量子几何量直接判读与定量预测。

<!-- /methods-settle:v1 -->

<!-- linsai-wikilinks -->
## 关联概念

- [[1807.01616]]
- [[2024-s41567-024-02640-8-ultrafast-high-harmonic-spectroscopy-of-solids]]
- [[2402.13947]]
- [[2503.02533]]
- [[2510.16672]]
- [[2607.08829]]
- [[2610.15251]]
- [[Circular dichroism in high-order harmonic generation: Heralding topological phases and transitions in Chern insulators]]
- [[arpes]]
- [[交变磁体]]
- [[强场超快]]
- [[扭转范德华晶体中高次谐波生成的相位匹配]]
- [[相位匹配]]
- [[系统化映射交变磁体的磁振子：圆偏振共振非弹性 X 射线的圆二色方法]]
- [[自由电子激光]]
- [[量子度规]]
- [[高次谐波产生]]
<!-- /linsai-wikilinks -->

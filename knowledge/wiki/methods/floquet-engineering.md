---
title: "floquet-engineering"
type: "methods"
created: "2026-09-06T07:31:00Z"
updated: "2026-09-25T23:21:26Z"
tags: ["方法学", "type/method"]
related: ["2026-2608_11192-floquet-engineering-of-topological-phases-and-magneto-optica", "2503.21698", "2510.02452", "2602.20862", "2607.02717", "2607.19483", "2607.19897", "2609.17500", "Berry曲率热点处的非绝热Hall效应（Floquet-Bloch Wilson loop有效性相关）"]
source_raw: ""
growth_stage: "mature"
confidence: 0.6
updated_at: "2026-09-25T23:21:26Z"
settled_count: 6
aliases: ["Floquet 工程化", "Floquet工程", "Floquet理论"]
---

<!-- methods-settle:v1 -->

## 原理

Floquet工程以周期性（多取非共振/高频）光场缀饰布洛赫能带形成Floquet-Bloch准能带，可在狄拉克点打开手征/Haldane型质量隙并诱导非平庸Berry曲率与光致自旋纹理，经贝塞尔函数重整化跃迁或Floquet-Magnus/van Vleck高频展开（陡峭平带与近共振情形改用Brillouin-Wigner自洽高阶微扰）压缩为等效静态有效哈密顿量，据此提取光致质量项判定拓扑转变、映射拓扑相图并实现双色宇称选择自旋劈裂、光控RKKY与THz自旋阀等光控功能；在拓扑表征层面，常规Chern数不足以刻画Floquet系统，准能隙内（正则+反常）边缘模计数须由完整时间演化算符构造的时空缠绕数（Rudner不变量）给出，而Středa公式经Sambe表示（把时间作为附加维度的扩展希尔伯特空间/Floquet格林函数）推广到周期驱动系统后，无界Floquet态密度对磁扰动的响应经Cesàro求和正则化在谱隙内给出量子化结果，把Floquet缠绕数与Floquet态轨道磁化密度及可测响应函数（量子化的边缘—体电荷流与系统—驱动间反常能量流）严格联系，并提供真实空间局域拓扑标记及平移不变系统中基于Floquet-Bloch带几何性质的简单缠绕数表达式，为无序、非均匀乃至含相互作用驱动相的拓扑表征开辟路线；该描述以绝热（高频）近似为基础，在Berry曲率热点处失效须作非绝热修正，且'周期演化+绕数类诊断'方法学已移植到k回路Wilson line分析以捕捉'隐藏'拓扑。

## 参数表

| 参数 | 数值 | 出处 |
| --- | --- | --- |
| 圆偏振场在Dirac点打开的手征质量隙宽标度律 | ∝ E²/Ω³（E为驱动场强，Ω为驱动频率，瞬态实现Chern绝缘体） | paper:2026-2609.17500-visualizing-berry-curvature-in-a-floquet-chern-insulator |

## 适用边界

适用于周期驱动且高频（非共振、无真实吸收）近似成立的参数区，van Vleck有效哈密顿化拓扑相图映射、双频宇称选择性调控与THz自旋阀重整均在此框架内以贝塞尔重整/Floquet-Magnus展开解析描述；陡峭平带与近共振情形标准高频展开不再适合，需改用Brillouin-Wigner自洽高阶微扰；强场下Berry曲率热点附近绝热Floquet准能带描述失效、Hall响应等需作非绝热修正；等效（绝热）哈密顿量会遗漏反常边缘态与'隐藏'拓扑，常规Chern数不足以给出准能隙边缘模计数，完整拓扑表征须借助完整时间演化算符的缠绕数、Wilson line绕数类诊断或Floquet-Středa响应——后者因准能谱无界必须经Cesàro求和正则化，实验提取依赖与工程库耦合系统的粒子密度测量，且Floquet能带稳态类热占据难以制备构成量化探测的主要瓶颈。

## 代表作

- paper:2026-s41567-026-03429-7-optical-control-of-electrons-in-a-floquet-topological-insula
- paper:2025-2506.02238-non-adiabatic-hall-effect-at-berry-curvature-hot-spot-relate
- paper:2025-2511.23471-wilson-loops-symmetries-and-selective-bulk-boundary-correspo
- paper:2026-2609.17500-visualizing-berry-curvature-in-a-floquet-chern-insulator
- paper:2026-2607.27335-parity-selective-spin-splitting-in-coplanar-antiferromagnets
- paper:2026-2602.20862-efficient-two-color-floquet-control-of-the-rkky-interaction
- paper:2025-2503.21698-anisotropic-light-tailored-rkky-interaction-in-two-dimension
- paper:2025-2510.02452-spin-polarization-engineering-in-d-wave-altermagnets

## 证据日志

- 2026-09-06｜r1｜仅简报｜[paper:2026-s41567-026-03429-7-optical-control-of-electrons-in-a-floquet-topological-insula] Floquet-Bloch能带工程：用周期驱动缀饰狄拉克带并打开带隙，给出光致Haldane型质量与非平庸Berry曲率的定量图像
- 2026-09-06｜r1｜仅简报｜[paper:2025-2506.02238-non-adiabatic-hall-effect-at-berry-curvature-hot-spot-relate] Floquet-Bloch理论：本文揭示其在贝里曲率热点处因绝热失效而需非绝热修正，为强场Floquet准能带描述提供了明确的适用边界判据。
- 2026-09-06｜r2｜仅简报｜[paper:2025-2511.23471-wilson-loops-symmetries-and-selective-bulk-boundary-correspo] 周期性 Wilson line（Floquet 拓扑方法移植）：把 k 回路上的 Wilson 演化类比 Floquet 周期演化，用绕数类诊断量捕捉有效（绝热）哈密顿量无法直接给出的'隐藏'拓扑。
- 2026-09-19｜r21｜仅简报｜[paper:2026-2602.20862-efficient-two-color-floquet-control-of-the-rkky-interaction] Floquet 高频展开 / 周期驱动有效哈密顿量：给出光场重整化能带与费米面的解析框架，是定位 Lifshitz 临界点的工具。
- 2026-09-19｜r21｜仅简报｜[paper:2026-2607.27335-parity-selective-spin-splitting-in-coplanar-antiferromagnets] 双频 Floquet 理论 (ω–nω 驱动)：利用两色场奇偶阶分量在时间反演下的不同变换性质，选择性破坏保护自旋简并的组合反单元对称性。
- 2026-09-19｜r21｜仅简报｜[paper:2026-2607.27335-parity-selective-spin-splitting-in-coplanar-antiferromagnets] Floquet 高频近似与有效哈密顿量重整：给出贝塞尔函数重整跃迁的解析形式，说明劈裂幅度与宇称选择性对场强、谐波阶数、相对相位的参数依赖。
- 2026-09-19｜r21｜仅简报｜[paper:2026-2607.27335-parity-selective-spin-splitting-in-coplanar-antiferromagnets] Floquet 能带自旋纹理计算：通过光子缀饰能带的自旋期望值展示驱动诱导的非对称自旋纹理的形成与调控。
- 2026-09-19｜r21｜仅简报｜[paper:2025-2503.21698-anisotropic-light-tailored-rkky-interaction-in-two-dimension] Floquet高频（离共振）光工程：将圆偏振光压缩为静态有效哈密顿量，给出贝塞尔重整化的d波自旋劈裂与光致类Zeeman项，使含时问题可解析求解。
- 2026-09-19｜r21｜仅简报｜[paper:2025-2510.02452-spin-polarization-engineering-in-d-wave-altermagnets] Floquet 光驱动工程：周期性光场对能带与自旋劈裂做非共振高频修饰，实现超快时间尺度动态调控自旋织构。
- 2026-09-19｜r21｜仅简报｜[paper:2026-2607.19897-thz-driven-floquet-spin-valve-modulator] 非共振Floquet工程（Floquet-Magnus高频展开）：将THz驱动折叠为对有效Rashba耦合/自旋干涉条件的周期性重整，无需真实吸收即可实现自旋阀开关。
- 2026-09-19｜r21｜仅简报｜[paper:2026-2609.17500-visualizing-berry-curvature-in-a-floquet-chern-insulator] Floquet能带工程（非共振圆偏振驱动Dirac系统）：证明圆偏振场可在Dirac点打开手征质量隙，瞬态实现Chern绝缘体，隙宽可用 E²/Ω³ 定标调节。
- 2026-09-19｜r23｜仅简报｜[paper:2026-2607.19483-optical-magnetic-switching-in-odd-parity-magnets-with-spin-o] Floquet理论（高频/非共振展开）：将圆偏振光驱动化为等效静态哈密顿量，提取光致质量项并判定拓扑转变。
- 2026-09-19｜r23｜仅简报｜[paper:2026-2608.11192-floquet-engineering-of-topological-phases-and-magneto-optica] Floquet高频展开（van Vleck有效哈密顿量）：给出驱动重整化有效跃迁（Bessel依赖）与自旋分辨带反转的解析判据，把拓扑相图映射为驱动参数的函数。
- 2026-09-20｜r30｜仅简报｜[paper:2026-2607.02717-correlation-induced-topological-reconstruction-in-a-periodic] Brillouin-Wigner微扰理论（Floquet有效哈密顿量）：自洽高阶微扰比标准高频展开更适合陡峭平带与近共振情形，给出反复拓扑转变与可调平带的有效模型。
- 2026-09-25｜r34｜回原文｜[paper:2025-2408.13576-středa-formula-for-floquet-systems-topological-invariants-an] Floquet/Sambe 表示与 Floquet 格林函数：把时间作为附加维度，使驱动系统的线性响应与 Středa 型推导可在扩展希尔伯特空间中形式化。
- 2026-09-25｜r34｜回原文｜[paper:2025-2408.13576-středa-formula-for-floquet-systems-topological-invariants-an] Floquet 缠绕数（Rudner 不变量）：量化准能隙内驱动循环的绕数，联系异常边缘态计数与本文的量子化反常项。

<!-- /methods-settle:v1 -->

<!-- linsai-wikilinks -->
## 关联概念

- [[2026-2608_11192-floquet-engineering-of-topological-phases-and-magneto-optica]]
- [[2503.21698]]
- [[2510.02452]]
- [[2602.20862]]
- [[2607.02717]]
- [[2607.19483]]
- [[2607.19897]]
- [[2609.17500]]
- [[Berry曲率热点处的非绝热Hall效应（Floquet-Bloch Wilson loop有效性相关）]]
<!-- /linsai-wikilinks -->

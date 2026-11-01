---
title: "salmon-williams-lax"
type: "methods"
created: "2026-10-24T14:26:40Z"
updated: "2026-11-01T04:55:12Z"
tags: ["方法学", "#type/method"]
related: ["2026-2607_17109-microscopic-origin-of-dephasing-in-solids-from-fir", "2505.09387", "2607.17109", "TDDFT", "arXivID", "时变密度泛函理论", "面向阿秒物理的时变密度泛函理论技术综述：从气相到固体"]
source_raw: ""
growth_stage: "seedling"
confidence: 0.5
updated_at: "2026-10-24T14:26:40Z"
settled_count: 1
aliases: ["SALMON", "Williams-Lax", "Williams-Lax method"]
---

<!-- methods-settle:v1 -->

## 原理

威廉斯–拉克斯（Williams–Lax）均匀半经典近似给出强场下带间跃迁/弗朗兹–凯尔迪什吸收的解析速率；新证据补充：开源实时TDDFT软件（SALMON系，Yabana组生态）提供可复现的固体强场光电耦合计算流程及气相–固相对比算例，可作为该半经典方法移植与第一性原理基准检验的现成平台。

## 参数表

**库内方法卡回补参数**（2026-11-01，[[arXivID]] 均可验证）：
| 计算设置 | SALMON；ALDA + Troullier-Martins 赝势；晶格温度 300 K；时间步长 1 as；k 网格含 Γ | 研究方法·计算设置 
| 体系规模 | 铝：原胞 4.0494 Å/4 原子/48³ k → 4×4×4 超胞 256 原子/512 轨道/12³ k；硅：原胞 3.567 Å/8 原子/16³ k → 4×4×4 超胞 512 原子/4³ k；金刚石：原胞 5.429 Å/8 原子/36³ k → 4×4×4 超胞 512 原子/9³ k | 研究方法·计算设置 
| Drude 阻尼 | Al 超胞 σ(t) 指数阻尼 τ ~ 10 fs（原胞几乎恒定无衰减）；2×2×2→3×3×3→4×4×4 序贯收敛；10 个独立随机采样构型 σ(t) 几乎一致（单发即统计典型，无需系综平均） | 主要发现与核心结论 
| 电流分解 | 对角项主导 ~10 fs Drude 衰减；非对角项 1 fs 内快衰减后近恒定、带原胞式带间振荡（也有较弱同量级衰减但非主源）；传统 T2 假设（退相来自非对角衰减）被证伪 | 主要发现与核心结论 
| 金刚石 HHG 谱清洗 | 4×4×4 超胞（512 碳原子）+ 300 K 热位移 + 零点运动：脉冲结束后残余电流可忽略、HHG 谱出现干净离散谐波峰延伸至 20 阶以上（与 Floss et al. PRA 97, 011401 相同参数）；原胞计算谱线强烈波动、高阶谐波不清晰——无需经验 T2 | 主要发现与核心结论 
| 超胞尺寸 | 4×4×4 | [[2607.17109]] |
| 计算轨道数 | 512 轨道 | [[2607.17109]] |
| 热无序采样配置数 | 单发（1 个）热无序配置 | [[2607.17109]] |
| 金属(Al) Drude 弛豫时间 | τ ≈ 10 fs | [[2607.17109]] |
| 电介质 HHG 谱清洗阶数 | >20 阶谐波 | [[2607.17109]] |
<!-- src:2026-2607_17109-microscopic-origin-of-dephasing-in-solids-from-fir -->
<!-- src:2607.17109 -->

## 适用边界

Williams–Lax 依赖抛物带、偶极近似与准静态均匀场假设，在非抛物带、强散射或超短脉冲非偶极效应显著时失效；SALMON 实时TDDFT 需长时间实传播、成本随体系尺度与脉冲时长增长，且受交换关联泛函近似限制，适合作为对照基准而非大规模替代。

## 代表作

- 2025-2505.09387-technical-review-time-dependent-density-functional-theory-fo

## 证据日志

- 2026-10-24｜r92｜仅简报｜[paper:2025-2505.09387-technical-review-time-dependent-density-functional-theory-fo] 开源实时TDDFT软件（SALMON系，Yabana组生态）：提供可复现的固体强场光电耦合计算流程与气相-固相对比算例，是方法移植的现成平台。

<!-- /methods-settle:v1 -->

<!-- linsai-wikilinks -->
## 关联概念

- [[2026-2607_17109-microscopic-origin-of-dephasing-in-solids-from-fir]]
- [[2505.09387]]
- [[2607.17109]]
- [[TDDFT]]
- [[arXivID]]
- [[时变密度泛函理论]]
- [[面向阿秒物理的时变密度泛函理论技术综述：从气相到固体]]
<!-- /linsai-wikilinks -->

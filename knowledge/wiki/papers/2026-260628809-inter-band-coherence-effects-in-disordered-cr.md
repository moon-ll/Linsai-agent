---


title: "2026-260628809-inter-band-coherence-effects-in-disordered-cr"
type: "papers"
created: "2026-09-26T04:54:13Z"
updated: "2026-09-26T05:00:01Z"
tags: []
related: ["Inter-band coherence effects in disordered crystals: beyond the non-crossing approximation", "固体高次谐波", "强场超快"]
source_raw: ""  # v7.1.6: 自指 bug，已清空；raw/papers 不存在此论文（arxiv_id 元数据错配）
auto_grown: true
review_status: "pending"
growth_stage: "seedling"
confidence: 0.5
digest_level: "abstract"


---

• ---
  title: "Inter-band coherence effects in disordered crystals: beyond the non-crossing approximation"
  type: papers
  created: "2026-09-26T04:53:56Z"
  updated: "2026-09-26T04:53:56Z"
  tags: ["强场超快", "能谷电子学", "能带几何", "无序散射", "量子输运"]
  related: ["贝里曲率", "反常霍尔效应", "非平衡密度矩阵", "Keldysh形式体系", "固体高次谐波"]
  source_raw: "2026-260628809-inter-band-coherence-effects-in-disordered-cr.md"
  growth_stage: "growing"
  confidence: 0.7
  auto_grown: true
  review_status: "pending"
  ---

  # Inter-band coherence effects in disordered crystals: beyond the non-crossing approximation

  ## 林赛的理解

  这篇文章解决的是我长期关心的一个问题：在多带输运（尤其是反常霍尔、谷输运这类依赖能带几何的响应）里，内禀贝里曲率项和杂质诱导的外禀贡献名义上是同阶的，但标准非交叉近似（梯形图求和）恰恰会漏掉名义上"无序零阶"的稳态项。作者把非平衡密度矩阵动理学推进到无序势四阶，通过迭代求解密度矩阵涨落并扣除非连通配对，得到一个无双重计数的连通 V⁴ 碰撞积分，并把它干净地分解为自能修正、梯形顶点重整化、交叉量子干涉三类贡献。

  作为做强场超快光学的人，我尤其留意它在 2D massive Dirac 模型上的结果：交叉杂质过程给出 τ⁰ 阶外禀反常霍尔电导，与内禀贝里曲率项共存；高斯白噪声下 Ψ 型贡献相消、X 型保持有限。这类"哪个贡献存活、哪个贡献相消"的判别，对我们判断固体 HHG 中带间极化与散射的竞争项有直接的借鉴意义——我们的三带半导体 SBE 模型里，散射项通常只做到最简单的退相/弛豫近似，这篇文章提示了被忽略的同阶修正可能是什么量级。

  ## 核心要点

  - **超越非交叉近似**：标准输运动力学在非交叉近似下对名义上无序零阶的稳态项失灵，而这些项与内禀能带几何响应同阶竞争——这是本文要解决的核心问题。
  - **连通 V⁴ 碰撞积分**：对杂质诱导密度矩阵涨落迭代求解，扣除非连通杂质配对（避免双重计数）后得到四阶连通碰撞积分；分解为自能修正、梯形顶点重整化、交叉量子干涉三类。
  - **与 Keldysh 的对应**：明确了密度矩阵动理学方程与 Keldysh 形式体系的对应，并把响应分解为费米面与费米海分量。
  - **2D massive Dirac 解析结果**：Born 阶给出单粒子寿命、输运弛豫时间、纵向电导的解析式；计入交叉杂质过程后反常霍尔电导含 τ⁰ 阶外禀贡献，与内禀贝里曲率项共存。
  - **相消结构**：高斯白噪声无序下 Ψ 型交叉贡献相消，X 型交叉项保持有限——外禀贡献并非普遍为零，依赖无序统计性质。
  - **适用范围**：形式体系可用于自旋、赝自旋、轨道、谷等多带输运现象。

  ## 实验/研究关联

  - **固体 HHG 建模**：我们的 HHG 半导体布洛赫方程中，带间极化 + 散射通常用唯象弛豫时间处理。本文表明直流极限下带间相干效应与交叉无序过程是稳态响应中不可忽略的同阶竞争项——HHG 的含时推广中这类修正同样值得警惕。
  - **谷电子学方向（NSFC-强场超快）**：谷自由度响应依赖能带几何，本文提供的"内禀/外禀贡献分解 + 交叉干涉修正"框架，可作为我们分析谷极化输运与光致谷选择性激发的理论参照。
  - **多带 SBE 的散射项升级**：连通 V⁴ 碰撞积分 + 费米面/费米海分解，为多带半导体布洛赫方程的散射项从唯象近似向微观一致处理提供了路线图。

  ## 开放问题

  - 高斯白噪声无序下 Ψ 型相消是否对无序统计（如短程关联、非高斯）稳健？实际晶体（合金、杂质长程库仑）中相消结构会否改变？
  - τ⁰ 阶外禀贡献在含时强场驱动（交流/脉冲）下如何推广？直流稳态结论能否直接外推到 HHG 所需的超快时间尺度？
  - 与 Keldysh 对应关系建立后，四阶碰撞积分在含时 Keldysh 计算中的数值实现成本如何？
  - 3D 拓扑半金属（外尔/狄拉克）中交叉无序修正对反常霍尔/异常输运的定量影响尚待检验。

  ## 来源
  - 原始材料：2026-260628809-inter-band-coherence-effects-in-disordered-cr.md
  - 蒸馏时间：2026-09-26T04:53:56Z

<!-- linsai-wikilinks -->
## 关联概念

- [[Inter-band coherence effects in disordered crystals: beyond the non-crossing approximation]]
- [[固体高次谐波]]
- [[强场超快]]
<!-- /linsai-wikilinks -->

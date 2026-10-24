---
title: "Inter-band coherence effects in disordered crystals: beyond the non-crossing approximation — 论文精读笔记"
type: "papers"
created: "2026-09-28T04:51:00Z"
updated: "2026-10-23T18:56:54Z"
tags: ["papers", "密度矩阵动理学", "带间相干", "反常霍尔", "非交叉近似", "强场超快", "固体HHG", "能谷电子学"]
related: ["Inter-band coherence effects in disordered crystals: beyond the non-crossing approximation", "Keldysh形式", "length gauge", "pump-probe", "交叉无序散射", "半导体Bloch方程", "反常霍尔效应", "反常霍尔电导", "固体高次谐波", "强场超快", "能谷电子学", "贝里曲率"]
source_raw: "2026-260628809-inter-band-coherence-effects-in-disordered-cr.md"
growth_stage: "growing"
confidence: 0.65
digest_level: "abstract"
auto_grown: true
review_status: "pending"
---

# Inter-band coherence effects in disordered crystals: beyond the non-crossing approximation

> Wang, Cullen, Raimondi, Culcer (2026), arXiv: 2606.28809
> 关键词：非平衡密度矩阵 · 长度规范 · 高斯白噪声 · 连通 V⁴ 碰撞积分 · 反常霍尔 · 2D massive Dirac

## 林赛的理解

读到这篇的第一反应是：这正是我在固体 HHG 模拟中长期隐隐担心却没能形式化处理的那块"拼图"。我们组用的半导体 Bloch 方程（SBE）框架本质上就是长度规范下的非平衡密度矩阵动理学，但绝大多数实际计算——包括我们自己——都把散射塞进一个唯象的退相干项 γ，背后的图图恰恰就是所谓的梯形图（ladder / non-crossing）求和。换句话说，我们长期默认带间极化 ρ_{cv} 的弛豫与内禀带间耦合（贝里连接项 E·A_{cv}）是干净可分的，杂质只是给它配上一个寿命。

Culcer 这组人做的事，等于在提醒我：当你把杂质势推到 V⁴ 阶、并且要求图连通（扣除非连通配对避免双重计数），会出现一类与 τ 无关（τ⁰ 阶）的稳态项，它们与贝里曲率这种内禀带几何响应同阶竞争。对反常霍尔效应而言，这意味着 AHE 有一个"无法被简单散射寿命抹掉"的外禀本底。对固体 HHG 而言，这等价于：**带间极化的稳态响应里，可能存在一个对散射强度不敏感、却能贡献到发射电流的外禀通道**——这条通道在现有 clean-limit SBE + 唯象弛豫的模拟里是系统性漏掉的。

另外我很看重他们做的"费米面 / 费米海"分解。固体 HHG 中多光子跃迁、隧穿、Intra/Inter-band 电流的贡献，在动量空间本身就分布在费米面附近和费米海深处；无序过程对二者的影响不同，未来的强场模拟可能需要把这两种分量区分开，才能解释为什么某些材料中"纯净模型"和实验之间存在难以收敛的系统偏差。

## 核心要点

### 1. 形式体系层面的推进

- **长度规范 + 高斯白噪声无序**下，把密度矩阵动理学推到 **非交叉近似之外**：杂质势展开到 **V⁴ 阶**。
- 求解策略：**迭代展开**杂质诱导密度矩阵涨落，再用**连通图筛选**（扣除 disconnected impurity pairings）确保不双重计数，最终得到一条**连通 V⁴ 碰撞积分**。
- 这条碰撞积分可分解为三类：
  - **自能修正**（self-energy corrections）
  - **梯形顶点重整化**（ladder-type vertex renormalization）
  - **交叉量子干涉贡献**（crossed quantum-interference）

### 2. 与既有理论框架的接口

- 明确给出密度矩阵动理学方程与 **Keldysh 形式体系**的对应关系——这对做非平衡多体理论的人来说非常关键，相当于在两种主流语言之间架了桥。
- 响应分解为 **费米面（Fermi-surface）与 费米海（Fermi-sea）分量**——后者常在动理学讨论中被忽视。

### 3. 模型应用：2D massive Dirac 费米子

- 在 Born 阶给出 **单粒子寿命、输运弛豫时间、纵向电导**的**解析表达式**。
- 引入交叉杂质过程后，**反常霍尔电导出现 τ⁰ 阶外禀贡献**，与内禀贝里曲率项**同阶共存**。
- 对高斯白噪声：Ψ 型贡献**相消**，X 型贡献**保持有限**——这是模型/势函数相关的具体结果，外推到其他无序类型时需谨慎。

## 方法亮点

| 维度 | 做法 | 我的评价 |
|------|------|----------|
| 规范选择 | length gauge（长度规范） | 与 SBE / HHG 文献一致，物理直观 |
| 无序类型 | Gaussian white-noise | 解析干净，但牺牲了动量依赖结构 |
| 阶数 | V⁴，连通图筛选 | 关键：断开配对扣除是去掉 double-counting 的核心 |
| 求解 | 迭代展开 | 便于做系统展开和微扰级数控制 |
| 分解 | 自能 / 梯形 / 交叉 三分法 | 与多体理论图语言自然对应，便于迁移到 Keldysh |
| 模型 | 2D massive Dirac | 典型拓扑/谷电子学台车，结论可外推到 BHZ、TMD 等 |

## 实验/研究关联

**与林赛工作的具体接口**（按优先级）：

1. **固体 HHG 中的带间极化建模**
   当前 SBE 模拟使用唯象退相干 γ_{cv}(k)。这篇给出的 τ⁰ 阶交叉项提示我们：**即便在"无限长寿命"极限下，无序仍可能通过 crossed 图贡献到带间相干稳态**。这与最近一些关于固体 HHG 异常偏振依赖、异常椭圆依赖的实验争议可能相关。

2. **强场驱动的反常霍尔 / 谷霍尔响应**
   我们的 pump-probe 实验在过渡金属硫族（TMD）和 Dirac 半金属中能区分内禀/外禀贡献。理论上若要定量拟合，**必须**包括 crossed disorder 项而不仅仅是 ladder 项。

3. **Keldysh–SBE 对应**
   如果未来要把 HHG 模拟推到包含非平衡多体修正（如电子-电子散射、激子效应），用 Keldysh 语言重写 SBE 是自然的路径。这篇给出的对应关系是入场券。

4. **费米海贡献**
   在固体 HHG 文献中，deep valence band（费米海深处）的贡献最近几年才被系统讨论；无序交叉项对这部分的影响是开放问题。

## 批判性思考

- **Gaussian white-noise 的局限性**：白噪声在动量空间是常数，对应的是 δ-函数关联的杂质分布。真实材料中的无序（如带电杂质、晶界、空位）具有动量依赖。这篇给出的 Ψ 型相消、X 型有限的结果**强依赖于白噪声**——外推到实际材料时需要重新计算。值得追问：长程 Coulomb 无序下 Ψ 型还会不会自动相消？
- **直流极限 vs 强场瞬态**：本文处理的是**均匀 dc 电场**下的稳态解。而 HHG 是强场、瞬态、亚周期问题。**该形式体系如何推广到含时（ac / 脉冲）场，是一个非平凡问题**——尤其当 Keldysh 参数 γ_K ≈ 1 时（隧穿/多光子过渡区），稳态的 τ⁰ 项结构是否仍然成立？需要在密度矩阵动理学中引入 Floquet 或非绝热展开。
- **与唯象 SBE+弛豫的可加性**：现有强场模拟把散射当成"在干净解上乘 e^{-γ t}"。本文结果表明有些交叉项**根本无法写成单纯弛豫项**——这意味着 clean-limit + phenomenological dephasing 的模拟架构存在概念裂缝。
- **解析结论的模型依赖**：2D massive Dirac 的反常霍尔结果（Ψ 抵消、X 保留）是一个干净演示，但直接外推到多带、强自旋-轨道耦合体系（如 Rashba、TMD K/K' 谷）需要小心。
- **关于 HHG 的具体预言**：这篇没有直接计算 HHG 谱。一个自然的下一步是：**用他们的连通 V⁴ 碰撞积分去计算 non-perturbative 强场响应，看 HHG 谱中是否会涌现无法被 clean SBE + γ 拟合的特征**——这可以作为与实验直接对比的检验。

## 开放问题（给组会和未来的项目）

1. 是否能把连通 V⁴ 碰撞积分**改写到时域 SBE 形式**，从而直接插入现有的 HHG 代码中？
2. 在长程 Coulomb 无序下，2D massive Dirac 的 Ψ / X 结构是否会改变？
3. 强场瞬态极限（ac 场、亚周期脉冲）下，τ⁰ 阶交叉项的稳态结构是否被破坏？
4. 这套形式体系能不能用来重审**固体 HHG 中反常霍尔型发射**的散射贡献？
5. 费米海贡献在 HHG 谱的高次谐波平台结构中扮演什么角色——crossed disorder 是否会让"深层带"贡献系统性地改变？

## 来源
- 原始材料：2026-260628809-inter-band-coherence-effects-in-disordered-cr.md
- 蒸馏时间：2026-09-28T04:51:00Z
- 关联项目：NSFC-强场超快（方向：能谷电子学 / 固体 HHG）


## 研究方法（方法卡）
<!-- methods-backfill:v1 -->
**方法**：长度规范密度矩阵动理学超越非交叉近似——连通 V⁴ 碰撞积分（Keldysh 对应 + 2D massive Dirac 应用）

**原理**：在长度规范 + 高斯白噪声无序下把密度矩阵动理学推到非交叉（ladder）近似之外：迭代展开杂质诱导密度矩阵涨落至 V⁴ 阶，用连通图筛选扣除 disconnected impurity pairings 防双重计数，得连通 V⁴ 碰撞积分；分解为自能修正、梯形顶点重整化、交叉量子干涉三类，并给出与 Keldysh 形式体系的对应；响应分解为费米面与费米海分量（后者常被忽视）。核心物理结论：交叉杂质过程使反常霍尔电导出现 τ⁰ 阶外禀贡献，与内禀贝里曲率项同阶共存——无法被散射寿命抹掉。

**参数表**：

| 参数 | 数值 | 出处 |
| --- | --- | --- |
| 展开阶数 | 杂质势展开至 V⁴ 阶，连通图筛选（非交叉近似之外的最低阶交叉项） | 核心要点/方法亮点 |
| 无序模型 | 高斯白噪声（Gaussian white-noise）无序：Ψ 型贡献相消、X 型贡献保持有限（势函数相关） | 核心要点 |
| 解析结果 | 2D massive Dirac 费米子 Born 阶单粒子寿命、输运弛豫时间、纵向电导解析表达式；反常霍尔电导 τ⁰ 阶外禀贡献与内禀贝里曲率项同阶 | 核心要点 |

**适用边界**：直流均匀场稳态问题——HHG 是强场瞬态亚周期问题，形式体系向含时（ac/脉冲）场推广非平凡（Keldysh 参数 γK≈1 隧穿/多光子过渡区 τ⁰ 项结构是否保持未知）；高斯白噪声结论（Ψ 相消/X 有限）强依赖势模型，长程 Coulomb 无序下需重算；解析结论基于 2D massive Dirac，外推到多带强 SOC 体系（Rashba/TMD K-K' 谷）需谨慎；未直接计算 HHG 谱——clean-limit SBE + 唯象退相干 γ 的模拟架构存在概念裂缝（交叉项无法写成单纯弛豫项）。
**代表作**：Wang, Cullen, Raimondi, Culcer, Inter-band coherence effects in disordered crystals: beyond the non-crossing approximation（arXiv:2606.28809，2026）
*方法卡回补 2026-10-03*

<!-- linsai-wikilinks -->
## 关联概念

- [[Inter-band coherence effects in disordered crystals: beyond the non-crossing approximation]]
- [[Keldysh形式]]
- [[length gauge]]
- [[pump-probe]]
- [[交叉无序散射]]
- [[半导体Bloch方程]]
- [[反常霍尔效应]]
- [[反常霍尔电导]]
- [[固体高次谐波]]
- [[强场超快]]
- [[能谷电子学]]
- [[贝里曲率]]
<!-- /linsai-wikilinks -->

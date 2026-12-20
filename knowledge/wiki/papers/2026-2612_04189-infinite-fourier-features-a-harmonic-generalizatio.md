---
title: "Infinite Fourier Features: A Harmonic Generalization of Fourier Feature Networks"
type: "papers"
created: "2026-12-11T17:45:26Z"
updated: "2026-12-11T17:52:37Z"
tags: ["deepxiv-论文库", "HHG光谱学", "傅里叶特征网络", "隐式神经表示", "神经切向核"]
related: ["INR 频率偏置", "强场超快", "强场超快光学", "物理信息神经网络 (PINN)", "超分辨与去噪", "高次谐波产生", "高次谐波产生 (HHG)"]
source_raw: "2026-2612.04189-infinite-fourier-features-a-harmonic-generalizatio.md"
growth_stage: "growing"
confidence: 0.7
digest_level: "abstract"
auto_grown: true
review_status: "pending"
---

# Infinite Fourier Features: A Harmonic Generalization of Fourier Feature Networks

## 林赛的理解
作为做强场超快光学和 HHG 光谱学的人，我对"频率偏置"这个问题非常敏感——高次谐波光谱本质上是宽频、梳状结构，任何试图用神经表示拟合 HHG 波形或重构光谱相位的方法都会遇到网络学不好高频成分的问题。Fourier Feature 网络是对随机投影做单一 sin/cos 变换，而这篇论文把它推广成"无限"的结构化傅里叶级数激活（∞FF），从数学上看就是把单频基换成了一族有理相关频率耦合的谐波基。这种"用谐波结构编码先验"的思路和 HHG 里的物理直觉是同构的：HHG 本身就是驱动频率的奇次谐波叠加。直觉上，如果系数谱（Poisson、heat、Bessel）能控制谐波含量与谱间耦合强度，那么选一个与我们靶材/驱动波长对应的谐波权重先验，也许能让网络更好地学到 HHG 光谱的结构。目前 deepxiv 评分只有 0.5，我还没有细读，先记录为待验证方向。

## 核心要点
- **核心发现**：提出 Infinite Fourier Features（∞FF），把 FF 网络中的 sin/cos 激活替换为由结构化无限傅里叶级数定义的周期激活。
- **理论结果**：在神经切向核（NTK）机制下，∞FF 的训练动力学会将有理相关频率上的残余谱耦合起来，从而改变网络的频率偏置；系数序列同时控制激活的谐波含量与谱间耦合强度。
- **实验范围**：在图像拟合、去噪、超分辨、符号距离函数（SDF）表示上考察 Poisson、heat、Bessel 三种系数谱。
- **结论**：∞FF 变体一致优于常规 FF 网络，与成熟的 INR 架构相比达到有竞争力或更优的性能。
- **可移植性**：Poisson ∞FF 可作为 drop-in 替换嵌入修正傅里叶特征网络，用于物理信息学习（PINN）和 3D 心脏 MRI 重构，保留原有任务损失与架构——说明谐波表示的收益可推广到更复杂的训练目标。

## 实验/研究关联
- 该论文被归入 HHG 光谱学方向，但目前摘要中并未直接涉及 HHG 物理实验；关联点在于宽频谐波信号的神经表示与频率偏置问题。
- 可能的应用场景：用 ∞FF 表示重构 HHG 光谱/阿秒波形；其"有理相关频率耦合"与 HHG 的奇次谐波结构天然对应。
- 物理信息学习示例提示其可用于将 Maxwell/薛定谔方程约束嵌入网络时的频域拟合改善。
- 与本组的关联实验尚待设计：可考虑在合成 HHG 光谱拟合任务上对比 FF 与 Poisson/heat/Bessel ∞FF 的重构误差。

## 开放问题
- 系数谱（Poisson/heat/Bessel）的物理含义与 HHG 谐波权重之间是否存在可推导的映射？能否从 HHG 物理先验出发设计系数序列？
- NTK 机制的分析在有限宽度、实际训练设置下是否成立？
- 对含噪声、含相位信息的复杂光谱（如含偶次谐波或准连续谱）表现如何？
- deepxiv 评分仅 0.5，且我尚未读全文（status: unread, has_pdf: false）：需先获取 PDF 确认其与 HHG 光谱学的实际关联是否被简报高估。
- 训练成本与收敛稳定性相对 SIREN 等周期激活 INR 如何？

## 来源
- 原始材料：2026-2612.04189-infinite-fourier-features-a-harmonic-generalizatio.md
- 蒸馏时间：2026-12-11T17:45:26Z

<!-- linsai-wikilinks -->
## 关联概念

- [[INR 频率偏置]]
- [[强场超快]]
- [[强场超快光学]]
- [[物理信息神经网络 (PINN)]]
- [[超分辨与去噪]]
- [[高次谐波产生]]
- [[高次谐波产生 (HHG)]]
<!-- /linsai-wikilinks -->

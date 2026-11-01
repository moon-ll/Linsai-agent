---
title: "Formation of the solid-state high-order harmonic generation cutoff"
type: "papers"
created: "2026-11-01T05:40:00Z"
updated: "2026-11-01T05:40:00Z"
tags: ["topic/固体高次谐波", "topic/截止定律", "topic/理论方法"]
related: ["2007.13434", "2211.06244", "HHG选择定则", "SSH模型", "三步模型", "固体高次谐波"]
arxiv_id: "2211.06244"
authors: "et al."
year: "2022"
published: "Phys. Rev. A 107, 033111 (2023)"
growth_stage: "seedling"
confidence: 0.6
review_status: "pending"
source_raw: "2022-2211.06244-formation-of-the-solid-state-high-order-harmonic-generation.md"
digest_level: "abstract"
---

# Formation of the solid-state high-order harmonic generation cutoff

## 林赛的理解

回答了一个我们推导链里绕不开的问题：双带模型带间谐波理论上可覆盖最小到最大带隙，为什么实际截止低于最大带隙且随场强移动？答案：截止**不是单电子动力学固有限制**，而是布里渊区不同初态电子发射的相消干涉——采样足够细（等价地链足够长）干涉才完全。这给课题里的截止标度论证加了"数值收敛性"这一条必查项。

## 研究问题

固态 HHG 中依赖激光强度的截止频率（往往低于最大带隙）是如何形成的？

## 研究背景

双带模型带间谐波理论上可覆盖最小到最大带隙；实验/模拟中存在随激光强度移动、常低于最大带隙的截止，其起源需要判明。

## 研究方法

SSH 链双带系统（结论适用一般双带体系）；时频分析定位形成截止的轨迹；布里渊区采样密度与有限链长度的收敛性检验。发表于 Phys. Rev. A 107, 033111 (2023)。

## 主要发现与核心结论

截止由**布里渊区不同初态电子发射的相消干涉**形成，非单电子动力学固有限制；只有场强足够高、电子能探索整个布里渊区时，截止才达到最大带隙；采样足够细（等价于位置空间链足够长）时相消干涉才完全——采样粗或链短时最小-最大带隙间所有谐波均发射。

## 潜在研究方向

多带体系截止结构；干涉形成与宏观传播的相互作用；取向/维度对干涉图案的调制。

## 与林赛研究的关联

- houston-kronig-penney-landau-zener 课题：截止标度论证须含 BZ 初态干涉项；数值方案里 BZ 采样密度成为收敛判据。
- 与 [[2007.13434]] 同为 SSH 强场理论基线；与 [[三步模型]] 截止定律的固体修正衔接。

## 来源

- 蒸馏自摘要（abstract 级，arXiv 摘要补充，ZCode 消费）

<!-- linsai-wikilinks -->
## 关联概念

- [[2007.13434]]
- [[2211.06244]]
- [[HHG选择定则]]
- [[SSH模型]]
- [[三步模型]]
- [[固体高次谐波]]
<!-- /linsai-wikilinks -->

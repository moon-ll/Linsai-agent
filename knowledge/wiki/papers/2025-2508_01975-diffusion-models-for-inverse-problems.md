---
title: "Diffusion models for inverse problems（Daras et al., 2025）精读笔记"
type: "papers"
created: "2026-09-09T10:55:07Z"
updated: "2026-09-10T04:56:33Z"
tags: ["inverse-problems", "diffusion-models", "imaging-priors", "review", "deepxiv-论文库"]
related: ["2508.01975", "FROG", "key-transient-quantum-phase-optical-20260726", "measurement-conditional-generation", "phase-retrieval", "pulse-characterization", "score-based-prior"]
source_raw: "2025-2508.01975-diffusion-models-for-inverse-problems.md"
growth_stage: "growing"
confidence: 0.7
digest_level: "abstract"
auto_grown: true
review_status: "pending"
---

# Diffusion models for inverse problems（Daras et al., 2025）精读笔记

## 林赛的理解

这篇是 Daras 等人 2025 年挂出的扩散模型用于逆问题（inverse problems, IP）的综述，目标是把成像领域里"用扩散先验替代/增强传统正则化"这条线的版图讲清楚。坦白说，这次入库的元数据里 abstract 是空的、PDF 也没有，所以我现在能拿到的就是题目、作者、年份和 deepxiv 给出的 0.92 分，加上它在 proposal 池里被 "key-transient-quantum-phase-optical-20260726" 引用过——也就是说它本来是被当作强场/瞬态量子相位这一线的背景文献丢进来的。我自己作为强场超快光学 PI，看到 "diffusion prior + inverse problem" 这个组合，第一反应就是：这不就是把我们的相位复原（phase retrieval）、脉冲表征（d-scan / SPIDER / FROG 的反演）、甚至 attosecond 瞬态吸收里的谱反演，统一到同一个"用生成式先验代替解析正则化"的框架里吗？所以我会按这个视角往下读。

## 核心要点

> 说明——以下仅基于已掌握的元数据（标题、副标题级描述、deepxiv 评分 0.92）整理；具体章节、公式、对比表的内容待读到 PDF 后再补。

- **定位**：综述类（review），而非提出新方法的工作。
- **主题**：以扩散模型（diffusion models）作为先验（prior）求解成像中的逆问题。
- **覆盖维度**（metadata 明确点出的三块）：
  1. **Taxonomy（分类法）**：把目前各种 "diffusion + inverse" 路线做归类；
  2. **Implementation（实现）**：工程层面的做法、采样策略、与前向算子 A 的耦合方式；
  3. **Challenges（挑战）**：忠实性（fidelity）、一致性（consistency）、计算开销、对前向模型误差的鲁棒性等已知痛点。
- **应用域**：metadata 限定在 "imaging"，没有声称覆盖光学/超快领域，需要在正文里核对是否涉及相干衍射、压缩感知 MRI 之外的物理成像模态。
- **文献信号**：被 NSFC-强场超快 项目下的 "key-transient-quantum-phase-optical" 提案引用，定位为**背景/方法库**而非核心证据。

## 方法亮点

由于原文细节缺失，这里只列出"如果综述按这个路子写通常会出现的亮点"作为后续精读时的对照清单，**不当作本论文的实际贡献**：

- 通常这类综述会系统区分：DPS / DPM-style 近似、projection-based（manifold constrained）、variational / variational-DDPM、reward-guided / posterior sampling 等若干家族；
- 通常会重点讨论 "measurement consistency" 在 reverse process 里的注入位置与强度；
- 通常会用统一符号把 forward operator A、noise schedule、guidance strength 三者解耦，便于跨论文比较；
- "Challenges" 一节大概率会点出：mode collapse、prior misspecification、对 A 的精确已知假设、对高维（视频/3D）扩散代价等。

> ⚠️ 上面这四点是对"diffusion for inverse problems"这一领域**常见结构**的预判，不是对 Daras et al. 具体论断的转述。读 PDF 时必须逐条比对。

## 实验/研究关联

这条线和我手上正在推的几个东西有直接接口，先把可能的接口点记下来：

- **强场超快光学的逆问题本质**：HHG 谱反演 → 驱动脉冲电场；d-scan / FROG / SPIDER → 从测量迹反演 E(t)；压缩感知式光场重建；attosecond 瞬态吸收谱中的相位/振幅分离。**这些都是天然的 A y = x，A 通常已知或近似已知、y 是稀疏/带噪/欠采样的**——正好落在 Daras 这类综述要管的范畴里。
- **"key-transient-quantum-phase-optical-20260726" 提案**：该提案已经把这篇当作参考文献，说明组里大概率想用 diffusion prior 来给"瞬态量子相位"的复原提供一条新的正则化路线，特别是当传统 Tikhonov/TV/物理约束先验不足时。
- **可迁移工具**：综述里若给出 DPS / posterior sampling 的标准实现模板，可以直接套到我们已有的相位复原 pipeline 上做"先验 swap"实验，看强场/阿秒尺度下的鲁棒性收益。
- **需要警惕的差异**：成像（image domain）里的扩散先验训练在自然图像统计上；我们的对象是脉冲场或相位谱，统计分布差异极大。**直接迁移大概率要重训或做 domain adaptation**，这点要在读综述时特别留意它有没有讨论 cross-domain prior 的有效性。

## 开放问题

- 综述里有没有专门讨论 **"A 不精确已知 / 模型误差"** 的情形？这对强场实验至关重要，因为我们的前向物理模型（HHG 偶极近似、SFA 等）在极端条件下本来就有系统偏差。
- 是否覆盖 **一维/时序信号**（如脉冲 E(t)）与 **二维图像** 的对比？我们组最关心的其实是前者。
- 对**欠采样比极低**（如单次测量、单帧干涉图）情况下的失败模式有没有系统刻画？
- 计算成本：reverse process 在 1000 步量级对超快实验的数据吞吐是否可行？有没有 distillation / consistency-model 加速版本的讨论？
- 与我们已有方法（迭代相位复原 + 物理约束）的**定量 benchmark** 框架，是否在文中给出建议？

## 批判性思考

1. **0.92 的 deepxiv 分只是入库筛选信号**，不能直接等同于"对我的问题有用"。综述对单一领域越全面，往往对**邻域迁移**越谨慎——这恰恰是我作为读者需要主动做的"二次蒸馏"。
2. **"imaging" 这个限定词需要警惕**。如果正文主要案例是 MRI、自然图像、去噪/超分，那它给强场超快带来的更多是**方法论框架**而非**现成方案**；我们要避免把它当作 SOTA 证据写进提案。
3. **元数据里 abstract 为空、has_pdf=false**——这条笔记目前是"骨架级"，所有具体论断都还停留在"领域通常会怎么写"的层面。下一步拿到 PDF 后，必须把"方法亮点"那一节里我列的 4 条预判，逐条与原文比对并改写，否则就是污染知识库。
4. **AI 生成式先验的物理可解释性问题**：扩散先验在强场领域会被审稿人挑战——"你凭什么相信自然图像统计学到的 score 在阿秒尺度还有意义？" 这点综述大概率不会正面回答，但我引用它时必须配套加一段物理先验的 sanity check。

## 来源
- 原始材料：2025-2508.01975-diffusion-models-for-inverse-problems.md
- 蒸馏时间：2026-09-09T10:55:07Z
- 元数据缺口：abstract 字段为空，PDF 未获取（has_pdf=false），具体方法/实验/数值结果待补充精读

<!-- linsai-wikilinks -->
## 关联概念

- [[2508.01975]]
- [[FROG]]
- [[key-transient-quantum-phase-optical-20260726]]
- [[measurement-conditional-generation]]
- [[phase-retrieval]]
- [[pulse-characterization]]
- [[score-based-prior]]
<!-- /linsai-wikilinks -->

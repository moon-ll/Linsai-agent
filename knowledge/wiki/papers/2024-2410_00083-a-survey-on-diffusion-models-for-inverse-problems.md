---
title: "扩散模型求解逆问题综述（Daras et al., 2024）"
type: "papers"
created: "2026-09-09T10:55:30Z"
updated: "2026-09-10T04:56:32Z"
tags: ["扩散模型", "逆问题", "综述", "无训练先验", "相位恢复", "强场超快光学"]
related: ["2410.00083", "FROG", "diffusion-model", "inverse-problem", "key-transient-quantum-phase-optical-20260726", "phase-retrieval", "pretrained-prior", "ultrafast-optics", "瞬态吸收光谱"]
source_raw: "2024-2410.00083-a-survey-on-diffusion-models-for-inverse-problems.md"
growth_stage: "growing"
confidence: 0.5
digest_level: "abstract"
auto_grown: true
review_status: "pending"
---

# 扩散模型求解逆问题综述（Daras et al., 2024）

## 林赛的理解

作为强场超快光学方向的 PI，我每天打交道的就是各种**逆问题**：从测量的阿秒光谱反推电子动力学、从光场强度分布反推相位、从单次曝光的时频图恢复完整的脉冲电场。逆问题在超快光学里的"诅咒"是经典的——相位丢失、噪声、欠采样。读到 Daras 等人这篇 2024 年的综述时，我的第一反应是：**预训练扩散模型能否充当阿秒/强场测量的"通用先验"？** 综述的核心卖点——"使用预训练扩散模型，无需再训练即可求解逆问题"——正是我们组一直想要但缺乏系统路线图的能力。这篇 survey 因此值得通读，作为组内未来工具箱的一部分。

## 核心要点

- **主题定位**：综述使用**预训练扩散模型**（pretrained diffusion models）作为图像/信号先验，来求解各类**逆问题**（inverse problems），并且强调"without requiring further training"——即不需要针对每个逆任务做 fine-tuning。
- **方法范式**：该领域的主流思路是把测量模型 y = A x + n 中的前向算子 A 作为条件注入到扩散采样过程（reverse diffusion / score-based posterior sampling），利用预训练好的 score network 提供关于自然图像/信号的隐式先验。
- **与本组工作的相关性**：
  - 与已挂在 proposal 池中的 `key-transient-quantum-phase-optical-20260726`（暂态量子相位光学）方向高度相关——相位恢复本身就是经典的逆问题。
  - 与强场超快实验中的**频率分辨光学开关（FROG）反演**、**d-scan**、**TIPTOE**、**streak camera 解谱**等存在同构关系：都是从前向测量算子反推原始电场或瞬态响应。
- **深度学习的视角**：相较于传统迭代相位恢复（GS 算法、ER、HIO、混合输入输出等），基于扩散模型的方法在**纹理细节、抗噪性、先验强度**上有显著优势，但代价是**采样成本高**（数十到数百次网络前向）。

## 实验/研究关联

- **直接可复用场景**：
  - **阿秒瞬态吸收光谱的去噪与超分辨重建**：可视为带噪声的逆问题，扩散先验可能优于传统 Tikhonov 正则。
  - **FROG/d-scan 脉冲反演**：将光谱仪测量作为前向算子，把扩散后验采样作为重建器，理论上能跳出"算法陷阱（algorithmic trapping）"。
  - **强场电离实验中光电子/离子动量分布的反演**：前向算子相对清晰，是 diffusion posterior sampling 的天然舞台。
- **可能的落地路线**：先用公开自然图像/光谱数据集预训练一个 score model，再用我们实验室的测量算子做 zero-shot posterior sampling，验证在我组典型数据集上是否优于传统 GS / 神经网络监督方法。
- **与现有 proposal 的衔接**：本 survey 已经在 `key-transient-quantum-phase-optical-20260726` 中被引用，说明这是我们看好的方法学方向之一。

## 开放问题

- **物理约束的注入方式**：综述提到的扩散先验主要是"自然图像先验"。强场超快信号往往**高度非自然**（相干振荡、量子相位条纹），通用图像预训练先验是否真的能迁移？还是需要**物理启发的预处理**？这一点在摘要层面无法判断，需精读具体章节。
- **算子 A 的可微性要求**：扩散 posterior sampling 通常要求前向算子 A 可微且其共轭 A^T 可计算。对某些超快测量（如条纹相机响应）是否容易构造？
- **采样效率与实验在线性**：扩散采样要几十到几百次网络前向，目前还做不到单次实验的实时重建。如果未来要在实验闭环中实时用，需要 model distillation 或 consistency model 类加速方法。
- **保真度–先验强度的权衡**：当测量信号很强（高 SNR）时，过强先验反而会"脑补"细节——这是 generative prior 的双刃剑，需要研究如何让先验在数据充分时退化为 identity。
- **尚未读的细节**：本笔记由元数据蒸馏而来，**未涵盖**该综述对不同方法（DPS、πGDM、Diffusion Posterior Sampling、MCG、ReSample 等）的具体分类、对比与基准测试结果——这些必须在拿到 PDF 后补全。

## 来源
- 原始材料：2024-2410.00083-a-survey-on-diffusion-models-for-inverse-problems.md
- 蒸馏时间：2026-09-09T10:55:30Z

<!-- linsai-wikilinks -->
## 关联概念

- [[2410.00083]]
- [[FROG]]
- [[diffusion-model]]
- [[inverse-problem]]
- [[key-transient-quantum-phase-optical-20260726]]
- [[phase-retrieval]]
- [[pretrained-prior]]
- [[ultrafast-optics]]
- [[瞬态吸收光谱]]
<!-- /linsai-wikilinks -->

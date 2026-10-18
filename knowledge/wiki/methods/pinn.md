---
title: "PINN（物理信息神经网络）"
type: "methods"
created: "2026-10-02T23:21:23Z"
updated: "2026-10-03T04:53:48Z"
tags: ["方法学", "#type/method"]
related: ["物理信息神经网络（PINN）"]
source_raw: ""
growth_stage: "mature"
confidence: 0.5
updated_at: "2026-10-03T03:00:41Z"
settled_count: 2
---

<!-- methods-settle:v1 -->

## 原理

PINN以神经网络连续逼近目标函数（PDE解、波函数或未知传播子），将方程残差及边界/归一化条件作为软约束损失项，实现物理定律与观测数据的联合拟合、小样本含噪数据下解与未知参数的联合反演；该范式可从PDE推广至薛定谔本征值问题、非线性积分方程（DSE）求解，以及全息度规反演、XAS等病态逆问题的稳定化反演。

## 适用边界

物理约束以软约束（损失惩罚）形式实现，方程仅在残差最小化意义下近似满足，反演精度受训练收敛性、配点采样与边界数据质量制约；对病态逆问题（如XAS）需将正向物理约束嵌入训练方能改善稳定性与物理一致性，且对强非线性问题的可解性依赖损失构造与网络拟设质量。

## 代表作

- paper:2017-1711.10561-physics-informed-deep-learning-part-i-data-driven-solutions
- paper:2017-1711.10566-physics-informed-deep-learning-part-ii-data-driven-discovery
- paper:2025-2511.22522-adsdeep-learning-made-easy-ii-neural-network-based-approache
- paper:2025-2504.05367-physics-informed-neural-networks-for-one-dimensional-quantum
- paper:2025-2405.24194-energy-embedded-neural-solvers-for-one-dimensional-quantum-s
- paper:2025-2411.02177-physics-informed-neural-networks-viewpoint-for-solving-the-d
- paper:2026-2603.27684-solving-the-inverse-problem-of-x-ray-absorption-spectroscopy

## 证据日志

- 2026-10-02｜r48｜仅简报｜[paper:2017-1711.10561-physics-informed-deep-learning-part-i-data-driven-solutions] PINN（物理信息神经网络）：将PDE残差作为软约束嵌入损失，实现物理定律与观测数据的联合拟合，是全文核心方法。
- 2026-10-02｜r48｜仅简报｜[paper:2025-2511.22522-adsdeep-learning-made-easy-ii-neural-network-based-approache] PINN（物理信息神经网络）：以体引力场方程/输运方程残差为损失，从边界热力学与电导数据直接反演有效势与度规函数。
- 2026-10-03｜r49｜仅简报｜[paper:2026-2603.27684-solving-the-inverse-problem-of-x-ray-absorption-spectroscopy] 物理信息神经网络（PINN/物理信息深度学习）：将XAS正向物理约束嵌入网络训练，显著改善病态逆问题的反演稳定性与物理一致性。
- 2026-10-03｜r49｜仅简报｜[paper:2025-2504.05367-physics-informed-neural-networks-for-one-dimensional-quantum] 物理信息神经网络 (PINN)：以配点方程残差损失求解薛定谔本征值问题，展示神经网络作为可微波函数变分拟设的求解范式。
- 2026-10-03｜r49｜仅简报｜[paper:2017-1711.10566-physics-informed-deep-learning-part-ii-data-driven-discovery] 物理信息神经网络（PINN）：以网络为 PDE 解的连续逼近器、把方程残差作为损失正则项，实现小样本含噪数据下解与未知参数的联合反演。
- 2026-10-03｜r49｜仅简报｜[paper:2025-2411.02177-physics-informed-neural-networks-viewpoint-for-solving-the-d] 物理信息神经网络（PINN）：将非线性积分方程残差作为损失、网络直接参数化未知传播子函数，实现无网格、无迭代的DSE求解，并天然可扩展为反问题求解器。
- 2026-10-03｜r49｜仅简报｜[paper:2025-2405.24194-energy-embedded-neural-solvers-for-one-dimensional-quantum-s] 物理信息神经网络（PINN）：将薛定谔方程残差与边界/归一化条件写入损失函数，实现无网格求解本征值问题，可复用为强场一维模型体系的快速正问题求解器。

<!-- /methods-settle:v1 -->

<!-- linsai-wikilinks -->
## 关联概念

- [[物理信息神经网络（PINN）]]
<!-- /linsai-wikilinks -->

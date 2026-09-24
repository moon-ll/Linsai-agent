---
title: "Electrical and thermal magnetotransport in altermagnetic CrSb"
type: "papers"
created: "2026-09-24T04:53:05Z"
updated: "2026-09-24T04:54:20Z"
tags: ["altermagnet", "CrSb", "强场输运", "g-wave", "中子衍射", "磁热输运"]
related: ["2603.25820", "g-wave对称性", "pump-probe", "交替磁体", "脉冲强磁场", "补偿磁结构", "超快序参量读取"]
source_raw: "2026-2603.25820-electrical-and-thermal-magnetotransport-in-altermagnetic-crs.md"
growth_stage: "growing"
confidence: 0.7
digest_level: "abstract"
auto_grown: true
review_status: "pending"
---

# Electrical and thermal magnetotransport in altermagnetic CrSb

## 林赛的理解

这篇直接踩到我的两条主线上：一是65 T级的脉冲强场电热输运，这是我们组一直在搭建和打磨的能力；二是它把"补偿磁结构 + g-wave altermagnet"这个相对新的对称性类别，用热电两个通道同时钉死了。对于我正在写的那份"general-order-parameter-ultrafast-readout"的提案，这种已经把准平衡态下的物性指纹打得非常清楚的体系，正好可以作为后续飞秒/阿秒时间分辨读出的"零阶参照"——先把静态的指纹弄明白，再谈动力学。

## 核心要点

- **体系与对称性**：CrSb 被确认为 g-wave 交替磁体（altermagnet）。g-wave 在已知的 d-wave、p-wave 之外又开了一档，意味着自旋分裂在动量空间里的节点结构更复杂。
- **磁结构表征**：用中子衍射 + 磁化强度测量，互相印证了 CrSb 是**补偿型**磁结构——即上下自旋亚晶格的磁矩大小相等、方向相反，整体磁化为零但自旋极化在能带层面是非平庸的。这一点是 altermagnet 区别于传统反铁磁体的关键所在。
- **强场输运**：在 **65 T** 级别的脉冲强磁场下同时做**电学**和**热学**（热电、可能包含热霍尔/纵向热导）磁输运。两个通道并行测，能区分常规洛伦兹力响应和 altermagnet 特有的、来自对称性破缺的各向异性项。
- **物理意义**：电通道和热通道在 altermagnet 中的响应函数不同，电子熵和电荷输运携带的"自旋-动量锁定"信息可以分开读，这是用普通输运（只有电通道）做不到的。

## 实验/研究关联

- **与 65 T 脉冲强磁场能力的直接对接**：我们组目前对脉冲强场下的电输运已经比较熟，但**热输运**（特别是瞬态热梯度下的塞贝克/热霍尔）在 60 T 量级还属于稀缺能力。这篇工作如果公开了热通道的数据处理细节，会是很值得对照的 benchmark。
- **与"general-order-parameter-ultrafast-readout"提案的关联**：
  - 静态指纹已经打清楚（电+热两通道都做了磁场扫描），下一步自然是问：**飞秒激光脉冲打上去之后，g-wave 序参量怎么弛豫？** 这一步目前文献里基本是空白。
  - 补偿磁结构对外场的响应本身就应该非常弱——这一点在 65 T 仍能观测到信号，说明对称性破缺项（非共线、自旋翻转、晶体场微扰）的贡献可以被分离出来，这对设计 ultrafast pump 的偏振/波长方案很有指导意义。
- **方法学迁移**：中子衍射定磁结构 + 强场磁化定磁相变 + 电热输运定对称性破缺——这套"三件套"思路可以直接借用到我们正在关注的其它候选体系。

## 开放问题

- **g-wave 的微观判据**：65 T 下看到的各向异性具体是几阶张量？是否做了完整的角度依赖（rotational magnetotransport）？摘要里没给，需要回到正文确认。
- **热通道的物理起源**：热霍尔信号在 altermagnet 中是 intrinsic（Berry curvature）还是 extrinsic（skew scattering）？这直接关系到能不能用热学通道作为"无接触式"序参量探针。
- **到 ultrafast 的桥梁缺失**：本文是稳态/准稳态测量。**时间分辨**（pump-probe TR-MOKE、TR-XRD、时间分辨磁二色性）在 CrSb 上目前做到了什么程度？是否已经有人在做？这一块是我下一步需要主动扫描的。
- **温度区间**：测量是在低温（补偿序最稳）还是跨过 TN？热输运数据是否覆盖了磁相变附近？这一段对设计 ultrafast 激发下的"过冷/过热"对比实验很关键。
- **样品质量与维度**：是 bulk 单晶还是薄膜？g-wave 对称性在薄膜/异质结中是否会因为应变或界面破缺？这关系到我们能否把这套物性"移植"到薄膜平台上做器件级读出。

## 来源
- 原始材料：2026-2603.25820-electrical-and-thermal-magnetotransport-in-altermagnetic-crs.md
- 蒸馏时间：2026-09-24T04:53:05Z
- arXiv ID: 2603.25820
- 关联提案：general-order-parameter-ultrafast-readout-20260727

<!-- linsai-wikilinks -->
## 关联概念

- [[2603.25820]]
- [[g-wave对称性]]
- [[pump-probe]]
- [[交替磁体]]
- [[脉冲强磁场]]
- [[补偿磁结构]]
- [[超快序参量读取]]
<!-- /linsai-wikilinks -->

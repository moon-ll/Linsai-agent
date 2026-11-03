---
title: "2025-2508.13845-extraction-of-the-self-energy-and-eliashberg-function-from-a"
type: "papers"
created: "2026-11-01T20:11:59Z"
updated: "2026-11-02T04:50:31Z"
tags: []
related: ["2025-2508_13845-extraction-of-the-self-energy-and-eliashberg-function-from-arpes", "2508.13845", "ARPES", "Eliashberg-函数", "SrTiO3", "arpes", "wikilink", "最大熵法", "石墨烯", "贝叶斯反演", "贝叶斯推断"]
source_raw: "2025-2508.13845-extraction-of-the-self-energy-and-eliashberg-function-from-a.md"
growth_stage: "seedling"
confidence: 0.5
digest_level: "abstract"
---

• 蒸馏完成。产物已落盘：

  - 路径：`knowledge/wiki/papers/2025-2508_13845-extraction-of-the-self-energy-and-eliashberg-function-from-arpes.md`
  - 结构：五要素齐全（研究问题 / 背景 / 方法 / 发现 / 局限与开放方向），摘要级（digest_hint=abstract），无 frontmatter，供管线注入 `source_raw` / `digest_level`
  - 纪律核对：
    - 全文档约 1200 字，超过 200 字质量门
    - 引用均用 `[[wikilink]]`（[[ARPES]]、[[最大熵法]]、[[贝叶斯推断]]、[[Eliashberg-函数]]、[[SrTiO3]]、[[石墨烯]] 等）
    - 唯一保留的数值 `npj Comput. Mater. 12, 172 (2026)` 直接来自 raw 原文，未编造任何摘要未给出的参数
    - 方法节按摘要级从简：未虚构温度/分辨率等参数表，并在开放方向节明确标注「如需方法卡须回全文核对原值」
    - 挂课题点：ΔΣ(ω) 重构方法可作文案 `general-moire-strong-field-probe-20260726` 的定量反演工具储备


## 研究方法（方法卡）
<!-- methods-backfill:v1 -->
**方法**：xARPES（最大熵-贝叶斯 ARPES 自能/Eliashberg 函数反演）

**原理**：ARPES 直接测得的是谱函数，而自能 Σ(ω) 以实部（色散重整化）与虚部（寿命展宽）的形式编码了电声子、电电子、电杂质三类相互作用贡献；从谱函数反演 Eliashberg 函数是典型病态逆问题，旧做法须把能带线性化并对参数手工赋值，主观误差大。xARPES 把最大熵法（MEM）推广到 curved dispersion（弯曲色散）体系：以最大熵先验对反演解做正则化，在拟合谱函数的同时求解 Eliashberg 函数；再引入贝叶斯推断对模型参数与超参数做联合优化，得到自洽且带不确定度估计的解，从而把 ΔΣ(ω) 及各散射通道贡献一致地提取出来。在 SrTiO3 二维电子液与锂掺杂石墨烯两套独立高质量实验数据上，分别提取的 Eliashberg 函数达到前所未有的一致性，验证了该数值流程的稳健性。

**林赛理解**：

在 general-moire-strong-field-probe-20260726 的语境里，这套 ΔΣ(ω) 重构是少数能把实验谱定量反演为微观散射核（Eliashberg 函数）的工具：若把强场/超快探测得到的瞬态谱函数变化喂给同类最大熵-贝叶斯反演，就有望把瞬态电声耦合强度做成可标定、带误差棒的观测量，为莫尔体系强场探针提案提供定量反演的方法学储备；它同时提醒我，ARPES 端任何『耦合变强/变弱』的结论都应走这种贝叶斯反演路线，而不是目测色散与展宽就下判断。

**参数表**：

| 参数 | 数值 | 出处 |
| --- | --- | --- |
| 方法载体 | xARPES 代码 | 本文 |
| 反演目标量 | 自能 ΔΣ(ω) 与 Eliashberg 函数 | 本文 |
| 散射通道分解 | 电声子 / 电电子 / 电杂质 三通道 | 本文 |
| 核心数值手段 | 最大熵法推广至弯曲色散 + 贝叶斯推断联合优化 | 本文 |
| 验证体系 | SrTiO3 二维电子液与锂掺杂石墨烯（两套独立高质量数据） | 本文 |
| 发表信息 | npj Comput. Mater. 12, 172 (2026) | 本文 |
| arXiv 编号 | 2508.13845 | 2508.13845 |

**适用边界**：适用于拥有高质量 ARPES 谱函数并能给出可靠色散模型的体系（弱信号或色散建模差时病态性会放大）；本卡基于摘要级信息撰写、未含温度/分辨率等具体数值参数，引用任何原值前须回 arXiv 2508.13845 全文核对。
**代表作**：van Waas, Berthod, Berges, Marzari, Dil, Poncé, npj Comput. Mater. 12, 172 (2026)（arXiv:2508.13845）
*方法卡回补 2026-11-01*

<!-- linsai-wikilinks -->
## 关联概念

- [[2025-2508_13845-extraction-of-the-self-energy-and-eliashberg-function-from-arpes]]
- [[2508.13845]]
- [[ARPES]]
- [[Eliashberg-函数]]
- [[SrTiO3]]
- [[arpes]]
- [[wikilink]]
- [[最大熵法]]
- [[石墨烯]]
- [[贝叶斯反演]]
- [[贝叶斯推断]]
<!-- /linsai-wikilinks -->

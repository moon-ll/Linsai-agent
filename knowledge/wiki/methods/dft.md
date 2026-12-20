---
title: "第一性原理DFT能带计算（含磁序薄膜体系）"
type: "methods"
created: "2026-10-09T23:42:33Z"
updated: "2026-12-12T00:54:27Z"
tags: ["方法学", "#type/method"]
related: ["2024-2408.08835-altermagnetism-in-the-layered-intercalated-transition-metal", "2408.08835", "2503.16670", "Altermagnetism in the layered intercalated transition metal dichalcogenide CoNb4Se8", "CoNb4Se8 层状交变磁性化合物的电子结构（ARPES+DFT）", "DFT计算", "arpes", "dmft", "交变磁体", "自旋劈裂", "量子度规"]
source_raw: ""
growth_stage: "mature"
confidence: 0.5
updated_at: "2026-12-12T00:54:27Z"
settled_count: 4
---

<!-- methods-settle:v1 -->

## 原理

基于自洽求解Kohn-Sham方程的（自旋极化）DFT能带计算获取含磁序体系电子结构：在偶数层EuSn2As2薄膜中确认II型倾斜表面Dirac态，在偶数层MnBi2Te4中给出隐藏贝里曲率偶极与量子度规偶极的真实量级及带边热点能带位置；对层状插层过渡金属化合物可揭示动量依赖、符号交变（k与-k反号）的自旋劈裂能带作为交变磁性能带指纹并与实验费米面/能带定量对照；新证据表明该方法可扩展至子晶格分辨的自旋极化能带分析（如Mn3Ge，分辨各子晶格的对称性与自旋劈裂贡献），并可验证结构自由度（单层钙钛矿八面体旋转）对交变磁性波对称性与动量自旋劈裂幅度的调控，以及确认反铁磁单层（Cr2XYO的Néel基态）的热/动力学/力学稳定性并计算其多压电系数；同时支持以逆Lieb几何判据和批量Heusler计算开展高通量DFT材料筛选（'从几何motif到真实材料'范式）。

## 参数表

| 参数 | 数值 | 出处 |
| --- | --- | --- |
| PBE泛函带隙偏差 | 3d氧化物典型低估30-50% | [1] Perdew, Burke, Ernzerhof, PRL 77, 3865 (1996) |
| DFT+U有效U | U_eff = U − J（Dudarev简化方案） | [2] Dudarev et al., PRB 57, 1505 (1998) |
| D3色散修正 | C6系数 + BJ阻尼；层间结合定量必需 | [3] Grimme et al., J. Comput. Chem. 32, 1456 (2011) |
| cRPA低能模型U | 从全谱W中筛出W_C构造低能模型U（应用实例：1T-TaS₂ U_eff=0.4 eV） | arXiv:2510.26584 |

## 适用边界

结果依赖交换关联泛函近似与磁结构建模——薄膜情形需设定slab层厚、层宇称及层间磁序（表面Dirac态与几何偶极量级对磁构型敏感），交变磁体的动量自旋劈裂由磁对称性主导且对磁序与八面体旋转等结构自由度的设定敏感，PBE带隙绝对值不可定量外推、激子/强关联激发需GW+BSE或tdDMFT、磁性体系必须开自旋极化；大超胞计算成本高且属基态近似需与ARPES/输运实验交叉验证；高通量筛选受几何结构判据完备性与批量计算精度限制，命中候选仍需逐体系精细DFT与实验验证确认。

## 代表作

- arXiv:2502.16463
- arXiv:2510.23971
- arXiv:2408.08835
- arXiv:2503.16670
- arXiv:2508.04839
- arXiv:2609.14051
- arXiv:2612.07171
- arXiv:2612.07963

## 证据日志

- 2026-10-09｜r62｜仅简报｜[paper:2025-2502.16463-quantum-metric-non-linear-hall-effect-in-an-antiferromagneti] 第一性原理DFT能带计算（含磁序薄膜体系）：确认EuSn2As2偶数层薄膜中II型表面Dirac态的存在及其倾斜参数。
- 2026-10-09｜r62｜仅简报｜[paper:2025-2510.23971-nonlinear-layer-hall-effect-and-detection-of-the-hidden-berr] 第一性原理能带计算：在偶数层MnBi2Te4上给出隐藏贝里曲率偶极与量子度规偶极的真实量级及带边热点的能带位置。
- 2026-10-24｜r89｜仅简报｜[paper:2024-2408.08835-altermagnetism-in-the-layered-intercalated-transition-metal] 自旋极化 DFT 能带计算：揭示动量依赖、符号交变（k 与 -k 反号）的自旋劈裂能带，给出交变磁性的能带指纹。
- 2026-10-24｜r89｜仅简报｜[paper:2025-2503.16670-electronic-structure-of-a-layered-altermagnetic-compound-con] 自旋极化DFT计算：确定反铁磁基态与对称性主导的动量依赖自旋劈裂，并与实验费米面/能带定量对照。
- 2026-10-31｜r103｜仅简报｜[paper:2025-2508.04839-inverse-lieb-materials-altermagnetism-and-more] 高通量DFT几何判据材料筛选：以逆Lieb几何为结构判据在晶体数据库中系统检索候选家族，是'从几何 motif 到真实材料'的可复用筛选范式。
- 2026-10-31｜r103｜仅简报｜[paper:2026-2609.14051-large-spin-splitting-metallic-altermagnets-from-machine-lear] 高通量DFT筛选：对四方Heusler化合物批量计算磁性序与能带自旋劈裂，快速锁定金属变磁体候选
- 2026-12-12｜r1｜仅简报｜[paper:2026-2612.07171-sublattice-resolved-transport-and-tunable-momentum] 第一性原理电子结构计算（DFT）：提供Mn3Ge子晶格分辨的自旋极化能带与对称性信息。
- 2026-12-12｜r1｜仅简报｜[paper:2026-2612.07963-structural-control-of-altermagnetic-wave-symmetry-] 第一性原理电子结构计算（DFT）：验证单层钙钛矿中八面体旋转诱导的动量依赖自旋劈裂及其幅度。
- 2026-12-12｜r1｜仅简报｜[paper:2026-2612.16484-symmetry-driven-multipiezo-effect-with-five-coexis] 第一性原理DFT计算：确认Cr2XYO单层的热/动力学/力学稳定性及Néel反铁磁基态，并计算压电系数

<!-- /methods-settle:v1 -->

<!-- linsai-wikilinks -->
## 关联概念

- [[2024-2408.08835-altermagnetism-in-the-layered-intercalated-transition-metal]]
- [[2408.08835]]
- [[2503.16670]]
- [[Altermagnetism in the layered intercalated transition metal dichalcogenide CoNb4Se8]]
- [[CoNb4Se8 层状交变磁性化合物的电子结构（ARPES+DFT）]]
- [[DFT计算]]
- [[arpes]]
- [[dmft]]
- [[交变磁体]]
- [[自旋劈裂]]
- [[量子度规]]
<!-- /linsai-wikilinks -->

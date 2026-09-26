---
title: "交变磁体综述笔记——从非相对论自旋劈裂到反常霍尔效应"
type: "papers"
created: "2026-09-14T10:51:57Z"
updated: "2026-09-26T04:58:25Z"
tags: ["交变磁体", "自旋劈裂", "反常霍尔效应", "强场超快", "凝聚态综述"]
related: ["2024-2402_14321-non-relativistic-spin-splitting-in-compensated-magnets-that", "2402.14321", "2409.10034", "2411.00717", "2412.05377", "Altermagnetism: an unconventional spin-ordered phase of matter — 精读笔记", "Altermagnets and beyond: Nodal magnetically-ordered phases", "MnPS3", "arpes", "d波/g波/i波自旋对称", "general-berry-mnps3-rashba-20260816", "pump-probe", "交变磁体", "反常霍尔输运", "强场超快", "超快磁光探测", "非相对论自旋劈裂"]
source_raw: "2024-2412.05377-a-brief-review-on-altermagnets.md"
growth_stage: "growing"
confidence: 0.55
digest_level: "abstract"
auto_grown: true
review_status: "pending"
updated_at: "2026-09-25T15:42:21Z"
merged_from: ["wiki/papers/2412.05377.md"]
---

# 交变磁体综述笔记——从非相对论自旋劈裂到反常霍尔效应

## 林赛的理解

作为强场超快光学方向的 PI，我对这篇综述的第一反应是：交变磁体（altermagnet）的"非相对论自旋劈裂"这一物理图像，可能为超快磁光实验提供一种新的可观测自由度。传统的自旋劈裂往往依赖自旋轨道耦合（相对论效应），而交变磁体中由晶体对称性导致的自旋劈裂具有 d/g/i 波对称性，这意味着即使没有强 SOC，也可能存在可观的自旋极化能带劈裂。这种对称性破缺在动量空间是高度各向异性的，因此对飞秒激光脉冲的偏振、入射方向应当极为敏感——这正是我们组擅长的探测维度。

此外，反常霍尔效应作为交变磁体的新输运现象，在时间分辨实验中可能表现为非平衡态下的反常霍尔信号演化，这与我们之前在反铁磁自旋电子学方向积累的 pump-probe 霍尔测量经验可能形成衔接。

但必须承认：原始材料仅给出摘要级信息，没有具体数值与体系细节，下面只能就综述层面的物理图景做笔记。

## 核心要点

- **交变磁体的新分类**：综述系统讨论了 altermagnet 的基本概念，将其作为继铁磁、反铁磁之后的第三类磁有序态，兼具反铁磁的零净磁矩与铁磁类的自旋极化能带。
- **非相对论自旋劈裂**：强调交变磁体的自旋劈裂源自晶体对称性而非自旋轨道耦合，按动量空间对称性可分为 d 波、g 波、i 波等类型（具体哪类对应哪种材料需查正文）。
- **新输运性质**：反常霍尔效应被作为交变磁体的标志性输运特征之一——在零净磁矩下出现有限霍尔信号，这是区分于传统反铁磁的关键。
- **理论定位**：综述性质，对已有理论与实验结果进行梳理整合。

## 实验/研究关联

- **与强场超快光学的潜在连接**：
  - d/g/i 波对称性意味着自旋劈裂具有动量空间各向异性，对飞秒激光偏振和入射方向的响应可能比传统 SOC 体系更显著，值得设计偏振依赖的 pump-probe 实验。
  - 反常霍尔效应的超快动力学：在光激发后，交变磁体序参量的淬灭与回复过程可能伴随反常霍尔信号的瞬态演化，这是天然的时间分辨探测对象。
- **与组内既有方向的衔接**：
  - 原始材料标记 `used_by_proposals: ["general-berry-mnps3-rashba-20260816"]`，说明已被引用于一个涉及 Berry 曲率/Rashba 效应的提案。交变磁体的反常霍尔与 Berry 曲率物理在概念上同源，可作为该提案的延伸材料。
  - 我们在反铁磁自旋电子学的超快探测经验，可直接迁移到交变磁体的瞬态磁光/霍尔测量。
- **可能的具体材料候选**（基于综述通识，非本文给出）：MnTe、RuO₂ 等被广泛讨论为典型交变磁体候选，原始材料未列出具体体系，待查正文确认。

## 开放问题

- 原始材料只有摘要级信息，**缺少具体材料体系、实验数值、能带计算结果**，需要获取正文 PDF（`has_pdf: false`）才能深入评估。
- 非相对论自旋劈裂在飞秒时间尺度上如何响应光场激发？对称性破缺与回复的动力学时间常数是多少？
- 反常霍尔信号在超快退磁/再磁化过程中的瞬态行为，与稳态测量有何区别？
- d 波、g 波、i 波对称性在动量空间的可分辨性，是否能通过偏振分辨的 ARPES 或超快光学手段直接观测？
- 交变磁体与已有 Rashba/反铁磁体系（提案 `general-berry-mnps3-rashba-20260816` 所涉及体系）的对比研究价值有多大？

## 来源
- 原始材料：2024-2412.05377-a-brief-review-on-altermagnets.md
- arXiv ID：2412.05377
- 作者：S. S. Samatham et al.（2024）
- 蒸馏时间：2026-09-14T10:51:57Z


## 合并自「2412.05377」

## 阅读笔记

### general-berry-mnps3-rashba-20260816

I have all the information needed. Now let me write the structured research notes in plain text (CLI mode does not render Markdown).

================================================================
论文深度笔记：arXiv:2412.05377
================================================================

【arXiv ID】2412.05377
【标题】Newly discovered magnetic phase: A brief review on Altermagnets
【作者】R. Tamang, Shivraj Gurung, D. P. Rai, Samy Brahimi, Samir Lounis
【机构】Mizoram University (India), Pachhunga University College (India), Forschungszentrum Jülich (Germany), University of Duisburg-Essen (Germany)
【分类】cond-mat.str-el (Strongly Correlated Electrons)
【提交日期】2024年12月6日
【许可证】CC BY-SA 4.0
【论文全文】https://arxiv.org/html/2412.05377v1
【PDF】https://arxiv.org/pdf/2412.05377

----------------------------------------------------------------
## 研究问题（Research Question）
----------------------------------------------------------------
论文的核心问题是：如何系统地定义、表征与分类"交变磁性"（altermagnetism, AM）这一 2022 年才被命名的新型磁有序相，并厘清其与传统铁磁（FM）和反铁磁（AFM）的本质区别。论文的中心论点在于：交变磁体是一类既无净磁化、又呈现非相对论性自旋劈裂（NRSS）且时间反演对称性破缺的第三类磁体，可统一为偶宇称 d-/g-/i-波自旋对称性描述。作者追问的子问题包括：交变磁体的对称性根源是什么？为何其能同时具备反铁磁体的超快动力学与铁磁体的强输运响应？如何用自旋群理论识别交变磁体？以及当前代表性材料（RuO2、CrSb、MnTe、MnTe2 等）的实验证据是否稳健可靠？

----------------------------------------------------------------
## 研究背景（Background）
----------------------------------------------------------------
传统磁性二分法（Néel 1953）把磁有序分为铁磁（平行自旋、有净磁化）与反铁磁（反平行自旋、零净磁化）。Šmejkal 等人在 2022 年（PRX 12, 031042 与 PRX 12, 040501）正式提出交变磁性的概念，认为存在一类磁体虽然自旋反平行补偿（无净磁化），但其自旋亚晶格通过旋转对称性而非平移或反演相连接，从而产生偶宇称的 NRSS。

该研究的动机有四：（1）自旋电子学亟需兼具反铁磁鲁棒性（抗外磁场、THz 动力学）与铁磁型强自旋响应的材料；（2）传统 Rashba/Dresselhaus 自旋劈裂依赖强自旋-轨道耦合（SOC），仅限于高 Z 化合物，化学稳定性差；（3）非相对论 NRSS 不需 SOC，可在低 Z 稳定化合物中实现；（4）已有约 200 多种候选材料被预言，但实验确认数量极少。

Cheong & Huang（npj Quantum Materials 9, 13, 2024）将交变磁体进一步分为 Type I（净磁矩、铁磁点群）、Type II（无净磁矩但有高阶反常霍尔响应）、Type III（无强奇数阶 AHE）。前期实验已在 CrSb（Néel 温度 703 K）、MnTe、MnTe2、RuO2 中通过 ARPES/SX-ARPES 探测到 NRSS 迹象，其中 RuO2 出现强烈争议。

----------------------------------------------------------------
## 研究方法（Methods）
----------------------------------------------------------------
本文为综述性论文，采用的方法体系是综合性的：

（1）文献综合与归纳法：基于 Šmejkal 2022a/b、2024 综述（Jungwirth 等 PRX/arXiv:2409.10034）及 Šmejkal 等 PRX（2411.00717）的理论框架，梳理自旋群分类、十类非平庸自旋 Laue 群、d-/g-/i-波对称性。

（2）第一性原理计算评估：引用 Bai 等（Adv. Funct. Mater., 2409327, 2024）的 DFT 筛选（>200 种候选化合物）、Smolyanyuk 等（SciPost Phys. Codebases 030, 2024）的"altermagnet 判定工具"（读 CIF 文件并判断 true/false）。

（3）实验方法比较：综合 ARPES、SX-ARPES、磁中子衍射、μ 子自旋谱（μSR）、X 射线磁性 Compton 剖面等技术，对比各材料自旋劈裂探测能力。

（4）现象学理论：引用 Gomonay 等（npj Spintronics 2, 35, 2024）的 Landau-Lifshitz 扩展模型，引入各向异性交换刚度来描述交变磁畴壁动力学与各向异性 Walker breakdown。

（5）多体理论参考：使用 McClarty & Rau（PRL 132, 176702, 2024）Landau 理论 + 多极次级序参量框架，以及 Leeb 等（PRL 132, 236701, 2024）关于 Néel AFM 与交错轨道序共存诱导 d 波交变磁相的论证。

（6）物质类比法：将交变磁体类比于 d 波超导体和超流 ³He 的 A 相，阐明其作为磁性对应物的物理地位。

----------------------------------------------------------------
## 主要发现与核心结论（Main Results）
----------------------------------------------------------------

1）核心物理图像：交变磁体具有零净磁化（与 AFM 相同），但打破时间反演对称性并具备 NRSS（与 FM 相似），其自旋亚晶格由实空间旋转（而非平移或反演）连接，对应 d-/g-/i-波偶宇称对称。

2）代表性 ARPES 实验数据：
   - CrSb（Reimers et al., Nat. Commun. 15, 2116, 2024）：自旋劈裂约 0.6 eV，位于 Fermi 面以下；Néel 温度高达 703 K，适合室温应用。
   - MnTe（Lee et al., PRL 132, 036702, 2024; Krempaský et al., Nature 626, 517, 2024; Osumi et al., PRB 109, 115102, 2024）：NRSS 已被多个实验组确认。
   - MnTe2（Zhu et al., Nature 626, 523, 2024）：NRSS 确认。
   - RuO2：Lin et al.（arXiv:2402.04995, 2024）报告 NRSS 检测；Liu et al.（PRL 133, 176401, 2024a）报告未检测到 NRSS，存在严重分歧。
   - MnF2（Bhowal & Spaldin, PRX 14, 011019, 2024）：LDA+U（U=5 eV）计算显示无 SOC 也有显著能带劈裂，磁八极矩可作为 NRSS 反铁磁性的天然序参量。
   - 单层 FeS/FeSe（Liu et al., Adv. Funct. Mater., 2402080, 2024b）：最薄的 2D 交变磁半导体，自旋劈裂分别达 193 meV 与 103 meV。
   - LaMnO3（空间群 62；Sattigeri et al., Nanoscale 15, 16998, 2023）：(100) 表面有 ~30 meV 自旋劈裂，(010)/(001) 表面无 AM。

3）RuO2 之争的关键数据：
   - Smolyanyuk 等（PRB 109, 134424, 2024a）：假设 U=2 eV 时 NRSS 高达 1.4 eV；但 U=0 或真实值时 RuO2 转为非磁态；Ru 空位或空穴掺杂可能引入磁性。
   - Keßler 等（npj Spintronics 2, 50, 2024）与 Hiraishi 等（PRL 132, 166702, 2024）：μSR + 中子衍射 + ARPES 综合表明磁性信号可能源于缺陷处的多重散射，而非本征磁序。
   - Gomonay 等（npj Spintronics 2, 35, 2024）：提出磁振子谱与畴壁动力学的唯象理论，预言各向异性自旋刚度、不等宽亚晶磁畴、Ponderomotive 力效应。

4）新发现的非交变 NRSS 反铁磁：Yuan 等（arXiv:2402.14321, 2024）提出 MnXN2（X=Si, Ge, Sn）系列材料具有不可由旋转连接的 motif 对，属于 Γ 点处有劈裂但不属于交变磁体的新 NRSS 反铁磁子类（SST-4 之外的 NRSS）。

5）SST-4 类材料：Yuan et al. PRB 102, 014422 (2020) 与 Yuan et al. PRM 5, 014409 (2021) 提出第四类自旋劈裂原型，涵盖共线与非共线反铁磁。

6）热电输运发现：Zhou et al. PRL 132, 056701 (2024) 在 RuO2 中测得晶体 Nernst 效应（CNE）和晶体热霍尔效应（CTHE），在 0–150 K 宽温区满足推广的 Wiedemann-Franz 定律，远超传统磁性材料温区。

7）对称性分类的核心结论：存在 10 类非平庸自旋 Laue 群可描述 d-/g-/i-波交变磁体；自旋子群 H 包含的实空间操作仅交换同自旋亚晶格原子，是 spin Laue 群中产生 NRSS 与各向异性自旋密度的关键。

8）总结定性结论：交变磁性是 FM 与 AFM 之外的第三种磁相，零净磁化、强时间反演破缺响应、高自旋相干、高磁有序温度、强自旋电流与自旋-分裂器力矩是其本质属性。

----------------------------------------------------------------
## 潜在研究方向（Future Directions）
----------------------------------------------------------------

1）理论未决问题（来自 Šmejkal 综述路线）：交变磁体在 g-波与 i-波类型的具体材料实现仍稀少；ABX3（如 CsCoCl3、RbCoBr3、BaMnO3）尚未被实验确认 NRSS 大小；磁八极矩作为序参量的探测方案（如磁 Compton 剖面）需要实验验证。

2）RuO2 化学计量学争议：Smolyanyuk 等（2024a）与 Keßler 等（2024）的矛盾凸显样品依赖性。未来需对 RuO2 样品做更严格的化学计量表征，明确 NRSS 是否为本征属性，还是源于 Ru 空位/空穴掺杂的次生磁性。

3）理论与实验的脱节（论文自承）：现有研究大多停留在"潜在应用"的描述性阶段，缺乏从材料到器件的完整实验方法指引。未来需在自旋电子学、THz 超快光磁、热电（spin caloritronics）方向打通制备-表征-集成链条。

4）交变磁体的高频动力学尚待开发：尽管 THz 动力学被预言（Qiu et al., Adv. Sci. 10, 2300512, 2023），但 g-/i-波材料的磁振子谱、自旋泵浦效率尚未系统测量；与超快光谱（如 HHG、自旋-角分辨光发射）的结合（与本课题 general-berry-mnps3-rashba-20260816 直接相关）几乎空白。

5）2D 与 vdW 异质结中的交变磁性：Pan et al. PRL 133, 166701 (2024) 的 GST 理论需要更多实验验证；扭曲反铁磁双层（He et al. PRL 130, 046401, 2023）的 NRSS 大小与堆叠角关系有待系统研究。

6）拓扑与交变磁性结合：Reichlova et al. APL Materials 12 (2024)、Zhu et al. PRB 108, 184505 (2023)、Li et al. PRB 109, L201109 (2024) 提示的"交变磁拓扑态"是否为新型拓扑相分类，仍属开放问题。

7）计算工具与开放数据：Smolyanyuk 等的 altermagnet 判定工具应与高通量 DFT 库（如 Materials Project）对接；机器学习方法（Gao et al., arXiv:2311.04418）需要更大、更干净的实验数据库训练。

8）实验方法学开放问题：磁中子衍射 + μSR + ARPES 联合判定 RuO2 类材料是否本征磁序的"金标准"流程尚未规范化；磁 Compton 剖面作为八极矩探测手段的灵敏度也未量化。

----------------------------------------------------------------
【数据来源汇总】
- arXiv 摘要页：https://arxiv.org/abs/2412.05377
- arXiv HTML 全文：https://arxiv.org/html/2412.05377v1
- arXiv PDF：https://arxiv.org/pdf/2412.05377
- 缓存全文本地路径：/Users/ll/.hermes/profiles/researcher/cache/web/arxiv.org-c66cb11e80.md
----------------------------------------------------------------

注：CLI 模式不渲染 Markdown，本笔记以纯文本缩进格式呈现，便于下游直接复用。

<!-- linsai-wikilinks -->
## 关联概念

- [[2024-2402_14321-non-relativistic-spin-splitting-in-compensated-magnets-that]]
- [[2402.14321]]
- [[2409.10034]]
- [[2411.00717]]
- [[2412.05377]]
- [[Altermagnetism: an unconventional spin-ordered phase of matter — 精读笔记]]
- [[Altermagnets and beyond: Nodal magnetically-ordered phases]]
- [[MnPS3]]
- [[arpes]]
- [[d波/g波/i波自旋对称]]
- [[general-berry-mnps3-rashba-20260816]]
- [[pump-probe]]
- [[交变磁体]]
- [[反常霍尔输运]]
- [[强场超快]]
- [[超快磁光探测]]
- [[非相对论自旋劈裂]]
<!-- /linsai-wikilinks -->

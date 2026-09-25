---
title: "CrSb 交变磁费米面的 Shubnikov-de Haas 振荡研究（68 T 强场磁输运）"
type: "papers"
created: "2026-09-16T10:52:16Z"
updated: "2026-09-25T15:43:20Z"
tags: ["交变磁", "强场磁输运", "Shubnikov-de Haas", "CrSb", "费米面", "自旋劈裂", "g-wave"]
related: ["altermagnetism", "order-parameter ultrafast readout", "spintronics", "强场超快光学"]
source_raw: "2026-2602.24033-fermi-surface-studies-of-altermagnetic-crsb-from-shubnikov-d.md"
growth_stage: "growing"
confidence: 0.7
digest_level: "abstract"
auto_grown: true
review_status: "pending"
updated_at: "2026-09-25T15:43:20Z"
merged_from: ["wiki/papers/2602.24033.md"]
---

# CrSb 交变磁费米面的 Shubnikov-de Haas 振荡研究（68 T 强场磁输运）

## 林赛的理解

作为强场超快光学 PI，我第一眼看到这个工作的兴奋点不在 SdH 振荡本身，而在于 **68 T 脉冲磁场 + 微加工单晶磁输运** 这套实验栈——它和我们组熟悉的强场太赫兹/光学泵浦几乎共享同一条实验技术链，只是把"光学探测"换成了"输运电极"。这篇 arXiv:2602.24033 的核心命题是：在 CrSb 中用输运手段**直接看到**了交变磁（altermagnet）的 g-wave 费米面，并定下 1.2 eV 的自旋劈裂、700 K 的奈尔温度。

从我的视角出发，这篇工作有三层意义：
1. **强场工具的复用价值**——68 T 准静态脉冲场足以让 CrSb 的载流子进入量子极限边界（具体 Landau 能级填充数要算），让 SdH 振荡可被解析；这种"脉冲磁体 + 微纳器件"的范式完全可平移到我们做超快强场泵浦后的非平衡输运读出。
2. **1.2 eV 自旋劈裂的能量标度**——这个数值落在我日常做近红外/可见光泵浦-探测的能量窗口里，意味着 1.55 μm（约 0.8 eV）和 800 nm（1.55 eV）波段都可能与劈裂能带间激发共振，这一点与被引用的"general-order-parameter-ultrafast-readout"提案方向高度吻合。
3. **g-wave 交变磁序与超快动力学**——交变磁的对称性介于铁磁和反铁磁之间，序参量的非平庸对称性意味着超快光激发后会出现传统反铁磁不具备的光学选择定则和相干声子模式，这正是我们想用超快光学"读出"的目标。

## 核心要点

- **材料体系**：CrSb 单晶，微加工器件；奈尔温度 T_N = 700 K（远高于室温，工艺友好）。
- **实验手段**：68 T 强磁场下的 Shubnikov-de Haas（SdH）振荡磁输运测量 + 第一性原理计算联合解析。
- **核心结论**：实验 + 理论共同确认 CrSb 的费米面具有 **g-wave 交变磁（altermagnetic）** 对称性。
- **关键定量结果**：自旋劈裂能量 Δ ≈ **1.2 eV**（注意：原始摘要未给出测量不确定度与温度依赖，需查正文）。
- **关联背景**：该工作被标注为项目 "NSFC-强场超快" 候选文献，且被提案 *general-order-parameter-ultrafast-readout-20260727* 引用。

## 实验/研究关联

- **强场平台对位**：68 T 脉冲磁体 + 微纳器件 + 低温输运——这与我组可能的强场-超快联用方案在硬件上几乎同源（脉冲磁体、微纳电极、低温恒温器）。如果未来想做"强场下 CrSb 的太赫兹/光学响应"，本工作的费米面拓扑与 SdH 频率是直接可用的输入。
- **能量匹配的自旋劈裂读出**：1.2 eV 落在我们常规钛宝石/OPA 泵浦波段的可及范围。理论上可以用 **≈ 1.55 eV（800 nm）附近的单光子激发** 直接去耦合自旋劈裂的两支能带，这为超快光学读出交变磁序参量提供了能带尺度的可行性依据——正好呼应 *general-order-parameter-ultrafast-readout* 提案。
- **高 T_N 的工艺优势**：700 K 奈尔温度意味着样品制备和器件加工不需要低温保护，激光加热也难以擦除磁序，**适合做高平均功率/高重频的超快实验**，这一点与依赖低温的反铁磁（如 MnF₂、NiO）形成对比。
- **g-wave 序参量的对称性指纹**：交变磁的 d-wave/g-wave 对称性会在 Raman/THz 选律上留下独特印记，可与我们的非线性光学/二次谐波产生（SHG）超快测量方向互补。
- **NSFC 强场超快方向契合度**：摘要级元数据直接挂在我组的方向标签下，说明文献服务已经把它筛为本方向高优文献。

## 开放问题

- **1.2 eV 自旋劈裂的温度、应变、化学替代依赖**：原始摘要未给出。CrSb 中 Sb 位或 Cr 位掺杂是否能把 Δ 调到与 1.55 eV 泵浦光子共振？这是决定超快读出信噪比的关键参数。
- **68 T 是准静态还是脉冲**：摘要只写"68 T"，未明示是否使用破坏性脉冲磁体。若是脉冲场，时间尺度 ~ms–μs，是否能同步上超快光泵浦？这一点决定能否做"超快 + 强场"的同时驱动。
- **g-wave 序参量的超快动力学**：交变磁序如何在 fs–ps 时间尺度上被光场淬灭、振荡、恢复？是否存在类似自旋重取向的相干模？摘要未涉及。
- **非平衡态费米面**：强光激发下电子温度远高于晶格温度时，1.2 eV 自旋劈裂是否仍然稳定？SdH 实验给出的是平衡态费米面，**瞬态费米面重整**是我们组应当率先回答的问题。
- **微加工对 CrSb 表面/界面磁性的影响**：摘要提到"microfabricated single crystal"，但未交代器件制备过程中是否引入损伤层或界面反演对称性破缺——这直接影响 SHG 类光学读出信号的本底。
- **走向器件的鸿沟**：CrSb 是否可外延生长？是否与现有半导体工艺兼容？摘要完全未触及。

## 来源
- 原始材料：2026-2602.24033-fermi-surface-studies-of-altermagnetic-crsb-from-shubnikov-d.md
- arXiv ID：2602.24033
- 蒸馏时间：2026-09-16T10:52:16Z


## 合并自「2602.24033」

## 深度解析

（来自简报深度分析）

## 阅读笔记

### general-order-parameter-ultrafast-readout-20260727

资料已经非常充分。已确认：

- **论文**: arXiv:2602.24033v2（2026-09-07 v2, v1 提交于 2026-02-27）
- **标题**: Fermi-surface studies of altermagnetic CrSb from Shubnikov-de Haas oscillations
- **作者**: Sajal Naduvile Thadathil, Beat Valentin Schwarze, Jaafar Ansari, Tommy Kotte, Sven Luther, Marc Uhlarz, Rafael Gonzalez-Hernandez, Libor Šmejkal, Thanassis Speliotis, Markéta Žáčková, Jiří Pospíšil, Christoph Müller, Dominik Kriegner, Helena Reichlová, Joachim Wosnitza, Toni Helm
- **机构**: HZDR Dresden + TU Dresden + MPI CPfS + Prague + Colombia
- **关键数据**: 68 T 脉冲强场，微结构 CrSb 单晶（32×2.4×130 μm³），能带计算 LSDA+SOC，GGA（GGA+U/mBJ 不改善），α±/β± 四条带穿过费米面，cyclotron mass ~1 m_e，F1 ≈ 1640 T，B∥c 角依赖，Berry phase 非平庸

现在按要求生成五维度结构化笔记。

---

# 论文深度笔记：arXiv:2602.24033

**题目**: Fermi-surface studies of altermagnetic CrSb from Shubnikov-de Haas oscillations
**作者**: Sajal Naduvile Thadathil, Beat Valentin Schwarze, Jaafar Ansari, Tommy Kotte, Sven Luther, Marc Uhlarz, Rafael Gonzalez-Hernandez, Libor Šmejkal, Thanassis Speliotis, Markéta Žáčková, Jiří Pospíšil, Christoph Müller, Dominik Kriegner, Helena Reichlová, Joachim Wosnitza, Toni Helm
**机构**: Hochfeld-Magnetlabor Dresden (HLD-EMFL)、TU Dresden、MPI for Chemical Physics of Solids (Dresden)、Charles University Prague、Institute of Physics ASCR、Universidad del Norte、Demokritos
**版本**: v2 2026-09-07（v1 提交于 2026-02-27，11 页 12 图）
**领域**: cond-mat.mtrl-sci, cond-mat.other
**DOI**: https://doi.org/10.48550/arXiv.2602.24033

---

## 研究问题（Research Question）

本文的核心问题是：**能否通过极端强场下的磁量子振荡（Shubnikov–de Haas, SdH）实验在体相（bulk）层面验证交变磁体（altermagnet, AM）CrSb 理论预言的 g-wave 动量依赖自旋劈裂费米面拓扑，并定量重建其多带电子结构？** 具体而言，研究者聚焦三个层层递进的子问题：（i）CrSb 费米面在 0–68 T 强场下是否存在与 LSDA+SOC 第一性原理计算一致的 SdH 频率角依赖；（ii）实验能否提取出反映 g-wave 对称性的有效质量、贝里相位（Berry phase）、回旋共振迁移率等体相输运参数，从而与表面敏感的 ARPES 互为补充；（iii）极强磁场（远超此前 35–41.5 T）是否对解析未完全识别的 FS pocket（特别是 β⁻ 小电子口袋和 ~500 T 处的反常低频信号）至关重要。论文的中心论点是：**实验测得的 SdH 频率谱、角依赖、有效质量均与 g-wave AM 序下的 LSDA+SOC 能带计算吻合，由此首次在体相量子输运中确认了 CrSb 的 AM 费米面拓扑，且高场是分辨其多带复杂电子景观的必要手段。**

## 研究背景（Background）

交变磁体（AM）是 2022 年由 Šmejkal, Sinova, Jungwirth 在 Phys. Rev. X **12**, 031042 提出的、介于铁磁体和传统共线反铁磁体之间的"第三类磁体"——其补偿的共线磁结构与强动量依赖自旋劈裂共存，且即使无自旋-轨道耦合（SOC）也可由交换作用产生。CrSb 因其**1.2 eV 量级的强自旋劈裂**和**~700 K 的高奈尔温度**而成为室温 AM 的代表材料，与 MnTe、FeS 并列。**前人工作链**包括：Krempaský 等通过 ARPES 观察到 MnTe 中被打破的 Kramers 简并，Lee、Smejkal 等在 MnTe 中证实 AM 序，Osumi 等在 MnTe 中观测到 giant band splitting；CrSb 方面，先前已有多组量子振荡研究——35 T 下报告了数个 SdH 频率与轻有效质量（~1 m_e），41.5 T 下通过节点/反节点面全角度旋转"映射了 bulk g-wave 自旋劈裂 FS 薄片"并声称由频率劈裂模式确认了 AM 对称性。但这些早期研究的局限是：FS 的详细场/温演化"仅被部分理解"，且表面敏感的 ARPES 不能直接探测体相 FS。**本研究的动机**正是用更高场（68 T 脉冲场）+ 微结构器件化单晶，结合 LSDA+SOC DFT 计算，填补这一 bulk FS 验证空白。

## 研究方法（Methods）

**样品制备**：用 Ga-FIB 系统从体单晶切出 (32 × 2.4 × 130) μm³ 的薄片，ex-situ 转移到蓝宝石衬底，磁控溅射 ~150 nm 金层形成接触，制备出 5 个微结构器件 L1_a、L1_a′、L2_a′、L2_c、L3_c，分别对应电流沿 [2 1̄ 1̄ 0]（a）、[1̄ 2 1̄ 0]（a′）、[0001]（c）方向，能直接探测面内和面外输运。**测量**：稳态场 + 脉冲场联合至 67–68 T（HLD-EMFL），固定温度（2/6/10/16 K 等）下测纵向磁阻 R_xx，对单调背景作三次多项式扣除提取 SdH 振荡分量 ΔR，并研究其温度衰减（Lifshitz-Kosevich 拟合）以及 4.2 K 下 B 极角 θ（0° = B∥c）的旋转依赖；Hall 电阻同步测量；EDS 确认 Cr:Sb = 1:1。**第一性原理计算**：用两套 DFT 软件包——(i) VASP 风格，GGA-PBE，平面波截断 600 eV，28×28×28 k 网格，含/不含 SOC；(ii) FPLO 22.00-26，全势局域轨道最小基，LSDA 为主，并探索 GGA、mBJ、LDA+U/GGA+U（Cr-3d）和人工费米能级移动（-25 meV）。晶体学参数取自 Noda et al.，磁结构通过移除 Wyckoff 对称操作并为 Cr 引入两个反向等磁矩位点实现；标量相对论可视化 AM 行为，全相对论（含 SOC）计算能带、FS、SdH 频率；FS 用 112×112×112 细网格计算。最终选 LSDA+SOC 模型与实验最佳匹配。

## 主要发现与核心结论（Main Results）

1. **强场 SdH 振荡可观测至 12 K**：L1_a′ 中 B∥c 时，扣除背景后的 ΔR vs 1/B 在 2–16 K 范围内呈现清晰周期振荡，振幅随温度单调衰减，LK 拟合给出主频 F₁ 的有效质量 **m\* ≈ 1 m_e**，与轻回旋质量一致。  
2. **角依赖 SdH 频率与 AM 能带计算整体吻合**：在 4.2 K、脉冲场下旋转 θ，提取的 SdH 频率（25°–45° 间 F₁ ≈ 1640 T；35° 起出现 ~250 T 和 ~600–800 T 的低频分支；70°–76° 处出现 ~500 T 信号）作为 θ 的函数与 LSDA+SOC 算出的四条 AM 自旋劈裂带 α⁺、α⁻、β⁺、β⁻ 的极值轨道频率（彩色曲线）轨迹**整体一致**——这是体相量子振荡直接确认 g-wave FS 拓扑的关键证据。  
3. **揭示复杂多带各向异性结构**：DFT 计算显示 CrSb 在 AM 序下具有高度各向异性的空穴型 α 自旋劈裂带（沿 Γ-L 路径 AM 自旋劈裂接近 1 eV 尺度，沿 Γ-M-K 仅 SOC 驱动且 <0.2 eV）、复杂多连通的电子型 β⁺ 带、多个 β⁻ 小电子口袋；实验在 62 T 下对 B∥c 测得磁阻达 ~500%（L2_a′），而 B∥a 时仅约 50%，体现强烈各向异性，与 α/β 多 pocket 共存吻合。  
4. **AM 序自旋劈裂本质不可被非磁态替代**：非磁态下 CrSb 能带为自旋简并，与实验及 AM 模型观察到的 k 依赖劈裂形成鲜明基线对比，证明 AM 序必须通过两个反向等磁矩的 Cr 子格点来捕捉费米面附近的动量依赖劈裂——非磁态因能带简并无法实现。  
5. **微小但重要的不匹配**：在 70°–76° 角区间，~500 T 的低频 SdH 信号（L2_c、L3_c）目前**无法指认到任何计算极值轨道**；费米能级人工下移 -25 meV 后 α⁺ 在 ~2 kT 处吻合改善，但 β⁻ 完全消失、β⁺ 低频分支反偏离——表明需要在 DFT 中进一步优化基态（可能涉及更精确的关联处理）。

## 潜在研究方向（Future Directions）

**理论-实验差异待解决**：约 500 T 处、θ = 70°–76° 区间的未指认低频振荡提示当前 LSDA+SOC 计算可能仍低估了某些 FS 拓扑细节——需要（i）尝试更精确的关联处理（如 DMFT、QSGW）；（ii）系统地探索 LDA+U / GGA+U 参数空间（Cr-3d Hubbard U 调谐）；（iii）人工费米能级扫描以判断该信号是否来自嵌套不强的次级极值轨道。**与相邻研究的协同验证**：本研究结论可与平行工作（arXiv:2509.21303 — 35 T 下报告 Berry phase ≈ π 和 Zeeman 劈裂；arXiv:2601.19105 — Terashima et al. 41.5 T 全角度旋转确认 g-wave FS；arXiv:2603.25820 — Naduvile Thadathil et al. 65 T 电热输运）形成互证；后续应联合 STM/量子振荡/ARPES 建立完整的 AM 体-表 FS 数据库。**对阿秒/非线性光学领域的延伸价值**：CrSb 作为 1.2 eV 自旋劈裂、700 K 奈尔温度的 g-wave AM 平台，是固体高次谐波（HHG）实验读出 AM 序参量（d-wave / i-wave / g-wave 阶）的理想候选材料。本研究提供的 bulk FS 拓扑（α±/β± pocket、~1 m_e 回旋质量、各向异性磁阻）为 SBE 多带正演模型和 HHG 反演提供了关键先验。**遗留开放问题**：（a）能否在更高场（>100 T）下分辨贝里相位与 Zeeman 朗道能级劈裂的精确演化，区分拓扑与非平庸 g-wave 自旋结构贡献；（b）HLD 团队已联合 MPI CPfS 与 Prague 组，需要进一步用 FPLO 全相对论计算直接提取极值面积从而预测 Berry 相位；（c）当前聚焦费米面静态拓扑，CrSb 序参量的**超快（飞秒-阿秒）光读出**——即本课题 (general-order-parameter-ultrafast-readout-20260727) 的核心——仍是空白，本工作确立的 FS 是 HHG 反演的唯一基准面；（d）300 K 下高场 SdH 行为尚未探索，对应用型自旋电子学至关重要。

<!-- linsai-wikilinks -->
## 关联概念

- [[altermagnetism]]
- [[order-parameter ultrafast readout]]
- [[spintronics]]
- [[强场超快光学]]
<!-- /linsai-wikilinks -->

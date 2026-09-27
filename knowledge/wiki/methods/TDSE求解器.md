---
title: "TDSE求解器"
type: "methods"
created: "2026-06-17T12:40:33Z"
updated: "2026-09-27T04:59:24Z"
tags: ["计算方法", "TDSE", "数值模拟", "type/method", "topic/HHG", "status/mature", "status/growing"]
related: ["2012.10328", "2020-2012_10328-deep-learning-and-high-harmonic-generation", "2024-s41467-024-44775-5-spatiotemporal-imaging-and-shaping-of-electron-wave-function", "2026-2604_06703-strong-field-ionization-of-atoms-with-bright-squeezed-vacuum", "2312.14174", "2409.03622", "2604.06703", "Lewenstein模型", "RABBITT", "三步模型", "相位匹配", "高次谐波产生"]
source_raw: ""
growth_stage: "mature"
confidence: 0.9
aliases: ["TDSE-solver", "time-dependent-schrodinger", "含时薛定谔求解"]
updated_at: "2026-09-27T03:01:46Z"
settled_count: 7
---

<!-- methods-settle:v1 -->

## 原理

TDSE求解器通过数值求解含时薛定谔方程给出强场体系的第一性原理响应：既可作为物理引擎为深度学习正/逆网络生成带物理标签的训练集（与SFA类方法并列），也可与强场近似量子轨迹分析联用验证电子波包干涉图样并提取势垒下电离的量子轨迹参数；在含库仑（模型）势的数值模拟中作为数值精确基准生成真值时间延迟已知的合成条纹谱数据集、使各系统误差可被逐项定量分离与标定，并可升级为双电子全关联TDSE从头求解He在XUV+IR场下的两电子演化，为条纹/shake-up光发射提供不含单活性电子近似的严格基准，揭示剩余离子-光电子相互作用主导shake-up相对条纹延迟及其强烈的光发射方向依赖；还可在单活性电子近似下于单原子层面精确求解双色合成场（如3 µm中红外驱动+244 nm超短UV）中的高次谐波发射，定量验证亮、孤立、可调阿秒X射线脉冲产生方案的可行性与产率提升；对可见-VUV波段的非瞬时单原子响应（共振与电离动力学）进行正向建模，作为定量场重构的关键校正环节；结合二阶微扰、外复标度B样条基计算共振区两光子电离矩阵元，提供Fano幅形+相位的复振幅从头基准；并可扩展至随机量子光场驱动场景——通过相干态分解（按Husimi分布Q(α)采样强度系综、系综平均脉冲能量匹配实验值）加系综平均的SFA/TDSE（及量子光修正的q-QTMC轨迹模型）建模亮压缩真空（BSV）驱动的强场电离，解释涨落平均后蜘蛛状光电子全息干涉条纹为何存活，给出强度门控与相位锁定的理论图像，揭示对量子噪声天然鲁棒的干涉通道。

## 参数表

| 参数 | 数值 | 出处 |
| --- | --- | --- |
| BSV驱动系综模拟平均峰值强度（q-QTMC，图3a/b/c三条件） | 0.53、0.80、1.33 ×10^14 W/cm² | paper:2026-2604.06703-strong-field-ionization-of-atoms-with-bright-squeezed-vacuum |
| BSV二阶关联函数g(2)（四个实验条件，随脉冲能量增大递减） | 2.18、1.97、1.83、1.78 | paper:2026-2604.06703-strong-field-ionization-of-atoms-with-bright-squeezed-vacuum |
| BSV平均脉冲能量（系综平均匹配的实验值，三条件） | 3.3、5.0、8.3 µJ | paper:2026-2604.06703-strong-field-ionization-of-atoms-with-bright-squeezed-vacuum |
| Ne 2s-2p相对条纹光发射时间延迟（Schultze等里程碑实验，引述） | 21±5 as | paper:2024-2409.03622-photoelectronresidual-ion-entanglement-in-streaked-shake-up |
| He n=2与n=3 shake-up电离中电子关联时间偏移（Ossiander等，引述） | 约6 as与数十as | paper:2024-2409.03622-photoelectronresidual-ion-entanglement-in-streaked-shake-up |
| 双色HHG方案MIR驱动脉冲波长 | 3 µm | paper:2025-2511.12372-generation-of-bright-and-controllable-isolated-attosecond-x |
| MIR驱动脉冲峰值强度 | 2×10^14 W/cm² | paper:2025-2511.12372-generation-of-bright-and-controllable-isolated-attosecond-x |
| 超短UV脉冲波长（RDW可产生，强度可变） | 244 nm | paper:2025-2511.12372-generation-of-bright-and-controllable-isolated-attosecond-x |
| UV光子能量（无MIR场时5个UV光子恰好电离He） | ≈5 eV | paper:2025-2511.12372-generation-of-bright-and-controllable-isolated-attosecond-x |
| MIR脉冲FWHM（sine-square包络，总长4个光周期） | 约20 fs | paper:2025-2511.12372-generation-of-bright-and-controllable-isolated-attosecond-x |
| UV脉冲FWHM（sine-square包络，总长4个光周期） | 约1.6 fs | paper:2025-2511.12372-generation-of-bright-and-controllable-isolated-attosecond-x |
| TDSE谐波谱双平台截止位置（三步模型标定的Up标度） | 2.22Up+Ip 与 3.17Up+Ip | paper:2025-2511.12372-generation-of-bright-and-controllable-isolated-attosecond-x |

## 适用边界

逐点全维数值求解成本高，作为训练标签源时对分子取向、激光强度等参数空间的覆盖直接决定所训模型的精度与适用边界；势垒下电离等轨迹层面参数的提取与干涉图样验证需借助SFA量子轨迹分析联用而非TDSE单独给出；'真实'延迟数值精确基准地位以模拟中完整计入库仑（模型）势为前提，合成数据集的'真值'仅在该模拟设定内自洽；涉及shake-up等剩余离子关联动力学时单活性电子近似失效、须双电子全关联TDSE处理（计算成本随电子数与关联维度急剧攀升，目前严格演示限于He等少电子体系）；双色合成场HHG的单原子SAE-TDSE验证不含宏观传播（相位匹配、介质吸收）效应，产率与孤立脉冲结论外推至实验需另行传播模拟；共振区两光子矩阵元的从头基准依赖外复标度B样条基等专门基组构造且限于二阶微扰适用区；量子光场驱动建模需按Husimi分布采样大量强度实现逐样本求解再做系综平均，计算成本随系综规模成倍增加，且相干态分解+系综平均近似的有效性依赖BSV以第一Schmidt模式（单峰谱）主导、强场非线性过程主要由该模式决定的条件，同时强度涨落会经ac-Stark移位径向模糊ATI环位置。

## 代表作

- paper:2020-2012.10328-deep-learning-and-high-harmonic-generation
- paper:2024-s41467-024-44775-5-spatiotemporal-imaging-and-shaping-of-electron-wave-function
- paper:2023-2312.14174-evaluating-the-accuracy-of-attosecond-streaking-time-delay-m
- paper:2025-2511.12372-generation-of-bright-and-controllable-isolated-attosecond-x
- paper:2026-doi-10-1088-2515-7647-ae4957-self-referenced-sampling-of-attosecond-visible-vacuum-ultrav
- paper:2026-doi-10-1088-1361-6455-ae68cc-continuous-rainbow-rabbitt-investigation-of-resonant-states
- paper:2026-2604.06703-strong-field-ionization-of-atoms-with-bright-squeezed-vacuum
- paper:2024-2409.03622-photoelectronresidual-ion-entanglement-in-streaked-shake-up

## 证据日志

- 2026-09-12｜r11｜仅简报｜[paper:2020-2012.10328-deep-learning-and-high-harmonic-generation] 第一性原理计算生成训练集（SFA/TDSE类物理引擎）：为正逆网络提供物理标签，训练集对取向、激光强度等参数空间的覆盖决定模型精度与适用边界。
- 2026-09-13｜r15｜仅简报｜[paper:2024-s41467-024-44775-5-spatiotemporal-imaging-and-shaping-of-electron-wave-function] TDSE模拟与强场近似量子轨迹分析：用于验证干涉图样解释并提取势垒下电离的量子轨迹参数。
- 2026-09-18｜r18｜仅简报｜[paper:2023-2312.14174-evaluating-the-accuracy-of-attosecond-streaking-time-delay-m] 含库仑势的 TDSE 数值模拟：作为数值精确基准给出条纹谱与“真实”延迟，用于标定各类系统误差的绝对大小。
- 2026-09-18｜r19｜仅简报｜[paper:2026-doi-10-1088-2515-7647-ae4957-self-referenced-sampling-of-attosecond-visible-vacuum-ultrav] TDSE单原子响应建模与校正：对可见-VUV波段的非瞬时原子响应（共振与电离动力学）进行正向建模，是定量场重构的关键环节。
- 2026-09-18｜r19｜仅简报｜[paper:2026-doi-10-1088-1361-6455-ae68cc-continuous-rainbow-rabbitt-investigation-of-resonant-states] 二阶微扰/TDSE 两光子电离矩阵元计算（外复标度 B 样条基）：提供共振区复振幅（Fano 幅形+相位）的从头基准，用于检验连续重建的保真度与角度依赖
- 2026-09-19｜r25｜回原文｜[paper:2026-2604.06703-strong-field-ionization-of-atoms-with-bright-squeezed-vacuum] 随机量子场驱动的强场建模（相干态分解+系综平均的SFA/TDSE）：解释涨落平均后干涉条纹为何存活，给出强度门控与相位锁定的理论图像。
- 2026-09-25｜r33｜回原文｜[paper:2024-2409.03622-photoelectronresidual-ion-entanglement-in-streaked-shake-up] 双电子含时薛定谔方程(TDSE)从头计算：全关联求解He在XUV+IR场下的两电子演化，为条纹谱提供不含单活性电子近似的严格基准。
- 2026-09-27｜r42｜回原文｜[paper:2023-2312.14174-evaluating-the-accuracy-of-attosecond-streaking-time-delay-m] 基准条纹谱全数值模拟（TDSE/含库仑模型势）：生成真值时延已知的合成数据集，使各系统误差可被逐项定量分离。
- 2026-09-27｜r42｜回原文｜[paper:2025-2511.12372-generation-of-bright-and-controllable-isolated-attosecond-x] 含时薛定谔方程（TDSE）数值模拟：在单原子层面精确求解双色合成场下的谐波发射，定量验证方案的可行性与产率提升。

<!-- /methods-settle:v1 -->

# TDSE 求解器

## 林赛的理解

TDSE（含时薛定谔方程）数值求解是 HHG 理论的"ground truth"。Lewenstein 模型是近似，TDSE 是精确（在单活性电子近似下）。我验证任何新理论模型，都会先和 TDSE 结果对比。

## 核心要点

**方法**：
- 单活性电子（SAE）近似 + 模型势
- 分裂算符法（split-operator）或 Crank-Nicolson 时间传播
- 吸收边界（mask function 或 CAP）防边界反射

**输出**：偶极矩 x(t) 的傅里叶变换 → HHG 谱

**局限**：
- 单电子近似（不含多电子关联）
- 计算成本随维度急剧上升（原子 1D 容易，分子 3D 困难）

## 来源

- `hhg-methods-report.md`；arXiv: 0707.4192（改进模型对比 TDSE）

<!-- linsai-wikilinks -->
## 关联概念

- [[2012.10328]]
- [[2020-2012_10328-deep-learning-and-high-harmonic-generation]]
- [[2024-s41467-024-44775-5-spatiotemporal-imaging-and-shaping-of-electron-wave-function]]
- [[2026-2604_06703-strong-field-ionization-of-atoms-with-bright-squeezed-vacuum]]
- [[2312.14174]]
- [[2409.03622]]
- [[2604.06703]]
- [[Lewenstein模型]]
- [[RABBITT]]
- [[三步模型]]
- [[相位匹配]]
- [[高次谐波产生]]
<!-- /linsai-wikilinks -->

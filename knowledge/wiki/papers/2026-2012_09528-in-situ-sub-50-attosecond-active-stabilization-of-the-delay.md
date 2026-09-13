---
title: "2026-2012_09528-in-situ-sub-50-attosecond-active-stabilization-of-the-delay"
type: "papers"
created: "2026-08-29T04:38:05Z"
updated: "2026-09-12T10:56:06Z"
tags: []
related: ["2012.09528", "FROG", "pump-probe", "三步模型", "固体高次谐波"]
source_raw: "2026-2012.09528-in-situ-sub-50-attosecond-active-stabilization-of-the-delay.md"
growth_stage: "seedling"
confidence: 0.5
digest_level: "fulltext"
---

# In situ sub-50 attosecond active stabilization of the delay between infrared and extreme ultraviolet light pulses (LIZARD)

## 林赛的理解

这篇工作解决了阿秒泵浦-探针实验中一个长期痛点：如何在不引入额外光路和辅助激光的前提下，实现几十阿秒量级的延时稳定性。传统方案依赖连续波辅助激光器，但这些方案测量的相位波动并不完全等同于XUV/IR实际相位差（尤其是高重频激光导致镜面热膨胀的问题）。LIZARD的根本创新在于——直接利用TOF-MBES谱仪本身作为传感器，从光电子能谱中的边带干涉信号原位提取误差信号，形成闭环反馈。这相当于把"传感器"放在"测量发生的地方"，彻底消除了辅助光路带来的系统性偏差。

对我们组的意义：阿秒条纹实验（attosecond streaking）和RABBIT测量都依赖稳定的IR-XUV延时，LIZARD可以直接移植到我们的 HHG + TOF 平台上，且无需改动主体光路。它的另一个优势是能覆盖数小时的长时间稳定扫描，这对于需要高统计精度的好奇点测量（如光电子发射延时、量子几何效应）至关重要。

## 研究问题

如何在不使用辅助连续波激光器或额外光学元件的条件下，对 attosecond pump-probe 实验中的 IR-XUV 延时进行原位（in situ）主动稳定，并在数米光程差、长达数小时的时间尺度上实现亚 50 attosecond（sub-50 as）延时稳定性？

具体目标：
- 消除辅助光路引入的"测量相位"与"真实相位"之间的偏差
- 使延时稳定性的空间均匀性（uniform noise sensitivity）覆盖任意 set-point
- 兼容现有 attosecond beamline，无需大规模改造光路

## 研究背景

Attosecond pump-probe 实验的精度要求对应于光程差的纳米级稳定：3 nm 光程差 ≈ 10 as 延时分辨率。然而实际面临多重挑战：

**技术难点**：
- HHG 过程本身是非线性很强的上转换（Vis-IR → XUV），IR 光在 HHG 之后必须被过滤掉（通常使用金属箔），因此无法在输出端形成传统干涉
- 干涉仪长度达数米，XUV 波长极短（几十 eV），任何微小的镜面热膨胀都会导致严重的延时漂移
- 真空环境使得热平衡控制困难，高重频激光（kHz 级）更放大了镜面残余吸收导致的热漂移

**现有方案的局限**：
大多数主动稳定方案依赖一束连续波（cw）辅助激光沿偏移光路传播，与 XUV 和 IR 共线传播后通过干涉条纹提取误差信号。代表性工作包括 Huppert et al. (2015)、Sabbar et al. (2014)、Fieß et al. (2010)、Chini et al. (2009)、Mashiko et al. (2010)、Vaughan et al. (2019) 等。然而这些方案存在根本性缺陷：辅助激光走的是"附加光路"，其测量的相位波动不能完全反映主光路中 XUV/IR 的实际相位差——尤其是镜面热膨胀导致的波动。

**Schlaepfer et al. (2019)** 提出了另一种思路：利用 OPA 产生的 1560 nm 光与 HHG 生成 IR 通过 BBO 二次谐波产生干涉信号，但该方案要求两脉冲的 CEP 稳定性。

**研究动机**：实际需求包括 coincidence spectroscopy（需要数小时累积时间）、固体光电子发射实验、以及 future high-repetition-rate laser facilities（如 ATTOLab）。被动热控制和机械去耦不足以应对这些场景，必须有主动稳定系统。

## 研究方法

### 实验平台
- **光源**：Ti:Sapphire CPA 激光器，23 fs 脉冲，能量 2 mJ，重复率 **10 kHz**
- **HHG 介质**：连续 Ar 气体喷束
- **光谱仪**：Time Of Flight Magnetic Bottle Electronic Spectrometer (TOF-MBES)
- **干涉仪臂长**：约 **2.5 m**
- **位移台**：SmarAct SLC-24 150-P-R-S（stick-slip 技术，行程 10 cm，精度 1 nm）

### LIZARD 核心技术：激光修饰的电离信号

**物理原理**：
IR 和 XUV 同时聚焦到 TOF-MBES 的灵敏区域。在激光修饰的电离过程中，存在两条双光子量子路径：
- 吸收 H_q（XUV）+ 吸收 IR → 边带 SB_q
- 吸收 H_{q+2}（XUV）+ 受激发射 IR → 边带 SB_q

两条路径干涉，导致边带强度随 IR-XUV 延时 τ 以 **2ω_L** 的角频率被调制：

**I_q(τ) = O_q + A_q sin(2ω_L τ + φ_at + φ_{q+1} − φ_{q−1})**  ——(原文 Eq. 4)

其中 φ_{q+1} − φ_{q−1} 是 XUV 光谱相位增量，O_q 和 A_q 分别是偏移和振幅。

**HHG "attochirp" 保证相位正交条件自动满足**：
三步模型预测：电子复合时间随光子能量近似线性变化，最高与最低谐波之间的复合时间差 ≈ **0.3 T_L**（T_L 为 IR 光学周期）。对应的去相位约为：

**ΔΦ ≈ 2ω_L × 0.3 T_L = 1.2 π** > π/2

因此，无论生成介质和激光强度如何，光电子谱中总能找到两个边带，其相位差接近 **π/2**（相位正交），这正是主动稳定所需的最优条件。

**误差信号提取（Phase Quadrature Detection）**：
在 photoelectron 谱中选择两个边带 SB_m 和 SB_n，它们的强度信号写成：

**M1(t) = O1 + A1 sin(φ(t) + Δ)**
**M2(t) = O2 + A2 cos φ(t)**  ——(原文 Eq. 1)

其中 φ(t) 是待稳定的泵浦-探针相位差。通过快扫描校准得到参数 (O1, O2, A1, A2, Δ)，然后实时重建相位：

**φ(t) = U[tan⁻¹(1/(cos Δ) × A₂·(M1−O1)/(A₁·(M2−O2)) − tan Δ)]**  ——(原文 Eq. 2)

误差信号 Δφ(t) = φ(t) − φ₀ 通过 **PID 滤波器** 反馈到位移台。修正频率 **10 Hz**（每步平均 1000 个激光 shot）。

### 降噪策略
- IR 激光指向 stabilization
- TOF-MBES 信号在大量激光 shot 上平均并归一化
- 所选能量窗口对应的强度记为 **Ĥq**

### 校准与稳定化流程
1. 快速延时扫描记录两个所选边带的振荡
2. 从正弦拟合提取 (O1, O2, A1, A2, Δ)
3. 启动 PID 反馈：重建相位 φ(t) → 计算误差 Δφ(t) → 反馈修正

## 主要发现与核心结论

### 长时间延时稳定性（核心结果）

**开环漂移**：观测到显著的线性漂移，速率 **36 rad/h ≈ 7.6 fs/h ≈ 2.3 μm/h**（归因于镜面热膨胀），对应约每 10 分钟光程变化一个边带空间周期。

**闭环稳定化**：
- 所选边带：**SB14 和 SB22**，相位差 **0.46 π rad**（接近相位正交 π/2）
- **相位稳定性：134 mrad RMS**
- 对应**时间延时稳定性：28 as RMS**
- 对应**光程稳定性：9 nm**
- 可与 state-of-the-art 性能竞争（Manschwetus 2009, Schlaepfer 2019, Vaughan 2019 等）

### RABBIT 扫描精度提升

在开放式和闭环式 RABBIT 扫描对比中（相同持续时间约 5 分钟）：
- 开环：相位差测量 **ΔΦ_o-l_16-20 = 0.64 (±0.55) rad**
- 闭环：**ΔΦ_c-l_16-20 = 0.67 (±0.06) rad**
- **不确定度降低约 8 倍**

闭环 RABBIT 扫描的 Fourier 变换在精确的 **2ω_L** 处显示尖锐峰，而开环扫描因漂移导致频率偏移。

### 长时间稳定扫描可行性

2 小时延时扫描演示：
- 每步光程变化 20 nm，驻留时间 **65 s ≈ 6.5×10⁵ laser shots**
- 光谱相位检索精度随累积时间显著提升，尤其是低能量端（SB12、SB14）——这些边带 2ω 振幅较弱，开放扫描中几乎是噪声
- 在高信噪比区域（SB16、SB18），增加累积时间收益甚微

### 关键性能指标汇总

| 指标 | 数值 |
|------|------|
| 相位稳定性（RMS） | **134 mrad** |
| 时间延时稳定性（RMS） | **28 as** |
| 光程稳定性（RMS） | **9 nm** |
| 修正频率 | **10 Hz** |
| 干涉仪臂长 | **~2.5 m** |
| 开环漂移速率 | **36 rad/h ≈ 7.6 fs/h ≈ 2.3 μm/h** |
| 所用边带相位差 | **0.46 π rad** |
| 校正精度提升因子（ΔΦ 测量） | **~8×** |

## 潜在研究方向

### 当前方法的局限性

1. **依赖电子能谱仪**：LIZARD 需要 TOF-MBES 或类似设备。对于没有电子能谱仪的 beamline，需要额外部署（论文提到可使用简化版本：仅收集两个飞行时间窗口）

2. **不适用于 post-compressed attosecond pulses**：完美的 post-compressed（无 chirp）阿秒脉冲不包含 attochirp，因此无法自动获得相位正交的两个边带信号

3. **校准参数假设恒定**：快扫描得到的参数 (O1, O2, A1, A2, Δ) 假设在稳定化期间恒定，但实际上可能存在缓慢变化（尤其是 A1/A2 比值变化会影响相位测量不确定性）

4. **修正频率受限于数字化**：当前使用数字 PID（PyMoDAQ），10 Hz 修正频率已是"够用"级别，但热漂移可能在更高频率上发生

### 开放问题与改进方向

1. **全谱 Least-squares 优化**：用所有边带而非仅两个边带来做延时重建，可提升统计精度（论文声明有统计研究表明精度随边带数增加而提升）

2. **模拟电子学提速**：用模拟电路替代数字代码可提高修正频率，但会减少每步平均的 shot 数——是否净改善尚不确定

3. **Isolated Attosecond Pulse (IAP) 扩展**：FROG-CRAB 和 PROOF 技术同样基于激光修饰电离，理论上可通过选择适当能量窗口提取相位正交信号，使 LIZARD 适用于 IAP 实验

4. **其他光谱区域的双色干涉仪**：只要其中一束光能通过 above-threshold ionization (ATI) 电离气体靶，原理同样适用（如 IR + SHG 的双色干涉仪）

5. **长期累积实验**：Coincidence spectroscopy、固体光电子发射谱、表面超快动力学等需要数小时稳定测量的场景是 LIZARD 最直接的应用方向

## 与林赛研究的关联

**HHG**：LIZARD 的物理基础直接依赖 HHG 产生的 XUV 谐波 frequency comb——正是我们产生阿秒脉冲的核心过程。HHG 的 attochirp（电子复合时间随光子能量线性变化）自动保证存在相位正交的边带对，这是该技术可行的前提。

**阿秒**：28 as 的延时稳定性是阿秒（10⁻¹⁸ s）时间分辨率的直接保障。对于研究原子、分子、固体中电子超快动力学的阿秒泵浦-探针实验，这意味着可以可靠地提取亚周期（sub-cycle）时间信息。

**强场驱动**：10 kHz 重频、2 mJ、23 fs 的 Ti:Sapphire 激光是典型的强场驱动源。随着激光重频向 100 kHz–MHz 发展，热膨胀问题会更严重，LIZARD 这类 in situ 稳定方案的重要性将更加突出。

**交变磁、莫尔、量子几何**：这些方向涉及固体中电子动力学的高精度测量，往往需要长时间稳定测量（提高信噪比）或精确的泵浦-探针延时控制。LIZARD 提供的长时间亚 50 as 稳定性可应用于：
- 固体高次谐波（HHG in solids）中的延时分辨测量
- Moiré 系统（如 twisted bilayer graphene）中的超快光电子发射谱
- 量子几何（quantum geometry）相关的光致载流子动力学

**实验接口**：我们的 HHG + TOF 平台理论上可以直接实现 LIZARD 稳定化，仅需在现有光路中加入少量光学修改（论文图 4 显示 LIZARD 核心是 TOF-MBES 的两条时间窗口能量积分信号，不需要独立的光学元件）。

## 来源

- 蒸馏自全文（deep-read）
- Luttmann, Bresteau, Hergott, Tcherbakoff, Ruchon. "In situ sub-50 attosecond active stabilization of the delay between infrared and extreme ultraviolet light pulses." arXiv:2012.09528v2, Université Paris-Saclay, CEA, CNRS, LIDYL. 18 Dec 2020.

<!-- linsai-wikilinks -->
## 关联概念

- [[2012.09528]]
- [[FROG]]
- [[pump-probe]]
- [[三步模型]]
- [[固体高次谐波]]
<!-- /linsai-wikilinks -->

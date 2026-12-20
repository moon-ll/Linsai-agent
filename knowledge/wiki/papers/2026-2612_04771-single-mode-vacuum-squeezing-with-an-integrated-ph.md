---
title: "2026-2612_04771-single-mode-vacuum-squeezing-with-an-integrated-ph"
type: "papers"
created: "2026-12-12T13:28:25Z"
updated: "2026-12-12T13:45:57Z"
tags: []
related: ["压缩态", "相位匹配"]
source_raw: "2026-2612.04771-single-mode-vacuum-squeezing-with-an-integrated-ph.md"
growth_stage: "seedling"
confidence: 0.5
digest_level: "fulltext"
---

# Single-mode vacuum squeezing with an integrated photonic Fabry-Perot Bragg-grating microresonator：带隙色散调控的集成单模真空压缩

## 林赛的理解

我从 PI 视角把这项工作理解为：**用“线性腔的结构色散”选择“非线性过程允许的通道”，再通过非对称耦合把量子态有效导出。**论文的真正价值不只是实现了 \(0.61\pm0.10\ \mathrm{dB}\) 的单模真空压缩，而是首次把低损耗 FPBG 架构用于压缩光产生，使带隙、色散、相位匹配和输出耦合能够与四波混频非线性过程协同设计。

对强场与超快光学方向，最值得移植的有三点：

1. **通道选择思想**：通过 \(6.5\ \mathrm{nm}\) 带隙内的强 Bragg 反射相移改变 FSR，使只允许 \(\pm2\) FSR 的双泵组合满足目标相位匹配，同时压低 SP-FWM 与 BS-FWM 寄生通道。这与强场实验中利用相位匹配、量子路径和频率通道选择来控制目标非线性过程的思路相通。
2. **输出效率设计**：前后镜分别使用 200 与 600 个光栅周期，使高反射后镜与低反射前镜构成强过耦合输出结构；进一步提高信号逃逸效率是实现 \(>10\ \mathrm{dB}\) 芯片外压缩的关键。
3. **量子探针接口**：本文产生的是 \(1576.8\ \mathrm{nm}\) 附近的连续波单模压缩真空，不能直接作为 HHG 种子或阿秒脉冲源，但可以作为强场、阿秒或交变磁实验中低噪声读出的压缩态探针或本地振荡器资源。

需要保持清醒：当前实验压缩深度仍较浅，主要瓶颈是长光纤引入的过量相位噪声和 \(5.57\pm0.2\ \mathrm{dB}\) 的系统损耗，而不是芯片内参量增益不足。文中“芯片外 \(>10\ \mathrm{dB}\)”是器件优化后的模型预测，不是本次实验已经达到的结果。

## 研究问题

论文围绕三个相互关联的问题展开：

1. **能否在集成线性 SiN FPBG 微腔中产生单模正交压缩真空？**  
   目标是利用双泵简并四波混频（DP-FWM）在中心频率 \(\omega_0\) 产生光子对，并证明输出确实低于散粒噪声。

2. **能否利用 Bragg 光栅的带隙与强色散抑制寄生四波混频？**  
   关键竞争通道包括：
   - SP-FWM：中心泵浦反向产生双光子；
   - BS-FWM：完全非简并四波混频。  
   
   论文希望把原本被动色散较强的微环方案，替换为能够主动重构腔模频谱和自由光谱区的 FPBG 架构。

3. **如何同时提高单模压缩的输出效率并降低阈值？**  
   论文将问题进一步分为：
   - 通过前后镜不对称设计优化 \(\eta_{\mathrm{esc}}\)；
   - 利用泵浦频率与信号频率处不同的镜像响应，实现“高泵浦耦合、高信号逃逸”；
   - 定量分离腔内损耗、系统损耗和相位噪声对观测压缩量的限制。

其中心论点是：**Bragg 光栅反射相位的强色散可以重塑 FPBG 的 FSR，使目标四波混频通道在多模腔中选择性相位匹配；非对称 Bragg 镜则提供独立优化输出耦合的途径。**

## 研究背景

### 1. 从体光压缩到集成压缩光

早期压缩光实验主要依赖体光学系统：

- Slusher 等使用 \(\chi^{(3)}\) 四波混频产生压缩光；
- Wu、Kimble 等使用 \(\chi^{(2)}\) 参量放大产生压缩光；
- 后续体光系统已达到 \(15\ \mathrm{dB}\) 的压缩量，并用于引力波探测等精密计量场景。

与此同时，连续变量量子计算、量子信息处理和量子传感也持续需要低损耗、可集成、可扩展的非经典光源。

### 2. PIC 平台的优势

PIC 将强局域场、低损耗材料、几何色散工程、滤波器和干涉仪集成在同一芯片上，还可进一步整合激光器、调制器、探测器及 CMOS 电子学。其优势包括：

- 通过纳米尺度局域增强提高非线性相互作用；
- 通过色散工程选择目标频率组合；
- 以低损耗 SiN、薄膜铌酸锂、硅等平台分别利用 \(\chi^{(3)}\) 或 \(\chi^{(2)}\) 非线性；
- 形成紧凑、稳定且 potentially 低成本的量子光子器件。

在 \(\chi^{(2)}\) 路线中，近期集成压缩光主要使用周期极化薄膜铌酸锂；在 \(\chi^{(3)}\) 路线中，低损耗 SiN 和二氧化硅微腔已经实现双模压缩和单模压缩。

### 3. 已解决与未解决的问题

此前 SiN 集成压缩实验面临的核心困难是：同一泵浦组合可能同时激发多个四波混频通道，使寄生光子或相位扰动表现为额外噪声。已有方案包括：

- 使用耦合微环，使非目标共振杂化并失谐；
- 在微环中加入定制纳米波纹，重塑模式耦合与相位匹配。

但截至本文，此前集成压缩光器件主要采用行波式微环。作者认为，微环不便于独立利用带隙和镜面色散调节目标非线性通道，而 FPBG 可提供更直接的架构自由度。

### 4. 本文针对的具体缺口

论文要验证的是：在一个具有强 Bragg 反射相位的**线性 Fabry–Perot 腔**中，能否利用其色散只保留期望的双泵四波混频路径，同时利用前镜输出压缩真空。相较微环方案，FPBG 理论上还允许：

- 对泵浦与信号频率分别设计镜面响应；
- 降低泵浦阈值而不牺牲信号逃逸效率；
- 集成带通、陷波等片上滤波；
- 进一步扩展到单泵双模压缩和亮压缩 twin-beam 探测。

## 研究方法

### 1. 原理：带隙色散选择四波混频通道

FPBG 腔模满足往返相位条件：

\[
2\beta(\lambda)L+\phi_{\mathrm{BG}}(\lambda)=2\pi m,
\]

其中：

- \(\beta(\lambda)\)：腔波导传播常数；
- \(L\)：物理腔长；
- \(\phi_{\mathrm{BG}}(\lambda)\)：两个 Bragg 镜的总反射相位；
- \(m\)：纵向模式阶数。

Bragg 光栅的穿透深度使 \(\phi_{\mathrm{BG}}(\lambda)\) 随波长快速变化，并压过材料和普通波导色散，因此带隙内 FSR 近似为

\[
\mathrm{FSR}\approx \frac{c}{2n_{\mathrm{eff}}L},
\]

但实际上会随频率明显变化。

对于单模压缩，论文采用对称双泵四波混频：

\[
\omega_{p1}=\omega_0-N\cdot\mathrm{FSR},\qquad
\omega_{p2}=\omega_0+N\cdot\mathrm{FSR},
\]

并由能量守恒得到

\[
\omega_{p1}+\omega_{p2}=2\omega_s,
\]

因此信号位于 \(\omega_s=\omega_0\)。

在理想三模腔中，SP-FWM 和 BS-FWM 会成为寄生损耗或噪声通道。实际器件在 \(6.5\ \mathrm{nm}\) 带隙内包含 7 个共振模式。通过在不同制备器件中被动选择合适腔长，作者找到只让 \(N=2\) 泵浦组合满足相位匹配的构型：

- \(+4\) 模式较弱且失谐；
- \(-4\) 模式位于带隙之外，不能共振；
- \(N=1\) 泵浦组合不满足目标相位匹配。

### 2. 腔损耗、逃逸效率与输出耦合

把 FPBG 等效为前、后两个功率反射率分别为 \(R_1\)、\(R_2\) 的 Fabry–Perot 腔。高反射率极限下：

\[
\kappa_{\mathrm{ext},i}\approx \mathrm{FSR}\times T_i,\qquad T_i=1-R_i.
\]

总负载能量衰减率为

\[
\kappa_L=\kappa_{\mathrm{ext},1}+\kappa_{\mathrm{ext},2}+\kappa_0,
\]

其中 \(\kappa_0\) 包括：

- 波导传播损耗；
- 周期波纹光栅段的散射损耗；
- 锥形光栅过渡处的残余模式转换损耗；
- 衬底泄漏。

由于压缩真空只从前镜收集，逃逸效率定义为

\[
\eta_{\mathrm{esc}}
=\frac{\kappa_{\mathrm{ext},1}}
{\kappa_{\mathrm{ext},1}+\kappa_{\mathrm{ext},2}+\kappa_0}
=\frac{\kappa_{\mathrm{ext},1}}{\kappa_L}.
\]

检测端总效率为

\[
\eta_{\mathrm{tot}}=\eta_{\mathrm{esc}}\eta_{\mathrm{sys}}.
\]

器件采用强过耦合：降低前镜 \(R_1\)，同时使后镜 \(R_2\rightarrow1\)。后镜使用 600 个光栅周期，在当前器件中可近似视为完全反射，故

\[
\eta_{\mathrm{esc}}\simeq
\frac{\kappa_{\mathrm{ext},1}}{\kappa_{\mathrm{ext},1}+\kappa_0}.
\]

但线宽测量只能给出 \(\kappa_{\mathrm{ext},1}+\kappa_0\)，不能单独确定 \(\kappa_0\)。因此本文没有用线宽数据计算逃逸效率，而是报告直接测量结果。

### 3. 装置配置与关键参数表

| 子系统 | 参数 | 原文数值 | 原文位置 |
|---|---|---:|---|
| 材料平台 | SiN 芯层厚度 | 300 nm | Concept & Device Design；Methods |
| 路由波导 | 高度 | 300 nm | Fig. 1(b) |
| 路由波导 | 宽度 | 1.2 µm | Fig. 1(b) |
| FPBG 腔 | 腔内波导宽度 | 3.432 µm | Fig. 1(b) |
| 衬底 | 热氧化 SiO₂ 底包层 | 10 µm | Methods—Device Fabrication |
| 上包层 | PECVD SiO₂ | 3 µm | Methods—Device Fabrication |
| 光刻 | 电子束能量 | 100 keV | Methods—Device Fabrication |
| 光刻胶 | 负性胶 | maN-2400 | Methods—Device Fabrication |
| 刻蚀 | SiN 刻蚀 | ICP fluorine chemistry | Methods—Device Fabrication |
| 退火 | 时长 | 12-hour | Methods—Device Fabrication |
| 退火 | 温度 | 1050 °C | Methods—Device Fabrication |
| 传输损耗 | 退火后传播损耗 | 0.45 dB/m | Methods—Device Fabrication |
| Bragg 光栅 | 平均波导宽度 | 5 µm | Methods—Device Fabrication |
| Bragg 光栅 | 波纹幅度 | 5 µm | Methods—Device Fabrication |
| Bragg 光栅 | 周期 | 482 nm | Methods—Device Fabrication |
| 带隙 | 宽度 | 6.5 nm | Methods—Device Fabrication |
| 带隙 | 中心波长 | 1576.8 nm | Methods—Device Fabrication |
| 前镜 | 光栅周期数 | 200 | Fig. 1(c) |
| 后镜 | 光栅周期数 | 600 | Fig. 1(c) |
| 腔参数 | 负载品质因数 | \(Q_L\approx2.35\times10^6\) | Concept & Device Design |
| 腔参数 | 测量中心波长 | 1576.8 nm | Concept & Device Design |
| 腔参数 | 自由光谱区 | FSR ≈ 100 GHz | Concept & Device Design |
| 腔参数 | 负载线宽 | \(\kappa_L/2\pi\approx81\ \mathrm{MHz}\) | Concept & Device Design |
| 带隙内模式 | 共振模式数 | 7 | Fig. 2 caption |
| 泵浦产生 | EOM 相邻边带间隔 | 28.36 GHz | Experiment & Results |
| 泵浦产生 | 选用的边带阶次 | ±7th pair | Experiment & Results |
| 泵浦产生 | 两泵浦模间隔 | ∼397 GHz | Experiment & Results |
| 泵浦产生 | EDFA 输出模式对功率 | ∼100 mW | Experiment & Results |
| 输入耦合 | 光纤 | UHNA4 fiber | Table I |
| 输入耦合 | 介质 | index matching liquid | Table I |
| 探测 | 分束器 | 50:50 fiber beam splitter | Experiment & Results |
| 探测 | 光电二极管量子效率 | 95% | Experiment & Results |
| 探测 | 光电二极管 | Fermionics 500 µm photodiodes | Table I |
| 干涉仪 | 总光路长度 | approximately 140 m | Fig. 3 caption |
| 干涉仪 | 两臂长度平衡精度 | 1.8 cm | Fig. 3 caption |
| RFSA | 零跨度中心频率 | 5 MHz | Experiment & Results |
| RFSA | RBW | 100 kHz | Experiment & Results |
| RFSA | VBW | 10 Hz | Experiment & Results |
| 散粒噪声校准 | 单探测器光功率范围 | -17.45 dBm 至 7.55 dBm | Methods—Shot Noise Calibration |
| 散粒噪声校准 | 步进 | 1 dB | Methods—Shot Noise Calibration |
| 散粒噪声校准 | 监测端口 | 1% port | Methods—Shot Noise Calibration |
| 工作点 | 每个光电二极管的 LO 光功率 | 1.30 dBm | Fig. 6 caption |
| 全频谱检查 | 检测频率范围 | 0–20 MHz | Fig. 6 caption |

### 4. 测量序列

1. **建立压缩光与本地振荡器两臂。**  
   可调谐 CW 激光在 \(f_0\) 处分为上路和下路；上路产生压缩真空，下路作为 LO。

2. **生成双泵浦。**  
   EOM 产生边带间隔为 28.36 GHz 的相干梳，程序化幅度滤波器选出 ±7th pair，得到间隔 ∼397 GHz 的两个泵浦模。EDFA 将该模式对放大至 ∼100 mW；可调谐陷波滤波器进一步抑制中心频率处的残余光和 ASE。

3. **耦合和收集。**  
   埋置 SiN 波导中的片上滤波块先滤除残余 TM 模，再通过锥形光栅将 TE 泵浦耦合进 FPBG。压缩真空主要从低反射率前镜输出；环行器和可调谐 FBG 在 \(f_0\) 收集信号并滤除残余泵浦。

4. **平衡零差探测。**  
   LO 经压电光纤拉伸器周期扫描相位，与压缩真空在 50:50 光纤分束器合并，再由 95% 量子效率光电二极管

<!-- linsai-wikilinks -->
## 关联概念

- [[压缩态]]
- [[相位匹配]]
<!-- /linsai-wikilinks -->

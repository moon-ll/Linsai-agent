---
title: "强场方法学技术提要：SFA / 驻相鞍点 / CQSFA / Keldysh（KB 摘录）"
type: "methods"
created: "2026-12-11T00:00:00Z"
updated: "2026-12-11T11:23:29Z"
tags: ["方法学", "#type/method", "强场", "SFA", "CQSFA", "Keldysh"]
related: ["1407.6613", "2503.14531", "2507.03996", "2609.38727", "2610.05895", "2610.16077", "2610.19967", "Berry 曲率", "Lewenstein模型", "SFA_CQSFA统一量子轨道框架", "TDDFT", "TDSE", "[2609.38727] Metaphotonics for HHG", "[2610.05895] Bifurcation of laser-dressed band extrema", "keV能区双电子效应扩展HHG", "keldysh", "sfa", "strong-field-ionization", "strong-field-ultrafast", "sub-cycle-dynamics", "三步模型", "固体HHG", "固定能带半经典作用量与鞍点轨迹", "强场电离", "强场电离计量", "强场电离量子轨道方法", "强场超快", "强场超快探测", "强场近似_SFA", "截止定律", "量子几何", "隧穿时间", "高次谐波产生", "高次谐波产生(HHG)"]
source_raw: "由 KB 方法页 + 其链接概念页/方法专题/综述页摘录整合，逐条标注来源文件"
growth_stage: "seedling"
confidence: 0.8
---

# 强场方法学技术提要：SFA / 驻相鞍点 / CQSFA / Keldysh

> 本页是针对 NSFC 式强场阿秒物理启动包「方法学补充材料」的**原文级技术提要**。所有公式按来源文件**逐字复现**，不擅自补写来源页没有的表达式；凡来源页未给出的量，均在正文中显式标注「来源页未给出」。
>
> 五个被指定的主文件本身内容较薄（多为「原理 + 参数表 + 适用边界」的蒸馏卡）。因此本提要在保持主文件为一级来源的同时，把主文件**显式链接到的** KB 内页面（`concepts/`、`method-topics/`、`reviews/`）作为二级来源逐条标注，以补齐公式实体。

---

## 0. 来源清单与层级

**一级（任务指定的五个方法页，公式直接来源）**

| 文件 | 内容体量 | 实际含公式情况 |
|---|---|---|
| `methods/强场近似_SFA.md` | 56 行 | 含 Volkov 态定义描述、驻相条件记号、截止定律、`U_p` 数值换算式；**无** Lewenstein 偶极积分与作用量显式表达式 |
| `methods/sfa.md` | 41 行 | 纯原理/适用边界/代表作 + 证据日志；**无任何公式** |
| `methods/固定能带半经典作用量与鞍点轨迹.md` | 21 行 | 极薄卡（仅一句方法定位 + 两条证据锚点）；**无任何公式** |
| `methods/SFA_CQSFA统一量子轨道框架.md` | 62 行 | 含鞍点方程符号形式 `∂S/∂t=0, ∂S/∂p=0`、CQSFA 谱系定义；**无** Coulomb 修正显式作用量与散射相位积分 |
| `methods/keldysh.md` | 67 行 | 含 γ 阈值（γ≲1、γ≈1）、ζ 参数、光子辅助隧穿电流、准静态隧穿指数因子；**无** γ 的定义式（只有区间判据） |

**二级（主文件显式 wikilink 或方法卡反向链接到、且承载公式实体的 KB 页）**

| 文件 | 承载内容 |
|---|---|
| `method-topics/强场电离量子轨道方法.md` | Keldysh γ 定义式、ADK 完整式、鞍点求解五步流程、Newton–Raphson 初值、Stokes 现象、支切割、轨道滤波、Popruzhenko 文献 |
| `reviews/hhg-methods-report.md` §4.2 | Volkov 态波函数与相位、SFA 路径积分（偶极积分）、鞍点条件与能量守恒式、截止推导 |
| `concepts/Lewenstein模型.md` | 跃迁振幅积分记号 |
| `concepts/strong-field-ionization.md` | Keldysh γ = ω√(2I_p)/F、理论谱系（ADK / SFA-KFR / TDSE） |
| `concepts/强场电离.md` | γ = ω√(I_p/2U_p)、U_p 定义式、机制分区表、ATI 峰位置、通道闭合 |
| `concepts/强场电离计量.md` | ADK 指数依赖 w ∝ exp[−2(2I_p)^{3/2}/(3E)] |
| `concepts/截止定律.md` | 截止定律式、惰性气体 I_p 数值、U_p 标度 |
| `concepts/三步模型.md` | 三步图像、截止定律、复合时刻 |
| `methods/三步模型.md` | U_p 数值换算式与 800 nm/1×10¹⁴ 算例、q_max 算例、ADK 量级式、椭圆率阈值、复合时刻区间 |
| `concepts/solid-HHG-theory-methods-survey.md` | 固体版鞍点方程（有效跃迁偶极进入能量/动量双鞍点） |
| `papers/2025-2507_03996-...md` | 准静态极限 ADK 族（Eq.9 / Eq.11）、GASFIR 核、Keldysh 判据补充 |
| `papers/2503.14531.md` | ζ 参数与 Herink 受限长度参数 δ、光子辅助隧穿电流、鞍点方程三件套 |

---

## 1. Lewenstein 偶极积分、Volkov 态、作用量 S

### 1.1 SFA 的物理内核与「偶极加速度」三因子结构

`methods/强场近似_SFA.md`（第 20 行）给出 SFA 的两条近似声明：① 忽略库仑势对已电离电子的影响（连续态用 Volkov 态描述，只受激光场作用）；② 基态仅通过电离振幅与复合偶极耦合，动态忽略激发态布居。

同页原文描述 Lewenstein 模型的标准定量实现为：偶极加速度写作"**电离振幅 × 量子轨道传播相量 × 复合偶极**"的积分，对**传播相位作驻相近似**后得到分立量子轨道（短轨道/长轨道），每条轨道有确定的发生时刻与相位——这是 HHG 阿秒啁啾（attochirp）与轨道干涉分析的解析基础。

> **来源页未给出**该三因子积分的显式 LaTeX 表达式（`强场近似_SFA.md` 只有文字描述与表格条目）。显式积分式来自二级页 `reviews/hhg-methods-report.md`（§4.2「第二步：SFA 路径积分」），下面逐字复现。

### 1.2 Volkov 态波函数与 Volkov 相位

`reviews/hhg-methods-report.md`（第 463–465 行）：

$$
\chi_{\mathbf{p}}(\vec{r},t) \propto e^{i\mathbf{p}\cdot\mathbf{r}}\,e^{-i\Phi_{\mathbf{p}}(t)}
$$

Volkov 相位：

$$
\Phi_{\mathbf{p}}(t) = \int^t |\mathbf{p}+\mathbf{A}(t')|^2/2\,dt' + E_g t
$$

符号：`\mathbf{p}` 为电子动量（波矢），`\mathbf{A}(t)` 为激光矢势，`E_g` 为带隙（气体情形下原文保留 `E_g` 记号，与 `I_p` 语义并列使用），`\Phi_{\mathbf{p}}(t)` 为 Volkov 相位，`\chi_{\mathbf{p}}` 为 Volkov 态。

`methods/强场近似_SFA.md` 参数表对应条目原文：「**Volkov 态** | 连续态电子在平面波场中的严格解，含 A²(t) 项（速度规范自然分离） | [1]」。

### 1.3 完整偶极积分表达式（SFA 路径积分）

`reviews/hhg-methods-report.md`（第 469 行），原文逐字：

$$
d_{\text{NL}}(t) = -i\int_0^\infty dt'\,\langle\chi_{\mathbf{p}}(t')|\hat{\mathbf{r}}\cdot\vec{E}(t')|\psi_0\rangle\,\langle\psi_0|\chi_{\mathbf{p}}(t)\rangle
$$

其中 `d_{\text{NL}}(t)` 为非线性偶极矩，`\hat{\mathbf{r}}` 为位置算符，`\vec{E}(t')` 为激光电场，`\psi_0` 为基态，`\chi_{\mathbf{p}}` 为 Volkov 连续态。积分变量 `t'` 为电离时刻（复合时刻固定在 `t`）。

> **注意**：此式是「**Volkov 态 + 单个基态 + 平面波波包**」的简化路径积分形式。Lewenstein 原始文献中的完整式包含对动量 `\mathbf{p}` 的积分、ADK 电离速率因子、复合截面，以及显式的**作用量 S(p, t, t')**。**该完整显式表达式在这五个方法页及其链接页中均未给出**；`concepts/Lewenstein模型.md`（第 24 行）只给出记号层面的描述：

`x(t) = i∫dt' ∫dp [电子从基态隧穿 → 在 Volkov 态传播 → 复合到基态]`

（`concepts/Lewenstein模型.md` 原文；并注明"这个积分可以平稳相位近似，分解成经典轨道的量子版本"。）

### 1.4 作用量 S(p, t, t') 的显式表达式

> **五个方法页中均未给出 S(p, t, t') 的显式闭式表达式。** 页面只给出符号层面的定义与物理角色：
>
> - `methods/SFA_CQSFA统一量子轨道框架.md`（第 25 行）：「**Saddle-point 方程**：发射时刻 t_i 与初动量由 ∂S/∂t = 0、∂S/∂p = 0 的鞍点定——每个鞍点解对应一条量子轨道（短/长轨道族），**相位 = 作用量 S 沿轨道积分**。」
> - `method-topics/强场电离量子轨道方法.md`（第 23 行）：「每条轨道由复电离时刻 t_i、复合时刻 t_r 与复动量 p 标记，其**相位 = 作用量 S 沿轨道的积分**。」
> - `methods/强场近似_SFA.md` 参数表：「**驻相条件** | ∂S(t_r,t_i)/∂t = 0 给出分立（t_i, t_r）量子轨道；**S 为赝动能+电离能作用量** | [2]」——即 S 的构成被明确为「赝动能 + 电离能」两项，页面未给出该项的符号展开。
> - `reviews/hhg-methods-report.md`（第 473 行）给出 `∂S/∂t' = 0` 的**后果**（能量守恒式，见 §2.1），但同样未给出 S 的显式展开式。

### 1.5 HHG 谱的因子化结构（ Lewenstein/ Le et al. 形式）

`reviews/hhg-methods-report.md`（第 437 行，标注为「引自 Le et al., arXiv:0707.4192, J. Phys. B 2008」，式号 (4.5)）：

$$
S(\omega) = W(E)\,\frac{d\sigma(\omega)}{d\Omega_{\vec{k}}} \tag{4.5}
$$

其中 `W(E)` 是返回电子波包（returning electron wave packet），`d\sigma/d\Omega_{\vec{k}}` 是光电复合截面（photo-recombination cross section）。原文：「HHG 谱 = 电子波包 × 复合截面。」

能量关系（同页第 443 行，式号 (4.6)）：

$$
E = \frac{k^2}{2} = \omega - I_p \tag{4.6}
$$

`sfa.md` 另给出一条对应说明（第 19 行）：SFA「可直接计算纵向光电子动量谱并提取其随平均光强的标度律；在微扰形式下还可建立谐波发射-电离探测链条中光场量子关联与光电子谱的映射关系」。其适用边界（第 23 行）：「适用于强场电离的典型近似（如 Volkov 态、单 active 电子近似）框架，**忽略母体离子库仑场对出射电子的后期作用**，对低能/库仑敏感谱结构精度受限。」

---

## 2. 鞍点 / 驻相方程

### 2.1 鞍点条件与能量守恒

`reviews/hhg-methods-report.md`（第 471–475 行，「第三步：鞍点近似」）原文逐字：

鞍点条件 $\partial S/ \partial t' = 0$ 给出能量守恒：

$$
E + I_p + \frac{|\mathbf{p}+\mathbf{A}(t')|^2}{2} = 0
$$

**物理含义（据页面原文推导链）**：`∂S/∂t' = 0` 中 `t'` 是**电离时刻**（积分变量），对它的驻相条件把"发射能量 = 光子能量 − 电离势 − 出射电子在电离时刻的漂移动能"写成了上式的能量守恒形式：`E` 为光子能量（= k²/2），`I_p` 为电离势，`\mathbf{p}+\mathbf{A}(t')` 为电子在电离时刻的**规范不变**（canonical）动量。

**`∂S/∂t'` 的物理含义小结**：该偏导为零意味着作用量对电离时刻的一阶变分为零，即**在给定光子能量的前提下存在唯一的（复）电离时刻**，其物理内容就是上式的能量守恒——光子能量被分配为「电离势 + 电子离开时的动能」。页面未给出 S 的显式式，故该含义是通过「∂S/∂t'=0 ⇒ 能量守恒式」这一页面明示的等价关系给出的。

**`∂S/∂p` 的物理含义（据页面原文）**：`methods/SFA_CQSFA统一量子轨道框架.md`（第 25 行）把 `∂S/∂p = 0` 与 `∂S/∂t = 0` 并列为确定「**发射时刻 t_i 与初动量**」的鞍点条件，即 `∂S/∂p = 0` 定的是**电子出射的初动量**（canonical momentum）。在气体 SFA 中，这就是"稳相近似初值"所对应的动量约束：

- `method-topics/强场电离量子轨道方法.md`（第 58 行）：「**Newton–Raphson 初值取稳相近似（p ≈ A(t_r)）**」——即 `∂S/∂p=0` 的实数（经典）解满足 `\mathbf{p} = -\mathbf{A}(t_r)`。

> **来源页未给出** S 对 `p` 求导的显式展开式，因此 `∂S/∂p=0` 的具体形式（例如 `p + A(t_r) = 0` 或含 `t_r` 依赖的修正形式）**未在页面中出现**，此处只能引页面明示的初值关系 `p ≈ A(t_r)`。

### 2.2 完整鞍点方程组

`method-topics/强场电离量子轨道方法.md`（第 34 行，② 鞍点求解）原文：

> 鞍点求解：∂S/∂t_i=0（电离时刻）、∂S/∂t_r=0（复合时刻）、∂S/∂p=0（动量），在复时间平面上以 Newton–Raphson 迭代求解，初值取稳相近似 p≈A(t_r)

`methods/SFA_CQSFA统一量子轨道框架.md` 参数表对应条目：「**鞍点方程** | ∂S/∂t=0, ∂S/∂p=0 | [[2610.16077]]」。

### 2.3 复时间隧穿表述

`method-topics/强场电离量子轨道方法.md`（第 21 行，§1.1）原文：

> 强场物理的主要工作区（10^13–10^15 W/cm²，光学至中红外波长）多为 γ≲1 的隧穿区，此时电离可视为「**在复时间平面上穿越被场压低的势垒**」，电离幅由**穿越作用量**控制——这一复时间/作用量语言是全部量子轨道方法的公共基础。

复时间平面上的具体规定（`method-topics/强场电离量子轨道方法.md` 第 58 行，扩展 B「鞍点求解的数值细节」）：

> **复时间平面**：t_i, t_r ∈ ℂ；Newton–Raphson 初值取稳相近似（p ≈ A(t_r)）

**Stokes 现象**（同页第 59 行）原文：

> **Stokes 现象**：鞍点对的 Stokes 线 crossing 处轨道贡献突变——轨道计数随场强变化，是「轨道突然出现/消失」的数学根源

**支切割**（同页第 60 行）原文：

> **支切割**：√(k²+κ²) 的分支选择决定电离 vs 复合通道一致性

### 2.4 Newton–Raphson 迭代方程与收敛判据

> **关键缺口（必须显式声明）**：**这五个方法页及其链接页中，没有给出 Newton–Raphson 迭代的更新公式（雅可比矩阵、步长表达式），也没有给出任何数值收敛判据（如残差阈值、最大迭代次数、相位收敛判据）。** 页面只给出以下三项可复现信息：
>
> 1. **迭代变量**：在复时间平面上解 `∂S/∂t_i=0`、`∂S/∂t_r=0`、`∂S/∂p=0`（三个方程、三个未知复数 `t_i, t_r, p`）。
> 2. **初值**：稳相近似 `p ≈ A(t_r)`。
> 3. **文献级验证判据**（`method-topics/强场电离量子轨道方法.md` 第 43 行，§2.3 验证清单）——这是页面给出的**唯一**数值检验标准（不是收敛判据，而是结果层面的正确性判据）：
>    - γ→0 极限复现 Landau 隧穿率（Popruzhenko 修正公式的标准检验[3]）；
>    - 关闭 Coulomb 修正退化回 SFA 复现短/长轨道干涉图样；
>    - TDSE 对照（原子体系用库内 1407.6613 的 3D TDSE 传播栈作基准[9]）。
>
> 补充（`papers/2503.14531.md`，第 56 行「鞍点方程三件套」）：该纳米结工作同样以**鞍点方程三件套**求解——「发射/传输处能量守恒 + 结内电子运动的准经典作用量鞍点方程」，可作第二套参照。

### 2.5 短轨道 vs 长轨道

`methods/强场近似_SFA.md`（第 20、31 行）：

- 原理段：「对传播相位作驻相近似后得到分立量子轨道（**短轨道/长轨道**），每条轨道有确定的**发生时刻与相位**」。
- 参数表：「**轨道干涉** | 长短轨道**相位差** → 谱干涉调制（plateau 调制周期随场强变化） | [2]」。

`method-topics/强场电离量子轨道方法.md`（第 34 行，③ 轨道分类）：

> 轨道分类：按 **∓π 相位差**与轨迹时长分短/长轨道族（气体 HHG 中 P₁–P₄ 类发射通道在 BSV 场下被推到不同最优压强，即 σ₃=−σ₁、σ₄=−σ₂ 的四通道结构）

轨道滤波策略（同页第 61 行）：

> **轨道滤波**：短轨道保留（phase matching 窗口）、长轨道压制（实验几何）

其他长短轨道的库内数值线索：

- `methods/三步模型.md` 参数表：「**复合时刻** | 电子约在电离后 **0.6–0.7 光周期**回碰；长短轨道分离 | [2]」。
- `concepts/强场电离.md`（第 31 行）：约 **0.65 个光周期**后回碰母离子。
- `reviews/hhg-methods-report.md`（第 647–650 行，液体 HHG 轨迹分离 LHHG-TS）：「短/长轨道**对比度 > 5:1**」。

> **来源页未给出**短轨道与长轨道相位差的**闭式表达式**（例如 $\Delta\varphi = \varphi_{\text{long}} - \varphi_{\text{short}}$ 的显式形式）。页面给出的判据是定性 + 半定量：「∓π 相位差」「相位差 → 谱干涉调制」。

### 2.6 幅度与相位的组合方式

`method-topics/强场电离量子轨道方法.md`（第 34 行，④ 幅度与相位）：

> 每条轨道贡献 **e^{iS}×预因子（van Vleck 因子 + 电离率 W(t_i)**），电离率用 Popruzhenko 任意频率 Coulomb 修正公式[3]；⑤ **谱合成**：对轨道求和做傅里叶分析，系综问题叠加量子统计平均。

（`e^{iS}` 这一因子写法为本提要据页面文字「贡献 e^{iS}×预因子」原样转写。）

---

## 3. 截止定律与 U_p

### 3.1 截止定律（多个来源一致）

| 来源文件 | 原文表达式 |
|---|---|
| `methods/强场近似_SFA.md`（第 29 行，参数表） | `E_cut = I_p + 3.17 U_p`（SFA 经典轨道回碰最大值） |
| `methods/三步模型.md`（第 27 行，参数表） | `E_cut = I_p + 3.17 U_p`（3.17 为经典轨道最大回碰动能系数） |
| `reviews/hhg-methods-report.md`（第 447 行，式 (4.7)） | `$$E_{\text{cut}} \approx 3.17\,U_p + I_p \tag{4.7}$$` |
| `concepts/截止定律.md`（第 22 行） | `ħω_max = I_p + 3.17·U_p` |
| `concepts/三步模型.md`（第 27 行） | `ħω_cutoff = I_p + 3.17 U_p` |
| `concepts/强场电离.md`（第 31 行） | `$\hbar\omega_{max}=I_p+3.17U_p$` |
| `concepts/MOC-HHG.md`（第 21 行） | `ħω_max = I_p + 3.17 U_p` |

### 3.2 U_p 的定义与数值换算（单位齐全）

**定义式**：

- `concepts/强场电离.md`（第 22 行）：`U_p = e^2E_0^2/4m_e\omega^2` 为有质动力能（ponderomotive energy）。
- `reviews/hhg-methods-report.md`（第 449 行）：「其中 ponderomotive 能 $U_p = e^2E_0^2/(4m\omega^2)$。」
- `concepts/截止定律.md`（第 25 行）：`U_p = e²E₀²/(4m_eω²)`：有质动能（ponderomotive energy），与光强 I 成正比、与频率 ω² 成反比。

**数值换算式（带单位）**：

`methods/强场近似_SFA.md`（第 30 行，参数表）与 `methods/三步模型.md`（第 26 行，参数表）一致，逐字：

$$
\text{U\_p [eV]} = 9.337\times10^{-14} \times \text{I[W/cm²]} \times \lambda^2[\mu\text{m}^2]
$$

`methods/三步模型.md` 另给出算例：「**（标准定义，800 nm、1×10¹⁴ W/cm² 下 U_p ≈ 5.98 eV）**」。

**标度律**：`concepts/高次谐波产生.md`（第 38 行）与 `concepts/高次谐波产生(HHG).md`（第 22 行）：`U_p \propto I/\omega^2`、`U_p \propto I\lambda^2`（波长标度，用于把截止推入水窗）。`concepts/截止定律.md`（第 30 行）：「使用更长波长驱动 → `U_p ∝ λ²`，但**单原子产率 ∝ λ⁻⁵**（不利）」。

### 3.3 U_p 如何进入截止与标度

`reviews/hhg-methods-report.md`（第 477–481 行，「第四步：截止推导」）原文：

> 最高能量轨道：电离时刻为零动能，返回时刻在电场峰值：
>
> $$E_{\text{final}}^{\text{max}} = 3.17U_p + I_p$$

**固体变体**（`reviews/hhg-methods-report.md` 第 451–455 行，式 (4.8)，Vampa et al. 修正）：

$$
E_{\text{cut}} \approx E_g + 2U_p \tag{4.8}
$$

其中 `E_g` 是带隙，`U_p` 中电子质量 `m` 替换为**有效质量 m***。（`reviews/briefing-2026-05-24.md` 第 140 行另记：不同取向的截止能量均符合 3.17 U_p 标度，但具体数值存在 **~5% 的偏差**，与晶格非线性系数 χ^(2) 各向异性一致。）

**谐波阶次上限算例**（`methods/三步模型.md` 第 28 行）：

$$
q_{\max} = (I_p + 3.17 U_p)/\hbar\omega_0
$$

「Ar 800 nm、3×10¹⁴ W/cm² 约 **H41 量级**」（该页标为"[1] 推算"）。

**双电子扩展**（`concepts/keV能区双电子效应扩展HHG.md` 第 20、25 行）：TAE-SFA 下解析截断 `4.7U_p`（双电子直接同步复合轨道）与 `5.5U_p`（含激发-复合中间通道），与经典简单人模型一致。

**量子几何修正**（`reviews/briefing-2026-05-24.md` 第 140 行）：`Δ ∝ Ω·E·k_F`（Berry 曲率×驱动场×费米动量），修正形式为 `3.17 U_p + Δ`。

---

## 4. CQSFA（Coulomb 修正 SFA）

### 4.1 物理定位与谱系

`methods/SFA_CQSFA统一量子轨道框架.md`（第 23–29 行）原文：

> **SFA（强场近似）**：电离幅对 Volkov 态（激光场中自由电子）展开，忽略束缚态之外的再散射细节——HHG 三步模型与 ATI 量子轨道理论的出发点。
>
> **CQSFA（Coulomb-corrected SFA，Keldysh–SFA–Popruzhenko 2008 谱系）**：SFA 基础上保留末态 Coulomb 势修正（**散射相位、轨迹偏折**），恢复光电子动量谱低能结构；[[2610.16077]] 的 **Q-CCSFA** 进一步把经典场量替换为量子光场期望/取样——量子光版 CQSFA。
>
> **固体对应**：气体 saddle-point + action phase 提取迁移到固体 SBE 半经典近似（课题 A 推导 Step 1.3）；系综平均引入 dephasing 与 SBE 显式退相干项构成对照方案（[[2610.19967]]）。

参数表（该文件第 35–38 行）：

| 要素 | 内容 | 出处 |
|---|---|---|
| 鞍点方程 | `∂S/∂t=0, ∂S/∂p=0` | [[2610.16077]] |
| CQSFA 谱系 | `Keldysh–SFA–Popruzhenko (2008)` | [[2610.16077]] |
| 量子化扩展 | `Q-CCSFA：场量→量子期望/取样` | [[2610.16077]] |
| 固体迁移 | `SBE 半经典 + saddle-point（课题 A Step 1.3）` | [[2610.19967]] |
| dephasing 对照 | `系综平均 vs SBE 显式退相干项` | [[2610.19967]] |

代表作行（第 48 行）：`Keldysh (1965)；Popruzhenko 谱系 (2008)；[[2610.16077]]（Q-CCSFA）；[[2610.19967]]（固体迁移对照）`。

### 4.2 Coulomb 修正的加入方式

`method-topics/强场电离量子轨道方法.md`（第 25 行，§1.3）原文：

> 纯 SFA 丢弃末态 Coulomb 势，导致低能结构缺失与绝对产额偏差。**Popruzhenko–Bauer 谱系引入 Coulomb 修正：对作用量与波函数幅度加末态散射相位与轨迹偏折修正[3]**；Popruzhenko、Paulus 与 Bauer 进一步给出 Coulomb 修正量子轨道的系统构造，**使轨迹在原点附近无奇点且可数值传播**[4]。修正后的 CQSFA 在任意激光频率下与 TDSE 符合良好[3]。

参考文献（第 81–82 行，逐字）：

- [3] S. V. Popruzhenko, V. S. Mur, V. S. Popov, A. Becker, "Strong field ionization rate for arbitrary laser frequencies," J. Phys. B 41, 081001 (2008). https://doi.org/10.1088/0953-4075/41/8/081001
- [4] S. V. Popruzhenko, G. G. Paulus, D. Bauer, "Coulomb-corrected quantum trajectories in strong-field ionization," Phys. Rev. A 77, 053409 (2008). https://doi.org/10.1103/PhysRevA.77.053409

### 4.3 带 Coulomb 项的轨迹方程

> **关键缺口（必须显式声明）**：**Coulomb 修正后的作用量显式表达式、带 Coulomb 项的轨迹方程、散射相位积分表达式，在这五个方法页及其链接页中均未给出。** 页面给出的只有定性的"加末态散射相位与轨迹偏折修正"与"轨迹在原点附近无奇点且可数值传播"这一性质描述。
>
> 页面中出现的**唯一的显式散射相位式**在 `method-topics/阿秒计量方法体系.md`（第 34 行，② 关联），但**它属于 RPAE 相关波包而非 CQSFA**：
>
> > ① 束缚态：Hartree–Fock 自洽场；连续态：HF frozen-core + **散射相位 δ_{ℓ,k}**（**Coulomb 相移 η_{ℓ,k}** + 短程修正）；② 关联：RPAE（含交换随机相位近似）……保留 time-forward 极点相位 φ^RPAE；③ 波包：分波展开 `Ψ(k,t)=Σ_ℓ c_ℓ(k,t) R_{ε,ℓ}(r) Y_{ℓ,m}(Ω)`，矩阵元 `D_k^i=⟨φ_k|r·E|Ψ_i⟩` 闭式表达；……
>
> 即：**散射相位 δ_{ℓ,k} 与 Coulomb 相移 η_{ℓ,k} 存在于 KB 中，但它们属于 HF+RPAE 关联电离波包路径，不是 CQSFA 的散射相位积分。** CQSFA 的 Coulomb 散射相位积分表达式需回 Popruzhenko–Paulus–Bauer (PRA 77, 053409 (2008)) 原文获取。

### 4.4 CQSFA 的数值与验证流程

`method-topics/强场电离量子轨道方法.md`（第 34 行）：

> ④ 幅度与相位：每条轨道贡献 e^{iS}×预因子（van Vleck 因子 + 电离率 W(t_i)），**电离率用 Popruzhenko 任意频率 Coulomb 修正公式[3]**

验证清单（第 43 行）：

> - γ→0 极限复现 Landau 隧穿率（Popruzhenko 修正公式的标准检验[3]）；
> - **关闭 Coulomb 修正退化回 SFA 复现短/长轨道干涉图样**；
> - TDSE 对照（原子体系用库内 1407.6613 的 3D TDSE 传播栈作基准[9]）。

适用边界（第 45 行）：

> ✅ 隧穿区电离谱、HHG 轨道分辨解释、量子光场读出。❌ 多电子关联缺失（对照 RPAE/TDSE）；**Coulomb 修正沿末态单散射近似，深束缚/低能区仍有偏差**；固体问题不可直接套用气体公式（需 SBE/Bloch 加速重表述）。

### 4.5 固体版鞍点方程（Berry 几何进入）

`concepts/solid-HHG-theory-methods-survey.md`（第 39 行、第 61–66 行）——这是 KB 中唯一给出**固体版双鞍点方程显式式**的页面：

> 有效跃迁偶极 $\boldsymbol{\mathcal{Q}}^{\mathbf{k}}=\Delta\boldsymbol{\mathcal{A}}^{\mathbf{k}}-\mathbf{d}^{\mathbf{k}}$（Berry 联络差减跃迁偶极）同时进入**能量与动量两个鞍点方程**，把几何相位效应编码进谐波相位。

**鞍点方程（半经典近似）**：

$$
\omega_g^{\boldsymbol{\kappa}(t,s)}+\mathbf{F}(s)\cdot\boldsymbol{\mathcal{Q}}^{\boldsymbol{\kappa}(t,s)} = 0, \qquad
\Delta\mathbf{R}^{\mu}\equiv\Delta\mathbf{r}-\boldsymbol{\mathcal{D}}^{\mathbf{k},\mu}+\boldsymbol{\mathcal{Q}}^{\boldsymbol{\kappa}(t,s)} = \mathbf{0}
$$

配套的 Berry 联络与规范式（同页第 71、41 行）：

$$
|\tilde{u}_n^{\mathbf{k}}\rangle = e^{i\varphi_n^{\mathbf{k}}}|u_n^{\mathbf{k}}\rangle, \qquad \boldsymbol{\mathcal{A}}_n^{\mathbf{k}} = i\langle u_n^{\mathbf{k}}|\nabla_{\mathbf{k}}|u_n^{\mathbf{k}}\rangle
$$

$$
\boldsymbol{\Omega}_n=\nabla_{\mathbf{k}}\times\boldsymbol{\mathcal{A}}_n^{\mathbf{k}}
$$

SBE 速度规范完整方程（同页第 49 行）与带间/带内电流（第 57–58 行）：

$$
\dot{\rho}_{mn}^{\mathbf{K}}(t) = -i\left[E_m^{\mathbf{K}+\mathbf{A}(t)}-E_n^{\mathbf{K}+\mathbf{A}(t)}-\frac{i(1-\delta_{mn})}{T_2}\right]\rho_{mn}^{\mathbf{K}}(t) - i\mathbf{F}(t)\cdot\sum_l\left[\mathbf{d}_{ml}^{\mathbf{K}+\mathbf{A}(t)}\rho_{ln}^{\mathbf{K}}(t)-\rho_{ml}^{\mathbf{K}}(t)\mathbf{d}_{ln}^{\mathbf{K}+\mathbf{A}(t)}\right]
$$

$$
\mathbf{j}_{\text{ter}}(t) = -\sum_{\mathbf{K}}\sum_{m\neq n}\rho_{nm}^{\mathbf{K}}(t)\,\mathbf{p}_{mn}^{\mathbf{K}+\mathbf{A}(t)}, \qquad
\mathbf{j}_{\text{tra}}(t) = -\sum_{\mathbf{K}}\sum_n\rho_{nn}^{\mathbf{K}}(t)\,\mathbf{p}_{nn}^{\mathbf{K}+\mathbf{A}(t)}
$$

CDO / SDO 退相干算符（同页第 77–78 行）：

$$
\frac{1}{T_2^{\text{CDO}}}\propto\frac{1}{|E_m^{\mathbf{k}}-E_n^{\mathbf{k}}|}, \qquad
\frac{1}{T_2^{\text{SDO}}} = \frac{1}{T_2}\, f(\Delta E_{\mathbf{k}}),\quad f\to 0 \text{ 当 } \Delta E_{\mathbf{k}}\to 0
$$

其中 $\mathbf{K}$ 为随 $\mathbf{A}(t)$ 运动的移动参考系晶行动量，$\mathbf{d}_{mn}^{\mathbf{k}}=i\langle u_m^{\mathbf{k}}|\nabla_{\mathbf{k}}|u_n^{\mathbf{k}}\rangle$。

---

## 5. Keldysh 参数与 ADK 准静态速率

### 5.1 Keldysh 参数 γ 的定义式（三种等价写法，均在 KB 中）

| 来源文件 | 原文公式 | 符号说明 |
|---|---|---|
| `method-topics/强场电离量子轨道方法.md`（第 21 行） | `γ = ω√(2I_p)/F` | `F` 场强 |
| `concepts/strong-field-ionization.md`（第 22 行） | `$\gamma = \omega\sqrt{2I_p}/F$` | `I_p` 电离势，`F` 场强，`ω` 激光频率；「它刻画隧穿时间与光周期之比」 |
| `concepts/强场电离.md`（第 22 行） | `$\gamma = \omega\sqrt{I_p/2U_p}$` | `U_p = e^2E_0^2/4m_e\omega^2` |
| `concepts/强场电离计量.md`（第 22 行） | `γ = √(Ip/2Up)`（Up ∝ I/ω²） | |
| `concepts/strong-field-ultrafast.md`（第 22 行） | `γ = √(Iₚ/2Uₚ)` | |
| `concepts/strong-field-ultrafast-optics.md`（第 22 行） | `γ = ω√(2m·Ip)/(eE₀)` | |
| `concepts/强场超快探测.md`（第 22 行） | `$\gamma=\omega\sqrt{2mI_p}/eE$` | |

（`strong-field-ultrafast-optics.md` 与 `强场超快探测.md` 的写法带 `√(2m·Ip)`，与 `ω√(2I_p)/F` 在原子单位制下等价，但页面未做换算说明；引用时按各自页面原样保留。）

### 5.2 γ 的区间判据（`methods/keldysh.md` 核心内容）

`methods/keldysh.md`（第 19 行，原理段）原文：

> Keldysh 参数 γ（**随场强增大、频率降低而减小**）区分强场电离机制：**γ≲1 时电子-空穴对在峰值场经带间隧穿产生、三步图像适用；γ≈1 标定隧穿-多光子过渡区，指示体系工作在非微扰强场区间**。

参数表（该文件第 25–26 行）：

| 参数 | 数值 | 出处 |
|---|---|---|
| 隧穿极限阈值（三步图像适用条件） | `γ≲1`（无量纲） | paper:2014-1409.2725-theoretical-analysis-of-high-harmonic-generation-in-solids |
| 隧穿-多光子过渡区位置 | `γ≈1`（无量纲） | paper:2011-1112.1139-redshift-in-the-optical-absorption-of-zno-single-crystals-in |

适用边界（同文件第 45 行）：

> 三步图像与带间隧穿描述**仅在 γ≲1 的隧穿极限内可靠**；γ≈1 处于隧穿-多光子机制混合的过渡区，判据仅作**半定量分界**，γ 明显大于 1 后隧穿极限图像失效。

`concepts/强场电离.md`（第 24–29 行）给出完整分区表：

| 区域 | 条件 | 主导机制 | 典型理论 |
|---|---|---|---|
| 多光子区 | γ ≫ 1 | 同时吸收 n 个光子越过阈值 | 微扰论、PPT |
| 隧穿区 | γ ≪ 1 | 场压低库仑势垒、电子量子隧穿 | ADK、KFR |
| 过渡区 | γ ~ 1 | 非绝热隧穿 | Yudin–Ivanov、TDDFT |
| 越垒区 | 场强超过 OBI 阈值 | 势垒被压至束缚能级之下 | 准静态模型 |

### 5.3 ADK 准静态速率（完整式）

`method-topics/强场电离量子轨道方法.md`（第 49–53 行，扩展 A「PPT/ADK 定量框架」）逐字复现：

> 隧穿区电离率的解析谱系：**PPT 理论**（Perelomov–Popov–Terent'ev 1966）给出任意频率准静态近似下的电离率（含库仑尾修正）；其 γ→0 极限即 **ADK**（Ammosov–Delone–Krainov）公式：

$$
\text{W\_ADK} \propto |C_{n^*l^*}|^2 \cdot F/(\kappa^2) \cdot (2\kappa^3/F)^{2n^*-|m|-1} \cdot \exp[-2\kappa^3/(3F)]
$$

> （**κ=√(2I_p)，n*=Z/κ**）——指数因子即「穿越作用量」的 WKB 面积。Popruzhenko 2008 的任意频率 Coulomb 修正把该公式推广到 **εω ~ I_p 区（修正因子乘入指数）**[3]。
>
> 数值实践：**ADK 作初值/权重，CQSFA 轨道作动力学，TDSE 作基准——三层精度栈**。

**符号定义**：`F` 峰值电场强度，`\kappa = \sqrt{2I_p}`（库仑穿透深度/动量尺度，`I_p` 为电离势），`n^* = Z/\kappa`（有效主量子数，`Z` 为电离度/电荷数），`l^*` 有效轨道角动量量子数，`m` 磁量子数，`C_{n^*l^*}` 为归一化系数（Clebsch–Gordan 型组合系数），指数项 `\exp[-2\kappa^3/(3F)]` 为准静态隧穿 WKB 指数。

**量级式变体**（`methods/三步模型.md` 第 29 行，参数表，出处 Ammosov–Delone–Krainov, Sov. Phys. JETP 64, 1191 (1986)）：

$$
\text{Y} = \text{C}\cdot|\Psi|^2\cdot\exp\big(-(2\kappa^3)/(3E)\big),\quad \kappa=\sqrt{2I_p}
$$

**指数依赖形式**（`concepts/强场电离计量.md` 第 22 行）：

$$
w \propto \exp[-2(2I_p)^{3/2}/(3E)]
$$

同页解读：「电离信号对场强 E 与电离能 Ip 呈指数放大响应。这一指数依赖既是"以电离做计量"的物理基础（单位场强变化可引起产额量级变化，**Fisher 信息极大**），也是其软肋：**对逐发激光强度抖动极度敏感**。」

### 5.4 `methods/keldysh.md` 的其余参数表条目（逐字）

库内方法卡回补参数（`methods/keldysh.md` 第 28–38 行）：

| 参数 | 数值 | 出处 |
|---|---|---|
| zeta 参数（纳米结尺寸判据） | `ζ = γ·ln(γ+√(1+γ²))/(2δ)`，无量纲 | [[2503.14531]] |
| regime 分界 | `ζ > 1`：光子辅助隧穿主导（与 γ 无关）；`ζ < 1`：激光场/Keldysh 主导 | [[2503.14531]] |
| 光子辅助隧穿电流特征 | `J ~ exp[−2d·√(2m(|E0|eff − nħω))/ħ]`（矩形势垒指数衰减） | [[2503.14531]] |
| 基本信息 | arXiv:2511.15100（2025，4 作者） | 核心要点 |
| 可调参数总数 | 5 个（归一化前因子 a0 + a1–a4） | [[2507.03996]]（arXiv 2507.03996） |
| 拟合输入电离概率 | 51 个（单一强度 8×10¹³ W/cm²） | [[2507.03996]] |
| 验证波长范围 | 0.2–1.2 μm | [[2507.03996]] |
| 验证强度范围 | 0.8–1.5×10¹⁴ W/cm² | [[2507.03996]] |
| 经典轨迹验证的电子到达阈值 | r ≥ 21 Å | [[2507.03996]] |
| 准静态隧穿指数因子 | `e^{-2κ³/3|E|}`（Eq.11），另含 **Tong-Lin 型修正** `e^{-κ(a1a2)²|E|}` | [[2507.03996]] |

**δ 的定义**（`papers/2503.14531.md` 第 88、99 行）：`δ = ħω²·m·d/(|e|F)` 为 **Herink 空间受限长度参数**（`d` 为结宽）。

**GASFIR 准静态极限**（`papers/2025-2507_03996-...md`，第 117 行）：对常数场做鞍点积分得到 `Γ_QS(E)`（Eq.9），中等场强下退化为含 `e^{-2κ³/3|E|}` 隧穿项的解析式（**Eq.11**），且出现与 Tong-Lin 经验修正等价的 `e^{-κ(a1a2)²|E|}` 项，证明模型在 **barrier-suppression 区也能正确抑制过电离**。该文的核函数构造链（原文）：「先对氢 1s 偶极矩阵元做小动量高斯近似 `d(p)=a0 exp(-τp²/2)/p` 获得可积核 `f_Gauss`（**Eq.C3**），再将其推广为含 4 参数的 `f(t,T)`（**Eq.7**）」；「5 参数通用核函数 f(t,T)：将 SFA 动量积分核推广为含归一化前因子 a0 和 a1-a4 的紧凑解析表达式（Eq.7），在 **T→0 和 T→∞ 两个极限均精确还原 SFA 核的标度行为**，中间区域由 4 个物理参数吸收 **Coulomb 效应、基态极化（AC Stark）和激发态跃迁**」；「电离率定义的双重约束范式：明确要求率泛函必须同时满足 (1) 重建正确电离概率 `P=1-exp(-∫Γ dt)` 和 (2) 在 SFA 极限下还原已知率」。

**固体迁移的修正要求**（同页第 104 行）：「(1) 固体中电离终态是 Bloch 波而非平面波，核 K(t,T) 中的偶极矩阵元和动量积分需替换为带间跃迁矩阵元；(2) 周期势导致能带结构，**Ip 应替换为带隙 Eg 且依赖 k**，多带耦合使核函数可能需扩展；(3) 800nm 下 TMD/ZnO 的 **Keldysh 参数 γ~1-2 处于多光子与隧穿交叉区**，正是 GASFIR 非绝热核设计的优势区间。」

### 5.5 ADK 的适用边界（准静态假设的失效条件）

`concepts/强场电离.md`（第 35 行）：

> **非绝热与多电子效应**：短波长/高频下场在隧穿时间内显著变化，**绝热 ADK 图像失效**，需非绝焦修正或直接求解含时薛定谔/TDDFT 方程，后者还能纳入多电子关联与表面/团簇体系。

`concepts/sub-cycle-dynamics.md`（第 22 行）：

> 隧穿电离率（如 ADK/PPT 公式）对场强呈指数依赖，且场峰附近电离窗口极窄（**~几十阿秒至数百阿秒**），导致电离事件在光周期内高度局域化，形成天然的"**电离门控**"。

---

## 6. 固定能带半经典作用量与鞍点轨迹（`methods/固定能带半经典作用量与鞍点轨迹.md`）

该页**全部正文只有一句方法定位 + 两条证据锚点 + 一条审计补录说明**，**不含任何公式**。全文逐字：

> 来源将该方法用于分析**缀饰带极值**和**空间变化驱动场**，并指出**鞍点轨迹的局域性**适合描述**共振近场中的局域过程**。
>
> ## 证据锚点
> - [[2610.05895]] — 由 `briefing-2026-10-30.md` 溯源核对；P0 级匹配
> - [[2609.38727]] — 由 `briefing-2026-10-30.md` 溯源核对；P0 级匹配
>
> > 补录于 2026-12-09T14:46:05Z（深度转化审计 `memory/method-topics-anchor-patch-20261209.json`）。来源文件本身无可核验 arXiv/DOI，锚点取论文库中经主题核对的实存笔记页；P2 项为背景支撑，不构成参数出处。

**锚点论文的具体结论**（`reviews/briefing-2026-10-30.md` 第 19、21 行）：

- **[2610.05895] Bifurcation of laser-dressed band extrema（Frolov 组）**：强低频场下缀饰带隙极小在**临界场分岔**（quartic normal form 二次系数变号），主导项是场修正带曲率而非 Stark 移动。破坏的恰是**鞍点作用量所在的 k 区域**——固定能带半经典元素的**第三种失效方式（拓扑性，驻点分裂）**。
- **[2609.38727] Metaphotonics for HHG（Kivshar 组综述）**：三类共振（等离激元/Mie/quasi-BIC）；绝对转换效率仍是领域瓶颈；点名的理论缺口（共振近场 + 能带自洽的微观描述）正是半经典作用量能填的——**鞍点轨迹是局域的，天然适配空间变化驱动场**。

**关联线索**（`reviews/briefing-2026-07-28.md` 第 18、29–30 行）：PINN 解强场鞍点方程（arXiv:2603.15786，「SFA 下直接 ATI，无监督 ML 替代 Newton 求解器」）；PINN 扩展到 HHG 会因 "**nearly coalescent saddles**" 破坏训练稳定性——「在带内/带间通道接近合并（crossing 或 K/K' 谷附近）的参数区域，**传统 saddle 近似失效**，PL 框架是给这种 caustic 提供数学严格工具」。

**同族固体 SBE 页面**（`method-topics/固体HHG数值计算方法体系.md` 第 173 行反向链接本页）——本页被该专题作为「固定能带半经典作用量 + 鞍点轨迹」的挂载点。

---

## 7. 缺口清单（实现前必须回原文补齐的项）

| # | 缺失项 | 现状 | 建议回溯来源 |
|---|---|---|---|
| 1 | **Lewenstein 完整偶极积分**（含 `S(p,t,t')` 显式式、动量积分、ADK 因子、复合截面） | 只有 `d_NL(t)` 简化式（`reviews/hhg-methods-report.md` 第 469 行）与文字描述三因子结构 | Lewenstein et al., PRA 49, 2117 (1994)；Le et al., arXiv:0707.4192 |
| 2 | **作用量 S(p,t,t') 的闭式展开** | 仅有「S 为赝动能+电离能作用量」的定性说明 | 同上；`method-topics/强场电离量子轨道方法.md` §1.2 |
| 3 | **Newton–Raphson 更新式 + 收敛判据** | **完全缺失**（仅给初值 `p ≈ A(t_r)` 与三条结果级验证判据） | Popruzhenko–Paulus–Bauer, PRA 77, 053409 (2008) |
| 4 | **Coulomb 修正作用量 + 带 Coulomb 项轨迹方程 + 散射相位积分** | **完全缺失**（仅定性"加散射相位与轨迹偏折修正"） | Popruzhenko–Paulus–Bauer, PRA 77, 053409 (2008) |
| 5 | **短/长轨道相位差闭式** | 仅有「∓π 相位差」定性判据 | Lewenstein et al. PRA 49, 2117 (1994) |
| 6 | **复杂时间隧穿作用量的显式形式** | 仅「在复时间平面上穿越被场压低的势垒」的文字 + `t_i, t_r ∈ ℂ` | Keldysh, Sov. Phys. JETP 20, 1307 (1965) |
| 7 | `methods/sfa.md` | **无公式**，仅原理/边界/代表作 | — |
| 8 | `methods/固定能带半经典作用量与鞍点轨迹.md` | **无公式**，仅一句方法定位 | 锚点论文 2610.05895 / 2609.38727 |

---

## 8. 完整参考与出处

**方法页（一级）**：`methods/强场近似_SFA.md`、`methods/sfa.md`、`methods/固定能带半经典作用量与鞍点轨迹.md`、`methods/SFA_CQSFA统一量子轨道框架.md`、`methods/keldysh.md`

**二级承载页**：`method-topics/强场电离量子轨道方法.md`、`reviews/hhg-methods-report.md`、`concepts/Lewenstein模型.md`、`concepts/strong-field-ionization.md`、`concepts/强场电离.md`、`concepts/强场电离计量.md`、`concepts/截止定律.md`、`concepts/三步模型.md`、`concepts/solid-HHG-theory-methods-survey.md`、`concepts/MOC-HHG.md`、`concepts/sub-cycle-dynamics.md`、`concepts/keV能区双电子效应扩展HHG.md`、`methods/三步模型.md`、`method-topics/固体HHG数值计算方法体系.md`、`method-topics/阿秒计量方法体系.md`、`papers/2503.14531.md`、`papers/2025-2507_03996-a-general-approximator-for-strong-field-ionization-rates.md`、`reviews/briefing-2026-10-30.md`、`reviews/briefing-2026-07-28.md`、`reviews/briefing-2026-05-24.md`

**原始文献（页面内给出）**：

- [1] P. B. Corkum, Phys. Rev. Lett. 71, 1994 (1993). https://doi.org/10.1103/PhysRevLett.71.1994
- [2] M. Lewenstein et al., Phys. Rev. A 49, 2117 (1994). https://doi.org/10.1103/PhysRevA.49.2117
- [3] M. V. Ammosov, N. B. Delone, V. P. Krainov, Sov. Phys. JETP 64, 1191 (1986).
- [4] L. V. Keldysh, Sov. Phys. JETP 20, 1307–1314 (1965).
- [5] S. V. Popruzhenko, V. S. Mur, V. S. Popov, A. Becker, J. Phys. B 41, 081001 (2008). https://doi.org/10.1088/0953-4075/41/8/081001
- [6] S. V. Popruzhenko, G. G. Paulus, D. Bauer, Phys. Rev. A 77, 053409 (2008). https://doi.org/10.1103/PhysRevA.77.053409
- [7] Le et al., J. Phys. B 41, 132001 (2008), arXiv:0707.4192. https://doi.org/10.1088/0953-4075/41/13/132001
- [8] Kuchiev & Ostrovsky, physics/9906053（量子三步理论）
- [9] Corkum & Krausz, Nature Physics 3, 523 (2007). https://doi.org/10.1038/nature02967
- [10] Vampa et al., PRL 2015（固体截止 `E_g + 2U_p`）

<!-- linsai-wikilinks -->
## 关联概念

- [[1407.6613]]
- [[2503.14531]]
- [[2507.03996]]
- [[2609.38727]]
- [[2610.05895]]
- [[2610.16077]]
- [[2610.19967]]
- [[Berry 曲率]]
- [[Lewenstein模型]]
- [[SFA_CQSFA统一量子轨道框架]]
- [[TDDFT]]
- [[TDSE]]
- [[[2609.38727] Metaphotonics for HHG]]
- [[[2610.05895] Bifurcation of laser-dressed band extrema]]
- [[keV能区双电子效应扩展HHG]]
- [[keldysh]]
- [[sfa]]
- [[strong-field-ionization]]
- [[strong-field-ultrafast]]
- [[sub-cycle-dynamics]]
- [[三步模型]]
- [[固体HHG]]
- [[固定能带半经典作用量与鞍点轨迹]]
- [[强场电离]]
- [[强场电离计量]]
- [[强场电离量子轨道方法]]
- [[强场超快]]
- [[强场超快探测]]
- [[强场近似_SFA]]
- [[截止定律]]
- [[量子几何]]
- [[隧穿时间]]
- [[高次谐波产生]]
- [[高次谐波产生(HHG)]]
<!-- /linsai-wikilinks -->

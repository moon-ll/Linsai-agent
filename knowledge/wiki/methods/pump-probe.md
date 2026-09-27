---
title: "pump-probe"
type: "methods"
created: "2026-09-12T06:40:22Z"
updated: "2026-09-27T04:59:25Z"
tags: ["方法学", "type/method"]
related: ["2022-s41598-022-12348-5-attosecond-stable-dispersion-free-delay-line-for-easy-ultraf", "2024-PMC10881040-compact-realization-of-all-attosecond-pump-probe-spectroscop", "2024-s41567-024-02640-8-ultrafast-high-harmonic-spectroscopy-of-solids", "2025-s41467-025-62162-6-attosecond-spectroscopy-of-molecular-charge-transfer-uncover", "2026-2607_18421-coherent-magnons-driven-by-photomodulated-anisotropy-in-alte", "2509.11722", "2607.18421", "2609.17500", "Berry曲率", "交变磁体"]
source_raw: ""
growth_stage: "mature"
confidence: 0.9
updated_at: "2026-09-27T03:04:10Z"
settled_count: 12
aliases: ["pump-probe", "pump probe", "pumped-probe", "transient reflectivity", "time-resolved reflectivity", "泵浦探测", "抽运探测", "泵浦-探测"]
---

<!-- methods-settle:v1 -->

## 原理

泵浦脉冲将样品激发到非平衡态，经可控延迟后由探测脉冲读取瞬态信号——飞秒波段读取瞬态光谱/显微衬度以追踪光激发后手性畴布居随延迟时间的演化，或以平衡探测的瞬态偏振旋转对序参量成像（如共线泵浦-探测构型下同时时空分辨MnTe奈尔矢量取向与相干磁振子振荡，并可通过光致各向异性调制使高温下磁振子频率随泵浦注量升高），也可采用时间分辨磁光Kerr谱（TR-MOKE）在同一MnTe交替磁体系于亚皮秒-纳秒尺度读取奈尔序的瞬态退磁与恢复动力学——且TR-MOKE已被证明在净磁矩为零的反铁磁/交变磁体中仍可时域读出自旋序参量动力学（净磁矩为零并非Kerr读出的限制）——还可在驱动开启后的飞秒-皮秒窗口内直接读取非平衡拓扑性质（如Floquet陈绝缘体中的Berry曲率）并可推广至器件级超快调制测量——以瞬态聚焦效率为读出通道提取非线性超透镜的超快调制（ps量级响应时间与约30%调制深度），或以飞秒时间分辨反射率为读出通道跟踪激发后电子布居与晶格（相干声子）动力学的超快演化、标定电子不稳定性的时间窗口——还可用泵浦-探测瞬态高次谐波（transient HHG）为读出通道，谐波对Mott转变、声子、自旋/磁序动力学呈亚周期响应，可跟踪瞬态电子结构与有序相演化，并可借助半导体高次谐波'自探测'叠层成像（self-probed ptychography）拓展读出方式：纳米图案化晶体同时充当成像物体与谐波产生介质，空间相干的固体HHG作为内在自探针，在紧聚焦、低平均功率飞秒光纤激光条件下即可对物体实现含结构信息的相干衍射成像与相位重构，而泵浦-探测时间分辨谐波谱在延迟维度扩展扫描，把单次相位重构推广为瞬态相位随时间演化的轨迹测量——亦可用时间分辨二次谐波（trSHG）为读出通道，同时实时读取铁电极化（反演对称性破缺）与相干滑移声子振荡、实现序参量级的时间分辨探测，并可扩展为双泵浦-探测构型（同时扫描双泵浦脉冲间延迟与泵浦-探测延迟），通过同相顺序激发（'冷驱动'，要求振动相干性持续超过电子激发）突破单脉冲相干声子振幅饱和、在等总光能下显著提升滑移声子振幅，从而实现激发态大振幅相干振动谱学——并可将旋转各向异性SHG（RA-SHG）推广到非平衡态的时间分辨泵浦-探测（时间分辨RA-SHG）：以SHG强度随方位角/偏振旋转的角依赖约束对称性允许的非线性极化率张量分量并区分候选点群（正入射几何用平行/交叉偏振通道，斜入射几何经SS/SP/PS/PP四通道中P偏振的面内-面外混合场可选测含z指标的张量元），从而在超快时间尺度追踪对称性与序参量演化，且与SHG显微互补——后者可视化管理对称性相关畴的空间组织——阿秒波段则以双色XUV间的可变延迟扫描电子/离子产额直接读取阿秒尺度超快动力学——并借助免逐点重对准的宽范围延迟线逐点/连续扫描延迟轴以分辨跨越阿秒至纳秒多个量级的超快动力学。

## 参数表

| 参数 | 数值 | 出处 |
| --- | --- | --- |
| 泵浦波长 | 700 nm | paper:2026-2607.18421-coherent-magnons-driven-by-photomodulated-anisotropy-in-alte |
| 探测波长 | 520 nm | paper:2026-2607.18421-coherent-magnons-driven-by-photomodulated-anisotropy-in-alte |
| 聚焦物镜数值孔径 | N.A. = 0.25（正入射共线泵浦-探测） | paper:2026-2607.18421-coherent-magnons-driven-by-photomodulated-anisotropy-in-alte |
| 低温相干磁振子振荡频率范围（10–20 K） | ≈10–30 GHz（空间分布） | paper:2026-2607.18421-coherent-magnons-driven-by-photomodulated-anisotropy-in-alte |
| 动力学行为温区转变温度 | T ≈ 120 K | paper:2026-2607.18421-coherent-magnons-driven-by-photomodulated-anisotropy-in-alte |
| MnTe奈尔温度 | TN ∼ 310 K | paper:2026-2607.18421-coherent-magnons-driven-by-photomodulated-anisotropy-in-alte |
| TR-MOKE追踪交替磁Néel序退磁/恢复动力学的时域窗口（MnTe） | 亚皮秒–纳秒 | paper:2026-PhysRevLett.136.256702-ultrafast-magneto-optical-fingerprints-of-altermagnetism-in |
| 非线性超透镜聚焦效率调制响应时间 | ~ps量级 | paper:2026-2608.24633-ultrafast-tuning-of-the-focusing-efficiency-of-a-nonlinear-a |
| 非线性超透镜聚焦效率调制深度 | ~30% | paper:2026-2608.24633-ultrafast-tuning-of-the-focusing-efficiency-of-a-nonlinear-a |
| WTe2滑移声子单脉冲振幅饱和对应的吸收注量 | F_sat ≈ 1.6 mJ cm⁻² | paper:2025-2508.16422-coherent-phonon-control-beyond-amplitude-saturation-in-a-sli |
| 滑移声子振幅饱和对应的电子温度（ab initio预测） | T_sat = 3100 K | paper:2025-2508.16422-coherent-phonon-control-beyond-amplitude-saturation-in-a-sli |
| 双脉冲同相顺序激发（Δt_p-p = 2Ts）滑移声子振幅提升（等总光能） | 至多 ~50% | paper:2025-2508.16422-coherent-phonon-control-beyond-amplitude-saturation-in-a-sli |

## 适用边界

时间分辨本领受限于泵浦/探测脉宽与时间抖动，在阿秒/XUV波段还须依赖亚飞秒级延迟轴标定与XUV色散（啁啾）管理才能获得fs级时延定量不确定度；序参量成像、非平衡拓扑读取与器件级调制测量均要求样品/器件具有与目标量耦合的可测瞬态信号且光激发动力学可重复——不同读出通道的时域覆盖与前提不同：磁光Kerr读出可覆盖亚皮秒-纳秒的退磁/恢复动力学且不要求净磁矩（但需目标自旋序与可测瞬态Kerr信号耦合），时间分辨反射率读出可跟踪电子布居与相干声子动力学（需反射率变化与目标电子/晶格动力学耦合），瞬态HHG读出可实现亚周期响应（需固体样品在强场条件下可产生HHG且谐波信号与目标有序相/电子结构耦合），自探测HHG叠层成像读出则进一步要求样品本身为可在强场（~0.2 TW/cm²量级峰值强度）下产生空间相干谐波的固体、纳米图案化晶体兼作物体与产生介质（2-in-1构型），且瞬态相位轨迹测量须在每一延迟点重复叠层扫描与重构、依赖衍射图样信噪比与重构收敛，非线性超透镜聚焦效率调制读出覆盖~ps量级响应，Berry曲率等非平衡拓扑性质仅在驱动开启后的飞秒-皮秒瞬态窗口内可读——trSHG读出需体系具反演对称性破缺及可测瞬态SHG响应，而时间分辨RA-SHG进一步受SHG对称性分析的固有局限约束：单一几何测得的角度依赖只是完整非线性极化率张量在该几何下的投影，不同点群在未触及区分性张量元时可产生相同或相近图样、故不唯一确定点群，消歧需多偏振通道（斜入射SS/SP/PS/PP）、变入射角、正/斜入射组合、不同晶面及光子能量依赖、相位敏感或畴分辨SHG；斜入射下仅旋转偏振一般不等价于旋转样品方位（除非散射面同步旋转），解读角依赖须谨慎，并须标定偏振光学（对准、偏振依赖透射/延迟、正交通道泄漏）、抑制杂散背景光、并以跨相变跟踪对称破缺分量的出现来增强指派置信度；正入射几何无法触及含z指标的面外张量元（需斜入射）——单脉冲相干声子驱动还受振幅饱和限制：WTe2滑移声子振幅在吸收注量约1.6 mJ cm⁻²（对应ab initio电子温度3100 K）处饱和、更高注量下反而下降（线性DECP模型失效，须态分辨描述：高能载流子布居产生的均匀电荷分布反制滑移模驱动力），泵浦脉冲重叠导致的振幅抑制可持续约2 ps（与载流子寿命一致），突破该极限需振动相干性长于电子激发的双脉冲同相顺序激发（'冷驱动'）方案；结合WTe2/MoTe2瞬态反射率与时间分辨X射线衍射结果，该饱和行为可能是此类体系的一般特征，更高频声子模振幅仍随注量单调增长；MnTe中奈尔矢量振荡仅低温钉扎于平衡取向、高温则位移到非平衡取向且频率随注量上升（与常规加热软化相反），解读频率移动须区分光致各向异性与热效应——对不可逆/单次过程及无瞬态响应体系不适用。

## 代表作

- paper:2026-2603.22921-chemical-and-optical-control-of-chiral-domain-dynamics-in-1t
- paper:2024-PMC10881040-compact-realization-of-all-attosecond-pump-probe-spectroscop
- paper:2022-s41598-022-12348-5-attosecond-stable-dispersion-free-delayline-for-easy-ultraf
- paper:2025-s41467-025-62162-6-attosecond-spectroscopy-of-molecular-charge-transfer-uncover
- paper:2026-2607.18421-coherent-magnons-driven-by-photomodulated-anisotropy-in-alte
- paper:2026-2609.17500-visualizing-berry-curvature-in-a-floquet-chern-insulator
- paper:2026-PhysRevLett.136.256702-ultrafast-magneto-optical-fingerprints-of-altermagnetism-in
- paper:2026-2608.24633-ultrafast-tuning-of-the-focusing-efficiency-of-a-nonlinear-a

## 证据日志

- 2026-09-12｜r8｜仅简报｜[paper:2026-2603.22921-chemical-and-optical-control-of-chiral-domain-dynamics-in-1t] 飞秒泵浦-探测瞬态光谱/显微：用于追踪光激发后手性畴布居随延迟时间的演化，直接给出各向异性畴重分布的超快时间尺度。
- 2026-09-13｜r15｜仅简报｜[paper:2024-PMC10881040-compact-realization-of-all-attosecond-pump-probe-spectroscop] 阿秒泵浦-探测光谱学：以双色 XUV 间的可变延迟扫描电子/离子产额，直接读取阿秒尺度超快动力学
- 2026-09-13｜r15｜仅简报｜[paper:2022-s41598-022-12348-5-attosecond-stable-dispersion-free-delay-line-for-easy-ultraf] 宽范围延迟扫描泵浦-探测计量：演示该延迟线可直接用于超快泵浦-探测计时测量，省去逐点重对准。
- 2026-09-13｜r15｜仅简报｜[paper:2025-s41467-025-62162-6-attosecond-spectroscopy-of-molecular-charge-transfer-uncover] 阿秒泵浦-探测延迟扫描与啁啾管理：亚飞秒延迟轴标定与XUV色散控制是获得fs级时延定量不确定度的关键技术环节。
- 2026-09-18｜r20｜回原文｜[paper:2026-2607.18421-coherent-magnons-driven-by-photomodulated-anisotropy-in-alte] 时间分辨泵浦-探测成像（序参量成像）：在时空上同时分辨奈尔矢量取向与相干磁振子振荡，实现交磁序非平衡动力学的直接可视化。
- 2026-09-19｜r21｜仅简报｜[paper:2026-2609.17500-visualizing-berry-curvature-in-a-floquet-chern-insulator] 泵浦-探测超快测量架构：Berry曲率在驱动开启的飞秒-皮秒窗口内被读取，说明非平衡拓扑性质可在 transient 时标上直接测量。
- 2026-09-19｜r22｜仅简报｜[paper:2026-PhysRevLett.136.256702-ultrafast-magneto-optical-fingerprints-of-altermagnetism-in] 时间分辨泵浦-探测磁光Kerr谱（TR-MOKE）：在亚皮秒-纳秒尺度追踪MnTe交替磁Néel序的瞬态退磁与恢复动力学
- 2026-09-19｜r27｜仅简报｜[paper:2026-2608.24633-ultrafast-tuning-of-the-focusing-efficiency-of-a-nonlinear-a] 泵浦-探测超快调制测量：用于提取~ps量级聚焦效率调制的响应时间与调制深度（~30%）。
- 2026-09-20｜r28｜仅简报｜[paper:2024-2504.05020-time-resolved-magneto-optical-kerr-effect-in-the-altermagnet] 时间分辨磁光Kerr效应（TR-MOKE）泵浦-探测：证明在净磁矩为零的反铁磁/交变磁体中仍可时域读出自旋序参量动力学，是实现零磁矩体系超快磁读出的直接技术证据。
- 2026-09-20｜r29｜仅简报｜[paper:2025-2509.11722-ultrafast-cooperative-electronic-structural-and-magnetic-swi] 飞秒泵浦-探测时间分辨反射率：跟踪激发后电子布居与晶格（相干声子）动力学的超快演化，标定电子不稳定性的时间窗口。
- 2026-09-20｜r30｜仅简报｜[paper:2024-s41567-024-02640-8-ultrafast-high-harmonic-spectroscopy-of-solids] 泵浦-探测瞬态高次谐波（transient HHG）：演示谐波对 Mott 转变、声子、自旋/磁序动力学的亚周期响应，可跟踪瞬态电子结构与有序相演化。
- 2026-09-26｜r35｜回原文｜[paper:2025-2508.16422-coherent-phonon-control-beyond-amplitude-saturation-in-a-sli] 时间分辨SHG（泵浦-探测二次谐波）：同时实时读取铁电极化（反演对称性破缺）与相干滑移声子振荡，是序参量级的时间分辨探测手段。
- 2026-09-26｜r41｜回原文｜[paper:2026-2605.30584-symmetry-resolved-second-harmonic-generation-in-quantum-and] 时间分辨泵浦-探测SHG（路线图）：将 RA-SHG 推广到非平衡态，追踪超快时间尺度上的对称性与序参量演化。
- 2026-09-27｜r42｜回原文｜[paper:2022-2206.08333-self-probed-ptychography-from-semiconductor-high-harmonic-ge] 泵浦-探测时间分辨谐波谱：在延迟维度扩展扫描，把单次相位重构推广为瞬态相位随时间演化的轨迹测量。

<!-- /methods-settle:v1 -->

<!-- linsai-wikilinks -->
## 关联概念

- [[2022-s41598-022-12348-5-attosecond-stable-dispersion-free-delay-line-for-easy-ultraf]]
- [[2024-PMC10881040-compact-realization-of-all-attosecond-pump-probe-spectroscop]]
- [[2024-s41567-024-02640-8-ultrafast-high-harmonic-spectroscopy-of-solids]]
- [[2025-s41467-025-62162-6-attosecond-spectroscopy-of-molecular-charge-transfer-uncover]]
- [[2026-2607_18421-coherent-magnons-driven-by-photomodulated-anisotropy-in-alte]]
- [[2509.11722]]
- [[2607.18421]]
- [[2609.17500]]
- [[Berry曲率]]
- [[交变磁体]]
<!-- /linsai-wikilinks -->

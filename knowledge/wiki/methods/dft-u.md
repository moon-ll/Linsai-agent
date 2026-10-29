---
title: "DFT+U 第一性原理能带计算（含自旋轨道耦合）"
type: "methods"
created: "2026-10-16T16:46:33Z"
updated: "2026-10-26T10:59:45Z"
tags: ["方法学", "#type/method"]
related: ["2512.23904", "竞争性反铁磁相：多铁性纤锌矿过渡金属硫族化合物", "自旋劈裂"]
source_raw: ""
growth_stage: "seedling"
confidence: 0.5
updated_at: "2026-10-16T16:46:33Z"
settled_count: 1
---

<!-- methods-settle:v1 -->

## 原理

在DFT框架上对局域d电子引入Hubbard U校正（必要时纳入自旋轨道耦合）进行总能与能带计算，可直接判定磁性基态并给出自旋劈裂能带的第一性原理证据，如有机候选化合物中的补偿亚铁磁基态与巨型自旋劈裂，以及MnX家族中竞争反铁磁相（A型AFM→交替磁）的相边界。

## 适用边界

结果对Hubbard U取值较敏感且依赖磁构型采样的完备性（相边界的确定依赖竞争相总能比较），自旋轨道耦合仅在涉及自旋劈裂判据时开启；成本高于标准GGA计算但低于杂化泛函。

## 代表作

- paper:2024-2404.12345-compensated-ferrimagnets-with-colossal-spin-splitting-in-org
- paper:2025-2512.23904-competing-antiferromagnetic-phases-in-multiferroic-wurtzite

## 证据日志

- 2026-10-16｜r74｜仅简报｜[paper:2024-2404.12345-compensated-ferrimagnets-with-colossal-spin-splitting-in-org] DFT+U 第一性原理能带计算（含自旋轨道耦合）：在候选有机化合物中直接给出补偿亚铁磁基态与巨型自旋劈裂能带的第一性原理证据。
- 2026-10-16｜r74｜仅简报｜[paper:2025-2512.23904-competing-antiferromagnetic-phases-in-multiferroic-wurtzite] DFT+U 第一性原理计算：比较 MnX 家族中竞争反铁磁相的总能与电子结构，定位 Cr 掺杂驱动的 A 型 AFM→交替磁相边界。

<!-- /methods-settle:v1 -->

<!-- linsai-wikilinks -->
## 关联概念

- [[2512.23904]]
- [[竞争性反铁磁相：多铁性纤锌矿过渡金属硫族化合物]]
- [[自旋劈裂]]
<!-- /linsai-wikilinks -->

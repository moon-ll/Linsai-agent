---
name: method-manual
description: "Methodology manual maintenance discipline: single source of truth, no-append compression, judgment criteria tables, deduplication. Use when updating 03_method/method-manual.md or 04_proposal/methodology-manual.md."
version: 1.0.0
author: LinSai-CoPilot
license: MIT
platforms: [macos, linux]
metadata:
  hermes:
    tags: [methodology, manual, maintenance, 方法学手册, 手册纪律]
---

# 方法学手册维护纪律（method-manual）

方法学手册是课题方法细节的单一真相源（03_method/method-manual.md），由轮末专职步骤统一维护，writer 不得直接写手册。

## 一、更新纪律

1. **修订优先于追加**：更新已有小节时改写合并，禁止在原内容后追加"补充说明"——追加是手册膨胀分裂的根源。
2. **压缩任务**：手册超过 60KB 时先压缩再更新——只读目录与相关小节，合并重复表述，删除过时参数；正常轮指令一律"只读目录与相关小节"。
3. **去重**：同一方法/参数只在一处完整表述，其他位置用小节引用。
4. **无过程记录**：手册只写方法学内容（模型/参数/判据/边界），严禁写入轮次过程、评审意见、修复声明。
5. **膨胀检测**：单次更新后体积增长超过 10% 属异常，需要复核是否违反修订优先原则。
6. **外部方法吸收**（v7.0.5）：每轮更新时检索 knowledge/wiki/methods/ 方法页（文件名即方法名索引），与本课题方案相关的方法/参数按参数溯源纪律并入手册——方案缺装置/序列/参数等可实施细节时，优先从已验证方法页取材（标注来源），不凭空编造；手册是方案细节与文献方法素材的汇合点。

## 二、判据口径表（关键结构）

跨章节共享的判据定义（如加性/乘性分档、三档阈值、量纲身份）必须在手册头部维护"判据口径表"作为单一真相源：每行一个判据，含定义、适用条件、数值、来源。申请书各章节与手册按同一映射执行，发现不一致以口径表为准并报告。

## 三、参数溯源

手册中的每个关键参数注明来源：文献引用（作者+年份）、DFT 计算、或预研标定计划。无来源的参数标记"待标定"，不得伪装成有据。

---
name: literature-reading
description: "Structured literature reading method: five-dimension notes (research question / background / methods / main results / future directions), KB distillation five-elements, and weekend-input deep-digest fields. Use when reading papers for a proposal, distilling raw notes into wiki, or digesting new sources."
version: 1.0.0
author: LinSai-CoPilot
license: MIT
platforms: [macos, linux]
metadata:
  hermes:
    tags: [literature, reading, notes, distill, 文献阅读, 结构化笔记]
---

# 结构化文献阅读法（literature-reading）

课题文献深读、知识库蒸馏、周末输入消化三条链路统一的结构化阅读方法。核心原则：每篇文献的笔记必须能脱离原文独立回答"这篇文献对课题有什么用"。

## 一、五维笔记（课题文献深读标准）

每篇论文按五个维度整理笔记，每维度 2-3 句实质内容（不是标题复述）：

1. **研究问题（Research Question）**：论文的核心研究问题、目标或中心论点
2. **研究背景（Background）**：学术背景、前人工作、领域现状及研究动机
3. **研究方法（Methods）**：数据来源、实验方法、理论框架或技术路线
4. **主要发现与核心结论（Main Results）**：关键结果、定量发现、核心结论——数字必须保留原值
5. **潜在研究方向（Future Directions）**：研究局限性、注意事项及未解决的开放问题

每篇以"## arXiv ID"行开头独立成节；多篇合并单会话时顺序与清单一致；单篇有效笔记门槛 120 字符，低于视为截断/缺失，降级单篇直读。

## 二、五要素蒸馏（raw→wiki 知识库蒸馏）

整篇文献入库蒸馏（kb_distill，全文级）时每篇笔记必须完整覆盖五要素、每要素一节各有实质内容（v7.0.4 与 kb_distill 实际契约对齐）：

1. **研究问题**（Research Question）：论文要回答的核心问题、目标或中心论点
2. **研究背景**（Background）：学术脉络、前人工作、研究动机
3. **研究方法**（Data & Method）：数据来源、实验/理论/计算方法、材料体系、关键技术
4. **主要发现与核心结论**（Main Results & Findings）：关键结果与定量发现——全文中出现的数值必须原样保留（含单位），不得凭记忆改写或省略
5. **潜在研究方向**（Limitations & Open Questions）：局限性、注意事项、未解决的问题

摘要级来源（无全文）只做摘要级蒸馏，不虚构全文级要素。

## 三、深读五字段（周末输入新料消化）

单篇新料结构化深读：core（一句话核心发现）、mechanism（物理机制）、method_leads（可借鉴方法线索）、proposal_links（与现有课题的关联点）、keywords（检索关键词）。tier>2 的次级来源不做深读，只留索引。

## 四、通用纪律

1. 数值忠实：转述实验数字与文献原数量级一致，禁止升格（"至少 5-15 倍"不得写成"两个量级"）
2. 挂靠准确：转述特定文献的具体结论时，引用编号与作者名必须匹配，严禁 A 论文的结论挂到 B 条目
3. 无法核实的元数据保持原样并标注，绝不填充
4. 笔记服务于课题：每个维度写完后自问"这对我的课题意味着什么"，无关联的维度可从简

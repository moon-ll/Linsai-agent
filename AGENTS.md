# LinSai-CoPilot — 林赛研究工作台

> 本文件供 AI 编码代理阅读。假设读者对本项目一无所知。
> 项目语言：中文（所有文档、注释、脚本输出均为中文）
> 最后更新：2026-12-17（v9.0.27 链路不阻塞（用户要求「不要有阻塞，自动化输入产出」）：墙内预算让 worker 在 3600s 墙前自己收尾、步级在途标记让续跑重做被打断的那一步、暂时性失败不消耗补齐次数也不挂 needs_human、输入端按日匀速且配额用尽仍提案留队、队列空时补位；v9.0.24 任务分散（用户指示「任务分散、充分利用凌晨空闲」）——每日深研 worker 三跑 02:30/09:30/15:30：每次运行各取 daily_quota 项，「每天 N 课题」= 运行次数 × daily_quota、**无按日累计闸门**，本次能力 2→3 课题/天（积压期约 3–4 天消化完，之后受 discovery_weekly_quota=5/周 约束自然回落；`hermes --profile linsai cron pause lc-topic-daily-night` 即回滚）；KB 治理挪进凌晨：lc-kb-sync 12:40→00:40、lc-kb-distill 12:50→01:10（distill-pm 18:50 保留）；v9.0.23 运维修复——linsai profile 的 hermes `state.db`（865MB）SQLite 页损坏致 gateway 全部 agent 会话报错（12-08 15:23 起，20:00 简报烧满 90 轮废响应），停库 `.recover` 重建换回（仅损 2 行废消息，行数逐表核对），服务窗口 4 分钟，损坏库留底 `~/.hermes/backups/state-db-repair-20261209/`，其余 6 个 profile quick_check 全 ok；v9.0.22 输入端配套——discover 顺延候选留队 `discovery-deferred.json`（配额满后合格候选先来后到优先放行，不再丢弃）、discover 错峰 09:05→07:05（避开 09:30 深研 worker 限流窗口）、compose 组合链查因（0 open 簇 = 114 linked + 6 closed，字面成簇结构性死亡系 11-26 已知状态非回归，处置=接受，复活需裁决）；v9.0.21 解新课题输入冻结——kickoff 枚举按字母序致 attosecond 限流连败独占唯一深研槽 7 天、chiral-hhg 被饿 6 天、5 个新候选 8 天无人开题；`queue_head` 三阶段改「最久未触碰优先」（worker 开始处理时写 `last_worker_at`，失败也算触碰即当天回队尾）；限流型失败当日回队尾续跑下一个课题（≤2 个，配额分钟级恢复实测 09:31 失败 09:47 成功）；新增 cron `lc-topic-daily-pm` 15:30 第二跑（与 v8.0.189「午后留空」裁决的冲突已明示，pause 即回滚）；v9.0.20 裁决口径执行六包放行；v9.0.17 修交付侧修复的崩溃——附言里的序号忘了解包，崩溃发生在归档旧稿之后，两份交付被移进 `_attempts/` 找不回（教训：交付侧修复要先建附言再归档）；v9.0.16 存量处置实况与新交付回填的账——存量 23 包达标 21 → 回填 4 包后降到 17，首稿过审率 0/4；v9.0.8–v9.0.15 两份新交付的写作口径收紧（禁内部编号 / 禁二级切块 / 一个定义只写一次 / 构造自检 / 引用要核得上）与带意见重研的四条工程纪律（上一稿在哪 / 附各节预算 / 不许照抄 / 连修不闭合就交人）；v9.0.7 治理闭环：ready 返工单列配额进队列、监控补仲裁新鲜度/新交付/队列三项、连续未判挂 needs_human、per-topic 写入锁；v9.0.2 工具层收尾：启动包总览统一「交付」列、`--check-all` 改为纯机械只读；v9.0.1 验收合并：机械十二项 = 初筛、唯一出口 agent = 评判，两道判官并成一道；v9.0.0 新交付——面向学生与用户的最终交付 = `research-report.md`（申请书体主报告）+ `research-report-supplement.md`（完备方法学补充材料），机器入口降为流程件；v8.0.208 出口仲裁门（判官只管仲裁、退回入优化队列）+ 方案 = 主报告 ≤8000 字 + 补充材料（G3）+ 撰写/完善/仲裁规范同源，总报告 `docs/PACKAGE-STANDARD.md`；v8.0.165 输入链改为每日运行）
> 提示：完整目录结构见 `docs/PROJECT-STRUCTURE.md`，v8 设计纲领见 `docs/WORKBENCH-ARCHITECTURE.md`，架构细节见 `docs/ARCHITECTURE.md`。
> **课题启动包的总报告**（目标需求 → 出口流程 → 撰写规范 → 完善规范 → 仲裁标准 → 度量运维 → 存量处置）：
> `docs/PACKAGE-STANDARD.md`。

---

## 项目概述

**LinSai-CoPilot**（林赛研究工作台）是一个**研究工作台系统**——自动化负责文献阅读与深度研究，产出**课题启动包**；人负责选题、启动与正式研究的推进。

**v8 核心定位（用户裁决 2026-11-16）**：
- 自动化产出目标 = **课题启动包（proposal）**：文献阅读发掘有价值的科学问题 →
  单遍深度研究探索方案 → 整合参考文献与**课题报告**。
- 课题报告要求：**背景调研充分、问题定位清晰、方案分解明确**——为课题正式研究
  提供可以具体推进的方法和路线。
- **课题报告区分于项目书**：聚焦一个具体问题，不做完整申请书；不同课题报告可形成关联。
- **协作引擎简化为工作台**：林赛是工作台协作助手（响应式 1v1 会话），不是全流程
  自动的虚拟合作者；主动自动化仅剩文献链 + 每日深研 worker。

**项目目标的再明确（用户裁决 2026-11-27）**：
- 项目的目的就是**产出课题启动包**。启动包产出之后的事（启动、推进、归档后的安排）由用户自行
  安排，**不是代理的职责**——不要替用户操心启动与推进，也不要拿这些决定去问用户。
- 用户关心的是**产出高质量、有效（验收达标）启动包的效率**。排工作优先级只看一条：能不能让
  达标的启动包更多、更快、质量更高。
- 产出物要归纳整理好：`research_topics/_audit/启动包总览.md`（`--overview`，自动刷新）一页看清
  哪些达标可用、哪些不达标及缺什么、在途多少；不达标的包用 `--repair <id>` 修达标，
  `--repair all` 一条命令修完所有已产出且不达标的包（可重复执行；连续失败 2 个即停）。
- **持续产出优化（用户 2026-11-28）**：按上述目标持续推进，不必逐项请示。有成本含义的调整（配额、
  批量重研）要如实写进 CHANGELOG 与配置说明，并保持一键可改回。修复中途被打断留下的空位
  （原稿已归档、新稿没写出）由下一次修复自动移回（`gap_repair.heal_orphan_archive`）。

**为什么放弃 v7 全流程自动化**（用户裁决三条根因）：完整项目书内容庞杂难以自动化
优化好；多轮评审优化 token 消耗过大；上下文限制下自动化不擅长多方信息与跨时间
尺度的整合——这正是应由人主导的部分。

### 项目三大产出

| 资产 | 位置 | 定位 |
|------|------|------|
| **课题库** | `research_topics/` | **核心产出**。问题候选 → 深研 → 课题启动包（课题报告+参考文献+方法素材）→ 人工启动 → 归档 |
| **技能库** | `.hermes/skills/`（管线）+ `skills/`（会话） | 可复用能力资产，可服务于其它类似项目 |
| **知识库** | `knowledge/` | 经过验证的知识积累；文献链的沉淀，反哺深研链 |

三库关系：知识库支撑文献发现与深研究材 → 课题启动包生产 → 正式研究产出回流知识库。

### 与相关项目的关系

| 项目 | 角色 | 关系 |
|------|------|------|
| **virtu-LinSai** | 人格资产生产端 | 上游。本项目**引用但不修改**其资产（SOUL.md / 林赛-perspective）。 |
| **hermes** | 本地 agent 执行引擎 | 搭档。工作台通过 hermes CLI 调用 researcher/analyst/writer 等 profile 执行深研。 |
| **persona-discussion (Agora)** | 历史人物群聊应用 | 参考架构，交互模型不同。 |

---

## 核心设计决策

### D1：课题库申请人无关化（2026-10-30 用户确认，v8 延续）

课题库产出是**申请人无关的研究方案**——聚焦课题本身的科学内容，排除研究基础、
工作条件、团队构成、经费预算等章节，任何组件不得将其缺失列为缺陷。

### D2：自动化产出定位为课题启动包（2026-11-16 用户裁决，v8.0.0 核心）

- 全自动化**不再**生成完整项目书、**不做**多轮优化评审（v7 的章节评审/一致性修订/
  评审团/对抗奖惩机制停用，代码归档 `scripts/archive/v7-optimization/`）。
- 自动化边界到 `ready` 为止：**人不批准不启动**（ready → active 仅用户可触发）。
- 课题报告区分于项目书：聚焦一个具体问题；跨课题/跨时间的整合由人主导。
- 若未来转向真实 NSFC 申报，须由用户显式发起并升级本条决策。

### D3：复制不删除（迁移与清理纪律）

v7 存量课题全部**复制式迁移**入 `research_topics/`，旧域 `research_proposals/`
原位保留为只读 legacy（审计与回滚线索）；废弃代码**归档不删除**
（`scripts/archive/`、`scripts/tests/archive/`）。

---

## v8 工作流程（详见 docs/WORKBENCH-ARCHITECTURE.md）

```
【A 文献链】（保留 v7 全部设施）简报 4次/天 → Gate 评分 → 深读 → 蒸馏 → 聚类
  → topic_match → 每日输入链 compose（每天 08:50）
  → **每日问题发现（每天 07:05：LLM 提议 + 零 LLM 硬规则把关，候选的实际来源；v9.0.22 由 09:05 错峰，避开 09:30 深研 worker 的限流窗口）**
  → questions/ 问题收件箱（A2 新颖性预筛 + agent 语义判重，v8.0.193）

【B 深研链】（v8 核心）每日对队首问题候选单遍深研（配额默认 1 课题/天）：
  B1 背景调研（researcher profile）→ 01_background/literature-map.md
  B2 问题定位（analyst profile）→ 02_problem/problem.md
  B3 方案分解（writer profile）→ 03_scheme/scheme.md + references.bib
  B4 启动包集成（零 LLM 机械组装 + KB 方法素材包挂载）→ topic-report.md + 00_README.md + agent-brief.md
  B4/B5 最终交付（v9.0.0，writer）：research-report.md（申请书体主报告）+ research-report-supplement.md（完备方法学补充材料）

【C 验收自检】（零 LLM）A1-A7 + G1-G4 + H1-H2 十三项判据 = 初筛
  机械不过 → 自动修复（v8.0.167：内容缺口只重研失败的那一步 / 引用链接缺口走零 LLM 链）→ 重新组装 → 复检
  同一缺口补 2 次仍不过 → needs_human 挂起等人裁决
  机械全过 → 【出口评判】（唯一一道 agent，v9.0.1）六维复审：问题清晰 / 意义明确 / 对象具体 / 方案可操作 / 方法可复现 / 规范简洁
      有新交付时联审：证据加两份交付全文，新交付关注点由 writing_standard.unified_review_addendum() 映射进老六维
      pass → 晋级 ready/（放行）
      weak / fail → 随意见退回 → 进入优化队列 → 带意见重研方案 → 重组装 → 复检 → 再送审
                    （每日 worker 每个包每次 1 轮；累计 3 轮仍退回 → needs_human；
                      针对两份新交付的意见走 `--delivery-repair <id>`，归档旧稿、失败移回）
      未判（接口不可用）→ 暂不晋级，下次运行重试

【人工节点 1】用户审阅启动包 → 一键启动 → active/（自动建「课题推进」任务，1v1 会话推进）
【人工节点 2】研究完成/搁置 → archive/（自动回流知识库：raw 层 + 项目索引 + 知识库页面）
```

### 课题启动包验收标准（零 LLM 可查证）

| 编号 | 标准 | 判据 |
|------|------|------|
| A1 | 背景调研充分 | 文献 ≥15 篇（近 24 个月 ≥5；v9.0.34 由 8 / 3 提高）：**正文实引的参考文献**与**每篇论文一个的笔记文件**取大；KB wikilink ≥3；报告「背景调研摘要」非占位 |
| A2 | 问题定位清晰 | problem.md 的一句话陈述是**可判定的问题**（疑问/判定形式，领域综述不算）+「新颖性对照」节有 **≥2 条实质条目**；**「为什么是这个问题」意义节 ≥300 字**（意义明确，v8.0.191）；**研究对象锁定**——陈述节带判定路径（判定性说明/三值答案）或显式「研究对象与范围」节（v8.0.191）；相似度 <0.50（2-gram Jaccard） |
| A3 | 方案分解明确 | ≥3 个步骤节、每步含判据、每步含**方法/输入/输出**要素、判据**量化**（数值+比较/显著性标记，或引用含量化行的判据口径表）、含首月路线、方法素材包已挂（v8.0.191 加严）；**报告本身含首月路线** |
| A4 | 参考文献真实 | bib 非空、每条带 source 溯源行、**正文引用全部可解析（无悬空）+ bib 被正文实际引用覆盖率 ≥60%** |
| A5 | 方法完整可复现 | **每个步骤的「方法」须带文献锚点**——[ref:bib 键] 或 [[实存知识库方法页]]（v8.0.191 新增）；方法出处 = 经 refcheck 核实的文献原文 + KB 方法卡（参数表 = 蒸馏的完整描述），锚点悬空不算 |
| A6 | 预期结果 | 报告含「预期结果」节 ≥300 字且**量化**（预期信号/数值范围，成功与失败分别什么样）（v8.0.197 新增；B3 写 → B4 节选进报告） |
| A7 | 启动阅读路线 | 报告含「启动阅读路线」节：**背景入门 / 方法与实现 / 结果分析与对照**三组、合计实引 ≥3（理论课题以数值模拟方法为主，实验仅作为后续计划并注明）（v8.0.197 新增） |
| G1 | 篇幅约束 | 报告 ≤8000 字（课题报告 ≠ 项目书） |
| G2 | 关联明确 | related 字段显式声明 + **正文**内联 wikilink ≥5（不含「G2 补齐」凑数附录段）+ **无切坏的链接**（形如 `[[X]]YY]]`） |
| G3 | 方案主报告篇幅 | `03_scheme/scheme.md` 不含空白 ≤8000 字（v8.0.208 新增）。**方案 = 主报告 + 补充材料**（用户裁决 2026-12-03）：主报告写做法与判据；放不下的细节（推导 / 参数全表 / 文献详解）进 `03_scheme/scheme-supplement.md`，主报告一句指向；冗余内容删除。上限是兜底，不是写作目标 |
| G4 | 阈值不重抄（v9.0.19 新增） | 同一判据阈值在**受限节**里被反复抄写 = 不过：方案主报告的里程碑 / 首月路线 / 启动阅读路线 / 前置要求 / 遗留项，新交付主报告的立项依据 / 研究内容与目标 / 特色与创新——这些节只引 K 编号。口径是量出来的：门槛放到「出现 ≥1 次」会误伤 15/25 个包（前置要求的 ≥16GB、阅读路线每组 ≥2 条文献都合法），所以**阻塞线定在 ≥3 次**（全库只拦 ssh-weyl，已不达标，不影响已达标的包），≥2 次的只给提示并附精确位置 |
| H1 | 说明文档与前置要求 | `00_README.md` 存在，含**阅读顺序 + 前置要求 + 包内文件地图**（v8.0.197 新增；**B4 组装零 LLM 生成**，重组装即得） |
| H2 | 辅助 agent 指令 | `agent-brief.md` 存在：逐步执行指令（目标/输入/完成标准/依据锚点/完成后输出，覆盖 ≥3 步）（v8.0.197 新增；**B4 组装零 LLM 生成**） |

同缺口补 2 次仍不过 → `needs_human` 挂起等人裁决。**只有自动流程（每日 worker）的复检才计这次数**；
工作台「验收自检」按钮与命令行 `--check` 是人工复检，不过时不计数、不改挂起标记（`count_failures=False`）。
2026-11-27 实况：深研进行中按钮被点约十次，几秒钟就把一个做了一半的包挂成 `needs_human`。

**验收认得真实产物的写法（v8.0.167）**：首个自动深研包的产物内容充实（文献地图 47 KB + 18 篇笔记、
方案 42 KB、新颖性对照 16 条），却第一次挂了 3 项——不是 agent 没写，是验收认不出它自然的写法。
判据标准不变，认得的写法补齐（`citations.py` / `acceptance.py`，零 LLM，只用可核对的标识）：
- **引用**：`[ref:键]`；`[ref:N]` / `[N]` 须能对到 bib 条目——依据可为 bib 键名后缀 / note 字段 /
  编号表文件 / 回录表，也可为**正文自己的**编号文献定义行（arXiv → DOI → 卷+页+年份 → 第一作者+年份）、
  显式「引用索引」表（`| [R1] | 文献 | bib 键 |`）、行内「R1（bib 键）」；标签（R1）只在显式声明过时才算
  引用标记，`S1` 这类步骤编号不算。**正文直接写出条目键**、或**条目 source 指向的知识库页被 `[[链接]]`
  引用**，同样算实引（writer 把知识库方法页登记成条目、正文用链接引用）。
- **溯源行**：`source: …` 与标准 bib 字段 `source = {…}` 均可。
- **新颖性对照**：节内容取到同级或更高级标题为止（子标题分组的节不再被截空）；条目可以是编号项、
  列表项、「差异 N」引导的段落或带编号的对照子标题。v8.0.164 堵的占位漏洞（迁移说明、空子标题）仍不过。
- **方案步骤标题**：`## S1 …`、`## 一、S1 …`（带中文序号）都算步骤节——此前只认前者，首版 Floquet 方案
  五步齐全却被判 0 步，白做一次方案重研（v8.0.171）。步骤**内**的小节标题（`### S1.4 判据`）与文末的
  「S1 引用的方法页」索引小节归入所属步骤，不单算——否则五步方案被切成 35 个「步骤」、六步方案因索引
  小节被判缺判据（v8.0.179，完善头两个旧课题时各白重研了一遍）。
- **A1 的「文献」只数论文条目**（知识库的**方法 / 概念页**条目是素材；溯源指向知识库**论文页**的条目仍是论文，
  要计入——v8.0.167 初版误把它们排除，v8.0.176 更正）；未能对应到文献库的数字角标如实报告但不阻塞
  （v8 原生包里多为转引原文自带的来源编号）。
放宽后对 19 个就绪包只读复验：全过 3 个（ati-holography、eute4、solid-nsdr），其余 16 个判定不变——
全部卡在 A2（陈述不是问句 / 没有实质新颖性对照），是内容缺口，不是格式问题。

**验收门做实（v8.0.164）**：此前 A1 把过程文档（gap-report / README / 校准说明）算成文献，
A2 只做关键词匹配——迁移说明里「新颖性对照…待深研补齐」一句话本身含关键词即通过，
A3 不查报告本身。2026-11-26 实测 18 个「就绪」包：15 个报告背景节是占位、16 个没有任何
新颖性对照、13 个陈述不是问句、11 个报告不含首月路线。做实后**只有 2 个真正通过**
（ati-holography、solid-nsdr），其余 16 个带缺口挂 `needs_human`，处置见
`research_topics/_audit/ready-review-brief-2026-11-26.md`。
**「ready」目录位置 ≠ 通过验收**，启动前以 `--check <id>` 的实况为准。

**出口仲裁（v8.0.208，用户裁决 2026-12-03「agent 仲裁作为出口前的审核，不达标则随意见退回，由自动优化继续修改」）**：
机械十三项全过的 kickoff 包，晋级前由 LLM 判官做**六维**复审（`writing_standard.judge_rubric()`，与撰写规范同源）：
问题清晰 / 意义明确 / 对象具体 / 方案可操作 / 方法可复现 / **规范简洁**（审的是冗余内容与写作规范，不是字数）。
pass = 六维均 ≥4 → 放行；weak / fail 都是**退回**——**判官只管仲裁**：意见落状态 `arbitral_gaps`、包进入
**优化队列**（`optimize_queued_at`），由优化环节（`exit_review.fix_until_pass`）带意见重研方案 → 重组装 → 复检 →
再送审。每日 worker 每个包每次至多 1 轮（没过的留在队列，下次排最前）；`--repair` 一次把该包的队列清空；
累计 `arbitral_repair_limit`（缺省 3）轮仍退回 → 出队、`needs_human`。稿子没改过（内容哈希没变）不重复调判官。
**v9.0.1 验收合并（用户裁决 2026-12-04「机械审核初筛、agent 审核评判」）**：机械十二项 = 初筛（零 LLM），评判只有一道 agent（`arbiter`）——原先并列的 `delivery_review` 第二道判官撤销，降为薄兼容壳。包内有两份新交付（`research-report.md` + `research-report-supplement.md`）时走**联审**：证据追加两份交付全文，新交付关注点（理论写实 / 申请书体 / 引用诚实）由 `writing_standard.unified_review_addendum()` 映射进老六维，仍是同一套六维、同一份报告、同一个 digest；存量包没有这两份文件，哈希与旧记录逐字节一致（零迁移）。
接口不可用（未判）的包暂不晋级，下次运行重试。开关 `workbench.json` 的 `arbitral_gate`（缺省开）；回归保险丝 `LINSAI_NO_LLM` / `LINSAI_NO_HERMES`
置位时跳过仲裁门。判官看到的：方案在篇幅上限内给**全文**，超限的存量稿走节选（按步骤截，≤8000 字）；
问题定位 ≤3000 字给全文；**补充材料只给目录**（小节标题与字数——核得出「详见补充材料 §X」指向得到不到，
不必读全文；提示里交代细节指向补充材料不算缺失）。内容哈希含补充材料：只改补充材料的修补也要重新送审。此前（v8.0.195–207）仲裁是人工 `--arbitrate`、建议性、不在出口上——
23 个就绪包里 9 个 weak、2 个 fail，没有任何环节去修。
撰写规范 / 完善规范 / 仲裁标准的单一真相源是 `scripts/topic_pipeline/writing_standard.py`，人读的总报告是
`docs/PACKAGE-STANDARD.md`（目标需求 → 出口流程 → 撰写规范 → 完善规范 → 仲裁标准 → 存量处置）。
带记忆：上一轮非 pass 的意见在下一轮是必查项，逐条裁定 resolved / open / unverifiable；仍有未解决的，裁决不得高于上一轮；
判官自报的 verdict 不得高于它自己给的分数。几条教训仍然有效：
- **我们写进证据的话，判官会照着判**。步骤没有单列「判据」字段时，证据里曾直接写「S5 判据：（缺）」，
  判官据此判缺口，而正文里判据是全的（tdse-tddft，2026-12-02）。现在取步骤内带判定 / 阈值字样的句子
  并注明来源。
- **看不见 ≠ 没有**。必查缺口另附按相关度检索的至多三段原文（≤4500 字；方案开头的修改说明与
  「遗留项」里的自述不附——writer 说自己改好了不是证据）。判官仍说「不可见」的，先对着文件核是
  节选问题还是真缺，不要直接交给重研。查判官到底看到了什么：`arbiter.build_evidence(tdir, [缺口原文])`。
- **报告的 `gaps` 才是待修清单**（v8.0.206）：它 = 仍未解决的旧缺口（沿用原文）+ 判官本轮新点的缺口；
  `resolved` 表只裁旧缺口。修复链（`gap_repair.arbitral_gaps`）以 `gaps` 为准，且**取最新一次有效记录**
  （v8.0.208 修漏洞：此前越过其后的 pass 去找上一次失败，11 个早已升到 pass 的包 `--repair --dry-run`
  仍报要为旧意见重研）。判官回写裁定时常改写缺口文字，匹配按「原文 / 序号 / 摘录 / 词组重合度」四级兜底；
  再出现整表「判官未裁定」，先打印判官原始返回。
- `--arbitrate <id> --dry-run` **照样调判官**，只是不写报告；重研进行中别调它（方案文件此刻在归档目录里）。

**课题间关联（v8.0.164）**：两个课题**共享参考文献 ≥2 篇或共享知识库页 ≥5 个**即关联
（零 LLM，`topic_pipeline/related.py`）。组装（B4）与验收时自动刷新：写 `related` 字段
（人工声明保留在前）与报告「关联课题」节。`python3 scripts/topic_pipeline.py --relate` 全库刷新。

**阶段目录护栏（v8.0.161）**：流转前先按磁盘全阶段扫描预检——目标阶段目录已存在
而别处仍有同 ID 副本时抛 `StageDirConflict`，状态与目录都不动并挂 `needs_human`
（不再静默跳过搬移）。遇到冲突须人工合并副本后复检 `--check`，不要手工挪文件绕过。
2026-11-24 ati-holography 曾因此「假就绪」（看板计 ready 而启动包滞留 kickoff/）。

**正文口径（A4/G2 统一，v8.0.159）**：只统计课题自身产物
（`01_background/` `02_problem/` `03_scheme/` 下的正文与笔记），排除
`references-source.md`（待引用目标表）、`*-source.md`（v7 迁移原稿）、
`kb-methods-pack.md`（素材包）、`topic-card.md`（课题卡）、
「知识库关联（v8.0.9 G2 补齐）」附录段（凑数段）。
详见 `scripts/topic_pipeline/citations.py` 与 `docs/WORKBENCH-ARCHITECTURE.md` §4.1。

**自动修复链（v8.0.159 起；v8.0.167 接入每日流程并补内容缺口的重研）**：每日 worker 自检不过时自动执行
（`topic_pipeline/gap_repair.py`，开关 `workbench.json` 的 `auto_repair_enabled`）；也可手动跑
`scripts/topic_quality_repair.py --apply`（零 LLM 部分）：

| 步骤 | 动作 |
|------|------|
| R1 | 引用归一：`[ref:N]` 序号占位 → bib 实键 |
| R1.5 | 课题 ID 还原（v8.0.176）：`[ref:<本库课题 ID>]` 不是文献引用 → 还原成纯课题 ID（B2 对照既有课题时的误写） |
| R2 | 附录剥离：移除 G2 凑数附录段 |
| R2.5/R2.6 | 死链清理：移除指向不存在 KB 页的自造 wikilink（正文 + 报告双口径） |
| R2.7 | 坏链接修复（v8.0.176）：删掉没有配对的孤立 `]]`（LLM 引用课题标题 / 概念时写坏括号留下的残片） |
| R3 | 内联链接：正文概念出现处注入 `[[KB 页]]`（只链实存页） |
| R3.5 | 正文引用接入（B3.5，LLM 单遍）：把库存 bib 文献接入已有论断 |
| R3.6 | legacy 域写入护栏：检出 LLM 步骤写进 `research_proposals/` 的越界写入并回滚 |
| R3.7 | **补缺失条目**（LLM，v8.0.183）：零 LLM 链跑完仍有悬空的实键引用 `[ref:键]` → researcher 只往 `references.bib` 追加这些条目（键名须与引用一致、带 source 溯源行；既有条目被动过则整份写回）；它核实不到的引用改成文字标注「（姓 等，年份；库内暂无条目）」；agent 没跑成则什么都不动
（已写进文献库的条目仍照常把关，v8.0.185） |
| R4 | 重组装：B4 重生成报告，使报告与正文一致 |
| R6 | **缺口定向重研**（LLM，v8.0.167）：A1/A2/A3/A5/A6/A7/G3 不过 → 只重研负责的那一步（B1/B2/B3），原稿归档到课题目录 `_attempts/<时间戳>/`（不删除；`references.bib` 不动），重研没产出就把原稿移回；缺口说明写成可执行的改法。**G3（方案主报告超限）**：管线先把原稿全文转入补充材料 `03_scheme/scheme-supplement.md`（`gap_repair.ensure_supplement`，已存在则不动）再归档；writer 只写主报告 `scheme.md`（≤8000 字）并清掉补充材料里的冗余（`writing_standard.rewrite_note`）。**重研 B1 时**文献库另作处理：B1 的 agent 可能整库重写——修复前先留底，修复后把「新文献库里没有、而正文仍在引用」的旧条目合并回去（2026-11-28 实测 keldysh：旧方案引用的 8 个键全部悬空） |

每日流程里的顺序：组装 → 机械十三项 → 不过则修（内容缺口 R6 定向重研；引用 / 链接 / 交付件缺口 R1–R4 零 LLM 链）
→ 重新组装 → 复检 → 机械全过再过出口仲裁 → 退回则入优化队列，本次至多带意见重研 1 轮再送审
（每日 worker 与 `--repair` 共用 `exit_review.fix_until_pass`）。
同一缺口累计不超过 `GAP_REPAIR_LIMIT`（2）次，优化轮数累计不超过 `arbitral_repair_limit`（3）次，已挂 `needs_human` 的不修。R6 是 LLM 步骤，
每次重研是一段真实的 agent 运行（2026-11-27/28 生产实测：B1 约 8–10、B2 约 3–11、B3 约 7–9 分钟；单包约 25–30 分钟），
受每日配额与上述次数上限约束。此前「缺口清单写回」之后没有任何环节真的去补：三步产物都在就被
补齐模式跳过，零 LLM 链只能手动跑。

**完善（v8.0.178，`--refine <topic_id>|all`）**：repair 修的是验收不过的包；refine 是在达标基础上，把仍是 v7 旧稿的
背景调研（B1）与方案分解（B3）对准已重写的问题定位重做，原稿归档，做完必须仍然达标。
迁移稿的判定：`scheme-source.md` 存在**且**方案从未被管线重做过——v7 原稿永久留存，不能只看文件是否存在；
或文件头有迁移声明（标题行带「迁移稿」/「本文件…为迁移稿」/「待深研改写」；顺带提到「旧稿是迁移稿」不算，v8.0.187）。
**要重做的步骤没产出时，完善报「未完成」并返回 1**（v8.0.187）：验收只看被引文献数，旧稿照样能过，不能据此算完成。
2026-11-28 实况：16 个迁移课题已全部完善（都有 v8 领域地图 + 原生方案）。耗时：单独跑约 18 分钟/个；两路并行约 20 分钟；
三路并行（另有每日 worker 在跑）30–55 分钟且 7/40 次调用因 API 错误失败——并发别超过两路。
**批量重研期间不要合盖**（v8.0.204）：2026-12-02 凌晨 00:36 合盖休眠，正在跑的 berry-mnps3 / houston 两次重研
全部白跑——每次唤醒干一小段、流式输出就被下一次休眠切断，hermes 以「流卡死」或崩溃收场（该提示此前被当成
成功，已改判失败）。`subprocess` 的超时走单调时钟、休眠期间不走，所以不会误报超时，但也救不回来。
同一晚的 floquet 是真超时：writer 为校准判据自己写了六个模拟脚本逐个跑，时限用完、方案没写——仲裁修复的
提示词已交代时间预算与数值口径。排查这类「跑了很久没产出」先看 `~/.hermes/profiles/<角色>/state.db` 的
`sessions` / `messages` 表与 `pmset -g log`，计量账本不存 agent 输出。

**人工触发的修复（v8.0.168，`--repair <topic_id>`；v8.0.208 起修到出口放行为止）**：把已产出但不达标的启动包做成达标的——
复检（不计次）→ `exit_review.fix_until_pass(force=True)`：机械缺口 → `gap_repair.auto_repair(force=True)`（不受
`needs_human` 与补齐次数限制，阶段目录冲突仍拦）；机械全过 → 送审；被退回 → 把该包的优化队列清空（至多 3 轮）
→ 提交 → 刷新总览。放行后清 `needs_human`。`--dry-run` 只打印会重研哪一步。存量 v7 迁移包多数只差
问题定位（A2），一次约 13 分钟；存量就绪包差 G3（方案去冗余重写），耗时见 CHANGELOG v8.0.208 的试压实测。

**两份新交付的写作口径与带意见重研（v9.0.0–v9.0.17）**：v9.0.0 起面向学生与用户的**最终交付**是
`research-report.md`（申请书体主报告）+ `research-report-supplement.md`（完备方法学补充材料），
`topic-report.md` / `scheme.md` / `agent-brief.md` 降为流程件。**新交付不设独立晋级门**——
存量包缺新交付不阻塞达标（`docs/PACKAGE-STANDARD.md` §2.1），所以 19 个存量包没有这两份文件是设计内状态，
不是漏做。规范原文在 `writing_standard.main_report_standard()` / `supplement_standard()`，
判官口径在 `judge_rubric()`，联审关注点映射在 `unified_review_addendum()`。要点：

- **主报告**（连续论证，不用内部编号）：五个一级标题（立项依据与研究意义 / 研究内容与目标 / 研究方案与可行性 /
  特色与创新点 / 预期研究结果）；**判据编号 K1、步骤号 S1、阈值编号一律改写成叙述**（v9.0.9，判官把编号泄漏当缺陷）；
  **不要二级切块**（一级标题之下不加 `###`，改用「第一，…第二，…」行文，v9.0.11）；
  **一个定义只写一次**（判据链 / 问句与判定分支 / 研究对象边界各定义一处，其余只引用结论，v9.0.11）；
  **引用要核得上**（正文每个 `[n]` 真的是文献表那一行讲的那件事，不许凭记忆写文献与 DOI，v9.0.10）；
  申请人无关口径（不写研究基础、工作条件、团队、经费）；字数不设硬上限但每句都要承载论证。
- **补充材料**（让接手人能照着做出来）：**不许只给名字**——每个理论对象与方法名称都要给数学定义 / 公式 /
  模型构造规则 / 物理内涵，展开到「原理—公式—数值实现—操作步骤」四层；**构造自检四条**（量纲 / 维度 /
  实数域恒等式 / 定义完整，v9.0.10）；**不重列主报告的文献**（新增条目从主报告末号 +1 续编，v9.0.9）。
- **带意见重研的四条工程纪律**（v9.0.8 / v9.0.13 / v9.0.14 / v9.0.15）：① **交代上一稿在哪**——
  writer 在原稿上改，不是整篇重写（旧稿已归档时必须给绝对路径，否则 agent 会另起炉灶）；
  ② **附各节预算表 + 硬上限 + 去处**（v9.0.4）；③ **上一轮缺口改稿后必须重新核对，不许照抄**（v9.0.13）；
  ④ **同一组意见连修不闭合 → 判无进展，停下并交人**（v9.0.14，不无限重试）。
- **交付侧修复的顺序纪律**（v9.0.17）：先建附言再归档旧稿——崩溃发生在归档之后会把两份交付丢进 `_attempts/` 找不回。
- **试点实况（2026-12-05/06，4 个包）**：首稿约 20 分钟/包（主报告 7 + 补充材料 12），
  **首稿过审率 0/4**（eute4 weak3 / bichromatic weak2 / tdse-tddft fail3 / ati fail3）；
  带意见重研一轮后 ati 收敛到只剩「主报告冗余」一类，tdse-tddft 的构造与引用缺陷已修。
  **代价明确**：回填让 3 个已达标包重新受审并降级（达标 21 → 17）；eute4、tdse-tddft 的旧 pass 仍对得上
  （方案未变），撤掉两份交付即可恢复达标，新稿留在 `_attempts/`。**因此不建议把 19 个存量包批量回填**
  （19 包约 6.3 小时模型时间、两路并行约 3.2 小时，期间集体落在「不达标」）。
深研收尾只置不清 `needs_human`（清零只发生在出口放行）。**每日 worker 的队列在途优先**（v8.0.208）：kickoff 里待续的包
（深研缺口 / 验收缺口 / 仲裁退回 / 待出口仲裁）排在新候选前面；agent 运行出错时 `--daily` 以非 0 退出并写明是哪一步。
**阶段内按「最久未触碰优先」排序（v9.0.21）**：worker 开始处理课题时写 `last_worker_at`（失败也算触碰——当天排到同阶段
队尾），取代字母序——此前 attosecond-light-field 凭字母序限流连败独占唯一深研槽 7 天，chiral-hhg 被饿 6 天。限流型失败
（API 错误特征命中）当日回队尾、当场续跑下一个未处理课题（≤2 个）；每天 02:30（v9.0.24 凌晨跑，任务分散、限流最少窗口）与 15:30（v9.0.21）另有两跑同入口的 worker（`lc-topic-daily-night` / `lc-topic-daily-pm`）。

**墙内预算与中断自愈（v9.0.27，用户要求「不要有阻塞，自动化输入产出」）**：cron 脚本墙 3600s 固定不可调，而 v9.0.0 起
单包完整链实测 56–75 分钟（altermagnetism 2026-12-16 夜跑：3376s ＝ 背景 23.4 + 问题 6.7 + 方案 8.0 + 主报告 6.3 +
补充材料 11.9），链一跑完就没时间做组装 / 自检 / 修复 / 仲裁 / 快照提交——那一跑 03:30:26 被墙杀（当日日报写的
「零墙杀」与 cron 记录不符）。现在 worker 从进程启动起记一本墙内账（`topic_pipeline/wall_budget.py` 的
`WallBudget`；`daily_wall_s` 缺省 3600、`daily_wall_safety_s` 缺省 300，置 0 关闭回到旧行为）：
- ① **放不下的步骤不再起**：干净收尾并写 `deep_dive_interrupted`（`queue_head` 据此续跑），**不组装、不自检、不送审**
  ——拿半成品去验收只会造出一批假缺口，再触发几轮注定失败的重研；
- ② **单步超时压到剩余墙时内**：被预算掐断的步骤把半截产物归档到 `_attempts/`、记「中断待续」而不是缺口；
- ③ **在途标记带当前步骤名**（`deep_dive_running.step`）：被墙杀 / 崩溃后续跑会把那一步的产物归档重做——此前
  「文件在、够不够大」就算完成，半截文件会被当成品；
- ④ **墙时还够就继续取下一个**（`daily_fill_budget` 缺省开，`daily_max_items` 缺省 4 兜底）：一次续研常在二十分钟内
  收工，剩下四十分钟空转等于白扔产能；`daily_quota` 因此是**保底**而不是上限；
- ⑤ **暂时性失败不消耗补齐次数**（`count_transient_failures` 缺省 false）：API 错误 / 超时 / 断网只记缺口、队列照常
  下一跑续研，连败不再挂 `needs_human`——12-14 moir-exciton 的 supplement 两次 API 失败即被挂起，次日还得人工代跑。
  同一口径接到**出口仲裁的「连续未判」**：接口抖动导致的未判不再累计 `unjudged_streak`（记进 `unjudged_transient`），
  包留在队列里下一跑重试；非暂时性的未判（判官没启用 / 输出不可解析 / 课题目录不存在）照旧计次挂起。
  **这收窄了 v9.0.4「连续未判挂起等人」的适用范围**（按「不要有阻塞」的要求：provider 抖一天不该把包挂给人）；
- ⑥ **hermes 调用加墙钟硬顶**（标称超时 × 2，`hermes_runner.HARD_WALL_FACTOR`）并连进程组一起收：subprocess 的超时
  走单调时钟、机器休眠期间不走，一次卡死的调用因此能占住 `topic-daily` 锁十几个小时（12-14 实测 background 挂
  813 分钟、worker 空转 15 小时、另两跑全被跳过）。
**注意**：存量 v7 迁移包的**方案分解仍是迁移稿**（从 v7 项目书方案节映射而来，多方向并列，未必对准重写后
的问题定位；验收 A3 只查结构所以判过）。总览的「方案」列标出 v8 原生 / v7 迁移稿；确定要做的课题再对准
重写方案（B3，约 8 分钟）。是否连方案一起重做是成本与质量的取舍，由用户定。
B2 完成后课题卡与状态的「一句话问题」同步为问题定位的陈述（`deep_research.sync_problem_statement`）；
B2 的提示词附上本库既有课题清单，并列出课题目录里实际存在的背景材料——附清单后 B2 实测 3–11 分钟
（均值约 7，此前 11–13），且新颖性对照更完整（8–11 条，逐条对照本库课题）。
生产首次真实走通自动修复（2026-11-28）：候选 floquet 首次自检不过 → 自动重研方案分解（7.3 分钟）→ 复检全过。

**参考文献核实（v8.0.171，`topic_pipeline/refcheck.py`，零 LLM，只查不改）**：验收 A4 查的是溯源行的**形式**；
这一步查文献**本身**——带 arXiv 号的查 arXiv API，带 DOI 的查 Crossref，核对标识符是否存在、标题是否对得上。
核实只写报告（`04_references/refcheck.json`）。达标后自动顺带核实并修正（每日流程与 `--repair`，时限 90 秒），
也可 `--refcheck <id>|all [--fix]`；总览达标表有「文献核实」列。
**自动修正（v8.0.173）**只做能被官方元数据唯一确认的两类：① 先按 bib 标题检索（arXiv `ti:"…"` / Crossref
书目检索），唯一同题文献（作者、年份吻合）且标识符不同 → 修正标识符；② 否则标识符对应的作者与年份吻合、**且 bib 标题是
官方标题的改写**（实义词 ≥60% 重叠，`refcheck.is_paraphrase`）→ 改用官方标题；③ 其余不动，报告标「须人工核对」。
先检索再比作者再看是否改写——「同作者同年的另一篇论文」既会被误当成标题改写（不重叠就不改），也
可能被当成标题被改写（先检索到同题就改标识符）。
**标识符的三类毛病（v8.0.180）**：① doi / eprint 字段里混进了中文批注（v7 批量回填：「10.1038/nphys3369（该文为…」）——
核实时取标识符本身去查，确认后改回（`clean_id`）；② 条目没有标识符、号写在备注里——确认后补进字段（`add_id`）；
③ 备注里也没有号——按标题检索到唯一同题文献（作者、年份吻合）才补。「查无此号」的也走标题检索。写入用的标题比对
比核实严（`refcheck.same_title_tokens`）。修正记录随报告沿用；上次确认补不下的 7 天内不再反复查。
**认得预印本改标题（v8.0.181）**：arXiv 记录登记的 DOI 正是条目的 DOI → 同一篇论文，记「一致」，不要删号。
删 arXiv 号只凭可靠证据（登记的是别的 DOI / 第一作者对不上）；作者「X et al.」的姓氏取 et al. 前面那个。
查询失败的记「下次再查」；判定规则带版本号，升级后旧记录里的「确认不了」按新规则重判。
**去重（v8.0.184，`topic_pipeline/dedupe.py`，零 LLM）**：被正文引用的重复条目——标识符相同且两条都有标题、标题相同——
合并到信息最全的键（正文引用改写、并入条目移除、补上它独有的标识符）。只凭同号不合并（v7 回填条目有同号异文的）；
缺标题的先等核实补标题。按编号 / 标签引用的记号（当前解析到并入的键）一并改成保留键。接在 `--refcheck … --fix`
末尾；合并后重组装并复检 A4，由过变不过则整份回滚。「同题」按去停用词的标题键比较（`refcheck.title_key`）。改之前原稿留底到 `_attempts/<时间戳>/04_references/references.bib`，改后重新核实。
只对不一致的条目查询，条目间隔 3 秒。
**缺标题的条目（v8.0.174）**：v7 迁移包的文献库是当初脚本批量回填的，条目普遍**没有 title 字段**（标题没能从
编号行解析出来，原文留在 note 里并标了待核验）。核实把它单列为「缺标题」（不算不一致）；修正时按标识符取官方
标题补上，凭据三选一：条目 note 的原文里写着这个标识符 / 原文里找得到官方标题 / 原文第一作者与年份同官方
元数据吻合——都对不上就不补，标「须人工核对」（这批条目的原文里常常没有标题，只有作者和 DOI）。官方标题写入前去掉 HTML 标签与花括号。结果按标识符缓存在 `memory/refcheck-cache.json`
（跨课题共享；查询失败 1 小时内不重试），条目间隔 3 秒、429 退避，到时间预算即停、未查的记「未核实」下次续查。
2026-11-28 对 4 个达标包 129 条文献实测：一致 105、不一致 3（1 条 arXiv 号指向另一篇论文，属不可靠引用；
2 条标识符正确、标题被改写）、无标识符 4、17 条因接口限流未查完。

**产出效率度量（v8.0.171）**：总览第五节「近 7 天产出效率」——新候选注册数、其中已达标数（首检即过 / 自动修复后
达标）、存量修复达标数、问题发现的提议 / 注册 / 拒收 / 顺延、各步骤模型时间（取自计量账本）。持续优化要有连续的度量。agent 时间按**用途标记**分列（`run_hermes(note=…)`：「深研 <步骤>」/「修复 <步骤>」/「完善 <步骤>」（v8.0.188），
随调用记入计量账本）——账本按角色记账，而同一角色会被不同流程使用，不标记就分不清新包深研与别的批处理。

`--llm` 开启 R3.5（质量优先档，耗 token）；不加该参数时全链零 LLM。

**写入边界**：`research_proposals/` 是 v7 遗留只读对照区，v8 流程不得写入。
**agent 越界写入护栏（v8.0.182）**：深研 / 修复的 agent 是带文件工具的通用 agent，提示词写明只写课题目录；
`hermes_runner.run_hermes` 在每次 agent 运行前后比对受保护路径（`scripts/` `.hermes/` `docs/` `skills/` `persona/`
`references/` `memory/config/` `research_proposals/` 项目根 `tmp/` 及 `AGENTS.md` 等根文件）的 git 状态，运行期间
新出现的改动留底到 `research_topics/_audit/overflow-writes/<时间戳>/` 后回滚。知识库不在列（KB 的 cron 与深研可能
同时写）。**开发会话在管线运行期间改生产代码：先建保留文件 `research_topics/_audit/dev-hold`（只留底不回滚），
提交后删掉。** 起因：2026-11-28 每日深研的方案 agent 顺手改了 `assemble.py` 与 `kb_methods_pack.py`，未经审查即被
当天全部管线进程加载。
R3.5 交给 hermes agent 时 prompt 必须给正文**绝对路径**——只给文件名时 agent
会自行搜到 legacy 域同名旧稿并改写它（2026-11-23 实测三例，R3.6 兜底回滚）。

---

## 技术栈

| 层级 | 技术 | 说明 |
|------|------|------|
| 运行环境 | Python 3（仅标准库） | 零第三方依赖，无 requirements.txt 等构建文件。 |
| 内容格式 | Markdown（.md） | 课题卡、课题报告、知识库笔记。 |
| 元数据 | JSON | topics 状态总线、管线状态。 |
| LLM 接口 | MiniMax-M3（主） / GLM-5.2 / Claude CLI | 经 hermes profile 管理；`llm_router.py`/`llm_gateway.py` 自动降级。 |
| Web 服务器 | Python `http.server.ThreadingHTTPServer` | REST API + SSE。 |
| 前端 | 原生 HTML/CSS/JS | 零框架，CSS 变量 + data-theme。 |
| 进程锁 | `fcntl.flock`（POSIX） | 跨进程锁 + 原子写入。 |

**关键约束**：仅标准库；敏感凭据只存 `.env` 与 `memory/llm-config.json`（已 gitignore）。

---

## 运行与构建

**无构建步骤**。Python 脚本直接运行。

### 课题工作台（v8 主入口）

```bash
python3 scripts/topic_pipeline.py --list                    # 课题看板
python3 scripts/topic_pipeline.py --discover [--dry-run]   # 每日问题发现（cron 入口；--dry-run 只看不注册）
python3 scripts/topic_pipeline.py --refine <topic_id>|all [--steps background,scheme] [--dry-run]  # 完善：旧课题对准新问题定位重做背景调研与方案分解
python3 scripts/topic_pipeline.py --overview [--dry-run]   # 启动包总览：达标 / 不达标 / 在途 / 近 7 天产出效率（零 LLM；每日自动刷新）
python3 scripts/topic_pipeline.py --arbitrate <topic_id>|all [--dry-run]  # 重新送审（六维评分；只写报告；--dry-run 照样调判官）
python3 scripts/topic_pipeline.py --refcheck <topic_id>|all [--fix] [--dry-run]  # 参考文献核实（arXiv / Crossref）；--fix 自动修正可确认的不一致
python3 scripts/topic_pipeline.py --repair <topic_id>|all [--dry-run] [--optimize-rounds N]  # 机械缺口修到全过，再把该包的优化队列清空（仲裁退回 → 带意见重研，至多 3 轮；--optimize-rounds 1 = 本次只做 1 轮）；all 可重复执行，连续失败 2 个即停
python3 scripts/topic_pipeline.py --register --title "..." --problem "..." --slug "..."
python3 scripts/topic_pipeline.py --daily                   # 每日深研 worker（cron 入口；在途优先；agent 出错时非 0 退出）
python3 scripts/topic_pipeline.py --deep-dive <topic_id>    # 手动深研（可 --steps background,problem）
python3 scripts/topic_pipeline.py --assemble <topic_id>     # 手动组装 B4
python3 scripts/topic_pipeline.py --check <topic_id>        # 验收自检：机械十三项 + 出口仲裁（kickoff 包）；未放行返回 1
python3 scripts/topic_pipeline.py --activate <topic_id>     # 人工启动（ready→active）
python3 scripts/topic_pipeline.py --reject <topic_id> --reason "..."
python3 scripts/topic_pipeline.py --migrate-v7 [--dry-run]  # v7 存量迁移（已完成，幂等）
python3 scripts/topic_pipeline.py --setup-cron              # 安装 v8 cron（幂等）
python3 scripts/workbench_monitor.py                        # 轻量健康检查
```

### 启动 Web 工作台

```bash
python3 scripts/web_server.py              # 默认端口 8080
./scripts/launch.sh                        # 一键启动
```

### 启动 CLI 会话

```bash
python3 scripts/copilot_engine.py --start "主题"   # 工作台协作助手（1v1 会话）
python3 scripts/copilot_engine.py --continue
```

### 常用维护命令（文献/知识库链，保留）

```bash
python3 scripts/backup_manager.py                         # 手动备份
python3 scripts/kb_maintenance.py --weekly                # 知识库周维护
python3 scripts/kb_distill.py --dry-run                   # raw→wiki 蒸馏预览
python3 scripts/kb_methods_backfill.py --worklist 5       # 方法卡发射清单（ZCode 消费）
python3 scripts/sync_engine.py                            # 同步 hermes 产出
```

### 语法检查

```bash
python3 -m py_compile scripts/*.py
```

---

## 测试策略

三层测试体系（零污染 / 零成本 / 自动发现）：

1. **单元/核心回归**：`python3 scripts/self_test.py --module`（自动发现 `scripts/tests/test_*.py`）。
2. **模块自检**：多数脚本支持 `--self-check`。
3. **E2E**：`python3 scripts/test_e2e_learning_full.py`（非日常回归项）。

**当前基线（v9.0.27，2026-12-20）**：
- `--module`：**4053/4053 全量通过，653.9 秒**（v9.0.27 新增 `test_flow_unblocked.py` 21 用例 + 仲裁暂时性
  未判 1 用例；v9.0.22 为 4030/560.4 秒；v9.0.21 为 4025/584.7 秒；v9.0.18 修回归保险丝与生长日志膨胀后
  套件不再挂死；逐版数字见 CHANGELOG）。
- `--scenario`：16/16；`--persona`：38/38；`--web-ci`：见 CHANGELOG；E2E 学习链 3/3（v8.0.33）。

**2026-12-06 复验（v9.0.18，两处修完后）**：
- `--module`：**4014/4014 全量通过，总耗时 539 秒**（v9.0.17 之后重跑确认）。
- **此前「跑不完 / 挂死」的两个根因（已修）**：① `knowledge/growth-log.json` 曾涨到 12MB / 48442 条，
  而 `log_growth` 是「读全量 → 追加 → 写全量」，每写一次 wiki 页都要重新序列化整份（实测 0.41s），
  回归套件因此慢一个量级——现在只保留最近 2000 条（`knowledge_base.GROWTH_LOG_MAX_ENTRIES`）；
  ② 回归进程里仍有**真实 LLM 调用**——`LINSAI_NO_LLM` 此前只拦 hermes 与仲裁 / 语义判重，
  v7 代的直连路径打穿过 3 次真实 minimax（16.1s / 4.6s / 3.7s），还把 glm 的 429 退避拖进回归；
  现在保险丝扩到**网关层兜底**（`llm_gateway.llm_fused()`，`llm_complete` / `llm_chat` 一律拒绝）。
- 修完这两处后，`--module` 从「两次复现挂死 20–30 分钟」变成 539 秒跑完。**教训：回归套件卡住先查
  两处——有没有真实外连（LLM / 网络）、有没有全量重写的大文件（生长日志一类）。**
- v8 新管线测试：`scripts/tests/test_topic_pipeline.py`（注册/新颖性硬门/深研 mock/组装/
  验收自检/迁移/周末桥接/每日调度/每日问题发现，零 hermes；LLM 一律 mock）与
  `scripts/tests/test_native_formats.py`（v8.0.167：真实产物的引用 / 验收写法、缺口自动修复、
  人工复检、深研并发护栏、回归保险丝、快照附加路径；夹具内置、自包含）与
  `scripts/tests/test_flow_unblocked.py`（v9.0.27：墙内预算 / 步级中断自愈 / 瞬时失败不挂人 /
  输入端不断流；夹具内置、隔离锁目录）。

**回归套件纪律（v8.0.167）**：
1. `self_test --module` 入口同时置位环境变量 `LINSAI_NO_HERMES` 与 `LINSAI_NO_LLM`，`hermes_runner.run_hermes` 见此一律拒绝
   启动真实 agent，仲裁与语义判重也不得调用真实 LLM——回归进程里任何用例都不可能发起真实深研。保险丝放在环境变量而不是「给测试里的
   模块对象打桩」，是因为它与模块对象的新旧无关。
2. **测试文件自包含，不得从别的测试文件导入夹具。** 套件按裸模块名、按字母序加载；`test_input_*` 等
   模块会 `del sys.modules` 重载 `topic_pipeline*`。排在前面的测试文件若提前导入了后面的测试模块，
   后者就绑定了过期对象——它打桩的是旧模块，被测代码用的是新模块，数据域隔离随之失效。
   2026-11-27 实测：隔离失效 + 真实队列里恰有候选 → 对真实候选发起了真实深研。
3. 回归进程使用独立的锁目录（`LINSAI_LOCK_DIR`），不与真实的 cron worker / 工作台争锁。
   测试夹具自己也把 `LINSAI_LOCK_DIR` 指到临时目录——不能只靠入口：直接 `python -m unittest` 跑测试时，
   互斥用例会去拿「每日深研」的真实跨进程锁。2026-11-28 实测，生产的深研 worker 正持有该锁，用例一直
   等下去（反过来，用例抢到锁也会让真实 worker 跳过本次运行）。**2026-12-17 复现**：`test_topic_pipeline.py`
   的夹具此前没自己隔离，另一会话的 `phase_benchmark` 直接跑该文件抢到生产 `topic-daily` 锁，同一时刻
   这一路的 `run_daily` 用例全部变成「已在运行，跳过」——测试与生产互相阻塞；该夹具与新增的
   `test_flow_unblocked.py` 现已各自隔离锁目录。
4. **改组装 / 识别代码先干跑（v8.0.203）**：`assemble.py` 里一个函数作用于全部产物的改动（节选、截断、
   收缩、识别写法），先把各包复制到临时目录、用 `assemble_report(tid, tdir=副本)` 走隔离分支对**全部**包
   干跑并逐项跑验收，全过再动生产。2026-12-01 实测：没干跑就批量重组装，连错三版，22 份生产报告被改、
   达标 22 → 10（按组切只认「组名在段首」，23 个包里只有 8 个这么写）。

---

## 代码规范

### Python 脚本

- **仅标准库**；头部中文 docstring 含用法示例；含 `_self_check()`。
- 路径用 `pathlib.Path`；`PROJECT_ROOT` 由 `Path(__file__).parent.parent` 推导
  （topic_pipeline 包内为 `.parent.parent.parent`，注意层级）。
- JSON 输出 `ensure_ascii=False, indent=2`；时间戳 UTC ISO（`%Y-%m-%dT%H:%M:%SZ`）。
- 输出中文，状态图标：`✓` 成功、`✗` 失败、`⚠` 警告、`○` 待处理、`◐` 进行中。
- 原子写入 `common.save_json`；跨进程锁 `common.file_lock`。
- **新脚本准入检查清单**（docstring/自检/零依赖/路径/CHANGELOG 记录等）沿用 v7 约定。

### 模块分类与导入边界（v8 简化）

| 分类 | 说明 |
|------|------|
| **工作台核心** | `copilot_engine.py`、`session_manager.py`、`memory_manager.py`、`task_manager.py` 等 |
| **课题管线（v8）** | `topic_pipeline/` 包 + `topic_pipeline.py` shim + `workbench_monitor.py`；hermes 调用统一走 `topic_pipeline.hermes_runner`（含 API 错误特征检测 + step_usage 计量 + v8.0.182 越界写入护栏 `write_guard`） |
| **文献/知识库链** | `deep_read_pipeline.py`、`literature_*.py`、`external_fetcher.py`、`kb_*.py`、`weekend_pipeline/`（输入端） |
| **共享基础设施** | `common.py`、`paths.py`、`llm_gateway.py`、`hermes_bridge.py`、`skill_loader.py`、`step_usage.py` |
| **Web 路由 Mixin** | `web_routes_*.py`，仅被 `web_server.py` 聚合 |

- 课题管线模块不导入会话/记忆/LLM 路由等核心模块（LLM 经 hermes CLI 或 `llm_gateway`）。
- 知识库对管线只读；写入经 `learning_engine` / `kb_wiki` 门面。
- `scripts/archive/v7-optimization/` 内模块已退役，保留代码不得引用。

### skill 层

5 个 SKILL.md（`.hermes/skills/`）仍是能力单一真相源，经 `skill_loader.py` 按节注入：
- 深研链使用：`literature-reading`（B1）、`research-proposal`（B2/B3）、`method-manual`（B3 参数溯源）。
- `nsfc-writing` / `quality-review` 标注 **legacy**（仅供人工项目书场景）。

### 变更记录

所有修改在 `CHANGELOG.md` 记录，格式：
```markdown
## vX.Y.Z - YYYY-MM-DD 简短描述
- 修改内容
- 验证结果
```

---

## 数据域

```
LinSai-CoPilot/
├── research_topics/       ← v8 活跃域：questions/kickoff/ready/active/archive + _audit/ + _rejected-questions/
│   └── {topic_id}/topic-card.md · topic-report.md · 01_background/ · 02_problem/ · 03_scheme/ · 04_references/
├── research_proposals/    ← v7 legacy 只读域（全部课题已迁出，保留审计线索）
├── knowledge/             ← 共享：知识库（raw→wiki→方法卡→图谱）
├── sessions/ memory/ tasks/  ← 工作台核心（用户数据，gitignore）
└── scripts/               ← 所有模块（archive/ 为退役代码）
```

- 课题状态由**目录位置 + 课题卡头域**承载；`research_topics/_topics.json` 只存轻量索引。
  流转时同步课题卡的「状态」行（v8.0.180；此前卡头停在注册 / 迁移时写下的阶段）。
- 管线模块写入限定在 `research_topics/{topic_id}/` 与 `knowledge/` 经授权路径。

---

## hermes 协作架构（v8 精简）

| Profile | v8 职责 |
|---------|---------|
| `linsai` | 总控 profile（cron 宿主、会话） |
| `researcher` | B1 背景调研（文献检索与领域地图） |
| `analyst` | B2 问题定位（新颖性对照与判据） |
| `writer` | B3 方案分解（步骤/里程碑/首月路线） |
| `reviewer` / `critic` / `pipeline-runner` | legacy（优化环退役，保留可手动调用） |

调用方式：`hermes --profile <p> -z <prompt>`（oneshot agent loop）；
`topic_pipeline.hermes_runner.run_hermes` 统一封装（环境清洗 + API 错误特征检测 + 计量入账）。

### v8 cron 清单（hermes gateway，共 19 条 = 16 active + 3 有据暂停）

| 组 | job |
|----|-----|
| 文献发现（保留） | 林赛简报×6（检索入池+知识库简报 00/06/12/18:23 / 候选判定 08:28 / 高分深读 19:23 / 每日汇总 20:00 / 经典文献 20:23 / 健康检查 23:30；v8.0.189 移窗，13:00–18:00 留空） |
| 知识库治理（保留） | lc-kb-sync（00:40，v9.0.24 由 12:40 挪进凌晨）、lc-kb-distill（01:10，v9.0.24 由 12:50 挪进凌晨）、lc-kb-distill-pm（18:50）、lc-kb-distill-night(paused)、lc-kb-distill-sunday(paused) |
| 每日输入链（v8.0.165） | **lc-topic-input**（每天 08:50：文献消化 → 聚类 → 课题匹配 → 组合新想法 → 注册候选；取代原 lc-weekend-input×10——用户裁决 2026-11-26「输入端应该每天运行」） |
| **每日问题发现（v8.0.166）** | **lc-topic-discover**（每天 07:05（v9.0.22 错峰，原 09:05）：LLM 读近两周新消化的文献 → 找出未被现有课题覆盖的方向 → 提候选问题；零 LLM 硬规则把关后注册；周配额 10，v9.0.32 用户裁决 2026-12-21 起，此前 5） |
| 系统（保留） | lc-daily-backup（22:30 全量 zip，v8.0.189 由 13:00 移至一天写入收尾后）；lc-zcode-worker **已于 2026-11-20 用户裁决暂停**（回补收官 3929/3929，恢复：`hermes --profile linsai cron resume lc-zcode-worker`，审计：`memory/self-optimize/automation-decommission-2026-11-20.json`） |
| **v8 新增** | **lc-topic-daily-night**（02:30 凌晨跑，v9.0.24：任务分散、凌晨限流最少的空闲窗口干最重的深研活；回滚 `hermes --profile linsai cron pause lc-topic-daily-night`）、**lc-topic-daily**（每天 09:30 深研 worker，v8.0.172 起含周末；队列空则直接退出）、**lc-topic-daily-pm**（15:30 下午第二跑，v9.0.21：同一入口复用锁与公平队首；**与 v8.0.189「13:00–18:00 留空」裁决冲突已明示**，`hermes --profile linsai cron pause lc-topic-daily-pm` 即回滚）、**lc-workbench-monitor**（6h 轻量监控） |

**3 条有据暂停项**（`state=paused`，恢复：`hermes --profile linsai cron resume <name>`）：
`lc-kb-distill-night` 与 `lc-kb-distill-sunday`（2026-10-30 治理减法，积压 0 且周审计无积压告警）、
`lc-zcode-worker`（2026-11-20 用户裁决暂停，回补已收官 3929/3929）。这三条与「故障」无关，恢复也不该。

**2026-12-04 批量暂停 → 12-06 恢复（教训）**：12-04 09:31 每日深研 worker 因 `API call failed` 非 0 退出后，
12-04 10:10 一次性把其余 12 个 job 全部暂停（文献链 6 + KB 治理 3 + 输入链 + 问题发现 + 深研 worker），
只留 backup 与 monitor——**CHANGELOG 里没有这次暂停的记录**，自动链就此停摆两天：3 个候选停在
`questions/` 没进深研、2 个在途包卡在 background/scheme 缺口、问题发现停在 12-03、文献链停更。
12-06 19:2x 恢复这 12 条（恢复后 14 active / 3 paused，与本表口径一致）。**教训：暂停 cron 必须同时写
CHANGELOG 并记「为什么」，否则半个自动化链会静默停掉，而看板与总览只显示「没有新产出」看不出原因。**

**每日输入链口径（v8.0.165，`weekend_pipeline/cadence.py`）**：开关是 `workbench.json` 的 `input_daily`
（删掉或设 false 即回到周末模式，既有语义不变）。每日模式下：阶段按天重置，每天一轮；深读把**周配额 50 篇
摊到每天 8 篇，周总量不变**（50 篇/周是 2026-11-15 的 token 治理裁决）；new 课题按自然周持久计数，上限 3
（每个候选都会触发一次整轮深研）。一次 `weekend_orchestrator.py --input` 调用会顺序跑完整轮 7 步。

**每日问题发现口径（v8.0.166，`topic_pipeline/discovery.py`）**：输入链的「聚类 → 成新簇 → 课题匹配 new」
这条字面相似度路径**目前实际产出为 0**——2026-11-26 实测当天 7 篇在题新文献与 119 个已有簇的最高相似度
只有 0.04–0.10（判定线 0.15，模型仲裁区间 0.12 起步），孤儿池 572 篇里 519 篇互不相似，新簇恒为 0。
所以每天 07:05（v9.0.22 起错峰）由 LLM 做一遍**语义发现**：把近 14 天新消化的文献（上限 220 篇）连同现有课题清单、否决台账、
此前被规则拒收的候选交给模型，请它找出未被覆盖的方向并提出候选问题（一次最多 5 个）。落盘前过零 LLM 硬规则：
问句形式（15–300 字且为疑问句）；≥3 篇支撑文献且逐字取自清单（不许凭记忆补）；命中课题组范式的支撑文献
≥2 篇且过半；写明与最接近课题的实质差异；注册时再过 A2 新颖性预筛 +
**agent 语义判重**（v8.0.193 用户裁决「关键判断不能只靠机械指标」：2-gram Jaccard 拦不住
措辞不同的同一问题——`sem_dedup` 把候选与机械最相似的前 3 个既有课题交给 LLM 裁定
研究对象/观测通道/判据是否实质相同，确信重复才拒；仲裁失败 fail-open 放行；每次注册
≤1 次小调用，开关 `workbench.json` 的 `dedup_agent`，判重台账
`research_topics/_audit/dedup-<月>.jsonl`）。被拒候选记入
`research_topics/_audit/discovery-<日期>.json` 并回流进之后 14 天的提示词；**配额满了之后
仍合格的记为「顺延」并留队**（v9.0.22：`_audit/discovery-deferred.json`，含支撑文献全量
记录，上限 20、超 14 天出队；下次运行先来后到优先放行——此前「不落盘、下周靠模型重新
提出」在 12-03→12-08 空窗里漏掉 4 条合格候选）。
每天 1 次 LLM 调用；每个注册的候选会触发一次整轮深研（v9.0.0 起实测 56–75 分钟），所以周配额是有意识的成本闸门。
**v9.0.32 起设为 10**（用户裁决 2026-12-21「调到 8-10」；`workbench.json` 的 `discovery_weekly_quota`，改回 5 即回滚）：
worker 一天三跑（v9.0.24）、一包约 61 分钟有效模型时间，消化能力估计一天两三个，而每周 5（加补位至多 8）只有约一天一个
——队首空着、顺延队列压着 8 条合格候选、worker 空转。**成本增加项**：周上限由 8 个变为 10 + 3 = 13 个（至多约 13 小时模型时间 / 周）。
此前 **v8.0.170 起为 5**，与当时每天 1 跑的深研 worker 一周的处理能力（7 个）相匹配，
每周约 2.5 小时模型时间（当时一包约 30 分钟）；更早是 3，worker 每周空闲 2 天。`daily_quota` 自 v9.0.27 起是保底而非上限
（墙时够就继续取），不必随配额一起调。深研 worker v8.0.172 起每天运行（含周末）：问题发现每天都跑，周末注册的候选当天即可深研。
开关与配额在 `memory/config/workbench.json`：`{"discovery_enabled": true, "discovery_weekly_quota": 10}`。

**输入端不断流（v9.0.27，用户要求「不要有阻塞，自动化输入产出」）**——三处让输入端「有货就出、不卡在闸门上」：
- ① **按日匀速**：每天最多注册 `discovery_daily_quota` 个（缺省 2，置 0 回到一次注册完），其余进顺延队列。
  周总量不变，但 12-15 那种「一次注册 5 个、worker 两三天消化完后半周没活干」不再发生；
- ② **配额用尽也照常提案**（`discovery_propose_when_full` 缺省 true）：此前 `left<=0` 直接早退、LLM 根本不跑，
  v9.0.22 的顺延留队因此永远攒不到东西（它只在同一次运行里注册数超过余量时生效）。现在照常跑那一次小调用，
  合格候选全部留队，下周配额一恢复就先来后到放行；
- ③ **队列空时补位**（`discovery_backlog_quota` 缺省 3 / 周，置 0 关闭）：worker 此刻没活干（队首与 ready 返工都空）
  而顺延队列有货时放行，候选打 `discovery_backlog` 标记、不占周配额（v9.0.32 修复：此前 `quota_left` 仍把补位注册计入周配额，补位放行几个、当周常规配额就少几个）。**这是成本增加项**：每个补位候选照常触发
  一次整轮深研（约 1 小时模型时间），只在产线真要空转时才动。问题发现每天只在 07:05 跑，而 worker 一天三跑——
  队列在下午 / 凌晨被消化空时顺延候选只能干等（2026-12-20 实测：队列 0、顺延 9 条，15:30 与 02:30 两跑都空转），
  所以 **worker 侧也补位**（`discovery.backlog_fill`，每跑至多 1 条，同一个每周补位配额，成本上限不变）。
- ④ **0 产出时带拒收原因重试一次**（`discovery_retry_on_empty` 缺省 true）：2026-12-21 实测 5 个提议全部因
  「evidence 含清单外的 source_id」被硬规则拒收，当天输入端零产出、worker 空转一整天——现在把拒收原因回灌给
  模型再问一次（多花一次小调用；开关置 false 回到不重试）。
- ⑤ **周 / 日配额边界按本地时间计**（v9.0.29）：此前按 UTC，而 07:05 本地 = UTC 前一日 23:05，周一早上那跑
  永远落在上一周、只能提案留队（配额实际周一 08:00 本地才重置）。

**交付两步的「先写后补」纪律（v9.0.29）**：2026-12-21 实测两个包各跑满 45 分钟（补充材料步标称超时）**零产出**——
agent 把整段时间花在 CrossRef 核验、知识库页存在性检查与 web_search 上，最后一句是「核验完就开始写正文」，
正文一个字没写。背景调研步一直有「先写后补、避免超时零产物」，交付两步没有——现在补上：
补充材料步「前 20 分钟先把全部小节写出来并落盘，核验最多 5 分钟，写完一节存一节」；
主报告步「前 15 分钟先把五个一级标题下的正文写出来并落盘」。
**教训**：给 agent 的时间预算必须同时约束「核验」和「写作」——只写「限时 45 分钟」它会拿去做核验。
**并入已有课题的仲裁区间已放宽（v8.0.190）**：归簇 borderline 下限 0.12 → 0.05
（`weekend_pipeline/clusters.py` 的 `BORDERLINE_ASSIGN_FLOOR`）——2026-11-26 实测在题新文献与
已有簇的最高相似度 0.04–0.10，连 0.12 都摸不到，在题文献全落孤儿池；压到 0.05 后在题区间
大部落进 LLM 仲裁带（每条摘要只对最高分簇发 ≤1 次仲裁调用，8 篇/天 → ≤8 次/天，仲裁保守
口径兜底误吸）。「成新簇」侧（FORM 阈值与 topic_match 门槛）未动。

v7 优化环 14 个 cron 已于 2026-11-16 停用（审计：`memory/v8-cron-teardown.json`）；
安装入口统一为 `topic_pipeline.py --setup-cron`（幂等），不要再用 v7 的 `--setup-cron-v2`。

### 工作台辅助层

- **健康检查**：`workbench_monitor.py`（cron 对账 + kickoff 停滞 + needs_human 计数 + 阶段目录一致性 + 备份产物新鲜度 + KB 告警复用）。
- **人机分工**：执行/修复/治理全自动（文献链+深研），**3 个法定节点人工**：
  问题候选否决（reject）、启动包采纳启动（activate）、课题收尾归档（archive）。
- **计量账本**：`step_usage`（JSONL 月分片）继续记录全部 LLM/hermes 调用。
- **深研与人工操作的并发护栏（v8.0.167）**：每日深研跨进程互斥（`topic-daily` 锁——cron worker 与
  工作台「运行深研」同时触发时，后者跳过本次）；深研进行中状态里记 `deep_dive_running`（pid + 时间），
  人工复检只做预览、不晋级、不搬目录（pid 已不在视为残留标记）；步骤执行期间课题目录被搬走
  （晋级 / 归档 / 否决）时深研按状态重新定位并就此收尾，不往旧路径写、不判缺口。
  背景（2026-11-27）：B3 还在跑，工作台上的「组装 + 验收自检」把课题晋级到 ready/，worker 回到
  旧路径收尾时崩溃，最后的快照提交随之丢失（事后补提交）。
- **工作台服务改代码后须重启**才用上新逻辑（长期运行的进程把管线模块缓存在内存里）。

---

## 安全与隐私

- **无敏感凭据入仓**；**本地优先**；`references/` 只读；知识库 `raw/` 保留原貌。
- 路径遍历防护（`_safe_join` 等）；并发安全（file_lock + 原子写入）；
  XSS 防护（escapeHtml）；命令执行白名单；记忆隔离。

---

## 版本与升级

### 版本号规范

- `VERSION` 文件唯一真相源（当前 `8.0.0`）；格式 `MAJOR.MINOR.PATCH`。
- **版本线纪律**：不得回退旧 minor 线；提交前以 CHANGELOG 最新条目对账。
- **版本号领取协议**：写 CHANGELOG 前先 `grep -E '^## v' CHANGELOG.md | head -3`，
  取严格更大号；提交前跑 `python3 -m unittest scripts.tests.test_version_monotonic` 守门。

### Git 管理策略

- 用户数据（sessions/memory/tasks/references/knowledge raw）已被 gitignore。
- `knowledge/raw/pdfs/` 不入 git（v7.0.2 裁决）。
- 每次功能迭代一个 commit：`vX.Y.Z - 简短描述`。

### 数据安全原则与 Git 操作红线（沿用 v7，全部有效；v8.0.163 补全）

| 原则 | 说明 |
|------|------|
| **用户数据无价** | 会话、记忆、任务、课题、知识库一旦丢失不可重建 |
| **备份优先 / 恢复可验证 / 升级可回滚** | 更新前先备份；备份包必须能完整恢复 |
| **产出即资产** | AI 生成的代码、文档、设计、数据均属用户资产，不得擅自处置 |

项目工作区同时是**运行中的生产数据**：`research_topics/`、`knowledge/` 由 cron 与 Web 服务
直接读写，任何时刻都可能有未提交改动。下列操作会把这些改动一起丢弃，**在项目工作区上
永久禁止**——任何 agent、任何工具都适用，带路径限定的形式同样禁止：

| 禁止 | 后果 |
|------|------|
| 任何 `git stash`（push / save / pop / apply / drop） | 未提交改动被挪出工作区，期间 cron 与 Web 读到的是旧状态；冲突或误 drop 即丢失（v6.8.16 曾丢 8 项功能改动） |
| `git reset --hard` | 已跟踪文件的未提交改动全部丢弃 |
| `git clean`（任何形式） | 未跟踪文件被删除——课题目录在提交前都是未跟踪的 |
| `git checkout .`、`git checkout -- <路径>`、`git checkout <提交> -- <路径>` | 已跟踪文件被还原，`_topics.json` 等状态记录回退 |
| `git restore`、`git restore --source` | 同上 |
| 在本工作区切换分支 / 分离 HEAD | 工作区内容整体换掉（生产工作区只停在 main） |
| `rm -rf` 批量删除 | 直接删除产出 |

2026-11-23 实例（v8.0.162 取证）：一个开发会话在同一窗口做了 4 次 `git stash -u`，并有一次
git 回退把 `_topics.json` 还原到 HEAD——未提交的 ati 状态记录丢失、旧课题卡复活，次日每日
worker 在错误现场上产出一个「假就绪」课题。

**替代做法**：

- 要在干净基线上对比或测试：`git worktree add /tmp/<名字> HEAD`，在另一个目录检出副本，
  完全不碰生产工作区；只读查看用 `git diff`、`git show HEAD:<路径>`。
- 要撤销一次误写：先 `cp` 出要改的文件，改完后**逐文件内容级回滚**（R3.6 护栏的做法），
  不要用 git 还原。
- 动 `research_topics/`、`knowledge/` 之前先看 `git status --short`；在途改动先提交，
  或先备份（`python3 scripts/backup_manager.py`）。
- 自己的改动按下列自动提交规则及时提交，不让生产数据悬在未提交状态。

### 自动提交规则

用户授权的修改完成后立即 `git add -A && git commit`，测试通过即提交，不积攒。
改动到 `research_topics/`（课题、状态文件）时尤其如此——这是生产数据。

**管线自身的快照提交（v8.0.163）**：无人值守的写入方写完即提交，不等人来提交。每日深研
worker（`--daily`）跑完、输入链每个写入点（注册 / 知识卡注入 / 补充信息源）之后，各提交
一个只含 `_topics.json` 与相关课题目录的 commit（`topic_pipeline/snapshot.py`：路径限定，
不影响别的会话已暂存的内容；不 push）。提交失败时 `--daily` 以非 0 退出，深研产出不受影响，
但须人工补提交。

---

## 参考文件优先级

1. `persona/lin-sai-persona.md` — 人格注入文件（项目内权威）
2. `AGENTS.md` — 本文件（项目架构与规范）
3. `docs/WORKBENCH-ARCHITECTURE.md` — v8 设计纲领与验收标准
4. `virtu-LinSai/PROJECT-STATE.md` — 上游角色锚点
5. `virtu-LinSai/PERSONA/` — 上游人格提炼

---

*版本：8.0.0*
*日期：2026-11-17*
*创建者：AI 编码代理*
*上游资产来源：virtu-LinSai v2.7*

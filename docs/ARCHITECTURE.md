> 本文件由 AGENTS.md 的架构说明一节拆分而来，供快速查阅。
> 最后更新：2026-09-26（v7.0.1，覆盖至 v7.0.0 skill 架构 + v6.10.55 计量账本；本次新增：skill 资产层（§1.1/§4）、评审团 panel_review（§5）、知识库图谱治理（§3.1/§5），修正 §7/§8 章节乱序）

## 架构说明

### 1. 模块分类与导入边界

| 分类 | 命名约定 | 可被谁导入 |
|------|----------|-----------|
| **CoPilot 核心** | 无前缀，如 `session_manager.py`、`copilot_engine.py` | 核心模块互相导入；研究管线模块**不可导入**。 |
| **研究管线** | 管线特有文件名，如 `pipeline_orchestrator.py`、`gap_analyzer.py` | 管线模块互相导入；核心模块**不可导入**（`web_server.py` 作为聚合器导入 `web_routes_pipeline.py` 除外）。 |
| **共享基础设施** | `common.py`、`paths.py`、`llm_gateway.py`、`hermes_memory.py` | 双方均可导入。 |
| **知识库引擎** | `kb_*.py` | 管线模块**只读导入**；写操作须通过 `learning_engine` 标准接口。 |
| **Web 路由 Mixin** | `web_routes_*.py` | 仅被 `web_server.py` 聚合器导入。 |

**研究管线模块禁止导入**：`session_manager`、`copilot_engine`、`context_builder`、`memory_manager`、`proactive_engine`、`llm_router`（须通过 `llm_gateway`）、`learning_engine`、`skill_manager`、`slash_commands`、`tool_engine`、`sync_engine`、`briefing_sync`、`agora_bridge`、`hermes_bridge`。

### 1.1 skill 层（v7.0.0）

2026-09-25 用户裁决：项目由"prompt 驱动"迁移为"skill 驱动"——可复用的领域方法论/写作规范/评审标准沉淀进 skill 作为单一真相源，人工处理只作兜底。三层分工：

| 层 | 载体 | 内容 |
|----|------|------|
| **skill 层（单一真相源）** | `.hermes/skills/<name>/SKILL.md` | 领域方法论 + 写作规范 + 评审标准 + 可操作性标准 |
| **数据层** | `memory/nsfc-standards.json` | 量化参数（字数/引用区间/评分权重）——skill 引用，不搬家 |
| **代码层** | `optimize.py` / `executor.py` / `hermes_pipeline.py` / `idea_generator.py` | 流程编排 + 输出契约（JSON schema/评分块）+ 运行时数据注入 |

**加载组件（`scripts/skill_loader.py`）**：统一加载器——读 `.hermes/skills/`，按 `##` 节标题提取裁剪，静态绑定表（管线步骤→skill），fail-open + 缓存；`inject_block(name, [节名])` 注入核心节并附完整路径供 agent 按需深读。被 optimize / executor / hermes_pipeline / idea_generator 四处消费。

**hermes trusted 目录自动发现**：`.hermes/skills/` 是 hermes 项目本地 trusted 目录（优先级最高），agent 会话启动时自动进 skills index，零改造；CoPilot 程序侧经 skill_loader 同读此目录。skill 资产为 Markdown 文件，不入 §1 导入边界体系。

**5 个管线技能**：

| 技能 | 用途 |
|------|------|
| `nsfc-writing` | 申请书写作纪律：叙事主线/审计语言映射/纯净性红线/AI 模式修复/自检检查项 |
| `research-proposal` | 课题方法学：操作性五问/方案六要素/设想六模块/质量递进链 |
| `literature-reading` | 结构化阅读法（五维笔记/五要素蒸馏/深读五字段）+ 数值忠实纪律 |
| `method-manual` | 方法学手册维护纪律（唯一真相源/禁追加/判据口径表） |
| `quality-review` | 评审标准：四维锚点法/串通检测/设想四维门槛 |

**真相源收敛**：写作纪律此前同时散落于 optimize.py 内嵌规则、旧 `skills/nsfc-writing/SKILL.md` 与 `nsfc-standards.json` 三处，v7.0.0 收敛为 skill 单一真相源（量化参数仍留 standards JSON 供引用）。旧 `skills/` 会话技能（关键词匹配，服务 1v1 对话）保持不动。规划全文见 `docs/SKILL-ARCHITECTURE.md`，技能清单见 `skills/README.md`。

### 2. 数据域隔离

```
LinSai-CoPilot/
├── sessions/              ← CoPilot 核心：会话存档
├── memory/                ← CoPilot 核心：长期记忆、用户画像
├── tasks/                 ← CoPilot 核心：任务管理
├── knowledge/             ← 共享：知识库（管线只读）
├── projects/              ← CoPilot 核心：v3.5 课题管理（当前未启用）
├── research_proposals/    ← 研究管线：独立数据域
│   ├── drafts/optimizing/pending_review/archived  ← 生命周期四阶段
│   └── {proposal_id}/00_pipeline ... 05_review    ← 六阶段产物
└── scripts/               ← 所有模块
```

- 管线模块的所有写入操作限定在 `research_proposals/{proposal_id}/` 内。
- 管线模块不直接修改 `knowledge/` 和 `memory/` 下的文件。

### 3. Web API 命名空间

| 命名空间 | 归属 | 说明 |
|----------|------|------|
| `/api/sessions/` | CoPilot 核心 | 会话管理、消息、聊天记录 |
| `/api/tasks/` | CoPilot 核心 | 任务 CRUD、状态流转、AI 辅助指派 |
| `/api/knowledge/` | CoPilot 核心 | 知识库搜索、wiki、图谱、健康、PDF |
| `/api/skills/` | CoPilot 核心 | 技能列表、配置 |
| `/api/learning/` | CoPilot 核心 | 学习日志、待审队列、统计 |
| ~~`/api/projects/`、`/api/research/`~~ | 已下线（v6.9.71） | 前端死文件随之归档 docs/archive/refactored-20260828/，可还原 |
| `/api/hermes/` | CoPilot 核心 | hermes cron、oneshot、团队 profile 状态 |
| `/api/sync/`、`/api/backup/`、`/api/usage/` 等 | CoPilot 核心 | 系统状态 |
| `/api/lifecycle/` | CoPilot 核心 (v6.5+) | 提案生命周期仪表盘、注册、流转、优化、agent scores、monitor 历史、负反馈告警清除 |
| `/api/orchestrator/` | CoPilot 核心 (v6.7+) | 林赛总控：仪表盘、profile 健康、失败模式、调度策略、链路质量 |
| `/api/console/` | CoPilot 核心 (v6.7.7+) | 林赛控制台：流水线总览、Agent 工作状态、告警 inbox、一键修复/编排/优化 |
| `/api/settings/` | CoPilot 核心 (v6.7.7+) | 设置中心：链路/模板/Agent/任务/学习/自主/KB输出 7 类配置读写与变更预览 |
| `/api/pipeline/` | 研究管线 (v6.2+) | 管线编排、Agent 团队、缺口、课题、问题、申请书、自检、引文、方法学、hermes 驱动管线 |

Web 服务器使用 Mixin 架构聚合 **11 个路由模块**；`pipeline` 使用独立分派器，其余走统一路由表（research/projects 域 v6.9.71 下线）。

### 3.1 知识库质量线（v6.9.72-v6.9.75 重构）

文献从入池到蒸馏的三层质量控制：

```
简报检索（4 次/天，DeepXiv+arXiv）
  ├─ Gate 1（脚本）：DeepXiv score >= 0.5（低相关档不入池）
  ├─ Gate 2（agent）：按 scope-terms.json 研究主题词表逐篇 1-10 打分
  │   └─ score_agent < 4 → agent_rejected，不进蒸馏队列
  ├─ 深度阅读分流（deep_read_pipeline，挂 kb-sync 链）
  │   ├─ 用户指定（memory/deep-read-requests.json）或 score_agent >= 8
  │   │   → ensure_pdf 落 knowledge/raw/pdfs/ + 全文抽取 _text_cache/ + has_fulltext 标记
  │   └─ 其余 → 摘要级
  └─ 蒸馏（kb_distill，12:50 主档 + 18:50 第二档 + 周日 20:00 小批）
      ├─ has_fulltext → 五要素全文级精读（digest_level: fulltext）
      │   研究问题/研究背景/研究方法/主要发现与核心结论（数值原样保留）/潜在研究方向
      └─ 无全文 → 摘要级轻量笔记（digest_level: abstract，禁编造数值）
```

- hermes 侧另有高分自动深读（>=9、日 2 篇，简报池 schema），与 CoPilot 侧 >=8 全文库管线构成 9-10 核心档 / 8 强相关档的分层。
- 全库质量分层（v6.10.53）：`literature_screener.py` 零 LLM 五维组合评分（相关性/重要性/可参考性/时效/笔记厚度）分 A/B/C/D 档；D 档三轮豁免甄别（老经典/被引用/厚笔记）后隔离，A 档被引用页分批升级。
- 图谱与去重治理（v6.10.52/54）：图谱重建端点校验 + 别名归一 + stub 跳过（详见 §5 知识库数据流转）；论文页双世代确定性去重挂周日反思 job。
- 备份：lc-daily-backup 每日 13:00（按 UTC 自然日幂等，partial 专项包不参与判断），轮转保留 7 份。
- 数据滚动治理：housekeeping.py（v6.10.42，挂 kb-sync 链尾部）——周快照 gzip 滚动、MEMORY 目录滚动、draft 备份裁剪、bak 清理、超长笔记分割。

### 4. hermes 协作架构

7 个专业 profile 组成研究管线团队：

```
linsai（总控）          pipeline-runner（编排器）
  │                        │
  │ 简报 cron               │ 每日编排 cron
  ↓                        ↓
researcher ← analyst ← writer ↔ critic → reviewer
（文献调研）  （缺口分析）（撰写）  （对抗）（终审）
```

| Profile | 模型 | 职责 |
|---------|------|------|
| `linsai` | MiniMax-M3 | 方向校准 / 总控 / 简报 |
| `pipeline-runner` | MiniMax-M3 | 管线编排 / 每日触发 |
| `researcher` | MiniMax-M3 | 文献调研 / 定向检索 |
| `analyst` | MiniMax-M3 | 缺口分析 / 科学问题 |
| `writer` | MiniMax-M3 | 申请书撰写 / 修订 |
| `critic` | MiniMax-M3 | 对抗式评审（红队） |
| `reviewer` | MiniMax-M3 | 质量终审 |

关键协作文件：
- `state_sync.py`：论文统一状态总线（`item-status.json`），CoPilot 与 hermes 共享。
- `memory_bridge.py`：将 hermes `MEMORY.md` / `USER.md` 同步到 CoPilot `memory/`。
- `hermes_pipeline.py`：将六阶段派活给对应 profile，支持增量优化、产物检查、cron 自动化。
- `proposal_lifecycle/` 包（薄 shim `proposal_lifecycle.py` 保留 CLI 与导入）：四阶段（drafts → optimizing → pending_review → archived）+ writer-critic 对抗优化循环。
- `adversarial/` 包（薄 shim `adversarial_governance.py` 保留导入）（v6.7.6）：对抗评审奖惩与监察引擎，管理 agent 分数、禁止清单、monitor meta-review、负反馈检测。
- `weekend_pipeline/` 包（薄入口 `weekend_pipeline.py`）（v6.7.7）：周末输入/输出/反思小任务流水线，由 `lc-weekend-worker` 每 20 分钟执行一个 pending job。
- `skill_loader.py` + `.hermes/skills/`（v7.0.0）：**skill 资产层**——5 个 SKILL.md（nsfc-writing / research-proposal / literature-reading / method-manual / quality-review）是领域方法论/写作规范/评审标准的单一真相源，三层分工：skill 层（知识，hermes agent 会话经项目本地 trusted 目录自动加载，CoPilot 侧按节裁剪注入）/ 数据层（`memory/nsfc-standards.json` 量化参数）/ 代码层（流程编排 + 输出契约 + 运行时注入）。加载器 fail-open + 缓存，静态绑定表 管线步骤→skill。详见 `docs/SKILL-ARCHITECTURE.md`。

### 5. 提案生命周期

```
drafts（初稿）→ optimizing（优化中）→ pending_review（待校验）→ archived（归档）
```

- **命名规则**：`{项目类型}-{课题名称}-{YYYYMMDD}[-序号]`，项目类型 `general`/`key`/`major`。
- **对抗优化**：按章节（立项依据→研究内容→研究方案→整体审查）轮转，critic 4 维度评分（创新/可行/严谨/完整），writer 聚焦最弱维度修订；达标需全模块通过。
- **v7.3.0 方法手册第六评审模块（用户裁决 2026-11-02）**：手册的详细程度与完整度决定课题能否正式开工。`method_manual` 从轮末 derived 维护步升级为正式评审模块——建轮链在 references 后插入 `method_manual{critic→writer}`（writer 为两阶段缺口驱动升级，继承 update_method_manual 机制；derived 链撤除该步只留 update_vision）；评审模块全集 `REVIEW_SECTION_KEYS`（proposal_sections.py）= 申请书正文 5 + 手册，手册产物在 `03_method/method-manual.md`（不进 sections/）；2 维口径 manual_2d（readiness/rigor）+ L0-L4 就绪度分级（八要素标准沉淀 `method-manual` skill 四节，`quality-review` skill 九节衔接锚点纪律）；过线 = 分 ≥0.85 且无 critical/high 缺口且 L≥3 且手册 ≥400B；手册未过线 → completion 不达标（REQUIRED_SECTIONS=6）、acceptance_line 不触发、逃生阀晋级带显式警告、决策包预审封顶 attention 且一键采纳禁用（can_adopt 加 manual_ready 防御纵深）。
- **小型化 cron 框架（v6.7.5+）+ 微调度器（v6.8.0+）**：
  - 不再使用单一大型 `pipeline-runner` cron sweep；改为每个 optimizing proposal 一个独立 worker cron，每次只执行下一个 pending 小步骤。
  - 每日编排 cron（`lc-daily-orchestrate`）只生成 checkpoint、确保 worker 存在，自身不调用 LLM。
  - 修复 cron（`lc-repair`）每 12 小时扫描（v6.9.70 降频）：重置 stuck running、重试 failed（最多 3 次）、补齐缺失 worker、超过重试则告警。
  - checkpoint 持久化在 `_lifecycle.json` 的 `pipeline_jobs` 中，单步骤失败可单独重跑，不污染整体状态。
  - v6.7.6：worker cron 自动错开 6 分钟（基于 proposal_id hash 分配 47/53/59/05/11...），`--repair` 会检测 schedule 变化并自动更新。
  - v6.7.7：worker cron 默认仅工作日运行（schedule = `{minute} * * * 1-5`），周末暂停；新增 `--setup-weekend` / `--teardown-weekend` 创建/删除 3 个周末任务入口 cron（输入/输出/反思）以及 `lc-weekend-worker`（每 20 分钟执行一个 pending 小任务）。
  - v6.7.7：`run_repair()` 区分工作日与周末：工作日修复 worker/编排，周末修复输入/输出/反思任务及 `weekend-pipeline.json` 中的 checkpoint job。
  - **v6.8.0 微调度器**：`scripts/lifecycle/micro_scheduler.py` 引入全局微调度器，轮流聚焦单个 proposal，每个时段只执行聚焦 proposal 的 pending job，保证同一 proposal 连贯推进。
  - **v6.9.87 不间断轮转（用户裁决）**：工作日 19 小时连续派发（memory/config/schedules/focus-slots.json 可改，删除即回退 4 时段模式），每完成一轮强制切换课题，防止单课题饿死队列。
  - **v6.8.1 微调度器增强**：失败任务自动重试（attempts < MAX_JOB_ATTEMPTS）、跨周轮转内容感知（`last_proposal_id` 校准）、系统看板文件（`memory/system-kanban.json`）同步任务进展、每轮优化完成后自动生成优化报告（`05_review/optimization-report-round-N.md`）。
  - **v6.8.1 任务系统集成**：微调度器与 task_manager 打通，每次执行后自动同步生命周期状态到任务系统。每个 optimizing proposal 的当前轮次自动创建/更新 task，支持 `backlog → active → completed` 状态流转。提供 `--sync-lifecycle-tasks` / `--sync-lifecycle-history` CLI 命令和 `POST /api/lifecycle/sync-tasks` / `sync-task-history` Web API。看板（`system-kanban.json`）增强 `task_sync` 字段，包含全局统计和映射数量。
  - **v7.2.96-103 验收机器与数据代际**：`run_panel` 双层并发互斥（per-proposal 非阻塞 flock + `06_panel/claim.json` 在场声明 TTL 6h）；执行器可插拔（`memory/config/panel-executor.json`，engine=任务包发射器/hermes=托底）；`--adopt-engine` 标准收尾；`06_panel/acceptance-fix-record-*.md` 修复记录；决策包数据陈旧度闸门（monitor 末条早于课题 updated_at → reject_lean 降级 attention）；quality-review skill 第八节验收预判（引擎会话把关，人工采纳仍为法定节点）。
- **对抗评审奖惩与监察（v6.7.6）**：
  - 每轮 checkpoint 拆为 critic → writer → monitor 三步骤，monitor 作为独立第三方 reviewer 做 meta-review。
  - `memory/agent-scores.json` 维护 writer/critic 全局奖惩分数（初始 100，上限 150，下限 0）。
  - 禁止清单（writer：占位符/模板僵化/表面修改；critic：消极评审/僵化评分/评分与内容矛盾）由规则层兜底，monitor 结合上下文判定。
  - 奖惩计算综合规则层 delta、monitor 建议、串通惩罚、校准奖励/惩罚。
  - 负反馈检测：monitor 独立分数连续下降 / 本地双降 / 连续串通 / 全局分数低于 50 触发告警，暂停自动流转，等待人工清除。
- **评审团深度修改模式（v6.10.46-51）**：平台期课题（0.70-0.85 主平台带，v6.10.14 入队规则）或人工触发进入 `panel_review.py`——三角色独立评审（researcher/critic/reviewer 互不锚定）→ writer 一次性深度修改 → critic 只验清单收尾，通过则清 panel 标志恢复自动循环；产物缓存防 429 重试重复消耗；hermes 429 时 llm_gateway 降级链（panel→kimi/claude/glm）。归档语义（v6.10.50 用户裁决）：archived 仅收人工审查通过课题，被否设想移 `rejected_ideas` 台账。
- **生命周期与知识库聚合（v6.7.6）**：
  - `scripts/proposal_kb_sync.py` 将各生命周期阶段 proposal 的核心信息（标题、状态、分数、核心问题、创新点、关键产物）同步到 `knowledge/wiki/projects/NSFC-强场超快/proposals/`，并自动生成索引，实现链路数据与全链路知识库聚合。
  - 已归档（approved）的 proposal 仍会通过 `proposal_lifecycle._archive_proposal` 生成独立归档元信息。
- **输入端与输出端重构（v6.7.7）**：
  - 输入端：`scripts/idea_generator.py`（`--auto` 已委托给 `weekend_pipeline` input 阶段）从文献简报/论文池/归档讨论/知识库识别研究缺口，生成研究设想；新设想先进入 `drafts`，人工确认后再进 `optimizing`；若与现有课题关联，给出有机融合建议。
  - 输出端：`scripts/knowledge_output.py`（`--weekly` 已委托给 `weekend_pipeline` output 阶段）归档 proposal 知识萃取，并将可靠来源信息写入 KB；AI 生成内容标记为 `derived`，无来源信息禁止入库。
  - 周末模式：worker cron 仅工作日运行（`Mon-Fri`），周末由 `weekend_pipeline/` 小任务流水线执行输入发现、输出萃取、链路反思和 KB 健康检查；`lc-weekend-worker` 每 20 分钟推进一个 pending job。
- **文献驱动**：优先优化与当天简报关键词匹配的课题，节省模型限额。
- **质量标准**：`memory/nsfc-standards.json` 定义面上/重点/重大三类项目的评分权重、页数限制、模板结构。达标线（v6.9.27 上调）：面上 0.85 / 重点 0.90 / 重大 0.95；逃生阀：连续 5 轮无提升或满 8 轮；monitor 独立复核 < 达标线不流转。agent 奖惩分 0-150（初始 100），writer 质量门槛 <0.50 扣 5 / <0.70 扣 2，critic 虚高扣 8 / 过苛扣 4。
- **知识库数据流转（v6.8.51 重构）**：
  - **写入口径**：所有 wiki 写入统一走 `kb_wiki.save_wiki_page` 门面（经 `knowledge_base` facade 注入依赖）。门面提供两项防御：① 调用方误传整页文本时自动剥离内层 frontmatter 并合并 meta（消灭双 frontmatter 污染）；② `content=""` 且非 append 时视为仅更新 meta、保留正文。门面统一写生长日志（`log_growth`，trigger=facade）、挂图谱节点与双向链接。提案镜像（`knowledge/research_proposals/`、`wiki/projects/*/proposals/`）是设计例外，允许直写（避免快照污染知识图谱）。
  - **每日治理（lc-kb-sync cron，12:40）**：`kb_auto_sync.py`（hermes 会话/简报/PDF 同步 + 索引重建 + 图谱重建）+ `growth_engine.py --apply`（growth_stage 规则晋升，seedling→growing→mature，无 LLM 成本）+ 滚动治理（housekeeping.py，v6.10.42）+ 深度阅读管线（deep_read_pipeline，v6.10.43 挂接）。
  - **分层蒸馏（v6.9.75）**：见 §3.1 知识库质量线——wiki 按来源分 digest_level（fulltext 五要素精读 / abstract 摘要级），蒸馏端 kb_distill 双时段 + 周日小批。
  - **数据域滚动治理（v6.10.42）**：housekeeping.py 周快照 gzip 滚动 / MEMORY 按字节滚动 / draft 备份裁剪 / bak 清理 / 笔记分割，与 backup（快照恢复）、kb_maintenance（内容治理）域互斥。
  - **索引格式 v2**（`kb_index.py`）：中文 2-gram 分词（弃 3/4-gram）、扁平 chunk 数组 + 整型倒排 postings、df==1 的中文词条剔除、紧凑 JSON 序列化；157MB → ~20MB，全量重建 ~2s，检索带进程内签名缓存（mtime+size 校验）。`lit_search` 入库后即时重建索引（新文献零检索盲区）。
  - **简报链（链②）**：`sync_engine.sync_research_briefings` 同时兼容 `research_briefing_*`（旧）与 `daily_memory_*`（hermes 2026-06-08 后新命名），同日双源以 research_briefing 优先，写入走门面。
  - **健康感知**：`kb_health.get_kb_health()`（`kb_health.py --real` 查看真实指标）+ `health_sensor` 四类 KB 告警（索引停更 >48h / 生长日志断流 >7d / 蒸馏积压 >300 / 图谱连通性 <0.50），经 `lifecycle_monitor` 持久化到系统看板并飞书通知。
  - **图谱治理（v6.10.52/54）**：`kb_maintenance.cmd_rebuild_graph` 两遍式重建——端点校验（悬空 related 引用丢弃并计数入 meta）、aliases.json 别名归一（只改写原本悬空的引用，防互指误伤）、merged_into stub 不占节点；治理前 47.2% 边端点不存在、连通性指标失真到 1.68，治理后幽灵边 0、真实连通性 0.84。`kb_merger` 论文页双世代确定性去重（arxiv_id 文件名分组 / slug 代为主 / 附录并置零 LLM / 全库引用改写 `rewrite_references`），挂入周日 `reflection_kb_merge_duplicates` job 前置执行，持续消化蒸馏新产出与既有页的并存重复；概念家族归并走 LLM 融合（人工审定映射 `manual_ops/kb_merge_concept_families.py`），周限 5 对。

### 6. 林赛总控层（v6.7+）

在 hermes 执行层之上新增**监控 + 调优 + 失败分析 + 链路成长**总控层，由 `orchestrator.py` 统一入口：

| 子模块 | 职责 | 输出 |
|--------|------|------|
| `profile_health.py` | 读取 hermes profile 状态、`linsai.log` 派活记录、`_lifecycle.json` cron 失败记录 | 7 个 profile 的 idle/working/blocked/offline 状态、24h 成功率、平均耗时、最近错误 |
| `failure_analyzer.py` | 聚类日志失败模式 | 8 种模式（score-zero-streak / empty-draft / env-pollution / profile-timeout / file-missing / code-bug / rate-limit / low-content-after-rewrite）+ 建议 prompt 修改 |
| `strategy_optimizer.py` | 基于历史数据给出调度参数建议 | stagger / max_rounds / score_threshold / timeout 等调优建议（仅建议，不自动应用） |
| `orchestrator.py` | 整合以上 + pipeline 质量监控 | `compute_dashboard()` 4 区合一总仪表盘；`monitor_pipeline()` 生成低质量产物 growth_actions |

**交互入口**：
- Web API：`/api/orchestrator/dashboard`、`/api/orchestrator/profiles/health`、`/api/orchestrator/failures/patterns`、`/api/orchestrator/strategies`、`/api/orchestrator/strategies/apply`、`/api/orchestrator/pipeline/quality`、`/api/orchestrator/tuning-log`
- 前端：`web/js/orchestrator.js` 五子面板（总仪表盘 / Profile 健康 / 失败模式 / 调度策略 / 链路质量）

**设计原则**：
- **建议模式**：`strategy_optimizer` 只输出建议，人工通过 `POST /api/orchestrator/strategies/apply` 确认后写入 `tuning-log.json`。
- **可观测优先**：所有调优以 4 区仪表盘为起点。
- **模式而非规则**：失败分析用模式聚类，给出 `suggested_prompt_change`，由用户/AI 决定如何应用。
- **链路可成长**：`monitor_pipeline` 自动给低质量产物生成 `growth_actions`，提示人工重跑或自动优化。

### 7. 辅助链路（v6.8.3+）

保障全链路稳定运转的四条辅助链路，与主线生命周期协同：

| 辅助链路 | 核心模块 | cron 任务 | 职责 |
|----------|----------|-----------|------|
| **健康检查** | `lifecycle_monitor.py` | `lc-hourly-monitor`（每小时） | 检测 cron 缺失/陈旧、卡住课题、连续失败、零进展、API 限流；异常去重后飞书通知；cron 缺失自动修复 |
| **看板系统** | `system-kanban.json` | 微调度器（主写）+ `lifecycle_monitor`（合并写） | 当前时段/聚焦课题/job 进度/执行历史/任务同步统计；前端通过 `/api/console/flow` 展示 |
| **定期修复** | `orchestrator.run_repair()` | `lc-repair`（每 12 小时） | 重置 stuck running（阈值 1800s）、重试 failed job（最多 3 次）、补齐缺失 worker、清理旧轮次 job；微调度器每次执行前无条件清理 stale job |
| **自成长** | `prompt_optimizer.py` / `retrospective.py` / `strategy_optimizer.py` | `lc-prompt-optimize`（**v6.9.68 起暂停**，PROMPT_OPTIMIZER_ENABLED=1 显式启用）/ `lc-retrospective`（每周一 15:00） | prompt 自动优化（整改项：hash 校验/reap 配额/SOUL 体量上限，恢复前必须完成）、链路结构化复盘、调度参数建议 |

**健康检查机制**：
- `lifecycle_monitor.py` 每小时扫描全链路状态，检测 5 类异常：cron 缺失/陈旧、课题卡住（超时无进展）、连续失败（≥3 次）、零进展（24h 无新产物）、API 限流。
- 异常去重后通过飞书通知用户；cron 缺失时自动调用 `--setup-cron-v2` 修复。
- `profile_health.py` 计算 7 个 hermes profile 的健康度（idle/working/blocked/offline + 24h 成功率 + 平均耗时）。
- `failure_analyzer.py` 从日志聚类 8 种失败模式（score-zero-streak / empty-draft / env-pollution / profile-timeout / file-missing / code-bug / rate-limit / low-content-after-rewrite），并给出 prompt 修正建议。

**看板系统**：
- `memory/system-kanban.json` 由微调度器（主写）和 `lifecycle_monitor`（合并写）协同维护。
- 包含字段：当前时段、聚焦 proposal、各 proposal 的当前轮次/job 进度/分数、执行历史、任务同步统计。
- 前端通过 `/api/console/flow` 读取并展示。

**定期修复机制**：
- `lc-repair` cron 每 12 小时执行 `orchestrator.run_repair()`。
- 修复内容：重置 stuck running（阈值 1800s）、重试 failed job（attempts < 3）、补齐缺失 worker cron、清理旧轮次 job。
- 微调度器在每次执行前无条件清理 stale job（不依赖 slot check），避免卡死。

**自成长机制**：
- `prompt_optimizer.py`（每日 14:00 cron `lc-prompt-optimize`）：从 debug journal / agent scores / failure patterns 生成 prompt 修改建议，自动备份原文件后应用。支持 `analyze`（仅分析）和 `auto`（分析+应用）两种模式。
- `retrospective.py`（每周一 15:00 cron `lc-retrospective`）：综合 5 个数据源（lifecycle 执行历史 / agent scores / failure patterns / debug journal / 看板统计）生成结构化复盘报告。
- `strategy_optimizer.py`：基于 7 天历史数据给出 stagger / max_rounds / score_threshold / timeout 等调度参数建议（仅建议，人工确认后写入 `tuning-log.json`）。

### 8. 林赛控制台与设置中心（v6.7.7）

在总控层之上新增**面向用户的统一操作界面**，把「看状态」和「调配置」合并到一个入口：

| 子模块 | 职责 | 输出 |
|--------|------|------|
| `web_routes_system.py`（`/api/console/*`） | 流水线 / Agent / 告警 三视图 API | `/api/console/flow` 六阶段流水线；`/api/console/agents` profile + cron 状态；`/api/console/alerts` 负反馈/失败/待审 inbox |
| `web_routes_settings.py`（`/api/settings/*`） | 7 类配置统一读写 | `/api/settings/categories` 分类列表；`/:category` 读取/保存；`/:category/preview` 变更差异预览 |
| `web/js/console.js` | 控制台前端 | 流水线看板、Agent 卡片、告警列表、一键操作（修复/编排/优化/清除告警） |
| `web/js/settings_center.js` | 设置中心前端 | 7 类配置表单化编辑、JSON 源码切换、保存前差异预览、自动备份提示 |

**配置分类**：
- `pipeline`：达标分数、最大轮数、维度短板阈值、worker 错峰间隔。
- `templates`：NSFC 三类项目质量标准、撰写模板、方法学手册要求。
- `agents`：各 profile 默认 Provider、超时、模型、路由策略。
- `tasks`：默认任务参数、hermes 自动派活开关。
- `learning`：自主学习引擎参数、来源、配额。
- `autonomy`：CoPilot 自主决策级别与提醒频率。
- `kb_output`：可靠来源规则、derived 内容过期时间、归档萃取字段。

**交互入口**：
- Web API：`/api/console/flow`、`/api/console/agents`、`/api/console/alerts`、`/api/console/action`、`/api/settings/categories`、`/api/settings/:category`、`/api/settings/:category/preview`
- 前端：`index.html` 导航栏新增「控制台」「课题生命周期」入口；`settings.js` 抽屉保留轻量设置，`settings_center.js` 提供完整配置页面。
- 聊天斜杠命令：`/status`、`/config`、`/template`、`/pipeline` 可快速查看状态或唤起配置。

**设计原则**：
- **可观测 + 可操作合一**：控制台不仅能看，还能直接触发 repair/orchestrate/optimize/clear-alert。
- **配置变更可控**：设置中心保存前强制 preview，写操作前自动备份旧文件到 `memory/.settings-backup/`。
- **Agent 辅助配置**：用户可在前端手动调整，也可在聊天中通过 `/config` 等命令让林赛辅助完成配置修改。

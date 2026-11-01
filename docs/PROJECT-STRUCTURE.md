> 本文件由 AGENTS.md 的目录结构一节拆分而来，供快速查阅。
> 最后更新：2026-09-26（v7.0.1，补 .hermes/ 管线技能库与三大产出资产定位）
> 维护原则：只保留**顶层结构 + 数据域 + 关键目录**，避免逐文件枚举（脚本细节见 `scripts/README.md`，会随文件变动同步更新）。

## 目录结构

```
LinSai-CoPilot/
│
├── AGENTS.md                  # 本文件。AI 代理必读指南（规则唯一真相源）
├── README.md                  # 人类可读的项目说明
├── CHANGELOG.md               # 变更记录
├── VERSION                    # 版本号唯一真相源（当前 7.0.1）
├── .env                       # 本地 API 密钥（gitignore，不提交）
├── .gitignore                 # Git 忽略规则：用户数据、自动生成文件、敏感配置
│
├── persona/                   # 林赛人格资产（注入材料，引用 virtu-LinSai 不修改）
│   ├── lin-sai-persona.md     # 整合版人格注入文件（主 prompt 素材）
│   └── source-manifest.json   # 来源追踪
│
├── sessions/                  # 对话会话存档（YYYYMMDD-主题/，gitignore）
├── memory/                    # 长期记忆与系统状态（gitignore，含 llm-config.json）
│   ├── nsfc-standards.json    # NSFC 三类项目质量标准（唯一权威源）
│   ├── agent-scores.json      # writer/critic 对抗奖惩记录
│   ├── system-kanban.json     # 系统看板（微调度器+监控协同写）
│   ├── human-queue.json       # 待人工队列（验收/立项/负反馈聚合）
│   ├── prompt-suggestions.json # prompt 优化建议
│   └── ...                    # 完整清单见 memory/README.md
│   ├── engine-prejudge-*.md / acceptance-preflight-*.md   # 引擎验收预判与预检（v7.2.98+）
│   ├── *-worklist.json / *-ledger-*.json                  # ZCode 消费清单与处置台账（raw 去重/误入搬迁/域审计）
│   ├── fix-failure-patterns-*.md / retrospective-prep-*.md # prompt 优化与周复盘数据源
│
├── tasks/                     # 工作项与项目管理（active/backlog/completed，gitignore）
├── references/                # 用户提供的参考资料（默认只读）
├── projects/                  # v3.5 课题指导模块数据（当前未启用，功能由 research_proposals 承接）
│
├── knowledge/                 # 林赛的知识库（Obsidian Vault）
│   ├── raw/                   # 用户原始材料（只读：papers/notes/pdfs/webclips）
│   ├── wiki/                  # LLM 管理的结构化知识（concepts/methods/people/papers/projects/reviews）
│   ├── captures/              # 对话自动捕获片段
│   ├── qa/                    # 问答讨论（paper/project/proposal-discussions）
│   ├── research_proposals/    # 提案镜像（设计例外，允许直写）
│   ├── index.json             # 统一倒排索引（v2 格式）
│   ├── graph.json             # 知识图谱
│   └── growth-log.json        # 知识生长日志
│
├── .hermes/                   # hermes 项目本地 trusted 目录（agent 会话自动发现）
│   └── skills/                # 管线技能库（v7.0.0 单一真相源，CoPilot 经 skill_loader.py 按节裁剪注入）
│       ├── nsfc-writing/SKILL.md        # 申请书写作纪律
│       ├── research-proposal/SKILL.md   # 课题方法学（操作性五问/方案六要素/设想六模块）
│       ├── literature-reading/SKILL.md  # 结构化阅读法（五维笔记/五要素蒸馏/深读五字段）
│       ├── method-manual/SKILL.md       # 方法学手册维护纪律
│       └── quality-review/SKILL.md      # 评审标准（四维锚点法/串通检测）
│
├── skills/                    # 会话技能库（管线技能已迁至 .hermes/skills/，见 skills/README.md）
│
├── research_proposals/        # 研究管线数据域（独立，与 CoPilot 核心隔离）
│   ├── _lifecycle.json        # 提案生命周期总状态
│   ├── drafts/optimizing/pending_review/archived  ← 生命周期四阶段
│   └── {proposal_id}/         # 单个提案目录（00_pipeline ... 05_review 阶段产物）
│
├── docs/                      # 项目文档（瘦身：仅保留权威文档，历史归档至 archive/）
│   ├── README.md              # 本目录说明与文件清单
│   ├── ARCHITECTURE.md        # 完整架构说明（AGENTS.md 指向的权威架构文档）
│   ├── PROJECT-STRUCTURE.md   # 目录结构（本文件）
│   ├── DATA-FLOW-MAP.md       # 数据流动路径图谱
│   ├── archive/               # 历史文档归档（已实现/已废弃的旧版计划与报告）
│   └── prompts/               # LLM prompt 模板
│
├── scripts/
│   ├── (核心与管线模块……详见 scripts/README.md)
│   ├── manual_ops/            # 手动运维工具（v6.9.70 隔离：daily_health_check/kb_repair_papers 等）
│   ├── deepxiv_knowledge/     # PDF 全文抽取（pypdf 本地抽取 + arXiv 下载器）
│   ├── deep_read_pipeline.py  # 深度阅读管线（指定清单 + score_agent≥8 → PDF+全文+has_fulltext）
│   ├── hermes_dispatch.py     # hermes 派活函数（tasks 路由依赖，v6.9.71 抽离）
│   ├── housekeeping.py        # 数据域滚动治理（v6.10.42，挂 kb-sync 链）
│   ├── tests/                 # 回归测试（self_test 自动发现，module 层 1896 断言）
│   └── lifecycle/ proposal_lifecycle/ weekend_pipeline/   # 三大子包（无死文件）
│   ├── common.py / paths.py / logger.py   # 共享基础设施
│   ├── copilot_engine.py / session_manager.py / memory_manager.py / task_manager.py  # CoPilot 核心
│   ├── knowledge_base.py + kb_*.py        # 知识库引擎（门面 + 20 子模块）
│   ├── proposal_lifecycle/ + proposal_lifecycle.py   # 提案生命周期包（薄 shim 保留 CLI）
│   ├── adversarial/ + adversarial_governance.py      # 对抗评审奖惩包（薄 shim 保留导入）
│   ├── lifecycle/ + lifecycle_cron_framework.py      # 生命周期 cron 包（薄 shim 保留导入）
│   ├── weekend_pipeline/ + weekend_pipeline.py       # 周末任务流水线包（薄 shim 保留入口）
│   ├── orchestrator.py / profile_health.py / failure_analyzer.py / strategy_optimizer.py  # 林赛总控层
│   ├── prompt_optimizer.py / retrospective.py / lifecycle_monitor.py / human_queue.py / review_dossier.py  # 辅助链路
│   ├── web_server.py + web_routes_*.py    # Web 服务器（Mixin 聚合 12 路由模块）
│   ├── llm_router.py / llm_gateway.py     # LLM 路由与网关
│   └── tests/                 # 自动化测试套件（52 个 test_*.py，零污染隔离运行）
│
├── web/                       # 前端界面（零框架依赖）
│   ├── index.html             # 单页应用入口
│   ├── css/style.css          # 双主题样式
│   └── js/                    # app/core/chat/session/task/kb/skill/settings/projects/
│                              # pipeline/dashboard/lifecycle/orchestrator/console/settings_center 等面板
│
├── logs/                      # 运行日志（linsai.log + healthchecks/）
├── backups/                   # 自动备份
└── notes/                     # 工作笔记区
```

## 三大产出资产（2026-09-26 用户裁决）

| 资产 | 位置 | 定位 |
|------|------|------|
| **课题库** | `research_proposals/` | 本项目的核心产出 |
| **技能库** | `.hermes/skills/`（管线技能）+ `skills/`（会话技能） | 可复用能力资产，可服务于其它类似项目 |
| **知识库** | `knowledge/` | 经过验证的知识积累，可复用用户资产 |

扩展原则：可复用的流程/操作/方法论优先封装成 skill，基于 skill 进行全链路优化；人工处理只作兜底。

## 知识库分层（v6.9.75）

- knowledge/wiki/papers/ 按蒸馏层级标注 digest_level：fulltext（五要素全文精读，含 PDF 原文对应 knowledge/raw/pdfs/）/ abstract（摘要级）
- 入池三道门：DeepXiv score≥0.5 → agent 主题相关性打分（<4 拒绝）→ 深度阅读分流（指定/≥8 全文级）
- 归档区：docs/archive/refactored-20260828/（v6.9.70/71 精炼：4 个遗迹模块 + research/projects 前后端）

## 数据域隔离

| 数据域 | 目录 | 写入方 | 读取方 |
|--------|------|--------|--------|
| CoPilot 核心 | `sessions/` `memory/` `tasks/` | CoPilot 核心模块 | 全部（只读） |
| 共享只读 | `knowledge/raw/` | `learning_engine` / `sync_engine` | 全部 |
| AI 管理 | `knowledge/wiki/` | `kb_*` 门面（`kb_wiki.save_wiki_page`） | 全部 |
| 研究管线 | `research_proposals/` | 管线模块 | CoPilot（只读展示） |
| Hermes 产出 | `~/Desktop/hermes_workspace/` | hermes-agent | `sync_engine`（只读拉取） |

**导入边界**：研究管线模块禁止直接导入 CoPilot 核心模块（会话、记忆、LLM 路由），LLM 统一走 `llm_gateway`。详见 `docs/ARCHITECTURE.md` §1。

## 文档维护约定

- `docs/` 只保留**权威/活跃**文档；已实现或已废弃的旧版计划与报告移入 `docs/archive/`。
- 架构细节以 `docs/ARCHITECTURE.md` 为准，规则以 `AGENTS.md` 为准，评分标准以 `memory/nsfc-standards.json` 为准。
- 脚本逐文件清单由 `scripts/README.md` 维护，本文件不重复枚举。

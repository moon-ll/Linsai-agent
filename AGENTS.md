# LinSai-CoPilot — 林赛协作引擎

> 本文件供 AI 编码代理阅读。假设读者对本项目一无所知。
> 项目语言：中文（所有文档、注释、脚本输出均为中文）
> 最后更新：2026-09-27
> 提示：完整目录结构见 `docs/PROJECT-STRUCTURE.md`，完整架构说明见 `docs/ARCHITECTURE.md`。

---

## 项目概述

**LinSai-CoPilot**（林赛协作引擎）是一个**虚拟合作者系统**——让林赛（Lin Sai）作为用户的专属 AI 协作者，1 对 1 深度协作，共同推进实际工作。

**核心比喻**：钢铁侠的贾维斯（J.A.R.V.I.S）。不是群聊里的旁观者，而是随时待命、深度参与、主动感知的个人合作者。

**当前架构定位（v7.0+，skill 驱动）**：
- **skill 层是能力单一真相源（v7.0.0 用户裁决）**：领域方法论/写作规范/评审标准沉淀在 `.hermes/skills/<name>/SKILL.md`（5 个：nsfc-writing / research-proposal / literature-reading / method-manual / quality-review），hermes agent 会话自动加载（项目本地 trusted 目录），CoPilot 侧经 `skill_loader.py` 按节裁剪注入 prompt。代码层只留流程编排 + 输出契约 + 运行时数据注入；量化参数留 `memory/nsfc-standards.json`。详见 `docs/SKILL-ARCHITECTURE.md`。
- CoPilot 是**操作台/监控层**：提供 Web 界面、会话管理、知识库、任务追踪、提案生命周期可视化和人工决策入口。
- hermes 是**执行端**：通过 7 个专业 profile 运行 agent loop，负责文献调研、缺口分析、申请书撰写、对抗优化等重脑力工作。
- 两者通过 `state_sync.py`（论文统一状态）、`memory_bridge.py`（记忆同步）、`hermes_pipeline.py`（管线派活）协同。
- 全自动链路（v6.8+）以**课题生命周期**为核心：按 4 个时段轮转推进每个 optimizing proposal，每个时段聚焦一个课题直至完成完整一轮（按章节评审 + 整体一致性评审 + 参考文献校验）。
- **知识库（v7.0.5+，方法学素材链 v7.0.7 改 ZCode）**：`wiki/methods/` 是方案"五问"素材的单一真相源；写作侧从 `kb-methods-pack.md` 取材；生产侧由 `kb_methods_backfill.py --worklist` 发射清单、ZCode 任务零 LLM 写方法卡；消费侧 `update_method_manual` 按参数溯源纪律并入手册。详见 `knowledge/README.md` §知识库每日治理流水线。

### 项目三大产出（用户可复用资产，v7.0 用户裁决 2026-09-26）

| 资产 | 位置 | 定位 |
|------|------|------|
| **课题库** | `research_proposals/` | **核心产出**。设想→优化→验收→归档的课题全生命周期产物，含申请书五模块、方法学手册、评审记录 |
| **技能库** | `.hermes/skills/`（管线）+ `skills/`（会话） | **可复用能力资产**。领域方法论/写作规范/评审标准/可复用流程的 skill 封装，可服务于其它类似项目的开发 |
| **知识库** | `knowledge/` | **经过验证的知识积累**。raw→wiki 蒸馏、方法页、图谱，同为可复用用户资产 |

- 三库关系：技能库驱动课题生产（skill 决定"怎么做"），课题产出回流知识库（归档萃取），知识库反哺新课题（文献/方法支撑）。
- 扩展原则：凡可复用的流程/操作/方法论，优先封装成 skill 再基于 skill 优化全链路，不写一次性 prompt——人工处理（用户指令/评审团）只作兜底，能力沉淀进 skill。

### 与相关项目的关系

| 项目 | 角色 | 关系 |
|------|------|------|
| **virtu-LinSai** | 人格资产生产端 | 上游。通过 190 万字自传叙事生长出林赛的完整人格（SOUL.md / SKILL.md / 林赛-perspective）。本项目**引用但不修改**其资产。 |
| **persona-discussion (Agora)** | 历史人物群聊应用 | 参考架构。Agora 是"多人会议室"，本项目是"专属办公室"。可复用其池管理/状态机思想，但交互模型完全不同。 |
| **hermes** | 本地 agent 执行引擎 | 下游/搭档。CoPilot 通过 hermes CLI 调用其 profile 完成多轮 agent loop 任务。 |
| **LinSai-CoPilot** | 虚拟合作者应用 | 本项目。消费 virtu-LinSai 人格资产，以 1v1 CoPilot 模式服务用户，并作为 hermes 的指挥台。 |

### 核心差异（为什么不是 Agora 的变体）

| 维度 | Agora | LinSai-CoPilot |
|------|-------|----------------|
| **交互模式** | 群聊 / @单独追问 | 1v1 持续对话，无旁观者 |
| **角色定位** | 历史人物旁观评论 | 当代同行并肩工作 |
| **关系深度** | 浅层、事件驱动 | 深层、长期记忆、持续学习用户偏好 |
| **主动性** | 被动响应用户提问 | 主动感知、主动提醒、主动推进 |
| **目标** | 获取多角度建议 | **一起完成具体工作** |
| **时间感** | 历史人物活在各自时代 | 林赛活在"当下"（2026 年），与用户同步时间 |
| **执行架构** | 单次 LLM 调用 | CoPilot 监控 + hermes agent loop 执行 |

---

## 核心设计决策

### D1：课题库申请人无关化（2026-10-30 用户确认）

课题库（`research_proposals/`）的产出是**申请人无关的研究方案**——聚焦课题本身的科学内容。

- **按设计排除**的章节：研究基础、工作条件、团队构成、合作矩阵细节、经费预算
  （与 `memory/nsfc-standards.json` 的 `scope_exclusion` v6.9.64 一致；该约定自 v6.9.64 起生效）。
- **统一口径**：任何组件（writer/critic/monitor/评审团/决策包/诊断/周报）**不得**将上述章节的缺失
  列为缺陷、不得提示人工注入、不得计入验收完整性判据或评分维度。
- v7.2.61 曾引入的「研究基础章人工注入提示」与 PI 档案机制（`memory/config/pi-profile/`）
  与本决策相悖，已于 v7.2.62 **彻底移除**（提示逻辑改写为设计声明、目录删除、
  已生成决策包同步更新；瓶颈诊断 2026-10-30 中相关「缺口」判定同步更正）。
- 若未来转向真实 NSFC 申报（需要申请人信息），须由用户显式发起并升级本条决策，方可启用。

---

## 技术栈

| 层级 | 技术 | 说明 |
|------|------|------|
| 运行环境 | Python 3（仅标准库） | 同 virtu-LinSai，零第三方依赖。无 `requirements.txt`、`pyproject.toml`、`package.json`、`Cargo.toml` 等构建文件。 |
| 内容格式 | Markdown（.md） | 对话记录、任务描述、记忆片段、知识库笔记。 |
| 元数据 | JSON | 会话状态、记忆索引、任务追踪、管线状态。 |
| LLM 接口 | MiniMax-M3（主） / GLM-5.2 / Kimi CLI / Claude CLI | 通过 hermes profile 管理，CoPilot 侧 `llm_router.py` / `llm_gateway.py` 自动降级。 |
| Web 服务器 | Python `http.server.ThreadingHTTPServer` | 零第三方依赖，REST API + SSE 流式输出。 |
| 前端 | 原生 HTML/CSS/JS | 零框架依赖，CSS 变量 + `data-theme` 切换深色/浅色/自动主题。 |
| 路径处理 | `pathlib.Path` | 禁止硬编码绝对路径（用户 home 下的 hermes 工作区除外，统一在 `paths.py` 中声明）。 |
| 进程锁 | `fcntl.flock`（POSIX） | macOS/Linux 跨进程锁；Windows 环境降级为无锁 + 原子写入。 |

**关键约束**：
- 所有 Python 脚本仅使用标准库，不引入第三方包。
- 敏感凭据（API Key）只存放在本地 `.env` 和 `memory/llm-config.json`，两者均已加入 `.gitignore`。

---

## 运行与构建

**无构建步骤**。Python 脚本直接运行，无编译、无打包、无依赖安装。

### 启动 Web 界面（推荐）

```bash
python3 scripts/web_server.py              # 默认端口 8080
python3 scripts/web_server.py --port 9000  # 指定端口
./scripts/launch.sh                        # 一键启动（自动打开浏览器）
```

打开 `http://localhost:8080`。

### 启动 CLI 对话

```bash
python3 scripts/copilot_engine.py --start "固体HHG实验方案设计"
python3 scripts/copilot_engine.py --continue
python3 scripts/copilot_engine.py --list
```

### 常用维护命令

```bash
python3 scripts/backup_manager.py                         # 手动备份
python3 scripts/upgrade.py --check                        # 升级检查
python3 scripts/upgrade.py --simulate
python3 scripts/upgrade.py
python3 scripts/kb_maintenance.py --weekly                # 知识库周维护
python3 scripts/kb_distill.py --dry-run                  # raw→wiki 蒸馏预览
python3 scripts/kb_distill.py --batch 5                  # 蒸馏最旧 5 篇（cron 每日 12:50）
python3 scripts/kb_linker.py --apply                     # 图谱补边（蒸馏尾部自动跑）
python3 scripts/kb_merger.py --dry-run                   # 重复页合并预览（周日限 5 对）
python3 scripts/kb_merger.py --dedup-papers --dry-run    # 论文页双世代去重预览（确定性零 LLM，周日 job 自动执行）
python3 scripts/kb_concepts_dedup.py --dry-run          # 概念页家族归并预览（确定性零 LLM）
python3 scripts/kb_taxonomy.py                          # 分类候选预览
python3 scripts/memory_reflow.py --reflow                 # 认知回流
python3 scripts/sync_engine.py                            # 同步 hermes 产出
python3 scripts/rebuild_lifecycle.py --dry-run            # 修复 lifecycle 不一致（预览）
python3 scripts/rebuild_lifecycle.py
python3 scripts/import_hermes_topics.py --dry-run         # 导入 hermes 课题（预览）
python3 scripts/import_hermes_topics.py --activate
python3 scripts/proposal_lifecycle.py --setup-cron-v2                  # 安装 v2 cron 框架（每日编排 + 修复 + per-proposal workers + 周末任务）
python3 scripts/proposal_lifecycle.py --setup-weekend                  # 单独安装/重置周末任务 cron
python3 scripts/weekend_orchestrator.py --input --dry-run              # 周末输入端 dry-run
python3 scripts/weekend_orchestrator.py --output --dry-run             # 周末输出端 dry-run
python3 scripts/weekend_orchestrator.py --reflection --dry-run         # 周末链路反思 dry-run
python3 scripts/proposal_lifecycle.py --orchestrate                    # 手动执行每日编排
python3 scripts/proposal_lifecycle.py --micro-scheduler                # 手动触发微调度器
python3 scripts/proposal_lifecycle.py --repair --dry-run               # 链路修复 dry-run
python3 scripts/lifecycle_monitor.py --dry-run                         # 健康检查（预览，不通知）
python3 scripts/orchestrator.py --dashboard                            # 总控仪表盘
python3 scripts/prompt_optimizer.py analyze                             # Prompt 优化分析
python3 scripts/prompt_optimizer.py auto                                # Prompt 自动优化（cron 入口）
python3 scripts/retrospective.py --period 7d                            # 链路复盘（7 天）
```

### 语法检查

```bash
python3 -m py_compile scripts/*.py
```

---

## 测试策略

采用**三层测试体系**：

1. **单元/核心回归测试**：`python3 scripts/self_test.py`，支持 `--module`、`--scenario`、`--persona`、`--web`、`--web-ci`。
2. **模块自检**：大量脚本支持 `--self-check`，运行 `python3 scripts/{module}.py --self-check`。
3. **E2E 集成测试**：`python3 scripts/test_e2e_learning_full.py`（需真实 Claude CLI 环境，非日常回归项）。

**当前基线（v7.2.103，2026-11-01）**：
- `--module`：**3073/3073 全量通过**（v7.2.93 锚集测试修复后首次全绿，此后连续保持；test_derived_step_timeout 于 v7.2.16 修复转绿）（v6.9.54 起测试框架加固：崩溃套件不再被静默吞掉、teardown 必然执行、进程零泄漏；v6.10.55 起账本测试污染守卫（step_usage 在测试入口拒绝记账，历史 110 行假 mock 数据已清洗）；v7.0.0 起 skill 架构测试（test_nsfc_writing_skill / test_skill_integration / test_step_usage_triage 42 用例）纳入；历史累积的功能覆盖：v6.9.1 心跳互查绑定与看板合并写；v6.9.2 cron 陈旧检测星期域感知；v6.9.3 范例注入可观测性；含生命周期 cron、对抗评审、提案 KB 同步、周末任务流水线、章节/整体评审、微调度器、轮次完成 break、derived job 优先级、prompt 优化器、看板轮次统计、stale job 回收、维度提取修复、质量门槛、MOC 去重、标签提取修复、质量天花板收敛/下降检测、维度轮换、输入端熔断、审核反馈闭环、KB 健康评分、P0 跨轮持久化、agent 分数奖惩闭环、nsfc 标准补全、cross-proposal 数据源修复、idea_review 质量门槛、停滞课题检测、智能辅助验收（v6.9.0 六件套）、评审团 panel_review（v6.10.46-51）、文献质量筛选 literature_screener（v6.10.53）、KB 双世代去重与图谱治理（v6.10.52/54，test_kb_merger_dedup））
- `--scenario`：16/16 通过
- `--persona`：38/38 通过
- `--web-ci`：见各版本 CHANGELOG（当前 1400+）（全量自动发现测试套件；Web API 虚拟用户测试覆盖所有主要 API 命名空间；v6.9.56 起套件发现含 __module__ 去重、套件间模块卫生；test_proposal_kb_sync 因跨套件模块污染风险全量跳过、单跑验证 11/11，test_optimize_v6817 跳过端到端方法、单跑 11/11——详见 CHANGELOG v6.9.56 已知限制）

**测试设计原则**：零污染（临时隔离目录运行）、零成本（不调用 LLM API）、自动发现（新增 `scripts/tests/test_*.py` 自动纳入回归）。

---

## 代码规范

### Python 脚本

- **仅使用标准库**，禁止新增 `requirements.txt` 或 `pyproject.toml`。
- 头部中文 docstring，说明用途和用法示例。
- 路径处理使用 `pathlib.Path`；`PROJECT_ROOT` 通过 `Path(__file__).parent.parent` 推导。
- JSON 文件必须 `ensure_ascii=False, indent=2`。
- 时间戳使用 UTC ISO 格式：`%Y-%m-%dT%H:%M:%SZ`。
- 输出使用中文，状态图标统一：`✓` 成功、`✗` 失败、`⚠` 警告、`○` 待处理、`◐` 进行中。
- 原子写入：`common.save_json` 使用 tempfile + fsync + `os.replace()`。
- 跨进程并发：使用 `common.file_lock("name")`（基于 `fcntl.flock`）。

### Web 前端

- **零框架依赖**：原生 HTML/CSS/JavaScript。
- **主题系统**：CSS 变量 + `data-theme` 属性切换（`light`/`dark`/`auto`）。
- **通信协议**：REST API + SSE（Server-Sent Events）流式输出，不引入 WebSocket。
- **移动端优先**：侧边栏可折叠、触摸目标 ≥ 40px、响应式断点 680px/900px。
- **无障碍**：语义化标签、键盘导航（Enter 发送、Shift+Enter 换行）。
- **主导航（v6.9.58）**：仪表盘 / 控制台 / 全链路 / 知识库 / 设置 + 工具入口（申请书工作台⚗️ / Hermes 中枢🤖——v6.8.0 曾移除入口致 55 端点不可达，v6.9.58 恢复）。全链路页含想法收件箱/周末任务面板，控制台含调度策略面板与总控入口。
- **对话式审核（v6.8.0）**：待校验课题在独立 `review-page` 分屏展示（左侧申请书 5 模块 / 右侧讨论 / 底部审核操作），审核会话结束后自动归档。
- 前端工具类前缀统一，避免内联 style；新增 CSS 类优先于内联样式。

### 会话记录

- 每个会话独立目录：`sessions/YYYYMMDD-主题/`。
- `messages.json` 单条消息格式：
  ```json
  {
    "msg_id": "msg_001",
    "role": "user",
    "content": "...",
    "timestamp": "2026-07-27T09:00:00Z",
    "mode": "co-working"
  }
  ```
- `state.json` 记录会话元信息（主题、模式、开始时间、最后活跃）。

### 变更记录

- 所有修改在 `CHANGELOG.md` 中记录。
- 格式：
  ```markdown
  ## vX.Y.Z - YYYY-MM-DD 简短描述
  - 修改内容
  - 验证结果
  ```

---

## 架构说明（摘要）

模块与数据域、API、协作关系、生命周期、总控层、控制台等详细内容已拆分至 `docs/ARCHITECTURE.md`，本节仅保留摘要。AI 编码代理在涉及架构细节时应优先查阅该文件。

### 模块分类与导入边界

模块分为 **CoPilot 核心**、**研究管线**、**共享基础设施**、**知识库引擎**、**Web 路由 Mixin** 五类；另有 **skill 资产层**（`.hermes/skills/` 5 个 SKILL.md，v7.0.0 起由 `skill_loader.py` 统一加载，非 Python 模块故不入导入边界体系）。核心模块与研究管线模块互相隔离，仅共享基础设施可双向导入；研究管线禁止直接导入会话、记忆、LLM 路由等核心模块，LLM 统一走 `llm_gateway`。详见 `docs/ARCHITECTURE.md` §1。

### 数据域隔离

- CoPilot 核心数据域：`sessions/`、`memory/`、`tasks/`。
- 共享只读域：`knowledge/`（管线只读，写须通过 `learning_engine`）。
- 研究管线独立域：`research_proposals/`（含 drafts/optimizing/pending_review/archived 及每个 proposal 的 00-05 阶段产物）。

详见 `docs/ARCHITECTURE.md` §2。

### Web API 命名空间

Web 服务器以 Mixin 聚合 12 个路由模块，命名空间按功能归属分为 CoPilot 核心（sessions/tasks/knowledge/skills/learning/projects/research/hermes/lifecycle/orchestrator/console/settings）与研究管线（pipeline）。详见 `docs/ARCHITECTURE.md` §3。

### hermes 协作架构

由 `linsai`、`pipeline-runner`、`researcher`、`analyst`、`writer`、`critic`、`reviewer` 7 个 profile 组成。关键协作文件包括 `state_sync.py`（论文状态总线）、`memory_bridge.py`（记忆同步）、`hermes_pipeline.py`（六阶段派活）、`proposal_lifecycle/` 包（四阶段生命周期，薄 shim `proposal_lifecycle.py` 保留 CLI）、`adversarial/` 包（对抗奖惩，薄 shim `adversarial_governance.py` 保留导入）、`weekend_pipeline/` 包（周末输入/输出/反思小任务流水线）、`skill_loader.py`（v7.0.0 统一 skill 加载器：读 `.hermes/skills/` 按节裁剪，含管线六阶段→skill 静态绑定表 `PIPELINE_STAGE_SKILLS`，fail-open + 缓存；消费方 v7.0.4 起为七处——optimize/executor/hermes_pipeline/idea_generator + monitor/panel_review/kb_distill）。详见 `docs/ARCHITECTURE.md` §4 与 `docs/SKILL-ARCHITECTURE.md`。

**周末流水线执行语义（v6.9.18 输入链路治理；v6.9.98/v6.10.0 job 集演化后 7 job）**：input 阶段 7 job——collect（方向词表过滤跨领域论文 + 运维简报识别，`scope-terms.json` 可手工编辑）→ deep_digest（v6.9.98 结构化深读取代旧 summarize 浅摘要，单轮 10 篇全文输入）→ cluster_assign（增量归簇，零 LLM，中文 2-gram + 关键词 overlap，簇 ID uuid 防碰撞，3 篇起簇，`clusters.py` 注册表持久化 `memory/weekend-input/clusters.json`，成员字段 `member_source_ids`）→ cluster_distill（簇内提炼知识卡，周限 8 簇，标记 distilled_by=llm/fallback）→ topic_match（簇 vs 全阶段课题路由：Jaccard 预筛 + LLM 仲裁；new 动作四重门槛——成员 ≥3 + LLM 知识卡 + 方向相关 + 与现有课题相似度 <0.50，周配额 2，不达标路由 defer 继续积累）→ methods_settle（v6.10.0 方法学专题沉淀——deep_digest 的 method_leads 归组入库）→ compose（路由落地：new 注册 + 立项决策包进 human_queue activate 人工队列 / merge 融合（同目标簇连通分组，主簇注入知识卡、其余只挂信息源）+ 信息源挂载用簇内 member_summaries 跨周可用 / expansion 挂载 `02_literature/supplementary-sources-{date}.json`；孤儿文献直连挂载课题 supplementary）。聚类防冗余：单篇不成簇、3 篇起簇、新簇与已有簇（含 linked/closed）查重、orphan 42 天超龄清理、open 簇 4 周无更新自动 closed。源甄别：已蒸馏论文（wiki/papers 有同 arxiv_id 页）排除，tier 分层 paper=1/briefing=2/capture=3/note=3。job 模板可声明 `artifact` 产物路径（`{date}` 按 job 自身 finished_at 格式化），`_verify_artifacts` 三阶段通用地校验"done 必有产物"，缺失级联重置自愈；handler 注册 key 为 `(stage, step)` 二元组；`run_stage` 按 per-job 粒度持锁（stage cron 与 20 分钟 worker 在 job 间隙协作推进），`run_next` 非阻塞抢锁、锁忙温和退出（skipped=lock_busy）、执行后补阶段终态汇总；dry-run 零落盘（预览不留假 done，scope 词表生成同样不落盘）；`processed_sources` 随 sync 滚动裁剪（保留 28 天）；废弃 job（含 `input_summarize_new_papers`，v6.9.98 由 deep_digest 取代）由 `DEPRECATED_INPUT_JOBS` 清单在 sync 时清理 state 残留。

### 提案生命周期

四阶段：`drafts → optimizing → pending_review → archived`。v6.8+ 将申请书拆为 5 模块：立项依据（rationale）、研究内容（content）、研究方案含特色创新与预期成果（scheme）、整篇一致性审查（full_review）、参考文献校验（references）。**v7.3.0（用户裁决 2026-11-02）新增第六评审模块 method_manual（方法手册开工就绪度）**：手册的详细程度与完整度决定课题能否正式开工——评审模块全集 `REVIEW_SECTION_KEYS` 为 6（申请书正文 5 + 手册，手册产物在 `03_method/method-manual.md` 不进 sections/），2 维口径 manual_2d（readiness/rigor）+ L0-L4 就绪度分级（标准沉淀 `method-manual` skill 四节），过线 = 分 ≥0.85 且无 critical/high 缺口且 L≥3；手册未过线时预审封顶 attention、一键采纳禁用、逃生阀晋级带显式警告。一轮完整优化依次执行：① 三章节并行撰写/评审 → ② 整篇一致性修订 → ③ 参考文献校验/补充 → ③b 方法手册就绪度评审/缺口驱动升级 → ④ monitor meta-review。v6.9.87 起（用户裁决 09-03）改为**不间断轮转**：工作日仅 13:00-18:00 高峰空闲，其余 19 小时连续派发（`memory/config/schedules/focus-slots.json`，删除即回退 4 时段默认 00:30-03:30 / 04:00-08:00 / 08:30-12:30 / 18:30-22:30）；窗口内按"完成一轮强制切换"轮转课题，跨窗边界各触发一次队列轮换，未完成轮次下次聚焦继续。v6.8.1 新增：失败任务自动重试（attempts < 3）、跨周轮转内容感知（`last_proposal_id` 校准）、系统看板文件（`memory/system-kanban.json`）、每轮优化报告（`05_review/optimization-report-round-N.md`）、**任务系统集成**（微调度器自动同步生命周期状态到 `task_manager`，每个 proposal 轮次自动创建/更新 task，支持 `--sync-lifecycle-tasks` / `--sync-lifecycle-history` CLI 命令和 `POST /api/lifecycle/sync-tasks` / `sync-task-history` Web API）。周末暂停 worker，集中执行输入端（研究设想发现）、输出端（归档知识萃取）与链路反思任务。v6.7.5+ 改为每个 optimizing proposal 一个独立 worker cron；v6.7.6+ 引入 monitor meta-review 与 agent 分数奖惩；v6.7.7+ 增加输入端 `idea_generator`、输出端 `knowledge_output` 与周末模式，并将 `proposal_lifecycle.py` 拆分为 `proposal_lifecycle/` 包。详见 `docs/ARCHITECTURE.md` §5。

### 林赛总控层（v6.7+）

在 hermes 之上新增监控/调优/失败分析/链路成长层，由 `orchestrator.py` 统一入口，整合 `profile_health.py`（profile 健康）、`failure_analyzer.py`（失败模式聚类）、`strategy_optimizer.py`（调度策略建议）。策略仅输出建议，人工确认后写入 `tuning-log.json`。详见 `docs/ARCHITECTURE.md` §6。

### 林赛控制台与设置中心（v6.7.7）

面向用户的统一操作界面：`web_routes_system.py` 提供 `/api/console/*`（流水线/Agent/告警），`web_routes_settings.py` 提供 `/api/settings/*`（7 类配置读写与变更预览）。前端对应 `web/js/console.js` 与 `web/js/settings_center.js`，支持一键触发 repair/orchestrate/optimize/clear-alert。详见 `docs/ARCHITECTURE.md` §8。

### 辅助链路（v6.8.3+）

保障全链路稳定运转的四条辅助链路：

- **健康检查**：`lifecycle_monitor.py`（每小时 cron `lc-hourly-monitor`）检测 cron 缺失/重复/漂移、卡住课题、连续失败、零进展、API 限流，异常去重后飞书通知，cron 异常自动修复；cron 拓扑以 `lifecycle/cron_manifest.py` 为单一真相源（21 个固定 cron 清单 + `validate_cron_topology()` 对账），monitor 启动时清理过期告警缓存条目；`profile_health.py` 计算 7 个 hermes profile 的健康度（单次失败标 degraded，连续 2 次失败才标 blocked）；`failure_analyzer.py` 从日志聚类 8 种失败模式。
- **看板系统**：`memory/system-kanban.json` 由微调度器（主写）和 `lifecycle_monitor`（合并写）协同维护，包含当前时段/聚焦课题/job 进度/执行历史/任务同步统计，前端通过 `/api/console/flow` 展示。
- **定期修复**：`lc-repair` cron 每 6 小时执行 `orchestrator.run_repair()`，（v6.9.19 周末模式含阶段超期补跑：入口 cron 窗口已过且本周末零活动的阶段自动补 sync 交 worker 推进），重置 stuck running（阈值 1800s）、重试 failed job（最多 3 次）、补齐缺失 worker、清理旧轮次 job（删除前归档至 `research_proposals/_lifecycle_archive.json`，上限 5000 条）；双上限终态 job（attempts≥3 且 repair_attempts≥3）finished 超 24h 后自动解锁重跑一次（`should_auto_unlock`，每 job 限 1 次，`auto_unlock_count` 计数）；error_history 保存时裁剪至 10 条（`trim_error_history`）；微调度器在每次执行前无条件清理 stale job。
- **自成长**：`strategy_optimizer.py` 基于 7 天历史给出调度参数建议（仅建议）；`prompt_optimizer.py`（每日 14:00 cron `lc-prompt-optimize`）从 debug journal/agent scores/failure patterns 生成 prompt 修改建议并自动应用（备份原文件）；`retrospective.py`（每周一 15:00 cron `lc-retrospective`）综合 5 个数据源生成结构化复盘报告。
- **自检测/自成长增强（v6.8.16-v6.8.17）**：① 质量天花板检测（连续 3 轮 ≥0.80 且提升 <2% → 自动晋级 pending_review；连续 3 轮下降 → 暂停）② 停滞课题检测（48h 无进展 → stalled 告警）③ KB 笔记覆盖率检测（sync_all 中实时统计）④ 对抗评审维度轮换（连续 3 轮原地踏步 → 自动切换最弱维度）⑤ 输入端熔断（连续 2 周 ideas=0 → input_pipeline_broken 告警）⑥ 人工审核反馈闭环（审核对话意见自动提取 → critic prompt 注入，避免重蹈覆辙）⑦ KB 健康评分（每周反思时计算覆盖率/新鲜度/连通度）⑧ 研究趋势雷达（sync_all 中分析关键词频率趋势）⑨ Cross-proposal 范例注入（高分课题 ≥0.70 的段落注入低分课题 <0.75 的 writer prompt）。
- **研究设想质量门槛（v6.8.26）**：⑩ idea_review 前置评审（round 1 的 job 链最前端，researcher 对 `00_research_idea.md` 做独立评审，分数 ≥0.70 才允许进入优化；未达标 writer 修复后重审，最多 3 轮）⑪ 结构性缺陷退回（monitor 检测 content/scheme 文件级重复或模块空置 → 设置 `idea_review_required` 标志 → 下一轮自动退回研究设想评审）。
- **多源学术检索（v6.8.42-v6.8.45）**：`external_fetcher.py` 新增 OpenAlex/Semantic Scholar/PubMed/Crossref 检索源与 `search_academic()` 聚合（DOI/arXiv ID/标题三级去重，任一源失败自动降级）；无 key 匿名模式日均 20-50 次检索足够（OpenAlex 无 key 约 100 次/天 + 24h 缓存）。`literature_service` 支持无 arXiv ID 的期刊论文以 DOI 入库（`{year}-doi-{slug}-{title}.md`）；references 校验步骤在 hermes 检索后叠加多源补充，hermes 无结果时多源自动接管。
- **API 故障防线（v6.8.46-v6.8.48）**：`_run_hermes` 对 returncode=0 的输出做 API 错误特征检测（429/配额耗尽/余额不足等 10 种），命中即 success=False，防止 MiniMax Token Plan 耗尽期错误文本被解析成伪分数（实测案例：0.81→0.18 污染）；monitor 解析失败（0.0 非真实分）跳过奖惩不误扣；`_extract_dimension_scores` 对 <300 字符短输出不产生分数。
- **知识库每日治理（v6.8.51 + v6.9.5 + v6.9.6）**：`lc-kb-sync` cron（每日 12:40）执行 `kb_auto_sync.py`（多端同步 + 索引/图谱无条件重建）与 `growth_engine.py --apply`（生长阶段晋升）；`lc-kb-distill` cron（每日 12:50 主档 + 周日 20:00 补档）执行 `kb_distill.py --auto` 批量 raw→wiki 蒸馏（最旧优先，自适应档位；v6.9.75 起分层蒸馏：has_fulltext 全文级五要素精读 digest_level=fulltext / 无全文摘要级 digest_level=abstract，deep_read_pipeline 负责 PDF 抓取与全文标记，`pending_distill_list` 清单口径与告警同源、排除 `raw/pdfs/_text_cache/`，产物强制注入纯文件名 `source_raw`，单篇失败跳过不中断批次）——此前 `distill_raw_to_wiki`/`save_distilled_wiki` 接口存在但无流水线生产者，351 项积压零消化，本 cron 补上编排缺失；蒸馏尾部追加 `kb_linker.py --apply`（关键词匹配补 related 边，零 LLM，幂等），治理 graph_connectivity（实测 0.45→0.70）。周日反思阶段（v6.9.6）新增 `reflection_kb_deep_health`（kb_health_weekend 重复概念检测 + derived>30d 降级 + 图谱孤儿清理 + kb_taxonomy 候选提示）与 `reflection_kb_merge_duplicates`（`kb_merger.py` 重复页合并执行器：LLM 融合正文失败降级附录并置、related/tags 边迁移、被并页转重定向 stub，周限 5 对）；`kb_taxonomy.py` 按 tags 频率聚类重建分类体系（clean_tag 清洗 + min_freq=5 + 上限 12，apply 后自动刷新 matched_paths，实测 coverage 0.23→0.70）。写入统一走 `kb_wiki` 门面（防双 frontmatter 污染）；索引格式 v2（扁平 chunk + 整型倒排 + 2-gram，157MB→20MB，两段式检索 + 进程内缓存）；简报同步兼容 `research_briefing_*`/`daily_memory_*` 双命名；`health_sensor` 新增 KB 四类告警（索引停更/生长断流/蒸馏积压/图谱失连）。详见 `docs/ARCHITECTURE.md` 知识库数据流转章节。
- **智能辅助验收与异常自愈（v6.9.0）**：人机分工实测为"执行/修复/治理全自动，仅 3 法定节点（立项激活、验收、策略 apply）+ 2 异常恢复需人"。本层让验收智能辅助、异常自动恢复、等人事项集中可视：① 验收决策包 `review_dossier.py`（pending_review 晋级时自动生成规则预审三档 approve_lean/attention/reject_lean + diff 摘要，审核会话自动注入节选，`POST /api/lifecycle/{id}/review-adopt` 守卫链通过后一键采纳归档，审计 `adopted_via="one_click"`；门槛 REJECT_SCORE_GATE=0.75 与自动晋级线 0.9 分离）② 负反馈 24h 冷却自愈（`should_auto_clear_negative_feedback`，每课题至多 1 次，清除同时降级 `idea_review_required=True`；冷却中不入人工队列降噪）③ 质量退化自动回退（两连降且距最佳 >0.03 → `perform_auto_rollback` 恢复最佳轮次草稿，原稿存 `-pre-rollback.md`，每课题至多 1 次）④ 立项决策包（`idea_generator.recommend_activation` 三档 hold/merge/activate + 可行性启发式，注册时写 `00_idea-dossier.md`）⑤ 策略分级自动应用（白名单 stagger_seconds/score_threshold，单向规则（threshold 只升不降）+ 7 天去重 + 单次上限 2 项 + `confirmed_by="auto:low-risk"`，周复盘后自动应用）⑥ 待人工队列 `human_queue.py`（聚合验收/立项/负反馈三类等人事项，超 72h 催办告警按天数桶去重，持久化 `memory/human-queue.json`，控制台右栏面板 + `GET /api/console/human-queue`）。
- **评审团深度修改模式（v6.10.46-51）**：`panel_review.py` 三角色独立评审（researcher/critic/reviewer 互不锚定）→ writer 一次性深度修改 → critic 只验清单收尾，通过则清 panel 标志恢复自动循环；产物缓存（429 中断重试不重复消耗）；hermes 429 时 llm_gateway 降级链（panel→kimi/claude/glm）。v6.10.14 起平台期课题（0.70-0.85 主平台带）自动进评审团队列。v6.10.50 归档语义修正（用户裁决）：archived 仅收人工审查通过课题，被否设想移 `rejected_ideas` 台账 + `_rejected-ideas/` 目录。v7.2.77-79 skill 化对齐三部曲（用户裁决）：① 双通道收敛——脚本 agent 编排定为无人值守正轨（cron `lc-panel-review` 每日 10:00），引擎亲审降为会话人工模式，quality-review skill 五节改双通道声明；② 编排契约沉淀——三角色职责/findings 输出契约（六节）、writer 修改纪律（含引用三源对照零容忍红线/口径表一致/异源纪律）/verify 核销表判定（七节）沉淀进 skill，脚本只留流程编排；③ 机制接入——writer 落盘钩子三环（draft 同步/口径落盘校验注入 verify 复核靶子/超长句自检门触发仅修句补丁，堵住深度修改绕过 executor 七环钩子的旁路）、口径表注入三角色、自动晋级守卫加锚集 pairwise 联动（anchor_stronger 挂起转人工）、findings 聚合去重（critical/high 置顶）与 verify 结构化判定（fail-open 全程）。v7.2.97 执行者插拔落地（用户裁决）：执行器经 `memory/config/panel-executor.json` 可插拔——`"engine"`（默认）= 任务包发射器（不调 LLM、不改文件，产出 `06_panel/panel-task-package.md` 自包含任务书，任何 agent 入口按包 + skill 契约亲审；cron `--run-all` 因此幂等零撞车零 token）、`"hermes"`（显式 opt-in）= 无人值守托底；执行者完成后 `--adopt-engine PID` 标准收尾（解析 verify 核销表清账 → 锚集守卫 → 晋级 pending_review + 否决窗口，`--settle-all` 兜底）。v7.2.96 并发防护（v7.2.82 撞车挂账清偿）：`run_panel` 双层互斥——per-proposal 非阻塞 flock（`panel-<pid>`，锁忙返回 skipped=lock_busy）+ `06_panel/claim.json` 在场声明（手工会话经 `--claim/--release` 报备，TTL 6h 防僵尸）；v7.2.103 验收预判与数据陈旧度：quality-review skill 第八节（决策包数据源时序审计→文本级核验→联网三源核实→分级判定），决策包生成时 monitor 末条早于课题 updated_at 即降级 reject_lean 为 attention 并标注陈旧（test_auto_acceptance 用例 11）。
- **文献质量筛选器（v6.10.53）**：`literature_screener.py` 零 LLM 成本五维组合评分（相关性/重要性/可参考性/时效/笔记厚度）分 A/B/C/D 四档；D 档经三轮收严甄别（老经典豁免/被引用豁免/厚笔记豁免）后隔离；A 档中被引用页按 combo 降序分批升级。
- **全链调用计量账本（v6.10.55）**：`step_usage` 记录每次 LLM/hermes 调用（llm_router 含 provider 级 429 落账 + hermes agent profile 主模型归因），JSONL 月分片 `memory/usage/step-usage-YYYY-MM.jsonl`，CLI `--summary`/`--tail`；测试入口（test_*/self_test）拒绝记账防污染。
- **知识库图谱治理（v6.10.52/54）**：图谱全量重建两遍式端点校验（悬空 related 引用丢弃并计数、aliases.json 别名归一、merged_into stub 不占节点）——治理前 47.2% 边端点不存在、连通性指标失真到 1.68；`kb_merger` 论文页双世代确定性去重（arxiv_id 文件名分组，slug 代为主，附录并置零 LLM，全库引用改写），挂入周日反思 job 前置执行，持续消化蒸馏新产出与既有 slug 页的并存重复。
- **方法学整理专链（v7.0.5）**：打通"阅读 → 方法卡 → 方案"素材链——`literature-reading` skill 五节新增"方法学整理"（方法卡四要素：原理/参数表·数值含单位与出处/适用边界/代表作）；`kb_distill` 注入方法密度高的论文按卡写研究方法节；`update_method_manual` 检索方法页按参数溯源纪律并入课题手册；`method-manual` skill 一节第 6 条外部方法吸收纪律。手册成为方案细节与文献方法素材的汇合点。
- **方法学升级三件套（v7.0.6）**：① `kb_methods_governance.py` 专题治理（11 个乱码命名页修正、2 组变体重叠合并 stub 重定向）；② `kb_methods_backfill.py` 存量回补（v7.0.6 上线时 LLM 路径 + v7.0.7 改 ZCode 零 LLM 路径）；③ `kb_methods_pack.py` 课题素材包（按 00 号设想关键词聚合 KB 方法页 + 带卡论文页，生成 `03_method/kb-methods-pack.md`，9/10 课题已生成）。`kb_health` 新增 `methods_card_coverage` 指标（方法参数卡率 + papers 渗透率），cron 双时段各 30 篇。
- **方法学升级零 LLM 改 ZCode（v7.0.7 用户裁决）**：纠偏"知识库升级任务应由 ZCode 执行"——`kb_methods_backfill.py` 剥离 LLM 提取路径与 `--batch`，新增 `--worklist N`（发射待处理清单，ZCode 任务消费），cron 撤除（`lc-kb-methods-backfill-am/pm`）；`kb_distill` 蒸馏链路本身用 LLM 属既有设计不在纠正范围。顺手修复 tagged 卡死缺陷（`_has_method_card` 改"卡片+标记同时存在"，66 页有标记无卡片误判 done 修正后回归工作清单）。
- **方法卡全库回补 + 每日阅读方法页（v7.1.0 用户裁决）**：`kb_methods_backfill.scan_pages` 加 `has_method_section/fulltext_path/raw_stem` 字段；`emit_worklist` 加 `priority_hint`（inline/fulltext/inline-and-merge）+ `source`（priority/all/daily/distill/state-pending）字段；新增 `append_to_worklist()` 函数（保留已有 targets、按 source 追加去重、不刷 emitted_at）；CLI 新增 `--all-pages`/`--append`/`--source`。`kb_distill.distill_one` 蒸馏完成调用 `append_to_worklist(wiki_stem, source='distill')` 让 ZCode 立即补方法卡（失败仅 warning 不阻塞）。`deep_read_pipeline` 新增 `append_today_to_methods_worklist()`（score_agent≥8 ∪ 用户清单）和 `--emit-today`/`--emit-pages` CLI，hermes 每日深读 cron 完成即可调用。一次性发射全量 worklist：**1087 页**（985 inline + 95 inline-and-merge + 7 fulltext），建议 ZCode 每日 30-50 页节奏 2-3 周消化。
- **知识库综合整理（v7.1.2 用户裁决）**：① `kb_methods_backfill._append_method_card` 防御 bug（孤 marker 残留，旧版仅按 METHOD_CARD_HEADING+BACKFILL_MARKER 完整对匹配，新版放宽到 `\n<|\n## |\Z` 覆盖 marker 前是"## 来源/wikilinks"情形，加 tempfile 自检）；② 低质量方法卡治理（22 → 0：手工撰写 10 张涵盖 TaAs/Lewenstein/Fermi polaron/MoS₂ 隧穿/3D TI HHG 等，清理 10 张纯空壳，启发式误判回滚 4 张）；③ 双世代去重 `kb_merger.py --dedup-papers` 实际合并 27 对（slug 代为主，附录并置零 LLM）。当前状态：含方法卡 165（7.6%）、真低质量 0、台账 166 条（156 ok + 10 no_method）。
- **知识库失衡治理（v7.1.3 用户裁决）**：① 低质量页清理——concept 15 张零反向引用页直接删除，3 张高频引用页（RABBITT 446 次等）保留待 ZCode 任务重写；method 12 张低质量页删除；② 流水线质量门控 `kb_wiki.save_wiki_page()` 加 v7.1.3 门控（body ≥ 200 字 + ≥ 2 个实质二级标题 + ≥ 1 个 [[link]] + tags 非空，仅针对新建 concepts/methods；豁免 meta['quality_gate_skip']=True）；`tool_engine.py` 同步加门控；③ 概念池扩充——手工撰写 30 张高质量 concept（贝里联络/Chern数/拓扑边缘态/Wannier函数/GW近似等覆盖核心物理学）；④ `_format_method_card` 加"林赛理解"节，与 concept 页对齐。当前状态：concept 36→66（+30）、method 62→50（-12）、测试 1954/1954 全绿。
- **编译质量 P0 修复（v7.1.4 用户裁决）**：① `has_fulltext` 字段回填（0.1% → 82.9%，按 arxiv_id 匹配 raw/pdfs/<filename>.pdf）；② `source_raw` 字段回填（65.3% → 94.2% 字段非空，0.4% → 99.4% 路径匹配）；③ 零要素页分类清理——825 张分四类：527 张 merged_into 重定向（保留，v7.1.0 双世代产物）+ 291 张深读笔记（保留，"林赛理解/核心要点"结构）+ 1 张 MOC（保留）+ **6 张真空 / 早期产物清理**（备份到 trash）。当前：论文页 2158、五要素齐全 61.0%（宽松判定）+ 深读笔记 13.5% + merged_into 24.4%。
- **蒸馏率提升 + 模板统一（v7.1.5 用户裁决）**：① 五要素模板统一——179 张论文页 708 行标题行从旧版 `## 研究问题` 升级到 v7.0.5 标准 `## 研究问题（Research Question）`；行首 ## 锚定 + 每页首次匹配避免合并自区块误判；② 蒸馏器提速 50%——AUTO_BATCH_TIERS：`>300→30 篇/天`（之前 20）、`>150→15 篇/天`（之前 10）；③ 新增凌晨 02:50 蒸馏档 `lc-kb-distill-night`，与 12:50/18:50/周日20:00 形成 4 时段蒸馏节奏；`cron_manifest.py` + `framework.py` 同步注册；测试 `test_mechanism_hardening.py` 硬编码同步（20→30，10→15）、`test_monitor_cron_stale.py` `_full_set` 补 `lc-kb-distill-night` 防 monitor 拓扑对账误报。当前：论文页 2154、全 v7.0.5 标准 18.8% + 零深读笔记 / merged_into / MOC 等其它结构 99.4%、蒸馏率 47.9%（686 篇待蒸馏）。
- **待办收尾（v7.1.6 用户裁决）**：① `aliases` 字段回填——756 张 arxiv_id 命名论文页（含 PDF stem 双名）+ 166 张 DOI/期刊命名论文页共 **922 张** → 覆盖率 0% → **42.8%**；② 5 篇幽灵论文页修复（2606.27963/2507.10252/2507.10206/2606.28809/2603.01427）——采集器误把 wiki stem 写入 source_raw 字段（自指 bug），清空 source_raw + 备注"raw/papers 不存在此论文"——保留页面内容，溯源链修复；③ `auto_grown` + `review_status` 字段补全——批量回填 1935 张：所有论文页 `auto_grown=true` + `review_status=pending`；merged_into/MOC 标记 `review_status=approved` → 覆盖率 10.2% → **100%**；④ 蒸馏率验证——修正后按 wiki `source_raw` 字段反查 raw/papers 真实蒸馏率 **93.6%**（1232/1316），远超 80% 目标，剩余 84 篇 arxiv_id 命名 raw 由 3 档 cron（02:50/12:50/18:50）按 90 篇/天节奏自动消化。当前：wiki/papers 2154，含 aliases 922（42.8%）、auto_grown/review_status 100%、has_fulltext=true 82.9%、source_raw 路径匹配 99.9%。
- **概念页家族归并（v7.2.15 用户裁决）**：v7.2.12 概念补全工作清单被 ZCode 逐字消费未做别名归并，产生约 10 组「中文名__英文名」重复家族。`kb_concepts_dedup.py` 零 LLM 确定性归并——`_family_key` 家族分组（`__` 切分 + 拉丁尾巴剥离 + 前缀匹配）、正文厚度选主、变体转 stub（frontmatter `merged_into`）、≥80 字实质正文「## 合并自」并入主页、变体名注册 `knowledge/aliases.json`、幂等可重放；`--emit-revision` 把剩余薄页（<200 字或空 tags）发射 `memory/concepts-revision-worklist.json` 交 ZCode 按质量门标准修订。实测归并 7 家族、8 薄页进修订清单，回归 2188/2193（5 失败为预存在基线）。
- **知识库巡检移交三缺口（v7.2.16 用户裁决）**：① 概念回补发射器净化——`kb_concepts_backfill.py` 加 `_is_noise_concept()` 七类确定性剔除（人名启发式/深读标题/arXiv ID/NSFC 标签/中英论文标题特征/公式符号）+ `CONCEPT_SYNONYMS` 同义词归一表（频次累计到规范名），150 项在途清单重发射为全干净版本（此前含 Corkum 64× 等人名噪音）；② 方法卡台账漂移重开——`kb_methods_backfill.py` 加 `_skip_by_ledger()`，no_method 页方法节到位后重新入选（素材随蒸馏/深读增长的状态漂移，v7.0.7 tagged 卡死的变体），5 页 A 级重开；③ MOC 7 页零 LLM 刷新。顺手根治 `test_derived_step_timeout` flaky（minimax 直调成功时 update_vision 走 v6.10.55 直调快路径绕过 hermes mock，setup 屏蔽 `executor.llm_router` 聚焦 hermes 路径）。回归 2202/2207（5 失败预存在）。
- **自优化三链修复（v7.2.18 用户裁决「1-2-3」）**：① 调度连续轮转——`micro_scheduler._continuous_rotate_after_round()` 完成一轮即快照对齐+移队尾+指向队头（替代 v6.8.20 slot_done 空转：4 时段短窗设计在不间断长窗下代价放大，10-07 实证 00:20 完成后空转 12.7h、5 课题饿 48h+；且 slot_done 短路在 v6.9.90 窗口内切换之前 return 机制冲突），达标分支同改，机时止损约 10h/天；② 策略优化器数据源断链修复——`_analyze_recent_activity` 旧正则解析 v6.7 时代日志格式全失配致活动恒零、建议恒等于现状两月，改优先读 step_usage JSONL 账本（实测恢复 7 天 541 调用/日均 77.3/成功率 96.7%），修规则 4/5「0.9→0.9」空建议；③ 评分锚定改革——rigor 档位清单化（五项核查：数值链一致/指标定义可操作/文献支撑真实/逻辑闭环/模块自洽，按过项数定档全过 0.90+），SKILL.md 加「分数锚点校准纪律」（先数档再打分、0.90+ 锚=亲审通过质量、禁 0.75 折中摇摆、意见映射清单编号），critic prompt 内联五项清单；根因是 rigor 连续占最弱维度 71%（169/237）而亲审复评 0.89-0.91 证明锚偏。诊断更正：复盘（迁周日反思链）与 agent 奖惩实际在跑。回归 2209/2214（5 失败预存在）。
- **质量瓶颈三对策（v7.2.19 用户裁决「执行」）**：瓶颈诊断——rigor 全维度最低 0.688、moire 五遍 rigor 卡点 20→29 次反馈注入无效，根因在生成端 writer「改一崩二」（跨章机制表述互斥/引用凭记忆杜撰/超长句修复回弹）。① 口径表泛化——`params_registry` 从数值扩展到「数值+机制表述」双类（canonical 允许整句规范表述，stale_patterns 匹配禁用旧表述，注入块措辞同步），播种 mos2 实锤 4 条（失谐区间/Heide 机制/构型对比/k→5 复算）；② references 轮引用强制对照——writer prompt 注入零容忍红线（逐字段对照检索池三源誊写：lit-gap/candidates.bib/reading-notes，池中无记录不得写入，违反按 rigor 清单③ critical）；③ writer 写后自检门——落盘钩子链第四环，超长句较写前回弹或 ceiling<0.7 触发一次「仅修句」补丁会话（600s，红线禁改技术内容），fail-open 不阻塞。回归 2209/2214 零回归，test_params_registry 24/24。

---

## 安全与隐私

- **无敏感凭据入仓**：API Key 只存于本地 `.env` 和 `memory/llm-config.json`，均已加入 `.gitignore`。
- **本地优先**：所有数据（会话、记忆、任务、论文池、提案）仅存于本地文件系统，不上传云端。
- **用户数据边界**：`references/` 目录默认只读；知识库 `raw/` 保留原貌。
- **路径遍历防护**：所有 Web 路由和文件操作使用安全校验（`_safe_join`、`_validate_proposal_id`、禁止 `..`）。
- **并发安全**：关键数据读写使用 `common.file_lock`（POSIX `fcntl.flock`）+ 原子写入。
- **XSS 防护**：前端使用 `escapeHtml` / `escapeAttr` 输出用户可控内容；事件处理避免内联 `onclick` 传递未转义参数。
- **命令执行白名单**：`tool_engine.run_command` 仅允许白名单命令前缀，禁止任意 shell。
- **记忆隔离**：不同用户（如有）的记忆完全隔离，不共享。

---

## 版本与升级

### 版本号规范

- **版本号来源**：`VERSION` 文件为唯一真相源（当前 `7.0.1`）。
- **格式**：`MAJOR.MINOR.PATCH`
  - `MAJOR`：不兼容的数据结构变更（需迁移脚本）或架构级迁移（v7.0.0：prompt 驱动 → skill 驱动）
  - `MINOR`：新增功能（向后兼容）
  - `PATCH`：缺陷修复、文档更新、性能优化
- **版本线纪律（v7.0.1 确立）**：MAJOR 发布后沿新主线递增，**不得回退旧 minor 线**——2026-09-26 曾出现 v7.0.0 之后又提交 v6.10.55 的倒退（CHANGELOG 顺序正常但版本号违背单调性）。提交前以 CHANGELOG 最新条目为对账基准，新版本号必须严格大于全部历史条目。
- **版本号领取协议（v7.2.103 确立，2026-11-01 三次并行撞号的流程性修复）**：多 agent 并行写入时，写 CHANGELOG 条目前必须先 `grep -E '^## v' CHANGELOG.md | head -3` 查看最新已占号，取严格更大号；提交前跑 `python3 -m unittest scripts.tests.test_version_monotonic` （唯一性 + VERSION 与最新条目一致两断言）作守门兜底；撞号后处理：后到者重编号为更大号，不删改他人条目（v7.2.99/102 两次实践）。

### Git 管理策略

- 用户数据（`sessions/`、`memory/`、`tasks/`、`references/`）已被 `.gitignore` 排除，不会意外提交。
- **PDF 全文资产不入 git（v7.0.2 用户裁决）**：`knowledge/raw/pdfs/`（PDF 原文 + `_text_cache/` 抽取文本）已移出 git 跟踪（本地保留，备份由 `backup_manager` 每日 knowledge 全量 zip 覆盖）。git 仓库不再随深度阅读 PDF 增长；历史提交中的旧 PDF blob 仍在 `.git` 中（约 3.3GB），如需瘦身须历史重写（危险操作，须先全量备份并经用户明示授权）。
- 每次功能迭代一个 commit，消息格式：`vX.Y.Z - 简短描述`。
- 重要变更同步更新 `CHANGELOG.md`。

### 数据安全原则

| 原则 | 说明 |
|------|------|
| **用户数据无价** | 对话记录、记忆、任务一旦丢失不可重建 |
| **备份优先** | 任何更新操作前必须先备份 |
| **恢复可验证** | 备份包必须能完整恢复 |
| **升级可回滚** | 升级失败时能一键回到之前状态 |
| **产出即资产** | AI 生成的代码、文档、设计、数据均属用户资产，不得擅自处置 |

### Git 操作红线（v6.8.16 新增）

以下操作**永久禁止**在用户工作区直接执行：

| 禁止操作 | 原因 | 替代方案 |
|----------|------|----------|
| `git stash` + `git stash drop` | 临时移除工作区改动，drop 后不可恢复 | 用 `git diff` 对比或复制到临时目录 |
| `git stash pop` 有冲突时 force | 冲突文件会丢失 | 用 `git stash branch` 创建分支恢复 |
| `git reset --hard` | 丢弃所有未提交改动 | 用 `git checkout <file>` 逐文件恢复 |
| `git clean -fd` | 删除未跟踪文件（含知识库数据） | 手动检查后逐个删除 |
| `git checkout .` | 丢弃所有工作区修改 | 逐文件 `git checkout <file>` |
| `rm -rf` 批量删除 | 不可恢复 | 先移到临时目录，确认后再删 |

**根因**：v6.8.15 使用 `git stash` 对比测试基线，`stash pop` 失败后 `stash drop` 导致 v6.8.13-v6.8.14 全部代码改动丢失（8 项功能 + 知识库数据清理回退），耗费大量 token 才恢复。

**正确的心态**：如果需要对比"修改前"和"修改后"的状态，用 `cp -r` 创建临时副本，或用 `git diff` 查看差异——永远不要把用户的工作区当作临时实验场。

### 自动提交规则（v6.8.18 新增）

**用户授权的修改完成后，必须立即 `git add -A && git commit`，不要留在工作区等待用户提醒。**

- commit message 格式：`vX.Y.Z - 简短描述`，附关键改动要点
- 测试通过后即提交，不要积攒多个改动一次性提交
- 用户未明确授权的修改（如探索性实验、临时调试）不自动提交

### 标准升级流程

```bash
# 方式一：升级助手（推荐）
python3 scripts/upgrade.py --check
python3 scripts/upgrade.py --simulate
python3 scripts/upgrade.py

# 方式二：手动
python3 scripts/backup_manager.py
git pull
python3 -m py_compile scripts/*.py
# 如存在 scripts/migrate.py 且 VERSION 变化则执行
python3 scripts/migrate.py
```

### 新增脚本准入检查清单

任何新脚本合并前必须满足：
- [ ] 头部中文 docstring 含用法示例
- [ ] 包含 `_self_check()` 函数并通过
- [ ] 不引入第三方依赖
- [ ] 路径使用 `pathlib.Path`，`PROJECT_ROOT` 通过 `Path(__file__).parent.parent` 推导
- [ ] JSON 输出使用 `ensure_ascii=False, indent=2`
- [ ] 不破坏现有数据结构格式
- [ ] 研究管线模块遵守 §6 导入边界与数据隔离规则
- [ ] 已在 `CHANGELOG.md` 中记录

---

## 参考文件优先级

当信息冲突时，按以下优先级采纳（高优先覆盖低优先）：

1. `persona/lin-sai-persona.md` — 人格注入文件（项目内权威）
2. `AGENTS.md` — 本文件（项目架构与规范）
3. `virtu-LinSai/PROJECT-STATE.md` — 上游角色锚点
4. `virtu-LinSai/PERSONA/` — 上游人格提炼
5. `virtu-LinSai/CONTENT/` — 上游自传叙事（如需深度引用）

---

*版本：7.3.0*
*日期：2026-11-02*
*创建者：AI 编码代理*
*上游资产来源：virtu-LinSai v2.7*

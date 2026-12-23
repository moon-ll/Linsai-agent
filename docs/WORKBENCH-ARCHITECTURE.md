# v8 工作台架构：课题启动包生产链

> 本文件是 v8.0.0 架构迁移的设计文档与验收纲领（用户裁决 2026-11-16）。
> 本轮更新目标：全流程自动化的产出从「完整项目书 + 多轮优化」改为「课题启动包（proposal）」，
> 协作引擎简化为研究工作台。
> 最后更新：2026-11-16（v8.0.0）

---

## 1. 背景与用户裁决

### 1.1 v7 框架的三个结构性问题（用户裁决 2026-11-16）

1. **内容庞杂难优化**：直接生成完整项目书（申请书五模块 + 方法手册 + 评审记录），自动化多轮
   优化难以收敛，质量瓶颈长期存在（rigor 维度连续 71% 占最弱）。
2. **token 消耗过大**：多轮章节撰写/评审/一致性修订/评审团/对抗奖惩的机时成本高
   （实测单课题一轮数十万 token 级），投入产出比低。
3. **上下文限制下的整合短板**：自动化不擅长处理多方信息、跨时间尺度的整合——这正是
   完整项目书最需要的，恰恰应该由人来主导。

### 1.2 v8 核心定位（用户裁决）

> 发挥自动化的优势，将全自动化产出的目标定位为 proposal（课题启动包）：
> 全自动化通过**文献阅读**发掘有价值的科学问题，利用**深度研究**探索研究方案，
> 最后将相关参考文献和课题报告整合到一起，形成一份类似**课题启动包**的交付物。

对课题报告的要求：
- **背景调研充分**
- **问题定位清晰**
- **方案分解明确**——为课题正式研究提供可以具体推进的方法和路线
- **聚焦一个具体问题**（课题报告区分于项目书）；不同课题报告之间可以形成关联

### 1.3 协作引擎 → 研究工作台

| 维度 | v7 协作引擎 | v8 研究工作台 |
|------|------------|--------------|
| 自动化产出 | 完整项目书（五模块申请书） | 课题启动包（课题报告 + 参考文献 + 素材包） |
| 优化模式 | 多轮迭代（章节评审/一致性/评审团/对抗奖惩） | **单遍深度研究**，一步到位，不做多轮自主优化 |
| 人的角色 | 法定节点审核（立项/验收/策略） | **驾驶员**：选题、启动、推进、整合（跨课题/跨时间的整合由人主导） |
| 林赛角色 | 主动感知的虚拟合作者 | 工作台协作助手（响应式 1v1 协作 + 文献/调研引擎） |
| 自动化边界 | 全流程（写作→评审→晋级→归档） | 文献链 + 单课题深研 + 启动包组装，到 ready 为止 |

---

## 2. v8 工作流程

```
【A 文献链】（保留 v7 全部设施，自动化优势所在）
  简报 4次/天 → Gate 评分 → 深读 → 蒸馏 → 聚类 → topic_match
      ↓ 每日输入链（compose new 动作，每天 08:50）
      ↓ 每日问题发现（每天 07:05：LLM 语义发现 + 零 LLM 硬规则把关，v8.0.166；v9.0.22 由 09:05 错峰）
      ↓
  questions/ 问题收件箱（课题候选：知识卡 + 来源簇 + 方向校准）

【B 深研链】（v8 新核心，替代 v7 多轮优化环）
  每日 worker 对队首问题执行单遍深度研究（v9.0.35 起每天 6 跑 × 两路并行；daily_quota 是每跑保底、
  墙时够就继续取下一个；队列空则不跑）：
    B1 背景调研（researcher profile）：领域地图 + 核心文献组 + KB 关联页 → 01_background/
    B2 问题定位（analyst profile）：单一具体问题陈述 + 新颖性对照 + 可检验判据 → 02_problem/
    B3 方案分解（writer profile）：可执行步骤分解 + 首月路线 → 03_scheme/
    B4 启动包集成（机械组装，零 LLM）：references 核验 + 素材包挂载 → topic-report.md

【C 验收自检】（零 LLM 结构自检；A2 新颖性用确定性相似度算法）
  A1-A7 + G1-G3 + H1-H2 十二项判据 → 不过 → 自动修复（定向重研 / 零 LLM 链）→ 重组装 → 复检
  机械全过 → 【出口仲裁】（agent，v8.0.208，只管仲裁）六维复审 → pass 晋级 ready/
                                      → weak / fail 随意见退回 → 入优化队列 → 带意见重研方案 → 复检 → 再送审（计满 3 轮 → needs_human）
  （规范全文：docs/PACKAGE-STANDARD.md）

──── 以下由人主导 ────

【人工节点 1：立项启动】用户审阅启动包 → 一键启动 → active/
  （正式研究开始：进 task_manager 追踪，1v1 会话协作推进）

【人工节点 2：收尾归档】研究完成/搁置 → archive/（关键知识萃取回知识库）
```

### 2.1 阶段定义

| 阶段 | 目录 | 含义 | 进入方式 |
|------|------|------|---------|
| `questions` | `research_topics/questions/` | 问题候选，等待深研 | 每日问题发现（lc-topic-discover，v8.0.166）/ 每日输入链 new 动作 / 人工 `--register` |
| `kickoff` | `research_topics/kickoff/` | 深研进行中 | `--deep-dive`（B1→B4 顺序执行） |
| `ready` | `research_topics/ready/` | 启动包完成，待人工启动 | 机械十二项全过 + 出口仲裁 pass 自动晋级（v8.0.208） |
| `active` | `research_topics/active/` | 人工已启动，正式研究中 | 用户一键启动 / `--activate` |
| `archive` | `research_topics/archive/` | 收尾归档 | 用户 `--archive` |
| （否决） | `research_topics/_rejected-questions/` | 被否决的问题候选台账 | 用户 `--reject` |

关键纪律：
- **深研环没有"轮次"**：每个课题一次单遍深研，不做多轮迭代优化。自检不过 → 自动修复
  （v8.0.167：内容缺口只重研失败的那一步、引用 / 链接缺口走零 LLM 链）→ 重新组装 → 复检；
  同一缺口补 2 次仍不过即挂起等人裁决。只有自动流程的复检才计补齐次数，人工复检不计。
  **出口仲裁是放行门**（v8.0.208，用户裁决 2026-12-03）：机械全过之后由 agent 判官做六维复审
  （问题清晰 / 意义明确 / 对象具体 / 方案可操作 / 方法可复现 / 规范简洁）。判官只管仲裁，不达标随意见退回、
  进入优化队列；优化环节带意见重研方案、重组装、再送审（`topic_pipeline/exit_review.py`，每日 worker 每个包
  每次 1 轮，`--repair` 一次清空），累计 3 轮仍退回挂起等人裁决。撰写 / 完善 / 仲裁三处口径同源于
  `topic_pipeline/writing_standard.py`。方案 = 主报告 `scheme.md`（≤8000 字）+ 补充材料 `scheme-supplement.md`。
- **A2 新颖性对照是硬门**：与既有课题（全阶段）确定性相似度 ≥0.50 的问题不进 kickoff。
- **人不批准不启动**：ready → active 只能由用户触发（工作台按钮 / CLI / 会话指令）。

---

## 3. 数据域：`research_topics/`

```
research_topics/
├── _topics.json                  ← 状态总线（轻量：id/title/stage/来源/时间戳/关联）
├── questions/                    ← 问题候选
│   └── {topic_id}/
│       └── topic-card.md         ← 课题卡：一句话问题 + 来源簇 + 知识卡 + 状态
├── kickoff/                      ← 深研中
│   └── {topic_id}/
│       ├── topic-card.md
│       ├── 01_background/        ← B1 产物：领域地图 literature-map.md + 阅读笔记
│       ├── 02_problem/           ← B2 产物：problem.md（问题陈述/判据/三标记）
│       ├── 03_scheme/            ← B3 产物：scheme.md（步骤分解/里程碑/首月路线）
│       │   └── kb-methods-pack.md ← 方法素材包（复用 kb_methods_pack）
│       ├── 04_references/        ← B4 产物：references.bib + 核验记录 sources.json
│       ├── topic-report.md       ← 课题报告（整合产出，正文 ≤ 8000 字）
│       └── kickoff-check.json    ← 验收自检结果（十二项判据逐项证据）
├── ready/  active/  archive/     ← 同结构，阶段不同
└── _rejected-questions/          ← 否决台账
```

- `topic_id` 命名沿用 v7 习惯：`{scope}-{slug}-{YYYYMMDD}`。
- `_topics.json` 只存轻量元数据，正文一律落文件（与 v7 的 `_lifecycle.json` 60 字段
  状态机相反——v8 的状态由目录位置 + 卡片头域承载）。
- **课题关联**：topic-card 头域 `related: [...]` + 报告内 `[[wikilink]]`；同主题课题
  通过 knowledge_base 图谱与 topic_match 相似度建立关联。

### 3.1 课题报告模板（topic-report.md）

```markdown
# {课题名}

> 课题 ID / 状态 / 来源 / 创建与更新时间 / 关联课题（related 列表）

## 一、问题一句话陈述
（单一具体问题，A2 的核心）

## 二、背景调研摘要
（领域现状 → 已有工作 → 空白点；每段带文献锚点 [ref:N] / [[KB 页]]）

## 三、问题定位
（为什么是这个问题、与既有工作的新颖性对照、可检验判据 [V]/[P]/[D] 标记）

## 四、方案分解
（步骤 S1..Sn：方法 / 输入 / 输出 / 判据 / 预计工作量；里程碑 M1..Mk；首月路线）

## 五、风险与备选路线
（每个关键步骤一条 fallback）

## 六、参考文献
（[ref:N] 对照 04_references/references.bib，全部可溯源）
```

---

## 4. 课题启动包验收标准（v8 质量门）

两道门（v8.0.208 起）：**机械十二项**（零 LLM，查形式与数量）→ **出口仲裁**（agent，审语义质量与规范）。
自检脚本 `topic_pipeline.py --check <id>` 零 LLM 逐项取证，结果落 `kickoff-check.json`；
机械全过且仲裁 pass → 自动晋级 ready。完整判据表、撰写规范、仲裁标准见总报告 `docs/PACKAGE-STANDARD.md`；
下表是机械判据的摘要（A6 / A7 / H1 / H2 见 AGENTS.md 的判据表）。

| 编号 | 标准 | 判据（零 LLM 可查证部分） |
|------|------|--------------------------|
| **A1** | 背景调研充分 | 文献 ≥ 15 篇（近 24 个月 ≥ 5 篇；v9.0.34 由 8 / 3 提高，依据是实引文献逐月变薄）：正文实引的参考文献与每篇论文一个的笔记文件（`note-*.md`）取大（v8.0.164，不再把过程文档算作文献）；KB 页 wikilink ≥ 3；报告「背景调研摘要」非占位 |
| **A2** | 问题定位清晰 | `02_problem/problem.md` 存在；「问题一句话陈述」是可判定的问题（疑问/判定形式，领域综述不算）；「新颖性对照」节有 ≥ 2 条实质条目（仅写「待深研补齐」不算；v8.0.164）；「为什么是这个问题」意义节 ≥ 300 字（意义明确，v8.0.191）；研究对象锁定——陈述节带判定路径（判定性说明/三值答案）或显式「研究对象与范围」节（v8.0.191）；相似度 < 0.50（2-gram Jaccard 确定性算法，对全阶段既有课题） |
| **A3** | 方案分解明确 | `03_scheme/scheme.md` 含 ≥ 3 个步骤节（S1..Sn）；每步含「判据」字样；每步含**方法 / 输入 / 输出**要素；判据**量化**——数值 + 比较/显著性标记（p<0.05、≥90%、3σ…），或引用含量化行的「判据口径表」（≥3 行，v8.0.191）；含「首月路线」节；`kb-methods-pack.md` 存在；报告本身含首月路线（v8.0.164，组装时单独收录）；步骤按步骤号归并，步骤内的小节标题与「S1 引用的方法页」索引小节不单算（v8.0.179） |
| **A4** | 参考文献真实 | `04_references/references.bib` 非空；每条 bib 条目带 source 溯源（`source: …` 行或标准字段 `source = {…}`，v8.0.167）；**双向硬门**（v8.0.159 加严）：① 正文引用标记须全部解析到 bib 条目（无悬空）；② bib 条目须被正文实际引用，覆盖率 ≥ 60% |
| **A5** | 方法完整可复现 | 每个步骤节的「方法」须带**文献锚点**——[ref:bib 键] 或 [[实存知识库方法页]]，锚点悬空不算（v8.0.191 新增）；「完整描述」的载体 = 经 refcheck 核实的文献原文 + KB 方法卡（参数表蒸馏）；kb-pack 存在性由 A3 把关 |
| **G1** | 篇幅约束 | topic-report.md 正文 ≤ 8000 字（课题报告 ≠ 项目书，防庞杂） |
| **G2** | 关联明确 | topic-card 头域 related 字段存在（空列表须显式声明无关联）；**正文**内 [[wikilink]] ≥ 5（v8.0.159 加严：只认课题正文内联链接，剔除「知识库关联（G2 补齐）」凑数附录段）；正文无切坏的链接（v8.0.164） |
| **G3** | 方案主报告篇幅 | `03_scheme/scheme.md` 不含空白 ≤ 8000 字（v8.0.208）。方案 = 主报告 + 补充材料：放不下的细节进 `03_scheme/scheme-supplement.md`，主报告一句指向。超限 → 管线把原稿全文转入补充材料并归档，writer 只写主报告（`gap_repair.ensure_supplement` + `writing_standard.rewrite_note`） |

补齐机制（v8.0.167 做实）：自检不过 → 每日 worker 当场自动修复（见 §4.2 的 R6 与零 LLM 链）→ 重新组装 →
复检；同一缺口补 2 次仍不过 → 状态挂 `needs_human`，进工作台待办（等人裁决，不自动重试）。

出口仲裁与优化队列（v8.0.208，`acceptance.check_topic` 的门 + `exit_review.fix_until_pass`）：机械全过、
目录一致、仍在 kickoff 的包，晋级前由判官（glm，经 `llm_gateway`）按 `writing_standard.judge_rubric()` 六维打分；
pass → 晋级；weak / fail → 退回：意见落状态 `arbitral_gaps`、记入队时间与课题卡事件，包进入优化队列。优化环节
（每日 worker 每个包每次 1 轮，`--repair` 一次清空）带意见重研方案（`gap_repair.arbitral_repair`）→ 重组装 → 复检
→ 再送审；稿子没改过（内容哈希没变）沿用记录在案的结论、不重复调判官；累计 `arbitral_repair_limit`（缺省 3）轮
仍退回 → 出队、`needs_human` + `arbitral_exhausted`。接口不可用（未判）→ 暂不晋级，下次运行重试。
开关 `workbench.json` 的 `arbitral_gate`（缺省开）。
每日 worker 的队列在途优先（深研缺口 / 验收缺口 / 仲裁退回 / 待出口仲裁的包排在新候选前），
agent 出错时 `--daily` 非 0 退出。总览的「达标」= 机械十二项全过 ∧ 仲裁 pass ∧ 结论未过期（仲裁后正文没改过）。
**只有自动流程的复检才计补齐次数**：工作台「验收自检」按钮与命令行 `--check` 是人工复检，不过时只回写
缺口清单供人看，不计数、不改挂起标记。（2026-11-27：深研进行中按钮被点约十次，几秒钟就把一个做了一半的
包挂成了 `needs_human`。）此前文档写的是「由下一次深研补齐」，实现上并不成立——下一次深研只补**缺失的产物**，
三步产物都在就全部跳过，零 LLM 修复链也只能手动跑。

做实说明（v8.0.164）：A1/A2/A3 此前可被占位内容绕过（过程文档计数、迁移说明里的关键词、报告不查），
2026-11-26 实测 18 个「就绪」包做实后仅 2 个通过。报告「背景调研摘要」在缺 `literature-map.md` 时回退到
`01_background/reading-notes.md`；「首月路线」由组装单独收录进报告。

课题间关联（v8.0.164，`topic_pipeline/related.py`）：共享参考文献 ≥2 篇或共享知识库页 ≥5 个的两个课题互为关联，
组装与验收时写入 `related`（人工声明保留在前）与报告「关联课题」节；`--relate` 全库刷新。

流转后的工作台衔接（v8.0.164，`scripts/topic_handoff.py`，核心层；管线经子进程调用）：
启动 → 建「课题推进」任务（幂等，描述含启动包路径，进入进行中后同步到 working-context）；
归档 → 核心文件拷入 `knowledge/raw/projects/<id>/` + 项目索引 + 经 `knowledge_base.save_proposal_sync`
门面写知识库页面，并关闭推进任务；已有 v7 留存记录不覆盖。

阶段目录护栏（v8.0.161）：「阶段即目录」的搬移入口 `state.transition` 在改状态之前按
磁盘全阶段扫描预检——目标阶段目录已存在而其它阶段仍有同 ID 副本（或多副本来源不明）时
抛 `StageDirConflict`，状态与目录均不动，调用方（每日 worker / 验收自检 / CLI 与 Web 的
启动、归档）挂 `needs_human` 等人合并副本；单副本而状态领先或落后于目录时，重发流转即收口。
验收自检与 `workbench_monitor` 同时核查状态阶段与目录位置一致、无跨阶段副本、启动包有报告。

#### 4.1 正文口径（v8.0.159）

A4/G2 的「正文」统一按 `topic_pipeline/citations.py` 的口径统计，只计入课题自身产物
（`01_background/` `02_problem/` `03_scheme/` 下的正文与笔记），**排除**：

| 排除对象 | 理由 |
|---------|------|
| `references-source.md` | 参考文献编号表本身，是待引用的目标而非引用方 |
| `*-source.md`（idea-source / scheme-source / method-manual-source） | v7 迁移留存原稿，引用密度不代表 v8 启动包正文 |
| `kb-methods-pack.md` | B4 挂载的素材包，非课题正文 |
| `topic-card.md` | 课题卡 |
| 「知识库关联（v8.0.9 G2 补齐）」附录段 | 为过门而贴的独立段落，与正文无因果关系 |

引用形态与解析：正文支持 `[ref:实键]`、`[ref:序号]`、`[序号]` 三种标记形态。
序号 → bib 键的映射按可查证依据逐级降级（`topic_pipeline/citations.py:build_number_map`）：

1. bib 条目 `note` 字段首个 `[ref:N]`（权威依据，实测 20/20 正确）
2. bib 键名 `refN` 后缀
3. bib 内节注释标记 `% ===== [ref:N] =====`（次级依据，实测仅 9/20 正确）
4. `references-source.md` 编号表按 DOI / arXiv / 标题匹配

数字角标排除项：Markdown 表格行内的 `[N]`（编号表条目）、≥100 的 `[111]`（晶向/面指数）、
格式说明占位符 `[ref:N]`。

#### 4.2 A4/G2 自动修复链（v8.0.159）

加严判据若只报错而无修复路径，缺口会直接堆积到 `needs_human`。本项目提供零 LLM 的
确定性修复链（`scripts/topic_quality_repair.py`，`topic_pipeline/repair.py`）：

| 步骤 | 动作 | LLM |
|------|------|-----|
| R1 | 引用归一：`[ref:N]` 序号占位 → bib 实键 | 否 |
| R1.5 | 课题 ID 还原（v8.0.176）：`[ref:<本库课题 ID>]` → 纯课题 ID | 否 |
| R2 | 附录剥离：移除 G2 凑数附录段 | 否 |
| R2.5/R2.6 | 死链清理：移除指向不存在 KB 页的自造 wikilink（正文 + 报告双口径），保留链接文字 | 否 |
| R2.7 | 坏链接修复（v8.0.176）：删掉没有配对的孤立 `]]` | 否 |
| R3 | 内联链接：在正文真实出现概念处注入 `[[KB 页]]`（只链实存页，注入前逐条核实存在性） | 否 |
| R3.5 | 正文引用接入：把库存 bib 文献接入已有论断（B3.5，LLM 单遍，产出经零 LLM 校验：悬空拒收 + 无增益拒收） | **是** |
| R3.6 | legacy 域写入护栏：比对 `research_proposals/` 域文件指纹，检出 LLM 步骤的越界写入即内容级回滚并留证据 | 否 |
| R4 | 重组装：B4 重新生成报告，使正文与报告一致 | 否 |

R3.5 属质量优先档：把库存文献转为实质引用是产出质量的实质提升，不是可省的 token 开销。
落盘前校验不通过即拒收（宁缺毋滥），不引入 bib 之外的新文献、不改写论断实质内容。

**写入边界（v8.0.160 教训）**：R3.5 把正文交给 hermes agent 改写时，prompt 必须给出
**绝对路径**。只给文件名（如 `reading-notes.md`）时，agent 会在仓库内自行搜索同名文件——
v7 遗留域 `research_proposals/optimizing/<id>/02_literature/reading-notes.md` 与
v8 启动包正文同名，agent 会命中 legacy 那份并把改写结果写进 legacy 目录，
v8 正文反而没被改到（2026-11-23 实测三例）。R3.6 护栏为此兜底：越界写入一律回滚。

**接入每日流程 + 缺口定向重研（v8.0.167，`topic_pipeline/gap_repair.py`）**：每日 worker 自检不过时
当场修复——A1/A2/A3 → **R6 缺口定向重研**（LLM）：把负责的那一步的产物移入课题目录
`_attempts/<时间戳>/`（归档不删除；`references.bib` 不动，否则 B2/B3 的引用全部悬空），带上「上次验收
未通过的缺口 + 可执行的改法」只重跑这一步，重研没产出就把原稿移回；重研 B1 时先给文献库留底、修复后把仍被正文引用的旧条目合并回去（v8.0.176）；随后 A4/G2 → R1–R4；
再重新组装、复检。
同一缺口累计不超过 2 次，已挂 `needs_human` 的不修。开关 `auto_repair_enabled`。R6 每次是一段真实的
agent 运行（2026-11-27/28 生产实测：B1 约 8–10、B2 约 3–11、B3 约 7–9 分钟；单包约 25–30 分钟）。LLM 步骤前后比对 legacy 域指纹（同 R3.6）。

**人工触发的修复（v8.0.168）**：`python3 scripts/topic_pipeline.py --repair <topic_id>` 把已产出但不达标的包
做成达标的——复检（不计次）→ 修复（`auto_repair(force=True)`：不受 `needs_human` 与补齐次数限制，阶段目录
冲突仍拦）→ 重新组装 → 复检 → 提交。`--repair all`（v8.0.170）对全部已产出且不达标的包逐个执行，可重复执行，
连续失败 2 个即停；修复中途被打断留下的空位（原稿已归档、新稿没写出）由下一次修复自动移回原稿。
存量 v7 迁移包多数只差问题定位（A2），一次约 13 分钟（试点实测）。
这些包的方案分解仍是 v7 迁移稿（多方向并列，未必对准重写后的问题定位；验收 A3 只查结构）——总览的「方案」列
标出原生 / 迁移稿。B2 完成后课题卡与状态的「一句话问题」同步为问题定位的陈述；B2 提示词附既有课题清单
与课题目录里实际存在的背景材料（附清单后 B2 均值约 7 分钟，此前 11–13）。

**参考文献核实（v8.0.171，`topic_pipeline/refcheck.py`，零 LLM，只查不改）**：验收 A4 查的是溯源行的形式；这一步查文献
本身——arXiv 号查 arXiv API、DOI 查 Crossref，核对标识符是否存在、标题是否对得上，写报告
（`04_references/refcheck.json`）。达标后自动顺带核实并修正（每日流程与 `--repair`，时限 90 秒），也可
`--refcheck <id>|all [--fix]`；总览达标表有「文献核实」列。**自动修正（v8.0.173）**只做能被官方元数据唯一
确认的两类：先按标题检索，唯一同题文献（作者、年份吻合）且标识符不同 → 修正标识符；否则标识符对应的
作者与年份吻合、且 bib 标题是官方标题的改写（实义词 ≥60% 重叠）→ 改用官方标题；其余标「须人工核对」。
原稿留底到 `_attempts/<时间戳>/04_references/`，改后重新核实。**缺标题的条目**（v8.0.174；v7 批量回填的条目普遍没有 title 字段）单列为「缺标题」，按标识符补官方
标题并与条目 note 里的原文交叉核对，对不上的不补。结果按标识符缓存（`memory/refcheck-cache.json`，跨课题共享），
条目间隔 3 秒、429 退避、到时间预算即停（未查的记「未核实」，下次续查）。首次实测（4 个达标包 129 条）：
一致 105、不一致 3（1 条 arXiv 号指向另一篇论文）、无标识符 4、17 条因限流未查完。

**产出效率度量（v8.0.171）**：总览第五节「近 7 天产出效率」——新候选注册数、其中已达标数（首检即过 / 自动修复后达标）、
存量修复达标数、问题发现的提议 / 注册 / 拒收 / 顺延、各步骤模型时间（取自计量账本）。

**agent 越界写入护栏（v8.0.182）**：每次 agent 运行前后比对受保护路径（代码 / 技能 / 文档 / 配置 / 遗留域）的 git 状态，
运行期间新出现的改动留底到 `research_topics/_audit/overflow-writes/<时间戳>/` 后回滚；开发会话用 `research_topics/_audit/dev-hold`
保留期间不回滚。起因：每日深研的方案 agent 顺手改了管线代码。

**文献标识符补正（v8.0.180）**：写坏的 doi（混入中文批注）取标识符本身核实、经官方元数据确认后改回；没有标识符的条目从备注里
写着的号或按标题检索到的唯一同题文献补入；均零 LLM、均须确认，确认不了的如实标「须人工核对」。

**完善（v8.0.178）**：`--refine <topic_id>|all` 对已达标的迁移课题重做背景调研与方案分解，对准已重写的问题定位
（原稿归档；做完必须仍然达标）。迁移稿判定 = `scheme-source.md` 存在且方案从未被管线重做过。

**启动包总览（v8.0.168）**：`research_topics/_audit/启动包总览.md`（`--overview`，零 LLM）按当前验收规则对
每个已产出的包做只读复判，一页看清达标可用 / 不达标及缺什么 / 在途；每日深研、问题发现、`--repair`
之后自动刷新并提交。用户裁决 2026-11-27：项目的目的就是产出课题启动包，关注点是产出高质量、
有效启动包的效率；启动包之后的事由用户自行安排。

#### 4.3 认得真实产物的写法（v8.0.167）

首个自动深研包（2026-11-27）产物充实，却第一次挂了 A1/A2/A4 三项——不是 agent 没写，是验收认不出它
自然的写法。判据标准不变，认得的写法补齐（零 LLM，只用可核对的标识）：

| 判据 | 此前只认 | 现在也认 |
|------|---------|---------|
| 引用映射 | bib 键名后缀 / note 字段 / 编号表文件 / 回录表 | 正文自己的编号文献定义行（arXiv → DOI → 卷+页+年份 → 第一作者+年份，卷/页消歧；author 字段不可用时回退到条目键的「姓氏+年份」前缀）；显式「引用索引」表（`\| [R1] \| 文献 \| bib 键 \|`）；行内「R1（bib 键）」。标签（R1）只在显式声明过时才算引用标记 |
| 正文实引 | `[ref:键]` / `[ref:N]` / `[N]` 经映射 | 正文直接写出条目键；条目 source 指向的知识库页被 `[[链接]]` 引用（writer 把知识库方法页登记成条目、正文用链接引用） |
| A4 溯源 | `source: …` | 标准 bib 字段 `source = {…}` |
| A2 新颖性对照 | 节内容到「任意级别的下一个标题」为止；条目为编号项 / 列表项 / 表格行 | 节内容到同级或更高级标题为止（子标题分组的节不再被截空）；条目另认「差异 N」引导的段落与带编号的对照子标题 |
| A1 文献数 | 全部被引条目 | 只数论文条目（知识库页条目是方法素材） |

v8.0.164 堵的占位漏洞（迁移说明、空子标题）仍不过。放宽后对 19 个就绪包只读复验：全过 3 个，
其余 16 个判定不变——全部卡在 A2（陈述不是问句 / 没有实质新颖性对照），是内容缺口而非格式问题。

---

## 5. v7 → v8 迁移方案（任务 2）

原则：**复制不删除**（产出即资产）。`research_proposals/` 整体保留并标注 legacy，
新域 `research_topics/` 为唯一活跃数据域。

| v7 存量 | 处理 | 优先级 |
|---------|------|--------|
| drafts（空） | 无需迁移 | - |
| optimizing（15） | `--migrate-v7` 逐个转 kickoff：00_research_idea→02_problem、02_literature+02_topic→01_background、04_proposal/sections/scheme + 03_method/method-manual→03_scheme、sections/references→04_references、三章节内容机械拼装为 topic-report（带出处标注，零 LLM） | P0 |
| pending_review（1） | 同上，且材料最全 → 迁后直接进 ready（仍需用户启动） | P0 |
| archived（5） | 转 archive（报告从已归档章节蒸馏，标注"源自 v7 项目书"） | P1 |
| rejected_ideas 台账 | 迁入 `_rejected-questions/`（保留否决理由，防重复立项） | P1 |
| `_lifecycle.json` 等 | 原位保留（legacy 审计线索），不再读写 | - |

迁移产物在 topic-card 标注 `migrated_from: research_proposals/{id}`；
自检照常运行，v7 材料不满足 A1-A4 的（如文献笔记 <8 篇）如实标缺口，
由深研补齐流程消化，不降低验收标准。

---

## 6. cron v8 清单（对账基准）

### 6.1 保留（文献/KB/备份链，25 个 —— 自动化优势所在）

简报×6（检索入池+知识库简报 00/06/12/18:23 / 候选判定 08:28 / 高分深读 19:23 / 每日汇总 20:00 /
经典文献 20:23 / 健康检查 23:30；v8.0.189 移窗，13:00–18:00 留空）、lc-kb-sync（00:40，v9.0.24 由 12:40 挪进凌晨）、
lc-kb-distill（01:10，v9.0.24 由 12:50 挪进凌晨）、
lc-kb-distill-pm（18:50）、lc-kb-distill-night（paused）、lc-kb-distill-sunday（paused）、
lc-topic-input（原 lc-weekend-input×10，v8.0.165 改为每天 08:50，见 §6.3）、lc-zcode-worker（方法卡回补
2026-11-19 收官清零，空转待裁决）、lc-daily-backup。

### 6.2 移除（v7 优化环，14 个 —— 2026-11-16 已执行，审计 `memory/v8-cron-teardown.json`）

lc-daily-orchestrate、lc-repair、lc-panel-review、lc-prompt-optimize、lc-self-optimize、
lc-retrospective、lc-micro-scheduler、lc-side-worker、lc-hourly-monitor、lc-daily-sync、
lc-weekend-weekend-output、lc-weekend-weekend-reflection、lc-weekend-summary、lc-weekend-worker。

### 6.3 新增（v8 深研链）

| job | schedule | 入口 |
|-----|----------|------|
| lc-topic-input | 50 8 * * * | `weekend_orchestrator.py --input`（每日输入链：文献消化 → 聚类 → 课题匹配 → 组合新想法 → 注册问题候选；v8.0.165 用户裁决「输入端应该每天运行」，取代只在周六日触发的 lc-weekend-input×10） |
| lc-topic-discover | 5 7 * * * | `topic_pipeline.py --discover`（每日问题发现，v8.0.166：LLM 从近 14 天新消化的文献里找出未被现有课题覆盖的方向并提出候选问题；零 LLM 硬规则把关后注册；周配额 24、每天至多 4——v9.0.34 用户裁决 2026-12-23 起，v9.0.32–33 为 10，v8.0.170–v9.0.31 为 5，更早 3；`workbench.json` 的 `discovery_enabled` / `discovery_weekly_quota` / `discovery_daily_quota`） |
| lc-topic-discover-pm | 40 20 * * * | `topic_pipeline.py --discover`（晚间一跑，v9.0.35：审计与早跑同日合并；队列在下午 / 晚上被消化空时，顺延的候选当天就能补位） |
| lc-topic-daily-* | 六个时刻 | `topic_pipeline.py --daily`（深研 worker，v9.0.35 起每天 6 跑：`-night` 02:30 / `-dawn` 06:00 / `lc-topic-daily` 09:30 / `-noon` 13:00 / `-pm` 15:30 / `-evening` 21:00，各配一条错后 5 分钟的 `-b`（`<名字>-b`）抢第二个并发槽位——`workbench.json` 的 `daily_workers` = 2 时两路并行、缺省 1 = 串行；槽位锁 `topic-daily` / `topic-daily-2`，两路靠每课题写入锁不撞车）。取队首 question 深研→集成→自检→（不过）自动修复→复检→晋级→提交生产数据快照；在途优先，每次运行至少取 daily_quota 个队列项、墙时够就继续取——v9.0.24 三跑时能力约 3 课题/天，v9.0.35 理论约 9 包 / 天，实际受 discovery 配额约束；队列空则直接退出（顺手补审存量）。回滚：`cron pause lc-topic-daily-<slot>[-b]`，或 `daily_workers` 改回 1 |
| lc-topic-rank | 20 8 * * 1,4 | `topic_pipeline.py --rank`（课题相对排行，v9.0.35 质量标尺：同批达标包比科学价值 / 新颖性 / 可行性 / 文献基础；不参与晋级） |
| lc-workbench-monitor | 0 */6 * * * | `workbench_monitor.py`（cron 对账 + topics 健康 + KB 告警复用 health_sensor） |

**墙内预算与中断自愈（v9.0.27）**：cron 脚本墙 3600s 固定不可调，单包完整链实测 56–75 分钟
（altermagnetism 2026-12-16：3376s），链一跑完就没时间做组装 / 自检 / 修复 / 仲裁 / 快照提交。
worker 从进程启动起记墙内账（`topic_pipeline/wall_budget.py`，`daily_wall_s` 缺省 3600、
`daily_wall_safety_s` 缺省 300，置 0 关闭）：放不下的步骤不再起，写 `deep_dive_interrupted` 交给下一跑
（不组装、不自检、不送审）；单步超时压到剩余墙时内，被掐断的步骤把半截产物归档 `_attempts/`、记「中断待续」
而不是缺口；在途标记带步骤名，被墙杀后续跑把那一步归档重做；配额项做完后墙时还够就继续取下一个
（`daily_fill_budget`，`daily_max_items` 兜底），一步没跑成的课题不算「被触碰」（下一跑仍排最前）。
暂时性失败（API 错误 / 超时 / 断网）不消耗补齐次数（`count_transient_failures` 缺省 false），连败不挂 needs_human；
hermes 调用加墙钟硬顶（标称超时 × 2）并连进程组一起收——单调时钟在机器休眠期间不走，一次卡死的调用曾占锁 15 小时。

输入链节奏（v8.0.165，`weekend_pipeline/cadence.py`）：开关 `workbench.json` 的 `input_daily`（缺省 false = 周末模式，
语义不变）。每日模式下阶段按天重置、每天一轮；深读每周 112 篇、每天 16 篇（v9.0.34 由 50 / 8 提高；50 篇 / 周原是 2026-11-15 的 token
治理裁决）；new 课题按自然周持久计数（上限 3/周）。07:05 / 08:50 早于 09:30 的每日 worker，当天注册的候选当天可被消费；20:40 的晚间一跑（v9.0.35）
让下午 / 晚上被消化空的队列当天就有补位。

**每日问题发现（v8.0.166，`topic_pipeline/discovery.py`）**：输入链里「新文献归簇 → 孤儿成新簇 → 课题匹配 new」
这条字面相似度路径目前产出为 0。2026-11-26 实测：当天深读的 7 篇在题新文献与 119 个已有簇的最高相似度只有
0.04–0.10（归簇判定线 0.15，模型仲裁区间 0.12 起步）——系统找对了最接近的方向，只是分数够不着线；孤儿池
572 篇里 519 篇与池内任何一篇都不相似，新簇恒为 0。v8 上线以来自动注册的候选因此为 0，每日深研 worker
一直「队列为空」；再等多少天都一样。所以加一步语义发现，每天 07:05（v9.0.22 起错峰）：

1. **取数**：近 14 天输入链落盘的深读产物（`memory/weekend-input/summaries-<日期>[-rN].json`，同一文献取最新一轮，
   上限 220 篇）+ 现有课题清单（全阶段）+ 否决台账 + 此前 14 天被硬规则拒收的候选。
2. **LLM 提议**（每天 1 次调用，`prefer="weekend_input"`）：找出尚未被现有课题覆盖的方向，提出候选问题
   （一次最多 5 个，按把握排序）。模型只负责提议。
3. **零 LLM 硬规则**（`_validate`）：① 问题须是单一、可判定的问句（15–300 字）；② ≥3 篇支撑文献，且 source_id
   逐字取自本次清单（不许凭记忆补文献——首次真实试跑里 5 个提议有 2 个栽在这一条）；③ 命中课题组范式的支撑文献
   ≥2 篇**且过半**（文献基础得在本领域，但允许带入静态物性 / 理论背景文献）；④ 须写明与最接近课题的实质差异
   （≥30 字），`closest_topic_id` 须实存；⑤ 注册时再过 A2 新颖性硬门。
4. **落地**：注册进 `questions/`（`source="daily-discovery"`，知识卡带提出理由、支撑文献原文路径、与最接近课题的
  差异；最接近的课题记入 `related`），随后提交生产数据快照（§6.3 末段）。审计落
   `research_topics/_audit/discovery-<日期>.json`（含被拒候选与原因、配额满后顺延的候选）。
5. **回流**：被拒候选连同原因进入之后 14 天的提示词，避免模型每天原样重提同一批。

周配额是有意识的成本闸门（按自然周持久计数）——每个注册的候选都会触发一次整轮深研（2026-12 实测约 72 分钟）。
**v8.0.170 起为 5**（用户 2026-11-28「持续产出优化」）：与每天 1 个的深研 worker 一周的处理能力相匹配，每周约 2.5 小时
模型时间；再往上调须同时提高 `daily_quota`。深研 worker v8.0.172 起每天运行（含周末）——问题发现每天都跑，
周末注册的候选当天即可深研。
2026-11-27 首次真实试跑（dry-run）：158 篇窗口文献 → 提议 5 个 → 通过 2 个。

**尚未做**：新文献并入**已有课题**的仲裁区间。新文献现在既进不了已有簇、也成不了新簇，已有课题拿不到
补充文献；语义发现只解决「提出新候选」，不解决「给旧课题补文献」。

生产数据快照提交（v8.0.163，`topic_pipeline/snapshot.py`）：`research_topics/` 是运行中的生产数据，
不能悬在未提交状态等人来提交（2026-11-23：worker 产出数小时未提交，被一次 git 回退吞掉状态记录）。
每日 worker 跑完、输入链每个写入点之后，各提交一个只含 `_topics.json` 与相关课题目录的
commit：路径限定（别的会话已暂存的内容不受影响）、只用 `git add` / `git commit`、不 push；
数据域不在 git 工作区内时跳过；提交失败不影响产出，`--daily` 以非 0 退出。
每日问题发现注册候选之后同样提交一个快照 commit。

---

## 7. 代码处置清单（任务 3）

处置方式：**归档不删除**——v7-only 机制移入 `scripts/archive/v7-optimization/`（可还原），
配套测试移入 `scripts/tests/archive/`（self_test 只发现顶层 `test_*.py`，归档即退出回归）。

### 7.1 归档（v7 优化环专属）

- 优化环编排：`lifecycle_monitor.py`、`lifecycle_cron_framework.py`、`lifecycle/` 包中
  micro_scheduler/side_worker/executor 的 worker 路径、`proposal_lifecycle/` 包（多轮优化/晋级/评审团对接）、
  `panel_review.py`、`adversarial_governance.py` + `adversarial/`、`review_dossier.py`、
  `rotation_queue.py`、`round_machine_time.py`、`pilot_scorecard.py`、`restart_stalled_failed_job.py`、
  `rebuild_lifecycle.py`、`promote_proposal_to_focus.py`、`backfill_score_raw.py`、`backfill_manual_rereview.py`
- 自成长元环：`prompt_optimizer.py`、`apply_prompt_upgrades.py`、`self_optimizer.py`、
  `retrospective.py`、`stage_weekly_report.py`、`strategy_optimizer.py`、`failure_analyzer.py`、
  `profile_health.py`、`orchestrator.py`（总控层）
- 周末输出端（v7 归档萃取）：`weekend_orchestrator.py --output/--reflection` 路径、
  `weekend_summary.py`（输入端保留）
- 旧写作/管线：`proposal_writer.py`、`proposal_sections.py`、`proposal_structure_guard.py`、
  `proposal_inspector.py`、`proposal_kb_sync.py`、`methodology_manual.py`、`hermes_pipeline.py`、
  `pipeline_orchestrator.py`、`gap_analyzer.py`、`question_architect.py`、`idea_generator.py`、
  `import_hermes_topics.py`、`paper_pool.py`、`cleanup_cron_duplicates.py`
- 未启用层：`project_*.py`（v3.5 课题管理）、`agent_team.py`、`agora_bridge.py`、
  `proactive_engine.py`、`unit_manager.py`、`fix_input_chain_data.py`、`wiki_regenerator/`

### 7.2 保留并接入 v8

- 文献/KB 全链：`deep_read_pipeline.py`、`literature_service.py`、`literature_screener.py`、
  `literature_notes.py`、`external_fetcher.py`、`kb_*.py`、`knowledge_base.py`、`knowledge_output.py`、
  `growth_engine.py`、`learning_engine.py`、`housekeeping.py`、`weekend_pipeline/`（输入端）
- 工作台基础：`copilot_engine.py`（重定位为工作台助手）、`web_server.py` + 路由、
  `session_manager.py`、`memory_manager.py`、`task_manager.py`、`skill_loader.py`、`skill_manager.py`、
  `llm_router.py`/`llm_gateway.py`、`hermes_bridge.py`、`step_usage.py`、`backup_manager.py`、
  `sync_engine.py`（重定向到 topics 域）、`state_sync.py`（适配）
- skill 层 5 个 SKILL.md：research-proposal / literature-reading / method-manual 继续服务深研链；
  nsfc-writing / quality-review 标注 legacy（仅供人工项目书场景）

### 7.3 Web 端

- 新增「课题工作台」页（questions/kickoff/ready/active 看板 + 启动包详情 + 启动/否决按钮）
- 旧生命周期/优化环页面保留只读入口（legacy），不再提供触发按钮
- 定位文案改写：林赛协作引擎 → 林赛研究工作台

---

## 8. 本轮更新的验收标准（对用户五项任务的完成定义）

1. **任务 0**：本设计文档存在且被 AGENTS.md 引用。
2. **任务 1**：`topic_pipeline.py` 六个子命令（register/deep-dive/assemble/check/activate/reject）
   + `--daily` 可运行；单测覆盖注册/组装/自检/晋级/否决路径。
3. **任务 2**：21 个 v7 存量课题全部迁入 research_topics/ 并通过迁移核对（原内容零丢失，
   迁移报告落 `memory/v8-migration-report.json`）。
4. **任务 3**：v7-only 脚本/测试归档完成，cron 拓扑与 §6.3 清单一致，监控对账通过。
5. **任务 4**：AGENTS.md / README / docs/ARCHITECTURE.md / docs/PROJECT-STRUCTURE.md / VERSION /
   CHANGELOG 全部反映 v8；`self_test --module` 通过（归档模块的旧测试同步移出）。
6. **任务 5**：README 与 Web 定位改为「林赛研究工作台」；工作台页上线；
   copilot_engine docstring/入口重定位；主动自动化仅剩文献链 + 每日深研 worker。

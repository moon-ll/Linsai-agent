# -*- coding: utf-8 -*-
"""课题启动包管线（v8）——启动包规范总则：目标需求、撰写规范、完善规范、仲裁标准（v8.0.208，单一真相源）。

为什么要它：writer 的提示词、修复的提示词、判官的评分口径三处各写各的——writer 被要求
「写全六要素」，判官却按「能不能开工」打分，退回的意见又没有说清改成什么样算解决。
2026-12-03 实测：23 个就绪包的方案 2.8–6.7 万字（不含空白），判官只看得到 5–10% 的节选；
2026-12-01/02 修一轮长一倍
（key-transient 的方案 17 KB → 38 → 55 → 95 → 105 KB），带仲裁缺口的重研多数要 1–3 轮。

启动包的目标需求（用户裁决：v8.0.0 定位、v8.0.191 达标含义、v8.0.197 读者、v8.0.208 出口审核
与规范）归纳在 PACKAGE_GOAL。三处口径都从这里取：

    deep_research._prompt   → scheme_standard() / problem_standard()       （撰写规范）
    gap_repair              → LIMIT_RULE / rewrite_note() / arbitral_note() （完善规范）
    arbiter                 → judge_rubric()                               （仲裁标准）

篇幅不是目的（用户裁决 2026-12-03）：目的是去掉冗余内容、规范内容和写作风格。按规范写，
方案自然在 8000 字以内；G3 的上限只是机械兜底。人读的总报告：docs/PACKAGE-STANDARD.md。

用法示例：
    from topic_pipeline.writing_standard import scheme_standard, judge_rubric
"""
from __future__ import annotations

import re
from typing import Dict, List, Tuple

from .constants import G3_SCHEME_MAX_CHARS

#: 启动包的目标需求——所有规范与标准的基准
PACKAGE_GOAL = (
    "启动包的读者是学生和辅助 agent：拿到包就能开工，不必回头问立项的人。它不是项目书——"
    "不写研究基础、工作条件、团队、经费；细节不必写全，但每一处细节都要指到能查到它的素材"
    "（文献 [ref:…]、知识库方法页 [[…]]）。达标的含义是「具备开始做的完整信息」："
    "问题准确清晰、意义明确、研究对象具体、方案可操作、方法完整可复现且有文献支撑。"
)

#: 问题定位（02_problem/problem.md）的建议篇幅（不含空白）。不是验收判据：限内的全文交给判官，
#: 超限的只给陈述 / 意义 / 对象的节选
PROBLEM_MAX_CHARS = 3000

#: 方案补充材料（相对课题目录）：主报告放不下的细节放这里，主报告一句指向（用户裁决 2026-12-03
#: 「整体结构可以由主报告 + 补充材料构成」）
SUPPLEMENT_REL = "03_scheme/scheme-supplement.md"

#: 冗余内容的清单——撰写规范「不写」、判官「规范简洁」一维据此点名
REDUNDANCY = (
    "① 背景复述、意义论证、文献内容转述（它们在 01_background 与 problem.md 里）；"
    "② 主报告里的推导过程与公式细节、参数全表、代码与运行日志（放进补充材料，主报告一句指向）；"
    "③ 同一内容多处重复（步骤里重抄口径表的阈值、首月路线重抄步骤）；"
    "④ 回应式段落、修改说明、自检记录、「本稿改了什么」的叙述；"
    "⑤ 项目书式内容（研究基础 / 工作条件 / 团队 / 经费 / 研究进展）；"
    "⑥ 不承载信息的空话（「具有重要科学意义」「有望推动领域发展」）。"
)

#: 写作风格——writer 与判官共用的几条
STYLE = (
    "用陈述句直接写做法与判据，每句话都承载动作、参数、判据或出处之一；"
    "同一事实只在一处定义（判据在口径表），其余地方引编号；术语统一，缩写首次出现给全称；"
    "标题与字段名按规范写（组装与 agent-brief 按它们识别）。"
)

#: 篇幅是结果，不是目标——方案 = 主报告 + 补充材料
LIMIT_RULE = (
    f"【篇幅是结果，不是目标】方案主报告 scheme.md（不含空白）≤ {G3_SCHEME_MAX_CHARS} 字：按规范写——"
    "写该写的、去掉冗余——自然在这个篇幅内。放不下的细节（推导、参数全表、文献详解、完整对照表）写进补充材料 "
    f"`{SUPPLEMENT_REL}`，主报告用一句「详见补充材料 §小节」指向；两个文件都不写冗余内容。"
    "上限是机械兜底，超出即退回（G3）：先把细节移进补充材料，再删冗余，不删步骤、不删判据、不改阈值。"
)


def _count_cmd(tdir) -> str:
    """writer 自己数字数的命令（agent 有 shell）。"""
    return (
        "python3 -c \"import re,pathlib;t=pathlib.Path('%s/03_scheme/scheme.md').read_text(encoding='utf-8');"
        "print('方案字数(不含空白):',len(re.sub(r'\\\\s','',t)))\"" % tdir
    )


def scheme_standard(tdir=None, restructure: bool = False) -> str:
    """B3 撰写规范：写什么、不写什么、怎么写；按这个顺序、用这些标题写。tdir 给出时附自检命令。

    restructure：这是把一份长方案整理成主报告 + 补充材料（内容都在手边，只是搬运与取舍）——落笔方式改为
    「先写齐、再按清单删」。2026-12-03 试压：按「逐节写、逐节压」的写法，writer 把七步打磨到预算内就花掉
    15 分钟，其余各节没来得及写。
    """
    n = G3_SCHEME_MAX_CHARS
    if not tdir:
        cmd = "\n"
    elif restructure:
        cmd = ("\n怎么落笔——先把主报告的全部节写齐（从补充材料 / 上一稿搬运、压缩，可以先超预算），"
               "再照【现状】清单把超预算的节删到预算内（判据只引口径表编号 + 一句通过条件；方法只留做法、"
               "关键参数与文献锚点），每删完一节数一次；不要在没写齐之前反复打磨某一步，也不要把全文写得很长"
               f"再整稿压缩。数字数：`{_count_cmd(tdir)}`。\n")
    else:
        cmd = (f"\n怎么落笔——逐步写、每写完一节就数字数：先只写口径表（> {BUDGETS['table'][1]} 字就缩），再逐步追加步骤（每步写完数一次，"
               f"超过每步预算立刻删到预算内再写下一步），然后写其余各节；不要先把全文写长再整稿压缩"
               f"（2026-12-03 实测压不下来）。写完全文再数一次：`{_count_cmd(tdir)}`；超了先把细节移进补充材料，"
               "再逐节对照下面的规范删冗余。\n")
    return (
        "【启动包撰写规范——先照规范写，篇幅是结果】\n"
        f"{PACKAGE_GOAL}\n"
        "【写什么：按此顺序、用这些标题；标题与字段名的写法不要改】\n"
        "0. 开头 ≤100 字：课题 ID、一句话问题（照抄 problem.md 的陈述）、一句适用范围。\n"
        "1. `## 判据口径表`（≤1000 字）：一张表，每行一条判据——编号（K1…）｜定义（对什么量、怎么算）｜"
        "阈值与比较（成功 / 失败分支都写）｜来源标签 [V] 已核实文献 / [P] 自设阈值 / [D] 需预研标定｜"
        "出处（[ref:bib 键] 或 [[知识库方法页]]）。它是判据的单一真相源，各步只引编号。"
        "[V] 必须给出处；[P] 给一句理由；[D] 给标定路径（哪一步、用什么数据、标不出来时怎么降级）。"
        "不得把自设值写成文献值。\n"
        "2. 步骤 `## S1 …` 到 `## Sn`（n = 3–7）：每步固定五个要素，写成加粗字段行——"
        "**方法**（做什么、用哪个方法并带文献锚点、关键参数及来源标签）、"
        "**输入**（从哪来：上一步的输出 / 数据 / 样品 / 算力，须是包内或公开可得的）、"
        "**输出**（交付物，具体到量 / 图 / 文件）、**判据**（引口径表编号，加本步一句量化通过条件）、"
        f"**预计工作量**。每步通常 500–{STEP_BUDGET_MAX} 字；步骤多时每步预算按 {G3_SCHEME_MAX_CHARS} 字反推"
        f"（7 步约 {step_budget(7)} 字/步）。\n"
        f"3. `## 里程碑与首月路线`（≤{BUDGETS['milestones'][1]} 字）：M1..Mk 各自的完成标志；首月每周做什么、需要什么准备。\n"
        f"4. `## 风险与备选路线`（≤{BUDGETS['risks'][1]} 字）：每个关键步骤一条——风险 → 触发条件（量化）→ 备选做法。\n"
        f"5. `## 预期结果与成功图景`（400–{BUDGETS['expected'][1]} 字，须量化）：预期看到的信号与数值范围；成功什么样、"
        "失败什么样，各自下一步做什么。学生拿实际结果对照它。\n"
        f"6. `## 启动阅读路线`（≤{BUDGETS['reading'][1]} 字）：三个小标题 `### 背景入门` / `### 方法与实现` / `### 结果分析与对照`，"
        "每组 ≥2 条 [ref:bib 键]，每条一句「读它拿什么」。理论课题以数值模拟方法文献为主，"
        "实验文献放在「后续计划」并注明。\n"
        f"7. `## 前置要求`（≤{BUDGETS['prereq'][1]} 字）：知识背景（先读哪几篇）、工具与环境（软件、算力、样品 / 装置）。\n"
        f"8. `## 遗留项`（≤{BUDGETS['leftover'][1]} 字）：仍待定的事项与确定路径；没有就写「无」"
        "（对管线的意见、修改说明不写在这里，写课题目录的 `pipeline-notes.md`）。\n"
        f"9. 补充材料 `{SUPPLEMENT_REL}`（可选）：主报告放不下的细节——推导、参数全表、文献详解、完整对照表——"
        "写在这里，小节标题写清，主报告用一句「详见补充材料 §小节」指向；没有这类细节就不建这个文件。"
        "补充材料里同样不写冗余内容。\n"
        f"【不写什么：冗余内容，出口审核会逐段点名】{REDUNDANCY}\n"
        "【怎么写：写作风格】" + STYLE + "\n"
        "【质量规范】① 可判定：每个判据写明对什么量、怎么算、阈值、比较方向，成功与失败分支都有。"
        "② 有出处：每步方法带 [ref:bib 键] 或 [[实存知识库方法页]]；阈值带来源标签；"
        "不得凭记忆写文献与数值，检索池与知识库里没有的不写。"
        "③ 可开工：每步能独立执行，输入拿得到、输出交得出来。"
        "④ 闭环不循环：验证用的参照（对照数据、独立模型、留出集）须独立于被验证的对象，写明独立性来自哪里。\n"
        f"{LIMIT_RULE}{cmd}"
    )


def problem_standard() -> str:
    """B2 撰写规范：问题定位六节、建议篇幅。"""
    return (
        "【问题定位撰写规范——按此顺序、用这些标题写】\n"
        f"{PACKAGE_GOAL}\n"
        f"全文（不含空白）建议 ≤ {PROBLEM_MAX_CHARS} 字，各节预算：\n"
        "① 问题一句话陈述（≤150 字）：一个可判定的问句；紧随「判定性说明」——答案有哪些分支"
        "（如三值答案）、各分支由什么观测量区分。\n"
        "② 为什么是这个问题（现状与空白，≤5 段、≤1200 字，带文献锚点）：现状 → 空白 → 为什么值得做"
        "（答案的两个方向都有价值）。\n"
        "③ 研究对象与范围（≤300 字）：体系 / 材料 / 样品、观测量、范围边界（不做什么），具体到能开工。\n"
        "④ 新颖性对照（≥3 条，每条 ≤150 字）：对方做了什么、本课题不同在哪；含本库最近的几个课题。\n"
        "⑤ 可检验判据（3–5 条）：带 [V] / [P] / [D] 来源标签；与方案的判据口径表同编号、同阈值。\n"
        f"【不写】冗余内容：{REDUNDANCY}【怎么写】{STYLE}\n"
    )


def judge_rubric() -> str:
    """仲裁标准：六个维度各自看什么、几分算什么、哪些不算缺陷、意见怎么写。与撰写规范同源。"""
    return (
        "【评分口径】5 = 完全满足、无可补强；4 = 满足、有可不阻塞开工的细节可补强；"
        "3 = 有一处不满足、开工前必须补；≤2 = 实质缺失、据此无法开工。\n"
        "· 问题清晰：一句话陈述是一个可判定的问句；判定性说明给出答案分支与区分它们的观测量；"
        "没有并列的第二个问题。\n"
        "· 意义明确：现状、空白、为什么值得做说清了；答案的两个方向都有价值。\n"
        "· 对象具体：体系或样品、观测量、范围边界写明——实验课题的实验对象定名，"
        "理论课题的模型与参数来源写明。\n"
        "· 方案可操作：每步方法 / 输入 / 输出 / 判据 / 工作量齐全；输入是包内或公开可得的；"
        "输出具体；判据对什么量、怎么算、阈值、成功与失败分支都有；验证参照独立于被验证对象"
        "（循环验证算缺陷）；关键风险有触发条件与备选。\n"
        "· 方法可复现：每步方法带文献或方法页出处；阈值带来源标签，[V] 有出处、[P] 有理由、"
        "[D] 有标定路径与降级规则。\n"
        f"· 规范简洁：没有规范不要求的内容——{REDUNDANCY}标题与字段名按规范，{STYLE}"
        "有冗余就点名到段（位置 + 哪一类冗余），退回删除——审的是冗余与规范，不是字数。\n"
        "【不算缺陷——不要为此扣分】篇幅精简、细节指向素材而没有展开；[P] / [D] 已说明理由或标定路径；"
        "带「……（节选）」标记的截断。\n"
        "【算缺陷】判据不可判定或只有成功分支；方法无出处；循环验证；研究对象未钉死；"
        "阈值没有任何依据也没有标定路径；步骤缺要素、无法独立执行；规范列出的冗余内容。\n"
        "【意见的写法】这是出口审核：pass 才放行，weak / fail 会连同 gaps 退回修改。gaps 只写导致某一维"
        "不到 4 分的问题，每条写清：位置（S 几 / 哪一节）+ 缺什么（或是哪一类冗余）+ 改成什么样才算解决——"
        "修改的人照着改，下一轮审核照着核。不阻塞开工的改进写进 suggestions（没有就给空列表）。"
    )


#: 主报告各节的预算（不含空白）。合计须给步骤留出篇幅：n 步时每步 ≤ step_budget(n)——
#: 2026-12-03 试压发现初版预算自相矛盾（7 步 × 800 + 其余各节 = 9,350 > 8,000），writer 照着写必超
BUDGET_HEADER = 100
BUDGETS = {
    "table": ("判据口径表", 1000), "milestones": ("里程碑与首月路线", 400), "risks": ("风险与备选路线", 300),
    "expected": ("预期结果与成功图景", 650), "reading": ("启动阅读路线", 500), "prereq": ("前置要求", 250),
    "leftover": ("遗留项", 100),
}
STEP_BUDGET_MAX, STEP_BUDGET_MIN = 800, 400


def step_budget(n_steps: int) -> int:
    """n 个步骤时每步的字数预算：从上限里扣掉开头与其余各节，均分给步骤，夹在 400–800 之间。"""
    fixed = sum(b for _label, b in BUDGETS.values())
    return max(STEP_BUDGET_MIN, min(STEP_BUDGET_MAX,
                                    (G3_SCHEME_MAX_CHARS - BUDGET_HEADER - fixed) // max(1, int(n_steps or 1))))
_STEP_KEY_RE = re.compile(r"^S\d+$")
_HEAD_RE = re.compile(r"^(#{1,6})\s+(.*\S)\s*$")


def _section_key(title: str) -> str:
    """标题 → 主报告里的节（与各节预算对号）；对不上的以 other: 开头（不进主报告，不列预算）。"""
    for key, words in (("table", ("口径表", "判据表")), ("milestones", ("里程碑", "首月", "排期", "开工路线")),
                       ("risks", ("风险", "备选")), ("expected", ("预期", "成功图景")),
                       ("reading", ("阅读路线", "启动文献")), ("prereq", ("前置", "知识背景", "工具与环境")),
                       ("leftover", ("遗留",))):
        if any(w in title for w in words):
            return key
    return "other:" + title[:20]


def budget_report(text: str) -> str:
    """当前稿各节的字数 / 预算，以及超出的量——给 writer 一张「按这张表删」的清单（零 LLM）。

    2026-12-03 试压：writer 知道全文超了多少，却一小口一小口地删（19,676 → 19,353）；把「哪一节超了多少」
    直接列出来，删起来才有抓手。步骤按步骤号归并，节按标题关键词归类；归不进主报告的节不列。
    """
    from .acceptance import _STEP_LINE_RE
    ns = lambda s: len(re.sub(r"\s", "", s))  # noqa: E731
    lines = (text or "").split("\n")
    heads: List[Tuple[int, int, str]] = []
    in_fence = False
    for i, line in enumerate(lines):
        s = line.lstrip()
        if s.startswith("```") or s.startswith("~~~"):
            in_fence = not in_fence
        m = _HEAD_RE.match(line) if not in_fence else None
        if m:
            heads.append((i, len(m.group(1)), m.group(2)))
    sizes: Dict[str, int] = {}
    order: List[str] = []
    for k, (i, level, title) in enumerate(heads):
        sm = _STEP_LINE_RE.match("#" * level + " " + title) if level <= 3 else None
        if sm:
            key = f"S{sm.group(1)}"
        elif level == 2:
            key = _section_key(title)
        else:
            continue
        # 归不进主报告的节只算它自己的引言（到下一个任意级别的标题），免得把底下的步骤重复计一遍
        same_or_higher = level
        stop = (lambda lv2: True) if key.startswith("other:") else (lambda lv2, _l=same_or_higher: lv2 <= _l)
        end = next((i2 for i2, lv2, _t in heads[k + 1:] if stop(lv2)), len(lines))
        n = ns("\n".join(lines[i:end]))
        if key not in sizes:
            order.append(key)
            sizes[key] = 0
        sizes[key] += n
    if not order:
        return ""
    rows: List[Tuple[str, int, int]] = []
    per_step = step_budget(sum(1 for k in order if _STEP_KEY_RE.match(k)))
    for key in order:
        if _STEP_KEY_RE.match(key):
            rows.append((f"步骤 {key}", per_step, sizes[key]))
        elif key in BUDGETS:
            rows.append((BUDGETS[key][0], BUDGETS[key][1], sizes[key]))
        else:
            rows.append((key[6:] + "（不进主报告）", 0, sizes[key]))
    listed = sum(n for _l, b, n in rows if b)
    # 主报告该有而当前稿没有的节（上一稿写了一半 / 原稿没单列）：列出来，字数记 0
    missing = [BUDGETS[k][0] for k in BUDGETS if k not in order]
    rows.extend((label, BUDGETS[k][1], 0) for k, label in zip([k for k in BUDGETS if k not in order], missing))
    over = [f"{label} {n} / {budget}（超 {n - budget}）" for label, budget, n in rows if budget and n > budget]
    head = (f"【现状——按这张表删】当前稿里进主报告的各节合计 {listed} 字（主报告上限 {G3_SCHEME_MAX_CHARS} 字），"
            "另有一些节不进主报告。各节字数 / 预算：\n"
            + "\n".join(f"· {label} {n} / {budget or '—'}" + ("（缺）" if budget and n == 0 else "")
                        for label, budget, n in rows))
    if over:
        head += ("\n超预算的节：" + "；".join(over) + "。把超预算的节删到预算以内（判据只引口径表编号 + 一句通过条件；"
                 "方法只留做法、关键参数与文献锚点；其余细节已在补充材料）；没超的不动。")
    else:
        head += "\n各节都在预算内：保持这个详略。"
    if missing:
        head += ("\n缺的节：" + "、".join(missing) + "——从补充材料的对应内容压到预算以内写进主报告"
                 "（规范见下）。")
    return head


def rewrite_note(archived_scheme, supplement, trim: bool = False) -> str:
    """方案主报告超出篇幅上限（G3）时追加到重研提示词：原稿全文已由管线转入补充材料，
    writer 只写主报告、顺手清掉补充材料里的冗余。

    trim=True：补充材料上一轮已经建好，这一稿只差篇幅——只删不写（按【现状】清单把超预算的节删到预算内）。
    """
    if trim:
        return (
            "【只做修补——主报告 + 补充材料已就位】上一稿已整理成主报告 scheme.md + 补充材料（上一稿已归档在 "
            f"{archived_scheme}；补充材料 {supplement} 已建好）。这一稿只做修补，不重写：① 上面列的验收缺口逐条解决；"
            "② 照下方【现状——按这张表删】的清单：超预算的节删到预算以内（判据只引口径表编号 + 一句通过条件；"
            "方法只留做法、关键参数与文献锚点；输入 / 输出只留清单式短语；删下来的细节补充材料里已有的不再抄，"
            "没有的并入补充材料对应小节）；标「缺」的节从补充材料的对应内容压到预算以内写进主报告（规范见下）；"
            "没点名、没超预算的节一个字不动。不合并步骤、不删步骤、不删要素、不删判据、"
            f"不改任何阈值数值。每改完一节数一次（命令见下方规范），全文不含空白 ≤ {G3_SCHEME_MAX_CHARS} 字才算完。\n"
            f"· 文风：{STYLE}\n"
        )
    return (
        "【整理成主报告 + 补充材料——去冗余，不是压字数】上一稿超出方案主报告的篇幅上限，"
        "原因是把细节都写进了同一份稿子。原稿全文已转入补充材料 "
        f"{supplement}（先读它；原稿另归档在 {archived_scheme}）。只做下面三件事：\n"
        f"① 写主报告 scheme.md（全文不含空白 ≤ {G3_SCHEME_MAX_CHARS} 字，按下方撰写规范的节与字段写）。"
        "先按预算列提纲再写（各节预算见下方【现状】清单）：口径表 ≤1000、里程碑 ≤400、风险 ≤300、预期结果 ≤650、"
        "阅读路线 ≤500、前置 ≤250、遗留 ≤100，每步 ≤ 按步骤数反推的步骤预算。主报告里都要有：全部步骤及其五个要素、每步方法的文献锚点、"
        "首月路线、预期结果、启动阅读路线三组、前置要求；判据口径表保留各步引用的编号与阈值"
        "（措辞可缩、同义行可并，完整的表与标定说明留在补充材料）。每个步骤写做法与判据，推导、参数全表、"
        "文献详解不展开，写一句「详见补充材料 §小节名」。不合并步骤、不删步骤、不删判据、不改任何阈值数值。\n"
        "② 整理补充材料：删去冗余——修改说明、回应式段落、自检记录、对管线的意见、项目书式内容，"
        "以及与 problem.md / 文献地图重复的背景与意义复述；推导、参数全表、文献详解、完整对照表等细节保留，"
        "小节标题保持可被主报告引用。\n"
        "③ 怎么落笔——先把主报告的全部节写齐（从补充材料搬运、压缩，可以先超预算），再照下方【现状】清单"
        "把超预算的节删到预算以内（判据只引口径表编号 + 一句通过条件；方法只留做法、关键参数与文献锚点），"
        f"每删完一节数一次（命令见下方规范）；全文不含空白 ≤ {G3_SCHEME_MAX_CHARS} 字才算完。"
        "不要在没写齐之前反复打磨某一步，也不要把全文写得很长再整稿压缩——2026-12-03 实测都走不通"
        "（整稿写 19,676 字，重写一遍只减到 19,353；逐节打磨 15 分钟没写齐）。\n"
        f"· 文风：{STYLE}\n"
        # 篇幅规则（LIMIT_RULE）不在这里重复：方案撰写规范 scheme_standard() 自带，且附自检命令
    )


def _self_check() -> None:
    assert G3_SCHEME_MAX_CHARS == 8000
    s = scheme_standard()
    for head in ("## 判据口径表", "## S1", "## 里程碑与首月路线", "## 风险与备选路线",
                 "## 预期结果与成功图景", "## 启动阅读路线", "### 背景入门", "### 方法与实现",
                 "### 结果分析与对照", "## 前置要求", "## 遗留项", "**方法**", "**判据**"):
        assert head in s, head
    assert "篇幅是结果" in s and "不写什么" in s and "写作风格" in s
    assert SUPPLEMENT_REL in s, "撰写规范交代补充材料放哪"
    assert "scheme.md').read_text" in scheme_standard("/tmp/x")
    r = judge_rubric()
    assert "规范简洁" in r and "循环验证" in r and "suggestions" in r and "不是字数" in r
    rn = rewrite_note("/tmp/a/_attempts/T/03_scheme/scheme.md", "/tmp/a/" + SUPPLEMENT_REL)
    assert "去冗余，不是压字数" in rn and "主报告" in rn and SUPPLEMENT_REL in rn
    rt = rewrite_note("/tmp/a/_attempts/T/03_scheme/scheme.md", "/tmp/a/" + SUPPLEMENT_REL, trim=True)
    assert "只做修补" in rt and "一个字不动" in rt and "不删步骤" in rt and "标「缺」的节" in rt
    assert "② 主报告里的推导过程" in r, "冗余清单在判官口径里"
    rep = budget_report("# 方案分解：甲\n\n## 判据口径表\n\n| a |\n|---|\n" + "| K1 x |\n" * 80
                        + "\n## 一、方案总述\n总述。\n### S1 样品\n" + "细节。" * 300 + "\n### S1.2 判据\n判据。\n"
                        + "\n### S2 测量\n测量。\n## 二、里程碑与首月路线\n第一周。\n## 三、风险与备选路线\n风险。\n"
                        + "```\n# 不是标题\n```\n## 附录\n不进主报告。\n")
    assert "步骤 S1" in rep and "步骤 S2" in rep, rep
    assert "判据口径表" in rep and "里程碑与首月路线" in rep and "风险与备选路线" in rep
    assert "附录（不进主报告）" in rep and "不是标题" not in rep
    assert "超 " in rep and "按这张表删" in rep
    assert "（缺）" in rep and "缺的节：预期结果与成功图景" in rep, "该有而没有的节也要列出来"
    assert budget_report("") == ""
    print("✓ topic_pipeline.writing_standard 自检通过")


if __name__ == "__main__":
    _self_check()

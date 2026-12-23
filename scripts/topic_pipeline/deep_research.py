# -*- coding: utf-8 -*-
"""课题启动包管线（v8）——单遍深度研究（B1 背景调研 → B2 问题定位 → B3 方案分解）。

替代 v7 多轮优化环：每个课题一次单遍深研，不做多轮迭代优化。三步分别派给
researcher / analyst / writer profile，skill 纪律经 skill_loader 注入
（research-proposal / literature-reading / method-manual），产物落课题目录；
每步完成后做产物存在性校验，缺失即停（缺口留待下一次深研补齐）。

用法示例：
    python3 scripts/topic_pipeline.py --deep-dive general-mos2-hhg-20261116 --steps background,problem,scheme
"""
from __future__ import annotations

import os
import re
from pathlib import Path
from typing import Any, Dict, List, Optional

from . import state
from .card import append_card_event, set_card_problem
from .constants import (
    PROJECT_ROOT,
    STEP_ARTIFACTS,
    STEP_PROFILE_MAP,
    STEP_TIMEOUTS,
)
from .hermes_runner import is_transient_error, run_hermes
from .wall_budget import STEP_ESTIMATE_S
from .writing_standard import (
    main_report_standard,
    problem_standard,
    scheme_standard,
    supplement_standard,
)

# skill 注入节前缀（fail-open：skill 缺失时注入块为空，prompt 仍完整可用）
# v8.0.1 校正：前缀须含 SKILL.md 节标题的中文序号（extract_section 匹配 "## <prefix>"）。
# 2026-11-17 全量验证发现旧前缀全部未命中（fail-open 掩盖，注入块静默为空）。
# v8.0.208：方案步不再注入 research-proposal 的「五、质量递进链」——那一节讲的是 v7 的
# 「设想 → 优化轮（writer-critic 对抗）→ 人工验收」多轮优化环，与 v8 单遍深研 + 出口审核不是一回事，
# 注入进去只会把 writer 往项目书式的篇幅上带。撰写规范改由 writing_standard.scheme_standard 给出。
_SKILL_INJECTIONS = {
    "background": [
        ("literature-reading", ["一、五维笔记", "四、通用纪律"]),
    ],
    "problem": [
        ("research-proposal", ["〇、产出定位", "一、操作性五问"]),
    ],
    "scheme": [
        ("research-proposal", ["二、方案六要素模板"]),
        ("method-manual", ["二、判据口径表", "三、参数溯源"]),
    ],
}


def _skill_block(step: str) -> str:
    try:
        import skill_loader
        parts = []
        for name, prefixes in _SKILL_INJECTIONS.get(step, []):
            parts.append(skill_loader.inject_block(name, prefixes))
        return "\n".join(p for p in parts if p)
    except Exception:
        return ""


def _load_card_fields(tdir: Path) -> Dict[str, Any]:
    from .card import parse_card
    return parse_card(tdir / "topic-card.md")


#: 背景目录里的过程文档（不是文献材料），不给「先读」提示
_BG_PROCESS_DOCS = frozenset({"gap-report.md", "direction-calibration.md"})


def _bg_hint(tdir: Path) -> str:
    """问题定位步的「先读」提示：列出课题目录里实际存在的背景材料（绝对路径）。

    v8 原生包是 01_background/literature-map.md，v7 迁移包是 reading-notes.md + notes/；
    此前提示词只写 literature-map.md，修复存量迁移包时 agent 可能找不到材料。
    """
    bg = tdir / "01_background"
    names: List[str] = []
    if bg.exists():
        for p in sorted(bg.rglob("*.md")):
            if p.name in _BG_PROCESS_DOCS or p.name.endswith("-source.md"):
                continue
            try:
                if p.stat().st_size < 800:
                    continue
            except OSError:
                continue
            names.append(str(p))
    return "、".join(names[:12]) if names else "（01_background/ 下暂无背景材料，请先检索）"


def _existing_topics_hint(tdir: Path) -> str:
    """问题定位步附上本库既有课题清单（编号 ｜ 标题 ｜ 一句话问题），供新颖性对照直接使用。

    此前只写「与 research_topics/ 下的其它课题做对照」，agent 得逐个打开课题目录——
    生产实测这一步 11–13 分钟（2026-11-27），且容易只对照到最近的几个。
    """
    try:
        data = state.load_state()
    except Exception:  # noqa: BLE001
        return ""
    rows: List[str] = []
    for tid, rec in sorted((data.get("topics") or {}).items()):
        if tid == tdir.name or not isinstance(rec, dict):
            continue
        title = re.sub(r"\s+", " ", str(rec.get("title") or ""))[:50]
        problem = re.sub(r"\s+", " ", str(rec.get("problem") or ""))[:110]
        rows.append(f"- {tid} ｜ {title} ｜ {problem}")
    return "\n".join(rows)


def _is_restructure(note: Optional[str]) -> bool:
    """这份附言是不是「把长方案整理成主报告 + 补充材料」（首次整理，或整理过之后的只做修补）。"""
    n = note or ""
    return "【整理成主报告" in n or "【只做修补" in n


def _prompt(step: str, tdir: Path, fields: Dict[str, Any], note: Optional[str] = None) -> str:
    """构造深研派活 prompt（中文自然语言，产物契约明确）。

    Args:
        note: 追加在任务说明之前的附加说明（v8.0.167 缺口定向重研：上次验收未通过的原因）
    """
    problem = fields.get("problem", "")
    title = fields.get("title", "")
    common_head = (
        f"你是林赛研究工作台的深度研究执行者。课题目录：{tdir}\n"
        f"课题：{title}\n一句话问题：{problem}\n\n"
        f"【v8 纪律】这是单遍深度研究（课题启动包生产），不是项目书撰写："
        f"聚焦一个具体问题，交付可直接推进研究的方法和路线；不做多轮展开，"
        f"不写申请书式篇幅；引用必须真实可溯源（检索池/知识库页），"
        f"池中无记录不得写入，禁止凭记忆杜撰文献与数值。\n"
        f"课题卡：{tdir / 'topic-card.md'}（先读）\n"
        f"【写入边界】只写课题目录 {tdir} 里的文件。项目代码、脚本、配置、知识库一律不改——觉得管线哪里不对，"
        # v8.0.208：管线观察不进方案——此前让写进「遗留项」，writer 把核实文献的备注写进去，篇幅随之超限
        f"写进课题目录下的 `pipeline-notes.md`（不要写进方案或补充材料），不要动手改（改了会被护栏回滚并留档）。"
        # v8.0.209：并发时两个 agent 在系统临时目录用同样的通用名写脚本，执行到对方的脚本就改坏了对方的课题
        # （2026-12-03 实际发生：houston 的 agent 跑了 berry-mnps3 的 agent 留下的 /tmp/trim8.py）
        f"临时脚本写到系统临时目录、不要放进项目目录，文件名必须带课题 ID 前缀（如 `/tmp/{tdir.name}-trim.py`），"
        f"不要用 `trim.py` 这类通用名；执行前先确认脚本是你自己写的。\n"
    )
    if note:
        common_head += "\n" + note.rstrip() + "\n\n"
    if step == "background":
        return common_head + (
            "任务（B1 背景调研）：产出 01_background/literature-map.md——\n"
            "① 领域地图：该问题所在方向的现状脉络（≥4 段，每段带文献锚点 [ref:N]）；\n"
            "② 核心文献组：≥15 篇关键文献（含 ≥5 篇近 24 个月），每篇给出：出处、"
            "与本问题的关系一句话、关键数值/结论（原样保留并注明出处）；\n"
            "③ 核心文献组与知识库关联是方案与学生的素材来源：方案里的阈值与方法出处会指向这里，"
            "关键数值与参数要原样保留并注明出处；\n"
            # v8.0.167：写法与 citations / acceptance 实际认的格式逐条对应——2026-11-27 首个真实
            # 深研包按旧写法产出了 163 个 [ref:N] 与逐条定义行，却没有任何机制建立 N→bib 键的对应
            "④ 检索到的文献条目同步写入 04_references/references.bib：每个条目含 "
            "`source = {KB页名|raw/papers路径|检索来源}` 溯源字段，且 note 字段以本条的 [ref:N] 开头；"
            "未被正文引用的条目不要写入（A4 要求 ≥60% 的条目被正文实际引用）；\n"
            "⑤ 文献地图末尾给出编号文献表：每条一行「[ref:N] 第一作者 et al., 期刊 卷, 页 (年份) "
            "— arXiv:ID 或 DOI」，N 与正文引用一一对应（验收据此把 [ref:N] 对到 bib 条目）。\n"
            "可用工具：多源学术检索与本地知识库检索。完成后写文件，不重复粘贴全文。\n"
            "【时间预算】本步限时 40 分钟：先完成检索骨架并尽早把 literature-map.md 与 references.bib "
            "落盘（先写后补），避免超时零产物。\n"
            + _skill_block("background")
        )
    if step == "report":
        # v8.0.209：主报告是面向交付的申请书体文档，common_head 里「不写申请书式篇幅」
        # 针对的是 B1–B3 的启动包机器件，对本步不适用——这里显式豁免。
        return common_head + (
            "【本步豁免】上面的「不写申请书式篇幅 / 不做项目书」纪律针对 B1–B3 机器件；"
            "本步是面向学生与用户的最终交付主报告，按申请书文体写连续论证。"
            "「申请人无关」（不写研究基础/工作条件/团队/经费）与「引用真实可溯源」仍然适用。\n"
            "任务（B4 主报告撰写）：先读 02_problem/problem.md、01_background/literature-map.md、"
            f"03_scheme/scheme.md、04_references/references.bib，产出 {tdir / 'research-report.md'}。\n"
            + main_report_standard()
            + "先读 references/nsfc-templates/ 下三份获资助项目书（原创探索/青年/面上）体会论证文风——"
            "文献是论证中的佐证，按物理逻辑推进而不是按论文排列；正文用长段落，"
            "不写双层小标题与大量表格。\n"
            # v9.0.29：先写后补——2026-12-21 实测主报告步也可能把 40 分钟全花在核验上、
            # 正文一个字没写（agent 最后一句是「核验完就开始写正文」）。
            "【时间预算】本步限时 40 分钟：**前 15 分钟必须先把五个一级标题下的正文全部写出来并落盘**"
            "（每段先写到能读的粗稿，引用先用已核实的条目），落盘之后再回头补核验与细节；"
            "不要把整段时间花在逐条核验上——核验只做必须的少数几处，其余按「引用要核得上」写，"
            "拿不准的标注「待补核」，不要凭记忆写文献与 DOI。\n"
            + _skill_block("scheme")
        )
    if step == "supplement":
        return common_head + (
            "任务（B5 补充材料撰写）：先读 02_problem/problem.md、01_background/literature-map.md、"
            f"03_scheme/scheme.md、03_scheme/scheme-supplement.md、03_scheme/kb-methods-pack.md、"
            f"04_references/references.bib，以及主报告 {tdir / 'research-report.md'}（沿用其文献编号），"
            f"产出 {tdir / 'research-report-supplement.md'}。\n"
            + supplement_standard()
            + "方法素材：检索 knowledge/wiki/methods/ 与论文方法卡，把方法的实质内容"
            "（定义、公式、模型构造、物理内涵）写进文档——[[方法页]] 只作口径与出处，"
            "不能替代正文里的公式与推导；检索池与知识库里没有的数值如实标「待补核」，不得编造。\n"
            # v9.0.29：先写后补——2026-12-21 实测两个包各跑满 45 分钟零产出：agent 把整段时间
            # 花在 CrossRef 核验、知识库页存在性检查与 web_search 上，最后一句是
            # 「核验完就开始写正文」，正文一个字没写。补充材料步此前没有「先写后补」纪律
            # （背景调研步一直有，见下）。
            "【时间预算】本步限时 45 分钟：**前 20 分钟必须先把全部小节写出来并落盘**——"
            "每个理论对象与方法按「原理—公式—数值实现—操作步骤」四层各写一段粗稿，"
            "引用与 [[方法页]] 先用已知的，缺的留「待补核」；落盘之后再回头做核验与精修。"
            "严禁把整段时间花在逐条核验上：核验只做必须的少数几处（最多 5 分钟），"
            "其余时间用来写正文。写完一节存一节，别等全部写完再存。\n"
            + _skill_block("scheme")
        )
    if step == "problem":
        return common_head + (
            f"任务（B2 问题定位）：先读背景材料（绝对路径）：{_bg_hint(tdir)}；"
            f"产出 {tdir / '02_problem' / 'problem.md'}——\n"
            # v8.0.208：结构、预算与质量要求由撰写规范给出（与仲裁评分口径同源）
            + problem_standard()
            # v8.0.164：写法与验收口径 A2 逐条对应——陈述须是可判定的问句，
            # 新颖性对照须是有标题、有条目的实质对照（只写「待深研补齐」不算）
            + "⑥ 引用写法：正文用 [ref:<bib 键>] 引用 04_references/references.bib 的条目；若另用标签"
            "（如 [R1]），须在文末给出「引用索引」表：| [R1] | 文献 | bib 键 | 用到的关键事实 |。"
            "池中无记录的文献不得写入。\n"
            "\n【本库既有课题清单】（新颖性对照须挑出最近的几个逐一对照；不必再逐个打开课题目录）\n"
            + _existing_topics_hint(tdir) + "\n"
            + _skill_block("problem")
        )
    if step == "scheme":
        return common_head + (
            "任务（B3 方案分解）：先读 02_problem/problem.md 与 01_background/ 的领域地图，"
            f"产出 {tdir / '03_scheme' / 'scheme.md'}。\n"
            # v9.0.5：只有文献才写 [ref:…]。2026-12-05 实测：writer 把判据编号与符号也包成引用标记
            # （[ref:K6]、[ref:U]、[ref:26]），验收按悬空引用判 A4 不过——那一轮重研白跑。
            "【引用只给文献】[ref:…] 只用来指 04_references/references.bib 里的条目。"
            "判据编号（K1、K6、C3、阈值编号）与符号（U、E、ξ、Δω_n）不是文献，不要写成 [ref:K6]、"
            "[ref:U] 这类标记——直接写 K6、U 即可。数字角标（如 [26]）只有在文末的编号文献表里有"
            "对应条目时才能用。\n"
            # v8.0.208：按启动包撰写规范写（结构 / 篇幅预算 / 质量规范 / 自检），与仲裁评分口径同源。
            # 此前只列七条内容要求、没有篇幅，2026-12-03 实测 23 个包的方案 2.8–6.7 万字（不含空白）。
            + scheme_standard(tdir, restructure=_is_restructure(note))
            + "方法学素材：检索 knowledge/wiki/methods/ 与论文方法卡——方案的参数出处指向它们"
            "（[[方法页]]），参数表不抄进方案。\n"
            "同步更新 04_references/references.bib（新增引用的条目含 source = {…} 溯源字段；"
            "bib 只登记论文，库内方法页 / 概念页在正文用 [[methods/…]] 等链接引用即可）。\n"
            "技能材料里的样例讲的是要素齐备，不是篇幅——篇幅以本规范的预算为准。\n"
            + (("【时间预算】本次限时 40 分钟（把长方案整理成主报告 + 补充材料，比常规重研多 15 分钟）："
                "先把主报告的全部节写齐（可以先超预算），再照【现状】清单把超预算的节删到预算内，每删完一节"
                "数一次；不要在没写齐之前反复打磨某一步，也不要为校准数值跑模拟。\n") if _is_restructure(note) else
               ("【时间预算】本步限时 35 分钟：第 10 分钟前先写出完整骨架（各节标题 + 每步五要素）并落盘，"
                "再补内容。提案阶段要的是可执行的判据与出处，不是校准好的数值——阈值取文献基准或解析估计"
                "并写明出处；确需数值核对只做一两分钟量级的检查，不要为校准阈值自己成套地跑模拟实验。\n"))
            + _skill_block("scheme")
        )
    raise ValueError(f"未知深研步骤: {step}")


def _cfg() -> Dict[str, Any]:
    """workbench.json（深研侧只读一个开关；不经 daily._config，以免循环导入）。"""
    from common import load_json
    return load_json(PROJECT_ROOT / "memory" / "config" / "workbench.json", default={}) or {}


def _set_running(topic_id: str, pid: int, step: str = "") -> None:
    """标记「深研进行中」（pid + 时间 + 当前步骤），供人工复检判断是否只做预览。

    v9.0.27：带上当前步骤——进程被墙杀 / 崩溃时 finally 清标记被跳过，残留标记里的 step
    就是「哪一步被打断」的证据；续跑据此把那一步的产物归档重做，不把半截文件当成已完成。
    """
    with state.state_lock():
        data = state.load_state()
        state.upsert_topic(data, topic_id, {"deep_dive_running": {
            "at": state._now(), "pid": pid, "step": step or ""}})
        state.save_state(data)


def _clear_running(topic_id: str) -> None:
    try:
        with state.state_lock():
            data = state.load_state()
            rec = state.get_topic(data, topic_id)
            if rec and rec.get("deep_dive_running"):
                rec.pop("deep_dive_running", None)     # upsert_topic 会忽略 None，须直接删字段
                state.save_state(data)
    except Exception:  # noqa: BLE001 —— 清标记失败不影响深研结果
        pass


#: 被打断的步骤要归档重做的产物。不含 references.bib：方案步被打断不该把背景步攒下的文献条目
#: 一起搬走（writer 重写方案时补不回来）；与 gap_repair.RESEARCH_TARGETS 同一口径。
_ARCHIVE_ON_INTERRUPT = {
    "background": ["01_background/literature-map.md"],
    "problem": ["02_problem/problem.md"],
    "scheme": ["03_scheme/scheme.md"],
    "report": ["research-report.md"],
    "supplement": ["research-report-supplement.md"],
}


def _interrupted_step(topic_id: str) -> str:
    """上一跑被打断时正在做的步骤名（残留 running 标记且 pid 已死才算；pid 活着是本机正在深研）。"""
    rec = state.get_topic(state.load_state(), topic_id) or {}
    run = rec.get("deep_dive_running")
    if not isinstance(run, dict) or deep_dive_in_progress(topic_id):
        return ""
    return str(run.get("step") or "")


def _archive_step(tdir: Path, step: str, stamp: str) -> List[str]:
    """把该步现有产物移入 _attempts/<时间戳>/（归档不删除），使深研把它当作缺口重做。"""
    moved: List[str] = []
    for rel in _ARCHIVE_ON_INTERRUPT.get(step, []):
        src = tdir / rel
        if not src.exists():
            continue
        dst = tdir / "_attempts" / stamp / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        src.rename(dst)
        moved.append(rel)
    return moved


def _mark_interrupted(topic_id: str, info: Dict[str, Any]) -> None:
    """记「深研中断待续」（v9.0.27）：预算用尽主动收尾 / 步骤被预算掐断时写，队列据此续跑。"""
    with state.state_lock():
        data = state.load_state()
        state.upsert_topic(data, topic_id, {"deep_dive_interrupted": info})
        state.save_state(data)


def _clear_interrupted(topic_id: str) -> None:
    try:
        with state.state_lock():
            data = state.load_state()
            rec = state.get_topic(data, topic_id)
            if rec and rec.get("deep_dive_interrupted"):
                rec.pop("deep_dive_interrupted", None)   # upsert_topic 忽略 None，须直接删字段
                state.save_state(data)
    except Exception:  # noqa: BLE001 —— 清标记失败不影响深研结果
        pass


def deep_dive_in_progress(topic_id: str) -> bool:
    """该课题是否有深研正在本机进行（标记的 pid 仍存活；进程已不在的视为残留标记）。

    v8.0.167。2026-11-27 实况：B3 还在跑，工作台上的「组装 + 验收自检」把课题晋级到 ready/，
    目录被搬走——worker 回到旧路径收尾时崩溃，最后的快照提交也随之丢失。
    """
    rec = state.get_topic(state.load_state(), topic_id) or {}
    run = rec.get("deep_dive_running")
    pid = run.get("pid") if isinstance(run, dict) else None
    if not pid:
        return False
    try:
        os.kill(int(pid), 0)
    except ProcessLookupError:
        return False
    except (PermissionError, ValueError, TypeError):
        return True
    except OSError:
        return True
    return True


def sync_problem_statement(tdir: Path, topic_id: str) -> str:
    """B2 之后把课题卡与状态里的「一句话问题」同步为 02_problem/problem.md 的陈述。

    问题发现的新颖性比对、给 agent 的既有课题清单、工作台看板用的都是这个字段。v7 迁移课题
    注册时写的是「知识簇综合：…」占位文本——问题定位重写后若不同步，这些地方一直显示旧文本
    （2026-11-27 修复存量包时实测）。口径与验收 A2 一致：取「问题一句话陈述」节的首个实质行。
    Returns 同步后的陈述；无陈述或无变化返回空串。
    """
    prob = tdir / "02_problem" / "problem.md"
    if not prob.exists():
        return ""
    try:
        text = prob.read_text(encoding="utf-8")
    except Exception:  # noqa: BLE001
        return ""
    m = re.search(r"^#{1,4}\s[^\n]*问题一句话陈述[^\n]*\n", text, re.M)
    if not m:
        return ""
    rest = text[m.end():]
    n = re.search(r"^#{1,2}\s", rest, re.M)
    stmt = ""
    for line in (rest[:n.start()] if n else rest).splitlines():
        s = re.sub(r"^[\s>*_\-–—|`#]+", "", line).strip().strip("*_").strip()
        if s and not s.startswith(("迁移自", "注：", "注:")):
            stmt = s
            break
    stmt = re.sub(r"\s+", " ", stmt)
    if len(stmt) < 15:
        return ""
    card = tdir / "topic-card.md"
    changed = set_card_problem(card, stmt)
    rec = state.get_topic(state.load_state(), topic_id) or {}
    if rec.get("problem") != stmt:
        with state.state_lock():
            data = state.load_state()
            state.upsert_topic(data, topic_id, {"problem": stmt})
            state.save_state(data)
        changed = True
    if changed:
        append_card_event(card, f"{state._now()} 一句话问题同步为问题定位的陈述（课题卡与状态）")
    return stmt if changed else ""


def _call_runner(runner, profile: str, prompt: str, timeout: int, tag: str) -> Dict[str, Any]:
    """调用 hermes 执行函数并带上用途标记；不认 note 参数的执行函数（测试 mock）原样调用。"""
    try:
        return runner(profile, prompt, timeout=timeout, note=tag)
    except TypeError as e:
        if "note" not in str(e) and "unexpected keyword" not in str(e):
            raise
        return runner(profile, prompt, timeout)


def _append_run_log(tdir: Path, entry: Dict[str, Any]) -> None:
    """深研运行历史落盘（保留最近 10 次），供诊断与 token 复盘。"""
    import json as _json
    path = tdir / "deep-dive-runs.json"
    if not tdir.is_dir():
        return  # 目录已被搬走 / 删除：运行记录无从落盘，不影响深研结果
    try:
        history = _json.loads(path.read_text(encoding="utf-8")) if path.exists() else []
    except Exception:
        history = []
    if not isinstance(history, list):
        history = []
    history.append(entry)
    path.write_text(_json.dumps(history[-10:], ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def _verify_artifacts(tdir: Path, step: str) -> Dict[str, Any]:
    """产物存在性校验：done 必有产物（缺失即该步未完成）。"""
    detail = []
    ok_all = True
    for rel in STEP_ARTIFACTS.get(step, []):
        p = tdir / rel
        ok = p.exists() and p.stat().st_size >= 50
        ok_all = ok_all and ok
        detail.append({"path": rel, "exists": p.exists(), "size": p.stat().st_size if p.exists() else 0, "ok": ok})
    return {"step": step, "ok": ok_all, "artifacts": detail}


#: 文件头的迁移声明（v8.0.187 收紧）：标题行带「迁移稿」，或「本文件/本稿…为迁移稿」的自述，或「待深研改写」。
#: 此前只要前 600 字里出现「迁移稿」就算——重写稿的引言常会交代「旧稿是项目书式迁移稿」，于是新稿永远被当成迁移稿
#: （2026-11-28 实测 berry-mnps3：方案已重写，总览仍标 v7 迁移稿，--refine all 还会把它再重做一遍）
_MIGRATION_DECL_RE = re.compile(
    r"^\s*#{1,3}[^\n]*迁移稿|本(?:文件|文|稿|方案|节)[^\n。]{0,24}?迁移稿|待深研改写", re.M)


def _declares_migration_draft(head: str) -> bool:
    return bool(_MIGRATION_DECL_RE.search(head or ""))


def _scheme_is_migration_draft(tdir: Path) -> bool:
    """v8.0.6 B3 迁移稿识别：迁移稿不视为「已完成」，强制 B3 重写。

    特征（任一命中即判迁移稿，与 migration.py 产物特征一致）：
      ① 03_scheme/scheme-source.md 存在，**且**方案从未被管线重做过（_attempts/ 下没有
         归档的旧方案稿）；② 文件头含迁移声明（标题行带「迁移稿」/「本文件…为迁移稿」/「待深研改写」；
      顺带提到「旧稿是迁移稿」不算，v8.0.187）；
      ③ 按 A3 口径（acceptance.check_a3 同一正则）步骤数为 0。
      不改 A3 判据标准，只改「什么算完成」的识别。

    ① 的后半句是 v8.0.178 补的：v7 原稿 scheme-source.md 按「复制不删除」永久留存，
      此前「文件存在即判迁移稿」会让重写之后的原生稿永远被当成迁移稿——总览一直标
      「v7 迁移稿」，每次深研还会被强制再重写一遍。管线重做时会先把旧稿归档到
      _attempts/<时间戳>/03_scheme/，重做失败又把旧稿移回（归档随之消失），所以
      「有归档的旧方案稿」恰好等价于「当前这份是重做之后的新稿」。
    """
    scheme = tdir / "03_scheme" / "scheme.md"
    if not scheme.exists():
        return False
    try:
        text = scheme.read_text(encoding="utf-8")
    except Exception:
        return True
    head = text[:600]
    if _declares_migration_draft(head):
        return True
    from .acceptance import step_heading_count
    if step_heading_count(text) == 0:
        return True
    if (tdir / "03_scheme" / "scheme-source.md").exists():
        att = tdir / "_attempts"
        return not any(att.glob("*/03_scheme/scheme.md")) if att.is_dir() else True
    return False


def _read_state_rec(topic_id: str) -> Dict[str, Any]:
    data = state.load_state()
    return data, (state.get_topic(data, topic_id) or {})


def deep_dive(
    topic_id: str,
    steps: Optional[List[str]] = None,
    dry_run: bool = False,
    runner=None,
    note: Optional[str] = None,
    usage_tag: Optional[str] = None,
    timeout: Optional[int] = None,
    budget=None,
) -> Dict[str, Any]:
    """对指定课题执行单遍深研（默认 B1→B2→B3 顺序，跳过已完成步骤）。

    Args:
        timeout: 本步的硬超时（秒）；缺省按 STEP_TIMEOUTS。整理长方案（主报告 + 补充材料）时调用方放宽。

    Args:
        runner: 可注入的 hermes 执行函数（测试用 mock）；默认 run_hermes
        note: 追加到各步 prompt 的附加说明（缺口定向重研用，见 gap_repair）
        usage_tag: 计量账本里的用途标记（v8.0.188）：缺省按有无 note 记「深研 / 修复」；
            「完善」（--refine：旧课题对准新问题定位重做）须单独标出来，否则总览的效率一节
            会把它算进「修复」——2026-11-28 完善 16 个旧课题的约 7 小时全被记成了修复
        budget: 墙内时间预算（wall_budget.WallBudget，v9.0.27）。给定时，放不下的步骤不再起，
            主动收尾并写「深研中断待续」，下一跑续研；单步超时同时被压到剩余墙时内。
    Returns:
        {topic_id, steps_run, steps_ok, verify, gaps, next, relocated?, interrupted?}
        relocated：步骤执行期间课题目录已被搬走（被晋级 / 归档 / 否决），本次深研到此为止
        interrupted：墙内预算用尽主动收尾（v9.0.27）——不是缺口，不消耗补齐次数，队列据 pending 续跑
    """
    runner = runner or run_hermes
    steps = steps or list(STEP_PROFILE_MAP.keys())
    rec_dir = state.topic_dir(topic_id)
    if rec_dir is None:
        return {"success": False, "error": f"课题不存在或目录缺失: {topic_id}"}
    tdir = Path(rec_dir)
    fields = _load_card_fields(tdir)

    # questions → kickoff 晋级（首次深研时；阶段即目录，transition 统一入口）
    data, rec = _read_state_rec(topic_id)
    if rec.get("stage") == "questions" and not dry_run:
        try:
            moved = state.transition(topic_id, "kickoff", "进入深研")
        except state.StageDirConflict as e:
            # v8.0.161：目录冲突不深研——状态未动，挂 needs_human 等人合并
            # （2026-11-24 ati-holography：状态被重置后重走晋级，搬移静默跳过）
            state.flag_dir_conflict(topic_id, [str(e)])
            return {"success": False, "error": str(e), "stage_dir_conflict": True,
                    "steps_run": [], "gaps": []}
        tdir = Path(moved["dir"]) if moved.get("dir") else tdir
        append_card_event(tdir / "topic-card.md", f"{state._now()} questions → kickoff（进入单遍深研）")

    if not dry_run:
        # v9.0.27：先读上一跑留下的在途标记（哪一步被打断），再写本次的 running 标记——
        # 反过来读到的就是自己刚写的（pid 活着），被打断的那一步会被当成本机正在深研。
        resumed = _interrupted_step(topic_id)
        _set_running(topic_id, os.getpid())
    else:
        resumed = ""
    try:
        return _dive_steps(topic_id, tdir, fields, steps, dry_run, runner, note, usage_tag, timeout,
                           budget, resumed=resumed)
    finally:
        if not dry_run:
            _clear_running(topic_id)


def _dive_steps(topic_id: str, tdir: Path, fields: Dict[str, Any], steps: List[str],
                dry_run: bool, runner, note: Optional[str], usage_tag: Optional[str] = None,
                timeout: Optional[int] = None, budget=None, resumed: str = "") -> Dict[str, Any]:
    run_log: List[Dict[str, Any]] = []
    gaps: List[str] = []
    transient_gaps: List[str] = []
    interrupted: Optional[Dict[str, Any]] = None
    # v9.0.27：上一跑被打断（墙杀 / 崩溃 / 休眠）留下的在途标记——那一步的产物可能只写了一半。
    # 续跑前 _verify_artifacts 只看「文件在不在、够不够大」，半截文件会被当成已完成；
    # 这里按标记把产物归档（不删除）后重做那一步。
    if resumed and not dry_run:
        stamp = state._now().replace("-", "").replace(":", "")
        moved = _archive_step(tdir, resumed, stamp)
        run_log.append({"step": resumed, "skipped": "上次被打断（残留标记）→ 产物归档后重做",
                        "archived": moved})
    for i, step in enumerate(steps):
        if step not in STEP_PROFILE_MAP:
            return {"success": False, "error": f"未知步骤: {step}"}
        # 已有产物且 ≥50 字节的步骤跳过（补齐模式只做缺的）；
        # v8.0.6：scheme 步的迁移稿不视为已完成（steps=0 会让 A3 永挂，强制重写）
        verify0 = _verify_artifacts(tdir, step)
        if verify0["ok"] and not (step == "scheme" and _scheme_is_migration_draft(tdir)):
            run_log.append({"step": step, "skipped": "产物已存在"})
            continue
        if step == "scheme" and verify0["ok"]:
            run_log.append({"step": step, "note": "迁移稿判为缺口，强制 B3 重写"})
        if dry_run:
            run_log.append({"step": step, "dry_run": True})
            continue
        # v9.0.27：墙内预算——这一步的典型耗时放不进剩余墙时就不再起，干净收尾交给下一跑。
        # 被墙杀 = finally 清标记被跳过 + 无步级记录；主动收尾 = 写中断标记，下一跑按 pending 续研。
        # 上一跑被打断的那一步不受此限：它是队首最该做的事，给它整段剩余墙时。
        if budget is not None and step != resumed and not budget.fits(STEP_ESTIMATE_S.get(step, 900)):
            interrupted = {"at": state._now(), "reason": "墙内预算用尽", "pid": os.getpid(),
                           "pending": list(steps[i:]), "remaining_s": round(budget.remaining(), 1),
                           "ran": sum(1 for e in run_log if e.get("profile"))}
            _mark_interrupted(topic_id, interrupted)
            append_card_event(tdir / "topic-card.md",
                              f"{state._now()} 墙内预算用尽：剩余 {','.join(steps[i:])} 交给下一跑续研"
                              f"（{budget.describe()}）")
            run_log.append({"step": step, "skipped": "墙内预算不足，未起（交给下一跑）",
                            "remaining_s": round(budget.remaining(), 1)})
            break
        profile = STEP_PROFILE_MAP[step]
        prompt = _prompt(step, tdir, fields, note)
        nominal = timeout or STEP_TIMEOUTS.get(step, 900)
        timeout_s = budget.clamp(nominal) if budget is not None else nominal
        _set_running(topic_id, os.getpid(), step)
        # 用途标记进计量账本：「修复」= 带缺口说明的定向重研，「深研」= 其余，「完善」= 调用方指定（--refine）
        res = _call_runner(runner, profile, prompt, timeout_s,
                           f"{usage_tag or ('修复' if note else '深研')} {step}")
        # v8.0.167：步骤执行期间目录可能已被搬走（工作台复检晋级 / 人工归档）——按状态重新定位；
        # 搬走了就到此为止，不判缺口、不往旧路径写任何东西
        cur = state.topic_dir(topic_id)
        if cur is None or Path(cur) != tdir:
            stage_now = (state.get_topic(state.load_state(), topic_id) or {}).get("stage", "?")
            run_log.append({"step": step, "profile": profile, "success": res.get("success"),
                            "elapsed_s": res.get("elapsed_s"),
                            "note": f"步骤执行期间课题目录已变为 {cur}（阶段 {stage_now}），本次深研到此为止"})
            return {"success": True, "topic_id": topic_id, "dir": str(cur or ""),
                    "steps_run": run_log, "gaps": [], "relocated": str(cur or "")}
        err_text = str(res.get("error") or "")
        # v9.0.27：被墙内预算掐掉的步骤（超时被压到剩余墙时）——产物可能是半截：归档重做，
        # 记「中断待续」而不是缺口（缺口会消耗补齐次数，连败还会挂 needs_human）。
        if (budget is not None and timeout_s < nominal and not res.get("success")
                and ("超时" in err_text or "墙钟硬顶" in err_text)):
            stamp = state._now().replace("-", "").replace(":", "")
            moved = _archive_step(tdir, step, stamp)
            interrupted = {"at": state._now(), "reason": "步骤被墙内预算掐断", "pid": os.getpid(),
                           "pending": list(steps[i:]), "archived": moved,
                           "ran": sum(1 for e in run_log if e.get("profile")) + 1}
            _mark_interrupted(topic_id, interrupted)
            append_card_event(tdir / "topic-card.md",
                              f"{state._now()} {step} 步被墙内预算掐断（{err_text[:60]}）："
                              f"产物已归档，下一跑重做")
            run_log.append({"step": step, "profile": profile, "success": False,
                            "elapsed_s": res.get("elapsed_s"), "error": err_text,
                            "archived": moved, "note": "墙内预算掐断：产物归档，下一跑重做"})
            break
        verify = _verify_artifacts(tdir, step)
        run_log.append({
            "step": step, "profile": profile, "success": res.get("success"),
            "elapsed_s": res.get("elapsed_s"), "error": err_text,
            "verify": verify,
        })
        if step == "problem" and verify["ok"]:
            # v8.0.168：问题定位落定后，课题卡 / 状态的「一句话问题」跟着更新
            if sync_problem_statement(tdir, topic_id):
                run_log[-1]["note"] = "课题卡与状态的一句话问题已同步为问题定位的陈述"
        # v8.0.6：缺口只看产物验收。runner 失败（如超时）但产物已落盘且过验
        # （attosecond 11-18 实例：1800s 超时却产出 49,917 字节 literature-map）
        # → 不计缺口、不 break，继续下一步；产物缺失才停（单遍纪律保留）。
        if not verify["ok"]:
            gaps.append(step)
            if is_transient_error(err_text):
                # v9.0.27：接口抖动 / 超时 / 断网不是内容缺口——只记缺口（队列照常下一跑续研），
                # 不消耗补齐次数（见下方计数口径）。
                transient_gaps.append(step)
                run_log[-1]["transient"] = True
            break  # 单遍纪律：产物缺失即停，缺口留待下次补齐
        if not res.get("success"):
            run_log[-1]["note"] = "runner 失败但产物已过验，按产物续跑"

    # v8.0.2：运行结果落盘（每步 success/elapsed/error 可追溯，此前仅内存+汇总行）
    if not dry_run and run_log:
        _append_run_log(tdir, {"at": state._now(), "topic_id": topic_id, "steps": run_log, "gaps": gaps,
                               **({"transient_gaps": transient_gaps} if transient_gaps else {}),
                               **({"interrupted": interrupted} if interrupted else {})})

    # 记录缺口与修复计数
    if not dry_run:
        with state.state_lock():
            data = state.load_state()
            rec = state.get_topic(data, topic_id) or {}
            prev = rec.get("deep_dive_gaps", [])
            counters = rec.get("gap_repair_counts", {}) or {}
            tcounters = rec.get("transient_gap_counts", {}) or {}
            # v9.0.27：暂时性失败（API 错误 / 超时 / 断网）不消耗补齐次数——它不是内容缺口，
            # 补满 2 次就挂 needs_human 会把基础设施抖动变成人工阻塞（2026-12-14 moir-exciton 的
            # supplement 两次 API 失败即被挂起，12-15 还得人工代跑）。开关 count_transient_failures
            # 置 true 回到旧口径。
            count_transient = bool(_cfg().get("count_transient_failures", False))
            if interrupted:
                # 主动收尾：缺口清单只保留「上次就缺、这次还没轮到」的那些；待做步骤由中断标记带着
                pending = set(interrupted.get("pending") or [])
                fields: Dict[str, Any] = {"deep_dive_gaps": [g for g in prev if g in pending]}
            else:
                for g in gaps:
                    if g in transient_gaps and not count_transient:
                        tcounters[g] = tcounters.get(g, 0) + 1
                        continue
                    counters[g] = counters.get(g, 0) + 1
                # needs_human 在这里只置不清：清零交给「验收全过」（check_topic）。此前按计数重算，
                # 会把因阶段目录冲突等原因挂起的课题悄悄解除挂起。
                over = any(c > 2 for c in counters.values())
                fields = {
                    "deep_dive_gaps": gaps,
                    "gap_repair_counts": counters,
                    "transient_gap_counts": tcounters,
                    **({"needs_human": True} if (over or rec.get("stage_dir_conflict")) else {}),
                }
            state.upsert_topic(data, topic_id, fields)
            state.save_state(data)
        if gaps:
            append_card_event(tdir / "topic-card.md",
                              f"{state._now()} 深研缺口: {','.join(gaps)}（待下次补齐）")
        if not gaps and not interrupted and set(steps) >= set(STEP_PROFILE_MAP):
            # 整条链补齐了 → 中断标记清掉（单步调用不清：那是修复链在用，链可能还没走完）
            _clear_interrupted(topic_id)

    return {
        "success": not gaps,
        "topic_id": topic_id,
        "dir": str(tdir),
        "steps_run": run_log,
        "gaps": gaps,
        **({"transient_gaps": transient_gaps} if transient_gaps else {}),
        **({"interrupted": interrupted} if interrupted else {}),
    }

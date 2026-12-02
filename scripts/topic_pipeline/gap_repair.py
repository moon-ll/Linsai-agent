# -*- coding: utf-8 -*-
"""课题启动包管线（v8）——验收缺口自动修复（v8.0.167）。

为什么需要：发现端修好之后，候选能注册、能被深研，但验收自检一旦不过，自动路径就断在
人工节点上。此前「缺口清单写回」之后没有任何环节真的去补：
  · 内容类缺口（A1 背景不足 / A2 陈述、意义、对象、新颖性对照 / A3 步骤要素与量化判据 / A5 方法文献锚点 / A6 预期结果 / A7 阅读路线）：
    下一次深研只补**缺失的产物**——三步产物都在就全部跳过，于是连查三次、计数到 3，
    挂 needs_human；
  · 引用 / 链接类缺口（A4 / G2）：零 LLM 修复链（repair.repair_topic）只能手动跑，
    每日流程不调用。
文档写的是「自检不过则把缺口清单留下，由下一次深研补齐（每个缺口只补两次，仍不过即
挂起等人裁决）」，实现上对内容缺口并不成立。本模块把它做实：

  内容缺口 → 定向重研：把该步产物移入课题目录的 _attempts/<时间戳>/（归档不删除），
              带上「上次验收未通过的缺口」只重跑这一步，其余步骤不动；重研没产出就把
              原稿移回，包回到修复前的状态；
  引用 / 链接缺口 → repair.repair_topic（零 LLM：引用归一 / 死链清理 / 内联链接 / 重组装）。

次数约束沿用验收计数器 gap_repair_counts（每次验收不过 +1）：同一缺口累计不超过
GAP_REPAIR_LIMIT 次就允许再修，超过的留给人工节点。写入边界同 R3.6：LLM 步骤前后
比对 v7 遗留域（research_proposals/）指纹，越界写入即内容级回滚。

调用方（daily.run_daily）在修复后重新组装并复检；本模块不组装、不复检（零 LLM 链内的
R4 重组装除外）。开关：memory/config/workbench.json 的 auto_repair_enabled（缺省 true）。

用法示例：
    python3 scripts/topic_pipeline.py --daily        # 深研 → 组装 → 自检 →（不过）自动修复 → 复检
    cd scripts && python3 -m topic_pipeline.gap_repair   # 自检
"""
from __future__ import annotations

import json
import os
import re
import shutil
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from . import constants as _C, state
from .card import append_card_event
from .constants import GAP_REPAIR_LIMIT

#: legacy 域目录名（相对项目根）——测试里在临时根下造一个，用来验证越界写入回滚
LEGACY_DIRNAME = "research_proposals"

#: 验收判据 → 负责的深研步骤（内容类缺口走定向重研）
CODE_STEP = {"A1": "background", "A2": "problem", "A3": "scheme", "A5": "scheme",
             "A6": "scheme", "A7": "scheme"}
#: 定向重研时归档的产物（相对课题目录）。**不含 references.bib**——文献库是 B1 / B3
#: 累积写入的，归档掉会让 B2 / B3 的正文引用全部悬空。
RESEARCH_TARGETS = {
    "background": ["01_background/literature-map.md"],
    "problem": ["02_problem/problem.md"],
    "scheme": ["03_scheme/scheme.md"],
}
#: 引用 / 链接类缺口 → 零 LLM 修复链
ZERO_LLM_CODES = ("A4", "G2", "H1", "H2")

_STEP_LABEL = {"background": "B1 背景调研", "problem": "B2 问题定位", "scheme": "B3 方案分解"}

#: 各判据未通过时的具体改法。验收的 evidence 是给维护者看的结构化证据，不能原样丢给重研的
#: agent——要告诉它改成什么样才能过（写法与 acceptance / citations 实际认的格式一致）。
FIX_GUIDE = {
    "A1": "背景调研的文献须能被机器核对：在 01_background/literature-map.md 末尾给出编号文献表，"
          "每条一行「[ref:N] 第一作者 et al., 期刊 卷, 页 (年份) — arXiv:ID 或 DOI」，正文用 [ref:N] 引用；"
          "被引用的条目写入 04_references/references.bib，每个条目的 note 字段以 [ref:N] 开头"
          "（≥8 篇，其中 ≥3 篇为近 24 个月）。",
    "A2": "02_problem/problem.md 须有标题含「新颖性对照」或「差异点」的小节，逐条编号（1. 2. 3. …）"
         "列出 ≥3 条实质对照，每条 ≥30 字，写清对方做了什么、本课题不同在哪；"
         "「问题一句话陈述」须是单一、可判定的问句。",
    "A3": "03_scheme/scheme.md 须有 ≥3 个步骤节（标题以 S1、S2… 开头），每个步骤节都含「判据」；"
         "每步写明「方法 / 输入 / 输出」要素；判据须量化（数值 + 比较/显著性标记，如 p<0.05、≥90%，"
         "或引用含量化行的「判据口径表」）；并含「首月路线」小节。",
    "A5": "03_scheme/scheme.md 每个步骤节的「方法」须带文献锚点：[ref:bib 键]"
         "（对应 04_references/references.bib 的条目）或 [[实存知识库方法页]]——"
         "方法要有可查证的出处才能复现，无出处的空壳方法须替换或补溯源。",
    "A4": "04_references/references.bib 的每个条目须有 source = {KB 页名 或 raw/papers 路径 或 检索来源} 字段；"
         "正文引用须能对应到 bib 条目（[ref:键]、编号文献表、或文末引用索引表均可）；"
         "未被正文引用的条目不要留在 bib 里（须有 ≥60% 的条目被正文实际引用）。",
    "G2": "正文内联 ≥5 个指向实存知识库页的 [[wikilink]]（knowledge/wiki/ 下确实存在的页）。",
    "A6": "03_scheme/scheme.md 须有「预期结果与成功图景」节：逐步写清预期看到的信号/数值范围"
         "（含量化预期），成功与失败分别什么样——会被组装节选进报告（报告须含 ≥300 字且量化）。",
    "A7": "03_scheme/scheme.md 末尾须有「启动阅读路线」节：按「背景入门 / 方法与实现 / 结果分析与"
         "对照」三组列启动文献（各组 ≥2 条 [ref:bib 键]；理论课题以数值模拟方法为主，实验仅作为"
         "后续计划并注明）——会被组装节选进报告。",
    "H1": "00_README.md 由 B4 组装生成（说明文档：阅读顺序/前置要求/文件地图）——重新组装即可。",
    "H2": "agent-brief.md 由 B4 组装生成（逐步执行指令：目标/输入/完成标准/依据/输出）——重新组装即可。",
}


def load_verdict(tdir: Path) -> Dict[str, Any]:
    """读最近一次验收自检结果（kickoff-check.json）；缺失或损坏按空处理。"""
    try:
        data = json.loads((tdir / "kickoff-check.json").read_text(encoding="utf-8"))
    except Exception:  # noqa: BLE001 —— 没有自检记录就没有可修的缺口
        return {}
    return data if isinstance(data, dict) else {}


def plan(tdir: Path, rec: Dict[str, Any], ignore_limits: bool = False,
         verdict: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """根据最近一次自检结果与缺口计数，给出修复计划（纯函数，不读写文件以外的任何东西）。

    Returns:
        {failed, evidence, research, exhausted, zero_llm}
        research  待定向重研的步骤；exhausted  已补满次数、留给人工的判据
        ignore_limits  为 True 时不看补齐次数（人工触发的修复：是人要修的，见 auto_repair(force=True)）
        verdict  直接给出复判结果（不传则读磁盘上的 kickoff-check.json）
    """
    vd = verdict if isinstance(verdict, dict) else load_verdict(tdir)
    failed = [r for r in vd.get("results", [])
              if isinstance(r, dict) and not r.get("passed")]
    counts = rec.get("gap_repair_counts", {}) or {}
    research: List[str] = []
    exhausted: List[str] = []
    for r in failed:
        code = str(r.get("code"))
        step = CODE_STEP.get(code)
        if not step:
            continue
        try:
            used = int(counts.get(code, 0) or 0)
        except (TypeError, ValueError):
            used = 0
        if used > GAP_REPAIR_LIMIT and not ignore_limits:
            exhausted.append(code)
            continue
        if step not in research:
            research.append(step)
    return {
        "failed": [r.get("code") for r in failed],
        # 给人 / 给 agent 看的是 gaps 里的一句话判词；evidence 是结构化证据，只在调试时看
        "evidence": {str(r.get("code")): "；".join(r.get("gaps") or []) or str(r.get("evidence") or "")
                     for r in failed},
        "research": research,
        "exhausted": exhausted,
        "zero_llm": any(r.get("code") in ZERO_LLM_CODES for r in failed),
        # v8.0.183：A4 不过且链跑完仍有悬空的实键引用时，让 agent 补条目（R3.7）；是否有悬空引用要到修复时才知道
        "missing_entries": any(r.get("code") == "A4" for r in failed),
    }


REFINE_NOTE = (
    "【本次是对已达标启动包的完善】问题定位（02_problem/problem.md）已按 v8 重写为单一可判定的问句，"
    "并附有新颖性对照与判据表。重做时必须对准它：每一段调研、每一个步骤都要服务于这个问句与它的判据；"
    "旧稿里与该问句无关的方向不要保留。仍可沿用的旧数值与旧判据可以吸收，但要重新组织到新问题的脉络里。"
)


def gap_note(step: str, p: Dict[str, Any], tdir: Path, extra: str = "") -> str:
    """定向重研时追加到该步 prompt 的缺口说明：逐条列出未通过的原因与要改写的绝对路径。"""
    lines = ["【上次验收未通过的缺口——本次重研必须逐条解决，否则仍不通过】"]
    for code, ev in p["evidence"].items():
        if CODE_STEP.get(code) == step:
            lines.append(f"· {code} 未通过：{ev}")
            lines.append(f"  改法：{FIX_GUIDE.get(code, '')}")
    if extra:
        lines.append(extra)
    targets = "、".join(str(tdir / rel) for rel in RESEARCH_TARGETS[step])
    lines.append(f"只改写以下文件（绝对路径）：{targets}。不得写入 research_proposals/（v7 遗留只读域）；也不得改项目代码、脚本与配置——觉得管线哪里不对，写进产物的「遗留项」，不要动手改。")
    return "\n".join(lines) + "\n"


def arbitral_gaps(topic_id: str) -> Dict[str, Any]:
    """该包最近一次仲裁里仍未解决的缺口（v8.0.200）。

    仲裁（arbiter）是语义复审，点名的缺口不进机械验收；此前没有任何环节把它们交回重研——
    2026-11-30 实测：仲裁判 fail 的包，修复轮只按 A6/A7 追加了三节新内容，被点名的
    旧步骤缺陷原样保留，仲裁再跑一轮却给了 pass。这里把仍 open 的缺口取出来，
    由 arbitral_note() 写进 B3 的重研提示词。

    Returns:
        {report, verdict, open: [缺口...], resolved: [...]}；没有未解决缺口时 open 为空。
    """
    try:
        from . import arbiter
        prior = arbiter.prior_findings(topic_id, Path(state.topic_dir(topic_id) or ""))
    except Exception:  # noqa: BLE001 —— 仲裁记录读不到不影响修复
        return {"open": []}
    if not prior.get("gaps"):
        return {"open": []}
    table = prior.get("resolved") or []
    # v8.0.206：以报告的 gaps 为准。gaps = 仍未解决的旧缺口（沿用原文）+ 判官本轮新点的缺口；
    # resolved 表只裁旧缺口，新缺口不进表。此前只取表里仍 open 的项——旧缺口全部解决、判官另点
    # 新缺口的包取出来是空的：2026-12-02 实测 tdse-tddft（三条旧缺口已闭环、新点三条）的
    # --arbitral 修复报「仲裁无未解决缺口」，新缺口永远没人修。
    open_gaps: List[str] = []
    for g in prior["gaps"]:
        g = str(g or "").strip()
        if g and g not in open_gaps:
            open_gaps.append(g)
    return {"report": prior.get("report"), "verdict": prior.get("verdict"),
            "open": open_gaps, "resolved": table}


def arbitral_note(topic_id: str, step: str) -> str:
    """仲裁缺口 → B3 重研提示词的追加说明（方案类缺口只随 scheme 步骤走）。"""
    if step != "scheme":
        return ""
    info = arbitral_gaps(topic_id)
    if not info["open"]:
        return ""
    lines = [
        "",
        "【语义仲裁点名的缺口——本次重研必须逐条改掉，不是另起一节回应】",
        f"（出处 {info.get('report')}，当时判定 {info.get('verdict')}。"
        "上一次重研只是追加了新章节，这些旧步骤里的缺陷原样保留，仲裁再次点名）：",
    ]
    for i, g in enumerate(info["open"]):
        lines.append(f"· 缺口 {i + 1}：{g}")
    lines.append(
        "做法：回到被点名的步骤正文里改——补上缺失的定义 / 可识别性检验 / 独立验证 / 闭环规则，"
        "改写原有的判据与公式，使缺口不复存在。不要只在文末新增「对仲裁意见的回应」一节，"
        "也不要只把原话复述一遍；每条缺口在正文里改完后，在产物末尾的「遗留项」里用一行写明"
        "「缺口 N：已在 Sx 第几段解决，解决办法是……」，便于复核。")
    # v8.0.204：floquet 的可识别性缺口让 writer 自己写了六个模拟脚本逐个跑（单次 4–6 分钟），
    # 25 分钟的时限用完，方案一个字没写。提案阶段要的是可执行的判据与出处，不是校准好的数值。
    lines.append(
        "时间预算：整次重研只有约 20 分钟，方案文件必须在此之前写完。这是定向修补，不是重新做课题——"
        "判据要的数值优先取文献基准或解析估计并写明出处；确需数值核对时只做一两分钟量级的检查，"
        "不要为校准数值自己成套地跑模拟实验。")
    return "\n".join(lines) + "\n"


def _archive(tdir: Path, step: str, stamp: str) -> List[Dict[str, str]]:
    """把该步现有产物移入 _attempts/<时间戳>/（归档不删除），使深研把它当作缺口重做。"""
    moved: List[Dict[str, str]] = []
    for rel in RESEARCH_TARGETS[step]:
        src = tdir / rel
        if not src.exists():
            continue
        dst = tdir / "_attempts" / stamp / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        src.rename(dst)
        moved.append({"from": rel, "to": str(dst.relative_to(tdir))})
    return moved


def _restore(tdir: Path, moved: List[Dict[str, str]]) -> List[str]:
    """重研没产出时把归档的原稿移回原位（原位已有新稿则不动，归档保留）。"""
    back: List[str] = []
    for m in moved:
        dst = tdir / m["from"]
        src = tdir / m["to"]
        if dst.exists() or not src.exists():
            continue
        dst.parent.mkdir(parents=True, exist_ok=True)
        src.rename(dst)
        back.append(m["from"])
    return back


def _run_error(res: Dict[str, Any]) -> str:
    """从深研返回值里取该步的错误说明（runner 的错误记在 steps_run 条目上，不在顶层）。"""
    for entry in reversed(res.get("steps_run") or []):
        if isinstance(entry, dict) and entry.get("error"):
            return str(entry["error"])
    return str(res.get("error") or "")


def _clear_dive_gap(topic_id: str, step: str) -> None:
    """原稿已移回 → 该步不再是「深研缺口」（否则次日 worker 会为它空跑一轮）。"""
    with state.state_lock():
        data = state.load_state()
        rec = state.get_topic(data, topic_id) or {}
        gaps = [g for g in (rec.get("deep_dive_gaps") or []) if g != step]
        state.upsert_topic(data, topic_id, {"deep_dive_gaps": gaps})
        state.save_state(data)


def heal_orphan_archive(tdir: Path) -> List[str]:
    """自愈：上一次修复中途被打断（进程被杀）会留下「原稿已归档、新稿没写出」的空位。

    产物不在原位、而 _attempts/ 里有归档稿时，把最新一份归档稿移回。返回移回的相对路径。
    没有归档稿的不动（那不是修复留下的空位）。
    """
    back: List[str] = []
    att = tdir / "_attempts"
    if not att.is_dir():
        return back
    for targets in RESEARCH_TARGETS.values():
        for rel in targets:
            if (tdir / rel).exists():
                continue
            cands = sorted(att.glob(f"*/{rel}"))
            if not cands:
                continue
            dst = tdir / rel
            dst.parent.mkdir(parents=True, exist_ok=True)
            os.replace(cands[-1], dst)
            back.append(rel)
    return back


def _backup_bib(tdir: Path, stamp: str) -> Optional[Path]:
    """重研 B1 之前给文献库留底（B1 的 agent 可能整库重写，而不是在原有条目上追加）。"""
    bib = tdir / "04_references" / "references.bib"
    if not bib.exists():
        return None
    backup = tdir / "_attempts" / stamp / "04_references" / "references.bib"
    if not backup.exists():
        backup.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(bib, backup)       # 复制而非移动：原库仍要留给 agent 读
    return backup


def merge_cited_bib_entries(tdir: Path, old_bib: Optional[Path]) -> List[str]:
    """重研 B1 之后：新文献库里缺、而正文仍在引用的旧条目，追加回去。

    2026-11-28 实测（keldysh）：重做的背景调研把 references.bib 整库换成自己的一套键，
    旧方案分解引用的 7 个键全部悬空（A4）。Returns 追加的键。
    """
    new_bib = tdir / "04_references" / "references.bib"
    if old_bib is None or not old_bib.exists() or not new_bib.exists():
        return []
    from . import citations
    old_text = old_bib.read_text(encoding="utf-8")
    new_text = new_bib.read_text(encoding="utf-8")
    new_keys = set(citations.read_bib_keys(new_bib))
    old_entries = citations._bib_entries(old_text)
    old_keys = {k for k, _ in old_entries}
    cited = {m for m in citations.extract_markers(citations.body_text(tdir)) if m in old_keys and m not in new_keys}
    if not cited:
        return []
    add = [entry for k, entry in old_entries if k in cited]
    with new_bib.open("a", encoding="utf-8") as f:
        if not new_text.endswith("\n"):
            f.write("\n")
        f.write("\n% 以下条目由缺口修复从重研前的文献库合并回来（正文仍在引用）\n")
        f.write("\n".join(e.strip() + "\n" for e in add))
    return [k for k, _ in old_entries if k in cited]


def prune_uncited_entries(tdir: Path, keys: List[str]) -> List[str]:
    """把本轮合并回来、但已无正文引用的 bib 条目移出文献库（原稿在 _attempts/ 的文献库留底里）。

    重研 B1 之后合并回仍被旧方案引用的旧条目，是为了保护还没重写的文件；紧接着 B3 也重写时，
    这些旧条目就没人引用了，留着会把 A4 的「被引用比例」拉低。只动 keys 里列出的条目。
    Returns 被移出的键。
    """
    new_bib = tdir / "04_references" / "references.bib"
    if not keys or not new_bib.exists():
        return []
    from . import citations
    text = new_bib.read_text(encoding="utf-8")
    # 只看三个正文目录：报告是由正文派生的，此刻的报告还是重做之前组装的，里面留着旧方案的引用
    cited = set(citations.extract_markers(citations.body_text(tdir, include_report=False)))
    entries = citations._bib_entries(text)
    drop = [k for k, _ in entries if k in set(keys) and k not in cited]
    if not drop:
        return []
    for k in drop:
        entry = dict(entries)[k]
        text = text.replace(entry, "", 1)
    text = re.sub(r"\n{3,}", "\n\n", text).rstrip("\n") + "\n"
    tmp = new_bib.with_name(new_bib.name + ".tmp")
    tmp.write_text(text, encoding="utf-8")
    os.replace(tmp, new_bib)
    return drop


# ---------------------------------------------------------------------------
# R3.7 补缺失条目（v8.0.183）：正文引用了文献库里没有的实键（[ref:键]）。
# 数字占位 [ref:N] 由 R1 归一；实键悬空此前无解——零 LLM 链跑完仍悬空，同一缺口补两次就挂 needs_human。
# 2026-11-28 实测 keldysh 包：重写后的方案引用了 Wachter2012RescatteringNanotip，文献库里没有这个条目，
# 知识库里也没有对应的页。做法：让 researcher 只往文献库**追加**这些条目（须有 source 溯源行；既有条目一律不动，
# 动了就整份回滚）；它声明核实不到的引用改成文字标注，不留悬空引用；agent 运行失败则什么都不动（下次再修）。
# ---------------------------------------------------------------------------

MISSING_PROMPT = (
    "你是林赛研究工作台的文献核对执行者。课题目录：{tdir}\n"
    "以下正文引用了文献库里没有的条目（{bib} 里查无此键）：\n{items}\n\n"
    "任务：逐条核实这篇文献到底是什么（线索：引用上下文；课题目录里的 01_background/、02_problem/；"
    "知识库 knowledge/wiki/papers/ 与 knowledge/raw/papers/；必要时上网检索）。\n"
    "- 核实到的：只在 {bib} 的末尾**追加**一个条目，键名必须与引用完全一致；字段写全：title、author、year、"
    "期刊卷页或 arXiv 号 / DOI；必须有 source 溯源行（source = {{…}}，写明依据：知识库页路径、raw/papers 路径或检索来源）；"
    "note 里用一句话写它在正文里支撑什么。不得改动、删除文献库里的任何既有条目。\n"
    "- 核实不到的：不要写条目，不得编造；在最后的回复里列出「核实不到：<键>」。\n"
    "【写入边界】只允许往上述 references.bib 追加条目；其它文件（含项目代码、脚本、配置、知识库）一律不改。\n"
)

#: 条目键的「姓氏 + 年份」前缀（Wachter2012RescatteringNanotip → Wachter / 2012），用来把核实不到的引用写成文字标注
_KEY_NAME_RE = re.compile(r"^([A-Z][A-Za-z'\-]+?)(\d{4}[a-z]?)(?=[A-Z_]|$)")


def dangling_keys(tdir: Path) -> List[str]:
    """正文里解析不到文献库条目的实键引用（[ref:键]），不含数字角标。"""
    from . import citations
    bib = tdir / "04_references" / "references.bib"
    if not bib.exists():
        return []
    entries = citations._bib_entries(bib.read_text(encoding="utf-8"))
    keys = [k for k, _ in entries]
    body = citations.body_text(tdir, include_report=False)
    num_map = citations.build_number_map(tdir, keys)
    res = citations.resolve_citations(body, keys, num_map,
                                      extra_cited=citations.other_cited_keys(body, entries))
    return [d for d in res["dangling"] if not d.isdigit()]


def _cite_context(tdir: Path, key: str) -> str:
    """这个键在正文里第一次出现处的上下文（前后各 80 字）。"""
    from . import citations
    for p in citations.body_files(tdir):
        try:
            text = p.read_text(encoding="utf-8")
        except OSError:
            continue
        m = re.search(r"\[ref:" + re.escape(key) + r"\]", text)
        if m:
            return " ".join(text[max(0, m.start() - 80):m.end() + 80].split())
    return ""


def _appended_entries(old_entries: List[Any], new_text: str) -> Tuple[bool, List[Any]]:
    """新文献库里，旧条目是否原样、按序都在（只许追加）。Returns (是否只追加, 新增的条目)。"""
    from . import citations
    new_entries = citations._bib_entries(new_text)
    i = 0
    for key, entry in new_entries:
        if i < len(old_entries) and (key, entry) == old_entries[i]:
            i += 1
    if i < len(old_entries):
        return False, []
    return True, new_entries[len(old_entries):]


def _write_atomic(path: Path, text: str) -> None:
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(text, encoding="utf-8")
    os.replace(tmp, path)


def _run_agent(project_root: Optional[Path], runner, profile: str, prompt: str, timeout: int, note: str) -> Dict[str, Any]:
    """跑一次 agent：runner 可注入（测试）；不给就用 hermes_runner.run_hermes（带环境变量保险丝与越界写入护栏）。"""
    try:
        if runner is not None:
            try:
                return runner(profile, prompt, timeout, note=note) or {}
            except TypeError:
                return runner(profile, prompt, timeout) or {}
        from .hermes_runner import run_hermes
        return run_hermes(profile, prompt, timeout, note=note) or {}
    except Exception as e:  # noqa: BLE001 —— 修复失败不得打断主流程
        return {"success": False, "error": f"{type(e).__name__}: {e}"}


def _attribution(key: str) -> str:
    """核实不到的引用改成的文字标注：「（Wachter 等，2012；库内暂无条目）」；键名解析不出姓氏年份就只去掉标记。"""
    m = _KEY_NAME_RE.match(key)
    return f"（{m.group(1)} 等，{m.group(2)[:4]}；库内暂无条目）" if m else ""


def fill_missing_entries(tdir: Path, runner=None, project_root: Optional[Path] = None) -> Dict[str, Any]:
    """R3.7：让 researcher 把悬空引用的条目补进文献库（只追加）；核实不到的引用改成文字标注。

    Returns {acted, missing, added, downgraded, error}。agent 运行失败时什么都不动。
    """
    from . import acceptance, citations
    out: Dict[str, Any] = {"acted": False, "missing": [], "added": [], "downgraded": [], "error": ""}
    keys = dangling_keys(tdir)
    out["missing"] = list(keys)
    if not keys:
        return out
    bib = tdir / "04_references" / "references.bib"
    old_text = bib.read_text(encoding="utf-8") if bib.exists() else ""
    old_entries = citations._bib_entries(old_text)
    prompt = MISSING_PROMPT.format(tdir=tdir, bib=bib,
                                   items="\n".join(f"· [ref:{k}]：{_cite_context(tdir, k)}" for k in keys))
    res = _run_agent(project_root, runner, "researcher", prompt, 900, "修复 缺失条目")
    ran = bool(res.get("success"))
    new_text = bib.read_text(encoding="utf-8") if bib.exists() else ""
    if not ran and new_text == old_text:
        out["error"] = _run_error(res)[:200]
        return out                       # 没跑成、也没留下东西：什么都不动，下次再修
    # 没跑成但文献库已经变了（2026-11-28 实测 keldysh：agent 写完条目、在收尾时才遇到 API 错误）：
    # 写进来的条目照常把关，但不把核实不到的引用改成文字标注——那要在 agent 明确说核实不到之后才做
    new_entries = citations._bib_entries(new_text)
    old_keys = {k for k, _ in old_entries}
    # 新条目 = 键不在旧库里的；既有条目若被动过，整份按原样写回（只留下它新追加且合规的条目）
    only_added, _ = _appended_entries(old_entries, new_text)
    keep = [(k, e) for k, e in new_entries
            if k not in old_keys and k in keys and acceptance._SOURCE_TRACE_RE.search(e)]
    if keep or not only_added or new_text != old_text:
        base = old_text.rstrip("\n") + "\n" if old_text.strip() else ""
        _write_atomic(bib, base + ("\n" + "\n".join(e.strip() for _, e in keep) + "\n" if keep else ""))
    out["added"] = [k for k, _ in keep]
    if not only_added:
        out["error"] = "agent 改动了既有条目：既有条目已按原样写回，只保留它新追加且合规的条目"
    if not ran:
        out["error"] = (out["error"] + "；" if out["error"] else "") + \
            f"agent 中途出错（{_run_error(res)[:120]}），已写入的条目照常把关"
    left = [k for k in keys if k not in out["added"]] if ran else []
    for key in left:
        marker, attr = f"[ref:{key}]", _attribution(key)
        for p in citations.body_files(tdir):
            try:
                text = p.read_text(encoding="utf-8")
            except OSError:
                continue
            if marker in text:
                _write_atomic(p, text.replace(marker, attr))
                if key not in out["downgraded"]:
                    out["downgraded"].append(key)
    out["acted"] = bool(out["added"] or out["downgraded"])
    return out


def auto_repair(topic_id: str, dry_run: bool = False, runner=None,
                project_root: Optional[Path] = None, force: bool = False,
                verdict: Optional[Dict[str, Any]] = None, extra_note: str = "",
                usage_tag: str = "") -> Dict[str, Any]:
    """对自检不过的课题执行自动修复：内容缺口定向重研 + 引用 / 链接缺口零 LLM 修复链。

    不组装、不复检（零 LLM 链内的 R4 重组装除外）——由调用方在修复后重做。

    force（v8.0.168）：人工触发的修复（`--repair`）。每日流程里「同缺口补 2 次仍不过 → 留给人工」
    的那道线，对「人明确要把这个包修达标」的情形不该拦着——所以 force 时不受 needs_human 与
    补齐次数限制；阶段目录冲突仍然拦（那要先合并副本）。

    Args:
        runner: 可注入的 hermes 执行函数 (profile, prompt, timeout) -> dict（测试用 mock）
        project_root: 项目根（缺省取当前数据域的上一级——课题目录在 v8 布局里比项目根
            深三层 research_topics/<阶段>/<课题>，上溯两层会落到 research_topics/）
    Returns:
        {acted, plan, research: [...], zero_llm, legacy_violation, skipped?, dry_run?}
    """
    rec_dir = state.topic_dir(topic_id)
    if rec_dir is None:
        return {"acted": False, "error": f"课题不存在或目录缺失: {topic_id}"}
    tdir = Path(rec_dir)
    rec = state.get_topic(state.load_state(), topic_id) or {}
    if rec.get("stage_dir_conflict"):
        return {"acted": False, "skipped": "阶段目录冲突（须先人工合并副本）"}
    if rec.get("needs_human") and not force:
        return {"acted": False, "skipped": "needs_human（留给人工节点；人工触发修复请用 --repair）"}
    p = plan(tdir, rec, ignore_limits=force, verdict=verdict)
    out: Dict[str, Any] = {"acted": False, "plan": p, "research": [], "zero_llm": None,
                           "legacy_violation": False}
    if not p["research"] and not p["zero_llm"] and not p.get("missing_entries"):
        out["skipped"] = "没有可自动修复的缺口" + (
            f"（{'/'.join(p['exhausted'])} 已补 {GAP_REPAIR_LIMIT} 次仍不过，留给人工）"
            if p["exhausted"] else "")
        return out
    if dry_run:
        out["dry_run"] = True
        return out

    from . import deep_research, repair
    # 上一次修复若被打断（进程被杀），先把留在 _attempts/ 的原稿放回原位，再从头来
    healed = heal_orphan_archive(tdir)
    if healed:
        append_card_event(tdir / "topic-card.md",
                          f"{state._now()} 自愈：上次修复被打断，已把归档的原稿移回原位（{'、'.join(healed)}）")
    root = Path(project_root) if project_root is not None else Path(_C.TOPICS_ROOT).parent
    card = tdir / "topic-card.md"
    # 写入边界护栏（同 R3.6）：LLM 步骤前后比对 legacy 域指纹
    legacy_before, legacy_snaps = repair._snapshot_legacy(root)   # root 须是项目根：见 project_root 说明

    stamp = state._now().replace("-", "").replace(":", "")
    merged_all: List[str] = []
    for step in p["research"]:
        bib_backup = _backup_bib(tdir, stamp) if step == "background" else None
        moved = _archive(tdir, step, stamp)
        try:
            res = deep_research.deep_dive(topic_id, steps=[step], dry_run=False, runner=runner,
                                          note=gap_note(step, p, tdir, extra_note),
                                          usage_tag=usage_tag or None)
        except Exception as e:  # noqa: BLE001 —— 修复失败不得打断主流程
            res = {"success": False, "error": f"{type(e).__name__}: {e}", "gaps": [step]}
        ok = step not in (res.get("gaps") or [])
        restored: List[str] = []
        if not ok:
            restored = _restore(tdir, moved)
            if restored:
                _clear_dive_gap(topic_id, step)
        merged = merge_cited_bib_entries(tdir, bib_backup) if (ok and step == "background") else []
        merged_all.extend(merged)
        pruned: List[str] = []
        if ok and step == p["research"][-1] and merged_all:
            # 最后一步也重写完了：本轮为保护旧稿而合并回来的条目，若已无人引用则移出
            pruned = prune_uncited_entries(tdir, merged_all)
        codes = "/".join(c for c in p["evidence"] if CODE_STEP.get(c) == step)
        out["research"].append({"step": step, "codes": codes, "ok": ok, "archived": moved,
                                "restored": restored, "error": _run_error(res)[:200], "bib_merged": merged,
                                "bib_pruned": pruned})
        append_card_event(
            card, f"{state._now()} 缺口自动修复：{codes} → 定向重研 {_STEP_LABEL[step]}"
                  + ("（✓ 产物已更新，原稿归档 _attempts/" + (f"；文献库合并回 {len(merged)} 个仍被引用的旧条目" if merged else "")
                     + (f"；移出 {len(pruned)} 个已无人引用的旧条目" if pruned else "") + "）"
                     if ok else "（✗ 重研未产出，原稿已移回）"))
        out["acted"] = out["acted"] or ok

    legacy_diff = repair._legacy_diff(legacy_before, root)
    if legacy_diff["changed"] or legacy_diff["added"]:
        out["legacy_violation"] = True
        out["legacy_restored"] = repair._legacy_rollback(root, legacy_diff["changed"], legacy_snaps)
        append_card_event(card, f"{state._now()} 缺口自动修复：检出对 research_proposals/ 的越界写入，已内容级回滚")

    if p["zero_llm"]:
        rep = repair.repair_topic(tdir, project_root=root, do_reassemble=True)
        out["zero_llm"] = {"after": rep.get("after"),
                           "steps": [s.get("step") for s in rep.get("steps", [])]}
        out["acted"] = True
        append_card_event(
            card, f"{state._now()} 缺口自动修复：{'/'.join(c for c in p['failed'] if c in ZERO_LLM_CODES)}"
                  " → 零 LLM 修复链（引用归一 / 死链清理 / 内联链接 / 重组装）")
    # R3.7：链跑完仍悬空的实键引用 → 补条目 / 改成文字标注
    fill = fill_missing_entries(tdir, runner=runner, project_root=root)
    if fill["added"] or fill["downgraded"] or fill["error"]:
        out["missing_entries"] = {k: fill[k] for k in ("missing", "added", "downgraded", "error")}
    if fill["added"] or fill["downgraded"]:
        out["acted"] = True
        append_card_event(
            card, f"{state._now()} 缺口自动修复：A4 → 补缺失条目 {len(fill['added'])} 个"
                  + (f"；{len(fill['downgraded'])} 处引用核实不到、改为文字标注" if fill["downgraded"] else "")
                  + (f"（{fill['error']}）" if fill["error"] else ""))
    return out


def _self_check() -> None:
    """自检：修复计划、缺口说明、归档 / 移回往返；零 LLM、零 hermes、零生产写入。"""
    import tempfile

    with tempfile.TemporaryDirectory() as tmp:
        tdir = Path(tmp) / "kickoff" / "general-demo-20261127"
        tdir.mkdir(parents=True)
        # 没有自检记录 → 无缺口可修
        assert plan(tdir, {})["research"] == [] and not plan(tdir, {})["zero_llm"], "无自检记录应无计划"
        verdict = {"results": [
            {"code": "A1", "passed": True}, {"code": "G1", "passed": True},
            {"code": "A2", "passed": False, "evidence": "一句话陈述不是问句"},
            {"code": "A3", "passed": False, "evidence": "报告不含首月路线"},
            {"code": "G2", "passed": False, "evidence": "正文 wikilink 2 < 5"},
        ]}
        (tdir / "kickoff-check.json").write_text(json.dumps(verdict, ensure_ascii=False), encoding="utf-8")
        p = plan(tdir, {})
        assert p["research"] == ["problem", "scheme"], p
        assert p["zero_llm"] is True and p["failed"] == ["A2", "A3", "G2"]
        # A2 已补满次数 → 不再重研，只留 A3
        p2 = plan(tdir, {"gap_repair_counts": {"A2": GAP_REPAIR_LIMIT + 1, "A3": 1}})
        assert p2["research"] == ["scheme"] and p2["exhausted"] == ["A2"], p2
        # 刚好到上限（= LIMIT）仍允许再修一次；计数器语义是「验收不过 +1」
        p3 = plan(tdir, {"gap_repair_counts": {"A2": GAP_REPAIR_LIMIT}})
        assert p3["research"] == ["problem", "scheme"], p3

        note = gap_note("problem", p, tdir)
        assert "一句话陈述不是问句" in note and "首月路线" not in note, "缺口说明只带本步的缺口"
        assert str(tdir / "02_problem" / "problem.md") in note and "research_proposals/" in note

        # 归档 / 移回往返
        art = tdir / "02_problem" / "problem.md"
        art.parent.mkdir(parents=True)
        art.write_text("旧稿", encoding="utf-8")
        moved = _archive(tdir, "problem", "20261127T010000Z")
        assert not art.exists() and len(moved) == 1, "归档后原位应空出，深研才会重做"
        assert (tdir / moved[0]["to"]).read_text(encoding="utf-8") == "旧稿", "归档不删除"
        assert _archive(tdir, "problem", "20261127T010000Z") == [], "已归档的再归档是空操作"
        assert _restore(tdir, moved) == ["02_problem/problem.md"] and art.read_text(encoding="utf-8") == "旧稿"
        # 原位已有新稿 → 不覆盖，归档保留
        moved2 = _archive(tdir, "problem", "20261127T010001Z")
        art.write_text("新稿", encoding="utf-8")
        assert _restore(tdir, moved2) == [] and art.read_text(encoding="utf-8") == "新稿", "不得用旧稿盖掉新稿"
        assert (tdir / moved2[0]["to"]).exists(), "归档稿保留（归档不删除）"

        # references.bib 永不归档
        assert all("references.bib" not in rel for rels in RESEARCH_TARGETS.values() for rel in rels)
    print("✓ topic_pipeline.gap_repair 自检通过")


if __name__ == "__main__":
    _self_check()

# -*- coding: utf-8 -*-
"""课题启动包管线（v8）——B4 启动包集成（机械组装，零 LLM）。

深研三步产物 → topic-report.md 课题报告。组装是确定性的：按模板拼接
背景/问题/方案三节原文 + 参考文献节 + 关联课题节；超 G1 上限时保留各节
首部内容并附全文指针（不丢内容，报告是入口不是仓库）。

用法示例：
    python3 scripts/topic_pipeline.py --assemble general-mos2-hhg-20261116
"""
from __future__ import annotations

import re
from pathlib import Path
from typing import Any, Dict, List, Tuple

from . import citations, state
from . import related as related_mod
from .card import append_card_event
from .constants import G1_REPORT_MAX_CHARS

_REPORT_TEMPLATE_HEAD = """# {title}

- 课题 ID: {topic_id}
- 状态: {stage}
- 来源: {source}
- 关联课题: {related}
- 本报告由工作台 B4 机械组装（各节全文见课题目录，此处为整合视图）

## 一、问题一句话陈述

{problem}

## 二、背景调研摘要

{background}

## 三、问题定位

{problem_sec}

## 四、方案分解

{scheme}
{roadmap}
{expected}
{reading_route}
## 五、参考文献

{references}
"""

#: reading-notes.md 至少这么大，才拿来当报告背景节的回退来源
_BG_FALLBACK_MIN_BYTES = 800
#: 报告里「首月路线」节的篇幅上限（超出则节选并给全文指针）
_ROADMAP_MAX_CHARS = 1800
_BG_NOTE = "> 注：本包暂无 `literature-map.md`，以上节选自文献阅读笔记 `reading-notes.md`。"
_BG_MISSING = "（产物缺失，待深研补齐——缺 `01_background/literature-map.md`，亦无可用的文献阅读笔记）"


def _background_text(tdir: Path, limit: int = 2600) -> Tuple[str, str]:
    """报告「背景调研摘要」的文本与来源文件名（v8.0.164）。

    v7 迁移包没有 B1 产物 literature-map.md，但 01_background/reading-notes.md
    是实打实的文献笔记；旧实现此时直接写「产物缺失」——18 个就绪包里 15 个的
    报告因此没有背景节，验收却照样全过。
    """
    lmap = tdir / "01_background" / "literature-map.md"
    if lmap.exists() and lmap.read_text(encoding="utf-8").strip():
        return _read_or(lmap, limit=limit), "literature-map.md"
    notes = tdir / "01_background" / "reading-notes.md"
    if notes.exists() and notes.stat().st_size >= _BG_FALLBACK_MIN_BYTES \
            and notes.read_text(encoding="utf-8").strip():
        return _read_or(notes, limit=limit) + "\n\n" + _BG_NOTE, "reading-notes.md"
    return _BG_MISSING, ""


def _roadmap_text(tdir: Path, limit: int = _ROADMAP_MAX_CHARS) -> str:
    """从 scheme.md 抽出「首月路线」节，供报告完整收录（v8.0.164）。

    报告是入口，方案节只是节选（3600 字符）；旧实现首月路线常落在截断线之后，
    18 个就绪包里 11 个的报告因此不含首月路线。
    """
    scheme = tdir / "03_scheme" / "scheme.md"
    if not scheme.exists():
        return ""
    text = scheme.read_text(encoding="utf-8")
    m = re.search(r"^(#{1,4})[^\n]*首月路线[^\n]*\n", text, re.M)
    if not m:
        return ""
    rest = text[m.end():]
    nxt = re.search(r"^#{1,%d}\s" % len(m.group(1)), rest, re.M)
    body = (rest[:nxt.start()] if nxt else rest).strip()
    if not body:
        return ""
    if len(body) > limit:
        body = body[:limit] + "\n\n……（节选，全文见 `03_scheme/scheme.md`）"
    return f"### 首月路线\n\n{body}\n\n"


def _sentence_cut(text: str, limit: int) -> str:
    """截断到句边界（。；！?），避免句中硬切（v8.0.197，与 arbiter 同口径）."""
    if len(text) <= limit:
        return text
    cut = text[:limit]
    for i in range(len(cut) - 1, max(len(cut) - 120, 0), -1):
        if cut[i] in "。；！?":
            return cut[: i + 1] + "……（节选）"
    return cut.rstrip("，、") + "……（节选）"


#: 阅读路线节选：每个组名起取多长的窗口、整节的开头保留多少。
_ROUTE_LIMIT = 2600
_ROUTE_WINDOW = 700
_ROUTE_LEAD = 300
_ANCHOR_RE = re.compile(r"\[ref:[^\]\|#]+\]|\[\[[^\]\|#]+\]\]")


def _route_excerpt(body: str) -> str:
    """启动阅读路线的节选：开头说明 + 以每个组名首次出现处为起点各取一段窗口。

    **不解析结构。** 2026-12-01 连错三版后的结论：writer 怎么组织这一节没有定式——
    `#### 背景入门` 小节、「**三组速览**：**背景入门**——」内联、`| 组别 |` 表格、
    `#### 组一｜背景入门`、说明文字占前 80% 再列三组……按组切（只认段首）丢了 10 个包，
    从头按句切（2600 字）丢了 14 个。唯一可靠的事实是：23 个包里三个组名都至少出现一次，
    且组名出现处附近就是该组的文献。所以不认结构，只认组名：每个组名**首次**出现处往后
    取 _ROUTE_WINDOW 字（到句边界），窗口之间可重叠不重复计；开头 _ROUTE_LEAD 字说明保留。
    """
    from . import acceptance as _acc
    if len(body) <= _ROUTE_LIMIT:
        return body
    cuts: List[Tuple[int, int]] = [(0, min(_ROUTE_LEAD, len(body)))]
    for pat in _acc.A7_GROUPS:
        m = re.search(pat, body)
        if not m:
            continue
        start = max(0, body.rfind("\n", 0, m.start()) + 1) if "\n" in body[:m.start()] else 0
        end = min(len(body), m.start() + _ROUTE_WINDOW)
        cuts.append((start, end))
    cuts.sort()
    merged: List[List[int]] = []
    for a, b in cuts:
        if merged and a <= merged[-1][1]:
            merged[-1][1] = max(merged[-1][1], b)
        else:
            merged.append([a, b])
    pieces, prev_end, listed = [], 0, set()
    for a, b in merged:
        seg = body[a:b]
        if b < len(body) and not seg.rstrip().endswith(("。", "！", "？", "）", ")", "**", "|")):
            seg = seg[:max(seg.rfind("。"), seg.rfind("\n"))] or seg
        if a > prev_end:
            pieces.append("……")
        pieces.append(seg.strip())
        prev_end = b
    kept = "".join(pieces)
    listed = set(_ANCHOR_RE.findall(kept))
    extra = [a for a in dict.fromkeys(_ANCHOR_RE.findall(body)) if a not in listed]
    if extra:
        kept += "\n\n**其余启动文献**（分组与用途见 scheme.md）：" + "、".join(extra)
    return kept + "\n\n> 全文见 `03_scheme/scheme.md`。"


def _demote_headings(body: str, min_level: int = 4) -> str:
    """节选进报告的节文里的小标题一律降到 #### 及以下（代码块内不动）。

    报告把这一节挂在 `### <节名>` 下。方案里的小标题若也是 ###（v8.0.208 撰写规范的写法：
    `## 启动阅读路线` 下 `### 背景入门`），进了报告就和节名平级——验收 A7 取到「同级或更高级
    标题」为止，节文被截成空。2026-12-03 试压：方案按规范重写，报告却缺「启动阅读路线」节。
    """
    out: List[str] = []
    in_fence = False
    for line in body.split("\n"):
        s = line.lstrip()
        if s.startswith("```") or s.startswith("~~~"):
            in_fence = not in_fence
            out.append(line)
            continue
        m = re.match(r"^(#{1,6})(\s)", line) if not in_fence else None
        out.append("#" * max(len(m.group(1)), min_level) + line[len(m.group(1)):] if m else line)
    return "\n".join(out)


def _scheme_section(tdir: Path, keyword: str, limit: int = 1600) -> str:
    """scheme.md 里标题含 keyword 的节（节选进报告，v8.0.197——预期结果 / 启动阅读路线）。

    报告是学生读的入口；这两节与首月路线同待遇：方案里有则节选进报告，
    方案里没有则整段缺席（验收 A6/A7 如实挂缺口）。
    「启动阅读路线」按组节选（_route_excerpt），三组必齐；其余节按字符截到句边界。
    节文里的小标题先降级（_demote_headings），免得在报告里与节名平级。
    """
    text = _read_or(tdir / "03_scheme" / "scheme.md", limit=200000)
    if "（产物缺失" in text[:20]:
        return ""
    from . import acceptance as _acc
    body = _acc._section_body(text, re.compile(rf"^#{{1,4}}\s[^\n]*{keyword}[^\n]*\n", re.M))
    body = _demote_headings(body.strip())
    if not body:
        return ""
    if keyword == "启动阅读路线":
        if len(body) > _ROUTE_LIMIT:
            body = _route_excerpt(body)
    elif len(body) > limit:
        body = body[:limit].rsplit("。", 1)[0] + "。\n\n> 全文见 `03_scheme/scheme.md`。\n"
    return f"### {keyword}\n\n{body}\n\n"


def _acc_route_body(tdir: Path) -> str:
    """scheme.md 里启动阅读路线一节的源文（无则空串）。"""
    from . import acceptance as _acc
    text = _read_or(tdir / "03_scheme" / "scheme.md", limit=200000)
    if "（产物缺失" in text[:20]:
        return ""
    return _acc._section_body(text, re.compile(r"^#{1,4}\s[^\n]*启动阅读路线[^\n]*\n", re.M)).strip()


def _route_compact(body: str) -> str:
    """报告超 G1 时的阅读路线：每组一行——组名 + 该组窗口内的文献锚点。

    必须带组名（A7 按组名判）。2026-12-01 初版写成「首段 + 全部锚点」，不含组名，
    凡被收缩的包一律判 A7 缺组。与 _route_excerpt 同一根锚：以组名首次出现处为起点取窗口。
    """
    from . import acceptance as _acc
    out = []
    for pat in _acc.A7_GROUPS:
        m = re.search(pat, body)
        if not m:
            continue
        window = body[m.start(): m.start() + 900]
        anchors = list(dict.fromkeys(_ANCHOR_RE.findall(window)))
        out.append(f"- {m.group(0)}：" + ("、".join(anchors) if anchors else "见 scheme.md"))
    rest = [a for a in dict.fromkeys(_ANCHOR_RE.findall(body)) if not any(a in x for x in out)]
    if rest:
        out.append("- 其余启动文献：" + "、".join(rest))
    return "\n".join(out) + "\n\n> 全文见 `03_scheme/scheme.md`。"


def _gen_readme(tdir: Path, title: str) -> str:
    """生成 00_README.md——说明文档 + 前置要求 + 文件地图（零 LLM，v8.0.197 H1）。

    前置要求优先转录 scheme 的「前置要求」节（B3 会写）；没有则机械抽取
    各步「输入」与方案引用的知识库方法页拼出工具/环境清单。
    """
    from . import acceptance as _acc
    sch = tdir / "03_scheme" / "scheme.md"
    stext = sch.read_text(encoding="utf-8") if sch.exists() else ""
    prereq = _acc._section_body(stext, re.compile(r"^#{1,4}\s[^\n]*前置要求[^\n]*\n", re.M)).strip()
    if not prereq:
        blocks = _acc.step_blocks(stext) if stext else {}
        inputs, pages = [], []
        for k, body in blocks.items():
            seg = _acc._field_segment(body, "输入")
            head = re.sub(r"\s+", " ", seg).strip().split("。")[0]
            if head:
                inputs.append(f"- S{k}：{head[:120]}。")
        for wl in sorted(set(re.findall(r"\[\[([^\]|#]+)", stext))):
            pages.append(f"#{wl.strip()}")
        prereq = ("（机械抽取自各步骤「输入」与方案引用的知识库页；知识背景的入门文献见报告"
                  "「启动阅读路线」的背景组）\n\n**工具与环境**：\n" + "\n".join(inputs[:8])
                  + ("\n\n**涉及的方法页**：" + "、".join(pages[:12]) if pages else ""))
    # v9 整合（用户裁决 2026-12-04）：产出分两层——面向交付的最终产物（主报告 + 补充材料）
    # 与工作台流程件（机器入口 + 深研素材）。文件地图按层分组，不再平铺重复标注。
    delivery_rows: List[tuple] = []
    pipeline_rows: List[tuple] = []
    reading: List[str] = []
    if (tdir / "research-report.md").exists():
        delivery_rows.append(("research-report.md",
                              "课题主报告：申请书体连续论证——做什么/为什么/什么思路/什么产出"))
        reading.append("1. `research-report.md`——课题主报告，申请书体连贯论证（先读）；")
    if (tdir / "research-report-supplement.md").exists():
        delivery_rows.append(("research-report-supplement.md",
                              "补充材料：完备理论基座 + 方法原理/公式/实现/操作 + 实施条件（照此执行）"))
        reading.append("2. `research-report-supplement.md`——方法与理论全貌，据此开展研究；")
    pipeline_rows += [
        ("topic-report.md", "B4 机械组装的整合视图（问题/意义/方案/阅读路线节选；机械初筛的载体）"),
        ("02_problem/problem.md", "问题定位：一句话陈述、判定性说明、新颖性对照、可检验判据"),
        ("01_background/literature-map.md", "领域地图与编号文献表（含逐条溯源）"),
        ("03_scheme/scheme.md", "分步方案：每步方法/输入/输出/判据/预计工作量 + 判据口径表"),
        ("agent-brief.md", "给辅助 agent 的逐步执行指令"),
        ("04_references/references.bib", "文献库（每条带 source 溯源）"),
        ("03_scheme/kb-methods-pack.md", "知识库方法素材包（方法卡 = 参数表 + 代表作）"),
    ]
    if not reading:
        reading.append("1. `topic-report.md`——课题全貌与启动要点（主报告尚未产出时先读）；")
    base = len(reading)
    reading += [
        f"{base + 1}. `02_problem/problem.md`——问题怎么判定、判据口径是什么；",
        f"{base + 2}. `01_background/literature-map.md`——领域现状与背景文献；",
        f"{base + 3}. `03_scheme/scheme.md`——具体怎么开展、每步怎么判定完成；",
        f"{base + 4}. `agent-brief.md`——辅助 agent 按此逐步执行；",
        f"{base + 5}. `04_references/references.bib`——按阅读路线分类查阅。",
    ]
    if (tdir / "03_scheme" / "scheme-supplement.md").exists():
        pipeline_rows.append(("03_scheme/scheme-supplement.md",
                              "方案原稿归档（G3 整理前全文 / 推导 / 参数全表；不再作为独立交付）"))
    parts = []
    if delivery_rows:
        parts.append("### 面向交付（最终产物）\n\n"
                     + "\n".join(f"- `{p}`——{d}" for p, d in delivery_rows))
    parts.append("### 工作台流程件（机械初筛与深研素材）\n\n"
                 + "\n".join(f"- `{p}`——{d}" for p, d in pipeline_rows))
    filemap = "\n\n".join(parts)
    return (
        f"# 课题启动包说明：{title}\n\n"
        "> 本包面向接手课题的学生与辅助 agent。产出分两层：`research-report.md` + "
        "`research-report-supplement.md` 是面向交付的最终产物，按阅读顺序即可开工；"
        "其余是工作台流程件——机械初筛（零 LLM 十二项）与深研素材都在这里，"
        "每处需要细节的位置给出素材出处（文献锚点 / 知识库方法页 / 判据口径表）。\n\n"
        "**审核分工**：机械初筛由零 LLM 门禁完成；语义评判由唯一出口 agent 完成——"
        "有新交付时一次联审启动包与两份交付全文，无交付的存量包按原六维评判。\n\n"
        "## 阅读顺序\n\n" + "\n".join(reading) + "\n\n"
        "## 前置要求\n\n" + prereq.strip() + "\n\n"
        "## 包内文件地图\n\n" + filemap + "\n"
    )


def _gen_agent_brief(tdir: Path, title: str) -> str:
    """生成 agent-brief.md——给辅助 agent 的逐步执行指令（零 LLM，v8.0.197 H2）。

    从 scheme 抽取每步：目标（方法段首句）/ 输入 / 完成标准（判据段首句）/ 依据锚点 /
    完成后输出。agent 只需按序执行并核对完成标准。
    """
    from . import acceptance as _acc
    sch = tdir / "03_scheme" / "scheme.md"
    stext = sch.read_text(encoding="utf-8") if sch.exists() else ""
    blocks = _acc.step_blocks(stext) if stext else {}
    out = [
        f"# 辅助 agent 执行简报：{title}",
        "",
        "> 你是接手本课题的辅助 agent。先读 `00_README.md` 与 `topic-report.md`；按下列指令"
        "逐步执行，每步完成后核对「完成标准」，产出「完成后输出」所列结果；细节不足时回到"
        "该步的依据锚点（文献 / 方法页）取完整参数。本课题以理论/数值模拟为主，实验仅作为"
        "后续计划，不作为 agent 的执行项。",
        "",
        "## 执行指令",
        "",
    ]
    for k, body in blocks.items():
        def _first(field, n=140):
            seg = _acc._field_segment(body, field)
            head = re.sub(r"\s+", " ", seg).strip()
            head = re.sub(r"^（[^）]{1,14}）[：:]\s*", "", head.lstrip("：:、\u3000")).rstrip(" -—")
            return (_sentence_cut(head, n)) if head else "（见 scheme.md 对应小节）"
        anchors = sorted(set(re.findall(r"\[ref:([^\]|#]+)\]", body)))[:6]
        page_links = sorted(set(re.findall(r"\[\[([^\]|#]+)", body)))[:6]
        deps = "、".join("[ref:" + a + "]" for a in anchors) + (
            "；方法页：" + "、".join("[[" + a + "]]" for a in page_links) if page_links else "")
        m_head = _acc._STEP_LINE_RE.search(stext)
        head_txt = ""
        for hm in _acc._STEP_LINE_RE.finditer(stext):
            if hm.group(1) == k:
                line = re.sub(r"^#{1,3}\s*", "", hm.group(0)).strip()
                head_txt = re.sub(r"^(?:[一二三四五六七八九十百]+|\d{1,2})[、.．]\s*", "", line)
                head_txt = re.sub(r"^S" + k + r"[：:.\s]*", "", head_txt)[:40]
                break
        out.append("### S" + k + " " + head_txt)
        out.append(f"- 目标：{_first('方法')}")
        out.append(f"- 输入：{_first('输入')}")
        out.append(f"- 完成标准：{_first('判据')}")
        out.append(f"- 依据与方法：{deps or '见 scheme.md 对应步骤'}")
        out.append(f"- 完成后输出：{_first('输出')}")
        out.append("")
    route = _acc._section_body(stext, re.compile(r"^#{1,4}\s[^\n]*启动阅读路线[^\n]*\n", re.M)).strip()
    if route:
        out.append("## 结果分析与对照文献")
        out.append("")
        out.append(route[:900])
        out.append("")
    out.append("---")
    out.append("")
    out.append("全部步骤完成后：对照 `problem.md` 的判定性说明给出三值答案，并把各步产出归档到课题目录。")
    return "\n".join(out)


def _read_or(path: Path, fallback: str = "（产物缺失，待深研补齐）", limit: int = 2600) -> str:
    if not path.exists():
        return fallback
    text = path.read_text(encoding="utf-8").strip()
    if not text:
        return fallback
    if len(text) > limit:
        head = text[:limit]
        # 在最后一个段落边界截断，避免半句
        cut = head.rfind("\n\n")
        if cut > 400:
            head = head[:cut]
        return head + f"\n\n……（节选，全文见 `{path.name}`）"
    return text


def _bib_summary(tdir: Path) -> str:
    bib = tdir / "04_references" / "references.bib"
    if not bib.exists():
        return "（references.bib 缺失，待深研补齐——A4 硬门）"
    lines = [l for l in bib.read_text(encoding="utf-8").splitlines() if l.strip()]
    n_entries = sum(1 for l in lines if l.strip().startswith("@"))
    n_source = sum(1 for l in lines if l.strip().lower().startswith("source:"))
    return (
        f"共 {n_entries} 条 bib 条目，其中 {n_source} 条带 source 溯源行。"
        f"完整条目见 `04_references/references.bib`。\n"
    )


def _wikilink_count(text: str) -> int:
    return len(set(re.findall(r"\[\[([^\]]+)\]\]", text)))


def mount_methods_pack(topic_id: str, tdir: Path = None) -> Dict[str, Any]:
    """B4：按课题关键词聚合 KB 方法页/方法主题/论文方法卡 → 03_scheme/kb-methods-pack.md。

    复用 kb_methods_pack 的匹配器（零 LLM，只读知识库）；A3 验收要求素材包已挂载。

    Args:
        topic_id: 课题 id
        tdir: 显式指定课题目录（默认从状态库解析）
    """
    if tdir is None:
        tdir_path = state.topic_dir(topic_id)
        if tdir_path is None:
            return {"success": False, "error": f"课题不存在或目录缺失: {topic_id}"}
        tdir = Path(tdir_path)
    else:
        tdir = Path(tdir)
    from .card import parse_card
    fields = parse_card(tdir / "topic-card.md")
    text_parts = [str(fields.get("title", "")), str(fields.get("problem", ""))]
    for rel in ("01_background/literature-map.md", "02_problem/problem.md"):
        p = tdir / rel
        if p.exists():
            try:
                text_parts.append(p.read_text(encoding="utf-8")[:3000])
            except Exception:
                pass
    text = "\n".join(text_parts)

    sections: list = [f"# 方法学素材包（{topic_id}）", "", f"> 由 B4 组装时按关键词聚合知识库（{state._now()}）", ""]
    matched = {"method_pages": 0, "method_topics": 0, "paper_cards": 0}
    try:
        import kb_methods_pack as kmp
        kws = kmp._keywords(text)
        for p in (kmp._match_method_pages(kws, top=8) or []):
            sections += [f"## 方法页：{p.get('title', '')}", f"- 来源：{p.get('path', '')}", ""]
            matched["method_pages"] += 1
        for t in (kmp._match_method_topics(kws, top=4) or []):
            sections += [f"## 方法专题：{t.get('title', '')}", f"- 来源：{t.get('path', '')}", ""]
            matched["method_topics"] += 1
        for c in (kmp._match_paper_cards(kws, top=6) or []):
            sections += [f"## 论文方法卡：{c.get('title', '')}", f"- 来源：{c.get('path', '')}", ""]
            matched["paper_cards"] += 1
    except Exception as e:  # noqa: BLE001
        sections += [f"（知识库匹配不可用：{e}）", ""]
    if not any(matched.values()):
        sections += ["（KB 暂无匹配方法页——B3 写作时按参数溯源纪律从检索池补充）", ""]
    out = tdir / "03_scheme" / "kb-methods-pack.md"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(sections), encoding="utf-8")
    return {"success": True, "pack": str(out), "matched": matched}


def _state_dir(topic_id: str) -> Optional[Path]:
    """状态库中登记的课题目录（规范化路径；不存在则 None）。"""
    try:
        p = state.topic_dir(topic_id)
    except Exception:  # noqa: BLE001
        return None
    return Path(p).resolve() if p else None


def assemble_report(topic_id: str, dry_run: bool = False,
                    tdir: Path = None) -> Dict[str, Any]:
    """B4：把深研产物组装为课题报告（零 LLM）。

    Args:
        topic_id: 课题 id
        dry_run: 只预览不写盘
        tdir: 显式指定课题目录（默认从状态库解析）。
              传入时**不读写全局状态**，供离线修复/测试在隔离目录上工作。
    """
    if tdir is None:
        tdir_path = state.topic_dir(topic_id)
        if tdir_path is None:
            return {"success": False, "error": f"课题不存在或目录缺失: {topic_id}"}
        tdir = Path(tdir_path)
    else:
        tdir = Path(tdir)
    from .card import parse_card
    fields = parse_card(tdir / "topic-card.md")
    if tdir is not None and Path(tdir).resolve() == _state_dir(topic_id):
        st_data = state.load_state()
        rec = state.get_topic(st_data, topic_id) or {}
    else:
        # 隔离目录：用课题卡字段兜底，不触碰全局状态
        rec = {"stage": fields.get("stage", ""), "title": fields.get("title", ""),
               "source": fields.get("source", ""), "related": fields.get("related", [])}
    if not dry_run:
        mount_methods_pack(topic_id, tdir=tdir)
        # v8.0.159：B1 写作期以 [ref:N] 序号占位，此处归一为 bib 实键，
        # 使正文与报告引用一致、A4 判据可查证。
        citations.normalize_topic_refs(tdir)

    related = rec.get("related") or fields.get("related") or []
    related_str = "、".join(related) if related else "（暂无，显式声明）"

    bg, bg_source = _background_text(tdir)
    roadmap = _roadmap_text(tdir)
    expected = _scheme_section(tdir, "预期结果")
    reading_route = _scheme_section(tdir, "启动阅读路线")
    prob = _read_or(tdir / "02_problem" / "problem.md", limit=2600)
    scheme = _read_or(tdir / "03_scheme" / "scheme.md", limit=3600)

    def _render(bg_text: str, prob_text: str, scheme_text: str, roadmap_text: str,
                expected_text: str, route_text: str) -> str:
        return _REPORT_TEMPLATE_HEAD.format(
            title=fields.get("title") or rec.get("title", topic_id),
            topic_id=topic_id,
            stage=rec.get("stage", ""),
            source=fields.get("source") or rec.get("source", ""),
            related=related_str,
            problem=fields.get("problem") or rec.get("problem", "（待注册补充）"),
            background=bg_text,
            problem_sec=prob_text,
            scheme=scheme_text,
            roadmap=roadmap_text,
            expected=expected_text,
            reading_route=route_text,
            references=_bib_summary(tdir),
        )

    report = _render(bg, prob, scheme, roadmap, expected, reading_route)
    # G1 篇幅自适应：超限时按比例收缩三节再拼一次（确定性，保证 ≤ 上限）
    if len(report) > G1_REPORT_MAX_CHARS:
        # G1 自适应收缩（v8.0.203 重写）：把节的长度当预算问题解，而不是各节各压一次。
        # 报告 = 固定部分（模板头尾、参考文献、关联区块）+ 可变六节。可变节各有自然上限：
        #   背景 2600 / 问题定位 2600 / 方案 3600 / 首月路线 1800 / 预期结果 1600 / 阅读路线 2600
        # 全部取自然上限会到一万多字，所以按「缩放档位」逐档收紧：每一档把各节上限乘以同一
        # 系数，直到整份报告落进 G1。首月路线与阅读路线有保底形态（阅读路线的紧凑版带组名，
        # A7 仍过），缩到最低档也能保证 A3（报告含首月路线）与 A6/A7 不丢。
        #
        # 此前的问题：首月路线与预期结果从不参与收缩，阅读路线预算一加大（1600 → 2600）
        # 就把最大的包顶出上限（2026-12-01 ati-holography：首月路线 1703 + 预期结果 1415
        # + 阅读路线 2543，背景/方案已压到几百字仍超）。
        caps = {"bg": 2600, "prob": 2600, "scheme": 3600, "roadmap": _ROADMAP_MAX_CHARS,
                "expected": 1600, "route": _ROUTE_LIMIT}
        base_fixed = len(report) - len(bg) - len(prob) - len(scheme) - len(roadmap) \
            - len(expected) - len(reading_route)
        for scale in (0.9, 0.8, 0.7, 0.6, 0.5, 0.4, 0.3):
            bg_n = _background_text(tdir, limit=max(300, int(caps["bg"] * scale)))[0]
            prob_n = _read_or(tdir / "02_problem" / "problem.md", limit=max(300, int(caps["prob"] * scale)))
            scheme_n = _read_or(tdir / "03_scheme" / "scheme.md", limit=max(600, int(caps["scheme"] * scale)))
            roadmap_n = _roadmap_text(tdir, limit=max(400, int(caps["roadmap"] * scale)))
            expected_n = _scheme_section(tdir, "预期结果", limit=max(400, int(caps["expected"] * scale)))
            src = _acc_route_body(tdir)
            if scale <= 0.5 and src:
                route_n = f"### 启动阅读路线\n\n{_route_compact(src)}\n\n"      # 保底形态：带组名
            else:
                route_n = _scheme_section(tdir, "启动阅读路线", limit=max(600, int(caps["route"] * scale)))
            report_n = _render(bg_n, prob_n, scheme_n, roadmap_n, expected_n, route_n)
            if len(re.sub(r"\s", "", report_n)) <= G1_REPORT_MAX_CHARS:
                bg, prob, scheme, roadmap, expected, reading_route = bg_n, prob_n, scheme_n, roadmap_n, expected_n, route_n
                report = report_n
                break
        else:
            # 最低档仍超限：如实交出，由 G1 判据挂缺口，不假装达标
            bg, prob, scheme, roadmap, expected, reading_route = bg_n, prob_n, scheme_n, roadmap_n, expected_n, route_n
            report = report_n
    body_chars = len(report)
    over_limit = body_chars > G1_REPORT_MAX_CHARS
    if dry_run:
        return {"success": True, "dry_run": True, "report_chars": body_chars, "over_limit": over_limit}
    (tdir / "topic-report.md").write_text(report, encoding="utf-8")
    # v8.0.197：说明文档（H1）与 agent 执行简报（H2）随组装生成——零 LLM，存量包重组装即得
    title = fields.get("title") or rec.get("title", topic_id)
    (tdir / "00_README.md").write_text(_gen_readme(tdir, title), encoding="utf-8")
    (tdir / "agent-brief.md").write_text(_gen_agent_brief(tdir, title), encoding="utf-8")
    append_card_event(
        tdir / "topic-card.md",
        f"{state._now()} B4 启动包集成完成（报告 {body_chars} 字符{'，超 G1 上限' if over_limit else ''}；"
        "README/agent-brief 已生成）",
    )
    out = {
        "success": True,
        "topic_id": topic_id,
        "report": str(tdir / "topic-report.md"),
        "report_chars": body_chars,
        "over_limit": over_limit,
        "wikilinks": _wikilink_count(report),
        "background_source": bg_source,
        "roadmap_in_report": bool(roadmap),
    }
    # v8.0.164：课题间关联——生产目录（非隔离修复目录）上写 related 并挂报告「关联课题」节
    if Path(tdir).resolve() == _state_dir(topic_id):
        try:
            # 模块别名 related_mod：本函数局部变量 related（报告头「关联课题」行）会遮蔽模块名
            out["related"] = related_mod.attach(topic_id, Path(tdir))
        except Exception as e:  # noqa: BLE001 —— 关联失败不影响报告产出
            out["related"] = {"error": str(e)[:200]}
    return out

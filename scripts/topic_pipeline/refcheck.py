# -*- coding: utf-8 -*-
"""课题启动包管线（v8）——参考文献核实（v8.0.171，零 LLM，只查不改）。

验收 A4 查的是溯源行的**形式**（每条有没有 source、正文引用能否解析）；这一步查文献**本身**：
带 arXiv 号的查 arXiv API，带 DOI 的查 Crossref，核对标识符是否存在、标题是否对得上。
只写报告（04_references/refcheck.json），不改 references.bib——改不改由人定（复制不删除）。

为什么值得做：2026-11-28 对 4 个达标包 129 条文献实测——一致 105、不一致 3（其中 1 条 arXiv 号
指向另一篇论文，属不可靠引用；另 2 条标识符正确、只是标题被改写）、无标识符 4、其余因接口限流
未查完。出错率约 1%，但一条错引用足以让人怀疑整份启动包，所以要查、要如实标出来。

节奏与缓存：arXiv / Crossref 都是公共服务，条目之间间隔 QUERY_INTERVAL_S 秒，429 退避重试；
结果按标识符缓存在 memory/refcheck-cache.json（跨课题共享——同一篇文献常被多个课题引用，
只查一次）。到时间预算即停，未查的记「未核实」，下次续查。

用法示例：
    python3 scripts/topic_pipeline.py --refcheck <topic_id>       # 核实一个启动包的文献
    python3 scripts/topic_pipeline.py --refcheck all              # 全部已产出的启动包
    cd scripts && python3 -m topic_pipeline.refcheck               # 自检
"""
from __future__ import annotations

import json
import os
import re
import shutil
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Tuple

from common import load_json, now_utc, save_json

from . import citations, state
from .constants import PROJECT_ROOT

ARXIV_API = "https://export.arxiv.org/api/query?id_list={id}"
CROSSREF_API = "https://api.crossref.org/works/{doi}"
#: 条目之间的请求间隔（秒）。arXiv API 建议 ≥3 秒；Crossref 对突发请求返回 429（实测 1 秒也会被限流）
QUERY_INTERVAL_S = 3.0
#: 缓存有效期：文献元数据基本不变；查询失败的短缓存，便于稍后重试
CACHE_TTL = timedelta(days=30)
ERROR_TTL = timedelta(hours=1)
#: 单个课题的核实时限（秒）：到点即停，未查的记「未核实」
DEFAULT_TIME_BUDGET_S = 180
#: 每日流程里顺带核实的时限（秒）——不让它拖慢无人值守的 worker
DAILY_TIME_BUDGET_S = 90
REPORT_REL = "04_references/refcheck.json"

ST_OK = "一致"
ST_MISMATCH = "不一致"
ST_NOT_FOUND = "查无此号"
ST_ERROR = "查询失败"
ST_NO_ID = "无标识符"
ST_NO_TITLE = "缺标题"
ST_SKIPPED = "未核实"

Fetcher = Callable[[str], Tuple[str, str]]      # (status: ok/not_found/error, official_title)
MetaFetcher = Callable[[str], Optional[Dict[str, Any]]]   # 标识符 → {title, authors, year}
Searcher = Callable[[str], List[Dict[str, Any]]]          # 标题 → 候选 [{id, title, authors, year}]


def cache_path() -> Path:
    """标识符缓存（跨课题共享；在 memory/ 下，不入库）。"""
    return Path(PROJECT_ROOT) / "memory" / "refcheck-cache.json"


def norm_title(text: Any) -> str:
    return re.sub(r"[^\w一-鿿]+", "", str(text or "").lower())


def clean_bib_title(text: Any) -> str:
    """官方标题写进 bib 之前的清理：去掉 HTML / JATS 标签与花括号（会破坏 bib 字段），压平空白。"""
    t = re.sub(r"<[^>]+>", "", str(text or ""))
    t = t.replace("{", "").replace("}", "")
    return " ".join(t.split())


#: 英文停用词：比对标题是否「同题 / 改写」时忽略
_STOP_EN = frozenset(("a an the of in on for and or to by with from via at as is are be its their this that these those "
                      "using into between within without under over after before during").split())


def _content_tokens(text: Any) -> List[str]:
    """标题里的实义词（小写、去停用词）。"""
    return [w for w in re.findall(r"[a-z0-9]+", str(text or "").lower()) if w not in _STOP_EN]


def title_key(text: Any) -> str:
    """去停用词后的标题键：「All-optical reconstruction of a crystal band structure」与
    「All-optical reconstruction of crystal band structure」同键。没有拉丁实义词时退回 norm_title。"""
    toks = _content_tokens(text)
    return "".join(toks) if toks else norm_title(text)


def is_paraphrase(bib_title: Any, official: Any) -> bool:
    """bib 标题是否像官方标题的**改写**：bib 的实义词至少 60% 出现在官方标题里（且至少 2 个实义词）。

    用于区分两种「标识符与标题不符」：标题被换了个说法（标识符对）vs 标识符指向了同作者同年的
    **另一篇**论文（标题对、标识符错）——后者实义词几乎不重叠，不能自动改标题
    （2026-11-28 实测：ati 包的 `Vampa2015…` 标题是对的，arXiv 号是同作者同年的另一篇）。
    """
    b, o = _content_tokens(bib_title), set(_content_tokens(official))
    if len(b) < 2:
        return False                      # 没有足够实义词可比（如非英文标题）：不据此自动改
    return sum(1 for w in b if w in o) / len(b) >= 0.6


def titles_match(a: Any, b: Any) -> bool:
    """两个标题是否指同一篇文献：归一化后，一方的前 40 个字符（短标题取较短长度）包含在另一方里。"""
    x, y = norm_title(a), norm_title(b)
    if not x or not y:
        return False
    n = min(40, len(x), len(y))
    return x[:n] in y or y[:n] in x


def http_get_text(url: str, timeout: int = 25, retries: int = 3) -> Tuple[str, str]:
    """GET 文本。Returns (status, text)，status ∈ ok / not_found / error；429 与 5xx 指数退避。"""
    try:
        from external_fetcher import _ACADEMIC_MAILTO, _make_ssl_context
        ua = f"LinSai-CoPilot/1.0 (reference check; mailto:{_ACADEMIC_MAILTO})"
        ctx = _make_ssl_context()
    except Exception:  # noqa: BLE001 —— 抓取器不可用时退回普通请求
        ua, ctx = "LinSai-CoPilot/1.0 (reference check)", None
    for attempt in range(retries + 1):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": ua})
            with urllib.request.urlopen(req, timeout=timeout, context=ctx) as resp:  # noqa: S310
                return "ok", resp.read().decode("utf-8", errors="replace")
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return "not_found", ""
            if e.code in (429, 500, 502, 503, 504) and attempt < retries:
                time.sleep(5 * (attempt + 1))
                continue
            return "error", ""
        except (urllib.error.URLError, OSError):
            if attempt < retries:
                time.sleep(2.0)
                continue
            return "error", ""
    return "error", ""


def fetch_arxiv_title(arxiv_id: str) -> Tuple[str, str]:
    """arXiv API：编号 → 官方标题。Returns (status, title)。"""
    st, text = http_get_text(ARXIV_API.format(id=urllib.parse.quote(arxiv_id.strip())))
    if st != "ok":
        return st, ""
    try:
        root = ET.fromstring(text)
    except ET.ParseError:
        return "error", ""
    ns = "{http://www.w3.org/2005/Atom}"
    node = root.find(f"{ns}entry/{ns}title")
    title = " ".join((node.text or "").split()) if node is not None else ""
    return ("ok", title) if title else ("not_found", "")


def fetch_crossref_title(doi: str) -> Tuple[str, str]:
    """Crossref：DOI → 官方标题。Returns (status, title)。"""
    clean = doi.strip().replace("https://doi.org/", "").replace("http://dx.doi.org/", "")
    st, text = http_get_text("https://api.crossref.org/works/" + urllib.parse.quote(clean, safe=""))
    if st != "ok":
        return st, ""
    try:
        msg = (json.loads(text) or {}).get("message") or {}
    except ValueError:
        return "error", ""
    title = (msg.get("title") or [""])[0] if isinstance(msg, dict) else ""
    return ("ok", str(title)) if title else ("not_found", "")


def _fresh(hit: Any, now: datetime) -> bool:
    if not isinstance(hit, dict) or not hit.get("checked_at"):
        return False
    try:
        checked = datetime.fromisoformat(str(hit["checked_at"]).replace("Z", "+00:00"))
    except ValueError:
        return False
    ttl = ERROR_TTL if hit.get("status") == "error" else CACHE_TTL
    return now - checked < ttl


def _status_of(hit: Dict[str, Any], title: str) -> str:
    st = hit.get("status")
    if st == "error":
        return ST_ERROR
    if st == "not_found":
        return ST_NOT_FOUND
    official = clean_bib_title(hit.get("official_title"))
    if not norm_title(title):
        return ST_NO_TITLE            # 有标识符、查得到，但条目没写标题（v7 批量回填的条目普遍如此）
    return ST_OK if titles_match(title, official) else ST_MISMATCH


def check_topic(topic_id: str, dry_run: bool = False, cache_file: Optional[Path] = None,
                budget_s: float = DEFAULT_TIME_BUDGET_S, fetchers: Optional[Tuple[Fetcher, Fetcher]] = None,
                sleep: Optional[Callable[[float], None]] = None, now: Optional[datetime] = None) -> Dict[str, Any]:
    """核实一个启动包的全部文献条目（只写报告与缓存，不改 bib）。

    Args:
        fetchers: (arXiv 查询, Crossref 查询)，可注入（测试不打网络）
        sleep: 请求间隔函数（测试可打桩）
    Returns:
        {success, topic_id, total, summary, mismatches, path?, error?}
    """
    rec_dir = state.topic_dir(topic_id)
    if rec_dir is None:
        return {"success": False, "error": f"课题不存在或目录缺失: {topic_id}"}
    tdir = Path(rec_dir)
    bib = tdir / "04_references" / "references.bib"
    if not bib.exists():
        return {"success": False, "error": f"references.bib 缺失: {topic_id}"}
    now = now or datetime.now(timezone.utc)
    sleep = sleep or time.sleep          # 调用时取，测试可打桩 refcheck.time.sleep
    entries = citations._bib_entries(bib.read_text(encoding="utf-8"))
    cfile = Path(cache_file) if cache_file is not None else cache_path()
    cache = load_json(cfile, default={}) if cfile.exists() else {}
    if not isinstance(cache, dict):
        cache = {}
    fa, fc = fetchers or (fetch_arxiv_title, fetch_crossref_title)
    t0 = time.monotonic()
    queried = 0
    rows: List[Dict[str, Any]] = []
    for key, entry in entries:
        ax = citations._entry_arxiv(entry)
        doi = citations._entry_doi(entry)
        title = citations._entry_field(entry, "title")
        if not ax and not doi:
            rows.append({"key": key, "id": "", "status": ST_NO_ID, "title": title, "official_title": ""})
            continue
        ident = f"arxiv:{ax}" if ax else f"doi:{doi}"
        hit = cache.get(ident)
        if not _fresh(hit, now):
            if time.monotonic() - t0 > budget_s:
                rows.append({"key": key, "id": ident, "status": ST_SKIPPED, "title": title, "official_title": ""})
                continue
            if queried:
                sleep(QUERY_INTERVAL_S)
            st, official = fa(ax) if ax else fc(doi)
            queried += 1
            hit = {"checked_at": now.strftime("%Y-%m-%dT%H:%M:%SZ"), "status": st, "official_title": official}
            cache[ident] = hit
        rows.append({"key": key, "id": ident, "status": _status_of(hit, title),
                     "title": title, "official_title": hit.get("official_title", "")})
    summary = {s: sum(1 for r in rows if r["status"] == s)
               for s in (ST_OK, ST_MISMATCH, ST_NO_TITLE, ST_NOT_FOUND, ST_ERROR, ST_NO_ID, ST_SKIPPED)}
    out: Dict[str, Any] = {"success": True, "topic_id": topic_id, "total": len(entries), "summary": summary,
                           "mismatches": [r for r in rows if r["status"] == ST_MISMATCH],
                           "queried": queried}
    if not dry_run:
        try:
            cfile.parent.mkdir(parents=True, exist_ok=True)
            save_json(cfile, cache)
        except OSError as e:
            out["cache_error"] = str(e)[:200]
        report_path = tdir / REPORT_REL
        save_json(report_path, {"at": now_utc(), "topic_id": topic_id, "total": len(entries),
                                "summary": summary, "entries": rows})
        out["path"] = str(report_path)
    return out


def summary_line(summary: Dict[str, Any]) -> str:
    """总览里的一格：一致 a / 可核实 n（不一致 b）；从未核实时返回空串。"""
    if not summary:
        return ""
    verifiable = sum(int(summary.get(k, 0) or 0) for k in (ST_OK, ST_MISMATCH, ST_NOT_FOUND))
    text = f"一致 {summary.get(ST_OK, 0)}/{verifiable}"
    extra = []
    if summary.get(ST_MISMATCH):
        extra.append(f"不一致 {summary[ST_MISMATCH]}")
    if summary.get(ST_NO_TITLE):
        extra.append(f"缺标题 {summary[ST_NO_TITLE]}")
    if summary.get(ST_NOT_FOUND):
        extra.append(f"查无 {summary[ST_NOT_FOUND]}")
    if summary.get(ST_ERROR) or summary.get(ST_SKIPPED):
        extra.append("部分未核实")
    return text + (f"（{'、'.join(extra)}）" if extra else "")


def read_report(tdir: Path) -> Dict[str, Any]:
    """读课题的核实报告（没有则返回空 dict）。"""
    p = Path(tdir) / REPORT_REL
    if not p.exists():
        return {}
    try:
        data = json.loads(p.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    return data if isinstance(data, dict) else {}


def run_after_pass(topic_id: str, budget_s: float = DAILY_TIME_BUDGET_S, fix: bool = True) -> Dict[str, Any]:
    """供每日流程 / --repair 在验收全过后调用：核实文献，并修正能被官方元数据唯一确认的不一致条目。

    任何失败都不影响主流程（外部接口的问题不能拖垮无人值守的 worker）。Returns {checked, mismatches, changed}。
    """
    out: Dict[str, Any] = {"checked": False, "mismatches": 0, "changed": []}
    try:
        res = check_topic(topic_id, budget_s=budget_s)
        out["checked"] = bool(res.get("success"))
        out["mismatches"] = len(res.get("mismatches") or [])
        if fix and (res.get("mismatches") or (res.get("summary") or {}).get(ST_NO_TITLE)):
            fx = fix_topic(topic_id)
            out["changed"] = fx.get("changed") or []
    except Exception:  # noqa: BLE001
        pass
    return out


def _self_check() -> None:
    """自检：标题比对、状态归并、缓存有效期、解析（不打网络）。"""
    assert titles_match("Attosecond photoemission from surfaces", "ATTOSECOND photoemission from surfaces!")
    assert titles_match("Probing ultrafast coherent bandgap modulation in monolayer WSe2 by nonlinear optics",
                        "Ultrafast Coherent Bandgap Modulation Probed by Parametric Nonlinear Optics") is False, \
        "标题差别大应判不一致"
    assert titles_match("Strong-field ionization of", "Strong-field ionization of two-dimensional materials")
    assert not titles_match("", "x")
    ok = {"status": "ok", "official_title": "A real paper title", "checked_at": "2026-11-28T00:00:00Z"}
    assert _status_of(ok, "A real paper title") == ST_OK
    assert _status_of(ok, "Totally different") == ST_MISMATCH
    assert _status_of({"status": "not_found"}, "x") == ST_NOT_FOUND
    assert _status_of({"status": "error"}, "x") == ST_ERROR
    now = datetime(2026, 11, 28, tzinfo=timezone.utc)
    assert _fresh(ok, now) and not _fresh(ok, now + timedelta(days=31))
    assert not _fresh({"status": "error", "checked_at": "2026-11-28T00:00:00Z"}, now + timedelta(hours=2)), "失败结果短缓存"
    assert _fresh({"status": "error", "checked_at": "2026-11-28T00:30:00Z"}, now), "半小时前的失败仍算新鲜（不立刻重试）"
    assert not _fresh("junk", now)
    assert title_key("All-optical reconstruction of a crystal band structure") == title_key("All-optical reconstruction of crystal band structure")
    assert is_paraphrase("Attosecond photoemission from surfaces",
                         "Energy-dependent photoemission delays from noble metal surfaces by attosecond interferometry")
    assert is_paraphrase("Probing Ultrafast Coherent Bandgap Modulation in Monolayer WSe2 by Nonlinear Optics",
                         "Ultrafast Coherent Bandgap Modulation Probed by Parametric Nonlinear Optics")
    assert not is_paraphrase("All-optical reconstruction of a crystal band structure",
                             "Ultrafast control of strong-field electron dynamics in solids"), "实义词不重叠：不是改写"
    assert not is_paraphrase("非英文标题", "Some English Title"), "没有可比的英文实义词：不自动改"
    n1 = "needs_review: 编号行无法可靠解析标题; 编号行原文: G. Zograf, A. Yu. Polyakov, et al., Nat. Photonics 18, 751 (2024), doi:10.1038/s41566-024-01444-9."
    assert ident_in_note("10.1038/S41566-024-01444-9", n1) and not ident_in_note("10.1038/other", n1)
    assert note_surname(n1) == "zograf", note_surname(n1)
    assert note_surname("编号行原文: Šmejkal L, Sinova J, Jungwirth T. Emerging…") == "šmejkal", "带变音符号的姓氏原样保留"
    assert ident_in_note("2503.20161v2", "编号行原文: Y. Tang, et al., arXiv:2503.20161 (2025).")
    s = summary_line({ST_OK: 18, ST_MISMATCH: 1, ST_ERROR: 2})
    assert s == "一致 18/19（不一致 1、部分未核实）", s
    assert summary_line({}) == ""
    print("✓ topic_pipeline.refcheck 自检通过")



# ---------------------------------------------------------------------------
# 修正（v8.0.173）：只做能被官方元数据唯一确认的两类修正，原稿留底
# ---------------------------------------------------------------------------

ARXIV_SEARCH = "https://export.arxiv.org/api/query?search_query={q}&max_results=5"
CROSSREF_SEARCH = "https://api.crossref.org/works?query.bibliographic={q}&rows=5"
_ATOM = "{http://www.w3.org/2005/Atom}"


def _norm_surname(name: Any) -> str:
    """人名 → 归一化姓氏（'Qiaomei Liu' / 'Liu, Qiaomei' → 'liu'）。"""
    parts = [p for p in re.split(r"[,，\s]+", str(name or "").strip()) if p]
    return re.sub(r"[^\w一-鿿]", "", (parts[0] if "," in str(name or "") else parts[-1]).lower()) if parts else ""


def _arxiv_entry(node: "ET.Element") -> Optional[Dict[str, Any]]:
    title = " ".join((node.findtext(_ATOM + "title") or "").split())
    if not title:
        return None
    link = node.findtext(_ATOM + "id") or ""
    aid = link.rsplit("/abs/", 1)[-1].strip() if "/abs/" in link else ""
    return {"id": aid, "title": title,
            "authors": [_norm_surname(a.findtext(_ATOM + "name")) for a in node.findall(_ATOM + "author")],
            "year": (node.findtext(_ATOM + "published") or "")[:4]}


def fetch_meta_arxiv(arxiv_id: str) -> Optional[Dict[str, Any]]:
    """arXiv 编号 → {title, authors, year}；查无 / 失败返回 None。"""
    st, text = http_get_text(ARXIV_API.format(id=urllib.parse.quote(arxiv_id.strip())))
    if st != "ok":
        return None
    try:
        node = ET.fromstring(text).find(_ATOM + "entry")
    except ET.ParseError:
        return None
    return _arxiv_entry(node) if node is not None else None


def _crossref_item(msg: Dict[str, Any]) -> Dict[str, Any]:
    year = ""
    for key in ("issued", "published", "created"):
        parts = (msg.get(key) or {}).get("date-parts") or []
        if parts and parts[0]:
            year = str(parts[0][0] or "")
            break
    return {"id": str(msg.get("DOI") or ""), "title": str((msg.get("title") or [""])[0] or ""),
            "authors": [_norm_surname(a.get("family") or a.get("name") or "") for a in (msg.get("author") or [])],
            "year": year}


def fetch_meta_crossref(doi: str) -> Optional[Dict[str, Any]]:
    """DOI → {title, authors, year}；查无 / 失败返回 None。"""
    clean = doi.strip().replace("https://doi.org/", "").replace("http://dx.doi.org/", "")
    st, text = http_get_text("https://api.crossref.org/works/" + urllib.parse.quote(clean, safe=""))
    if st != "ok":
        return None
    try:
        msg = (json.loads(text) or {}).get("message") or {}
    except ValueError:
        return None
    return _crossref_item(msg) if msg.get("title") else None


def search_arxiv(title: str) -> List[Dict[str, Any]]:
    """arXiv 标题检索（ti:"…"）→ 候选列表（最多 5 条）。"""
    st, text = http_get_text(ARXIV_SEARCH.format(q=urllib.parse.quote(f'ti:"{title}"')))
    if st != "ok":
        return []
    try:
        root = ET.fromstring(text)
    except ET.ParseError:
        return []
    return [m for m in (_arxiv_entry(n) for n in root.findall(_ATOM + "entry")) if m]


def search_crossref(title: str) -> List[Dict[str, Any]]:
    """Crossref 书目检索 → 候选列表（最多 5 条）。"""
    st, text = http_get_text(CROSSREF_SEARCH.format(q=urllib.parse.quote(title)))
    if st != "ok":
        return []
    try:
        items = ((json.loads(text) or {}).get("message") or {}).get("items") or []
    except ValueError:
        return []
    return [_crossref_item(m) for m in items if isinstance(m, dict) and m.get("title")]


def _year_close(a: str, b: str) -> bool:
    if not a or not b or not (a.isdigit() and b.isdigit()):
        return True                      # 任一方缺年份时不据此否定
    return abs(int(a) - int(b)) <= 1     # 预印本与正式发表可能跨年


def _norm_ident(text: Any) -> str:
    """标识符归一（比对用）：小写、去 DOI 前缀与空白、arXiv 号去版本后缀。"""
    t = str(text or "").lower()
    t = t.replace("https://doi.org/", "").replace("http://dx.doi.org/", "").replace("doi:", "")
    t = re.sub(r"\s+", "", t)
    return re.sub(r"v\d+$", "", t)


def ident_in_note(ident_val: str, note: Any) -> bool:
    """条目备注（编号行原文）里是否写着这个标识符——写着，说明标识符直接来自原始出处行。"""
    n = _norm_ident(note)
    return bool(ident_val) and _norm_ident(ident_val) in n


def note_surname(note: Any) -> str:
    """从备注的「编号行原文」里取第一作者姓氏（'G. Zograf, A. Yu. Polyakov, …' → 'zograf'）。"""
    seg = str(note or "")
    for marker in ("编号行原文:", "编号行原文：", "原文:", "原文："):
        if marker in seg:
            seg = seg.split(marker, 1)[1]
            break
    first = re.split(r"[,，;；]", seg, 1)[0]
    toks = [t for t in re.split(r"\s+", first.strip()) if t]
    if not toks:
        return ""
    if len(toks) >= 2 and re.fullmatch(r"[A-ZÀ-Þ]\.?", toks[-1]):
        cand = toks[0]                      # 'Šmejkal L' → 姓在前
    else:
        cand = toks[-1]                     # 'G. Zograf' → 姓在后
    return re.sub(r"[^\w一-鿿]", "", cand.lower())      # 保留带变音符号的字母（Šmejkal → šmejkal）


def _base_id(ident: str) -> str:
    """arXiv 号去掉版本后缀（1808.04690v2 → 1802… 不带 v），便于比较。"""
    return re.sub(r"v\d+$", "", str(ident or "").strip().lower())


def plan_fixes(rows: List[Dict[str, Any]], entries: List[Tuple[str, str]],
               meta: Optional[Dict[str, Optional[Dict[str, Any]]]] = None,
               hits: Optional[Dict[str, List[Dict[str, Any]]]] = None) -> List[Dict[str, Any]]:
    """对「不一致」的条目逐条给出修正计划（纯函数；检索结果与元数据由调用方注入）。

    判定顺序（v8.0.173）：
      1. id：按 bib 标题检索到**唯一**同题文献（作者、年份吻合）且标识符不同 → 标题正确、标识符错了 → 修正标识符
      2. title：否则，若标识符对应的作者与年份同 bib 吻合 → 标识符正确、标题被改写 → 改用官方标题
      3. 其余记 unresolved（须人工核对）
    先检索再比对作者，是为了不把「同作者同年的另一篇论文」误当成标题改写。
    """
    by_key = dict(entries)
    meta, hits = meta or {}, hits or {}
    plan: List[Dict[str, Any]] = []
    for row in rows:
        if row.get("status") not in (ST_MISMATCH, ST_NO_TITLE):
            continue
        key = str(row.get("key"))
        entry = by_key.get(key, "")
        ident = str(row.get("id") or "")
        kind, _, val = ident.partition(":")
        bib_title = citations._entry_field(entry, "title")
        bib_author = citations._entry_first_author(entry)
        bib_year = citations._entry_year(entry)
        if row.get("status") == ST_NO_TITLE:
            # 条目没写标题：按标识符取官方标题补上。凭据三选一（条目 note 里通常留着编号行原文）：
            #   ① 原文里写着这个标识符（DOI / arXiv 号直接来自出处行）；② 原文里能找到官方标题；
            #   ③ 原文里的第一作者与官方元数据的作者吻合、年份相近。
            # 三样都对不上就不补（标识符可能有误）。
            official = clean_bib_title(row.get("official_title"))
            note = citations._entry_field(entry, "note")
            m = meta.get(ident)
            how = ""
            if official:
                if ident_in_note(val, note):
                    how = "备注原文里写着这个标识符"
                elif norm_title(official)[:30] in norm_title(note):
                    how = "官方标题与备注里的编号行原文吻合"
                elif (m and note_surname(note) and note_surname(note) in (m.get("authors") or [])
                      and _year_close(citations._entry_year(entry), m.get("year", ""))):
                    how = "备注原文的第一作者、年份与官方元数据吻合"
            if official and how:
                plan.append({"key": key, "kind": "add_title", "id": ident, "bib_title": "",
                             "official_title": official, "note": f"条目缺标题：按标识符补官方标题（{how}）"})
            else:
                plan.append({"key": key, "kind": "unresolved", "id": ident, "bib_title": "",
                             "note": "条目缺标题，且标识符 / 官方标题 / 作者都对不上条目备注里的原文（或查不到）→ 须人工核对"})
            continue
        exact = [c for c in hits.get(ident, [])
                 if c.get("id") and _base_id(c["id"]) != _base_id(val)
                 and title_key(c.get("title")) == title_key(bib_title)
                 and (not bib_author or bib_author in (c.get("authors") or []))
                 and _year_close(bib_year, c.get("year", ""))]
        m = meta.get(ident)
        if len(exact) == 1:
            plan.append({"key": key, "kind": "id", "id": ident, "new_id": f"{kind}:{exact[0]['id']}",
                         "bib_title": bib_title, "official_title": exact[0].get("title", ""),
                         "note": "按标题检索到唯一同题文献（作者、年份吻合）→ 修正标识符"})
        elif (m and bib_author and bib_author in (m.get("authors") or [])
              and _year_close(bib_year, m.get("year", "")) and is_paraphrase(bib_title, m.get("title", ""))):
            plan.append({"key": key, "kind": "title", "id": ident, "bib_title": bib_title,
                         "official_title": clean_bib_title(m.get("title")),
                         "note": "标识符对应的作者与年份吻合、标题检索无同题文献、且 bib 标题是官方标题的改写："
                                 "标识符正确，标题被改写 → 改用官方标题"})
        else:
            plan.append({"key": key, "kind": "unresolved", "id": ident, "bib_title": bib_title,
                         "official_title": (m or {}).get("title", "") if m else "",
                         "note": "无法自动确认（同题检索无唯一结果，或作者 / 年份不吻合，或标识符指向的是"
                                 "同作者同年的另一篇论文）→ 须人工核对"})
    return plan


def _replace_field(entry: str, field: str, value: str) -> Tuple[str, bool]:
    """替换 bib 条目里某字段的值（`field = {…}`）。Returns (新条目, 是否改动)。"""
    pat = re.compile(r"(\b" + re.escape(field) + r"\s*=\s*\{)([^{}]*)(\})", re.I)
    new, n = pat.subn(lambda m: m.group(1) + value + m.group(3), entry, count=1)
    return new, n > 0


def _write_atomic(path: Path, text: str) -> None:
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(text, encoding="utf-8")
    os.replace(tmp, path)


def apply_fixes(tdir: Path, plan: List[Dict[str, Any]], stamp: Optional[str] = None) -> Dict[str, Any]:
    """按计划改写 references.bib；改之前把原稿留底到 _attempts/<时间戳>/04_references/。

    Returns {changed: [...], skipped: [...]}（dry 性质由调用方决定：这里真的写）。
    """
    todo = [f for f in plan if f.get("kind") in ("title", "add_title", "id")]
    out: Dict[str, Any] = {"changed": [], "skipped": []}
    bib = tdir / "04_references" / "references.bib"
    if not todo or not bib.exists():
        return out
    text = bib.read_text(encoding="utf-8")
    entries = dict(citations._bib_entries(text))
    for fix in todo:
        entry = entries.get(fix["key"])
        if entry is None:
            out["skipped"].append({**fix, "why": "条目已不存在"})
            continue
        if fix["kind"] == "add_title":
            # 条目没有 title 字段：在首行（@type{key,）之后插一行
            head = re.compile(r"^(@\w+\s*\{\s*[^,\n]+,\s*\n)", re.M)
            if not head.search(entry) or re.search(r"\btitle\s*=", entry, re.I):
                out["skipped"].append({**fix, "why": "条目已有标题或格式无法识别"})
                continue
            new_entry, ok = head.sub(lambda m: m.group(1) + "  title = {" + fix["official_title"] + "},\n", entry, count=1), True
        elif fix["kind"] == "title":
            new_entry, ok = _replace_field(entry, "title", fix["official_title"])
        else:
            kind, _, val = fix["new_id"].partition(":")
            new_entry, ok = _replace_field(entry, "eprint" if kind == "arxiv" else "doi", val)
        if not ok or new_entry == entry:
            out["skipped"].append({**fix, "why": "条目里没有可替换的字段"})
            continue
        text = text.replace(entry, new_entry, 1)
        out["changed"].append(fix)
    if out["changed"]:
        stamp = stamp or now_utc().replace("-", "").replace(":", "")
        backup = tdir / "_attempts" / stamp / "04_references" / "references.bib"
        backup.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(bib, backup)             # 原稿留底（复制不删除）
        _write_atomic(bib, text)
    return out


def fix_topic(topic_id: str, dry_run: bool = False,
              meta: Optional[Dict[str, Optional[Dict[str, Any]]]] = None,
              hits: Optional[Dict[str, List[Dict[str, Any]]]] = None,
              searchers: Optional[Dict[str, Searcher]] = None,
              metas: Optional[Dict[str, MetaFetcher]] = None,
              sleep: Optional[Callable[[float], None]] = None) -> Dict[str, Any]:
    """对一个启动包执行「修正」：只改能被官方元数据唯一确认的条目；改后重新核实并更新报告。

    不一致的条目才需要查询：每条先按标题检索一次；检索不到同题文献时再取一次标识符的元数据。
    meta / hits 可注入（测试不打网络）；注入了的不查网络。
    """
    rec_dir = state.topic_dir(topic_id)
    if rec_dir is None:
        return {"success": False, "error": f"课题不存在或目录缺失: {topic_id}"}
    tdir = Path(rec_dir)
    report = read_report(tdir)
    if not report:
        return {"success": False, "error": f"还没有核实报告，先跑 --refcheck: {topic_id}"}
    rows = report.get("entries") or []
    bad = [r for r in rows if r.get("status") in (ST_MISMATCH, ST_NO_TITLE)]
    if not bad:
        return {"success": True, "topic_id": topic_id, "plan": [], "changed": [], "skipped": [], "unresolved": []}
    bib = tdir / "04_references" / "references.bib"
    entries = citations._bib_entries(bib.read_text(encoding="utf-8"))
    by_key = dict(entries)
    meta, hits = dict(meta or {}), dict(hits or {})
    searchers = searchers or {"arxiv": search_arxiv, "doi": search_crossref}
    metas = metas or {"arxiv": fetch_meta_arxiv, "doi": fetch_meta_crossref}
    sleep = sleep or time.sleep
    queried = 0
    # dry-run 也要检索才能给出计划（只读查询，不写任何东西）
    for row in bad:
        ident = str(row.get("id") or "")
        kind, _, val = ident.partition(":")
        if ident in hits:
            continue
        entry = by_key.get(str(row.get("key")), "")
        if row.get("status") == ST_NO_TITLE:
            # 官方标题已在核实报告里；备注原文里有标识符或有标题就不必再查，否则取一次元数据核作者
            if ident in meta:
                continue
            note = citations._entry_field(entry, "note")
            official = clean_bib_title(row.get("official_title"))
            if official and (ident_in_note(val, note) or norm_title(official)[:30] in norm_title(note)):
                continue
            if queried:
                sleep(QUERY_INTERVAL_S)
            meta[ident] = (metas.get(kind) or (lambda _v: None))(val)
            queried += 1
            continue
        bib_title = citations._entry_field(entry, "title")
        if queried:
            sleep(QUERY_INTERVAL_S)
        hits[ident] = (searchers.get(kind) or (lambda _t: []))(bib_title) if bib_title else []
        queried += 1
        base = _base_id(val)
        found = [c for c in hits[ident]
                 if c.get("id") and _base_id(c["id"]) != base and norm_title(c.get("title")) == norm_title(bib_title)]
        if found or ident in meta:
            continue
        if queried:
            sleep(QUERY_INTERVAL_S)
        meta[ident] = (metas.get(kind) or (lambda _v: None))(val)
        queried += 1
    plan = plan_fixes(rows, entries, meta=meta, hits=hits)
    unresolved = [f for f in plan if f["kind"] == "unresolved"]
    out: Dict[str, Any] = {"success": True, "topic_id": topic_id, "dry_run": dry_run, "plan": plan,
                           "changed": [], "skipped": [], "unresolved": unresolved, "queried": queried}
    if dry_run:
        return out
    applied = apply_fixes(tdir, plan)
    res = check_topic(topic_id)                 # 改过标识符的条目按新标识符再查一次（其余走缓存）
    new_report = read_report(tdir)
    out.update(changed=applied["changed"], skipped=applied["skipped"], summary=res.get("summary"))
    if new_report:
        new_report["fixes"] = {"at": now_utc(), "changed": applied["changed"], "skipped": applied["skipped"],
                               "unresolved": unresolved}
        save_json(tdir / REPORT_REL, new_report)
    return out

if __name__ == "__main__":
    _self_check()

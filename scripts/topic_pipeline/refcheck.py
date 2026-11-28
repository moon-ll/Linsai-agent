# -*- coding: utf-8 -*-
"""课题启动包管线（v8）——参考文献核实（v8.0.171，零 LLM，只查不改）。

验收 A4 查的是溯源行的**形式**（每条有没有 source、正文引用能否解析）；这一步查文献**本身**：
带 arXiv 号的查 arXiv API，带 DOI 的查 Crossref，核对标识符是否存在、标题是否对得上。
核实本身只写报告（04_references/refcheck.json），不改 references.bib；`--fix` 另做「修正」
（v8.0.173 起，见下）——只改能被官方元数据唯一确认的条目，原稿留底（复制不删除）。

为什么值得做：2026-11-28 对 4 个达标包 129 条文献实测——一致 105、不一致 3（其中 1 条 arXiv 号
指向另一篇论文，属不可靠引用；另 2 条标识符正确、只是标题被改写）、无标识符 4、其余因接口限流
未查完。出错率约 1%，但一条错引用足以让人怀疑整份启动包，所以要查、要如实标出来。

标识符的三类毛病（v8.0.179，均零 LLM、均须官方元数据确认才改）：
  ① doi / eprint 字段里混进了中文批注（v7 批量回填：「10.1038/nphys3369（该文为…」）——取标识符本身去查，
     确认后改回干净的标识符（clean_id）；
  ② 条目没有标识符，但备注里写着号（「arXiv:2408.02569」「DOI 10.1038/…」或知识库论文页名）——确认后补上（add_id）；
  ③ 条目没有标识符、备注里也没有号——按标题检索到唯一同题文献（作者、年份吻合）才补上。
  都确认不了的如实标「须人工核对」，不往 bib 里写错号。
v8.0.181 再补四处的「认得真实产物」：
  ④ 标题字段里是作者名 / 截断的公式（回填时解析坏了），而标识符对应的官方标题就在备注的编号行原文里 → 改用官方标题；
     arXiv 号指错了论文，而条目的 DOI 与标题对得上 → 用知识库页名里的号改正，或（arXiv 记录登记的是别的 DOI）删去；
  ⑤ arXiv 记录登记的 DOI 正是条目的 DOI → 同一篇论文的预印本，标题不同也算一致；
  ⑥ 比对标题时归一 LaTeX 重音（{\'e} → é）与 Unicode 重音；
  ⑦ 查询失败（限流 / 超时）的条目记「下次再查」，不进「确认补不下」的名单。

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
import unicodedata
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
_ATOM = "{http://www.w3.org/2005/Atom}"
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
#: 「修正」一步的查询时限（秒）：只对需要确认的条目发请求，到点即停、没查的下次续查
FIX_TIME_BUDGET_S = 150
#: 上次修正时「确认不了」的条目，隔多少天再试一次（期间可能是接口故障）
UNRESOLVED_RETRY_DAYS = 7
#: 判定规则的版本号：规则变严 / 变宽（能多确认一类条目）时加一，旧记录里「确认不了」的条目按新规则重判一次，
#: 不受 UNRESOLVED_RETRY_DAYS 限制。v8.0.179 = 1，v8.0.181 = 2
FIX_RULES_VERSION = 2
REPORT_REL = "04_references/refcheck.json"

ST_OK = "一致"
ST_MISMATCH = "不一致"
ST_NOT_FOUND = "查无此号"
ST_ERROR = "查询失败"
ST_NO_ID = "无标识符"
ST_NO_TITLE = "缺标题"
ST_SKIPPED = "未核实"

Fetcher = Callable[[str], Tuple[str, ...]]     # (status: ok/not_found/error, official_title[, 该版本登记的 DOI])
MetaFetcher = Callable[[str], Optional[Dict[str, Any]]]   # 标识符 → {title, authors, year}
Searcher = Callable[[str], Optional[List[Dict[str, Any]]]]   # 标题 → 候选 [{id, title, authors, year}]；查询失败返回 None


def cache_path() -> Path:
    """标识符缓存（跨课题共享；在 memory/ 下，不入库）。"""
    return Path(PROJECT_ROOT) / "memory" / "refcheck-cache.json"


#: LaTeX 写的重音：{\'e}、"o、\~n、\c{c}、\v{s}；以及 \ss \ae \o 这类字母命令
_LATEX_ACCENT_RES = (re.compile(r"\{?\\[`'^\"~=.]\s*\{?\s*([A-Za-z])\s*\}?"),
                     re.compile(r"\{?\\[uvHtcdbkr]\s*\{\s*([A-Za-z])\s*\}"),
                     re.compile(r"\{?\\(ss|ae|AE|oe|OE|o|O|l|L|i|j)(?![A-Za-z])\}?"))


def fold_text(text: Any) -> str:
    """比对用的文字归一（v8.0.181）：LaTeX 重音（{\\'e} → e、\\ss → ss）、Unicode 去重音（Néel → neel）、小写。
    2026-11-28 实测 bichromatic 包 3 条「不一致」只是标题里的 é 写成了 {\\'e}。"""
    t = str(text or "")
    for pat in _LATEX_ACCENT_RES:
        t = pat.sub(lambda m: m.group(1), t)
    t = t.replace("{", "").replace("}", "")       # 保护大小写的花括号（{Néel}、{MoS2}）与嵌套的 {\\v{s}} 留下的括号
    t = unicodedata.normalize("NFKD", t)
    return "".join(ch for ch in t if not unicodedata.combining(ch)).lower()


def norm_title(text: Any) -> str:
    return re.sub(r"[^\w一-鿿]+", "", fold_text(text))


def clean_bib_title(text: Any) -> str:
    """官方标题写进 bib 之前的清理：去掉 HTML / JATS 标签与花括号（会破坏 bib 字段），压平空白。"""
    t = re.sub(r"<[^>]+>", "", str(text or ""))
    t = t.replace("{", "").replace("}", "")
    return " ".join(t.split())


#: 英文停用词：比对标题是否「同题 / 改写」时忽略
_STOP_EN = frozenset(("a an the of in on for and or to by with from via at as is are be its their this that these those "
                      "using into between within without under over after before during").split())


def _content_tokens(text: Any) -> List[str]:
    """标题里的实义词（小写、去停用词）。先做 Unicode 归一：MoS₂ → mos2、Ｎｅ → ne。"""
    return [w for w in re.findall(r"[a-z0-9]+", fold_text(text))
            if w not in _STOP_EN]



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


_ARXIV_DOI_TAG = "{http://arxiv.org/schemas/atom}doi"


def _parse_arxiv(text: str) -> Tuple[str, str, str]:
    """arXiv API 的 Atom 回包 → (status, 标题, 该版本登记的正式发表 DOI)。"""
    try:
        root = ET.fromstring(text)
    except ET.ParseError:
        return "error", "", ""
    node = root.find(_ATOM + "entry/" + _ATOM + "title")
    title = " ".join((node.text or "").split()) if node is not None else ""
    doi = ""
    for el in root.iter(_ARXIV_DOI_TAG):
        doi = (el.text or "").strip() or doi
    return ("ok", title, doi) if title else ("not_found", "", "")


def fetch_arxiv_title(arxiv_id: str) -> Tuple[str, str, str]:
    """arXiv API：编号 → 官方标题，以及该版本登记的正式发表 DOI（没有则空串）。Returns (status, title, doi)。

    DOI 链接用来分辨「预印本改了标题」和「arXiv 号指错了论文」（v8.0.181）：arXiv 记录登记的 DOI 正是条目的 DOI，
    就是同一篇论文，标题不同属正常。"""
    st, text = http_get_text(ARXIV_API.format(id=urllib.parse.quote(arxiv_id.strip())))
    return _parse_arxiv(text) if st == "ok" else (st, "", "")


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


def _status_of(hit: Dict[str, Any], title: str, doi: str = "") -> str:
    st = hit.get("status")
    if st == "error":
        return ST_ERROR
    if st == "not_found":
        return ST_NOT_FOUND
    official = clean_bib_title(hit.get("official_title"))
    linked = _norm_ident(hit.get("linked_doi") or "")
    if linked and doi and linked == _norm_ident(doi):
        return ST_OK            # arXiv 记录登记的正是条目的 DOI：同一篇论文的预印本，标题不同属正常（v8.0.181）
    if not norm_title(title):
        return ST_NO_TITLE            # 有标识符、查得到，但条目没写标题（v7 批量回填的条目普遍如此）
    if titles_match(title, official) or same_title_tokens(title, official):
        return ST_OK                  # 后者认「*et al.* 标题. *Phys. Rev. B* 109」这类粘了东西的写法，也认只差停用词
    return ST_MISMATCH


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
    dirty = 0
    rows: List[Dict[str, Any]] = []
    for key, entry in entries:
        ax_raw, doi_raw = citations._entry_arxiv(entry), citations._entry_doi(entry)
        # v8.0.179：标识符字段里混进了中文批注（v7 批量回填的条目：「10.1038/…（预印本」）→ 取标识符本身去查
        dirty_ax, dirty_doi = is_dirty_ident(ax_raw), is_dirty_ident(doi_raw)
        ax = clean_ident(ax_raw) if dirty_ax else ax_raw
        doi = clean_ident(doi_raw) if dirty_doi else doi_raw
        title = citations._entry_field(entry, "title")
        row: Dict[str, Any] = {"key": key, "title": title, "official_title": "",
                               "id_dirty": dirty_ax or dirty_doi}
        dirty += int(dirty_ax or dirty_doi)
        if not ax and not doi:
            row.update(id="", status=ST_NO_ID)
            rows.append(row)
            continue
        ident = f"arxiv:{ax}" if ax else f"doi:{doi}"
        hit = cache.get(ident)
        if not _fresh(hit, now):
            if time.monotonic() - t0 > budget_s:
                row.update(id=ident, status=ST_SKIPPED)
                rows.append(row)
                continue
            if queried:
                sleep(QUERY_INTERVAL_S)
            res = fa(ax) if ax else fc(doi)
            st, official = res[0], res[1]
            queried += 1
            hit = {"checked_at": now.strftime("%Y-%m-%dT%H:%M:%SZ"), "status": st, "official_title": official}
            if len(res) > 2 and res[2]:
                hit["linked_doi"] = res[2]
            cache[ident] = hit
        row.update(id=ident, status=_status_of(hit, title, doi if ax else ""),
                   official_title=hit.get("official_title", ""))
        rows.append(row)
    summary = {s: sum(1 for r in rows if r["status"] == s)
               for s in (ST_OK, ST_MISMATCH, ST_NO_TITLE, ST_NOT_FOUND, ST_ERROR, ST_NO_ID, ST_SKIPPED)}
    out: Dict[str, Any] = {"success": True, "topic_id": topic_id, "total": len(entries), "summary": summary,
                           "mismatches": [r for r in rows if r["status"] == ST_MISMATCH],
                           "dirty": dirty, "queried": queried, "entries": rows}
    if not dry_run:
        try:
            cfile.parent.mkdir(parents=True, exist_ok=True)
            save_json(cfile, cache)
        except OSError as e:
            out["cache_error"] = str(e)[:200]
        report_path = tdir / REPORT_REL
        doc: Dict[str, Any] = {"at": now_utc(), "topic_id": topic_id, "total": len(entries),
                               "summary": summary, "entries": rows}
        prev_fixes = read_report(tdir).get("fixes")       # 沿用上次的修正记录：改过什么、哪些确认不了
        if prev_fixes:
            doc["fixes"] = prev_fixes
        save_json(report_path, doc)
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


def _has_duplicates(topic_id: str) -> bool:
    """这个包里有没有被正文引用的重复条目（零 LLM、只读、不打网络）。"""
    try:
        from . import dedupe
        return bool(dedupe.planned(topic_id))
    except Exception:  # noqa: BLE001
        return False


def run_after_pass(topic_id: str, budget_s: float = DAILY_TIME_BUDGET_S, fix: bool = True) -> Dict[str, Any]:
    """供每日流程 / --repair 在验收全过后调用：核实文献，并修正能被官方元数据唯一确认的不一致条目。

    任何失败都不影响主流程（外部接口的问题不能拖垮无人值守的 worker）。Returns {checked, mismatches, changed}。
    """
    out: Dict[str, Any] = {"checked": False, "mismatches": 0, "changed": []}
    try:
        res = check_topic(topic_id, budget_s=budget_s)
        out["checked"] = bool(res.get("success"))
        out["mismatches"] = len(res.get("mismatches") or [])
        summary = res.get("summary") or {}
        if fix and (out["mismatches"] or res.get("dirty") or _has_duplicates(topic_id)
                    or any(summary.get(k) for k in (ST_NO_TITLE, ST_NOT_FOUND, ST_NO_ID))):
            fx = fix_topic(topic_id)
            out["changed"] = fx.get("changed") or []
    except Exception:  # noqa: BLE001
        pass
    return out


def _self_check() -> None:
    """自检：标题比对、状态归并、缓存有效期、解析（不打网络）。"""
    assert (fold_text("N{\\'e}el Order Swi"), fold_text("Néel"), fold_text("Gro{\\ss}e")) == ("neel order swi", "neel", "grosse"), fold_text("N{\\'e}el Order Swi")
    assert titles_match("Nonlinear Spin Polarization Enables {N\\'e}", "Nonlinear Spin Polarization Enables Néel Order Switching")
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
    assert clean_ident("10.1038/nphys3369（该文为高次谐波对映体甄别方法的首篇实验工作") == "10.1038/nphys3369"
    assert clean_ident("2603.27477（预印本") == "2603.27477" and clean_ident("（预印本") == ""
    assert is_dirty_ident("10.1038/x（预印本") and not is_dirty_ident("10.1038/x")
    ni = note_idents("arXiv:2408.02569（2024-08-05）；知识库对应页 wiki/papers/2023-2312_14174-evaluating-…md；DOI 10.1038/s41467-022-32780-5；Ne")
    assert ni == [("doi", "10.1038/s41467-022-32780-5"), ("arxiv", "2408.02569"), ("arxiv", "2312.14174")], ni
    assert note_idents("Phys. Rev. B 113, 035113 (2026).") == [], "页码、卷号不是标识符"
    assert note_idents("", "EnergyEmbeddedPINN2025arXiv2405p24194", "x") == [("arxiv", "2405.24194")], "条目键里的号"
    assert note_idents("", "ref15", "knowledge/wiki/papers/2026-PhysRevB_113_035113-optical-control.md") == [("doi", "10.1103/PhysRevB.113.035113")]
    assert note_idents("", "refA", "knowledge/wiki/papers/2023-2310_10293-room-temperature.md") == [("arxiv", "2310.10293")]
    assert same_title_tokens("Nonlinear circular dichroism reveals the local Berry curvature. *Nat",
                             "Nonlinear circular dichroism reveals the local Berry curvature"), "粘在后面的期刊缩写不算标题"
    assert same_title_tokens("Attosecond photoemission from sur", "Attosecond photoemission from surfaces"), "标题被截断"
    assert not same_title_tokens("Geometry of chiral temporal structures I", "Geometry of chiral temporal structures II")
    assert same_title_tokens("*et al.* Observation of a giant band splitting in altermagnetic MnTe. *Phys. Rev. B* **109**, no",
                             "Observation of Giant Band Splitting in Altermagnetic MnTe"), "前面粘了「*et al.*」也算同题"
    assert same_title_tokens("等. High harmonic generation in monolayer MoS₂ controlled by resonant and near-resonant pulses",
                             "High harmonic generation in monolayer MoS2 controlled by resonant and near-resonant pulses on ultrashort time scales")
    assert not same_title_tokens("Probing Ultrafast Coherent Bandgap Modulation in Monolayer WSe2 by Nonlinear Optics",
                                 "Ultrafast Coherent Bandgap Modulation Probed by Parametric Nonlinear Optics"), "改写不算同题"
    s = summary_line({ST_OK: 18, ST_MISMATCH: 1, ST_ERROR: 2})
    assert s == "一致 18/19（不一致 1、部分未核实）", s
    assert summary_line({}) == ""
    print("✓ topic_pipeline.refcheck 自检通过")



# ---------------------------------------------------------------------------
# 修正（v8.0.173）：只做能被官方元数据唯一确认的两类修正，原稿留底
# ---------------------------------------------------------------------------

ARXIV_SEARCH = "https://export.arxiv.org/api/query?search_query={q}&max_results=5"
CROSSREF_SEARCH = "https://api.crossref.org/works?query.bibliographic={q}&rows=5"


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
            "year": (node.findtext(_ATOM + "published") or "")[:4],
            "doi": (node.findtext(_ARXIV_DOI_TAG) or "").strip()}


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


def search_arxiv(title: str) -> Optional[List[Dict[str, Any]]]:
    """arXiv 标题检索（ti:"…"）→ 候选列表（最多 5 条）。查询失败返回 None——与「检索不到」（空列表）区分，
    失败的不能当成「确认补不下」记档（v8.0.181）。"""
    st, text = http_get_text(ARXIV_SEARCH.format(q=urllib.parse.quote(f'ti:"{title}"')))
    if st != "ok":
        return None if st == "error" else []
    try:
        root = ET.fromstring(text)
    except ET.ParseError:
        return None
    return [m for m in (_arxiv_entry(n) for n in root.findall(_ATOM + "entry")) if m]



def search_crossref(title: str) -> Optional[List[Dict[str, Any]]]:
    """Crossref 书目检索 → 候选列表（最多 5 条）。查询失败返回 None（见 search_arxiv）。"""
    st, text = http_get_text(CROSSREF_SEARCH.format(q=urllib.parse.quote(title)))
    if st != "ok":
        return None if st == "error" else []
    try:
        items = ((json.loads(text) or {}).get("message") or {}).get("items") or []
    except ValueError:
        return None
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


# ---------------------------------------------------------------------------
# 标识符字段写坏了 / 条目没有标识符（v8.0.179）
# 2026-11-28 实测 756 条文献：31 条的 doi 字段里混着中文批注（v7 批量回填时把「DOI（预印本…」整段写了进去，
# 如 `10.1038/nphys3369（该文为…`）——其中 17 条没有别的标识符，直接查无此号；另 51 条没有标识符，
# 而号其实写在备注里（「arXiv:2408.02569」「DOI 10.1038/…」或知识库论文页名）。都能零 LLM 补正，前提是官方元数据确认。
# ---------------------------------------------------------------------------

#: 标识符本身：DOI（先认）或 arXiv 号
_DOI_RE = re.compile(r"10\.\d{4,9}/[A-Za-z0-9._;()/:-]+")
_ARXIV_ID_RE = re.compile(r"(?<![\d.])\d{4}\.\d{4,5}(?:v\d+)?(?![\d.])")
#: 备注里明写 arXiv 号的三种写法：「arXiv:2408.02569」、知识库论文页名「2023-2312_14174-…」、裸的号
_ARXIV_NOTE_RES = (re.compile(r"arxiv[:\s]*(\d{4}\.\d{4,5})", re.I),
                   re.compile(r"(?<![\d.])(\d{4})_(\d{4,5})(?![\d.])"),
                   _ARXIV_ID_RE)
#: 条目键里的写法（v8.0.181）：`…arXiv2405p24194` → 2405.24194
_ARXIV_KEY_RE = re.compile(r"arxiv(\d{4})p(\d{4,5})", re.I)
#: 知识库期刊论文页名（多半写在 source 字段里）：`2026-PhysRevB_113_035113-…` → APS 的 DOI
#: `10.1103/PhysRevB.113.035113`。只是候选，官方元数据确认后才写入
_KB_APS_RE = re.compile(r"(?<![A-Za-z])(PhysRev[A-Za-z]+)_(\d+)_(\d{4,6})(?![\d.])")


def is_dirty_ident(val: Any) -> bool:
    """标识符字段里是否混进了不该有的字符（非可见 ASCII：中文批注、全角括号、空白…）。"""
    return bool(re.search(r"[^\x21-\x7e]", str(val or "")))


def _trim_ident(ident: str) -> str:
    """去掉结尾误带的分隔符；括号不配对时一并去掉。"""
    ident = ident.rstrip(";:,.")
    while ident.endswith(")") and ident.count(")") > ident.count("("):
        ident = ident[:-1]
    return ident


def clean_ident(val: Any) -> str:
    """从写坏的标识符字段里取出标识符本身：`10.1038/nphys3369（该文为…` → `10.1038/nphys3369`；取不出返回空串。"""
    m = _DOI_RE.search(str(val or "")) or _ARXIV_ID_RE.search(str(val or ""))
    return _trim_ident(m.group(0)) if m else ""


def note_idents(note: Any, key: Any = "", source: Any = "") -> List[Tuple[str, str]]:
    """条目里写着的标识符 [(kind, id)]（kind ∈ arxiv / doi），按出现顺序去重。认四处（v8.0.181 起含后两处）：
    备注里的「arXiv:2408.02569」「DOI 10.1038/…」；知识库论文页名（「2023-2312_14174-…」是 arXiv 页、
    「2026-PhysRevB_113_035113-…」是 APS 期刊页，多半在 source 字段里）；条目键里的「…arXiv2405p24194」。
    都只是候选——页名也可能带错号（2026-11-28 实测 kasmi2023 的页名号指向另一篇论文），须官方元数据确认。
    """
    text = " ".join(str(x or "") for x in (note, source, key))
    out, seen = [], set()
    cands: List[Tuple[str, str]] = [("doi", _trim_ident(m.group(0))) for m in _DOI_RE.finditer(text)]
    for m in _KB_APS_RE.finditer(text):
        cands.append(("doi", f"10.1103/{m.group(1)}.{m.group(2)}.{m.group(3)}"))
    for pat in _ARXIV_NOTE_RES + (_ARXIV_KEY_RE,):
        for m in pat.finditer(text):
            g = m.groups()
            val = f"{g[0]}.{g[1]}" if len(g) == 2 else re.sub(r"v\d+$", "", g[0] if g else m.group(0))
            cands.append(("arxiv", val))
    for kind, val in cands:
        if val and (kind, val.lower()) not in seen:
            seen.add((kind, val.lower()))
            out.append((kind, val))
    return out



def same_title_tokens(bib_title: Any, official: Any) -> bool:
    """条目标题是否就是官方标题——比 titles_match 严，用于**要往 bib 里写东西**的时候。

    去掉开头的「*et al.*」「等.」和粘在后面的期刊缩写（v7 回填稿的写法：「…. *Nat」「… *Phys. Rev. B* **109**」）
    之后，实义词逐个一致；条目标题被截断（是官方标题的前缀，可以截在词中间）也算。
    「… structures I」与「… structures II」不算同题，换个说法的标题也不算——宁可留给人，不往 bib 里写错。
    """
    t = re.sub(r"^\s*(?:[*,.\s]|et\s+al|等)+", "", str(bib_title or ""))
    b = _content_tokens(re.split(r"\.\s*\*|\s\*", t, 1)[0])
    o = _content_tokens(official)
    if len(o) < 2 or len(b) < 2:
        return False
    if o[:len(b)] == b:
        return True
    # 截在词中间：除最后一个词外逐词一致，最后一个词（至少 3 个字母）是官方对应词的开头
    return (len(b) <= len(o) and o[:len(b) - 1] == b[:-1] and len(b[-1]) >= 3
            and o[len(b) - 1].startswith(b[-1]))


def _titleless_evidence(val: str, note: str, bib_year: str, m: Optional[Dict[str, Any]], official: str) -> str:
    """条目没写标题时的凭据（note 里通常留着编号行原文），三选一；都对不上返回空串。
      ① 原文里写着这个标识符（DOI / arXiv 号直接来自出处行）；② 原文里能找到官方标题；
      ③ 原文里的第一作者与官方元数据的作者吻合、年份相近。
    """
    if not official:
        return ""
    if ident_in_note(val, note):
        return "备注原文里写着这个标识符"
    if norm_title(official)[:30] in norm_title(note):
        return "官方标题与备注里的编号行原文吻合"
    if (m and note_surname(note) and note_surname(note) in (m.get("authors") or [])
            and _year_close(bib_year, m.get("year", ""))):
        return "备注原文的第一作者、年份与官方元数据吻合"
    return ""


def _confirms(val: str, info: Dict[str, str], m: Optional[Dict[str, Any]]) -> Tuple[bool, str]:
    """官方元数据 m（{title, authors, year}）能否确认「就是条目所指的文献」。Returns (确认, 依据)。

    条目有标题：官方标题与条目标题同题（same_title_tokens），或与备注里的编号行原文一致。
    条目没有标题：见 _titleless_evidence。都对不上就不确认——宁可留给人，不往 bib 里写错号。
    """
    if not m or not m.get("title"):
        return False, ""
    official = clean_bib_title(m.get("title"))
    if info["title"]:
        if same_title_tokens(info["title"], official):
            return True, "官方标题与条目标题一致"
        if len(norm_title(official)) >= 20 and norm_title(official)[:40] in norm_title(info["note"]):
            return True, "官方标题与备注里的编号行原文一致"
        return False, ""
    how = _titleless_evidence(val, info["note"], info["year"], m, official)
    return (True, how) if how else (False, "")


def _within_days(stamp: Any, days: int) -> bool:
    """时间戳（UTC ISO）是否在最近 days 天内；解析不了按过期处理（下次照常再查）。"""
    try:
        t = datetime.fromisoformat(str(stamp).replace("Z", "+00:00"))
    except ValueError:
        return False
    return datetime.now(timezone.utc) - t <= timedelta(days=days)


def _meta_key(kind: str, val: str) -> str:
    """元数据字典的键：DOI 不分大小写（`_entry_doi` 取出的已是小写，页名里取出的候选可能带大小写）。"""
    return f"{kind}:{val.lower() if kind == 'doi' else val}"


def _cache_get(cfile: Path, key: str) -> Optional[Dict[str, Any]]:
    """共享缓存里的一则元数据（`meta:<kind>:<号>`，30 天内有效）；没有返回 None。"""
    try:
        cache = load_json(cfile, default={}) if cfile.exists() else {}
    except OSError:
        return None
    hit = cache.get(key) if isinstance(cache, dict) else None
    if isinstance(hit, dict) and _fresh(hit, datetime.now(timezone.utc)) and isinstance(hit.get("meta"), dict):
        return hit["meta"]
    return None


def _link_doi(cfile: Path, ident: str, doi: str) -> bool:
    """把「这个 arXiv 记录登记的正式发表 DOI」补进核实缓存里的那条记录（ident = arxiv:<号>）。"""
    if not ident or not doi:
        return False
    try:
        cache = load_json(cfile, default={}) if cfile.exists() else {}
        hit = cache.get(ident) if isinstance(cache, dict) else None
        if not isinstance(hit, dict):
            return False
        hit["linked_doi"] = clean_ident(doi) or doi
        save_json(cfile, cache)
        return True
    except OSError:
        return False


def _cache_put(cfile: Path, key: str, m: Dict[str, Any]) -> None:
    """把查到的官方元数据写进共享缓存（跨课题共享——同一篇文献常被多个课题引用）。
    查不到 / 查询失败的不缓存，下次照常再查。写失败不影响主流程。"""
    try:
        cache = load_json(cfile, default={}) if cfile.exists() else {}
        cache = cache if isinstance(cache, dict) else {}
        cache[key] = {"checked_at": now_utc(), "status": "ok", "meta": m}
        cfile.parent.mkdir(parents=True, exist_ok=True)
        save_json(cfile, cache)
    except OSError:
        pass


def _entry_source(entry: str) -> str:
    """条目的溯源行：`source = {…}`（bib 字段）或 `source: …`（提示词写法，整行到行尾）。"""
    val = citations._entry_field(entry, "source")
    if val:
        return val
    m = re.search(r"^\s*source\s*:\s*(.+)$", entry, re.M)
    return m.group(1).strip() if m else ""


def _first_surname(field: Any) -> str:
    """作者字段 → 第一作者姓氏。v7 回填稿的写法是「Osumi et al.」，共享的取姓函数会取成 al——
    2026-11-28 实测：凭这个「al」把 4 条正确的 arXiv 号判成了「另一篇论文」。"""
    f = str(field or "").strip()
    m = re.match(r"^(.+?)\s+et\s+al\.?\s*$", f, re.I)
    first = re.split(r"\s+and\s+", m.group(1) if m else f, maxsplit=1, flags=re.I)[0].strip()
    surname = first.split(",")[0] if "," in first else (first.split() or [""])[-1]
    return re.sub(r"[^a-z一-鿿]", "", surname.lower())


def _entry_info(entry: str, key: str = "") -> Dict[str, str]:
    return {"key": key,
            "title": citations._entry_field(entry, "title"),
            "author": _first_surname(citations._entry_field(entry, "author")),
            "year": citations._entry_year(entry),
            "note": citations._entry_field(entry, "note"),
            "source": _entry_source(entry)}



def _exact_hits(hits: List[Dict[str, Any]], info: Dict[str, str]) -> List[Dict[str, Any]]:
    """标题检索结果里与条目同题的候选（作者、年份吻合）。"""
    return [c for c in hits if c.get("id") and title_key(c.get("title")) == title_key(info["title"])
            and (not info["author"] or info["author"] in (c.get("authors") or []))
            and _year_close(info["year"], c.get("year", ""))]


def _plan_dirty(key: str, entry: str, info: Dict[str, str], meta: Dict[str, Optional[Dict[str, Any]]]) -> List[Dict[str, Any]]:
    """标识符字段里混进了批注：取出的标识符经官方元数据确认 → 改回干净的标识符；否则留给人。"""
    plan: List[Dict[str, Any]] = []
    for kind, raw in (("doi", citations._entry_doi(entry)), ("arxiv", citations._entry_arxiv(entry))):
        if not is_dirty_ident(raw):
            continue
        val = clean_ident(raw)
        item: Dict[str, Any] = {"key": key, "id": f"{kind}:{val}", "field": kind, "old": raw,
                                "bib_title": info["title"], "official_title": "", "retry": False}
        if val and meta.get(_meta_key(kind, val)) is not None:
            ok, how = _confirms(val, info, meta[_meta_key(kind, val)])
            if ok:
                item.update(kind="clean_id", new_id=f"{kind}:{val}",
                            official_title=clean_bib_title(meta[_meta_key(kind, val)].get("title", "")),
                            note=f"{kind} 字段里混进了批注：取出的标识符经官方元数据确认（{how}）→ 改回干净的标识符")
                plan.append(item)
                continue
            item.update(kind="unresolved", note="标识符字段里混有批注，取出的标识符查不到，或与条目标题 / 备注原文对不上 → 须人工核对")
        elif not val:
            item.update(kind="unresolved", note="标识符字段里只有批注、取不出标识符 → 须人工核对")
        else:
            item.update(kind="unresolved", retry=True, note="标识符字段里混有批注，取出的标识符这次没查到（超时 / 查询失败）→ 下次再查")
        plan.append(item)
    return plan


def _plan_wrong_arxiv(key: str, entry: str, info: Dict[str, str], ident: str,
                      meta: Dict[str, Optional[Dict[str, Any]]],
                      found: Optional[List[Dict[str, Any]]]) -> Optional[Dict[str, Any]]:
    """核对的 arXiv 号指向另一篇论文，而条目另有 DOI 且与条目标题对得上：论文已由 DOI 认定，arXiv 号是错的。

    分四种情形（2026-11-28 实测 12 条「arXiv 号与标题不符」的条目，四种都有）：
      - arXiv 记录登记的 DOI 正是条目的 DOI → 同一篇论文的预印本，标题不同属正常（same_work，不动）；
      - 知识库页名 / 标题检索到官方标题一致的 arXiv 号 → 改成那个（fix_arxiv）；
      - arXiv 记录登记的是**别的** DOI，或第一作者对不上 → 确是另一篇论文，又没有可改的号 → 删去（drop_arxiv，DOI 保留）；
      - 证据不足（没有登记 DOI、作者又重叠）→ 可能是改了标题的预印本，也可能是同作者同年的另一篇 → 留给人。
    DOI 对不上标题、或要查的还没查到 → 返回 None（不下结论）。
    """
    if not ident.startswith("arxiv:"):
        return None
    raw_doi = citations._entry_doi(entry)
    doi = clean_ident(raw_doi) if raw_doi else ""
    if not doi or not _confirms(doi, info, meta.get(f"doi:{doi}"))[0]:
        return None
    old = ident.split(":", 1)[1]
    fix = {"key": key, "kind": "fix_arxiv", "id": ident, "old": old, "bib_title": info["title"],
           "note": "arXiv 号指向另一篇论文，而 DOI 与条目标题对得上（论文已由 DOI 认定）"
                   "→ 改成官方标题一致的那个 arXiv 号（来自知识库论文页名 / 标题检索）"}
    # 候选一：知识库论文页名里的号（不依赖标题检索是否成功）
    cands = [v for k, v in note_idents(info["note"], info["key"], info["source"])
             if k == "arxiv" and _base_id(v) != _base_id(old)]
    for v in dict.fromkeys(cands):
        mv = meta.get(f"arxiv:{v}")
        if mv is not None and same_title_tokens(info["title"], clean_bib_title(mv.get("title", ""))):
            return {**fix, "new_id": f"arxiv:{v}", "official_title": clean_bib_title(mv.get("title", ""))}
    # 候选二：按标题检索到的同题 arXiv 文献。检索失败（found 为 None）时既不能改也不能删
    if found is None:
        return None
    ma = meta.get(ident) or {}
    if ma.get("doi") and _norm_ident(ma["doi"]) == _norm_ident(doi):
        # arXiv 记录登记的正是条目的 DOI：同一篇论文的预印本，标题不同属正常。不动 bib；
        # 修正流程会把这条 DOI 链接补进核实缓存，核实状态按「一致」计
        return {"key": key, "kind": "same_work", "id": ident, "bib_title": info["title"],
                "official_title": clean_bib_title(ma.get("title", "")),
                "note": "arXiv 记录登记的 DOI 正是条目的 DOI：同一篇论文的预印本，标题不同属正常 → 不动"}
    surname = info["author"]
    reliable = bool(surname) and not re.search(r"[^a-z]", surname) and surname not in ("al", "et", "others", "unknown")
    other = (bool(ma.get("doi")) and _norm_ident(ma["doi"]) != _norm_ident(doi)) or \
            (reliable and bool(ma.get("authors")) and surname not in (ma.get("authors") or []))
    cands = [re.sub(r"v\d+$", "", str(c["id"])) for c in found
             if c.get("id") and not str(c["id"]).startswith("10.") and _base_id(str(c["id"])) != _base_id(old)]
    for v in dict.fromkeys(cands):
        mv = meta.get(f"arxiv:{v}")
        if mv is None:
            return None                      # 还没查到（超预算 / 查询失败）：不下结论
        if same_title_tokens(info["title"], clean_bib_title(mv.get("title", ""))):
            return {**fix, "new_id": f"arxiv:{v}", "official_title": clean_bib_title(mv.get("title", ""))}
    if not other:
        # 证据不足（arXiv 记录没有登记别的 DOI、第一作者又重叠）：可能只是预印本改了标题，也可能是同作者同年的另一篇——留给人
        return {"key": key, "kind": "unresolved", "id": ident, "bib_title": info["title"],
                "official_title": clean_bib_title(ma.get("title", "")), "retry": False,
                "note": "arXiv 号对应的论文与条目标题不同、作者重叠，而 DOI 与条目标题对得上：可能是改了标题的预印本，"
                        "也可能是同作者同年的另一篇 → 须人工核对"}
    return {"key": key, "kind": "drop_arxiv", "id": ident, "old": old, "bib_title": info["title"],
            "official_title": "",
            "note": "arXiv 号指向另一篇论文（arXiv 记录登记的是别的 DOI / 第一作者对不上），而 DOI 与条目标题对得上；"
                    "没有找到对应的 arXiv 版本 → 删去这个 arXiv 号（DOI 保留）"}



def _plan_no_id(key: str, info: Dict[str, str], meta: Dict[str, Optional[Dict[str, Any]]],
                found: Optional[List[Dict[str, Any]]], failed: bool = False) -> List[Dict[str, Any]]:
    """条目没有标识符：条目里写着的号、或按标题检索到的唯一同题文献，经确认后补上。

    什么都没查（调用方没查，found 为 None 且没有候选）时不下结论，返回空列表；
    查询失败的记「下次再查」，不进「确认补不下」的名单（v8.0.181）。
    """
    tried = False
    for kind, val in note_idents(info["note"], info["key"], info["source"]):
        mk = _meta_key(kind, val)
        if mk not in meta:
            continue
        tried = True
        if meta[mk] is None:
            failed = True
            continue
        ok, how = _confirms(val, info, meta[mk])
        if ok:
            return [{"key": key, "kind": "add_id", "id": "", "new_id": f"{kind}:{val}", "bib_title": info["title"],
                     "official_title": clean_bib_title(meta[mk].get("title", "")),
                     "note": f"条目没有标识符；条目里写着这个号（备注 / 知识库页名 / 条目键），{how} → 补上"}]
    if found:
        tried = True
        exact = _exact_hits(found, info)
        # 预印本与正式发表可能同时命中（同题）：有 DOI 的优先
        if len({title_key(c.get("title")) for c in exact}) == 1:
            is_arxiv = lambda c: bool(_ARXIV_ID_RE.fullmatch(str(c["id"])))   # noqa: E731
            pick = next((c for c in exact if not is_arxiv(c)), exact[0])
            val = str(pick["id"]) if not is_arxiv(pick) else re.sub(r"v\d+$", "", str(pick["id"]))
            kind = "arxiv" if is_arxiv(pick) else "doi"
            return [{"key": key, "kind": "add_id", "id": "", "new_id": f"{kind}:{val}", "bib_title": info["title"],
                     "official_title": clean_bib_title(pick.get("title", "")),
                     "note": "条目没有标识符；按标题检索到唯一同题文献（作者、年份吻合）→ 补上"}]
    if tried or found is not None or failed:
        return [{"key": key, "kind": "unresolved", "id": "", "bib_title": info["title"], "retry": failed,
                 "note": ("条目没有标识符；这次有查询失败 → 下次再查" if failed
                          else "条目没有标识符；条目里写的号 / 标题检索结果都对不上条目（或查不到）→ 须人工核对")}]
    return []



def plan_fixes(rows: List[Dict[str, Any]], entries: List[Tuple[str, str]],
               meta: Optional[Dict[str, Optional[Dict[str, Any]]]] = None,
               hits: Optional[Dict[str, List[Dict[str, Any]]]] = None,
               search: Optional[Dict[str, List[Dict[str, Any]]]] = None,
               failed: Optional[Any] = None) -> List[Dict[str, Any]]:
    """对「不一致」的条目逐条给出修正计划（纯函数；检索结果与元数据由调用方注入）。

    判定顺序（v8.0.173）：
      1. id：按 bib 标题检索到**唯一**同题文献（作者、年份吻合）且标识符不同 → 标题正确、标识符错了 → 修正标识符
      2. title：若标识符对应的作者与年份同 bib 吻合、且 bib 标题是官方标题的改写 → 标识符正确、标题被改写 → 改用官方标题
      3. 其余记 unresolved（须人工核对）
    先检索再比对作者，是为了不把「同作者同年的另一篇论文」误当成标题改写。

    v8.0.179 起另有两类，都要官方元数据确认才动：标识符字段里混进了批注（clean_id）；
    条目没有标识符——条目里写着的号或按标题检索到的唯一同题文献（add_id）。
    v8.0.181 再加两条（同样要确认）：
      title：标识符对应的官方标题就在备注的编号行原文里，而条目标题不是它（回填时解析坏了：标题字段里是作者名、
             截断的公式、中文概述）→ 标识符对、标题不对 → 改用官方标题；
      fix_arxiv / drop_arxiv：arXiv 号指向另一篇论文，而条目另有 DOI 且与条目标题对得上 → 论文已由 DOI 认定，
             arXiv 号是错的 → 改成官方标题一致的那个；找不到就删去（DOI 保留）。
    Args:
        search: 按条目键给出「标题检索结果」（没有标识符的条目用）
        failed: 这次查询失败的标识符 / 条目键——相关条目不下结论，记「下次再查」（retry）
    """
    by_key = dict(entries)
    meta, hits, search, failed = meta or {}, hits or {}, search or {}, failed or set()
    plan: List[Dict[str, Any]] = []
    for row in rows:
        key = str(row.get("key"))
        entry = by_key.get(key, "")
        status = row.get("status")
        info = _entry_info(entry, key)
        if row.get("id_dirty"):
            plan.extend(_plan_dirty(key, entry, info, meta))
        if status == ST_NO_ID:
            plan.extend(_plan_no_id(key, info, meta, search.get(key), failed=key in failed))
            continue
        if status not in (ST_MISMATCH, ST_NO_TITLE, ST_NOT_FOUND):
            continue
        ident = str(row.get("id") or "")
        kind, _, val = ident.partition(":")
        retry = ident in failed or key in failed
        bib_title, bib_author, bib_year, note = info["title"], info["author"], info["year"], info["note"]
        if status == ST_NO_TITLE:
            # 条目没写标题：按标识符取官方标题补上。凭据三选一（见 _titleless_evidence）。
            official = clean_bib_title(row.get("official_title"))
            how = _titleless_evidence(val, note, bib_year, meta.get(ident), official) if official else ""
            if official and how:
                plan.append({"key": key, "kind": "add_title", "id": ident, "bib_title": "",
                             "official_title": official, "note": f"条目缺标题：按标识符补官方标题（{how}）"})
            else:
                plan.append({"key": key, "kind": "unresolved", "id": ident, "bib_title": "", "retry": not official,
                             "note": "条目缺标题，且标识符 / 官方标题 / 作者都对不上条目备注里的原文（或查不到）→ 须人工核对"})
            continue
        m = meta.get(ident)
        retry = retry or (m is None and status != ST_NOT_FOUND)      # 元数据这次没取到（限流 / 超时）：下次再查
        exact = [c for c in hits.get(ident, [])
                 if c.get("id") and _base_id(c["id"]) != _base_id(val)
                 and title_key(c.get("title")) == title_key(bib_title)
                 and (not bib_author or bib_author in (c.get("authors") or []))
                 and _year_close(bib_year, c.get("year", ""))]
        official = clean_bib_title(m.get("title", "")) if m else ""
        in_note = len(norm_title(official)) >= 20 and norm_title(official)[:40] in norm_title(note)
        # 条目另有 DOI：DOI 对得上条目标题 → 标题是对的（预印本改过标题也很常见），不能拿 arXiv 记录的标题去改它；
        # DOI 的元数据还没取到 → 也先不改标题
        raw_doi = citations._entry_doi(entry)
        doi_val = clean_ident(raw_doi) if raw_doi else ""
        doi_meta = meta.get(_meta_key("doi", doi_val)) if doi_val else None
        doi_ok = bool(doi_val) and _confirms(doi_val, info, doi_meta)[0]
        if len(exact) == 1:
            plan.append({"key": key, "kind": "id", "id": ident, "new_id": f"{kind}:{exact[0]['id']}",
                         "bib_title": bib_title, "official_title": exact[0].get("title", ""),
                         "note": "按标题检索到唯一同题文献（作者、年份吻合）→ 修正标识符"})
        elif kind == "arxiv" and doi_val and not (doi_ok or doi_meta is not None):
            plan.append({"key": key, "kind": "unresolved", "id": ident, "bib_title": bib_title,
                         "official_title": official, "retry": True,
                         "note": "这次没取到条目 DOI 的官方元数据，无法判断标题对不对 → 下次再查"})
            continue
        elif kind == "arxiv" and doi_ok:
            # 标题字段不是正式发表版的标题（解析坏了 / 写成了中文概述），而 DOI 对应的官方标题就在备注的编号行原文里 → 改用官方标题
            doi_official = clean_bib_title((doi_meta or {}).get("title", ""))
            if (not same_title_tokens(bib_title, doi_official) and len(norm_title(doi_official)) >= 20
                    and norm_title(doi_official)[:40] in norm_title(note)):
                plan.append({"key": key, "kind": "title", "id": ident, "bib_title": bib_title, "official_title": doi_official,
                             "note": "条目标题不是正式发表版的标题（回填时解析坏了或写了中文概述），"
                                     "而 DOI 对应的官方标题就在备注的编号行原文里 → 改用官方标题"})
            fix = _plan_wrong_arxiv(key, entry, info, ident, meta, hits.get(ident))
            plan.append(fix or {"key": key, "kind": "unresolved", "id": ident, "bib_title": bib_title,
                                "official_title": official, "retry": ident in failed,
                                "note": "DOI 与条目标题对得上，但这次的查询不全，判断不了 arXiv 号 → 下次再查"})
            continue
        elif in_note and not same_title_tokens(bib_title, official):
            plan.append({"key": key, "kind": "title", "id": ident, "bib_title": bib_title, "official_title": official,
                         "note": "标识符对应的官方标题与备注里的编号行原文一致，而条目标题不是它"
                                 "（回填时解析坏了或换了说法）→ 改用官方标题"})
        elif (m and bib_author and bib_author in (m.get("authors") or [])
              and _year_close(bib_year, m.get("year", "")) and is_paraphrase(bib_title, m.get("title", ""))):
            plan.append({"key": key, "kind": "title", "id": ident, "bib_title": bib_title,
                         "official_title": official,
                         "note": "标识符对应的作者与年份吻合、标题检索无同题文献、且 bib 标题是官方标题的改写："
                                 "标识符正确，标题被改写 → 改用官方标题"})
        else:
            fix = _plan_wrong_arxiv(key, entry, info, ident, meta, hits.get(ident))
            if fix:
                plan.append(fix)
                continue
            plan.append({"key": key, "kind": "unresolved", "id": ident, "bib_title": bib_title,
                         "official_title": official, "retry": retry,
                         "note": ("这次有查询失败 → 下次再查" if retry
                                  else "无法自动确认（同题检索无唯一结果，或作者 / 年份不吻合，或标识符指向的是"
                                       "同作者同年的另一篇论文）→ 须人工核对")})
    return plan



def _replace_field(entry: str, field: str, value: str) -> Tuple[str, bool]:
    """替换 bib 条目里某字段的值（`field = {…}`，值里允许一层嵌套花括号）。Returns (新条目, 是否改动)。"""
    # 值里允许一层嵌套花括号（`Omega_{R,0}`）：回填稿里解析坏的标题常带这种残片
    pat = re.compile(r"(\b" + re.escape(field) + r"\s*=\s*\{)((?:[^{}]|\{[^{}]*\})*)(\})", re.I)
    new, n = pat.subn(lambda m: m.group(1) + value + m.group(3), entry, count=1)
    return new, n > 0


def _set_arxiv(entry: str, new: str) -> Tuple[str, bool]:
    """把条目里的 arXiv 号换成 new：eprint / arxiv 字段，以及 url 字段里的 arxiv.org/abs/<号>（两处都有就都换）。
    Returns (新条目, 是否改动)。"""
    text, changed = entry, False
    for field in ("eprint", "arxiv"):
        if re.search(r"\b" + field + r"\s*=", text, re.I):
            text, ok = _replace_field(text, field, new)
            changed = changed or ok
    text, n = re.subn(r"(arxiv\.org/abs/)\d{4}\.\d{4,5}(?:v\d+)?", lambda m: m.group(1) + new, text, flags=re.I)
    return text, changed or n > 0


def _drop_field(entry: str, field: str) -> Tuple[str, bool]:
    """删去条目里的字段 `field = {…}`（独占一行，或与别的字段同一行）；它是最后一个字段时顺手去掉前一个结尾逗号。
    Returns (新条目, 是否改动)。"""
    new, n = re.subn(r"\n?[ \t]*" + re.escape(field) + r"\s*=\s*\{[^}]*\}[ \t]*,?", "", entry, count=1, flags=re.I)
    if not n:
        return entry, False
    return re.sub(r",(\s*)\}\s*$", r"\1}", new), True


def _write_atomic(path: Path, text: str) -> None:
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(text, encoding="utf-8")
    os.replace(tmp, path)


def apply_fixes(tdir: Path, plan: List[Dict[str, Any]], stamp: Optional[str] = None) -> Dict[str, Any]:
    """按计划改写 references.bib；改之前把原稿留底到 _attempts/<时间戳>/04_references/。

    Returns {changed: [...], skipped: [...]}（dry 性质由调用方决定：这里真的写）。
    """
    todo = [f for f in plan if f.get("kind") in ("title", "add_title", "id", "clean_id", "add_id",
                                                 "fix_arxiv", "drop_arxiv")]
    out: Dict[str, Any] = {"changed": [], "skipped": []}
    bib = tdir / "04_references" / "references.bib"
    if not todo or not bib.exists():
        return out
    text = bib.read_text(encoding="utf-8")
    current = dict(citations._bib_entries(text))     # 同一条目可能连改两处（补标题 + 清标识符）：后一处要接在前一处之后
    head = re.compile(r"^(@\w+\s*\{\s*[^,\n]+,\s*\n)", re.M)
    for fix in todo:
        entry = current.get(fix["key"])
        if entry is None:
            out["skipped"].append({**fix, "why": "条目已不存在"})
            continue
        ok = False
        if fix["kind"] == "add_title":
            # 条目没有 title 字段：在首行（@type{key,）之后插一行
            if not head.search(entry) or re.search(r"\btitle\s*=", entry, re.I):
                out["skipped"].append({**fix, "why": "条目已有标题或格式无法识别"})
                continue
            new_entry, ok = head.sub(lambda m: m.group(1) + "  title = {" + fix["official_title"] + "},\n", entry, count=1), True
        elif fix["kind"] == "title":
            new_entry, ok = _replace_field(entry, "title", fix["official_title"])
        elif fix["kind"] in ("clean_id", "add_id"):
            kind, _, val = fix["new_id"].partition(":")
            if fix["kind"] == "clean_id":
                new_entry, ok = (_replace_field(entry, "doi", val) if kind == "doi"
                                 else _replace_field(entry, "eprint", val))
                if kind == "arxiv" and not ok:
                    new_entry, ok = _replace_field(entry, "arxiv", val)
            elif not head.search(entry):
                out["skipped"].append({**fix, "why": "条目格式无法识别（首行不以逗号换行结尾）"})
                continue
            elif re.search(r"\b" + ("doi" if kind == "doi" else "eprint|arxiv") + r"\s*=", entry, re.I):
                out["skipped"].append({**fix, "why": "条目已有同类标识符字段"})
                continue
            else:
                line = f"  {'doi' if kind == 'doi' else 'eprint'} = {{{val}}},\n"
                if kind == "arxiv":
                    line += "  archivePrefix = {arXiv},\n"
                new_entry, ok = head.sub(lambda m: m.group(1) + line, entry, count=1), True
        elif fix["kind"] == "fix_arxiv":
            new_entry, ok = _set_arxiv(entry, fix["new_id"].split(":", 1)[1])
        elif fix["kind"] == "drop_arxiv":
            new_entry = entry
            for field in ("eprint", "arxiv", "archivePrefix"):
                new_entry, done = _drop_field(new_entry, field)
                ok = ok or done
            new_entry, n = re.subn(r"\n?[ \t]*url\s*=\s*\{\s*https?://arxiv\.org/abs/" + re.escape(fix.get("old") or "")
                                   + r"(?:v\d+)?\s*\}[ \t]*,?", "", new_entry, count=1, flags=re.I)
            if n:
                new_entry = re.sub(r",(\s*)\}\s*$", r"\1}", new_entry)
            ok = ok or n > 0
        else:
            kind, _, val = fix["new_id"].partition(":")
            if kind == "arxiv":
                new_entry, ok = _set_arxiv(entry, val)
            else:
                new_entry, ok = _replace_field(entry, "doi", val)
        if not ok or new_entry == entry:
            out["skipped"].append({**fix, "why": "条目里没有可替换的字段"})
            continue
        text = text.replace(entry, new_entry, 1)
        current[fix["key"]] = new_entry
        out["changed"].append(fix)
    if out["changed"]:
        stamp = stamp or now_utc().replace("-", "").replace(":", "")
        backup = tdir / "_attempts" / stamp / "04_references" / "references.bib"
        n = 2
        while backup.exists():                   # 同一秒内改两次：另存一份，不覆盖上一份留底
            backup = backup.with_name(f"references-{n}.bib")
            n += 1
        backup.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(bib, backup)             # 原稿留底（复制不删除）
        _write_atomic(bib, text)
    return out


def fix_topic(topic_id: str, dry_run: bool = False,
              meta: Optional[Dict[str, Optional[Dict[str, Any]]]] = None,
              hits: Optional[Dict[str, List[Dict[str, Any]]]] = None,
              searchers: Optional[Dict[str, Searcher]] = None,
              metas: Optional[Dict[str, MetaFetcher]] = None,
              sleep: Optional[Callable[[float], None]] = None,
              search: Optional[Dict[str, List[Dict[str, Any]]]] = None,
              budget_s: float = FIX_TIME_BUDGET_S,
              rows: Optional[List[Dict[str, Any]]] = None,
              cache_file: Optional[Path] = None) -> Dict[str, Any]:
    """对一个启动包执行「修正」：只改能被官方元数据唯一确认的条目；改后重新核实并更新报告。

    不一致的条目才需要查询：每条先按标题检索一次；检索不到同题文献时再取一次标识符的元数据。
    v8.0.179 起还处理两类：标识符字段里混进了批注（取出干净的标识符后取一次官方元数据确认）；
    条目没有标识符（条目里写着的号逐个确认；没有号才按标题检索——先 arXiv，无同题再 Crossref）。
    v8.0.181：arXiv 号与标题不符的条目，另取其 DOI 的元数据（DOI 对得上标题 → 论文已由 DOI 认定，arXiv 号是错的）。
    meta / hits / search 可注入（测试不打网络）；注入了的不查网络。
    Args:
        search: 按条目键给出「标题检索结果」
        budget_s: 查询时限（秒）；到点后没查的条目不下结论（记「须人工核对」，下次续查）
        rows: 条目清单（核实结果）；不给则读课题的核实报告。dry-run 时报告没有写盘，调用方须传入本次的结果
        cache_file: 官方元数据的共享缓存（默认 memory/refcheck-cache.json）
    """
    rec_dir = state.topic_dir(topic_id)
    if rec_dir is None:
        return {"success": False, "error": f"课题不存在或目录缺失: {topic_id}"}
    tdir = Path(rec_dir)
    report = read_report(tdir)
    if not report and rows is None:
        return {"success": False, "error": f"还没有核实报告，先跑 --refcheck: {topic_id}"}
    rows = rows if rows is not None else (report.get("entries") or [])
    # v8.0.184：被正文引用的重复条目（同号且同题）合并成一个键。放在核实 / 修正里，是因为文献库要先把标识符
    # 补全、写坏的号清洗掉，才认得出「同号」
    from . import dedupe
    dd = dedupe.dedupe_topic(tdir, dry_run=dry_run, topic_id=topic_id)     # 合并后会在里面重组装报告
    deduped = [(m["keep"], m["drop"]) for m in dd["merged"]]
    bad = [r for r in rows if r.get("status") in (ST_MISMATCH, ST_NO_TITLE, ST_NOT_FOUND, ST_NO_ID) or r.get("id_dirty")]
    if not bad:
        if dd["merged"]:
            check_topic(topic_id)                   # 报告里的条目清单按合并后的文献库重写
        return {"success": True, "topic_id": topic_id, "plan": [], "changed": [], "skipped": [], "unresolved": [],
                "deduped": deduped, "dedupe_plan": dd["plan"], "rolled_back": dd.get("rolled_back", "")}
    bib = tdir / "04_references" / "references.bib"
    entries = citations._bib_entries(bib.read_text(encoding="utf-8"))
    by_key = dict(entries)
    rows = [r for r in rows if str(r.get("key")) in by_key]     # 刚被合并掉的条目不再处理
    meta, hits, search = dict(meta or {}), dict(hits or {}), dict(search or {})
    searchers = searchers or {"arxiv": search_arxiv, "doi": search_crossref}
    metas = metas or {"arxiv": fetch_meta_arxiv, "doi": fetch_meta_crossref}
    sleep = sleep or time.sleep
    queried = 0
    t0 = time.monotonic()
    failed: set = set()          # 这次查询失败的标识符 / 条目键：相关条目不下结论，下次再查

    def has_time() -> bool:
        return time.monotonic() - t0 <= budget_s

    def pace() -> None:
        nonlocal queried
        if queried:
            sleep(QUERY_INTERVAL_S)
        queried += 1

    def run_search(kind: str, title: str, tag: str) -> Optional[List[Dict[str, Any]]]:
        """按标题检索一次；查询失败（返回 None）记到 tag 上，相关条目这次不下结论。"""
        pace()
        res = (searchers.get(kind) or (lambda _t: []))(title)
        if res is None:
            failed.add(tag)
        return res

    cfile = Path(cache_file) if cache_file is not None else cache_path()

    def get_meta(kind: str, val: str) -> None:
        ident = _meta_key(kind, val)
        if ident in meta or not has_time():
            return
        hit = _cache_get(cfile, f"meta:{ident}")
        if hit is not None:
            meta[ident] = hit
            return
        pace()
        m = (metas.get(kind) or (lambda _v: None))(val)
        if m is not None:
            _cache_put(cfile, f"meta:{ident}", m)
        meta[ident] = m

    # 上次修正时确认补不下的条目（标题没变）在有效期内地不再查——免得每次都对同一批书 / 知识库页白发请求
    last = report.get("fixes") or {}
    fresh = _within_days(last.get("at"), UNRESOLVED_RETRY_DAYS)
    given_up = {str(f.get("key")): str(f.get("bib_title") or "") for f in (last.get("unresolved") or [])
                if not f.get("retry") and f.get("rules", 1) == FIX_RULES_VERSION} if fresh else {}
    # dry-run 也要检索才能给出计划（只读查询，不写任何东西）
    for row in bad:
        key = str(row.get("key"))
        ident = str(row.get("id") or "")
        kind, _, val = ident.partition(":")
        entry = by_key.get(key, "")
        status = row.get("status")
        info = _entry_info(entry, key)
        if given_up.get(key, None) == info["title"]:
            continue
        if row.get("id_dirty"):
            # v8.0.179：标识符字段里混进了批注 → 取出干净的标识符，取官方元数据确认
            for k, raw in (("doi", citations._entry_doi(entry)), ("arxiv", citations._entry_arxiv(entry))):
                if is_dirty_ident(raw) and clean_ident(raw):
                    get_meta(k, clean_ident(raw))
        if status == ST_NO_ID:
            cands = note_idents(info["note"], key, info["source"])
            for k, v in cands:
                get_meta(k, v)
            if not cands and info["title"] and key not in search and has_time():
                found = run_search("arxiv", info["title"], key)
                if not found and has_time():
                    found = run_search("doi", info["title"], key) or found
                if found is None:
                    failed.add(key)
                else:
                    search[key] = found
            continue
        if status not in (ST_MISMATCH, ST_NO_TITLE, ST_NOT_FOUND) or ident in hits:
            continue
        if status == ST_NO_TITLE:
            # 官方标题已在核实报告里；备注原文里有标识符或有标题就不必再查，否则取一次元数据核作者
            if ident in meta:
                continue
            if _titleless_evidence(val, info["note"], info["year"], None, clean_bib_title(row.get("official_title"))):
                continue
            if has_time():
                get_meta(kind, val)
            continue
        if info["title"] and has_time():
            found = run_search(kind, info["title"], ident)
            if found is not None:
                hits[ident] = found            # 失败的不记空结果：相关条目这次不下结论
        base = _base_id(val)
        same = [c for c in hits.get(ident, [])
                if c.get("id") and _base_id(c["id"]) != base and norm_title(c.get("title")) == norm_title(info["title"])]
        if not same and ident not in meta:
            get_meta(kind, val)
        if kind == "arxiv" and status == ST_MISMATCH:
            # v8.0.181：DOI 与条目标题对得上 → 论文已由 DOI 认定，arXiv 号是错的；
            # 再查知识库页名里的号、标题检索到的同题 arXiv 号（只查标题对得上的那些）
            raw_doi = citations._entry_doi(entry)
            if raw_doi:
                get_meta("doi", clean_ident(raw_doi) or raw_doi)
            for k, v in note_idents(info["note"], key, info["source"]):
                if k == "arxiv" and _base_id(v) != base:
                    get_meta("arxiv", v)
            for c in hits.get(ident) or []:
                cid = str(c.get("id") or "")
                if (not cid.startswith("10.") and _base_id(cid) != base
                        and title_key(c.get("title")) == title_key(info["title"])):
                    get_meta("arxiv", re.sub(r"v\d+$", "", cid))


    plan = plan_fixes(rows, entries, meta=meta, hits=hits, search=search, failed=failed)
    for item in plan:                      # 记下判定规则的版本：规则升级后，「确认不了」的条目要按新规则重判
        if item.get("kind") == "unresolved":
            item["rules"] = FIX_RULES_VERSION
    unresolved = [f for f in plan if f["kind"] == "unresolved"]
    out: Dict[str, Any] = {"success": True, "topic_id": topic_id, "dry_run": dry_run, "plan": plan,
                           "changed": [], "skipped": [], "unresolved": unresolved, "queried": queried,
                           "deduped": deduped, "dedupe_plan": dd["plan"], "rolled_back": dd.get("rolled_back", "")}
    if dry_run:
        return out
    for item in plan:                           # 同一篇论文的预印本：把 DOI 链接补进核实缓存，之后核实按「一致」计
        if item.get("kind") == "same_work":
            _link_doi(cfile, item["id"], citations._entry_doi(by_key.get(item["key"], "")))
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

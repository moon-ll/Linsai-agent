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
import re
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
ST_SKIPPED = "未核实"

Fetcher = Callable[[str], Tuple[str, str]]      # (status: ok/not_found/error, official_title)


def cache_path() -> Path:
    """标识符缓存（跨课题共享；在 memory/ 下，不入库）。"""
    return Path(PROJECT_ROOT) / "memory" / "refcheck-cache.json"


def norm_title(text: Any) -> str:
    return re.sub(r"[^\w一-鿿]+", "", str(text or "").lower())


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
    return ST_OK if titles_match(title, hit.get("official_title")) else ST_MISMATCH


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
               for s in (ST_OK, ST_MISMATCH, ST_NOT_FOUND, ST_ERROR, ST_NO_ID, ST_SKIPPED)}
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


def run_after_pass(topic_id: str, budget_s: float = DAILY_TIME_BUDGET_S) -> None:
    """供每日流程 / --repair 在验收全过后调用：顺带核实文献；任何失败都不影响主流程。"""
    try:
        check_topic(topic_id, budget_s=budget_s)
    except Exception:  # noqa: BLE001 —— 外部接口的问题不能拖垮无人值守的 worker
        pass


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
    s = summary_line({ST_OK: 18, ST_MISMATCH: 1, ST_ERROR: 2})
    assert s == "一致 18/19（不一致 1、部分未核实）", s
    assert summary_line({}) == ""
    print("✓ topic_pipeline.refcheck 自检通过")


if __name__ == "__main__":
    _self_check()

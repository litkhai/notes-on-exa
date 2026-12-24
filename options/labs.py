"""Measure request options one at a time.

    python3 options/labs.py search baseline     # run first: the noise floor and the reference
    python3 options/labs.py search type numresults filters schema contents summary limits deprecated findsimilar

Each group writes options/results/search-<group>.json. Every call is a variant of the
baseline request (BASE) with one option changed, for each fixed query, and is compared with
the baseline's first run of the same query: shared URLs in the top 10, rank shift of shared
URLs, sizes of text, highlights and summaries, client latency, searchTime and costDollars.
Page text is never stored. Calls stop when this issue's spend reaches CAP (#30).

옵션을 하나씩 바꿔 기준 요청과 비교한다. baseline 을 먼저 돌린다. 본문은 저장하지 않는다.
이 이슈(#30)의 지출이 CAP 에 닿으면 멈춘다.
"""
from __future__ import annotations

import copy
import csv
import json
import sys
import time
import urllib.request
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from exa_lab import API, LEDGER, Lab, now  # noqa: E402

import os  # noqa: E402

RESULTS = ROOT / "options" / "results"
CAP = 2.00  # dollars for the Search options issue (#30), approved 2026-12-19
QUERIES = {
    "news": "news coverage of the EU AI Act",
    "tech": "PostgreSQL 18 asynchronous I/O",
    "company": "companies that sell a web search API built for AI agents",
}
BASE = {"type": "auto", "numResults": 10, "contents": {"highlights": True}}
DEL = object()  # remove a key from BASE / BASE 에서 키를 뺀다


def issue_spent(prefix: str = "search") -> float:
    if not LEDGER.exists():
        return 0.0
    with LEDGER.open() as f:
        return sum(float(r["cost"] or 0) for r in csv.DictReader(f)
                   if r["track"] == "options" and r["lab"].startswith(prefix))


def merge(base: dict, patch: dict) -> dict:
    out = copy.deepcopy(base)
    for k, v in patch.items():
        if v is DEL:
            out.pop(k, None)
        elif isinstance(v, dict) and isinstance(out.get(k), dict) and not v.get("_replace"):
            out[k] = merge(out[k], v)
        else:
            out[k] = {x: y for x, y in v.items() if x != "_replace"} if isinstance(v, dict) else v
    return out


def summarize(resp) -> dict:
    """Sizes and URLs of a response, never its text. 응답의 크기와 URL 만, 본문은 저장하지 않는다."""
    if not isinstance(resp, dict):
        return {}
    rs = resp.get("results") or []
    def total(f):
        return sum(f(r) for r in rs)
    out = {
        "n": len(rs),
        "urls": [r.get("url") for r in rs],
        "published": sum(1 for r in rs if r.get("publishedDate")),
        "dates": [(r.get("publishedDate") or "")[:10] for r in rs],
        "text_chars": total(lambda r: len(r.get("text") or "")),
        "with_text": sum(1 for r in rs if r.get("text")),
        "highlights": total(lambda r: len(r.get("highlights") or [])),
        "highlight_chars": total(lambda r: sum(len(h) for h in (r.get("highlights") or []))),
        "summary_chars": total(lambda r: len(r.get("summary") if isinstance(r.get("summary"), str) else json.dumps(r.get("summary")) if r.get("summary") else "")),
        "with_summary": sum(1 for r in rs if r.get("summary")),
        "html_tags": sum(1 for r in rs if "<" in (r.get("text") or "") and ">" in (r.get("text") or "")),
        "result_keys": sorted({k for r in rs for k in r}),
        "response_keys": sorted(k for k in resp if k != "results"),
    }
    extras = [r.get("extras") or {} for r in rs]
    for k in ("links", "imageLinks", "richImageLinks", "richLinks", "codeBlocks"):
        n = sum(len(e.get(k) or []) for e in extras)
        if n:
            out[f"extras_{k}"] = n
    subs = sum(len(r.get("subpages") or []) for r in rs)
    if subs:
        out["subpages"] = subs
    o = resp.get("output")
    if isinstance(o, dict):
        c = o.get("content")
        out["output_chars"] = len(c if isinstance(c, str) else json.dumps(c or ""))
        out["output_grounding"] = len(o.get("grounding") or [])
    if resp.get("decisions"):
        out["decisions"] = resp["decisions"]
    if resp.get("context"):
        out["context_chars"] = len(resp["context"]) if isinstance(resp["context"], str) else len(json.dumps(resp["context"]))
    for k in ("resolvedSearchType", "searchType", "autopromptString", "requestTags"):
        if k in resp:
            out[k] = resp[k]
    return out


def compare(base: dict | None, cur: dict) -> dict:
    if not base or not cur.get("urls"):
        return {}
    a, b = base["urls"][:10], cur["urls"][:10]
    shared = [u for u in b if u in a]
    shift = [abs(a.index(u) - b.index(u)) for u in shared]
    return {"shared_top10": len(shared), "of": min(len(a), len(b)),
            "mean_rank_shift": round(sum(shift) / len(shift), 2) if shift else None}


class Group:
    def __init__(self, name: str):
        self.lab = Lab("options", f"search-{name}")
        self.rows: list[dict] = []
        self.measured: set[tuple[str, str]] = set()
        self.base = load_baseline()

    def run(self, option: str, value, patch: dict, q: str, *, endpoint: str = "/search",
            body: dict | None = None, expect_error: bool = False, note: str = "",
            headers: dict | None = None) -> dict:
        if issue_spent() >= CAP:
            self.save()
            sys.exit(f"cap reached: ${issue_spent():.4f} >= ${CAP:.2f} for #30")
        if body is None:
            body = merge({"query": QUERIES[q], **BASE}, patch)
        label = f"{option}={json.dumps(value, ensure_ascii=False)[:40]} [{q}]"
        s, r, ms = self.lab.call("POST", endpoint, body, label=label, expect_error=expect_error, headers=headers)
        cur = summarize(r) if s < 400 else {}
        row = {"option": option, "value": value, "query": q, "endpoint": endpoint, "status": s,
               "client_ms": round(ms), "searchTime": (r or {}).get("searchTime") if isinstance(r, dict) else None,
               "cost": self.lab.calls[-1]["cost"], "costDollars": (r or {}).get("costDollars") if isinstance(r, dict) else None,
               **cur, **compare((self.base or {}).get(q), cur)}
        if s >= 400 and isinstance(r, dict):
            row["error"] = {k: (str(r.get(k))[:300]) for k in ("error", "tag", "message", "code") if k in r}
        if note:
            row["note"] = note
        self.rows.append(row)
        self.measured.add((endpoint, option))
        time.sleep(0.25)
        return row

    def save(self):
        self.lab.notes.update(queries=QUERIES, base=BASE, rows=self.rows,
                              measured=[{"endpoint": e, "option": o} for e, o in sorted(self.measured)])
        self.lab.out = RESULTS / f"{self.lab.name}.json"
        self.lab.save()


def load_baseline() -> dict | None:
    f = RESULTS / "search-baseline.json"
    if not f.exists():
        return None
    rows = json.loads(f.read_text())["notes"]["rows"]
    return {r["query"]: r for r in rows if r.get("value") == "run 1"}


def domain(u: str) -> str:
    h = urlparse(u).netloc.lower()
    return h[4:] if h.startswith("www.") else h


# --------------------------------------------------------------------------- groups

def g_baseline():
    g = Group("baseline")
    for q in QUERIES:
        for i in (1, 2):
            g.run("baseline", f"run {i}", {}, q)
    # noise: run 2 against run 1. 잡음: 두 번째 실행을 첫 번째와 비교.
    first = {r["query"]: r for r in g.rows if r["value"] == "run 1"}
    for r in g.rows:
        if r["value"] == "run 2":
            r.update(compare(first[r["query"]], r))
    g.measured = {("/search", "query"), ("/search", "type"), ("/search", "numResults"),
                  ("/search", "contents"), ("/search", "contents.highlights")}
    g.save()


def g_type():
    g = Group("type")
    for t in ("lite", "deep-lite", "deep", "instant", "fast", "deep-reasoning"):
        for q in QUERIES:
            g.run("type", t, {"type": t}, q)
    g.save()


def g_numresults():
    g = Group("numresults")
    for n in (1, 25):
        for q in QUERIES:
            g.run("numResults", n, {"numResults": n}, q)
    g.run("numResults", 100, {"numResults": 100}, "news")
    g.save()


def g_filters():
    g = Group("filters")
    base = g.base or {}
    for q in QUERIES:
        top = domain(base[q]["urls"][0])
        g.run("includeDomains", [top], {"includeDomains": [top]}, q, note=f"baseline top domain {top}")
        g.run("excludeDomains", [top], {"excludeDomains": [top]}, q, note=f"baseline top domain {top}")
        g.run("startPublishedDate", "2026-06-01", {"startPublishedDate": "2026-06-01T00:00:00.000Z"}, q)
        g.run("endPublishedDate", "2025-12-31", {"endPublishedDate": "2025-12-31T23:59:59.000Z"}, q)
        g.run("userLocation", "KR", {"userLocation": "KR"}, q)
        g.run("moderation", True, {"moderation": True}, q)
        g.run("objective", "primary sources", {"objective": "Rank primary sources first (official docs, regulators, "
                                               "vendor sites); exclude listicles and aggregators."}, q)
    alt = {"news": ["EU artificial intelligence regulation enforcement timeline"],
           "tech": ["Postgres 18 io_method io_uring"],
           "company": ["search API for LLM agents providers"]}
    for q in QUERIES:
        g.run("additionalQueries", alt[q], {"type": "deep-lite", "additionalQueries": alt[q]}, q,
              note="deep-lite: the spec says additionalQueries works only with a deep type")
    for cat, q in (("news", "news"), ("company", "company"), ("publication", "tech"),
                   ("personal site", "tech"), ("financial report", "company"), ("people", "tech")):
        g.run("category", cat, {"category": cat}, q)
    g.run("compliance", "hipaa", {"compliance": "hipaa"}, "tech", expect_error=True,
          note="enterprise-only per the spec")
    g.run("userIdentifier", "options-lab-user-1", {"userIdentifier": "options-lab-user-1"}, "tech")
    g.save()


def stream_call(g: Group, q: str) -> None:
    """stream returns server-sent events: read them raw, find costDollars, charge it.
    stream 은 SSE 를 돌려준다. 원문을 읽어 costDollars 를 찾아 장부에 올린다."""
    body = merge({"query": QUERIES[q], **BASE}, {"stream": True, "outputSchema": {"type": "text"}})
    req = urllib.request.Request(API + "/search", data=json.dumps(body).encode(), method="POST",
                                 headers={"Content-Type": "application/json", "User-Agent": "notes-on-exa-labs",
                                          "x-api-key": os.environ["EXA_API_KEY"]})
    t0 = time.perf_counter()
    first = None
    events, cost, ctype, status = 0, 0.0, "", 0
    try:
        with urllib.request.urlopen(req, timeout=300) as r:
            status, ctype = r.status, r.headers.get("Content-Type", "")
            for line in r:
                if first is None:
                    first = (time.perf_counter() - t0) * 1000
                line = line.decode("utf-8", "replace").strip()
                if not line.startswith("data:"):
                    continue
                events += 1
                try:
                    d = json.loads(line[5:].strip())
                except json.JSONDecodeError:
                    continue
                c = d.get("costDollars") if isinstance(d, dict) else None
                if isinstance(c, dict) and isinstance(c.get("total"), (int, float)):
                    cost = float(c["total"])
    except urllib.error.HTTPError as e:
        status = e.code
    ms = (time.perf_counter() - t0) * 1000
    g.lab.charge(cost, f"stream=true [{q}] (cost read from the event stream)")
    g.rows.append({"option": "stream", "value": True, "query": q, "endpoint": "/search", "status": status,
                   "content_type": ctype, "events": events, "first_event_ms": round(first) if first else None,
                   "client_ms": round(ms), "cost": cost})
    g.measured.add(("/search", "stream"))
    print(f"  stream=true [{q}] {status} {ctype} events={events} first={first and round(first)} ms "
          f"total={ms:.0f} ms ${cost:.4f}", file=sys.stderr)


def g_schema():
    g = Group("schema")
    obj = {"type": "object", "properties": {"one_line": {"type": "string"}, "sources": {"type": "integer"}},
           "required": ["one_line"]}
    for q in QUERIES:
        g.run("outputSchema", "text", {"outputSchema": {"type": "text", "description": "Two sentences."}}, q)
    g.run("outputSchema", "object", {"outputSchema": obj}, "tech")
    g.run("systemPrompt", "official sources", {"outputSchema": {"type": "text"},
                                                "systemPrompt": "Cite only official documentation or regulators."},
          "tech", note="with outputSchema text, which it guides")
    for q in QUERIES:
        g.run("decisions", "one noul question",
              {"decisions": {"questions": {"official": {"type": "noul",
                                                         "instructions": "Do the results include an official source?"}}}},
              q)
    stream_call(g, "tech")
    g.save()


def g_contents():
    g = Group("contents")
    hq = {"news": "fines and enforcement dates", "tech": "io_uring and io_method setting"}
    for q in ("news", "tech"):
        T = lambda opts: {"contents": {"_replace": True, "text": opts}}  # noqa: E731
        H = lambda opts: {"contents": {"_replace": True, "highlights": opts}}  # noqa: E731
        g.run("contents.text", True, T(True), q)
        for n in (500, 5000):
            g.run("contents.text.maxCharacters", n, T({"maxCharacters": n}), q)
        g.run("contents.text.includeHtmlTags", True, T({"includeHtmlTags": True, "maxCharacters": 5000}), q)
        for s in ("full", "citation"):
            g.run("contents.text.linkStyle", s, T({"linkStyle": s, "maxCharacters": 5000}), q)
        for v in ("compact", "standard", "full"):
            g.run("contents.text.verbosity", v, T({"verbosity": v}), q)
        g.run("contents.text.includeSections", ["body"], T({"includeSections": ["body"]}), q)
        g.run("contents.text.excludeSections", ["navigation", "footer"],
              T({"excludeSections": ["navigation", "footer"]}), q)
        g.run("contents.highlights.query", hq[q], H({"query": hq[q]}), q)
        for v in ("low", "medium", "high"):
            g.run("contents.highlights.verbosity", v, H({"verbosity": v}), q)
        g.run("contents.highlights.dynamic", True, H({"dynamic": True}), q)
        for n in (200, 2000):
            g.run("contents.highlights.maxCharacters", n, H({"maxCharacters": n}), q)
        for k in ("links", "imageLinks", "richImageLinks"):
            g.run(f"contents.extras.{k}", 5, {"contents": {"extras": {k: 5}}}, q)
        g.run("contents.livecrawlTimeout", 1000, {"contents": {"livecrawlTimeout": 1000, "maxAgeHours": 0}}, q,
              note="with maxAgeHours 0, so a live crawl is asked for")
        for h in (-1, 0, 24):
            g.run("contents.maxAgeHours", h, {"contents": {"maxAgeHours": h}}, q)
        g.run("contents.snapshotAsOf", "2026-09-01", {"contents": {"snapshotAsOf": "2026-09-01T00:00:00Z"}}, q,
              expect_error=True, note="Snapshot is not on the Starter plan (#7)")
    g.save()


def g_summary():
    g = Group("summary")
    for q in ("news", "tech"):
        S = lambda v: {"contents": {"_replace": True, "summary": v}}  # noqa: E731
        g.run("contents.summary", True, S(True), q)
        g.run("contents.summary.query", "what changed", S({"query": "What changed, and when?"}), q)
        g.run("contents.summary.schema", "object", S({"schema": {
            "type": "object", "properties": {"topic": {"type": "string"}, "year": {"type": "integer"}}}}), q)
    g.save()


def g_limits():
    g = Group("limits")
    q = "tech"
    cases = [
        ("query", "", {"query": ""}),
        ("numResults", 0, {"numResults": 0}),
        ("numResults", 101, {"numResults": 101}),
        ("numResults", "ten", {"numResults": "ten"}),
        ("includeDomains", "1201 domains", {"includeDomains": [f"example{i}.com" for i in range(1201)]}),
        ("additionalQueries", "[]", {"type": "deep-lite", "additionalQueries": []}),
        ("additionalQueries", "11 items", {"type": "deep-lite", "additionalQueries": [f"q{i}" for i in range(11)]}),
        ("category", "bogus", {"category": "bogus"}),
        ("type", "bogus", {"type": "bogus"}),
        ("contents.text.maxCharacters", 0, {"contents": {"text": {"maxCharacters": 0}}}),
        ("contents.text.maxCharacters", 1000001, {"contents": {"text": {"maxCharacters": 1000001}}}),
        ("contents.highlights.maxCharacters", 0, {"contents": {"highlights": {"maxCharacters": 0}}}),
        ("contents.extras.links", -1, {"contents": {"extras": {"links": -1}}}),
        ("contents.extras.links", 1001, {"contents": {"extras": {"links": 1001}}}),
        ("contents.livecrawlTimeout", 90001, {"contents": {"livecrawlTimeout": 90001}}),
        ("contents.maxAgeHours", -2, {"contents": {"maxAgeHours": -2}}),
        ("contents.maxAgeHours", 721, {"contents": {"maxAgeHours": 721}}),
        ("objective", "4097 chars", {"objective": "x" * 4097}),
        ("userIdentifier", "65 chars", {"userIdentifier": "u" * 65}),
        ("userIdentifier", "with @", {"userIdentifier": "user@example"}),
        ("userLocation.latitude", 91, {"userLocation": {"country": "KR", "latitude": 91, "longitude": 0}}),
        ("compliance", "gdpr", {"compliance": "gdpr"}),
        ("startPublishedDate", "not-a-date", {"startPublishedDate": "not-a-date"}),
        ("outputSchema", "with lite", {"type": "lite", "outputSchema": {"type": "text"}}),
        ("(unknown)", "foo", {"foo": 1}),
    ]
    for opt, val, patch in cases:
        g.run(opt, val, patch, q, expect_error=opt not in ("type", "category", "(unknown)"))
    g.save()


def g_deprecated():
    g = Group("deprecated")
    q = "tech"
    cases = [
        ("contents.highlights.numSentences", 2, {"contents": {"highlights": {"numSentences": 2}}}),
        ("contents.highlights.highlightsPerUrl", 2, {"contents": {"highlights": {"highlightsPerUrl": 2}}}),
        ("contents.extras.richLinks", 3, {"contents": {"extras": {"richLinks": 3}}}),
        ("contents.extras.codeBlocks", 3, {"contents": {"extras": {"codeBlocks": 3}}}),
        ("contents.context", True, {"contents": {"context": True}}),
        ("contents.context.maxCharacters", 2000, {"contents": {"context": {"maxCharacters": 2000}}}),
        ("contents.livecrawl", "always", {"contents": {"livecrawl": "always"}}),
        ("contents.crawledBeforeDate", "2026-01-01", {"contents": {"crawledBeforeDate": "2026-01-01T00:00:00Z"}}),
        ("contents.subpages", 1, {"contents": {"subpages": 1}}),
        ("contents.subpageTarget", "docs", {"contents": {"subpages": 1, "subpageTarget": "docs"}}),
        ("startCrawlDate", "2026-06-01", {"startCrawlDate": "2026-06-01T00:00:00.000Z"}),
        ("endCrawlDate", "2025-12-31", {"endCrawlDate": "2025-12-31T23:59:59.000Z"}),
        ("includeText", ["io_uring"], {"includeText": ["io_uring"]}),
        ("excludeText", ["MySQL"], {"excludeText": ["MySQL"]}),
        ("context", True, {"context": True}),
    ]
    for opt, val, patch in cases:
        g.run(opt, val, patch, q)
    g.save()


def g_findsimilar():
    g = Group("findsimilar")
    urls = {"docs": "https://www.postgresql.org/docs/current/runtime-config-resource.html",
            "topic": "https://en.wikipedia.org/wiki/Artificial_Intelligence_Act",
            "company": "https://exa.ai"}
    fs = {}
    for k, u in urls.items():
        for i in (1, 2):
            body = {"url": u, "numResults": 10, "contents": {"highlights": True}}
            row = g.run("url", f"{k} run {i}", {}, k, endpoint="/findSimilar", body=body)
            if i == 1:
                fs[k] = row
            else:
                row.update(compare(fs[k], row))
    for k, u in urls.items():
        row = g.run("excludeSourceDomain", True, {}, k, endpoint="/findSimilar",
                    body={"url": u, "numResults": 10, "excludeSourceDomain": True, "contents": {"highlights": True}})
        row.update(compare(fs[k], row))
        row["source_domain_hits"] = sum(1 for x in row.get("urls", []) if domain(x) == domain(u))
        fs[k]["source_domain_hits"] = sum(1 for x in fs[k].get("urls", []) if domain(x) == domain(u))
    row = g.run("numResults", 25, {}, "docs", endpoint="/findSimilar",
                body={"url": urls["docs"], "numResults": 25})
    row = g.run("startPublishedDate", "2026-01-01", {}, "topic", endpoint="/findSimilar",
                body={"url": urls["topic"], "numResults": 10, "startPublishedDate": "2026-01-01T00:00:00.000Z"})
    g.lab.notes["urls"] = urls
    g.save()


def g_beta():
    """Highlights options in beta, sent with the header the 400 named.
    400 이 알려 준 헤더를 붙여 beta 하이라이트 옵션을 다시 보낸다."""
    g = Group("beta")
    hdr = {"Exa-Beta": "dynamic-highlights-2026-08-28"}
    for q in ("news", "tech"):
        H = lambda opts: {"contents": {"_replace": True, "highlights": opts}}  # noqa: E731
        g.run("contents.highlights", "true + beta header", {}, q, headers=hdr,
              note="control: the baseline request with the header only")
        for v in ("low", "medium", "high"):
            g.run("contents.highlights.verbosity", v, H({"verbosity": v}), q, headers=hdr)
        g.run("contents.highlights.dynamic", True, H({"dynamic": True}), q, headers=hdr)
    g.save()


def g_highlights_ga():
    """The beta highlight options without the header, after the 2026-12-16 changelog made the new
    highlights model the default (#92). One header call as control, one call on /contents.
    2026-12-16 changelog 이후 헤더 없이 다시: 대조로 헤더 1회, /contents 1회."""
    g = Group("highlights-ga")
    H = lambda opts: {"contents": {"_replace": True, "highlights": opts}}  # noqa: E731
    g.run("contents.highlights", True, {}, "tech", note="no header")
    for v in ("low", "high"):
        g.run("contents.highlights.verbosity", v, H({"verbosity": v}), "tech", note="no header")
    g.run("contents.highlights.dynamic", True, H({"dynamic": True}), "tech", note="no header")
    g.run("contents.highlights.verbosity", "low", H({"verbosity": "low"}), "tech",
          headers={"Exa-Beta": "dynamic-highlights-2026-08-28"}, note="control: with the beta header")
    g.run("highlights.verbosity", "low", {}, "tech", endpoint="/contents", note="no header",
          body={"urls": ["https://en.wikipedia.org/wiki/Artificial_Intelligence_Act"], "highlights": {"verbosity": "low"}})
    g.save()


def g_findsimilar_control():
    """excludeSourceDomain had nothing to remove: set it false to see whether the source domain returns.
    excludeSourceDomain 이 뺄 것이 없었다. false 로 두고 출처 도메인이 돌아오는지 본다."""
    g = Group("findsimilar-control")
    urls = {"docs": "https://www.postgresql.org/docs/current/runtime-config-resource.html",
            "topic": "https://en.wikipedia.org/wiki/Artificial_Intelligence_Act"}
    for k, u in urls.items():
        row = g.run("excludeSourceDomain", False, {}, k, endpoint="/findSimilar",
                    body={"url": u, "numResults": 10, "excludeSourceDomain": False, "contents": {"highlights": True}})
        row["source_domain_hits"] = sum(1 for x in row.get("urls", []) if domain(x) == domain(u))
    g.save()


GROUPS = {"baseline": g_baseline, "type": g_type, "numresults": g_numresults, "filters": g_filters,
          "schema": g_schema, "contents": g_contents, "summary": g_summary, "limits": g_limits,
          "deprecated": g_deprecated, "findsimilar": g_findsimilar, "beta": g_beta, "highlights-ga": g_highlights_ga,
          "findsimilar-control": g_findsimilar_control}


def main() -> int:
    args = sys.argv[1:]
    if not args or args[0] != "search":
        print(__doc__)
        return 2
    names = args[1:] or list(GROUPS)
    if "baseline" not in names and load_baseline() is None:
        sys.exit("run `search baseline` first")
    for n in names:
        print(f"== search {n}  (issue spend so far ${issue_spent():.4f} of ${CAP:.2f})", file=sys.stderr)
        GROUPS[n]()
    print(f"issue spend ${issue_spent():.4f}  at {now()}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())

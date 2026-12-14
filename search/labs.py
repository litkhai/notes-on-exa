"""Search track labs 01-08. Usage: python3 search/labs.py 01 [02 ...] | all

Search 트랙 실습 01-08. 사용법: python3 search/labs.py 01 [02 ...] | all
"""
from __future__ import annotations

import statistics as st
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
from exa_lab import Lab, shape  # noqa: E402

QUERIES = [
    "ClickHouse lightweight deletes how they work",
    "Redis 8 vector sets data type",
    "Langfuse tracing cost tracking for tool calls",
    "best practices for prompt caching with the Claude API",
    "PostgreSQL 18 asynchronous I/O performance",
    "Vercel Fluid compute pricing",
    "Kubernetes in-place pod resize GA",
    "DuckDB vs Polars for local analytics benchmarks",
    "OpenTelemetry semantic conventions for generative AI",
    "WebAssembly component model status",
]


def p(xs, q):
    xs = sorted(xs)
    return xs[min(len(xs) - 1, int(round(q * (len(xs) - 1))))] if xs else None


def lab01():
    lab = Lab("search", "01-first-search")
    rows = []
    for q in QUERIES[:3]:
        s, r, ms = lab.call("POST", "/search", {"query": q, "type": "auto", "numResults": 5,
                                                "contents": {"highlights": True}}, label=f"auto: {q[:30]}")
        res = shape(r.get("results"))
        rows.append({"query": q, "results": len(res), "client_ms": round(ms),
                     "searchTime": r.get("searchTime"), "resolvedSearchType": r.get("resolvedSearchType"),
                     "highlight_chars_per_result": round(st.mean(x["highlight_chars"] for x in res)) if res else 0,
                     "costDollars": r.get("costDollars"), "top": res[:3]})
    lab.notes["rows"] = rows
    lab.notes["response_keys"] = sorted(r.keys())
    lab.save()


def lab02():
    lab = Lab("search", "02-lite-vs-auto")
    out = {"lite": [], "auto": []}
    urls = {}
    for t in ("lite", "auto"):
        for q in QUERIES:
            s, r, ms = lab.call("POST", "/search", {"query": q, "type": t, "numResults": 5,
                                                    "contents": {"highlights": True}}, label=f"{t}: {q[:30]}")
            res = shape(r.get("results")) if s == 200 else []
            out[t].append({"query": q, "status": s, "client_ms": round(ms), "searchTime": r.get("searchTime"),
                           "results": len(res), "cost": (r.get("costDollars") or {}).get("total"),
                           "highlight_chars": sum(x["highlight_chars"] for x in res)})
            urls.setdefault(q, {})[t] = [x["url"] for x in res]
    overlap = [len(set(v.get("lite", [])) & set(v.get("auto", []))) for v in urls.values()]
    summary = {}
    for t, rows in out.items():
        ms = [x["client_ms"] for x in rows if x["status"] == 200]
        stime = [x["searchTime"] for x in rows if x.get("searchTime") is not None]
        summary[t] = {"p50_client_ms": p(ms, .5), "p90_client_ms": p(ms, .9),
                      "p50_searchTime": p(stime, .5), "mean_results": st.mean(x["results"] for x in rows),
                      "cost": round(sum(x["cost"] or 0 for x in rows), 4),
                      "mean_highlight_chars": round(st.mean(x["highlight_chars"] for x in rows))}
    # Parameters Lite is documented to reject. Lite 가 거절한다고 문서에 적힌 파라미터.
    rejects = {}
    for name, extra in {"summary": {"contents": {"summary": True}},
                        "maxAgeHours": {"contents": {"highlights": True, "maxAgeHours": 0}},
                        "outputSchema": {"outputSchema": {"type": "text"}}}.items():
        s, r, ms = lab.call("POST", "/search", {"query": QUERIES[0], "type": "lite", **extra},
                            label=f"lite rejects {name}", expect_error=True)
        rejects[name] = {"status": s, "error": {k: r.get(k) for k in ("tag", "error") if r and k in r}}
    lab.notes.update(summary=summary, overlap_top5=overlap, mean_overlap=st.mean(overlap),
                     rows=out, lite_rejects=rejects)
    lab.save()


def lab03():
    lab = Lab("search", "03-queries-filters")
    cases = [
        ("keyword", {"query": "ClickHouse MergeTree"}),
        ("natural", {"query": "an explanation of how ClickHouse MergeTree parts are merged in the background"}),
        ("korean", {"query": "클릭하우스 MergeTree 파트 병합 원리"}),
        ("korean-news", {"query": "2026년 한국 반도체 수출 실적"}),
        ("includeDomains", {"query": "vector search", "includeDomains": ["clickhouse.com"]}),
        ("excludeDomains", {"query": "vector search", "excludeDomains": ["medium.com", "reddit.com"]}),
        ("startPublishedDate", {"query": "Claude model release", "startPublishedDate": "2026-10-01T00:00:00.000Z"}),
        ("userLocation-KR", {"query": "best cloud region for low latency", "userLocation": "KR"}),
        ("category-news", {"query": "Exa AI funding", "category": "news"}),
    ]
    rows = []
    for name, body in cases:
        b = {"type": "auto", "numResults": 5, "contents": {"highlights": True}, **body}
        s, r, ms = lab.call("POST", "/search", b, label=name)
        res = shape(r.get("results")) if s == 200 else []
        rows.append({"case": name, "body": {k: v for k, v in body.items()}, "status": s,
                     "client_ms": round(ms), "domains": [x["url"].split("/")[2] for x in res if x["url"]],
                     "dates": [x["publishedDate"] for x in res], "titles": [x["title"] for x in res],
                     "warnings": r.get("warnings") if r else None,
                     "error": {k: r.get(k) for k in ("tag", "error") if r and k in r} if s >= 400 else None})
    lab.notes["rows"] = rows
    lab.save()


def lab04():
    lab = Lab("search", "04-highlights-text-summary")
    variants = {
        "highlights": {"highlights": True},
        "text": {"text": True},
        "text-10k": {"text": {"maxCharacters": 10000}},
        "summary": {"summary": True},
    }
    rows = []
    for q in QUERIES[:3]:
        for name, contents in variants.items():
            s, r, ms = lab.call("POST", "/search", {"query": q, "type": "auto", "numResults": 5,
                                                    "contents": contents}, label=f"{name}: {q[:26]}")
            res = shape(r.get("results"))
            chars = sum(x["highlight_chars"] + x["text_chars"] + x["summary_chars"] for x in res)
            rows.append({"query": q, "variant": name, "client_ms": round(ms), "results": len(res),
                         "chars_total": chars, "approx_tokens": round(chars / 4),
                         "costDollars": r.get("costDollars")})
    by = {}
    for v in variants:
        vs = [x for x in rows if x["variant"] == v]
        by[v] = {"mean_chars_per_search": round(st.mean(x["chars_total"] for x in vs)),
                 "mean_client_ms": round(st.mean(x["client_ms"] for x in vs)),
                 "cost_per_search": round(st.mean((x["costDollars"] or {}).get("total", 0) for x in vs), 5)}
    lab.notes.update(rows=rows, by_variant=by, chars_per_token_assumed=4)
    lab.save()


SCHEMA = {
    "type": "object",
    "properties": {
        "vendors": {"type": "array", "maxItems": 5, "items": {
            "type": "object",
            "properties": {"name": {"type": "string"}, "vector": {"type": "boolean"},
                           "full_text": {"type": "boolean"}, "hybrid": {"type": "boolean"}},
            "required": ["name", "vector", "full_text", "hybrid"]}}},
    "required": ["vendors"],
}


def lab05():
    lab = Lab("search", "05-deep-search")
    q = "Which open-source analytical databases support vector search, full-text search and hybrid retrieval in 2026?"
    rows = []
    for t in ("auto", "deep-lite", "deep"):
        body = {"query": q, "type": t, "numResults": 5, "contents": {"highlights": True}}
        if t != "auto":
            body["outputSchema"] = SCHEMA
        s, r, ms = lab.call("POST", "/search", body, label=t)
        out = (r or {}).get("output") or {}
        content = out.get("content")
        rows.append({"type": t, "status": s, "client_ms": round(ms), "searchTime": r.get("searchTime"),
                     "results": len(r.get("results") or []), "costDollars": r.get("costDollars"),
                     "output": content, "grounding_items": len(out.get("grounding") or [])})
    lab.notes.update(query=q, rows=rows)
    lab.save()


def lab06():
    lab = Lab("search", "06-snapshot")
    s, r, ms = lab.call("POST", "/search", {"query": "latest stable Python release notes", "numResults": 3,
                                            "contents": {"snapshotAsOf": "2026-09-01T00:00:00Z", "highlights": True}},
                        label="snapshotAsOf on Starter", expect_error=True)
    lab.notes.update(status=s, response={k: r.get(k) for k in ("error", "tag", "message") if r and k in r},
                     results=shape((r or {}).get("results")))
    lab.save()


def lab07():
    lab = Lab("search", "07-decisions")
    subjects = ["Langfuse (https://langfuse.com)", "Vercel (https://vercel.com)", "Exa (https://exa.ai)"]
    rows = []
    for subj in subjects:
        body = {"query": f"{subj} company", "numResults": 10, "contents": {"highlights": True},
                "decisions": {
                    "decisionPrompt": f"Answer about {subj}. Ignore other companies with a similar name.",
                    "questions": {
                        "status": {"type": "choice", "instructions": "What is the company's status today?",
                                   "criteria": {"operating": "Still operating independently",
                                                "acquired": "Acquired by or merged into another company",
                                                "shut_down": "Shut down"}},
                        "open_source": {"type": "noul",
                                        "instructions": "Does the company publish its main product as open source?"},
                        "dev_focus": {"type": "score",
                                      "instructions": "How much does the company build for software developers?",
                                      "criteria": ["Not for developers", "Partly", "Mostly", "Entirely for developers"]}}}}
        s, r, ms = lab.call("POST", "/search", body, label=subj.split(" ")[0])
        rows.append({"subject": subj, "status": s, "client_ms": round(ms),
                     "decisions": (r or {}).get("decisions"), "costDollars": (r or {}).get("costDollars"),
                     "error": {k: r.get(k) for k in ("tag", "error") if r and k in r} if s >= 400 else None})
    lab.notes["rows"] = rows
    lab.save()


def lab08():
    lab = Lab("search", "08-answer")
    qs = ["What is the latest stable version of PostgreSQL?",
          "Who maintains the Valkey project?",
          "한국의 2026년 최저임금은 시간당 얼마인가?"]
    rows = []
    for q in qs:
        s, r, ms = lab.call("POST", "/answer", {"query": q, "text": False}, label=q[:30])
        rows.append({"query": q, "status": s, "client_ms": round(ms), "answer": (r or {}).get("answer"),
                     "citations": [{"url": c.get("url"), "title": (c.get("title") or "")[:100]}
                                   for c in (r or {}).get("citations") or []][:5],
                     "costDollars": (r or {}).get("costDollars")})
    lab.notes["rows"] = rows
    lab.save()


LABS = {f"0{i}": f for i, f in enumerate([lab01, lab02, lab03, lab04, lab05, lab06, lab07, lab08], 1)}

if __name__ == "__main__":
    picks = list(LABS) if sys.argv[1:] == ["all"] else sys.argv[1:]
    for k in picks:
        print(f"search {k}", file=sys.stderr)
        LABS[k]()

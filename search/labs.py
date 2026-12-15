"""Search track labs 01-10. Usage: python3 search/labs.py 01 [02 ...] | all

Search 트랙 실습 01-10. 사용법: python3 search/labs.py 01 [02 ...] | all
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


# Lab 09: data-specific search. Queries are the examples on the docs' data pages
# (exa.ai/docs/search/data/*, read 2026-12-15). Each runs as written, then again
# with the spec's `category` where one fits. People search is not run: its results
# are profiles of private individuals, which this site does not publish.
# 실습 09: 데이터별 검색. 질의는 문서의 데이터 페이지 예제 그대로이고, 맞는 `category`
# 가 있으면 한 번 더 돌린다. 사람 검색은 개인 프로필이 나오므로 돌리지 않는다.
DATA_QUERIES = [
    ("news", "news coverage of the EU AI Act enforcement timeline published this month", "news"),
    ("code", "Stripe webhook signature verification documentation", None),
    ("code", "open source Rust libraries for vector similarity search", None),
    ("companies", "companies that sell a web search API built for AI agents", "company"),
    ("financial", "10-K risk factors that mention dependency on third-party AI models", "financial report"),
    ("research", "papers on evaluation benchmarks for retrieval-augmented generation", "publication"),
]


def _entities(results):
    out = []
    for r in results or []:
        for e in r.get("entities") or []:
            prop = e.get("properties") or {}
            out.append({"type": e.get("type"), "keys": sorted(prop)[:12]})
    return out


def _domain(u):
    return (u or "").split("/")[2].removeprefix("www.") if "//" in (u or "") else u


def lab09():
    lab = Lab("search", "09-data-specific")
    rows = []
    for area, q, cat in DATA_QUERIES:
        for c in ([None, cat] if cat else [None]):
            body = {"query": q, "type": "auto", "numResults": 5, "contents": {"highlights": True}}
            if c:
                body["category"] = c
            s, r, ms = lab.call("POST", "/search", body, label=f"{area}{' +' + c if c else ''}: {q[:24]}")
            res = (r or {}).get("results") or []
            rows.append({"area": area, "query": q, "category": c, "status": s, "client_ms": round(ms),
                         "searchTime": (r or {}).get("searchTime"),
                         "cost": ((r or {}).get("costDollars") or {}).get("total"),
                         "results": shape(res), "domains": [_domain(x.get("url")) for x in res],
                         "entities": _entities(res)})
    # pairs: overlap of top-5 URLs with and without the category
    pairs = []
    for i, row in enumerate(rows):
        if row["category"]:
            base = rows[i - 1]
            a = {x["url"] for x in base["results"]}; b = {x["url"] for x in row["results"]}
            pairs.append({"area": row["area"], "category": row["category"], "overlap": len(a & b),
                          "plain_domains": base["domains"], "category_domains": row["domains"],
                          "plain_entities": len(base["entities"]), "category_entities": len(row["entities"])})
    # fault: the spec says `company` rejects published-date filters with a 400
    s, r, ms = lab.call("POST", "/search", {"query": DATA_QUERIES[3][1], "type": "auto", "numResults": 5,
                                            "category": "company", "startPublishedDate": "2026-01-01"},
                        label="company + startPublishedDate (expect 400)", expect_error=True)
    lab.notes.update(rows=rows, pairs=pairs,
                     company_with_date={"status": s, "error": (r or {}).get("error") or (r or {}).get("message"),
                                        "tag": (r or {}).get("tag")})
    lab.save()


# Lab 10: people search, about one public figure who has died: Dennis Ritchie, creator of C.
# Results about anyone else keep only their domain and entity field names, never a name or URL.
# 실습 10: 사람 검색. 고인이 된 공인 한 명(C 를 만든 Dennis Ritchie)으로만 한다. 다른 사람에 대한
# 결과는 도메인과 엔티티 필드 이름만 남기고, 이름이나 URL 은 남기지 않는다.
SUBJECT = "ritchie"
PROFILE_SITES = {"linkedin.com"}


def _people_rows(results):
    out = []
    for x in results or []:
        # A name match is not enough: a profile site can return someone else with the same name.
        # 이름이 같아도 프로필 사이트에서는 동명이인일 수 있다.
        about = (SUBJECT in ((x.get("title") or "") + (x.get("url") or "")).lower()
                 and _domain(x.get("url")) not in PROFILE_SITES)
        ents = []
        for e in x.get("entities") or []:
            prop = e.get("properties") or {}
            ent = {"type": e.get("type"), "keys": sorted(prop)}
            if about:
                ent["name"] = prop.get("name")
                ent["work"] = [{k: w.get(k) for k in ("title", "company") if k in w}
                               if isinstance(w, dict) else str(w)[:80] for w in (prop.get("workHistory") or [])][:6]
                ent["location"] = prop.get("location")
            ents.append(ent)
        out.append({"about_subject": about, "domain": _domain(x.get("url")),
                    "url": x.get("url") if about else None, "title": (x.get("title") or "")[:100] if about else None,
                    "entities": ents})
    return out


def lab10():
    lab = Lab("search", "10-people")
    rows = []
    cases = [("plain", "creator of the C programming language", None),
             ("people", "creator of the C programming language", "people"),
             ("people, by name", "Dennis Ritchie", "people")]
    for name, q, cat in cases:
        body = {"query": q, "type": "auto", "numResults": 5}
        if cat:
            body["category"] = cat
        s, r, ms = lab.call("POST", "/search", body, label=f"{name}: {q[:30]}")
        rows.append({"case": name, "query": q, "category": cat, "status": s, "client_ms": round(ms),
                     "cost": ((r or {}).get("costDollars") or {}).get("total"),
                     "results": _people_rows((r or {}).get("results"))})
    s, r, ms = lab.call("POST", "/search", {"query": "Dennis Ritchie", "type": "auto", "numResults": 5,
                                            "category": "people", "excludeDomains": ["wikipedia.org"]},
                        label="people + excludeDomains (expect 400)", expect_error=True)
    lab.notes.update(subject="Dennis Ritchie (1941-2011), creator of C", rows=rows,
                     people_with_exclude={"status": s, "error": (r or {}).get("error"), "tag": (r or {}).get("tag")})
    lab.save()


LABS = {f"0{i}": f for i, f in enumerate([lab01, lab02, lab03, lab04, lab05, lab06, lab07, lab08, lab09], 1)}
LABS["10"] = lab10

if __name__ == "__main__":
    picks = list(LABS) if sys.argv[1:] == ["all"] else sys.argv[1:]
    for k in picks:
        print(f"search {k}", file=sys.stderr)
        LABS[k]()

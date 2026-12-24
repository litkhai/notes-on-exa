"""Contents track labs 01-09. Usage: python3 contents/labs.py 01 [02 ...] | all

Contents 트랙 실습 01-09. 사용법: python3 contents/labs.py 01 [02 ...] | all
"""
from __future__ import annotations

import json
import statistics as st
import sys
import time
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
from exa_lab import Lab, shape  # noqa: E402

URLS = [
    "https://exa.ai/docs/search/highlights",
    "https://clickhouse.com/docs/engines/table-engines/mergetree-family/mergetree",
    "https://en.wikipedia.org/wiki/Search_engine",
]


def statuses(r):
    return [{"id": s.get("id"), "status": s.get("status"), "source": s.get("source"),
             "error": s.get("error")} for s in (r or {}).get("statuses") or []]


def lab01():
    lab = Lab("contents", "01-three-views")
    views = {"highlights+query": {"highlights": {"query": "how are results ranked or merged"}},
             "text": {"text": True},
             "text-5k": {"text": {"maxCharacters": 5000}},
             "summary": {"summary": True}}
    rows = []
    for name, opts in views.items():
        s, r, ms = lab.call("POST", "/contents", {"urls": URLS, **opts}, label=name)
        res = shape((r or {}).get("results"))
        rows.append({"view": name, "status": s, "client_ms": round(ms),
                     "per_url": [{"url": x["url"], "chars": x["text_chars"] + x["highlight_chars"] + x["summary_chars"]}
                                 for x in res],
                     "statuses": statuses(r), "costDollars": (r or {}).get("costDollars")})
    lab.notes["rows"] = rows
    lab.save()


def lab02():
    lab = Lab("contents", "02-cached-or-live")
    rows = []
    for name, extra in {"default": {}, "maxAgeHours=0": {"maxAgeHours": 0, "livecrawlTimeout": 15000},
                        "maxAgeHours=24": {"maxAgeHours": 24}}.items():
        for rep in (1, 2):
            s, r, ms = lab.call("POST", "/contents", {"urls": URLS, "text": {"maxCharacters": 2000}, **extra},
                                label=f"{name} #{rep}")
            rows.append({"mode": name, "rep": rep, "status": s, "client_ms": round(ms),
                         "sources": [x["source"] for x in statuses(r)],
                         "cost": ((r or {}).get("costDollars") or {}).get("total")})
    agg = {}
    for m in {x["mode"] for x in rows}:
        xs = [x for x in rows if x["mode"] == m]
        agg[m] = {"mean_client_ms": round(st.mean(x["client_ms"] for x in xs)),
                  "sources": sorted({s for x in xs for s in x["sources"] if s})}
    lab.notes.update(rows=rows, by_mode=agg)
    lab.save()


def lab03():
    lab = Lab("contents", "03-failure-per-url")
    urls = [URLS[0],
            "https://exa.ai/docs/this-page-does-not-exist-notes-on-exa",
            "https://no-such-host.notes-on-exa.invalid/",
            "https://httpstat.us/403"]
    s, r, ms = lab.call("POST", "/contents", {"urls": urls, "text": {"maxCharacters": 500},
                                              "maxAgeHours": 0, "livecrawlTimeout": 10000}, label="mixed urls")
    lab.notes.update(http_status=s, client_ms=round(ms), statuses=statuses(r),
                     results=[{"url": x["url"], "text_chars": x["text_chars"]} for x in shape((r or {}).get("results"))],
                     costDollars=(r or {}).get("costDollars"))
    lab.save()


def lab04():
    lab = Lab("contents", "04-monitor")
    s, m, _ = lab.call("POST", "/monitors", {
        "name": "notes-on-exa lab: vector search releases",
        "search": {"query": "new vector search features released by open-source databases", "numResults": 5,
                   "contents": {"highlights": True}},
        "trigger": {"type": "interval", "period": "7d"},
        # Required, public HTTPS. This site is static, so events go unanswered; runs are read back instead.
        # 필수, 공개 HTTPS. 이 사이트는 정적이라 이벤트를 받지 않고, 실행 결과는 runs API 로 읽는다.
        "webhook": {"url": "https://exa.litkhai.dev/webhooks/exa-monitor", "events": ["monitor.run.completed"]}},
        label="create monitor")
    mid = (m or {}).get("id")
    lab.notes["create"] = {"status": s, "keys": sorted((m or {}).keys()),
                           "monitor_status": (m or {}).get("status"), "nextRunAt": (m or {}).get("nextRunAt"),
                           "webhookSecret_returned": bool((m or {}).get("webhookSecret")),
                           "error": {k: m.get(k) for k in ("error", "tag") if m and k in m} if s >= 400 else None}
    if not mid:
        lab.save(); return
    s, t, _ = lab.call("POST", f"/monitors/{mid}/trigger", {}, label="trigger")
    lab.notes["trigger"] = {"status": s, "body": t}
    run = None
    for i in range(30):
        time.sleep(6)
        s, runs, _ = lab.call("GET", f"/monitors/{mid}/runs?limit=5", label=f"list runs #{i}")
        data = (runs or {}).get("data") or []
        if data and data[0].get("status") in ("completed", "failed", "cancelled"):
            run = data[0]; break
    if run:
        s, full, _ = lab.call("GET", f"/monitors/{mid}/runs/{run['id']}", label="get run")
        out = (full or {}).get("output") or {}
        lab.notes["run"] = {"status": (full or {}).get("status"), "keys": sorted((full or {}).keys()),
                            "output_keys": sorted(out.keys()) if isinstance(out, dict) else type(out).__name__,
                            "results": shape(out.get("results") if isinstance(out, dict) else None),
                            "costDollars": (full or {}).get("costDollars"),
                            "durationMs": (full or {}).get("durationMs")}
    s, d, _ = lab.call("DELETE", f"/monitors/{mid}", label="delete monitor")
    lab.notes["delete"] = {"status": s}
    lab.save()


def lab05():
    lab = Lab("contents", "05-batch")
    qs = ["ClickHouse vector similarity index", "Redis vector sets", "pgvector HNSW tuning",
          "DuckDB vss extension", "Elasticsearch BBQ quantization"]
    beta = {"Exa-Beta": "batches-2026-06-06"}
    s, b, ms = lab.call("POST", "/batches", {"requests": [
        {"customId": f"q{i}", "method": "POST", "url": "/search",
         "body": {"query": q, "type": "auto", "numResults": 5, "contents": {"highlights": True}}}
        for i, q in enumerate(qs)], "metadata": {"lab": "notes-on-exa contents 05"}},
        headers=beta, label="create batch")
    bid = (b or {}).get("id")
    lab.notes["create"] = {"status": s, "batch_status": (b or {}).get("status"), "client_ms": round(ms),
                           "error": {k: b.get(k) for k in ("error", "tag") if b and k in b} if s >= 400 else None}
    if not bid:
        lab.save(); return
    t0 = time.time()
    for i in range(60):
        time.sleep(5)
        s, b, _ = lab.call("GET", f"/batches/{bid}", headers=beta, label=f"poll #{i}")
        if (b or {}).get("status") in ("completed", "cancelled", "expired"):
            break
    lab.notes["final"] = {"status": (b or {}).get("status"), "requestCounts": (b or {}).get("requestCounts"),
                          "wall_s_to_complete": round(time.time() - t0, 1), "keys": sorted((b or {}).keys()),
                          "costDollars": (b or {}).get("costDollars")}
    url = (b or {}).get("resultsUrl")
    lines = []
    if url:
        with urllib.request.urlopen(url, timeout=60) as r:
            for line in r.read().decode().splitlines():
                if line.strip():
                    j = json.loads(line)
                    resp = j.get("response") or {}
                    body = resp.get("body") if isinstance(resp, dict) and "body" in resp else resp
                    lines.append({"customId": j.get("customId"), "keys": sorted(j.keys()),
                                  "status": resp.get("statusCode") if isinstance(resp, dict) else None,
                                  "results": len((body or {}).get("results") or []),
                                  "cost": ((body or {}).get("costDollars") or {}).get("total")})
    lab.notes["results_jsonl"] = lines
    lab.notes["batch_cost_sum"] = round(sum(x["cost"] or 0 for x in lines), 5)
    lab.save()


MON_SCHEMA = {"type": "object", "required": ["releases"], "properties": {"releases": {"type": "array", "items": {
    "type": "object", "required": ["project", "version", "date"],
    "properties": {"project": {"type": "string"}, "version": {"type": "string"}, "date": {"type": "string"}}}}}}


def lab06():
    """Monitors end to end, following lab 04 (which had no receiver). Scheduled searches that deliver only new results by webhook. Phase 1 (no state
    file): create two monitors pointing at LAB06_URL and keep their one-time secrets in LAB06_STATE
    (mode 600, outside the repository): A, text output on a 1h interval; B, outputSchema, manual
    only. Deploy websets/webhook-receiver/ there with WEBHOOK_SECRET=<a>,<b>. Phase 2: trigger A
    twice (the second run should drop what the first returned) and B once, read the runs, read the
    receiver's log (LAB06_PROJECT, through the Vercel CLI), then delete both monitors.
    Monitors: 새 결과만 웹훅으로 보내는 예약 검색. 1단계: LAB06_URL 로 모니터 둘(A: 텍스트, 1시간
    주기 / B: outputSchema, 수동)을 만들고 secret 을 LAB06_STATE 에 저장. 그 주소에 수신처를
    WEBHOOK_SECRET=<a>,<b> 로 배포. 2단계: A 를 두 번(두 번째는 첫 번째 결과를 빼야 함), B 를 한 번
    실행하고 run 과 수신처 로그를 읽은 뒤 모니터를 지운다."""
    import os, subprocess
    url, state = os.environ["LAB06_URL"], Path(os.environ["LAB06_STATE"])
    lab = Lab("contents", "06-monitors-webhooks")
    hook = {"url": url, "events": ["monitor.run.completed"]}
    if not state.exists():
        s, a, _ = lab.call("POST", "/monitors", {
            "name": "notes-on-exa lab 06 A", "metadata": {"lab": "contents-06", "monitor": "A"},
            "search": {"query": "new open-source vector database releases and version announcements",
                       "numResults": 5, "contents": {"highlights": True}},
            "trigger": {"type": "interval", "period": "1h"}, "webhook": hook}, label="create monitor A (1h)")
        s, b, _ = lab.call("POST", "/monitors", {
            "name": "notes-on-exa lab 06 B", "metadata": {"lab": "contents-06", "monitor": "B"},
            "search": {"query": "ClickHouse release announcements", "numResults": 5},
            "outputSchema": MON_SCHEMA, "webhook": hook}, label="create monitor B (manual, schema)")
        state.write_text(json.dumps({"a": a["id"], "b": b["id"], "secrets": [a["webhookSecret"], b["webhookSecret"]]}))
        os.chmod(state, 0o600)
        lab.notes["created"] = {k: {f: m.get(f) for f in ("status", "trigger", "nextRunAt", "createdAt", "outputSchema")}
                                for k, m in (("A", a), ("B", b))}
        lab.notes["secret_in_get"] = "webhookSecret" in (lab.call("GET", f"/monitors/{a['id']}", label="get monitor A")[1] or {})
        lab.save()
        print("  monitors created; deploy the receiver with WEBHOOK_SECRET=<a>,<b> from the state file, then run 06 again")
        return
    st = json.loads(state.read_text())
    prev = json.loads((Path(__file__).resolve().parent / "results" / "06-monitors-webhooks.json").read_text())["notes"]
    lab.notes.update(created=prev.get("created"), secret_in_get=prev.get("secret_in_get"))

    def run_once(mid: str, tag: str) -> dict:
        t0 = time.time()
        s, tr, _ = lab.call("POST", f"/monitors/{mid}/trigger", label=f"trigger {tag}")
        run = {}
        for _ in range(90):
            time.sleep(5)
            s, rs, _ = lab.call("GET", f"/monitors/{mid}/runs?limit=1", label=f"poll runs {tag}")
            run = ((rs or {}).get("data") or [{}])[0]
            if run.get("status") in ("completed", "failed", "cancelled"):
                break
        s, full, _ = lab.call("GET", f"/monitors/{mid}/runs/{run.get('id')}", label=f"get run {tag}")
        out = (full or {}).get("output") or {}
        res = out.get("results") or []
        content = out.get("content")
        return {"trigger_response": tr, "status": (full or {}).get("status"), "failReason": (full or {}).get("failReason"),
                "wall_s": round(time.time() - t0, 1), "results": len(res), "urls": [r.get("url") for r in res],
                "content_type": type(content).__name__,
                "content": content if isinstance(content, dict) else (content or "")[:600],
                "grounding": [{"field": g.get("field"), "citations": len(g.get("citations") or []),
                               "confidence": g.get("confidence")} for g in out.get("grounding") or []],
                "keys": sorted((full or {}).keys()), "cost": (full or {}).get("costDollars")}
    a1 = run_once(st["a"], "A #1")
    a2 = run_once(st["a"], "A #2")
    b1 = run_once(st["b"], "B #1")
    a2["repeated_urls"] = sorted(set(a1["urls"]) & set(a2["urls"]))
    lab.notes.update(runs={"A1": a1, "A2": a2, "B1": b1})
    s, ga, _ = lab.call("GET", f"/monitors/{st['a']}", label="get monitor A after runs")
    lab.notes["A_after"] = {f: (ga or {}).get(f) for f in ("status", "nextRunAt", "updatedAt")}
    time.sleep(20)
    proj = os.environ.get("LAB06_PROJECT")
    if proj:
        p = subprocess.run(["vercel", "logs", "-p", proj, "--scope", os.environ.get("LAB06_SCOPE", "litkhai"),
                            "--since", "30m", "--json", "-n", "200"], capture_output=True, text=True, timeout=120)
        deliveries = []
        for line in p.stdout.splitlines():
            try:
                d = json.loads(line).get("data") or {}
            except json.JSONDecodeError:
                continue
            msg = d.get("message") or ""
            if msg.startswith("exa-delivery "):
                rec = json.loads(msg[len("exa-delivery "):])
                rec.update(at=d.get("timestamp"), region=d.get("region"))
                deliveries.append(rec)
        deliveries.sort(key=lambda r: r["at"] or "")
        lab.notes["deliveries"] = deliveries
    for k in ("a", "b"):
        lab.call("DELETE", f"/monitors/{st[k]}", label=f"delete monitor {k.upper()}")
    s, left, _ = lab.call("GET", "/monitors", label="list monitors after delete")
    lab.notes["monitors_left"] = len((left or {}).get("data") or [])
    state.unlink()
    lab.save()


# Lab 07: subpages. The spec (read 2026-12-15) puts `subpages` and `subpageTarget` on /contents and
# marks them deprecated on /search. Text is capped at 300 characters so the cost is per page, not size.
# 실습 07: 하위 페이지. spec 은 `subpages`, `subpageTarget` 을 /contents 에 두고 /search 에서는
# deprecated 로 표시한다. 본문은 300자로 잘라 비용이 페이지 수만 따르게 한다.
SUB_ROOT = "https://www.postgresql.org/docs/current/"


def _sub(r):
    out = []
    for x in (r or {}).get("results") or []:
        subs = x.get("subpages") or []
        out.append({"url": x.get("url"), "subpages": len(subs), "subpage_urls": [s.get("url") for s in subs],
                    "subpage_chars": sum(len(s.get("text") or "") for s in subs)})
    return out


def lab07():
    lab = Lab("contents", "07-subpages")
    rows = []
    cases = [("subpages 0", {"subpages": 0}),
             ("subpages 3", {"subpages": 3}),
             ("subpages 10", {"subpages": 10}),
             ("subpages 5 + target release", {"subpages": 5, "subpageTarget": "release notes"}),
             ("subpages 5 + target [indexes, json]", {"subpages": 5, "subpageTarget": ["indexes", "json"]}),
             ("exa.ai/docs, subpages 3", {"subpages": 3}, "https://exa.ai/docs"),
             ("exa.ai/docs, subpages 3 + target pricing", {"subpages": 3, "subpageTarget": "pricing"},
              "https://exa.ai/docs")]
    for name, opts, *root in cases:
        s, r, ms = lab.call("POST", "/contents", {"urls": [root[0] if root else SUB_ROOT],
                                                  "text": {"maxCharacters": 300}, **opts},
                            label=name)
        rows.append({"case": name, "body": opts, "status": s, "client_ms": round(ms), "results": _sub(r),
                     "statuses": statuses(r), "costDollars": (r or {}).get("costDollars")})
    # Deprecated path: subpages on /search
    s, r, ms = lab.call("POST", "/search", {"query": "PostgreSQL documentation", "type": "auto", "numResults": 1,
                                            "includeDomains": ["postgresql.org"], "subpages": 3,
                                            "contents": {"text": {"maxCharacters": 300}}},
                        label="search + subpages 3 (deprecated)")
    rows.append({"case": "search + subpages 3 (deprecated)", "status": s, "client_ms": round(ms),
                 "results": _sub(r), "costDollars": (r or {}).get("costDollars"),
                 "error": (r or {}).get("error"), "warnings": (r or {}).get("warnings")})
    # Where the warning above points: contents.subpages on /search
    s, r, ms = lab.call("POST", "/search", {"query": "PostgreSQL documentation", "type": "auto", "numResults": 1,
                                            "includeDomains": ["postgresql.org"],
                                            "contents": {"text": {"maxCharacters": 300}, "subpages": 3}},
                        label="search + contents.subpages 3")
    rows.append({"case": "search + contents.subpages 3", "status": s, "client_ms": round(ms),
                 "results": _sub(r), "costDollars": (r or {}).get("costDollars"),
                 "error": (r or {}).get("error"), "warnings": (r or {}).get("warnings")})
    lab.notes["root"] = SUB_ROOT
    lab.notes["rows"] = rows
    lab.save()


def lab09():
    """Subpages at the spec's maximum (100) on one docs root, and one over it (101).
    spec 의 최대(100)로 하위 페이지 가져오기, 그리고 그 위(101)."""
    from urllib.parse import urlparse
    lab = Lab("contents", "09-subpages-max")
    rows = []
    for n in (101, 100):
        s, r, ms = lab.call("POST", "/contents", {"urls": [SUB_ROOT], "text": {"maxCharacters": 300}, "subpages": n},
                            label=f"subpages {n}", expect_error=(n > 100))
        res = _sub(r)
        urls = res[0]["subpage_urls"] if res else []
        rows.append({"subpages_requested": n, "status": s, "client_ms": round(ms),
                     "subpages_returned": len(urls), "distinct": len(set(urls)),
                     "off_root": sum(1 for u in urls if not u.startswith(SUB_ROOT)),
                     "hosts": sorted({urlparse(u).netloc for u in urls}),
                     "first": urls[:5], "last": urls[-5:], "subpage_chars": res[0]["subpage_chars"] if res else 0,
                     "statuses": statuses(r), "costDollars": (r or {}).get("costDollars"),
                     "error": (r or {}).get("error"), "tag": (r or {}).get("tag"), "warnings": (r or {}).get("warnings"),
                     "subpage_urls": urls})
    lab.notes.update(root=SUB_ROOT, rows=rows)
    lab.save()


# Lab 08: a daily monitor left running for a week. `python3 contents/labs.py 08 start` creates it and
# triggers a first run; `08 collect` reads every run; `08 stop` reads them once more and deletes it.
# The monitor ID is kept in contents/.monitor-id (gitignored); the webhook secret is not kept.
# 실습 08: 일주일 동안 두는 일일 모니터. `08 start` 로 만들고 첫 실행을 걸고, `08 collect` 로 실행을
# 읽고, `08 stop` 으로 한 번 더 읽은 뒤 지운다. 모니터 ID 는 contents/.monitor-id 에 둔다.
MON08_STATE = Path(__file__).resolve().parent / ".monitor-id"
MON08_QUERY = "new releases of open-source LLM inference engines such as vLLM, SGLang and llama.cpp"


def _runs08(lab, mid):
    runs, cursor = [], None
    while True:
        s, r, _ = lab.call("GET", f"/monitors/{mid}/runs?limit=100" + (f"&cursor={cursor}" if cursor else ""),
                           label="list runs")
        runs += (r or {}).get("data") or []
        cursor = (r or {}).get("nextCursor")
        if not (r or {}).get("hasMore") or not cursor:
            return runs


def lab08(phase="collect"):
    out = Path(__file__).resolve().parent / "results" / "08-monitor-week.json"
    lab = Lab("contents", "08-monitor-week")
    if out.exists():
        lab.notes.update(json.loads(out.read_text()).get("notes") or {})
    if phase == "start":
        s, m, _ = lab.call("POST", "/monitors", {
            "name": "notes-on-exa lab 08: inference engine releases, daily for a week",
            "search": {"query": MON08_QUERY, "numResults": 5, "contents": {"highlights": True}},
            "trigger": {"type": "interval", "period": "1d"},
            # As in lab 04: this static site does not answer, runs are read back through the API.
            # 실습 04 처럼: 정적 사이트라 응답하지 않고, 실행 결과는 API 로 읽는다.
            "webhook": {"url": "https://exa.litkhai.dev/webhooks/exa-monitor", "events": ["monitor.run.completed"]}},
            label="create daily monitor")
        if s >= 400:
            print(m); raise SystemExit(1)
        MON08_STATE.write_text(m["id"])
        s2, t2, _ = lab.call("POST", f"/monitors/{m['id']}/trigger", {}, label="trigger first run")
        lab.notes.update(query=MON08_QUERY, created={"utc": m.get("createdAt"), "status": m.get("status"),
                         "trigger": m.get("trigger"), "nextRunAt": m.get("nextRunAt")},
                         first_trigger={"status": s2, "body": t2})
        lab.save(); print("monitor created; first run triggered"); return
    mid = MON08_STATE.read_text().strip()
    runs = _runs08(lab, mid)
    rows, seen = [], set()
    for r in sorted(runs, key=lambda x: x.get("createdAt") or ""):
        o = r.get("output") if isinstance(r.get("output"), dict) else {}
        res = shape(o.get("results"))
        urls = [x["url"] for x in res]
        rows.append({"createdAt": r.get("createdAt"), "startedAt": r.get("startedAt"),
                     "completedAt": r.get("completedAt"), "status": r.get("status"),
                     "failReason": r.get("failReason"), "durationMs": r.get("durationMs"),
                     "results": res, "repeats_earlier_url": len([u for u in urls if u in seen])})
        seen.update(urls)
    s, m, _ = lab.call("GET", f"/monitors/{mid}", label="get monitor")
    lab.notes.update(runs=rows, monitor={"status": (m or {}).get("status"), "nextRunAt": (m or {}).get("nextRunAt"),
                                         "trigger": (m or {}).get("trigger")})
    if phase == "stop":
        s, d, _ = lab.call("DELETE", f"/monitors/{mid}", label="delete monitor")
        lab.notes["delete"] = {"status": s}
        if s < 400:
            MON08_STATE.unlink()
    lab.save()
    for r in rows:
        print(f"  {r['createdAt']}  {r['status']:10s} {len(r['results'])} results, {r['repeats_earlier_url']} repeats")


# Lab 10: a URL monitor. `10 start` creates it and runs the baseline check, `10 check` runs it again
# (repeat after the pages have had time to change), `10 stop` deletes it. Text of pages, diffs and
# summaries is printed but never stored: only sizes and line counts are.
# 실습 10: URL 모니터. `10 start` 로 만들고 기준 확인, `10 check` 로 다시 확인, `10 stop` 으로 삭제.
# 페이지, diff, 요약의 글은 화면에만 찍고 저장하지 않는다. 크기와 줄 수만 남긴다.
MON10_STATE = Path(__file__).resolve().parent / ".monitor-id-10"
MON10_URLS = ["https://news.ycombinator.com/", "https://en.wikipedia.org/wiki/Portal:Current_events",
              "https://www.postgresql.org/docs/current/runtime-config-resource.html"]


def lab10(phase):
    import time
    out = Path(__file__).resolve().parent / "results" / "10-url-monitor.json"
    lab = Lab("contents", "10-url-monitor")
    if out.exists() and phase != "start":
        old = json.loads(out.read_text())
        lab.notes.update(old["notes"]); lab.calls += old["log"]
    if phase == "start":
        s, m, _ = lab.call("POST", "/monitors", {
            "type": "url", "name": "notes-on-exa lab 10: URL monitor", "urls": MON10_URLS,
            "webhook": {"url": "https://exa.litkhai.dev/webhooks/exa-monitor", "events": ["monitor.run.completed"]}},
            label="create URL monitor")
        if s >= 400:
            print(m); raise SystemExit(1)
        MON10_STATE.write_text(m["id"])
        lab.notes.update(urls=MON10_URLS, created={"utc": m.get("createdAt"), "status": m.get("status")}, runs=[])
    mid = MON10_STATE.read_text().strip()
    if phase == "stop":
        s, _, _ = lab.call("DELETE", f"/monitors/{mid}", label="delete monitor")
        s2, _, _ = lab.call("GET", f"/monitors/{mid}", label="get after delete", expect_error=True)
        lab.notes["delete"] = {"status": s, "get_after": s2}
        if s < 400:
            MON10_STATE.unlink()
        lab.save(); return
    known = {r["createdAt"] for r in lab.notes["runs"]}
    lab.call("POST", f"/monitors/{mid}/trigger", {}, label="trigger run")
    run = None
    for _ in range(20):
        time.sleep(3)
        s, r, _ = lab.call("GET", f"/monitors/{mid}/runs?limit=10", label="list runs")
        new = [x for x in (r or {}).get("data") or [] if x.get("createdAt") not in known]
        if new and new[0].get("status") in ("completed", "failed", "cancelled"):
            run = new[0]; break
    if run is None:
        lab.save(); raise SystemExit("the run did not finish within a minute")
    rows = []
    for x in (run.get("output") or {}).get("results") or []:
        diff, c = x.get("diff") or "", x.get("content")
        text = c if isinstance(c, str) else json.dumps(c) if c else ""
        rows.append({"url": x.get("url"), "hasChange": x.get("hasChange"), "fetchedAt": x.get("fetchedAt"),
                     "previousFetchedAt": x.get("previousFetchedAt"), "statusCode": x.get("statusCode"),
                     "error": x.get("error"), "content_chars": len(text), "diff_chars": len(diff),
                     "lines_added": sum(l.startswith("+") and not l.startswith("+++") for l in diff.splitlines()),
                     "lines_removed": sum(l.startswith("-") and not l.startswith("---") for l in diff.splitlines())})
        print(json.dumps(rows[-1])); print("   content:", text[:900]); print("   diff:", diff[:500].replace("\n", " | "))
    lab.notes["runs"].append({"createdAt": run.get("createdAt"), "status": run.get("status"),
                              "durationMs": run.get("durationMs"), "failReason": run.get("failReason"),
                              "costDollars": run.get("costDollars"), "results": rows})
    lab.save()


LABS = {f"0{i}": f for i, f in enumerate([lab01, lab02, lab03, lab04, lab05, lab06, lab07], 1)}
LABS["09"] = lab09  # 08 is the week-long monitor, run with its own phases (see __main__)

if __name__ == "__main__":
    if sys.argv[1:2] == ["08"]:  # 08 start | collect | stop
        lab08(sys.argv[2] if len(sys.argv) > 2 else "collect"); raise SystemExit(0)
    if sys.argv[1:2] == ["10"]:  # 10 start | check | stop
        if len(sys.argv) != 3 or sys.argv[2] not in ("start", "check", "stop"):
            sys.exit("usage: labs.py 10 start|check|stop")
        lab10(sys.argv[2]); raise SystemExit(0)
    picks = list(LABS) if sys.argv[1:] == ["all"] else sys.argv[1:]
    for k in picks:
        print(f"contents {k}", file=sys.stderr)
        LABS[k]()

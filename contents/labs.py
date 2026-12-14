"""Contents track labs 01-05. Usage: python3 contents/labs.py 01 [02 ...] | all

Contents 트랙 실습 01-05. 사용법: python3 contents/labs.py 01 [02 ...] | all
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


LABS = {f"0{i}": f for i, f in enumerate([lab01, lab02, lab03, lab04, lab05], 1)}

if __name__ == "__main__":
    picks = list(LABS) if sys.argv[1:] == ["all"] else sys.argv[1:]
    for k in picks:
        print(f"contents {k}", file=sys.stderr)
        LABS[k]()

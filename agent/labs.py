"""Agent track labs 01-10. Usage: python3 agent/labs.py 01 [02 ...] | all

Labs 01-09 use fixed effort: each run is billed at its effort's flat price, and budget.maxCostDollars
is not used, its minimum being $1 (checked 2026-12-14). Lab 10 needs the metered effort auto, so both
of its runs are capped at that $1; "all" includes it.
실습 01-09 는 고정 effort(정액)만 쓰고, 최소 $1 인 budget.maxCostDollars 는 쓰지 않는다(2026-12-14 확인).
실습 10 은 종량제 auto 가 필요해 두 실행 모두 상한 $1 을 건다. "all" 에 포함된다.
"""
from __future__ import annotations

import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
from exa_lab import Lab  # noqa: E402

TASK = ("List five companies that sell a web search API built for AI agents or LLM applications. "
        "For each give the company name, its website, and the city of its headquarters.")
SCHEMA = {
    "type": "object",
    "properties": {"companies": {"type": "array", "maxItems": 5, "items": {
        "type": "object",
        "properties": {"name": {"type": "string"}, "website": {"type": "string"},
                       "headquarters_city": {"type": ["string", "null"]}},
        "required": ["name", "website", "headquarters_city"]}}},
    "required": ["companies"],
}


def run(lab: Lab, effort: str, label: str, extra: dict | None = None, poll=True):
    body = {"query": TASK, "effort": effort, "outputSchema": SCHEMA,
            **(extra or {})}
    t0 = time.time()
    s, r, _ = lab.call("POST", "/agent/runs", body, label=f"{label} create")
    rid = (r or {}).get("id")
    if not rid or not poll:
        return rid, r, time.time() - t0
    for i in range(150):
        if (r or {}).get("status") in ("completed", "failed", "cancelled"):
            break
        time.sleep(4)
        s, r, _ = lab.call("GET", f"/agent/runs/{rid}", label=f"{label} poll")
    return rid, r, time.time() - t0


def summarize(r: dict, wall: float) -> dict:
    out = (r or {}).get("output") or {}
    structured = out.get("structured") or {}
    comps = structured.get("companies") if isinstance(structured, dict) else None
    filled = sum(1 for c in comps or [] for k in ("name", "website", "headquarters_city") if c.get(k))
    return {"status": (r or {}).get("status"), "stopReason": (r or {}).get("stopReason"),
            "wall_s": round(wall, 1), "companies": comps, "fields_filled": filled,
            "fields_possible": 3 * len(comps or []), "grounding_items": len(out.get("grounding") or []),
            "text_chars": len(out.get("text") or ""), "usage": (r or {}).get("usage"),
            "costDollars": (r or {}).get("costDollars"), "error": (r or {}).get("error")}


def lab01():
    lab = Lab("agent", "01-first-run")
    rid, r, wall = run(lab, "minimal", "minimal")
    lab.notes.update(run_id_prefix=(rid or "")[:10], task=TASK, **summarize(r, wall),
                     response_keys=sorted((r or {}).keys()))
    lab.save()


def lab02():
    lab = Lab("agent", "02-effort-ladder")
    rows = {}
    for effort in ("minimal", "low", "medium"):
        rid, r, wall = run(lab, effort, effort)
        rows[effort] = summarize(r, wall)
        rows[effort]["run_id"] = rid
    lab.notes.update(task=TASK, rows=rows)
    lab.save()


def lab03():
    """Events of the medium run from lab 02, read back. 02 의 medium 실행 이벤트를 다시 읽는다."""
    import json
    src = json.loads((Path(__file__).parent / "results" / "02-effort-ladder.json").read_text())
    rid = src["notes"]["rows"]["medium"]["run_id"]
    lab = Lab("agent", "03-events")
    s, ev, _ = lab.call("GET", f"/agent/runs/{rid}/events?limit=100", label="list events")
    data = (ev or {}).get("data") or []
    lab.notes.update(status=s, count=len(data), hasMore=(ev or {}).get("hasMore"),
                     events=[{"event": e.get("event"), "createdAt": e.get("createdAt"),
                              "data_keys": sorted((e.get("data") or {}).keys()) if isinstance(e.get("data"), dict) else None}
                             for e in data])
    lab.save()


def lab04():
    lab = Lab("agent", "04-follow-up-and-stop")
    import json
    src = json.loads((Path(__file__).parent / "results" / "02-effort-ladder.json").read_text())
    prev = src["notes"]["rows"]["low"]["run_id"]
    body = {"query": "For the same five companies, add the year each was founded.", "effort": "low",
            "previousRunId": prev}
    t0 = time.time()
    s, r, _ = lab.call("POST", "/agent/runs", body, label="follow-up create")
    rid = (r or {}).get("id")
    while rid and (r or {}).get("status") not in ("completed", "failed", "cancelled") and time.time() - t0 < 600:
        time.sleep(4)
        s, r, _ = lab.call("GET", f"/agent/runs/{rid}", label="follow-up poll")
    out = (r or {}).get("output") or {}
    lab.notes["follow_up"] = {"status": (r or {}).get("status"), "wall_s": round(time.time() - t0, 1),
                              "text": (out.get("text") or "")[:800], "costDollars": (r or {}).get("costDollars")}
    # Stop a run shortly after it starts. 시작 직후 실행을 멈춘다.
    rid2, r2, _ = run(lab, "medium", "to-stop", poll=False)
    time.sleep(8)
    s, st_, _ = lab.call("POST", f"/agent/runs/{rid2}/stop", {}, label="stop")
    for i in range(30):
        time.sleep(3)
        s, r2, _ = lab.call("GET", f"/agent/runs/{rid2}", label="stopped poll")
        if (r2 or {}).get("status") in ("completed", "failed", "cancelled"):
            break
    lab.notes["stop"] = {"stop_http": s, **summarize(r2, 0)}
    lab.save()


def lab05():
    """The lab 02 task done by Claude + Exa search in your own loop. Needs ANTHROPIC_API_KEY.
    실습 02 과제를 Claude + Exa 검색의 자체 루프로. ANTHROPIC_API_KEY 가 필요하다."""
    import json, re
    import claude_exa
    lab = Lab("agent", "05-agent-vs-own-loop")
    system = ("Use web_search as often as you need. Finish with only a JSON object of the form "
              '{"companies": [{"name": ..., "website": ..., "headquarters_city": ...}]} with exactly five companies.')
    r = claude_exa.run(lab, TASK, system=system)
    m = re.search(r"\{.*\}", r["answer"], re.S)
    comps = None
    try:
        comps = json.loads(m.group(0))["companies"] if m else None
    except (json.JSONDecodeError, KeyError):
        pass
    r["companies"] = comps
    r["fields_filled"] = sum(1 for c in comps or [] for k in ("name", "website", "headquarters_city") if c.get(k))
    r["fields_possible"] = 3 * len(comps or [])
    lab.notes.update(task=TASK, own_loop=r, prices={"source": "claude-api skill model table, cached 2026-11-03",
                                                    "per_mtok": claude_exa.PRICE_PER_MTOK})
    lab.save()


def lab06():
    """Graceful stop on a high-effort run (lab 04 found /stop refused below high). $0.50 flat.
    high effort 실행의 graceful stop(실습 04 에서 high 미만은 거절됨). 정액 $0.50."""
    lab = Lab("agent", "06-stop-high")
    t0 = time.time()
    s, r, _ = lab.call("POST", "/agent/runs", {"query": TASK, "effort": "high", "outputSchema": SCHEMA},
                       label="high create")
    rid = (r or {}).get("id")
    time.sleep(20)
    s, st_, _ = lab.call("POST", f"/agent/runs/{rid}/stop", {}, label="stop at ~20 s")
    lab.notes["stop_response"] = {"status": s, "run_status": (st_ or {}).get("status"),
                                  "error": (st_ or {}).get("error") if s >= 400 else None}
    for i in range(120):
        time.sleep(4)
        s, r, _ = lab.call("GET", f"/agent/runs/{rid}", label="poll")
        if (r or {}).get("status") in ("completed", "failed", "cancelled"):
            break
    lab.notes.update(**summarize(r, time.time() - t0))
    lab.save()


CONNECT_QUERY = ("What are the current market-implied odds of a Fed rate cut at the next FOMC meeting, "
                 "and how have they moved over the past month?")  # the Polymarket page's example, read 2026-12-15
CONNECT_SCHEMA = {
    "type": "object", "required": ["market", "currentProbability", "trend"],
    "properties": {"market": {"type": "string", "description": "the market question"},
                   "currentProbability": {"type": "number", "description": "between 0 and 1"},
                   "trend": {"type": "string", "description": "how the implied probability moved over the past month"}},
}


def connect_run(name: str, provider, query: str, schema: dict):
    """One minimal Agent run with Exa Connect providers (a name or a list). Connect 파트너를 붙인 minimal 실행 1회."""
    providers = [provider] if isinstance(provider, str) else list(provider)
    provider = "+".join(providers)
    from urllib.parse import urlparse
    lab = Lab("agent", name)
    body = {"query": query, "effort": "minimal", "outputSchema": schema,
            "dataSources": [{"provider": x} for x in providers]}
    t0 = time.time()
    s, r, _ = lab.call("POST", "/agent/runs", body, label=f"minimal + {provider} create")
    rid = (r or {}).get("id")
    lab.notes.update(create_status=s, create_cost=(r or {}).get("costDollars"),
                     create_error=None if rid else r)
    if not rid:
        lab.save(); return
    for _ in range(150):
        if (r or {}).get("status") in ("completed", "failed", "cancelled"):
            break
        time.sleep(4)
        s, r, _ = lab.call("GET", f"/agent/runs/{rid}", label="poll")
    wall = time.time() - t0
    # The create response carries only the flat effort price; partner charges appear on the
    # finished run, so the difference goes to the ledger by hand (found in lab 08).
    # 생성 응답에는 effort 정액만 있고 파트너 요금은 끝난 실행에만 나오므로 차액을 장부에 따로 올린다.
    created = float(((lab.notes.get("create_cost") or {}).get("total")) or 0)
    final = float((((r or {}).get("costDollars") or {}).get("total")) or 0)
    if final > created:
        lab.charge(round(final - created, 6), f"{provider} charge (final costDollars minus create response)")
    out = (r or {}).get("output") or {}
    grounding = out.get("grounding") or []
    urls = []
    for g in grounding:
        for c in (g.get("citations") or g.get("sources") or []) if isinstance(g, dict) else []:
            u = c.get("url") if isinstance(c, dict) else None
            if u:
                urls.append(u)
    s, ev, _ = lab.call("GET", f"/agent/runs/{rid}/events?limit=100", label="list events")
    data = (ev or {}).get("data") or []
    kinds = {}
    for e in data:
        kinds[e.get("event")] = kinds.get(e.get("event"), 0) + 1
    import json as _j
    tool_mentions = sorted({w for e in data for w in _j.dumps(e.get("data")).split('"')
                            if any(x.split("_")[0] in w.lower() for x in providers) and len(w) < 80})
    lab.notes.update(query=query, dataSources=body["dataSources"], status=(r or {}).get("status"),
                     stopReason=(r or {}).get("stopReason"), wall_s=round(wall, 1),
                     structured=out.get("structured"), text_chars=len(out.get("text") or ""),
                     grounding_items=len(grounding), grounding_domains=sorted({urlparse(u).netloc for u in urls}),
                     usage=(r or {}).get("usage"), costDollars=(r or {}).get("costDollars"),
                     error=(r or {}).get("error"), response_keys=sorted((r or {}).keys()),
                     events=len(data), event_types=kinds, provider_strings_in_events=tool_mentions[:20],
                     grounding_sample=grounding[:2])
    lab.save()


def lab07():
    """Exa Connect with Polymarket, a provider with no call charge. 호출 요금이 없는 Polymarket."""
    connect_run("07-connect-polymarket", "polymarket", CONNECT_QUERY, CONNECT_SCHEMA)


FD_QUERY = ("What were NVIDIA's revenue and diluted EPS in its most recently reported fiscal quarter, "
            "and did each beat or miss the consensus estimate?")
FD_SCHEMA = {
    "type": "object", "required": ["ticker", "fiscalQuarter", "reportDate", "revenue", "eps", "revenueSurprise", "epsSurprise"],
    "properties": {"ticker": {"type": "string"}, "fiscalQuarter": {"type": "string"},
                   "reportDate": {"type": "string"}, "revenue": {"type": "number", "description": "US dollars"},
                   "eps": {"type": "number", "description": "diluted EPS, US dollars"},
                   "revenueSurprise": {"type": "string", "description": "beat, miss or in line"},
                   "epsSurprise": {"type": "string", "description": "beat, miss or in line"}},
}


def lab08():
    """Exa Connect with Financial Datasets, $0.01 a call (overview, read 2026-12-15); one narrow question.
    호출당 $0.01 인 Financial Datasets, 좁은 질문 하나."""
    connect_run("08-connect-financial-datasets", "financial_datasets", FD_QUERY, FD_SCHEMA)


BOTH_QUERY = ("Two questions. (1) From Polymarket: the current market-implied probability of a Fed rate cut at the "
              "next FOMC meeting. (2) From Financial Datasets: JPMorgan Chase's revenue and diluted EPS in its most "
              "recently reported fiscal quarter.")
BOTH_SCHEMA = {
    "type": "object", "required": ["fedCut", "jpm"],
    "properties": {
        "fedCut": {"type": "object", "required": ["market", "probability"], "description": "from Polymarket",
                   "properties": {"market": {"type": "string"}, "probability": {"type": "number", "description": "between 0 and 1"}}},
        "jpm": {"type": "object", "required": ["fiscalQuarter", "revenue", "eps"], "description": "from Financial Datasets",
                "properties": {"fiscalQuarter": {"type": "string"}, "revenue": {"type": "number", "description": "US dollars"},
                               "eps": {"type": "number", "description": "diluted EPS, US dollars"}}},
    },
}


def lab09():
    """Two Exa Connect partners in one run, each asked for by name (Combining providers, read 2026-12-15).
    한 실행에 Connect 파트너 둘, 각각 이름으로 요청."""
    connect_run("09-connect-two-providers", ["polymarket", "financial_datasets"], BOTH_QUERY, BOTH_SCHEMA)


BROWSE_QUERY = ("Open crates.io, search for \"web scraping\" and sort the results by Recent Downloads. "
                "For the first five crates in that order, give the crate name, its newest version, its recent "
                "downloads and its all-time downloads, exactly as the site shows them now.")
BROWSE_SCHEMA = {
    "type": "object", "required": ["crates"],
    "properties": {"crates": {"type": "array", "maxItems": 5, "items": {
        "type": "object", "required": ["name", "version", "recentDownloads", "allTimeDownloads"],
        "properties": {"name": {"type": "string"}, "version": {"type": ["string", "null"]},
                       "recentDownloads": {"type": ["integer", "null"]},
                       "allTimeDownloads": {"type": ["integer", "null"]}}}}},
}
CRATES_API = "https://crates.io/api/v1/crates?q=web+scraping&sort=recent-downloads&per_page=5"


def crates_key() -> list[dict]:
    """The answer from the crates.io public API, no key, no cost. 공개 API 로 얻은 정답, 무료."""
    import json
    import urllib.request
    req = urllib.request.Request(CRATES_API, headers={"User-Agent": "notes-on-exa-labs"})
    with urllib.request.urlopen(req, timeout=30) as r:
        rows = json.loads(r.read())["crates"]
    return [{"name": c["name"], "version": c["max_version"], "recentDownloads": c["recent_downloads"],
             "allTimeDownloads": c["downloads"]} for c in rows]


def score_crates(rows: list | None, keys: list[list[dict]]) -> dict:
    """Each field against the key read before and after the runs. A count passes within 2 %, because the
    counters move and a cached page lags. 실행 전후의 정답과 칸별로 비교. 다운로드 수는 2 % 이내면 통과."""
    rows, out = rows or [], {"name_in_place": 0, "version": 0, "recentDownloads": 0, "allTimeDownloads": 0}
    for i in range(5):
        got = rows[i] if i < len(rows) else {}
        if any(got.get("name") == k[i]["name"] for k in keys):
            out["name_in_place"] += 1
        same = [c for k in keys for c in k if c["name"] == got.get("name")]
        out["version"] += any(str(got.get("version") or "").lstrip("v") == c["version"] for c in same)
        for f in ("recentDownloads", "allTimeDownloads"):
            out[f] += any(isinstance(got.get(f), int) and abs(got[f] - c[f]) <= 0.02 * c[f] for c in same)
    out["total"], out["possible"] = sum(out.values()), 20
    return out


def steps(events: list[dict]) -> list[dict]:
    """Seconds since creation of each event, with the tool and source it names. 이벤트별 경과 초와 도구, 출처."""
    from datetime import datetime
    at = [datetime.fromisoformat(e["createdAt"].replace("Z", "+00:00")) for e in events]
    out = []
    for e, t in zip(events, at):
        d = e.get("data") or {}
        row = {"s": round((t - at[0]).total_seconds(), 1), "event": e.get("event")}
        tool = (d.get("item") or {}).get("name") or d.get("tool")
        url = (d.get("source") or {}).get("url")
        out.append({**row, **({"tool": tool} if tool else {}), **({"url": url} if url else {})})
    return out


def lab10():
    """The same question at effort auto, without and with browse, each capped at $1; checked against the
    crates.io API. 같은 질문을 effort auto 로 browse 없이, 켜고. 실행마다 상한 $1, crates.io API 로 채점."""
    import json
    from urllib.parse import urlparse
    lab = Lab("agent", "10-browse")
    keys = [crates_key()]
    base = {"query": BROWSE_QUERY, "effort": "auto", "outputSchema": BROWSE_SCHEMA, "budget": {"maxCostDollars": 1}}
    runs = {}
    for name, body in (("off", base), ("on", {**base, "browse": True})):
        t0 = time.time()
        s, r, _ = lab.call("POST", "/agent/runs", body, label=f"auto, browse {name}: create")
        if not (r or {}).get("id"):
            lab.notes[f"create_error_{name}"] = r
            break
        print(f"  browse {name}: {r['id']}", file=sys.stderr)
        runs[name] = {"id": r["id"], "t0": t0, "created": float((r.get("costDollars") or {}).get("total") or 0), "r": r}
    done = ("completed", "failed", "cancelled")
    while any(x["r"].get("status") not in done for x in runs.values()) and time.time() - t0 < 2400:
        time.sleep(8)
        for name, x in runs.items():
            if x["r"].get("status") not in done:
                _, r, _ = lab.call("GET", f"/agent/runs/{x['id']}", label=f"browse {name}: poll")
                x["r"], x["wall"] = r or x["r"], round(time.time() - x["t0"], 1)
    keys.append(crates_key())
    rows = {}
    for name, x in runs.items():
        r, out = x["r"], x["r"].get("output") or {}
        final = float((r.get("costDollars") or {}).get("total") or 0)
        if final > x["created"]:
            lab.charge(round(final - x["created"], 6), f"auto, browse {name}: final costDollars minus create response")
        events, cursor = [], ""
        while True:
            _, ev, _ = lab.call("GET", f"/agent/runs/{x['id']}/events?limit=100{cursor}", label=f"browse {name}: events")
            events += (ev or {}).get("data") or []
            if not (ev or {}).get("hasMore") or not ev.get("nextCursor"):
                break
            cursor = f"&cursor={ev['nextCursor']}"
        kinds: dict = {}
        for e in events:
            kinds[e.get("event")] = kinds.get(e.get("event"), 0) + 1
        crates = (out.get("structured") or {}).get("crates") if isinstance(out.get("structured"), dict) else None
        urls = [c.get("url") for g in out.get("grounding") or [] for c in g.get("citations") or [] if c.get("url")]
        rows[name] = {"run_id": x["id"], "status": r.get("status"), "stopReason": r.get("stopReason"),
                      "wall_s": x.get("wall"), "created_cost": x["created"], "costDollars": r.get("costDollars"),
                      "usage": r.get("usage"), "crates": crates, "score": score_crates(crates, keys),
                      "text": (out.get("text") or "")[:800], "cited_domains": sorted({urlparse(u).netloc for u in urls}),
                      "cited_crates_io": sorted({u for u in urls if urlparse(u).netloc.endswith("crates.io")})[:10],
                      "event_types": kinds, "steps": steps(events), "run_s": steps(events)[-1]["s"] if events else None,
                      "error": r.get("error")}
    lab.notes.update(query=BROWSE_QUERY, budget=base["budget"], key_url=CRATES_API, key_before=keys[0],
                     key_after=keys[1], rows=rows)
    lab.save()
    print(json.dumps(rows, ensure_ascii=False, indent=1))


LABS = {f"{i:02d}": f for i, f in enumerate([lab01, lab02, lab03, lab04, lab05, lab06, lab07, lab08, lab09, lab10], 1)}

if __name__ == "__main__":
    picks = list(LABS) if sys.argv[1:] == ["all"] else sys.argv[1:]
    for k in picks:
        print(f"agent {k}", file=sys.stderr)
        LABS[k]()

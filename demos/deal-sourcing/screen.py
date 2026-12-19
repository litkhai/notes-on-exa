"""Demo 2: deal sourcing and a verified screen (#45).

    python3 demos/deal-sourcing/screen.py preview     # free: what Websets makes of the query
    python3 demos/deal-sourcing/screen.py webset      # source 10 companies with 5 enrichments, recall on
    python3 demos/deal-sourcing/screen.py verify      # one news search per company, check each round
    python3 demos/deal-sourcing/screen.py answer      # one cited description per company
    python3 demos/deal-sourcing/screen.py connect     # Agent minimal + Financial Datasets: public backdrop
    python3 demos/deal-sourcing/screen.py monitor     # one search monitor on the shortlist, triggered once, deleted
    python3 demos/deal-sourcing/screen.py monitor-broad  # the same on the sector
    python3 demos/deal-sourcing/screen.py cleanup     # delete anything this script left behind

Research for sourcing, not investment advice. Company names, URLs and the enrichment values are
stored; people's names, page text, criteria reasoning and answer text are not.

데모 2: 투자 대상 발굴과 검증한 스크리닝. 투자 조언이 아니다. 회사 이름, URL, 보강 값은
저장하고 사람 이름, 페이지 본문, 판정 이유, 답변 본문은 저장하지 않는다.
"""
from __future__ import annotations

import csv
import json
import re
import sys
import time
from datetime import date, datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from exa_lab import Lab  # noqa: E402

RESULTS = HERE / "results"
STATE = RESULTS / ".created.json"  # ids awaiting deletion; gitignored
CAP = 0.70  # dollars of Exa for #45, approved 2026-12-19
WS = "https://api.exa.ai/websets"
HOOK = {"url": "https://exa.litkhai.dev/webhooks/exa-monitor", "events": ["monitor.run.completed"]}

QUERY = ("Startups building infrastructure for running large language model inference (serving engines, "
         "inference clouds or inference chips) that raised a seed, Series A or Series B round in the last 12 months")
CRITERIA = [
    {"description": "Builds software, a cloud service or chips whose main purpose is running (serving) "
                    "large language model inference"},
    {"description": "Announced a seed, Series A or Series B funding round between 2025-12-19 and 2026-12-19"},
]
ENRICH = [
    {"key": "stage", "description": "Stage of the company's most recent funding round", "format": "options",
     "options": [{"label": x} for x in ("Seed", "Series A", "Series B", "Other")]},
    {"key": "amount", "description": "Amount raised in the company's most recent funding round, in US dollars",
     "format": "number"},
    {"key": "date", "description": "Date the company's most recent funding round was announced", "format": "date"},
    {"key": "lead", "description": "Name of the venture firm or company that led the most recent funding round "
                                   "(a firm, not a person)", "format": "text"},
    {"key": "country", "description": "Country of the company's headquarters", "format": "options",
     "options": [{"label": x} for x in ("United States", "Canada", "United Kingdom", "France", "Germany",
                                         "Israel", "China", "India", "Other")]},
]
FIRM_WORDS = re.compile(r"capital|ventures?|partners|fund|vc\b|invest|group|holdings|management|labs?\b|"
                        r"combinator|accel|sequoia|a16z|andreessen|index|lightspeed|nvidia|google|microsoft|"
                        r"amazon|intel|samsung|\bai\b|technologies|corp|inc\b|llc|ltd|gmbh|&", re.I)


# ---------------------------------------------------------------- plumbing

def spent() -> float:
    f = ROOT / "results" / "ledger.csv"
    return sum(float(r["cost"] or 0) for r in csv.DictReader(f.open())
               if r["track"] == "demos" and r["lab"].startswith("deal-sourcing"))


def guard():
    if spent() >= CAP:
        sys.exit(f"cap reached: ${spent():.4f} >= ${CAP:.2f} for #45")


def state() -> dict:
    return json.loads(STATE.read_text()) if STATE.exists() else {}


def remember(kind: str, rid: str):
    s = state(); s.setdefault(kind, [])
    if rid not in s[kind]:
        s[kind].append(rid)
    STATE.write_text(json.dumps(s, indent=1))


def forget(kind: str, rid: str):
    s = state(); s[kind] = [x for x in s.get(kind, []) if x != rid]
    STATE.write_text(json.dumps({k: v for k, v in s.items() if v}, indent=1))


def new_lab(name: str) -> Lab:
    lab = Lab("demos", f"deal-sourcing-{name}")
    lab.out = RESULTS / f"{name}.json"
    return lab


def load(name: str) -> dict:
    return json.loads((RESULTS / f"{name}.json").read_text())["notes"]


def firm_only(v: str | None) -> str | None:
    """Keep a lead-investor value only when it reads as a firm. 회사로 읽히는 값만 남긴다."""
    if not v:
        return v
    parts = [p.strip() for p in re.split(r",| and |;", v) if p.strip()]
    kept = [p for p in parts if FIRM_WORDS.search(p) or len(p.split()) == 1 or len(p.split()) > 3]
    return ", ".join(kept) if kept else "(not a firm; not stored)"


# ---------------------------------------------------------------- steps

def preview():
    lab = new_lab("preview")
    s, r, _ = lab.call("POST", WS + "/v0/websets/preview", {"search": {"query": QUERY, "count": 10}},
                       label="preview")
    srch = (r or {}).get("search") or {}
    lab.notes.update(status=s, entity=srch.get("entity"),
                     generated_criteria=[c.get("description") for c in srch.get("criteria") or []],
                     suggested_enrichments=[{"description": e.get("description"), "format": e.get("format")}
                                            for e in (r or {}).get("enrichments") or []],
                     response_keys=sorted(r or {}))
    lab.save()


def webset():
    guard()
    lab = new_lab("webset")
    body = {"search": {"query": QUERY, "count": 10, "entity": {"type": "company"}, "criteria": CRITERIA,
                       "recall": True},
            "enrichments": [{k: v for k, v in e.items() if k != "key"} for e in ENRICH],
            "metadata": {"demo": "deal-sourcing", "issue": "45"}}
    t0 = time.time()
    s, w, _ = lab.call("POST", WS + "/v0/websets", body, label="webset create")
    wid = (w or {}).get("id")
    if not wid:
        lab.notes.update(status=s, error=w); lab.save(); return
    remember("websets", wid)
    for _ in range(120):
        time.sleep(10)
        _, w, _ = lab.call("GET", WS + f"/v0/websets/{wid}", label="webset poll")
        if (w or {}).get("status") == "idle":
            break
    wall = round(time.time() - t0)
    _, items, _ = lab.call("GET", WS + f"/v0/websets/{wid}/items?limit=50", label="webset items")
    searches = (w or {}).get("searches") or []
    total = sum(((x.get("costDollars") or {}).get("total") or 0) for x in searches)
    if total:
        lab.charge(round(total, 6), "webset search (nested costDollars)")
    keys = {e["description"]: e["key"] for e in ENRICH}
    by_id = {e.get("id"): keys.get(e.get("description"), e.get("description")) for e in (w or {}).get("enrichments") or []}
    rows = []
    for it in (items or {}).get("data") or []:
        p = it.get("properties") or {}
        comp = p.get("company") or {}
        row = {"name": comp.get("name"), "url": p.get("url"),
               "criteria": [e.get("satisfied") for e in it.get("evaluations") or []],
               "criteria_refs": [len(e.get("references") or []) for e in it.get("evaluations") or []]}
        for e in it.get("enrichments") or []:
            key = by_id.get(e.get("enrichmentId"), e.get("enrichmentId"))
            val = (e.get("result") or [None])[0] if e.get("result") else None
            if key == "lead":
                val = firm_only(val)
            row[key] = val
            row[f"{key}_refs"] = [x.get("url") for x in e.get("references") or []][:3]
        rows.append(row)
    srch = searches[0] if searches else {}
    lab.notes.update(webset_id_prefix=wid[:12], status=(w or {}).get("status"), wall_s=wall, query=QUERY,
                     criteria=[c["description"] for c in CRITERIA], enrichments=[e["key"] for e in ENRICH],
                     progress=srch.get("progress"), recall=srch.get("recall"),
                     costDollars=[x.get("costDollars") for x in searches], search_cost=round(total, 6),
                     items=rows)
    lab.save()
    s2, _, _ = lab.call("DELETE", WS + f"/v0/websets/{wid}", label="webset delete", expect_error=True)
    time.sleep(3)
    s3, _, _ = lab.call("GET", WS + f"/v0/websets/{wid}", label="webset check deleted", expect_error=True)
    if s3 == 404:
        forget("websets", wid)
    lab.notes.update(deleted=s2, after_delete=s3)
    lab.save()


def amount_forms(n) -> list[str]:
    try:
        x = float(str(n).replace(",", "").replace("$", ""))
    except ValueError:
        return []
    if x <= 0:
        return []
    m = x / 1e6
    out = set()
    for v in {round(m), round(m, 1), round(m, 2)}:
        s = f"{v:g}"
        out |= {f"{s} million", f"${s}m", f"{s}m ", f"${s} million"}
    if m >= 1000:
        out.add(f"{m / 1000:g} billion")
    return sorted(out)


def parse_date(s) -> date | None:
    if not s:
        return None
    for fmt in ("%Y-%m-%d", "%Y-%m", "%Y"):
        try:
            return datetime.strptime(str(s)[:len(fmt) + 2][:10], fmt).date()
        except ValueError:
            continue
    try:
        return datetime.fromisoformat(str(s)[:10]).date()
    except ValueError:
        return None


def verify():
    """One news search per company: is the claimed round in the news near the claimed date?
    회사마다 뉴스 검색 한 번: 주장한 라운드가 그 날짜 즈음 뉴스에 있는가."""
    items = load("webset")["items"]
    lab = new_lab("verify")
    rows = []
    for it in items:
        guard()
        name = it.get("name") or ""
        body = {"query": f"{name} raises {it.get('stage') or 'funding'} round", "category": "news",
                "numResults": 5, "contents": {"highlights": True}}
        s, r, _ = lab.call("POST", "/search", body, label=f"news: {name[:30]}")
        res = (r or {}).get("results") or []
        claimed = parse_date(it.get("date"))
        forms = amount_forms(it.get("amount"))
        stage = (it.get("stage") or "").lower()
        best = {"mentions": 0, "amount": False, "stage": False, "near_date": False}
        hits = []
        for x in res:
            blob = " ".join([x.get("title") or ""] + (x.get("highlights") or [])).lower()
            if name.lower().split()[0] not in blob:
                continue
            best["mentions"] += 1
            a = any(f.strip().lower() in blob for f in forms)
            st = bool(stage) and stage not in ("other",) and stage in blob
            pd = parse_date(x.get("publishedDate"))
            nd = bool(claimed and pd and abs((pd - claimed).days) <= 45)
            best["amount"] |= a; best["stage"] |= st; best["near_date"] |= nd
            hits.append({"url": x.get("url"), "published": (x.get("publishedDate") or "")[:10],
                         "amount_match": a, "stage_match": st, "near_claimed_date": nd})
        if best["mentions"] == 0:
            verdict = "not found"
        elif best["amount"] and best["near_date"]:
            verdict = "confirmed"
        elif best["amount"] or (best["stage"] and best["near_date"]):
            verdict = "partly confirmed"
        else:
            verdict = "mentioned, round not matched"
        rows.append({"name": name, "claimed": {k: it.get(k) for k in ("stage", "amount", "date")},
                     "status": s, "results": len(res), **best, "verdict": verdict, "hits": hits})
    lab.notes.update(rows=rows, verdicts={v: sum(1 for r in rows if r["verdict"] == v)
                                          for v in sorted({r["verdict"] for r in rows})},
                     method="amount forms or stage word in title or highlights; date within 45 days")
    lab.save()


def answer():
    items = load("webset")["items"]
    lab = new_lab("answer")
    rows = []
    for it in items:
        guard()
        name, url = it.get("name") or "", it.get("url") or ""
        s, r, _ = lab.call("POST", "/answer", {"query": f"In two sentences: what does {name} ({url}) sell, "
                                                         f"and who is it for?", "model": "exa"},
                           label=f"answer: {name[:30]}")
        cites = [c.get("url") for c in (r or {}).get("citations") or []]
        dom = re.sub(r"^https?://(www\.)?", "", url).split("/")[0]
        rows.append({"name": name, "status": s, "answer_chars": len((r or {}).get("answer") or ""),
                     "citations": len(cites), "own_site_cited": any(dom and dom in (c or "") for c in cites),
                     "cited_urls": cites[:8]})
    lab.notes.update(rows=rows, note="Answer text is not stored; only its length and citations.")
    lab.save()


CONNECT_QUERY = ("Using Financial Datasets, give NVIDIA's and AMD's total revenue for each company's most recent "
                 "reported fiscal quarter, the quarter's name, and revenue growth against the same quarter a year "
                 "earlier.")
CONNECT_SCHEMA = {"type": "object", "properties": {"companies": {"type": "array", "items": {
    "type": "object", "properties": {
        "ticker": {"type": "string"}, "fiscal_quarter": {"type": "string"},
        "revenue_usd": {"type": "number"}, "yoy_growth_pct": {"type": "number"},
        "source_url": {"type": "string"}},
    "required": ["ticker", "fiscal_quarter", "revenue_usd", "yoy_growth_pct", "source_url"]}}},
    "required": ["companies"]}


def connect():
    guard()
    lab = new_lab("connect")
    body = {"query": CONNECT_QUERY, "effort": "minimal", "outputSchema": CONNECT_SCHEMA,
            "dataSources": [{"provider": "financial_datasets"}]}
    t0 = time.time()
    s, r, _ = lab.call("POST", "/agent/runs", body, label="agent minimal + financial_datasets")
    rid = (r or {}).get("id")
    created = float((((r or {}).get("costDollars") or {}).get("total")) or 0)
    if not rid:
        lab.notes.update(status=s, error=r); lab.save(); return
    for _ in range(150):
        if (r or {}).get("status") in ("completed", "failed", "cancelled"):
            break
        time.sleep(4)
        _, r, _ = lab.call("GET", f"/agent/runs/{rid}", label="agent poll")
    final = float((((r or {}).get("costDollars") or {}).get("total")) or 0)
    if final > created:
        lab.charge(round(final - created, 6), "financial_datasets (final costDollars minus create)")
    out = (r or {}).get("output") or {}
    lab.notes.update(run_status=(r or {}).get("status"), wall_s=round(time.time() - t0, 1),
                     structured=out.get("structured"), usage=(r or {}).get("usage"),
                     costDollars=(r or {}).get("costDollars"),
                     grounding_urls=sorted({c.get("url") for g in out.get("grounding") or []
                                            for c in g.get("citations") or [] if c.get("url")}))
    lab.save()


def monitor(broad: bool = False):
    """Named: the shortlist's names in the query. Broad: the sector. 이름을 넣은 질의, 또는 업종 질의."""
    guard()
    items = load("webset")["items"]
    names = [it["name"] for it in items if it.get("name")][:5]
    lab = new_lab("monitor-broad" if broad else "monitor-named")
    q = (BROAD_QUERY if broad else "new funding rounds announced by " + ", ".join(names))
    body = {"search": {"query": q, "numResults": 10, "contents": {"highlights": True}}, "webhook": HOOK,
            "metadata": {"demo": "deal-sourcing", "issue": "45"}}
    s, m, _ = lab.call("POST", "/monitors", body, label="monitor create")
    mid = (m or {}).get("id")
    if not mid:
        lab.notes.update(status=s, error=m); lab.save(); return
    remember("monitors", mid)
    t0 = time.time()
    s2, _, _ = lab.call("POST", f"/monitors/{mid}/trigger", {}, label="monitor trigger")
    run = None
    for _ in range(40):
        time.sleep(5)
        _, rs, _ = lab.call("GET", f"/monitors/{mid}/runs?limit=1", label="monitor runs")
        data = (rs or {}).get("data") or []
        if data and data[0].get("status") in ("completed", "failed", "cancelled"):
            run = data[0]; break
    res = []
    if run:
        _, full, _ = lab.call("GET", f"/monitors/{mid}/runs/{run['id']}", label="monitor run")
        o = (full or {}).get("output") or {}
        res = (o.get("results") or []) if isinstance(o, dict) else []
        lab.notes.update(run_keys=sorted(full or {}), output_keys=sorted(o) if isinstance(o, dict) else str(type(o)))
    named = {n: sum(1 for x in res if n.lower().split()[0] in
                    " ".join([x.get("title") or ""] + (x.get("highlights") or [])).lower()) for n in names}
    s3, _, _ = lab.call("DELETE", f"/monitors/{mid}", label="monitor delete")
    s4, _, _ = lab.call("GET", f"/monitors/{mid}", label="monitor check deleted", expect_error=True)
    if s4 == 404:
        forget("monitors", mid)
    lab.notes.update(query=q, trigger_status=s2, run_status=(run or {}).get("status"),
                     wall_s=round(time.time() - t0, 1), results=len(res),
                     urls=[x.get("url") for x in res], results_naming=named, deleted=s3, after_delete=s4,
                     note="A monitor run returns no costDollars; its price is read from the dashboard.")
    lab.save()


def cleanup():
    lab = Lab("demos", "deal-sourcing-cleanup")
    for kind, path in (("websets", WS + "/v0/websets/"), ("monitors", "/monitors/")):
        for rid in state().get(kind, []):
            lab.call("DELETE", path + rid, label=f"cleanup {kind}", expect_error=True)
            s, _, _ = lab.call("GET", path + rid, label=f"cleanup check {kind}", expect_error=True)
            if s == 404:
                forget(kind, rid)
    print("left:", state(), file=sys.stderr)


BROAD_QUERY = "startups building LLM inference infrastructure that announced a seed, Series A or Series B round"

STEPS = {"preview": preview, "webset": webset, "verify": verify, "answer": answer, "connect": connect,
         "monitor": monitor, "monitor-broad": lambda: monitor(broad=True), "cleanup": cleanup}

if __name__ == "__main__":
    args = sys.argv[1:]
    if not args or any(a not in STEPS for a in args):
        print(__doc__); sys.exit(2)
    RESULTS.mkdir(exist_ok=True)
    for a in args:
        STEPS[a]()
    print(f"spent ${spent():.4f} of ${CAP:.2f}", file=sys.stderr)

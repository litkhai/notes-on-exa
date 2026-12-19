"""Demo 5: executive-change leads at US-listed software companies (#53).

    python3 demos/exec-change-leads/leads.py key               # free: answer key from SEC EDGAR full-text search
    python3 demos/exec-change-leads/leads.py webset            # A: one Webset, count 20, three enrichments
    python3 demos/exec-change-leads/leads.py search [tag]      # B: /search news + structured summaries, 5 phrasings
    python3 demos/exec-change-leads/leads.py agent low|medium  # C: one Agent run
    python3 demos/exec-change-leads/leads.py monitor           # one search monitor, triggered once, deleted
    python3 demos/exec-change-leads/leads.py score             # precision and recall against the key
    python3 demos/exec-change-leads/leads.py cleanup           # delete anything left from a failed run

Stores company names, tickers, a canonical role (CEO, CFO, board ...), dates, and only the domain of
each Exa source URL: news slugs often carry the executive's name. No people's names, no page text.

데모 5: 미국 상장 소프트웨어 기업의 임원 교체 리드. 회사명, 티커, 표준화한 직책, 날짜, 출처 도메인만
저장한다. 뉴스 URL 슬러그에 임원 이름이 들어가는 경우가 많아 URL 은 도메인만 남긴다. 사람 이름, 본문은
저장하지 않는다.
"""
from __future__ import annotations

import csv
import json
import re
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from exa_lab import Lab  # noqa: E402

RESULTS = HERE / "results"
STATE = RESULTS / ".created.json"  # ids awaiting deletion; gitignored
CAP = 1.60  # dollars of Exa for #53: $1.10 approved, raised after the Webset ran $1.226 (approved 2026-12-19)
WEBSET_STOP = 0.60  # cancel the Webset if its own searches pass this
SINCE, UNTIL = "2026-11-19", "2026-12-19"
SICS = {"7370", "7371", "7372", "7373", "7374"}  # software and computer services
UA = {"User-Agent": "notes-on-exa research script"}
EFTS = "https://efts.sec.gov/LATEST/search-index"
SUBS = "https://data.sec.gov/submissions/CIK{:010d}.json"
WS = "https://api.exa.ai/websets"
HOOK = {"url": "https://exa.litkhai.dev/webhooks/exa-monitor", "events": ["monitor.run.completed"]}

ROLES = [  # canonical role, pattern; the raw role text is never stored
    ("CEO", r"\bCEO\b|chief executive"), ("CFO", r"\bCFO\b|chief financial|principal financial|treasurer"),
    ("COO", r"\bCOO\b|chief operating"), ("CTO", r"\bCTO\b|chief technology"),
    ("CRO", r"\bCRO\b|chief revenue"), ("CMO", r"\bCMO\b|chief marketing"),
    ("CPO", r"\bCPO\b|chief product|chief people"), ("CAO", r"\bCAO\b|chief accounting|principal accounting"),
    ("General counsel", r"general counsel|chief legal"), ("President", r"\bpresident\b"),
    ("Board", r"\bboard\b|director|chair"), ("Other officer", r"\bchief\b|officer|\bEVP\b|vice president")]

QUESTION = (f"US-listed software companies (NYSE or Nasdaq) that announced a new or departing executive officer "
            f"or board member between {SINCE} and {UNTIL}")
CRITERIA = [
    {"description": "Is a software or internet company whose shares are listed on a US stock exchange (NYSE or Nasdaq)"},
    {"description": f"Announced the appointment or departure of an executive officer or board member between {SINCE} and {UNTIL}"},
]
ENRICH = [
    {"key": "ticker", "description": "The company's US stock ticker symbol", "format": "text"},
    {"key": "role", "description": "Title of the executive or board role that changed (the title only, not the person's name)",
     "format": "text"},
    {"key": "date", "description": "Date the executive or board change was announced", "format": "date"},
]
PHRASINGS = {
    "ceo": "US-listed software company names new chief executive officer",
    "cfo": "Nasdaq software company appoints new chief financial officer",
    "officer": "public SaaS company announces chief technology officer or other executive leadership change",
    "board": "NYSE or Nasdaq software company appoints new director to its board",
    "8k": "software company 8-K Item 5.02 departure or appointment of officers",
}
SUMMARY_SCHEMA = {"type": "object", "properties": {
    "company": {"type": "string", "description": "the company whose executive or board changed"},
    "ticker": {"type": "string", "description": "its US stock ticker, or none"},
    "role": {"type": "string", "description": "title of the role that changed, not the person's name"},
    "change": {"type": "string", "description": "appointed, departed, or both"},
    "date": {"type": "string", "description": "date the change was announced"}}}
AGENT_SCHEMA = {"type": "object", "properties": {"accounts": {"type": "array", "items": {
    "type": "object", "properties": {
        "company": {"type": "string"}, "ticker": {"type": "string"},
        "role": {"type": "string", "description": "role title only, never a person's name"},
        "change": {"type": "string", "description": "appointed or departed"},
        "date": {"type": "string"}, "source_url": {"type": "string"}},
    "required": ["company", "ticker", "role", "date", "source_url"]}}}, "required": ["accounts"]}
AGENT_TASK = (f"List {QUESTION}. Include as many companies as you can find, up to 40. For each give the company, "
              "its ticker, the title of the role that changed (the title only, not the person's name), whether "
              "someone was appointed or departed, the date announced, and a source URL.")
SUFFIX = re.compile(r"\b(inc|incorporated|corp|corporation|co|company|ltd|limited|plc|holdings?|group|technologies|"
                    r"technology|software|systems|platforms|the|n\.?v|s\.?a|llc|lp)\b\.?", re.I)


# ---------------------------------------------------------------- helpers

def get(url: str) -> dict:
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=30) as r:
        out = json.load(r)
    time.sleep(0.2)  # SEC asks for at most 10 requests a second
    return out


def norm(name: str) -> str:
    s = re.sub(r"\(.*?\)", " ", str(name or ""))
    s = s.split("/")[0]
    s = SUFFIX.sub(" ", s.lower())
    return re.sub(r"[^a-z0-9]+", "", s)


def canon_role(text) -> list[str]:
    t = str(text or "")
    return [r for r, p in ROLES if re.search(p, t, re.I)][:3] or (["unclear"] if t else [])


def host(url) -> str:
    return urllib.parse.urlparse(str(url or "")).netloc.lower().removeprefix("www.")


def spent() -> float:
    f = ROOT / "results" / "ledger.csv"
    return sum(float(r["cost"] or 0) for r in csv.DictReader(f.open())
               if r["track"] == "demos" and r["lab"].startswith("exec-change-leads"))


def guard():
    if spent() >= CAP:
        sys.exit(f"cap reached: ${spent():.4f} >= ${CAP:.2f} for #53")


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
    lab = Lab("demos", f"exec-change-leads-{name}")
    lab.out = RESULTS / f"{name}.json"
    return lab


# ---------------------------------------------------------------- steps

def key():
    """The answer key: EDGAR full-text search for 8-Ks with Item 5.02 (free). 정답표: EDGAR(무료)."""
    base = {"q": '"Item 5.02"', "forms": "8-K", "dateRange": "custom", "startdt": SINCE, "enddt": UNTIL}
    hits, total, frm = [], None, 0
    while total is None or frm < total:
        d = get(EFTS + "?" + urllib.parse.urlencode({**base, "from": frm}))
        total = d["hits"]["total"]["value"]
        page = d["hits"]["hits"]
        if not page:
            break
        hits += page
        frm += len(page)
    co = {}
    for h in hits:
        s = h["_source"]
        if "5.02" not in (s.get("items") or []) or not set(s.get("sics") or []) & SICS:
            continue
        cik = int(s["ciks"][0])
        dn = s["display_names"][0]
        m = re.match(r"(.*?)\s+\(([^)]*)\)\s+\(CIK", dn)
        name, tick = (m.group(1), m.group(2)) if m else (dn.split("(CIK")[0].strip(), "")
        c = co.setdefault(cik, {"cik": cik, "company": name.strip(), "tickers": [t.strip() for t in tick.split(",") if t.strip()],
                                "sic": s["sics"][0], "state": (s.get("biz_states") or [""])[0], "filings": []})
        c["filings"].append({"date": s["file_date"], "form": s["form"], "items": s["items"],
                             "accession": h["_id"].split(":")[0]})
    rows = sorted(co.values(), key=lambda c: c["company"].lower())
    for c in rows:
        c["filings"].sort(key=lambda f: f["date"])
    doc = {"source": f"SEC EDGAR full-text search ({EFTS}), q=\"Item 5.02\", forms=8-K, read " + time.strftime("%Y-%m-%d"),
           "window": [SINCE, UNTIL], "sics": sorted(SICS), "item_502_8ks_all_industries": total,
           "hits_read": len(hits), "companies": rows,
           "by_sic": {s: sum(1 for c in rows if c["sic"] == s) for s in sorted(SICS)},
           "with_ticker": sum(1 for c in rows if c["tickers"])}
    RESULTS.mkdir(exist_ok=True)
    (RESULTS / "key.json").write_text(json.dumps(doc, indent=1) + "\n")
    print(f"key: {len(rows)} companies from {len(hits)}/{total} filings, {doc['by_sic']}", file=sys.stderr)


def webset():
    guard()
    lab = new_lab("webset")
    body = {"search": {"query": QUESTION, "count": 20, "entity": {"type": "company"}, "criteria": CRITERIA},
            "enrichments": [{k: v for k, v in e.items() if k != "key"} for e in ENRICH],
            "metadata": {"demo": "exec-change-leads", "issue": "53"}}
    t0 = time.time()
    s, w, _ = lab.call("POST", WS + "/v0/websets", body, label="webset create")
    wid = (w or {}).get("id")
    if not wid:
        lab.notes.update(status=s, error=w); lab.save(); return
    remember("websets", wid)
    canceled = False
    for _ in range(90):
        time.sleep(10)
        _, w, _ = lab.call("GET", WS + f"/v0/websets/{wid}", label="webset poll")
        running = sum(((x.get("costDollars") or {}).get("total") or 0) for x in (w or {}).get("searches") or [])
        if (w or {}).get("status") == "idle":
            break
        if running > WEBSET_STOP or spent() + running >= CAP:
            lab.call("POST", WS + f"/v0/websets/{wid}/cancel", {}, label="webset cancel (over budget)")
            canceled = True
            time.sleep(5)
            _, w, _ = lab.call("GET", WS + f"/v0/websets/{wid}", label="webset after cancel")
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
        row = {"company": (p.get("company") or {}).get("name"), "site": host(p.get("url")),
               "criteria": [e.get("satisfied") for e in it.get("evaluations") or []]}
        for e in it.get("enrichments") or []:
            k = by_id.get(e.get("enrichmentId"), e.get("enrichmentId"))
            val = (e.get("result") or [None])[0] if e.get("result") else None
            row[k] = canon_role(val) if k == "role" else val
            row[f"{k}_sources"] = sorted({host(x.get("url")) for x in e.get("references") or []})[:3]
        rows.append(row)
    srch = searches[0] if searches else {}
    lab.notes.update(approach="A", status=(w or {}).get("status"), canceled=canceled, wall_s=wall, query=QUESTION,
                     criteria=[c["description"] for c in CRITERIA], enrichments=[e["key"] for e in ENRICH],
                     progress=srch.get("progress"), costDollars=[x.get("costDollars") for x in searches],
                     search_cost=round(total, 6), items=rows)
    lab.save()
    s2, _, _ = lab.call("DELETE", WS + f"/v0/websets/{wid}", label="webset delete", expect_error=True)
    time.sleep(3)
    s3, _, _ = lab.call("GET", WS + f"/v0/websets/{wid}", label="webset check deleted", expect_error=True)
    if s3 == 404:
        forget("websets", wid)
    lab.notes.update(deleted=s2, after_delete=s3)
    lab.save()


def search(tag: str = "run1"):
    lab = new_lab(f"search-{tag}")
    rows = []
    for k, q in PHRASINGS.items():
        guard()
        body = {"query": q, "category": "news", "numResults": 10, "startPublishedDate": f"{SINCE}T00:00:00.000Z",
                "contents": {"summary": {"query": "The executive or board change this page reports",
                                         "schema": SUMMARY_SCHEMA}}}
        s, r, _ = lab.call("POST", "/search", body, label=f"search {k}")
        for x in (r or {}).get("results") or []:
            try:
                sm = json.loads(x.get("summary") or "{}")
            except json.JSONDecodeError:
                sm = {}
            rows.append({"phrasing": k, "source": host(x.get("url")), "published": (x.get("publishedDate") or "")[:10],
                         "company": sm.get("company"), "ticker": sm.get("ticker"), "role": canon_role(sm.get("role")),
                         "change": sm.get("change"), "date": sm.get("date")})
    lab.notes.update(approach="B", tag=tag, phrasings=PHRASINGS, rows=rows)
    lab.save()


def agent(effort: str):
    assert effort in ("low", "medium"), effort
    guard()
    tag = f"agent-{effort}-{time.strftime('%H%M%S')}"
    lab = new_lab(tag)
    t0 = time.time()
    s, r, _ = lab.call("POST", "/agent/runs", {"query": AGENT_TASK, "effort": effort, "outputSchema": AGENT_SCHEMA,
                                               "metadata": {"demo": "exec-change-leads", "issue": "53"}},
                       label=f"agent {effort} create")
    rid = (r or {}).get("id")
    created = float((((r or {}).get("costDollars") or {}).get("total")) or 0)
    if not rid:
        lab.notes.update(status=s, error=r); lab.save(); return
    for _ in range(225):
        if (r or {}).get("status") in ("completed", "failed", "cancelled"):
            break
        time.sleep(4)
        _, r, _ = lab.call("GET", f"/agent/runs/{rid}", label=f"agent {effort} poll")
    final = float((((r or {}).get("costDollars") or {}).get("total")) or 0)
    if final > created:
        lab.charge(round(final - created, 6), f"agent {effort} (final costDollars minus create)")
    out = (r or {}).get("output") or {}
    accts = [{"company": a.get("company"), "ticker": a.get("ticker"), "role": canon_role(a.get("role")),
              "change": a.get("change"), "date": a.get("date"), "source": host(a.get("source_url"))}
             for a in ((out.get("structured") or {}).get("accounts") or [])]
    lab.notes.update(approach="C", effort=effort, run_status=(r or {}).get("status"),
                     wall_s=round(time.time() - t0, 1), accounts=accts,
                     usage=(r or {}).get("usage"), costDollars=(r or {}).get("costDollars"))
    lab.save()


def monitor():
    guard()
    lab = new_lab("monitor")
    q = "US-listed software company announces new CEO, CFO or other executive, or a board change"
    body = {"search": {"query": q, "numResults": 10, "contents": {"highlights": True}}, "webhook": HOOK,
            "metadata": {"demo": "exec-change-leads", "issue": "53"}}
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
    s3, _, _ = lab.call("DELETE", f"/monitors/{mid}", label="monitor delete")
    s4, _, _ = lab.call("GET", f"/monitors/{mid}", label="monitor check deleted", expect_error=True)
    if s4 == 404:
        forget("monitors", mid)
    keyd = json.loads((RESULTS / "key.json").read_text())["companies"]
    named = sorted({c["company"] for c in keyd for x in res
                    if norm(c["company"]) and norm(c["company"]) in norm(x.get("title"))})
    lab.notes.update(query=q, trigger_status=s2, run_status=(run or {}).get("status"),
                     wall_s=round(time.time() - t0, 1), results=len(res),
                     sources=[host(x.get("url")) for x in res],
                     published=[(x.get("publishedDate") or "")[:10] for x in res],
                     key_companies_in_titles=named, deleted=s3, after_delete=s4,
                     note="A monitor run returns no costDollars; its price is read from the dashboard. "
                          "Titles are matched against the key and not stored.")
    lab.save()


def cleanup():
    lab = Lab("demos", "exec-change-leads-cleanup")
    for kind, path in (("websets", WS + "/v0/websets/"), ("monitors", "/monitors/")):
        for rid in state().get(kind, []):
            lab.call("DELETE", path + rid, label=f"cleanup {kind}", expect_error=True)
            s, _, _ = lab.call("GET", path + rid, label=f"cleanup check {kind}", expect_error=True)
            if s == 404:
                forget(kind, rid)
    print("left:", state(), file=sys.stderr)


# ---------------------------------------------------------------- scoring

_LOOKUP: dict = {}


def why_not(company: str, ticker: str) -> dict:
    """Classify an account outside the key with free EDGAR reads. 정답표 밖 계정을 EDGAR 로 분류."""
    k = (ticker or "").upper().strip() or company
    if k in _LOOKUP:
        return _LOOKUP[k]
    cik = None
    for term in [t for t in (ticker, company) if t]:
        try:
            d = get(EFTS + "?" + urllib.parse.urlencode({"keysTyped": term}))
        except Exception:
            continue
        for h in d["hits"]["hits"]:
            src = h["_source"]
            ent_t = (src.get("tickers") or "").upper().split(", ")
            if ticker and src.get("tickers") and ticker.upper().strip() in ent_t:
                cik = int(h["_id"]); break
            # a delisted company has no ticker; match it by name (people who file Forms 3/4/5 also have
            # none, and their names are never stored)
            if norm(src.get("entity")) and norm(src.get("entity")) == norm(company):
                cik = int(h["_id"]); break
        if cik:
            break
    if not cik:
        out = {"why": "not found in EDGAR as a listed company"}
    else:
        sub = get(SUBS.format(cik))
        r = sub["filings"]["recent"]
        f502 = [r["filingDate"][i] for i in range(len(r["form"]))
                if r["form"][i] in ("8-K", "8-K/A") and "5.02" in (r["items"][i] or "")]
        inwin = [d for d in f502 if SINCE <= d <= UNTIL]
        sw = sub.get("sic") in SICS
        forms = set(r["form"])
        if not f502 and forms & {"6-K", "20-F", "40-F"}:
            why = "foreign private issuer: files 6-K, not 8-K, so the key cannot judge it"
        elif inwin and not sw:
            why = f"Item 5.02 in window, but SIC {sub.get('sic')} is not software"
        elif inwin:
            why = "Item 5.02 in window and software: a key gap"
        elif f502:
            why = f"last Item 5.02 filed {max(f502)}, outside the window" + ("" if sw else f"; SIC {sub.get('sic')}")
        else:
            why = "no Item 5.02 8-K in recent filings" + ("" if sw else f"; SIC {sub.get('sic')}")
        out = {"why": why, "cik": cik, "sic": sub.get("sic"), "edgar_name": sub.get("name")}
    _LOOKUP[k] = out
    return out


def score():
    keyd = json.loads((RESULTS / "key.json").read_text())
    comps = keyd["companies"]
    by_t = {t.upper(): c for c in comps for t in c["tickers"]}
    by_n = {norm(c["company"]): c for c in comps}

    def match(company, ticker):
        t = re.sub(r"^(nasdaq|nyse)\s*:\s*", "", str(ticker or ""), flags=re.I).upper().strip()
        return by_t.get(t) or by_n.get(norm(company)), t

    out = {}
    files = sorted(RESULTS.glob("webset.json")) + sorted(RESULTS.glob("search-*.json")) + \
        sorted(RESULTS.glob("agent-*.json"))
    for f in files:
        n = json.loads(f.read_text())["notes"]
        recs = n.get("items") or n.get("rows") or n.get("accounts") or []
        found, extra, blank = {}, {}, 0
        for r in recs:
            if not r.get("company") or str(r["company"]).lower() in ("none", "n/a", "unknown"):
                blank += 1; continue
            c, t = match(r["company"], r.get("ticker"))
            if c:
                found.setdefault(c["company"], {"role": r.get("role"), "ticker_given": t or None})
            else:
                extra.setdefault(norm(r["company"]) or r["company"], {"company": r["company"], "ticker": t or None})
        for v in extra.values():
            v.update(why_not(v["company"], v["ticker"]))
        gaps = [v for v in extra.values() if v["why"].endswith("key gap")]
        fpi = [v for v in extra.values() if v["why"].startswith("foreign")]
        wrong = len(extra) - len(gaps) - len(fpi)
        cats = {}
        for v in extra.values():
            w = v["why"]
            cat = ("key gap" if w.endswith("key gap") else "foreign issuer" if w.startswith("foreign")
                   else "not software" if "not software" in w
                   else "outside window" if "outside the window" in w else "no Item 5.02 filing"
                   if w.startswith("no Item") else "not a listed company")
            cats[cat] = cats.get(cat, 0) + 1
        cost = sum(float(x["cost"] or 0) for x in csv.DictReader((ROOT / "results" / "ledger.csv").open())
                   if x["lab"] == f"exec-change-leads-{f.stem}")
        out[f.stem] = {"records": len(recs), "blank": blank, "accounts": len(found) + len(extra),
                       "in_key": len(found), "key_gaps": len(gaps), "foreign_unjudged": len(fpi), "wrong": wrong,
                       # precision over the accounts the key can judge (foreign issuers left out)
                       "precision": round((len(found) + len(gaps)) / max(1, len(found) + len(extra) - len(fpi)), 2),
                       "recall": f"{len(found)}/{len(comps)}", "outside_key": cats, "cost": round(cost, 4),
                       "cost_per_key_account": round(cost / len(found), 4) if found else None,
                       "found": sorted(found), "not_in_key": sorted(extra.values(), key=lambda v: v["company"])}
    # union across all runs
    allf = set().union(*[set(v["found"]) for v in out.values()]) if out else set()
    out["_union"] = {"in_key": len(allf), "of": len(comps), "never_found": sorted({c["company"] for c in comps} - allf)}
    (RESULTS / "score.json").write_text(json.dumps(out, indent=1) + "\n")
    for k, v in out.items():
        print(k, {x: v[x] for x in v if x not in ("found", "not_in_key", "never_found")}, file=sys.stderr)


STEPS = {"key": key, "webset": webset, "monitor": monitor, "score": score, "cleanup": cleanup}

if __name__ == "__main__":
    a = sys.argv[1:]
    if not a:
        print(__doc__); sys.exit(2)
    RESULTS.mkdir(exist_ok=True)
    if a[0] == "search":
        search(a[1] if len(a) > 1 else "run1")
    elif a[0] == "agent":
        for e in a[1:]:
            agent(e)
    elif a[0] in STEPS:
        STEPS[a[0]]()
    else:
        print(__doc__); sys.exit(2)
    print(f"spent ${spent():.4f} of ${CAP:.2f}", file=sys.stderr)

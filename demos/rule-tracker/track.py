"""Demo 4: rule tracker for four US financial regulators (#51).

    python3 demos/rule-tracker/track.py key                 # free: answer key from the Federal Register API
    python3 demos/rule-tracker/track.py search [tag]        # A: /search + structured summaries, 4 agencies x 2 domains
    python3 demos/rule-tracker/track.py agent low|medium    # B: one Agent run for all four agencies
    python3 demos/rule-tracker/track.py monitor             # one search monitor, triggered once, deleted
    python3 demos/rule-tracker/track.py score               # recall, dates, open-comment verdicts

Stores document numbers, dates and URLs. Federal Register URLs are cut to the short form
(federalregister.gov/d/<number>) because some slugs carry a petitioner's name. No page text.

데모 4: 미국 금융 규제기관 4곳의 규칙 추적. 문서 번호, 날짜, URL 만 저장한다. 연방관보 URL 은
청원인 이름이 들어가는 경우가 있어 짧은 형태(/d/<번호>)로 줄인다. 페이지 본문은 저장하지 않는다.
"""
from __future__ import annotations

import csv
import json
import re
import sys
import time
import urllib.parse
import urllib.request
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from exa_lab import Lab  # noqa: E402

RESULTS = HERE / "results"
CAP = 0.65  # dollars of Exa for #51, approved 2026-12-19
SINCE, UNTIL = "2026-09-19", "2026-12-19"
TODAY = UNTIL  # "still open" means a comment deadline on or after this day
AGENCIES = {  # Federal Register slug -> (short name, full name, own domain)
    "securities-and-exchange-commission": ("SEC", "Securities and Exchange Commission", "sec.gov"),
    "commodity-futures-trading-commission": ("CFTC", "Commodity Futures Trading Commission", "cftc.gov"),
    "consumer-financial-protection-bureau": ("CFPB", "Consumer Financial Protection Bureau", "consumerfinance.gov"),
    "federal-trade-commission": ("FTC", "Federal Trade Commission", "ftc.gov"),
}
FR_API = "https://www.federalregister.gov/api/v1"
# The API's effective_on is empty for this final rule; the document's text says the amendments are
# effective February 4, 2027 (checked 2026-12-19 in its body_html_url). 본문으로 확인한 정정.
KEY_FIX = {"2026-22741": {"effective": "2027-02-04"}}
HOOK = {"url": "https://exa.litkhai.dev/webhooks/exa-monitor", "events": ["monitor.run.completed"]}
DOCNUM = re.compile(r"\b(20\d{2}-\d{5})\b")
FRURL = re.compile(r"federalregister\.gov/(?:documents/\d{4}/\d{2}/\d{2}|d)/(20\d{2}-\d{5})")
CITE = re.compile(r"\b(\d{2,3})\s*FR\s*(\d{3,6})\b")

SUMMARY_SCHEMA = {"type": "object", "properties": {
    "document_number": {"type": "string", "description": "Federal Register document number, like 2026-12345"},
    "fr_citation": {"type": "string", "description": "Federal Register citation, like 91 FR 12345"},
    "agency": {"type": "string"},
    "document_type": {"type": "string", "description": "final rule, proposed rule, or other"},
    "effective_date": {"type": "string", "description": "date the rule takes effect, or none"},
    "comment_deadline": {"type": "string", "description": "date comments are due, or none"}}}

AGENT_SCHEMA = {"type": "object", "properties": {"documents": {"type": "array", "items": {
    "type": "object", "properties": {
        "agency": {"type": "string"}, "document_number": {"type": "string"},
        "document_type": {"type": "string", "description": "final rule or proposed rule"},
        "publication_date": {"type": "string"}, "effective_date": {"type": "string"},
        "comment_deadline": {"type": "string"}, "comment_period_open": {"type": "boolean"},
        "source_url": {"type": "string"}},
    "required": ["agency", "document_number", "document_type", "publication_date", "comment_period_open",
                 "source_url"]}}},
    "required": ["documents"]}
AGENT_TASK = (
    "We track four US financial regulators: " + ", ".join(f"{v[1]} ({v[0]})" for v in AGENCIES.values()) +
    f". List every final rule and proposed rule these agencies published in the Federal Register between {SINCE} "
    f"and {UNTIL}. For each give the agency, the Federal Register document number (like 2026-12345), whether it "
    "is a final or proposed rule, the publication date, the effective date ('none' if not set), the comment "
    f"deadline ('none' if not set), whether the comment period is still open on {TODAY}, and the federalregister.gov "
    "URL.")


# ---------------------------------------------------------------- helpers

def norm_date(s) -> str:
    """'December 1, 2026', '2026-12-01', '12/01/2026' -> '2026-12-01'; anything else -> 'none'."""
    s = str(s or "").strip()
    m = re.search(r"(20\d{2})-(\d{2})-(\d{2})", s)
    if m:
        return m.group(0)
    for pat, fmt in ((r"[A-Z][a-z]+\.? \d{1,2}, 20\d{2}", "%B %d, %Y"), (r"\d{1,2}/\d{1,2}/20\d{2}", "%m/%d/%Y")):
        m = re.search(pat, s)
        if m:
            t = m.group(0).replace(".", "")
            for f in (fmt, "%b %d, %Y"):
                try:
                    return datetime.strptime(t, f).strftime("%Y-%m-%d")
                except ValueError:
                    pass
    return "none"


def short_url(u: str) -> str:
    m = FRURL.search(u or "")
    return f"https://www.federalregister.gov/d/{m.group(1)}" if m else (u or "")


def fr(path: str, params: list) -> dict:
    url = f"{FR_API}/{path}?" + urllib.parse.urlencode(params)
    with urllib.request.urlopen(url, timeout=30) as r:
        return json.load(r)


def spent() -> float:
    f = ROOT / "results" / "ledger.csv"
    return sum(float(r["cost"] or 0) for r in csv.DictReader(f.open())
               if r["track"] == "demos" and r["lab"].startswith("rule-tracker"))


def guard():
    if spent() >= CAP:
        sys.exit(f"cap reached: ${spent():.4f} >= ${CAP:.2f} for #51")


def new_lab(name: str) -> Lab:
    lab = Lab("demos", f"rule-tracker-{name}")
    lab.out = RESULTS / f"{name}.json"
    return lab


# ---------------------------------------------------------------- steps

FIELDS = ["document_number", "citation", "type", "agencies", "publication_date", "effective_on", "comments_close_on"]


def key():
    """The answer key: the Federal Register API (free, no key). 정답표: 연방관보 API(무료)."""
    params = [("per_page", "200")] + [("fields[]", f) for f in FIELDS] + \
             [("conditions[agencies][]", a) for a in AGENCIES] + \
             [("conditions[type][]", t) for t in ("RULE", "PRORULE")] + \
             [("conditions[publication_date][gte]", SINCE), ("conditions[publication_date][lte]", UNTIL)]
    d = fr("documents.json", params)
    rows = []
    for x in d["results"]:
        tracked = [AGENCIES[a["slug"]][0] for a in x["agencies"] if a.get("slug") in AGENCIES]
        close = x.get("comments_close_on")
        rows.append({"document_number": x["document_number"], "citation": x.get("citation"),
                     "type": {"Rule": "final", "Proposed Rule": "proposed"}.get(x["type"], x["type"]),
                     "agencies": tracked, "published": x["publication_date"],
                     "effective": x.get("effective_on") or "none", "comment_deadline": close or "none",
                     "open": bool(close and close >= TODAY), "url": f"https://www.federalregister.gov/d/{x['document_number']}"})
    for r in rows:
        r.update(KEY_FIX.get(r["document_number"], {}))
    rows.sort(key=lambda r: (r["published"], r["document_number"]))
    doc = {"source": f"Federal Register API ({FR_API}/documents.json), read " + time.strftime("%Y-%m-%d"),
           "window": [SINCE, UNTIL], "today": TODAY, "count_reported": d["count"], "documents": rows,
           "per_agency": {v[0]: sum(1 for r in rows if v[0] in r["agencies"]) for v in AGENCIES.values()},
           "by_type": {t: sum(1 for r in rows if r["type"] == t) for t in ("final", "proposed")},
           "with_effective": sum(1 for r in rows if r["effective"] != "none"),
           "with_deadline": sum(1 for r in rows if r["comment_deadline"] != "none"),
           "open": sum(1 for r in rows if r["open"])}
    assert d["count"] == len(rows), (d["count"], len(rows))
    RESULTS.mkdir(exist_ok=True)
    (RESULTS / "key.json").write_text(json.dumps(doc, indent=1) + "\n")
    print(f"key: {len(rows)} {doc['by_type']} {doc['per_agency']}, open {doc['open']}", file=sys.stderr)


def ids_in(*texts) -> tuple[set, set]:
    nums, cites = set(), set()
    for t in texts:
        t = str(t or "")
        nums |= set(FRURL.findall(t)) | set(DOCNUM.findall(t))
        cites |= {f"{a} FR {b}" for a, b in CITE.findall(t)}
    return nums, cites


def search(tag: str = "run1"):
    lab = new_lab(f"search-{tag}")
    rows = []
    for slug, (short, name, own) in AGENCIES.items():
        for dom in ("federalregister.gov", own):
            guard()
            body = {"query": f"{name} final rule or proposed rule published in the Federal Register",
                    "numResults": 10, "includeDomains": [dom], "startPublishedDate": f"{SINCE}T00:00:00.000Z",
                    "contents": {"summary": {"query": f"The {short} rulemaking document on this page",
                                             "schema": SUMMARY_SCHEMA}}}
            s, r, _ = lab.call("POST", "/search", body, label=f"{short} @ {dom}")
            for x in (r or {}).get("results") or []:
                try:
                    sm = json.loads(x.get("summary") or "{}")
                except json.JSONDecodeError:
                    sm = {}
                nums, cites = ids_in(x.get("url"), sm.get("document_number"), sm.get("fr_citation"))
                rows.append({"agency": short, "domain": dom, "url": short_url(x.get("url")),
                             "published": (x.get("publishedDate") or "")[:10], "doc_numbers": sorted(nums),
                             "citations": sorted(cites),
                             "summary": {"document_type": sm.get("document_type"),
                                         "effective_date": norm_date(sm.get("effective_date")),
                                         "comment_deadline": norm_date(sm.get("comment_deadline"))}})
    lab.notes.update(approach="A", tag=tag, rows=rows)
    lab.save()


def agent(effort: str):
    assert effort in ("low", "medium"), effort
    guard()
    tag = f"agent-{effort}-{time.strftime('%H%M%S')}"
    lab = new_lab(tag)
    t0 = time.time()
    s, r, _ = lab.call("POST", "/agent/runs", {"query": AGENT_TASK, "effort": effort, "outputSchema": AGENT_SCHEMA,
                                               "metadata": {"demo": "rule-tracker", "issue": "51"}},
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
    docs = ((out.get("structured") or {}).get("documents") or [])
    for d in docs:  # store numbers, dates, short URLs only
        d["source_url"] = short_url(d.get("source_url"))
    lab.notes.update(approach="B", effort=effort, run_status=(r or {}).get("status"),
                     wall_s=round(time.time() - t0, 1), documents=docs,
                     usage=(r or {}).get("usage"), costDollars=(r or {}).get("costDollars"))
    lab.save()


def monitor():
    guard()
    lab = new_lab("monitor")
    q = "new final rules and proposed rules in the Federal Register from the " + \
        ", ".join(v[0] for v in AGENCIES.values())
    body = {"search": {"query": q, "numResults": 10, "includeDomains": ["federalregister.gov"],
                       "contents": {"highlights": True}}, "webhook": HOOK,
            "metadata": {"demo": "rule-tracker", "issue": "51"}}
    s, m, _ = lab.call("POST", "/monitors", body, label="monitor create")
    mid = (m or {}).get("id")
    if not mid:
        lab.notes.update(status=s, error=m); lab.save(); return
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
    keyd = {k["document_number"]: k for k in json.loads((RESULTS / "key.json").read_text())["documents"]}
    urls = [short_url(x.get("url")) for x in res]
    nums = sorted({n for u in urls for n in DOCNUM.findall(u or "")})  # monitor URLs use the /api/v1/documents/ form
    lab.notes.update(query=q, trigger_status=s2, run_status=(run or {}).get("status"),
                     wall_s=round(time.time() - t0, 1), results=len(res), urls=urls,
                     in_key=[n for n in nums if n in keyd],
                     published=[(x.get("publishedDate") or "")[:10] for x in res],
                     deleted=s3, after_delete=s4,
                     note="A monitor run returns no costDollars; its price is read from the dashboard.")
    lab.save()


def why_not(num: str) -> str:
    """Why a Federal Register document A found is not in the key (free API)."""
    try:
        x = fr(f"documents/{num}.json", [("fields[]", f) for f in FIELDS])
    except Exception:
        return "number not found in the Federal Register"
    slugs = {a.get("slug") for a in x.get("agencies") or []}
    if not slugs & set(AGENCIES):
        return "another agency"
    if x["type"] not in ("Rule", "Proposed Rule"):
        return f"type {x['type']}"
    if x["publication_date"] < SINCE:
        return f"published {x['publication_date']}, before the window"
    return f"published {x['publication_date']}, after the key was read"


def score():
    keyd = json.loads((RESULTS / "key.json").read_text())
    rows = keyd["documents"]
    by_num = {k["document_number"]: k for k in rows}
    by_cite = {k["citation"]: k for k in rows if k.get("citation")}
    out = {}
    for f in sorted(RESULTS.glob("search-*.json")) + sorted(RESULTS.glob("agent-*.json")):
        n = json.loads(f.read_text())["notes"]
        claims, extra = [], {}
        if n.get("approach") == "A":
            for r in n["rows"]:
                hits = {x for x in r["doc_numbers"] if x in by_num} | \
                       {by_cite[c]["document_number"] for c in r["citations"] if c in by_cite}
                for x in r["doc_numbers"]:
                    if x not in by_num and r["domain"] == "federalregister.gov":
                        extra[x] = None
                sm = r["summary"]
                for h in hits:
                    dl = sm["comment_deadline"]
                    claims.append((by_num[h], r["domain"], sm["effective_date"], dl,
                                   dl != "none" and dl >= TODAY))  # code decides "open"; no deadline = not open
        else:
            for a in n.get("documents") or []:
                nums, cites = ids_in(a.get("document_number"), a.get("source_url"))
                h = next((by_num[x] for x in nums if x in by_num), None) or \
                    next((by_cite[c] for c in cites if c in by_cite), None)
                if h:
                    claims.append((h, "agent", norm_date(a.get("effective_date")),
                                   norm_date(a.get("comment_deadline")), a.get("comment_period_open")))
                else:
                    extra[str(a.get("document_number") or a.get("source_url") or "?")] = None
        found = {}
        for k, dom, eff, dl, op in claims:
            num = k["document_number"]
            # Effective dates are judged on final rules only: the API also fills effective_on on 11 of the
            # 28 proposed rules (mostly the publication date), which is not an effective date.
            rec = {"via": dom, "effective_ok": None if k["type"] != "final" else eff == k["effective"],
                   "deadline_ok": dl == k["comment_deadline"],
                   "open_ok": None if op is None else (op == k["open"])}
            cur = found.get(num)
            score_ = lambda v: (bool(v["effective_ok"]) + v["deadline_ok"] + bool(v["open_ok"]))  # noqa: E731
            if not cur or score_(rec) > score_(cur):
                found[num] = rec
        for x in list(extra):
            extra[x] = why_not(x) if DOCNUM.fullmatch(x) else "no document number"
        opens = {k["document_number"] for k in rows if k["open"]}
        out[f.stem] = {
            "found": len(found), "of": len(rows),
            "per_agency": {s: f"{sum(1 for x in found if s in by_num[x]['agencies'])}/{keyd['per_agency'][s]}"
                           for s in keyd["per_agency"]},
            "by_type": {t: f"{sum(1 for x in found if by_num[x]['type'] == t)}/{keyd['by_type'][t]}"
                        for t in ("final", "proposed")},
            "found_open": f"{len(opens & set(found))}/{len(opens)}",
            "via_federalregister": sum(1 for v in found.values() if v["via"] == "federalregister.gov"),
            "effective_correct_final": f"{sum(1 for v in found.values() if v['effective_ok'])}/"
                                       f"{sum(1 for v in found.values() if v['effective_ok'] is not None)}",
            "deadline_correct": sum(1 for v in found.values() if v["deadline_ok"]),
            "open_verdict_correct": sum(1 for v in found.values() if v["open_ok"] is True),
            "open_verdict_wrong": sum(1 for v in found.values() if v["open_ok"] is False),
            "open_verdict_missing": sum(1 for v in found.values() if v["open_ok"] is None),
            "not_in_key": extra, "missed": sorted(set(by_num) - set(found)), "detail": found}
    (RESULTS / "score.json").write_text(json.dumps(out, indent=1) + "\n")
    for k, v in out.items():
        print(k, {x: v[x] for x in v if x not in ("detail", "missed")}, file=sys.stderr)


STEPS = {"key": key, "monitor": monitor, "score": score}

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

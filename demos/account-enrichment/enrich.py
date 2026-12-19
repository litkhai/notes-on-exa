"""Demo 6: enrich a given account list with executive-change signals, at several batch sizes (#57).
    python3 demos/account-enrichment/enrich.py accounts        # free: 20 accounts and their answer key from SEC EDGAR
    python3 demos/account-enrichment/enrich.py run N           # Exa Agent at low, N accounts per run (20, 10, 5, 1)
    python3 demos/account-enrichment/enrich.py score           # recall, false alarms, rows lost and cost per account
The same 20 accounts go through Exa Agent with `input.data` at batch sizes 20, 10, 5 and 1. A fixed effort is a
flat price per run, so the cost per account falls as 1/N; the question is what happens to recall.
Stores company names, tickers, a canonical role (CEO, CFO, board ...), dates, and only the domain of each source
URL. No people's names, no page text.
데모 6: 주어진 계정 목록에 임원 변동 신호를 붙인다. 같은 계정 20개를 실행 하나에 20, 10, 5, 1개씩 넣어
계정당 비용이 1/N 로 줄 때 재현율이 어떻게 되는지 본다. 회사명, 티커, 표준화한 직책, 날짜, 출처 도메인만
저장한다.
"""
from __future__ import annotations

import csv
import json
import re
import sys
import time
import urllib.parse
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "demos" / "exec-change-leads"))
from exa_lab import Lab  # noqa: E402
import agent_report  # noqa: E402
import leads  # noqa: E402  (EDGAR helpers, role canon, name normaliser from Demo 5)

RESULTS = HERE / "results"
STATE = RESULTS / ".created.json"  # run ids by label, so a failed poll can resume; gitignored
CAP = 0.85  # dollars of Exa for #57 (estimate $0.68, approved 2026-12-19)
SINCE, UNTIL = leads.SINCE, leads.UNTIL
N_POS, N_NEG = 10, 10
SIZES = (20, 10, 5, 1)

SCHEMA = {"type": "object", "properties": {"accounts": {"type": "array", "items": {
    "type": "object", "properties": {
        "company": {"type": "string", "description": "the company name exactly as given in the input"},
        "ticker": {"type": "string", "description": "the ticker exactly as given in the input"},
        "verdict": {"type": "string", "enum": ["found", "none_found", "cannot_verify"],
                    "description": "found: at least one change in the window; none_found: searched and found none; "
                                   "cannot_verify: could not check"},
        "signals": {"type": "array", "items": {"type": "object", "properties": {
            "role": {"type": "string", "description": "role title only, never a person's name"},
            "change": {"type": "string", "enum": ["appointed", "departed"]},
            "date": {"type": "string", "description": "date announced, YYYY-MM-DD"},
            "source_url": {"type": "string"}},
            "required": ["role", "change", "date", "source_url"]}}},
    "required": ["company", "ticker", "verdict", "signals"]}}}, "required": ["accounts"]}

TASK = (f"For each company in the input data, find appointments or departures of executive officers or board members "
        f"announced between {SINCE} and {UNTIL}. Return exactly one row per input company, in the input order, with "
        "the company and ticker as given. For each change give the role title only (never the person's name), "
        "whether someone was appointed or departed, the date announced, and a source URL. Use verdict none_found "
        "when you searched and found no change in that window, and cannot_verify when you could not check.")


def spent() -> float:
    f = ROOT / "results" / "ledger.csv"
    return sum(float(r["cost"] or 0) for r in csv.DictReader(f.open())
               if r["track"] == "demos" and r["lab"].startswith("account-enrichment"))


def guard(next_cost: float = 0.0):
    if spent() + next_cost > CAP:
        sys.exit(f"cap: ${spent():.4f} spent + ${next_cost:.3f} next > ${CAP:.2f} for #57")


def new_lab(name: str) -> Lab:
    lab = Lab("demos", f"account-enrichment-{name}")
    lab.out = RESULTS / f"{name}.json"
    return lab


# ---------------------------------------------------------------- accounts (free)

def changes_502(cik: int) -> list[dict]:
    """8-Ks with Item 5.02 in the window, from the company's own submissions list (free)."""
    d = leads.get(leads.SUBS.format(cik))
    r = d["filings"]["recent"]
    out = []
    for form, date, items, acc in zip(r["form"], r["filingDate"], r["items"], r["accessionNumber"]):
        if form.startswith("8-K") and SINCE <= date <= UNTIL and "5.02" in (items or ""):
            out.append({"date": date, "form": form, "accession": acc})
    return out


def accounts():
    key = json.loads((ROOT / "demos" / "exec-change-leads" / "results" / "key.json").read_text())["companies"]
    in_key = {c["cik"] for c in key}
    # positives: every 6th company of Demo 5's key with a ticker, re-checked against its submissions
    cands = [c for c in key if c["tickers"]]
    pos = []
    for c in cands[::max(1, len(cands) // N_POS)]:
        f = changes_502(c["cik"])
        if f:
            pos.append({"company": c["company"], "ticker": c["tickers"][0], "cik": c["cik"], "sic": c["sic"],
                        "truth": "change", "filings": f})
        if len(pos) == N_POS:
            break
    # negatives: software companies that filed an earnings 8-K (Item 2.02) in the window but no Item 5.02
    base = {"q": '"Item 2.02"', "forms": "8-K", "dateRange": "custom", "startdt": SINCE, "enddt": UNTIL}
    seen, neg, frm = set(), [], 0
    while len(neg) < N_NEG and frm < 1000:
        d = leads.get(leads.EFTS + "?" + urllib.parse.urlencode({**base, "from": frm}))
        page = d["hits"]["hits"]
        if not page:
            break
        frm += len(page)
        for h in page:
            s = h["_source"]
            cik = int(s["ciks"][0])
            if cik in seen or cik in in_key or not set(s.get("sics") or []) & leads.SICS:
                continue
            seen.add(cik)
            m = re.match(r"(.*?)\s+\(([^)]*)\)\s+\(CIK", s["display_names"][0])
            if not m or not m.group(2).strip():
                continue
            if changes_502(cik):
                continue
            neg.append({"company": m.group(1).strip(), "ticker": m.group(2).split(",")[0].strip(), "cik": cik,
                        "sic": s["sics"][0], "truth": "no change", "filings": []})
            if len(neg) == N_NEG:
                break
    rows = pos + neg
    rows.sort(key=lambda r: leads.norm(r["company"]))  # mix positives and negatives in every batch
    doc = {"source": "SEC EDGAR full-text search and data.sec.gov submissions, read " + time.strftime("%Y-%m-%d"),
           "window": [SINCE, UNTIL],
           "truth": "change = an 8-K with Item 5.02 filed in the window; no change = none filed in the window",
           "accounts": rows}
    RESULTS.mkdir(exist_ok=True)
    (RESULTS / "accounts.json").write_text(json.dumps(doc, indent=1) + "\n")
    print(f"accounts: {len(pos)} with a change, {len(neg)} without", file=sys.stderr)


# ---------------------------------------------------------------- run (paid)

def one_run(lab: Lab, batch: list[dict], label: str) -> dict:
    data = [{"company": a["company"], "ticker": a["ticker"]} for a in batch]
    made = json.loads(STATE.read_text()) if STATE.exists() else {}
    if label in made:  # created (and charged) by an earlier attempt whose polling failed: resume, don't pay again
        rid, r, created = made[label], {}, 0.025
    else:
        s, r, _ = lab.call("POST", "/agent/runs", {"query": TASK, "effort": "low", "input": {"data": data},
                                                  "outputSchema": SCHEMA,
                                                  "metadata": {"demo": "account-enrichment", "issue": "57"}},
                           label=f"{label} create")
        rid = (r or {}).get("id")
        created = float((((r or {}).get("costDollars") or {}).get("total")) or 0)
        if not rid:
            return {"error": r, "status": s}
        made[label] = rid
        STATE.write_text(json.dumps(made, indent=1))
    t0 = time.time()
    for _ in range(225):
        if (r or {}).get("status") in ("completed", "failed", "cancelled"):
            break
        time.sleep(4)
        try:  # a status GET is free; a timed-out one is retried, not fatal (one timed out on 2026-12-19)
            _, r, _ = lab.call("GET", f"/agent/runs/{rid}", label=f"{label} poll")
        except (TimeoutError, OSError) as e:
            print(f"  {label} poll: {type(e).__name__}, retrying", file=sys.stderr)
    final = float((((r or {}).get("costDollars") or {}).get("total")) or 0)
    if final > created:
        lab.charge(round(final - created, 6), f"{label} (final costDollars minus create)")
    rep = agent_report.report(r or {})
    got = ((r or {}).get("output") or {}).get("structured") or {}
    rows = []
    for a in got.get("accounts") or []:
        rows.append({"company": a.get("company"), "ticker": a.get("ticker"), "verdict": a.get("verdict"),
                     "signals": [{"role": leads.canon_role(x.get("role")), "change": x.get("change"),
                                  "date": x.get("date"), "source": leads.host(x.get("source_url"))}
                                 for x in (a.get("signals") or [])]})
    return {"run_id": rid, "rows_sent": len(batch), "rows_back": len(rows), "wall_s": round(time.time() - t0, 1),
            "status": rep["status"], "stopReason": rep["stopReason"], "cost": final,
            "grounding_level": rep["grounding_level"], "citations": rep["citations"],
            "usage": (r or {}).get("usage"), "rows": rows}


def run(n: int):
    assert n in SIZES, n
    accts = json.loads((RESULTS / "accounts.json").read_text())["accounts"]
    batches = [accts[i:i + n] for i in range(0, len(accts), n)]
    guard(0.025 * len(batches))
    lab = new_lab(f"batch-{n:02d}")
    out = []
    for i, b in enumerate(batches):
        guard(0.025)
        out.append(one_run(lab, b, f"batch {n} run {i + 1}/{len(batches)}"))
        print(f"  batch {n} run {i + 1}/{len(batches)}: {out[-1].get('stopReason')} "
              f"{out[-1].get('rows_back')}/{out[-1].get('rows_sent')} rows ${out[-1].get('cost')}", file=sys.stderr)
    lab.notes.update(batch_size=n, runs=out)
    lab.save()


# ---------------------------------------------------------------- score (free)

def in_window(d) -> bool:
    return bool(re.match(r"\d{4}-\d{2}-\d{2}$", str(d or ""))) and SINCE <= d <= UNTIL


def score():
    accts = json.loads((RESULTS / "accounts.json").read_text())["accounts"]
    truth = {leads.norm(a["company"]): a for a in accts}
    by_tick = {a["ticker"].upper(): a for a in accts}
    table = []
    for n in SIZES:
        f = RESULTS / f"batch-{n:02d}.json"
        if not f.exists():
            continue
        d = json.loads(f.read_text())
        runs = d["notes"]["runs"]
        got = {}
        for r in runs:
            for row in r.get("rows") or []:
                a = by_tick.get(str(row.get("ticker") or "").upper()) or truth.get(leads.norm(row.get("company")))
                if a:
                    got[a["ticker"]] = row
        tp = fn = fp = tn = lost = 0
        verdicts = {}
        for a in accts:
            row = got.get(a["ticker"])
            if row is None:
                lost += 1
                if a["truth"] == "change":
                    fn += 1
                continue
            verdicts[row.get("verdict")] = verdicts.get(row.get("verdict"), 0) + 1
            hit = row.get("verdict") == "found" and any(in_window(s["date"]) for s in row["signals"])
            if a["truth"] == "change":
                tp += hit; fn += (not hit)
            else:
                fp += hit; tn += (not hit)
        cost = sum(float(r.get("cost") or 0) for r in runs)
        table.append({"batch_size": n, "runs": len(runs), "cost": round(cost, 4),
                      "cost_per_account": round(cost / len(accts), 5),
                      "recall": f"{tp}/{tp + fn}", "false_alarms": f"{fp}/{sum(1 for a in accts if a['truth'] != 'change')}",
                      "rows_lost": lost, "verdicts": verdicts,
                      "stopReasons": {s: sum(1 for r in runs if r.get("stopReason") == s)
                                      for s in {r.get("stopReason") for r in runs}},
                      "grounding": sorted({r.get("grounding_level") for r in runs}),
                      "wall_s": [r.get("wall_s") for r in runs]})
    doc = {"scored_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "spent": round(spent(), 4),
           "truth": "an 8-K with Item 5.02 filed in the window (SEC EDGAR)", "by_batch_size": table}
    (RESULTS / "score.json").write_text(json.dumps(doc, indent=1) + "\n")
    for t in table:
        print(t, file=sys.stderr)


if __name__ == "__main__":
    a = sys.argv[1:] or ["?"]
    if a[0] == "accounts":
        accounts()
    elif a[0] == "run" and len(a) > 1:
        run(int(a[1]))
    elif a[0] == "score":
        score()
    else:
        sys.exit(__doc__)

"""Compare this repository's ledger with what Exa itself counted, through the Admin API (beta).

Read only: GET /admin/usage and GET /admin/costs, nothing else. Needs EXA_ADMIN_API_KEY in .env, an admin key
with Usage: Read and Billing: Read. The regular key is used once, to see how the Admin API refuses it.
Actor IDs, key names and the balance are never saved: actors become "api_key 1", "user 1".

Usage: python3 setup/admin_usage.py START END [--save]     dates inclusive, Pacific calendar days
       python3 setup/admin_usage.py 2026-12-14 2026-12-24

Prints only. --save also writes setup/results/admin-usage.json and the ledger, which are public: use it only
for dates whose whole usage may be published.

Admin API(beta)로 이 저장소의 장부와 Exa 의 집계를 비교한다. 조회만 한다(GET /admin/usage, /admin/costs).
.env 의 EXA_ADMIN_API_KEY(Usage: Read, Billing: Read)가 필요하다. 행위자 ID, 키 이름, 잔액은 저장하지 않는다.
기본은 화면 출력만 한다. --save 를 붙이면 공개되는 결과 파일과 장부에도 쓰므로, 사용량 전체를 공개해도 되는 기간에만 쓴다.
"""
from __future__ import annotations

import collections
import csv
import datetime as dt
import os
import re
import sys
import time
import urllib.parse
from pathlib import Path
from zoneinfo import ZoneInfo

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import exa_lab  # noqa: E402

BETA = "admin-api-2026-12-09"
PACIFIC = ZoneInfo("America/Los_Angeles")
POLLS, WAIT = 6, 5  # a 202 means "still being computed"


def fetch(lab, key: str, what: str, start: str, end: str, group: list[str], label: str) -> list[dict]:
    """Every page of one report. Stops the lab on any answer that is not 200 or 202."""
    rows, cursor = [], None
    while True:
        q = [("startDate", start), ("endDate", end)] + [("groupBy", g) for g in group]
        if cursor:
            q.append(("cursor", cursor))
        for _ in range(POLLS):
            status, body, _ms = lab.call("GET", f"/admin/{what}?{urllib.parse.urlencode(q)}", label=label,
                                         headers={"x-api-key": key, "Exa-Beta": BETA})
            if status != 202:
                break
            time.sleep(WAIT)
        if status != 200:
            code = ((body or {}).get("error") or {}).get("code") if isinstance(body, dict) else None
            sys.exit(f"{label}: HTTP {status} {code or ''}")
        rows += body["data"]
        if not body["hasMore"]:
            return rows
        cursor = body["nextCursor"]


def product_of(row: dict) -> str:
    """Ledger row to the product the Admin API files it under. Hand-entered rows are matched on their label.
    Websets and Slack go to "agent", because that is where this team's costs for them appeared."""
    path, label = row["path"], row["label"].lower()
    for prefix, name in (("/agent", "agent"), ("/search", "search"), ("/findSimilar", "search"),
                         ("/contents", "contents"), ("/answer", "answer"), ("/chat/completions", "answer")):
        if path.startswith(prefix):
            return name
    if row["track"] == "websets" or re.search(r"webset|searches \(nested|slack|browse o|charge \(final", label):
        return "agent"
    if "collection run" in label:
        return "several"  # one row for a whole API-client collection
    for pattern, name in ((r"contents, text|/contents|playground contents|pages at", "contents"),
                          (r"answer|stream=true \[(fact|recent|compare)", "answer"),
                          (r"search|monitor|langchain|llamaindex|stream=true|local check", "search")):
        if re.search(pattern, label):
            return name
    return "unmatched"


def ledger_days(start: str, end: str) -> tuple[dict, dict]:
    days, products = collections.Counter(), collections.Counter()
    with exa_lab.LEDGER.open() as f:
        for r in csv.DictReader(f):
            cost = float(r["cost"] or 0)
            at = dt.datetime.strptime(r["utc"], "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=dt.timezone.utc)
            day = at.astimezone(PACIFIC).date().isoformat()
            if cost and start <= day <= end:
                days[day] += cost
                products[product_of(r)] += cost
    return days, products


def money(counter: dict) -> dict:
    return {k: round(v, 4) for k, v in sorted(counter.items())}


def main() -> int:
    save = "--save" in sys.argv[1:]
    args = [a for a in sys.argv[1:] if a != "--save"]
    if len(args) != 2 or not all(re.fullmatch(r"\d{4}-\d{2}-\d{2}", a) for a in args):
        sys.exit(__doc__)
    start, end = args
    key = os.environ.get("EXA_ADMIN_API_KEY", "")
    if not key:
        sys.exit("EXA_ADMIN_API_KEY is not set (.env)")
    ours, our_products = ledger_days(start, end)  # before this lab adds its own rows

    lab = exa_lab.Lab("setup", "admin-usage")
    if not save:
        lab.ledger = Path(os.devnull)  # these calls are free, so the ledger loses nothing
    status, body, _ = lab.call("GET", f"/admin/costs?startDate={start}&endDate={end}", label="regular key, refused",
                               headers={"Exa-Beta": BETA}, expect_error=True)
    refusal = {"status": status, "code": ((body or {}).get("error") or {}).get("code")}

    costs = fetch(lab, key, "costs", start, end, ["product", "actor"], "costs by product and actor")
    usage = fetch(lab, key, "usage", start, end, ["product"], "requests by product")

    daily = collections.defaultdict(collections.Counter)
    theirs, products, actors, names = (collections.Counter(), collections.Counter(), collections.Counter(), {})
    for r in costs:
        amount = float(r["amountDollars"])
        day = r["startTime"][:10]
        theirs[day] += amount
        daily[day][r["product"]] += amount
        products[r["product"]] += amount
        a = r["actor"]
        if a is None:
            who = "no actor"
        else:  # numbered in order of appearance, so no ID reaches the result file
            n = sum(1 for t, _ in names if t == a["type"]) + 1
            who = names.setdefault((a["type"], a["id"]), f"{a['type']} {n}")
        actors[who] += amount
    counts, daily_counts = collections.Counter(), collections.defaultdict(collections.Counter)
    for r in usage:
        counts[r["product"]] += r["count"]
        daily_counts[r["startTime"][:10]][r["product"]] += r["count"]

    lab.notes = {
        "window_pacific": [start, end],
        "regular_key": refusal,
        "total": {"exa": round(sum(theirs.values()), 4), "ledger": round(sum(ours.values()), 4)},
        "by_day": {d: {"exa": round(theirs[d], 4), "ledger": round(ours[d], 4),
                       "exa_products": money(daily[d]), "exa_requests": dict(sorted(daily_counts[d].items()))}
                   for d in sorted({*theirs, *ours}) if theirs[d] or ours[d]},
        "exa_by_product": money(products), "ledger_by_product": money(our_products),
        "exa_by_actor": money(actors), "exa_requests_by_product": dict(sorted(counts.items())),
    }
    if save:
        lab.save()
    t = lab.notes["total"]
    print(f"Exa ${t['exa']:.4f}  ledger ${t['ledger']:.4f}  difference ${t['exa'] - t['ledger']:+.4f}")
    for d, v in lab.notes["by_day"].items():
        print(f"  {d}  Exa ${v['exa']:.4f}  ledger ${v['ledger']:.4f}  {v['exa'] - v['ledger']:+.4f}")
    for title, field in (("by product", "exa_by_product"), ("by actor", "exa_by_actor")):
        print(f"Exa {title}: " + (", ".join(f"{k} ${v:.4f}" for k, v in lab.notes[field].items()) or "nothing"))
    if not save:
        print("Nothing saved. Add --save to write the public result file and ledger.")
    return 0


if __name__ == "__main__":
    sys.exit(main())

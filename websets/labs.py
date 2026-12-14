"""Websets track labs 01-02, 04. Usage: python3 websets/labs.py 01 [02 04] | all

Websets 트랙 실습. 사용법: python3 websets/labs.py 01 [02 04] | all
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
from exa_lab import Lab  # noqa: E402

# Websets has its own server in the OpenAPI spec. OpenAPI 스펙상 Websets 는 서버 주소가 따로 있다.
WS = "https://api.exa.ai/websets"
QUERY = "Companies that sell a web search API built for AI agents or LLM applications"


def lab01():
    lab = Lab("websets", "01-preview")
    s, r, ms = lab.call("POST", WS + "/v0/websets/preview", {"search": {"query": QUERY, "count": 5}}, label="preview")
    lab.notes.update(status=s, client_ms=round(ms), keys=sorted((r or {}).keys()),
                     search=(r or {}).get("search"), enrichments=(r or {}).get("enrichments"),
                     items=len((r or {}).get("items") or []),
                     error={k: r.get(k) for k in ("error", "tag") if r and k in r} if s >= 400 else None)
    lab.save()


def lab02():
    lab = Lab("websets", "02-small-webset")
    t0 = time.time()
    s, w, _ = lab.call("POST", WS + "/v0/websets", {
        "title": "notes-on-exa lab 02",
        "search": {"query": QUERY, "count": 5,
                   "criteria": [{"description": "Sells a web search API that developers call from code"}]},
        "enrichments": [{"description": "City of the company's headquarters", "format": "text"}]},
        label="create webset")
    wid = (w or {}).get("id")
    if not wid:
        lab.notes["error"] = w; lab.save(); return
    for i in range(120):
        time.sleep(10)
        s, w, _ = lab.call("GET", WS + f"/v0/websets/{wid}", label=f"poll #{i}")
        if (w or {}).get("status") == "idle":
            break
    wall = time.time() - t0
    s, items, _ = lab.call("GET", WS + f"/v0/websets/{wid}/items?limit=20", label="items")
    rows = []
    for it in (items or {}).get("data") or []:
        p = it.get("properties") or {}
        comp = p.get("company") or {}
        rows.append({"name": comp.get("name") or p.get("description", "")[:60], "url": p.get("url"),
                     "criteria": [e.get("satisfied") for e in it.get("evaluations") or []],
                     "enrichment": [(e.get("result") or [None])[0] if isinstance(e.get("result"), list) else e.get("result")
                                    for e in it.get("enrichments") or []]})
    searches = (w or {}).get("searches") or []
    lab.notes.update(webset_status=(w or {}).get("status"), wall_s=round(wall), items=rows,
                     search_progress=[x.get("progress") for x in searches],
                     search_cost=[x.get("costDollars") for x in searches],
                     enrichment_status=[e.get("status") for e in (w or {}).get("enrichments") or []],
                     webset_keys=sorted((w or {}).keys()), webset_id_prefix=wid[:10])
    total = sum(((x.get("costDollars") or {}).get("total") or 0) for x in searches)
    if total:
        lab.charge(total, "webset searches (nested costDollars)")
    s, _, _ = lab.call("DELETE", WS + f"/v0/websets/{wid}", label="delete webset")
    lab.notes["deleted"] = s
    lab.save()


LABS = {"01": lab01, "02": lab02}

if __name__ == "__main__":
    picks = list(LABS) if sys.argv[1:] == ["all"] else sys.argv[1:]
    for k in picks:
        print(f"websets {k}", file=sys.stderr)
        LABS[k]()

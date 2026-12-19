"""Measure Websets options one at a time (#34).

    python3 options/websets_labs.py baseline entity criteria recall enrich searches scope preview imports webhooks monitors limits
    python3 options/websets_labs.py cleanup     # delete everything this script created, then check 404

Small Websets (2-3 items) built on Agent lab 02's query, each read back when idle and deleted.
Search costs come from the nested costDollars of each search; any other costDollars found in
the Webset is recorded too. Only resources created here are touched: their ids are kept in STATE
until deleted. Calls stop when this issue's spend reaches CAP.

Agent 실습 02 의 질의로 작은 Webset(2-3개)을 만들고, idle 이 되면 읽은 뒤 지운다. 여기서
만든 자원만 건드린다. 이 이슈(#34)의 지출이 CAP 에 닿으면 멈춘다.
"""
from __future__ import annotations

import json
import sys
import time
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from labs import RESULTS, issue_spent  # noqa: E402
from labs import Lab, now  # noqa: E402

WS = "https://api.exa.ai/websets"
CAP = 1.00  # dollars for the Websets options issue (#34), approved 2026-12-19
STATE = RESULTS / ".websets-created.json"
QUERY = "Companies that sell a web search API built for AI agents or LLM applications"
CRIT = [{"description": "Sells a web search API that developers call from code"}]
HOOK_URL = "https://exa.litkhai.dev/webhooks/exa-websets"
EVENTS = ["webset.created", "webset.deleted", "webset.paused", "webset.idle", "webset.search.created",
          "webset.search.canceled", "webset.search.completed", "webset.search.updated", "import.created",
          "import.completed", "webset.item.created", "webset.item.enriched", "monitor.created", "monitor.updated",
          "monitor.deleted", "monitor.run.created", "monitor.run.completed", "webset.export.created",
          "webset.export.completed"]


def state() -> dict:
    return json.loads(STATE.read_text()) if STATE.exists() else {}


def remember(kind: str, rid: str):
    s = state()
    s.setdefault(kind, [])
    if rid not in s[kind]:
        s[kind].append(rid)
    STATE.write_text(json.dumps(s, indent=1))


def forget(kind: str, rid: str):
    s = state()
    s[kind] = [x for x in s.get(kind, []) if x != rid]
    STATE.write_text(json.dumps({k: v for k, v in s.items() if v}, indent=1))


def find_costs(obj, path="") -> list:
    """Every costDollars in a nested object, with where it was. 중첩 객체의 모든 costDollars."""
    out = []
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k == "costDollars" and v:
                out.append({"at": path or "/", "costDollars": v})
            else:
                out += find_costs(v, f"{path}/{k}")
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            out += find_costs(v, f"{path}[{i}]")
    return out


def item_row(it: dict) -> dict:
    p = it.get("properties") or {}
    kind = p.get("type")
    ent = p.get(kind) if isinstance(p.get(kind), dict) else {}
    person = kind == "person"  # people's names are not stored / 사람 이름은 저장하지 않는다
    return {"type": kind, "name": "(person, not stored)" if person else
            ent.get("name") or ent.get("title") or (p.get("description") or "")[:60],
            "url": None if person else p.get("url"),
            "criteria": [e.get("satisfied") for e in it.get("evaluations") or []],
            "enrichments": [{"format": e.get("format"), "status": e.get("status"),
                             "filled": bool(e.get("result")),
                             "result_chars": len(json.dumps(e.get("result"))) if e.get("result") else 0}
                            for e in it.get("enrichments") or []],
            "property_keys": sorted(p)}


class Group:
    def __init__(self, name: str):
        self.lab = Lab("options", f"websets-{name}")
        self.rows: list[dict] = []
        self.measured: set[tuple[str, str]] = set()

    def cap(self):
        if issue_spent("websets") >= CAP:
            self.save()
            sys.exit(f"cap reached: ${issue_spent('websets'):.4f} >= ${CAP:.2f} for #34")

    def err(self, r) -> dict:
        return {k: str(r.get(k))[:400] for k in ("error", "tag", "message", "code", "details") if isinstance(r, dict) and k in r}

    def wait(self, wid: str, label: str, limit: int = 90) -> dict:
        w = {}
        for _ in range(limit):
            time.sleep(10)
            _, w, _ = self.lab.call("GET", WS + f"/v0/websets/{wid}", label=f"{label} poll")
            if (w or {}).get("status") == "idle":
                break
        return w or {}

    def read(self, wid: str, label: str, t0: float, charged: float = 0.0) -> dict:
        w = self.wait(wid, label)
        _, items, _ = self.lab.call("GET", WS + f"/v0/websets/{wid}/items?limit=50", label=f"{label} items")
        searches = w.get("searches") or []
        total = sum(((x.get("costDollars") or {}).get("total") or 0) for x in searches)
        if total > charged:
            self.lab.charge(round(total - charged, 6), f"{label} searches (nested costDollars)")
        return {"webset_status": w.get("status"), "wall_s": round(time.time() - t0),
                "items": [item_row(it) for it in (items or {}).get("data") or []],
                "searches": [{"status": x.get("status"), "query": (x.get("query") or "")[:80],
                              "entity": (x.get("entity") or {}).get("type"), "count": x.get("count"),
                              "behavior": x.get("behavior"), "recall": x.get("recall"),
                              "progress": x.get("progress"), "costDollars": x.get("costDollars"),
                              "criteria": [c.get("description") for c in x.get("criteria") or []]} for x in searches],
                "enrichments": [{"format": e.get("format"), "status": e.get("status"),
                                 "options": len(e.get("options") or [])} for e in w.get("enrichments") or []],
                "all_costs": find_costs(w), "searches_total": round(total, 6), "webset_keys": sorted(w)}

    def delete(self, kind: str, path: str, rid: str, label: str) -> dict:
        s, _, _ = self.lab.call("DELETE", WS + path, label=f"{label} delete", expect_error=True)
        time.sleep(2)
        s2, _, _ = self.lab.call("GET", WS + path, label=f"{label} check deleted", expect_error=True)
        if s2 == 404:
            forget(kind, rid)
        return {"deleted": s, "after_delete": s2}

    def webset(self, option: str, value, body: dict, *, expect_error: bool = False, keep: bool = False,
               note: str = "") -> dict:
        self.cap()
        label = f"{option}={json.dumps(value, ensure_ascii=False)[:40]}"
        t0 = time.time()
        s, w, ms = self.lab.call("POST", WS + "/v0/websets", body, label=f"{label} create", expect_error=expect_error)
        row = {"option": option, "value": value, "endpoint": "/v0/websets", "status": s}
        wid = (w or {}).get("id") if isinstance(w, dict) else None
        if not wid:
            row["error"] = self.err(w)
        else:
            remember("websets", wid)
            row.update(self.read(wid, label, t0), webset_id=wid)
            if not keep:
                row.update(self.delete("websets", f"/v0/websets/{wid}", wid, label))
        if note:
            row["note"] = note
        self.rows.append(row)
        self.measured.add(("/v0/websets", option))
        return row

    def search(self, wid: str, option: str, value, body: dict, *, expect_error: bool = False, charged: float = 0.0) -> dict:
        self.cap()
        label = f"{option}={json.dumps(value, ensure_ascii=False)[:40]}"
        t0 = time.time()
        s, r, _ = self.lab.call("POST", WS + f"/v0/websets/{wid}/searches", body, label=f"{label} search",
                                expect_error=expect_error)
        row = {"option": option, "value": value, "endpoint": "/v0/websets/{webset}/searches", "status": s}
        if s >= 400:
            row["error"] = self.err(r)
        else:
            row.update(self.read(wid, label, t0, charged=charged))
        self.rows.append(row)
        self.measured.add(("/v0/websets/{webset}/searches", option))
        return row

    def plain(self, method: str, path: str, option: str, value, body: dict | None, endpoint: str, *,
              expect_error: bool = False) -> tuple:
        label = f"{option}={json.dumps(value, ensure_ascii=False)[:40]}"
        s, r, ms = self.lab.call(method, WS + path, body, label=label, expect_error=expect_error)
        row = {"option": option, "value": value, "endpoint": endpoint, "status": s, "client_ms": round(ms)}
        if s >= 400:
            row["error"] = self.err(r)
        elif expect_error and isinstance(r, dict) and r.get("id"):
            # Expected a 400 but got a resource: delete it now. 400 을 예상했는데 생성됨: 바로 지운다.
            kind = endpoint.split("/")[2]
            remember(kind, r["id"])
            row["unexpectedly_created"] = True
            row.update(self.delete(kind, f"/v0/{kind}/{r['id']}", r["id"], label))
        self.rows.append(row)
        self.measured.add((endpoint, option))
        return row, r

    def save(self):
        self.lab.notes.update(query=QUERY, rows=self.rows,
                              measured=[{"endpoint": e, "option": o} for e, o in sorted(self.measured) if o != "(unknown)"])
        self.lab.out = RESULTS / f"{self.lab.name}.json"
        self.lab.save()


def base(count: int = 2, **kw) -> dict:
    return {"search": {"query": QUERY, "count": count, "criteria": CRIT, **kw}}


def g_baseline():
    g = Group("baseline")
    for i in (1, 2):
        g.webset("search", f"run {i}", base())
    g.save()


def g_entity():
    g = Group("entity")
    cases = [
        ("person", "Founders of companies that sell a web search API for AI agents", "a founder"),
        ("article", "Articles comparing web search APIs for AI agents", "an article"),
        ("research_paper", "Research papers on web retrieval for LLM agents", "a research paper"),
        ("custom", "Open-source LLM inference engines", "an open-source LLM inference engine"),
    ]
    for t, q, desc in cases:
        ent = {"type": t, **({"description": desc} if desc else {})}
        g.webset("search.entity.type", t, {"search": {"query": q, "count": 2, "entity": ent}})
    g.save()


def g_criteria():
    g = Group("criteria")
    g.webset("search.criteria", "none", {"search": {"query": QUERY, "count": 2}})
    five = CRIT + [{"description": d} for d in (
        "Has public API documentation", "Offers a free tier or free credits", "Is headquartered in the United States",
        "Was founded after 2015")]
    g.webset("search.criteria", "five", {"search": {"query": QUERY, "count": 2, "criteria": five}})
    g.save()


def g_recall():
    g = Group("recall")
    g.webset("search.recall", True, base(recall=True))
    g.webset("search.maxPeoplePerCompany", 1, {"search": {
        "query": "Engineers at companies that sell a web search API for AI agents", "count": 3,
        "entity": {"type": "person", "description": "an engineer"}, "maxPeoplePerCompany": 1}})
    g.save()


def g_enrich():
    g = Group("enrich")
    enr = [{"description": "City of the company's headquarters", "format": "text"},
           {"description": "Date the company was founded", "format": "date"},
           {"description": "Number of employees", "format": "number"},
           {"description": "Main pricing model", "format": "options",
            "options": [{"label": "usage-based"}, {"label": "subscription"}, {"label": "free"}]},
           {"description": "URL of the company's API documentation", "format": "url"}]
    g.webset("enrichments", "text, date, number, options, url", {**base(), "enrichments": enr})
    g.save()


def g_searches():
    """append, override and exclude on one Webset. 한 Webset 에서 append, override, exclude."""
    g = Group("searches")
    first = g.webset("search", "base for searches", base(), keep=True)
    wid = first.get("webset_id")
    if not wid:
        g.save(); return
    charged = first.get("searches_total") or 0
    for beh in ("append", "override"):
        r = g.search(wid, "behavior", beh, {"query": QUERY, "count": 2, "criteria": CRIT, "behavior": beh}, charged=charged)
        charged = r.get("searches_total") or charged
    other = g.webset("search", "a second Webset to exclude", base(), keep=True)
    oid = other.get("webset_id")
    if oid:
        g.search(wid, "exclude", "the second Webset", {"query": QUERY, "count": 2, "criteria": CRIT, "behavior": "append",
                                                        "exclude": [{"source": "webset", "id": oid}]}, charged=charged)
        g.rows[-1]["excluded_names"] = [i["name"] for i in other.get("items") or []]
        g.rows[-1].update({f"exclude_{k}": v for k, v in g.delete("websets", f"/v0/websets/{oid}", oid, "second webset").items()})
    g.rows.append({"option": "cleanup", "value": "searches webset",
                   **g.delete("websets", f"/v0/websets/{wid}", wid, "searches webset")})
    g.save()


def g_scope():
    g = Group("scope")
    first = g.webset("search", "companies to scope", base(), keep=True)
    wid = first.get("webset_id")
    if wid:
        g.search(wid, "scope[].relationship", "founders, limit 1", {
            "query": "Founders of these companies", "count": 2, "entity": {"type": "person", "description": "a founder"}, "behavior": "append",
            "scope": [{"source": "webset", "id": wid, "relationship": {"definition": "founder of", "limit": 1}}]},
            charged=first.get("searches_total") or 0)
        g.rows[-1]["scoped_companies"] = [i["name"] for i in first.get("items") or []]
        g.rows.append({"option": "cleanup", "value": "scope webset",
                       **g.delete("websets", f"/v0/websets/{wid}", wid, "scope webset")})
    g.save()


def g_preview():
    g = Group("preview")
    for t in ("company", "person", "article", "research_paper"):
        row, r = g.plain("POST", "/v0/websets/preview", "search.entity.type", t,
                         {"search": {"query": QUERY, "count": 3, "entity": {"type": t, "description": f"a {t.replace('_', ' ')}"}}},
                         "/v0/websets/preview")
        if isinstance(r, dict) and row["status"] < 400:
            row.update(keys=sorted(r), detected=(r.get("search") or {}).get("entity"),
                       criteria=[c.get("description") for c in (r.get("search") or {}).get("criteria") or []],
                       enrichments=len(r.get("enrichments") or []), items=len(r.get("items") or []),
                       costs=find_costs(r))
    row, r = g.plain("POST", "/v0/websets/preview", "search.entity", "left out", {"search": {"query": QUERY}},
                     "/v0/websets/preview")
    if isinstance(r, dict) and row["status"] < 400:
        row.update(detected=(r.get("search") or {}).get("entity"), items=len(r.get("items") or []))
    for c in (10, 11):
        g.plain("POST", "/v0/websets/preview", "search.count", c, {"search": {"query": QUERY, "count": c}},
                "/v0/websets/preview", expect_error=c > 10)
    g.save()


def g_imports():
    g = Group("imports")
    csv_body = "name,url\nExa,https://exa.ai\nTavily,https://tavily.com\nLinkup,https://linkup.so\n"
    row, imp = g.plain("POST", "/v0/imports", "csv.identifier", 1, {
        "title": "options lab import", "format": "csv", "entity": {"type": "company"}, "count": 3,
        "size": len(csv_body.encode()), "csv": {"identifier": 1}, "metadata": {"lab": "options"}}, "/v0/imports")
    iid = (imp or {}).get("id") if isinstance(imp, dict) else None
    if iid:
        remember("imports", iid)
        row["create_keys"] = sorted(imp)
        req = urllib.request.Request(imp["uploadUrl"], data=csv_body.encode(), method="PUT", headers={"Content-Type": "text/csv"})
        with urllib.request.urlopen(req, timeout=60) as r:
            row["upload_http"] = r.status
        for _ in range(30):
            time.sleep(5)
            _, imp, _ = g.lab.call("GET", WS + f"/v0/imports/{iid}", label="import poll")
            if (imp or {}).get("status") in ("completed", "failed", "canceled"):
                break
        row["final"] = {k: (imp or {}).get(k) for k in ("status", "count", "metadata", "failedReason")}
        row["costs"] = find_costs(imp)
        row.update(g.delete("imports", f"/v0/imports/{iid}", iid, "import"))
    g.plain("POST", "/v0/imports", "size", "50000001", {"format": "csv", "entity": {"type": "company"}, "count": 1,
            "size": 50000001}, "/v0/imports", expect_error=True)
    g.plain("POST", "/v0/imports", "format", "json", {"format": "json", "entity": {"type": "company"}, "count": 1,
            "size": 10}, "/v0/imports", expect_error=True)
    g.save()


def g_webhooks():
    g = Group("webhooks")
    for label, ev in (("one", ["webset.idle"]), ("all 19", EVENTS)):
        row, h = g.plain("POST", "/v0/webhooks", "events", label, {"url": HOOK_URL, "events": ev,
                         "metadata": {"lab": "options"}}, "/v0/webhooks")
        hid = (h or {}).get("id") if isinstance(h, dict) else None
        if hid:
            remember("webhooks", hid)
            row.update(create_keys=sorted(h), secret_returned=bool(h.get("secret")), events=len(h.get("events") or []),
                       metadata=h.get("metadata"), status_field=h.get("status"))
            _, again, _ = g.lab.call("GET", WS + f"/v0/webhooks/{hid}", label="webhook read back")
            row["read_back_has_secret"] = bool((again or {}).get("secret"))
            row.update(g.delete("webhooks", f"/v0/webhooks/{hid}", hid, "webhook"))
    g.plain("POST", "/v0/webhooks", "events", "20 (one repeated)", {"url": HOOK_URL, "events": EVENTS + ["webset.idle"]},
            "/v0/webhooks", expect_error=True)
    g.plain("POST", "/v0/webhooks", "events", "unknown event", {"url": HOOK_URL, "events": ["webset.bogus"]},
            "/v0/webhooks", expect_error=True)
    g.plain("POST", "/v0/webhooks", "url", "http", {"url": "http://exa.litkhai.dev/x", "events": ["webset.idle"]},
            "/v0/webhooks", expect_error=True)
    g.save()


def g_monitors():
    """A Websets monitor created on a Webset and deleted before it ever runs. 실행 전에 지우는 모니터."""
    g = Group("monitors")
    first = g.webset("search", "webset for a monitor", base(), keep=True)
    wid = first.get("webset_id")
    if wid:
        for tz, cron in (("Asia/Seoul", "0 9 1 1 *"), ("Etc/UTC", "bogus")):
            row, m = g.plain("POST", "/v0/monitors", "cadence", f"{cron} {tz}", {
                "websetId": wid, "cadence": {"cron": cron, "timezone": tz},
                "behavior": {"type": "search", "config": {"query": QUERY, "count": 1, "criteria": CRIT}},
                "metadata": {"lab": "options"}}, "/v0/monitors", expect_error=cron == "bogus")
            mid = (m or {}).get("id") if isinstance(m, dict) else None
            if mid:
                remember("monitors", mid)
                row.update(create_keys=sorted(m), cadence=m.get("cadence"), nextRunAt=m.get("nextRunAt"),
                           monitor_status=m.get("status"), behavior=m.get("behavior"), createdAt=m.get("createdAt"))
                row.update(g.delete("monitors", f"/v0/monitors/{mid}", mid, "ws monitor"))
        g.plain("POST", "/v0/monitors", "behavior.config.count", "left out", {
            "websetId": wid, "cadence": {"cron": "0 9 1 1 *"},
            "behavior": {"type": "search", "config": {"query": QUERY}}}, "/v0/monitors", expect_error=True)
        g.rows.append({"option": "cleanup", "value": "monitor webset",
                       **g.delete("websets", f"/v0/websets/{wid}", wid, "monitor webset")})
    g.save()


def g_limits():
    g = Group("limits")
    bad = [
        ("search.count", 0, base(count=0)),
        ("search.criteria", "6", {"search": {"query": QUERY, "count": 2, "criteria": CRIT * 6}}),
        ("enrichments[].options", "151", {**base(), "enrichments": [{"description": "x", "format": "options",
                                                                       "options": [{"label": f"o{i}"} for i in range(151)]}]}),
        ("search.entity.type", "bogus", {"search": {"query": QUERY, "count": 2, "entity": {"type": "bogus"}}}),
        ("enrichments[].format", "bogus", {**base(), "enrichments": [{"description": "x", "format": "bogus"}]}),
        ("(unknown)", "foo", {**base(), "foo": 1}),
    ]
    for opt, v, body in bad:
        g.webset(opt, v, body, expect_error=True)
    g.save()


def cleanup():
    g = Group("cleanup")
    paths = {"websets": "/v0/websets/{}", "imports": "/v0/imports/{}", "webhooks": "/v0/webhooks/{}",
             "monitors": "/v0/monitors/{}"}
    for kind, ids in state().items():
        for rid in list(ids):
            r = g.delete(kind, paths[kind].format(rid), rid, f"cleanup {kind}")
            print(f"  {kind} {rid[:16]} {r}", file=sys.stderr)
    print(f"  left: {state()}", file=sys.stderr)


GROUPS = {"baseline": g_baseline, "entity": g_entity, "criteria": g_criteria, "recall": g_recall,
          "enrich": g_enrich, "searches": g_searches, "scope": g_scope, "preview": g_preview,
          "imports": g_imports, "webhooks": g_webhooks, "monitors": g_monitors, "limits": g_limits,
          "cleanup": cleanup}


def main() -> int:
    ns = sys.argv[1:]
    if not ns or any(n not in GROUPS for n in ns):
        print(__doc__)
        return 2
    try:
        for n in ns:
            print(f"== websets {n}  (issue spend so far ${issue_spent('websets'):.4f} of ${CAP:.2f})", file=sys.stderr)
            GROUPS[n]()
    finally:
        if state():
            print(f"  still to delete: {state()}", file=sys.stderr)
    print(f"issue spend ${issue_spent('websets'):.4f}  at {now()}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())

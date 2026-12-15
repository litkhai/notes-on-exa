"""Websets track labs 01-03, 05-07. Usage: python3 websets/labs.py 01 [02 ...] | all; 07 start | collect | stop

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


KNOWN = [("Exa", "https://exa.ai"), ("Tavily", "https://tavily.com"), ("You.com", "https://you.com"),
         ("Linkup", "https://linkup.so"), ("Brave", "https://brave.com")]


def wait_idle(lab: Lab, wid: str, limit: int = 120) -> dict:
    w = None
    for i in range(limit):
        time.sleep(10)
        s, w, _ = lab.call("GET", WS + f"/v0/websets/{wid}", label="poll")
        if (w or {}).get("status") == "idle":
            break
    return w or {}


def lab03(webhook_id: str | None = None):
    """Import a CSV of known companies, enrich it, then search excluding it.
    알고 있는 회사 CSV 를 가져와 보강하고, 그것을 뺀 채 검색한다."""
    import urllib.request
    lab = Lab("websets", "03-imports")
    csv_body = "name,url\n" + "".join(f"{n},{u}\n" for n, u in KNOWN)
    s, imp, _ = lab.call("POST", WS + "/v0/imports", {
        "title": "notes-on-exa lab 03 known vendors", "format": "csv", "entity": {"type": "company"},
        "count": len(KNOWN), "size": len(csv_body.encode()), "csv": {"identifier": 1}}, label="create import")
    iid = (imp or {}).get("id")
    lab.notes["import_create"] = {"status": s, "keys": sorted((imp or {}).keys()),
                                  "upload_url_returned": bool((imp or {}).get("uploadUrl")),
                                  "error": {k: imp.get(k) for k in ("error", "tag") if imp and k in imp} if s >= 400 else None}
    if not iid:
        lab.save(); return
    req = urllib.request.Request(imp["uploadUrl"], data=csv_body.encode(), method="PUT",
                                 headers={"Content-Type": "text/csv"})
    with urllib.request.urlopen(req, timeout=60) as r:
        lab.notes["upload_http"] = r.status
    for i in range(60):
        time.sleep(5)
        s, imp, _ = lab.call("GET", WS + f"/v0/imports/{iid}", label="import poll")
        if (imp or {}).get("status") in ("completed", "failed", "canceled"):
            break
    lab.notes["import_final"] = {k: (imp or {}).get(k) for k in ("status", "count", "failedReason", "failedMessage")}
    # A: enrich the imported list. 가져온 목록 보강.
    t0 = time.time()
    s, w, _ = lab.call("POST", WS + "/v0/websets", {
        "title": "notes-on-exa lab 03a enrich import", "import": [{"source": "import", "id": iid}],
        "enrichments": [{"description": "City of the company's headquarters", "format": "text"}]},
        label="webset from import")
    wa = (w or {}).get("id")
    if wa:
        w = wait_idle(lab, wa)
        s, items, _ = lab.call("GET", WS + f"/v0/websets/{wa}/items?limit=20", label="items A")
        lab.notes["enrich_import"] = {"wall_s": round(time.time() - t0), "items": [
            {"url": (it.get("properties") or {}).get("url"),
             "enrichment": [(e.get("result") or [None])[0] if isinstance(e.get("result"), list) else e.get("result")
                            for e in it.get("enrichments") or []]} for it in (items or {}).get("data") or []],
            "enrichment_status": [e.get("status") for e in w.get("enrichments") or []],
            "search_cost": [x.get("costDollars") for x in w.get("searches") or []]}
    # B: search that excludes the import. import 를 뺀 검색.
    t0 = time.time()
    s, w, _ = lab.call("POST", WS + "/v0/websets", {
        "title": "notes-on-exa lab 03b exclude import",
        "search": {"query": QUERY, "count": 3,
                   "criteria": [{"description": "Sells a web search API that developers call from code"}]},
        "exclude": [{"source": "import", "id": iid}]}, label="webset excluding import")
    wb = (w or {}).get("id")
    if wb:
        w = wait_idle(lab, wb)
        s, items, _ = lab.call("GET", WS + f"/v0/websets/{wb}/items?limit=20", label="items B")
        urls = [(it.get("properties") or {}).get("url") for it in (items or {}).get("data") or []]
        known = {u.split("//")[1].rstrip("/") for _, u in KNOWN}
        searches = w.get("searches") or []
        lab.notes["exclude_import"] = {"wall_s": round(time.time() - t0), "urls": urls,
                                       "overlap_with_import": [u for u in urls if u and u.split("//")[-1].rstrip("/").removeprefix("www.") in known],
                                       "progress": [x.get("progress") for x in searches],
                                       "search_cost": [x.get("costDollars") for x in searches]}
        total = sum(((x.get("costDollars") or {}).get("total") or 0) for x in searches)
        if total:
            lab.charge(total, "webset B searches (nested costDollars)")
    for wid in (wa, wb):
        if wid:
            lab.call("DELETE", WS + f"/v0/websets/{wid}", label="delete webset")
    lab.notes["webhook_id_prefix"] = (webhook_id or "")[:10] or None
    lab.save()
    return iid


def lab05():
    """Register a webhook, run lab 03 so events fire, then read the delivery attempts.
    This site cannot receive them, so attempts record the failed deliveries; signatures are not verified.
    웹훅을 등록하고 실습 03 을 돌려 이벤트를 낸 뒤 전달 시도를 읽는다. 이 사이트는 받지 못하므로
    실패한 전달이 기록되고, 서명 검증은 하지 않는다."""
    lab = Lab("websets", "05-webhooks")
    s, wh, _ = lab.call("POST", WS + "/v0/webhooks", {
        "url": "https://exa.litkhai.dev/webhooks/exa-websets",
        "events": ["webset.created", "webset.idle", "webset.item.created", "webset.item.enriched",
                   "import.created", "import.completed"]}, label="create webhook")
    hid = (wh or {}).get("id")
    # The secret is shown once; it is not stored. 시크릿은 한 번만 보이며 저장하지 않는다.
    lab.notes["create"] = {"status": s, "keys": sorted((wh or {}).keys()), "secret_returned": bool((wh or {}).get("secret")),
                           "error": {k: wh.get(k) for k in ("error", "tag") if wh and k in wh} if s >= 400 else None}
    if not hid:
        lab.save(); return
    s, again, _ = lab.call("GET", WS + f"/v0/webhooks/{hid}", label="read webhook back")
    lab.notes["read_back_has_secret"] = bool((again or {}).get("secret"))
    lab03(webhook_id=hid)
    time.sleep(30)
    s, att, _ = lab.call("GET", WS + f"/v0/webhooks/{hid}/attempts?limit=100", label="list attempts")
    rows = (att or {}).get("data") or []
    from collections import Counter
    lab.notes["attempts"] = {"count": len(rows), "hasMore": (att or {}).get("hasMore"),
                             "by_event": dict(Counter(a.get("eventType") for a in rows)),
                             "status_codes": dict(Counter(a.get("responseStatusCode") for a in rows)),
                             "successful": dict(Counter(a.get("successful") for a in rows)),
                             "max_attempt": max((a.get("attempt") or 0 for a in rows), default=None),
                             "keys": sorted(rows[0].keys()) if rows else []}
    s, ev, _ = lab.call("GET", WS + "/v0/events?limit=50", label="list events")
    evs = (ev or {}).get("data") or []
    lab.notes["events_api"] = {"status": s, "count": len(evs), "types": dict(Counter(e.get("type") for e in evs))}
    s, _, _ = lab.call("DELETE", WS + f"/v0/webhooks/{hid}", label="delete webhook")
    lab.notes["deleted"] = s
    lab.save()


def lab06():
    """Webhook signatures, end to end. Phase 1 (no state file): create a webhook pointing at
    LAB06_URL and keep its one-time secret in LAB06_STATE (mode 600, outside the repository).
    Deploy websets/webhook-receiver/ there with WEBHOOK_SECRET set. Phase 2: check the receiver
    with a self-signed and a forged request, run a 2-item Webset so events fire, read the attempts
    (the receiver's verdict is in each responseBody), then delete the Webset and the webhook.
    웹훅 서명 끝까지. 1단계: LAB06_URL 로 웹훅을 만들고 한 번만 나오는 secret 을 LAB06_STATE 에
    저장. 그 주소에 수신처를 WEBHOOK_SECRET 과 함께 배포. 2단계: 직접 서명한 요청과 위조 요청으로
    수신처를 확인하고, 2개짜리 Webset 으로 이벤트를 낸 뒤 전달 시도를 읽고, 모두 지운다."""
    import hashlib, hmac, os, urllib.request, urllib.error
    from collections import Counter
    url, state = os.environ["LAB06_URL"], Path(os.environ["LAB06_STATE"])
    lab = Lab("websets", "06-webhook-signatures")
    if not state.exists():
        s, wh, _ = lab.call("POST", WS + "/v0/webhooks", {"url": url, "events": [
            "webset.created", "webset.search.created", "webset.item.created", "webset.idle"]}, label="create webhook")
        state.write_text(json.dumps({"id": wh["id"], "secret": wh["secret"]}))
        os.chmod(state, 0o600)
        print("  webhook created; deploy the receiver with WEBHOOK_SECRET from the state file, then run 06 again")
        return
    st = json.loads(state.read_text())
    hid, secret = st["id"], st["secret"]

    def post(body: bytes, sig: str):
        req = urllib.request.Request(url, data=body, method="POST",
                                     headers={"Content-Type": "application/json", "Exa-Signature": sig})
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                return r.status, json.loads(r.read())
        except urllib.error.HTTPError as e:
            return e.code, json.loads(e.read() or b"{}")
    body = json.dumps({"type": "lab06.selftest"}).encode()
    ts = str(int(time.time()))
    good = hmac.new(secret.encode(), f"{ts}.".encode() + body, hashlib.sha256).hexdigest()
    lab.notes["self_signed"] = post(body, f"t={ts},v1={good}")
    lab.notes["forged"] = post(body, f"t={ts},v1={'0' * 64}")
    lab.notes["tampered_body"] = post(body + b" ", f"t={ts},v1={good}")
    t0 = time.time()
    s, w, _ = lab.call("POST", WS + "/v0/websets", {"title": "notes-on-exa lab 06 webhook signatures",
        "search": {"query": QUERY, "count": 2}}, label="webset count 2")
    wid = (w or {}).get("id")
    w = wait_idle(lab, wid) if wid else {}
    total = sum(((x.get("costDollars") or {}).get("total") or 0) for x in w.get("searches") or [])
    if total:
        lab.charge(total, "webset searches (nested costDollars)")
    time.sleep(30)
    s, att, _ = lab.call("GET", WS + f"/v0/webhooks/{hid}/attempts?limit=100", label="list attempts")
    rows = (att or {}).get("data") or []
    verdicts = []
    for a in rows:
        try:
            verdicts.append(json.loads(a.get("responseBody") or "{}"))
        except json.JSONDecodeError:
            verdicts.append({})
    lab.notes["attempts"] = {
        "count": len(rows), "wall_s": round(time.time() - t0),
        "by_event": dict(Counter(a.get("eventType") for a in rows)),
        "status_codes": dict(Counter(a.get("responseStatusCode") for a in rows)),
        "verified": dict(Counter(v.get("verified") for v in verdicts)),
        "reasons": dict(Counter(v.get("reason") for v in verdicts)),
        "v1_per_header": dict(Counter(v.get("v1Count") for v in verdicts)),
        "age_s_max": max((v.get("ageS") or 0 for v in verdicts), default=None),
        "attempt_max": max((a.get("attempt") or 0 for a in rows), default=None)}
    if wid:
        lab.call("DELETE", WS + f"/v0/websets/{wid}", label="delete webset")
    s, _, _ = lab.call("DELETE", WS + f"/v0/webhooks/{hid}", label="delete webhook")
    lab.notes["webhook_deleted"] = s
    state.unlink()
    lab.save()


# Lab 07: a small Webset with a daily monitor, three runs. `07 start` creates both; `07 collect` reads the
# monitor, its runs and the Webset; `07 stop` reads once more and deletes the monitor and the Webset.
# IDs live in websets/.monitor-id (gitignored). Monitor runs report no cost; each run adds a search to the
# Webset, whose nested costDollars is charged to the ledger as it appears.
# 실습 07: 작은 Webset 에 일일 모니터, 3회 실행. ID 는 websets/.monitor-id. 모니터 실행은 비용을 돌려주지
# 않고, 실행마다 Webset 에 검색이 붙으므로 그 검색의 costDollars 를 장부에 올린다.
MON07_STATE = Path(__file__).resolve().parent / ".monitor-id"
MON07_OUT = Path(__file__).resolve().parent / "results" / "07-monitor-days.json"
MON07_CRON = {"cron": "0 0 * * *", "timezone": "Etc/UTC"}  # 09:00 in Seoul


def _read07(lab: Lab, ids: dict) -> None:
    s, m, _ = lab.call("GET", WS + f"/v0/monitors/{ids['monitor']}", label="get monitor")
    s, runs, _ = lab.call("GET", WS + f"/v0/monitors/{ids['monitor']}/runs?limit=50", label="list runs")
    s, w, _ = lab.call("GET", WS + f"/v0/websets/{ids['webset']}", label="get webset")
    s, items, _ = lab.call("GET", WS + f"/v0/websets/{ids['webset']}/items?limit=50", label="items")
    searches = (w or {}).get("searches") or []
    total = round(sum(((x.get("costDollars") or {}).get("total") or 0) for x in searches), 6)
    charged = lab.notes.get("charged", 0)
    if total > charged:
        lab.charge(round(total - charged, 6), "webset searches (nested costDollars), new since last read")
        lab.notes["charged"] = total
    lab.notes.update(
        read_at=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        monitor={k: (m or {}).get(k) for k in ("status", "cadence", "lastRun", "nextRunAt", "createdAt")},
        runs=[{k: x.get(k) for k in ("status", "type", "createdAt", "completedAt", "failedAt", "failedReason")}
              for x in (runs or {}).get("data") or []],
        searches=[{"createdAt": x.get("createdAt"), "status": x.get("status"), "query": (x.get("query") or "")[:120],
                   "progress": x.get("progress"), "costDollars": x.get("costDollars")} for x in searches],
        items=[{"name": ((it.get("properties") or {}).get("company") or {}).get("name"),
                "url": (it.get("properties") or {}).get("url"), "createdAt": it.get("createdAt"),
                "criteria": [e.get("satisfied") for e in it.get("evaluations") or []]}
               for it in (items or {}).get("data") or []],
        webset_status=(w or {}).get("status"), searches_cost_total=total)


def lab07(phase: str = "collect") -> None:
    lab = Lab("websets", "07-monitor-days")
    if MON07_OUT.exists():
        lab.notes.update(json.loads(MON07_OUT.read_text()).get("notes", {}))
    if phase == "start":
        s, w, _ = lab.call("POST", WS + "/v0/websets", {
            "title": "notes-on-exa lab 07: daily monitor, three runs",
            "search": {"query": QUERY, "count": 2,
                       "criteria": [{"description": "Sells a web search API that developers call from code"}]}},
            label="create webset")
        wid = (w or {}).get("id")
        if not wid:
            lab.notes["error"] = w; lab.save(); return
        w = wait_idle(lab, wid)
        s, m, _ = lab.call("POST", WS + "/v0/monitors", {
            "websetId": wid, "cadence": MON07_CRON,
            "behavior": {"type": "search", "config": {"query": QUERY, "count": 2, "behavior": "append",
                                                      "criteria": [{"description": "Sells a web search API that developers call from code"}]}}},
            label="create monitor")
        mid = (m or {}).get("id")
        lab.notes.update(created=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), create_monitor_status=s,
                         monitor_error=None if mid else m, cron=MON07_CRON, query=QUERY)
        if mid:
            MON07_STATE.write_text(json.dumps({"webset": wid, "monitor": mid}))
            _read07(lab, {"webset": wid, "monitor": mid})
        else:
            lab.call("DELETE", WS + f"/v0/websets/{wid}", label="delete webset (monitor failed)")
        lab.save(); return
    ids = json.loads(MON07_STATE.read_text())
    _read07(lab, ids)
    if phase == "stop":
        s1, _, _ = lab.call("DELETE", WS + f"/v0/monitors/{ids['monitor']}", label="delete monitor")
        s2, _, _ = lab.call("DELETE", WS + f"/v0/websets/{ids['webset']}", label="delete webset")
        lab.notes.update(deleted={"monitor": s1, "webset": s2}, stopped=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()))
        if s1 < 300 and s2 < 300:
            MON07_STATE.unlink()
    lab.save()


LABS = {"01": lab01, "02": lab02, "03": lab03, "05": lab05, "06": lab06}

if __name__ == "__main__":
    if sys.argv[1:2] == ["07"]:  # 07 start | collect | stop
        lab07(sys.argv[2] if len(sys.argv) > 2 else "collect"); raise SystemExit(0)
    picks = list(LABS) if sys.argv[1:] == ["all"] else sys.argv[1:]
    for k in picks:
        print(f"websets {k}", file=sys.stderr)
        LABS[k]()

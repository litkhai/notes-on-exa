"""Measure /monitors options one at a time (#35).

    python3 options/monitors_labs.py baseline search contents schema trigger meta url limits
    python3 options/monitors_labs.py cleanup     # delete every monitor this script created, then check 404

Each monitor is created without a schedule (or with one only to read nextRunAt), triggered
by hand at most once, read back and deleted. A run carries no costDollars: its price is read
from the dashboard afterwards and added to the ledger by hand. Runs stop at MAX_RUNS. Only
monitors created here are touched: their ids are kept in STATE until deleted. Contents lab 08's
monitor is never touched.

모니터는 일정 없이 만들고(nextRunAt 확인용 일정만 예외) 손으로 한 번 실행한 뒤 지운다.
실행은 costDollars 가 없어 가격은 대시보드에서 읽어 장부에 따로 올린다. 여기서 만든
모니터만 건드린다.
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from labs import RESULTS  # noqa: E402
from labs import Lab, now  # noqa: E402

STATE = RESULTS / ".monitors-created.json"  # ids awaiting deletion; gitignored by name below
MAX_RUNS = 25  # about $0.175 at $0.007 a run, under the $0.30 cap for #35
HOOK = {"url": "https://exa.litkhai.dev/webhooks/exa-monitor", "events": ["monitor.run.completed"]}
QUERY = "new releases of open-source LLM inference engines such as vLLM, SGLang and llama.cpp"
BASE = {"search": {"query": QUERY, "numResults": 5, "contents": {"highlights": True}}, "webhook": HOOK}
PAGES = ["https://www.postgresql.org/docs/current/runtime-config-resource.html",
         "https://en.wikipedia.org/wiki/Artificial_Intelligence_Act", "https://exa.ai"]


def state() -> list:
    return json.loads(STATE.read_text()) if STATE.exists() else []


def remember(mid: str):
    STATE.write_text(json.dumps(sorted(set(state()) | {mid})))


def forget(mid: str):
    STATE.write_text(json.dumps(sorted(set(state()) - {mid})))


def runs_so_far() -> int:
    n = 0
    for f in RESULTS.glob("monitors-*.json"):
        n += sum(1 for r in json.loads(f.read_text())["notes"]["rows"] if r.get("triggered"))
    return n


def shape_run(run: dict) -> dict:
    out = (run or {}).get("output") or {}
    res = out.get("results") if isinstance(out, dict) else None
    content = out.get("content") if isinstance(out, dict) else None
    return {"run_status": (run or {}).get("status"), "durationMs": (run or {}).get("durationMs"),
            "run_keys": sorted(run or {}), "output_keys": sorted(out) if isinstance(out, dict) else None,
            "results": len(res or []), "urls": [x.get("url") for x in res or []],
            "text_chars": sum(len(x.get("text") or "") for x in res or []),
            "highlight_chars": sum(sum(len(h) for h in x.get("highlights") or []) for x in res or []),
            "summary_chars": sum(len(x.get("summary") or "") for x in res or []),
            "links": sum(len((x.get("extras") or {}).get("links") or []) for x in res or []),
            "content_type": type(content).__name__,
            "content_chars": len(content if isinstance(content, str) else json.dumps(content)) if content is not None else 0,
            "content_keys": sorted(content) if isinstance(content, dict) else None,
            "grounding": len(out.get("grounding") or []) if isinstance(out, dict) else 0,
            "costDollars": (run or {}).get("costDollars")}


def spec_names(options: set) -> set:
    """Map row labels to the inventory's option paths. 행 이름을 inventory 의 옵션 경로로."""
    out = set()
    for o in options:
        if o == "(unknown)":
            continue
        if o == "name + metadata":
            out |= {"[type=search].name", "[type=search].metadata"}
        elif o == "[type=url]":
            out.add("[type=url].url")
        elif o.startswith("[type="):
            out.add(o)
        else:
            out.add("[type=search]." + o)
    return out


class Group:
    def __init__(self, name: str):
        self.lab = Lab("options", f"monitors-{name}")
        self.rows: list[dict] = []
        self.measured: set[str] = set()

    def run(self, option: str, value, body: dict, *, trigger: bool = True, expect_error: bool = False,
            note: str = "") -> dict:
        label = f"{option}={json.dumps(value, ensure_ascii=False)[:40]}"
        s, m, ms = self.lab.call("POST", "/monitors", body, label=f"{label} create", expect_error=expect_error)
        row = {"option": option, "value": value, "status": s, "create_ms": round(ms)}
        mid = (m or {}).get("id") if isinstance(m, dict) else None
        if not mid:
            row["error"] = {k: str(m.get(k))[:300] for k in ("error", "tag", "message", "code") if isinstance(m, dict) and k in m}
        else:
            remember(mid)
            row["created"] = {k: m.get(k) for k in ("status", "type", "name", "trigger", "nextRunAt", "metadata",
                                                     "outputSchema", "url", "urls", "instructions")}
            row["created"]["webhook_events"] = (m.get("webhook") or {}).get("events")
            row["created_keys"] = sorted(m)
            row["webhookSecret_returned"] = bool(m.get("webhookSecret"))
            if trigger and runs_so_far() + sum(1 for r in self.rows if r.get("triggered")) < MAX_RUNS:
                t0 = time.time()
                s2, t, _ = self.lab.call("POST", f"/monitors/{mid}/trigger", {}, label=f"{label} trigger")
                row["trigger_status"] = s2
                row["triggered"] = s2 < 400
                run = None
                for i in range(40):
                    time.sleep(5)
                    _, rs, _ = self.lab.call("GET", f"/monitors/{mid}/runs?limit=1", label=f"{label} runs")
                    data = (rs or {}).get("data") or []
                    if data and data[0].get("status") in ("completed", "failed", "cancelled"):
                        run = data[0]
                        break
                if run:
                    _, full, _ = self.lab.call("GET", f"/monitors/{mid}/runs/{run['id']}", label=f"{label} run")
                    row.update(shape_run(full), wall_s=round(time.time() - t0, 1), run_id_prefix=run["id"][:12])
            s3, _, _ = self.lab.call("DELETE", f"/monitors/{mid}", label=f"{label} delete")
            s4, _, _ = self.lab.call("GET", f"/monitors/{mid}", label=f"{label} check deleted", expect_error=True)
            row["deleted"], row["after_delete"] = s3, s4
            if s4 == 404:
                forget(mid)
        if note:
            row["note"] = note
        self.rows.append(row)
        self.measured.add(option)
        time.sleep(0.3)
        return row

    def save(self):
        self.lab.notes.update(query=QUERY, base=BASE, rows=self.rows,
                              measured=[{"endpoint": "/monitors", "option": o} for o in sorted(spec_names(self.measured))])
        self.lab.out = RESULTS / f"{self.lab.name}.json"
        self.lab.save()


def with_search(**kw) -> dict:
    return {**BASE, "search": {**BASE["search"], **kw}}


def with_contents(**kw) -> dict:
    return with_search(contents={**kw})


def g_baseline():
    g = Group("baseline")
    for i in (1, 2):
        g.run("search", f"run {i}", BASE)
    g.save()


def g_search():
    g = Group("search")
    g.run("search.numResults", 1, with_search(numResults=1))
    g.run("search.numResults", 20, with_search(numResults=20))
    g.run("search.includeDomains", ["github.com"], with_search(includeDomains=["github.com"]))
    g.run("search.excludeDomains", ["github.com"], with_search(excludeDomains=["github.com"]))
    g.save()


def g_contents():
    g = Group("contents")
    g.run("search.contents.text.maxCharacters", 1000, with_contents(text={"maxCharacters": 1000}))
    g.run("search.contents.summary", True, with_contents(highlights=True, summary=True))
    g.run("search.contents.extras.links", 3, with_contents(highlights=True, extras={"links": 3}))
    g.run("search.contents.filterEmptyResults", True, with_contents(highlights=True, filterEmptyResults=True))
    g.run("search.contents.maxAgeHours", 0, with_contents(highlights=True, maxAgeHours=0))
    g.save()


def g_schema():
    g = Group("schema")
    g.run("outputSchema", "text", {**BASE, "outputSchema": {"type": "text", "description": "two sentences on what changed"}})
    g.run("outputSchema", "object", {**BASE, "outputSchema": {
        "type": "object", "properties": {"project": {"type": "string"}, "version": {"type": "string"},
                                         "date": {"type": "string"}}, "required": ["project", "version"]}})
    g.save()


def g_trigger():
    g = Group("trigger")
    for p in ("1h", "1d", "7d", "30m", "2w", "bogus"):
        g.run("trigger.period", p, {**BASE, "trigger": {"type": "interval", "period": p}}, trigger=False,
              expect_error=p in ("30m", "2w", "bogus"))
    g.save()


def g_meta():
    g = Group("meta")
    g.run("name + metadata", "set", {**BASE, "name": "options lab monitor", "metadata": {"lab": "options", "issue": "35"}},
          trigger=False)
    g.run("webhook.events", "all five", {**BASE, "webhook": {"url": HOOK["url"], "events": [
        "monitor.created", "monitor.updated", "monitor.deleted", "monitor.run.created", "monitor.run.completed"]}},
          trigger=False)
    g.run("webhook.events", "left out", {**BASE, "webhook": {"url": HOOK["url"]}}, trigger=False)
    g.save()


def g_url():
    g = Group("url")
    g.run("[type=url].url", "one page", {"type": "url", "url": PAGES[1], "webhook": HOOK})
    g.run("[type=url].urls", "three pages", {"type": "url", "urls": PAGES, "webhook": HOOK})
    g.run("[type=url].instructions", "what changed about obligations",
          {"type": "url", "url": PAGES[1], "instructions": "Report only changes to obligations for general-purpose AI model providers.",
           "webhook": HOOK})
    g.run("[type=url].outputSchema", "object", {"type": "url", "url": PAGES[1], "webhook": HOOK, "outputSchema": {
        "type": "object", "properties": {"changed": {"type": "boolean"}, "summary": {"type": "string"}},
        "required": ["changed"]}})
    g.save()


def g_limits():
    g = Group("limits")
    bad = [
        ("webhook", "left out", {"search": BASE["search"]}),
        ("webhook.url", "http", {**BASE, "webhook": {"url": "http://exa.litkhai.dev/x"}}),
        ("[type=url].urls", "101", {"type": "url", "urls": [f"https://example.com/{i}" for i in range(101)], "webhook": HOOK}),
        ("search.numResults", 101, with_search(numResults=101)),
        ("type", "bogus", {**BASE, "type": "bogus"}),
        ("(unknown)", "foo", {**BASE, "foo": 1}),
        ("[type=url]", "no url", {"type": "url", "webhook": HOOK}),
    ]
    for opt, v, body in bad:
        g.run(opt, v, body, trigger=False, expect_error=True)
    g.save()


def cleanup():
    lab = Lab("options", "monitors-cleanup")
    for mid in state():
        s, _, _ = lab.call("DELETE", f"/monitors/{mid}", label="cleanup delete", expect_error=True)
        s2, _, _ = lab.call("GET", f"/monitors/{mid}", label="cleanup check", expect_error=True)
        print(f"  {mid[:14]} delete {s}, then GET {s2}", file=sys.stderr)
        if s2 == 404:
            forget(mid)
    print(f"  left: {state()}", file=sys.stderr)


GROUPS = {"baseline": g_baseline, "search": g_search, "contents": g_contents, "schema": g_schema,
          "trigger": g_trigger, "meta": g_meta, "url": g_url, "limits": g_limits, "cleanup": cleanup}


def main() -> int:
    ns = sys.argv[1:]
    if not ns or any(n not in GROUPS for n in ns):
        print(__doc__)
        return 2
    try:
        for n in ns:
            print(f"== monitors {n}  (runs so far {runs_so_far()} of {MAX_RUNS})", file=sys.stderr)
            GROUPS[n]()
    finally:
        if state():
            print(f"  monitors still to delete: {state()}", file=sys.stderr)
    print(f"done at {now()}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())

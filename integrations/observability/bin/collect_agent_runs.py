#!/usr/bin/env python3
"""On the stack host, from a timer: load Exa Agent runs that no lab pushed (playground, curl, an SDK),
and the steps inside every run.

    bin/collect_agent_runs.py [--dry-run]

- Reads the newest runs from the free GET /agent/runs, drops the ones ClickStack already holds (by run ID),
  and hands the rest to ingest_agent_runs.py: one trace per run, job "account/agent-run".
- Keeps no state and no copy. What is already loaded is read from otel.otel_traces; the run goes through a
  temporary directory that is deleted at the end.
- If a lab later pushes the same run, the copy loaded here is deleted from both tools, so cost counts once.
- Steps: for every loaded run, a lab's too, the free GET /agent/runs/{id}/events gives each search, page read
  and code execution with its time and the pages it returned. They become child spans of the run. Exa redacts
  the search queries; a short description is there for some steps. Page titles and URLs go to Langfuse only.
- Runs older than 30 days are not loaded. Searches made in the browser have no list API and cannot be loaded.
- Full requests and answers are sent: use it only with a stack you alone can read.
- Prints only when something changed or failed.

Reads secrets/stack.env, and EXA_API_KEY from the environment or secrets/exa.env (mode 600).
Standard library only, Python 3.8+.

단계: 실행마다 무료 GET /agent/runs/{id}/events 를 읽어 검색, 페이지 읽기, 코드 실행을 자식 span 으로 넣는다.
검색어는 Exa 가 가린다. 페이지 제목과 주소는 Langfuse 로만 보낸다.

스택 호스트에서 타이머로 돌린다. 실습이 보내지 않은 Agent 실행을 무료 GET /agent/runs 로 찾아 넣는다.
이미 들어간 실행은 ClickStack 에서 확인하고, 나중에 실습이 같은 실행을 보내면 여기서 넣은 쪽을 지운다.
"""
import base64
import datetime as dt
import json
import os
import re
import subprocess
import sys
import tempfile
import urllib.error
import urllib.parse
import urllib.request

import ingest_agent_runs as ing  # same folder

HERE = os.path.dirname(os.path.abspath(__file__))
SECRETS = os.path.join(os.path.dirname(HERE), "secrets")
EXA = os.environ.get("EXA_API_BASE", "https://api.exa.ai")
CH = os.environ.get("CH_URL", "http://127.0.0.1:13123")
LANGFUSE = os.environ.get("LANGFUSE_HOST", "http://127.0.0.1:13000")
OTLP = os.environ.get("OTLP_ENDPOINT", "http://127.0.0.1:13318")
JOB = "account/agent-run"  # track/lab of the records written below
DONE = ("completed", "failed", "cancelled")
RUN_ID = re.compile(r"agent_run_[0-9a-f]+")
PAGE, MAX_AGE_DAYS = 20, 30
STEP_RUNS = 25  # runs whose steps are loaded per tick, so a backfill is spread over a few ticks


def read_env(name):
    """KEY=value lines, parsed as data, never executed."""
    path, out = os.path.join(SECRETS, name), {}
    if os.path.exists(path):
        with open(path) as f:
            for line in f:
                k, sep, v = line.strip().partition("=")
                if sep and not k.startswith("#"):
                    out[k] = v.strip("\"'")
    return out


def clickhouse(sql, password):
    req = urllib.request.Request(CH, data=sql.encode(), method="POST",
                                 headers={"X-ClickHouse-User": "admin", "X-ClickHouse-Key": password})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode().split()


def page(key, cursor, path="", limit=PAGE):
    q = {"limit": limit}
    if cursor:
        q["cursor"] = cursor
    req = urllib.request.Request("%s/agent/runs%s?%s" % (EXA, path, urllib.parse.urlencode(q)),
                                 headers={"x-api-key": key, "User-Agent": "exa-obs-collect"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read())


def age_days(run):
    t = dt.datetime.strptime(run["createdAt"][:19], "%Y-%m-%dT%H:%M:%S").replace(tzinfo=dt.timezone.utc)
    return (dt.datetime.now(dt.timezone.utc) - t).total_seconds() / 86400


def unseen(key, loaded):
    """Finished runs ClickStack does not hold. Newest first, so stop at the first page with a loaded or old run."""
    out, cursor = [], None
    while True:
        p = page(key, cursor)
        runs = [r for r in p.get("data") or [] if RUN_ID.fullmatch(r.get("id") or "")]
        out += [r for r in runs if r["id"] not in loaded and r.get("status") in DONE and age_days(r) <= MAX_AGE_DAYS]
        cursor = p.get("nextCursor")
        if not p.get("hasMore") or not cursor or any(r["id"] in loaded or age_days(r) > MAX_AGE_DAYS for r in runs):
            return out


def record(run):
    req = run.get("request") or {}
    r = {"run_id": run["id"]}
    r.update({k: run.get(k) for k in ("status", "stopReason", "costDollars", "usage", "createdAt", "completedAt")})
    r.update({k: req[k] for k in ("effort", "query", "outputSchema") if req.get(k) is not None})
    return {"track": "account", "lab": "agent-run", "ran_utc": run["createdAt"],
            "cost_total": (run.get("costDollars") or {}).get("total"), "notes": {"run": r}}


def load(runs, stack):
    with tempfile.TemporaryDirectory() as tmp:  # mode 700
        for d in ("results", "outputs"):
            os.mkdir(os.path.join(tmp, d))
        for run in runs:
            for d, doc in (("results", record(run)), ("outputs", run)):
                with open(os.path.join(tmp, d, run["id"] + ".json"), "w", encoding="utf-8") as f:
                    json.dump(doc, f, ensure_ascii=False)
        env = dict(PATH=os.environ.get("PATH", "/usr/bin:/bin"), LANGFUSE_HOST=LANGFUSE, OTLP_ENDPOINT=OTLP,
                   LANGFUSE_PUBLIC_KEY=stack["LF_PUBLIC_KEY"], LANGFUSE_SECRET_KEY=stack["LF_SECRET_KEY"],
                   OTLP_AUTH="Bearer " + stack["OTLP_AUTH_TOKEN"], EXA_OBS_OUTPUTS=os.path.join(tmp, "outputs"))
        r = subprocess.run([sys.executable, os.path.join(HERE, "ingest_agent_runs.py"), tmp], env=env,
                           stdout=subprocess.PIPE, stderr=subprocess.PIPE, universal_newlines=True, timeout=240)
        if r.returncode:
            sys.exit("import failed: " + (r.stderr.strip().splitlines() or ["no message"])[-1])


def run_events(key, rid):
    """Every event of a run, oldest first. Empty when Exa no longer has the run or another team owns it."""
    out, cursor = [], None
    while True:
        try:
            p = page(key, cursor, "/%s/events" % rid, 100)
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return []
            raise
        out += p.get("data") or []
        cursor = p.get("nextCursor")
        if not p.get("hasMore") or not cursor:
            return out


def ns(t):
    """Exact. ingest_agent_runs.ns goes through a float and can land 1 ms early; it stays as it is, because
    Langfuse sorts by start time and a changed one would store the runs already there a second time."""
    return str((t - dt.datetime(1970, 1, 1, tzinfo=dt.timezone.utc)) // dt.timedelta(microseconds=1) * 1000)


def steps_of(events):
    """Tool calls in order. A step ends at the last event that carries its call ID."""
    calls, item_call = {}, {}
    for e in events:
        kind, d, t = e["event"].split(".", 1)[1], e.get("data") or {}, ing.parse_ts(e["createdAt"])
        if kind == "output_item.added" and (d.get("item") or {}).get("type") == "function_call":
            cid = d["item"].get("call_id") or d["item"].get("id")
            item_call[d["item"].get("id")] = cid
            calls[cid] = {"tool": d["item"].get("name") or "tool", "start": t, "end": t, "pages": []}
            continue
        if kind == "tool.code_started":
            calls.setdefault(d.get("callId"), {"tool": "code", "start": t, "end": t, "pages": []})
            continue
        src = d.get("source") or {}
        c = calls.get(d.get("callId") or src.get("callId") or item_call.get(d.get("item_id")))
        if not c:
            continue
        if kind == "search_trace":  # a label, sent later than the results it describes
            c["about"] = d.get("text")
            continue
        c["end"] = max(c["end"], t)
        if kind == "source.added":
            c["pages"].append({"title": src.get("title"), "url": src.get("url")})
        elif kind == "source.truncated":
            c["truncated"] = True
        elif kind == "tool.code_finished":
            c["code"] = {k: d[k] for k in ("status", "durationMs", "searches", "fetches") if k in d}
    return [dict(c, id=cid) for cid, c in calls.items()]


def step_spans(run, events, langfuse):
    """One "exa.agent.steps" span under the run (also when there were no steps: it marks the run as done),
    and under it one span per tool call."""
    attr, steps = ing.otlp_attr, steps_of(events)
    at = [ing.parse_ts(e["createdAt"]) for e in events] or [dt.datetime.fromtimestamp(run["start"], dt.timezone.utc)]
    urls = {p["url"] for c in steps for p in c["pages"]}
    counts = {}
    for c in steps:
        counts[c["tool"]] = counts.get(c["tool"], 0) + 1
    top = ing.hid("steps", run["id"], n=16)

    def span(sid, parent, name, start, end, facts, inp, outp):
        a = [attr("exa.job", run["job"]), attr("exa.run_id", run["id"])] + [attr("exa." + k, v) for k, v in facts.items()]
        if langfuse:
            a += [attr("langfuse.trace.name", run["job"]), attr("langfuse.user.id", run["job"].split("/")[0]),
                  attr("langfuse.observation.type", "span" if sid == top else "tool"),
                  attr("langfuse.observation.output", outp)]
            a += [attr("langfuse.observation.metadata." + k, v) for k, v in facts.items()]
            if inp:
                a.append(attr("langfuse.observation.input", inp))
        return {"traceId": run["trace"], "spanId": sid, "parentSpanId": parent, "name": name, "kind": 1,
                "startTimeUnixNano": ns(start), "endTimeUnixNano": ns(end), "attributes": a, "status": {"code": 1}}

    facts = {"step_count": len(steps), "pages_returned": len(urls), "events": len(events)}
    out = [span(top, run["span"], "exa.agent.steps", min(at), max(at), facts, None, dict(facts, steps=counts))]
    for i, c in enumerate(steps, 1):
        f = {"step": i, "tool": c["tool"], "pages": len(c["pages"]), "pages_truncated": bool(c.get("truncated"))}
        f.update({"code_" + k: v for k, v in c.get("code", {}).items()})
        out.append(span(ing.hid("step", run["id"], c["id"], n=16), top, "exa.agent." + c["tool"], c["start"], c["end"], f,
                        {"description": c.get("about") or "(none given)", "arguments": "redacted by Exa"},
                        dict(f, page_list=c["pages"]) if c["pages"] else f))
    return out


def load_steps(key, stack, password):
    """Add steps to loaded runs that lack them, in each tool separately: a lab's re-push deletes its rows from
    ClickStack but not from Langfuse. A run stored in several traces gets them in the one whose cost counts."""
    rows = clickhouse("SELECT TraceId, SpanId, SpanAttributes['exa.run_id'], replaceAll(SpanAttributes['exa.job'], ' ', '_'), "
                      "toUnixTimestamp64Milli(toDateTime64(Timestamp, 3)) FROM otel.otel_traces WHERE SpanName = 'exa.agent.run' "
                      "AND SpanAttributes['exa.cost_counted'] = 'true' ORDER BY Timestamp DESC", password)
    runs = [dict(zip(("trace", "span", "id", "job", "start"), rows[i:i + 5])) for i in range(0, len(rows), 5)]
    runs = [dict(r, start=int(r["start"]) / 1000.0) for r in runs if RUN_ID.fullmatch(r["id"])]
    have = {"clickstack": set(clickhouse("SELECT TraceId || SpanId FROM otel.otel_traces WHERE SpanName = 'exa.agent.steps'", password)),
            "langfuse": set(clickhouse("SELECT trace_id || span_id FROM langfuse.events_core WHERE name = 'exa.agent.steps'", password))}
    todo, seen = [], set()
    for r in runs:
        mark = r["trace"] + ing.hid("steps", r["id"], n=16)
        need = [t for t in have if mark not in have[t]]
        if need and r["id"] not in seen:
            todo.append((r, need))
        seen.add(r["id"])
    spans, failed = {t: [] for t in have}, 0
    for r, need in todo[:STEP_RUNS]:
        try:
            events = run_events(key, r["id"])
        except OSError:  # this run waits for the next tick, the others go on
            failed += 1
            continue
        for t in need:
            spans[t] += step_spans(r, events, t == "langfuse")
    tok = base64.b64encode((stack["LF_PUBLIC_KEY"] + ":" + stack["LF_SECRET_KEY"]).encode()).decode()
    to = {"clickstack": (OTLP + "/v1/traces", {"Authorization": "Bearer " + stack["OTLP_AUTH_TOKEN"]}),
          "langfuse": (LANGFUSE + "/api/public/otel/v1/traces",
                       {"Authorization": "Basic " + tok, "x-langfuse-ingestion-version": "4"})}
    for t, sp in spans.items():
        if sp:
            ing.post(to[t][0], {"resourceSpans": [{"resource": {"attributes": [
                ing.otlp_attr("service.name", "exa-agent-runs"), ing.otlp_attr("deployment.environment", "replay")]},
                "scopeSpans": [{"scope": {"name": "collect_agent_runs"}, "spans": sp}]}]}, to[t][1])
    if todo:
        print("steps: %d run(s) done, %d left" % (len(todo[:STEP_RUNS]) - failed, max(0, len(todo) - STEP_RUNS) + failed))
    if failed:
        sys.exit("steps: the event list of %d run(s) could not be read" % failed)


def drop_duplicates(password):
    """Delete this job's copy of any run that a lab has pushed since."""
    ids = clickhouse("SELECT DISTINCT TraceId FROM otel.otel_traces WHERE SpanAttributes['exa.job'] = '%s' "
                     "AND SpanAttributes['exa.run_id'] IN (SELECT SpanAttributes['exa.run_id'] FROM otel.otel_traces "
                     "WHERE SpanName = 'exa.agent.run' AND SpanAttributes['exa.job'] != '%s' "
                     "AND SpanAttributes['exa.run_id'] != '')" % (JOB, JOB), password)
    ids = [i for i in ids if re.fullmatch(r"[0-9a-f]{32}", i)]
    if ids:
        inside = ",".join("'%s'" % i for i in ids)
        # ClickStack last: if a Langfuse delete fails, the next run still finds the duplicate.
        for table, col in (("langfuse.events_core", "trace_id"), ("langfuse.events_full", "trace_id"),
                           ("otel.otel_traces", "TraceId")):
            clickhouse("DELETE FROM %s WHERE %s IN (%s)" % (table, col, inside), password)
    return len(ids)


def main():
    stack = read_env("stack.env")
    key = os.environ.get("EXA_API_KEY") or read_env("exa.env").get("EXA_API_KEY")
    if not key:
        sys.exit("EXA_API_KEY not set (secrets/exa.env)")
    password = stack["CH_ADMIN_PASSWORD"]
    loaded = set(clickhouse("SELECT DISTINCT SpanAttributes['exa.run_id'] FROM otel.otel_traces "
                            "WHERE SpanName = 'exa.agent.run'", password))
    runs = unseen(key, loaded)
    if "--dry-run" in sys.argv:
        print("loaded %d, to load %d" % (len(loaded), len(runs)))
        return
    if runs:
        load(runs, stack)
        print("loaded %d new run(s)" % len(runs))
    dropped = drop_duplicates(password)
    if dropped:
        print("dropped %d duplicate(s) now pushed by a lab" % dropped)
    load_steps(key, stack, password)


if __name__ == "__main__":
    try:
        main()
    except OSError as e:  # includes URLError, HTTPError and timeouts; the next tick tries again
        sys.exit("%s: %s" % (type(e).__name__, e))

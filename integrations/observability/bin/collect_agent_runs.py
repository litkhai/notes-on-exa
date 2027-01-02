#!/usr/bin/env python3
"""On the stack host, from a timer: load Exa Agent runs that no lab pushed (playground, curl, an SDK).

    bin/collect_agent_runs.py [--dry-run]

- Reads the newest runs from the free GET /agent/runs, drops the ones ClickStack already holds (by run ID),
  and hands the rest to ingest_agent_runs.py: one trace per run, job "account/agent-run".
- Keeps no state and no copy. What is already loaded is read from otel.otel_traces; the run goes through a
  temporary directory that is deleted at the end.
- If a lab later pushes the same run, the copy loaded here is deleted from both tools, so cost counts once.
- Runs older than 30 days are left alone. Searches made in the browser have no list API and cannot be loaded.
- Full requests and answers are sent: use it only with a stack you alone can read.
- Prints only when something changed or failed.

Reads secrets/stack.env, and EXA_API_KEY from the environment or secrets/exa.env (mode 600).
Standard library only, Python 3.8+.

스택 호스트에서 타이머로 돌린다. 실습이 보내지 않은 Agent 실행을 무료 GET /agent/runs 로 찾아 넣는다.
이미 들어간 실행은 ClickStack 에서 확인하고, 나중에 실습이 같은 실행을 보내면 여기서 넣은 쪽을 지운다.
"""
import datetime as dt
import json
import os
import re
import subprocess
import sys
import tempfile
import urllib.parse
import urllib.request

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


def page(key, cursor):
    q = {"limit": PAGE}
    if cursor:
        q["cursor"] = cursor
    req = urllib.request.Request("%s/agent/runs?%s" % (EXA, urllib.parse.urlencode(q)),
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


if __name__ == "__main__":
    try:
        main()
    except OSError as e:  # includes URLError, HTTPError and timeouts; the next tick tries again
        sys.exit("%s: %s" % (type(e).__name__, e))

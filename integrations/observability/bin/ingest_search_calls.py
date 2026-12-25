#!/usr/bin/env python3
"""Send logged Exa calls that are not Agent runs (/search, /contents, /answer, ...) to Langfuse and ClickStack.

scripts/exa_lab.py appends one JSON line per call to <EXA_OBS_CALLS>/<UTC month>.jsonl when that
directory is set. Agent, Websets and Monitor calls are never logged there: ingest_agent_runs.py already
imports Agent runs, so nothing is counted twice.

  - one trace per lab process ("run" in the log), one child span per call
  - start and end times are the measured ones; cost is the response's costDollars.total
  - the log holds the request, and titles, URLs, dates and a short excerpt of the results. It is private:
    keep it out of any repository, and send it only to a stack you alone can read.

Stdlib only. IDs come from the log lines, so re-running updates instead of duplicating.

Env: as in ingest_agent_runs.py.
Usage: ingest_search_calls.py CALLS_DIR [--dry-run | --trace-ids]
"""
import base64
import datetime as dt
import glob
import importlib.util
import json
import os
import sys

_spec = importlib.util.spec_from_file_location(
    "ingest_agent_runs", os.path.join(os.path.dirname(os.path.abspath(__file__)), "ingest_agent_runs.py"))
base = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(base)
A = base.otlp_attr

SERVICE = "exa-search-calls"
BATCH = 200  # spans per request


def load(calls_dir):
    """{run id: [call, ...]} in call order. A torn last line (a call being written) is skipped."""
    runs = {}
    for f in sorted(glob.glob(os.path.join(calls_dir, "*.jsonl"))):
        with open(f, encoding="utf-8") as fh:
            for line in fh:
                try:
                    c = json.loads(line)
                    c["_start"] = base.parse_ts(c["start"])
                    c["_end"] = c["_start"] + dt.timedelta(milliseconds=c["ms"])
                    runs.setdefault(c["run"], []).append(c)
                except (ValueError, KeyError, TypeError, AttributeError):
                    print("skipped one unreadable line in", os.path.basename(f), file=sys.stderr)
    return runs


def kind(c):
    return c["path"].strip("/").split("/")[0].split("?")[0]


def spans_for(run, calls, langfuse):
    tid = base.hid("exa-calls", run)
    root = base.hid("root", tid, n=16)
    job = calls[0]["job"]
    cost = round(sum(c["cost"] for c in calls), 6)
    failed = sum(1 for c in calls if c["status"] >= 400)
    meta = {"calls": len(calls), "failed": failed, "cost_total": cost, "timing": "measured"}
    common = [A("langfuse.trace.name", job), A("langfuse.user.id", job.split("/")[0])] if langfuse else []

    a = [A("exa.job", job)] + [A("exa.job." + k, v) for k, v in meta.items()] + common
    if langfuse:
        inp = {"calls": [c.get("label") or kind(c) for c in calls]}
        a += [A("langfuse.trace.tags", ["exa-search"]), A("langfuse.trace.input", inp), A("langfuse.trace.output", meta),
              A("langfuse.observation.input", inp), A("langfuse.observation.output", meta)]
    out = [{"traceId": tid, "spanId": root, "name": job, "kind": 1,
            "startTimeUnixNano": base.ns(min(c["_start"] for c in calls)),
            "endTimeUnixNano": base.ns(max(c["_end"] for c in calls)), "attributes": a, "status": {"code": 1}}]

    for i, c in enumerate(calls):
        req = c.get("request") or {}
        res = c.get("results") or []
        bad = c["status"] >= 400
        model = "exa-%s/%s" % (kind(c), req.get("type") or "default")
        m = {"endpoint": c["path"], "label": c.get("label") or "", "http_status": c["status"], "latency_ms": c["ms"],
             "cost_total": c["cost"], "results": len(res), "model": model}
        for k in ("query", "type", "startPublishedDate", "endPublishedDate"):
            if isinstance(req.get(k), str):
                m[k] = req[k]
        if c.get("requestId"):
            m["request_id"] = c["requestId"]
        a = [A("exa.job", job)] + [A("exa." + k, v) for k, v in m.items()]
        a.append(A("exa.result_urls", [r.get("url") for r in res]))
        if langfuse:
            outp = {"results": res}
            if c.get("answer"):
                outp["answer_text"] = c["answer"]
            if c.get("error"):
                outp["error"] = c["error"]
            a += common + [A("langfuse.observation.type", "generation"), A("langfuse.observation.model.name", model),
                           A("langfuse.observation.cost_details", {"total": c["cost"]}),
                           A("langfuse.observation.input", req), A("langfuse.observation.output", outp),
                           A("langfuse.observation.level", "ERROR" if bad else "DEFAULT"),
                           A("langfuse.observation.status_message", "HTTP %d" % c["status"])]
            a += [A("langfuse.observation.metadata." + k, v) for k, v in m.items()]
        out.append({"traceId": tid, "spanId": base.hid("call", tid, i, n=16), "parentSpanId": root,
                    "name": "exa." + kind(c), "kind": 3, "startTimeUnixNano": base.ns(c["_start"]),
                    "endTimeUnixNano": base.ns(c["_end"]), "attributes": a, "status": {"code": 2 if bad else 1}})
    return out


def send(url, spans, headers):
    st = None
    for i in range(0, len(spans), BATCH):
        body = {"resourceSpans": [{"resource": {"attributes": [A("service.name", SERVICE)]},
                                   "scopeSpans": [{"scope": {"name": "ingest_search_calls"},
                                                   "spans": spans[i:i + BATCH]}]}]}
        st = base.post(url, body, headers)[0]
    return st


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if not args:
        sys.exit(__doc__)
    runs = load(args[0])
    if "--trace-ids" in sys.argv:
        for r in runs:
            print(base.hid("exa-calls", r))
        return
    n = sum(map(len, runs.values()))
    print("search traces=%d calls=%d cost=%.6f" % (len(runs), n, sum(c["cost"] for v in runs.values() for c in v)))
    if "--dry-run" in sys.argv or not runs:
        return
    tok = base64.b64encode(("%s:%s" % (os.environ["LANGFUSE_PUBLIC_KEY"],
                                       os.environ["LANGFUSE_SECRET_KEY"])).encode()).decode()
    print("langfuse otel (search):", send(
        os.environ["LANGFUSE_HOST"].rstrip("/") + "/api/public/otel/v1/traces",
        [s for r, c in runs.items() for s in spans_for(r, c, True)],
        {"Authorization": "Basic " + tok, "x-langfuse-ingestion-version": "4"}))
    if os.environ.get("OTLP_ENDPOINT"):
        print("clickstack otlp (search):", send(
            os.environ["OTLP_ENDPOINT"].rstrip("/") + "/v1/traces",
            [s for r, c in runs.items() for s in spans_for(r, c, False)],
            {"Authorization": os.environ["OTLP_AUTH"]} if os.environ.get("OTLP_AUTH") else {}))


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Back-fill saved Exa Agent run results into Langfuse (and optionally ClickStack via OTLP).

Langfuse v4 (checked 2026-12-20): spans go to /api/public/otel/v1/traces with
x-langfuse-ingestion-version: 4 (the only path that keeps explicit start/end times; the
legacy /api/public/ingestion returns 400 in events_only mode); scores go to /api/public/scores.

Design (https://exa.litkhai.dev/integrations/langfuse-clickstack/):
  - one trace per job  = one saved lab result file (track/lab)
  - one span per run   = one Agent run record inside that file
  - scores per run     = grounded_high_ratio, null_fields, uncited_fields, found_ratio
                         (only those the saved record lets us compute; the rest are skipped)
  - no result bodies: rows, companies, accounts and structured output are never sent,
    only counts and ratios. Real people's names can appear in results.

Stdlib only, Python 3.8+. IDs are derived from the file path and the record's position,
so re-running updates the same traces instead of duplicating them.

Env:
  LANGFUSE_HOST, LANGFUSE_PUBLIC_KEY, LANGFUSE_SECRET_KEY   (required unless --dry-run)
  OTLP_ENDPOINT   e.g. http://127.0.0.1:4318  (optional: also send spans to the ClickStack collector)
  OTLP_AUTH       value for the collector's Authorization header (optional)

Usage:
  ingest_agent_runs.py RESULTS_ROOT [--dry-run]
"""
import base64
import datetime as dt
import glob
import hashlib
import json
import os
import sys
import urllib.request

SKIP_KEYS = {"rows", "companies", "accounts", "structured", "results", "urls", "links",
             "null_paths_sample", "ungrounded_paths_sample", "grounding", "grounding_urls",
             "citation_domains", "shared_names", "output_keys", "run_keys", "created_keys",
             "content_keys", "response_keys", "event_types", "keys", "structured_keys"}
NUM_KEYS = ("wall_s", "create_ms", "citations", "grounding_items", "grounding_entries",
            "rows_sent", "rows_back", "rows_in", "fields_filled", "fields_possible",
            "structured_leaves", "null_leaves", "ungrounded_leaves",
            "grounding_without_citations", "text_chars", "events", "cost")
STR_KEYS = ("run_id", "status", "run_status", "stopReason", "effort", "option", "value",
            "approach", "grounding_level", "error")


def hid(*parts, n=32):
    return hashlib.sha256("|".join(map(str, parts)).encode()).hexdigest()[:n]


def parse_ts(s):
    """'2026-12-14T14:07:39Z' or '2026-12-14T14:07:39.143Z' (also +00:00) -> aware UTC datetime."""
    s = s.strip().replace("Z", "+00:00")
    if "." in s:
        head, rest = s.split(".", 1)
        frac = rest[:len(rest) - len(rest.lstrip("0123456789"))]  # not the digits of "+00:00"
        tz = rest[len(frac):]
        s = "%s.%s%s" % (head, (frac + "000000")[:6], tz)
    t = dt.datetime.fromisoformat(s)
    return (t if t.tzinfo else t.replace(tzinfo=dt.timezone.utc)).astimezone(dt.timezone.utc)


def iso(t):
    return t.strftime("%Y-%m-%dT%H:%M:%S.%f")[:-3] + "Z"


def is_agent_run(o):
    if not isinstance(o, dict) or "trigger_status" in o:   # monitor records look similar
        return False
    return ("stopReason" in o or "run_status" in o) and any(k in o for k in ("costDollars", "cost", "usage"))


def find_runs(o, path="notes"):
    if isinstance(o, dict):
        if is_agent_run(o):
            yield path, o
            return
        for k, v in o.items():
            yield from find_runs(v, path + "." + k)
    elif isinstance(o, list):
        for i, v in enumerate(o):
            yield from find_runs(v, "%s[%d]" % (path, i))


def scores_for(r):
    s = {}
    conf = r.get("confidence")
    if isinstance(conf, dict) and sum(v for v in conf.values() if isinstance(v, (int, float))):
        tot = sum(v for v in conf.values() if isinstance(v, (int, float)))
        s["grounded_high_ratio"] = round(conf.get("high", 0) / tot, 4)
    if isinstance(r.get("null_leaves"), int):
        s["null_fields"] = r["null_leaves"]
    elif isinstance(r.get("fields_possible"), int) and isinstance(r.get("fields_filled"), int):
        s["null_fields"] = r["fields_possible"] - r["fields_filled"]
    if isinstance(r.get("grounding_without_citations"), int):
        s["uncited_fields"] = r["grounding_without_citations"]
    rows = r.get("rows")
    if isinstance(rows, list) and rows and all(isinstance(x, dict) and "verdict" in x for x in rows):
        found = sum(1 for x in rows if x["verdict"] not in ("none_found", "not_found", None))
        s["found_ratio"] = round(found / len(rows), 4)
    return s


def summarize(r, parent_notes):
    m = {k: r[k] for k in STR_KEYS if k in r and r[k] is not None}
    m.update({k: r[k] for k in NUM_KEYS if isinstance(r.get(k), (int, float))})
    if "effort" not in m and isinstance(parent_notes.get("effort"), str):
        m["effort"] = parent_notes["effort"]
    cd = r.get("costDollars") or {}
    if isinstance(cd, dict):
        for k in ("total", "agentCompute", "search"):
            if isinstance(cd.get(k), (int, float)):
                m["cost_" + k] = cd[k]
    if "cost_total" not in m and isinstance(r.get("cost"), (int, float)):
        m["cost_total"] = r["cost"]
    us = r.get("usage") or {}
    if isinstance(us, dict):
        for k in ("searches", "agentComputeUnits"):
            if isinstance(us.get(k), (int, float)):
                m["usage_" + k] = us[k]
    if isinstance(r.get("rows"), list):
        m["rows_count"] = len(r["rows"])
    return m


def job_input(notes):
    """Query and schema summary only (public lab prompts), never results."""
    inp = {}
    q = notes.get("task") or (notes.get("base") or {}).get("query") or notes.get("query")
    if isinstance(q, str):
        inp["query"] = q[:300]
    sch = notes.get("schema")
    if isinstance(sch, dict) and isinstance(sch.get("properties"), dict):
        inp["schema_fields"] = sorted(sch["properties"].keys())
    for k in ("batch_size", "approach", "effort"):
        if isinstance(notes.get(k), (str, int)):
            inp[k] = notes[k]
    return inp


def schema_fields(sch, prefix="", depth=0):
    """Field names of a JSON Schema, one level into arrays of objects: accounts[].verdict, ..."""
    if not isinstance(sch, dict):
        return []
    if isinstance(sch.get("items"), dict) and not sch.get("properties"):
        return schema_fields(sch["items"], prefix, depth)
    props = sch.get("properties")
    if not isinstance(props, dict):
        return []
    out = []
    for k in sorted(props):
        v = props[k] if isinstance(props[k], dict) else {}
        item = v.get("items") if isinstance(v.get("items"), dict) else None
        if depth < 2 and item and isinstance(item.get("properties"), dict):
            out += schema_fields(item, prefix + k + "[].", depth + 1)
        else:
            out.append(prefix + k)
    return out


def run_input(r):
    """The request of one run, when the result file kept it: public lab prompt, effort, schema field names.
    Never the answer. Records that kept no request give {} (Langfuse then shows an empty input)."""
    inp = {}
    for k in ("label", "effort"):
        if isinstance(r.get(k), str):
            inp[k] = r[k]
    q = r.get("query") or r.get("task") or r.get("instructions")
    if isinstance(q, str):
        inp["query"] = q[:500]
    if isinstance(r.get("input_rows"), int):
        inp["input_rows"] = r["input_rows"]
    sch = r.get("outputSchema") or r.get("schema")
    if isinstance(sch, dict):
        fields = schema_fields(sch)
        if fields:
            inp["schema_fields"] = fields
    return inp


# Optional full output (opt-in). Result files in a public repository keep only summary numbers. When
# EXA_OBS_OUTPUTS names a private directory of full run responses (<run_id>.json, written by
# bin/fetch_outputs.py), a run's Output carries {"summary": ..., "structured", "text", "grounding"} and its
# Input carries the full request. Leave it unset and only summaries are sent. Use it only with a stack you
# alone can read: answers can hold real people's names.
OUTPUTS = os.path.expanduser(os.environ.get("EXA_OBS_OUTPUTS", ""))


def full_run(rid):
    if not OUTPUTS or not rid:
        return None
    path = os.path.join(OUTPUTS, rid + ".json")
    if not os.path.exists(path):
        return None
    try:
        return json.load(open(path, encoding="utf-8"))
    except ValueError:
        return None


def shape_summary(doc):
    """Numbers that describe an answer without its content."""
    out = (doc or {}).get("output") or {}
    leaves = nulls = 0
    verdicts = {}

    def walk(x):
        nonlocal leaves, nulls
        if isinstance(x, dict):
            for k, v in x.items():
                if k == "verdict" and isinstance(v, str):
                    verdicts[v] = verdicts.get(v, 0) + 1
                walk(v)
        elif isinstance(x, list):
            for v in x:
                walk(v)
        else:
            leaves += 1
            nulls += x is None
    walk(out.get("structured"))
    g = out.get("grounding") or []
    conf = {}
    for e in g if isinstance(g, list) else []:
        c = str((e or {}).get("confidence"))
        conf[c] = conf.get(c, 0) + 1
    res = {"structured_leaves": leaves, "null_leaves": nulls, "grounding_entries": len(g) if isinstance(g, list) else 0,
           "grounding_confidence": conf,
           "uncited_entries": sum(1 for e in g if isinstance(e, dict) and not e.get("citations")) if isinstance(g, list) else 0,
           "citations": sum(len(e.get("citations") or []) for e in g if isinstance(e, dict)) if isinstance(g, list) else 0}
    if verdicts:
        res["verdicts"] = verdicts
    return res


EFFORTS = ("minimal", "low", "medium", "high")


def load_rereads(files, root):
    """Grounding stats from GET /agent/runs/{id} re-reads (files whose top level is a `runs`
    list with `source` pointers, e.g. agent/results/reading-results.json), keyed by source file."""
    by_src = {}
    for f in files:
        try:
            d = json.load(open(f))
        except ValueError:
            continue
        if isinstance(d, dict) and "track" not in d and isinstance(d.get("runs"), list):
            for r in d["runs"]:
                if isinstance(r, dict) and r.get("source"):
                    by_src.setdefault(r["source"], []).append(r)
    return by_src


def merge_reread(rel, runs, rereads):
    """Attach a re-read to its run: by run id, or when the source file holds exactly one run."""
    extra = rereads.get(rel, [])
    by_id = {x.get("id"): x for x in extra}
    out = []
    for path, r in runs:
        x = by_id.get(r.get("run_id"))
        if x is None and len(runs) == 1 and len(extra) == 1:
            x = extra[0]
        if x is not None:
            r = dict(r)
            for k, v in x.items():
                if k not in ("source", "id") and k not in r:
                    r[k] = v
            r.setdefault("run_id", x.get("id"))
        out.append((path, r))
    return out


def build(root):
    file_t0 = {}
    """Return (langfuse_events, otlp_spans, summary_rows)."""
    events, spans, rows = [], [], []
    files = sorted(f for f in glob.glob(os.path.join(root, "**", "results", "*.json"), recursive=True)
                   if "node_modules" not in f and not os.path.basename(f).startswith("."))
    rereads = load_rereads(files, root)
    for f in files:
        rel = os.path.relpath(f, root)
        try:
            d = json.load(open(f))
        except ValueError:
            continue
        if not isinstance(d, dict) or "ran_utc" not in d or "track" not in d:
            continue
        notes = d.get("notes") if isinstance(d.get("notes"), dict) else {}
        runs = merge_reread(rel, list(find_runs(notes)), rereads)
        runs = [(p, dict(r, effort=p.rsplit(".", 1)[-1]) if "effort" not in r and p.rsplit(".", 1)[-1] in EFFORTS else r)
                for p, r in runs]
        if not runs:
            continue
        t0 = parse_ts(d["ran_utc"])
        trace_id = hid("trace", rel)
        file_t0[trace_id] = (t0, rel)
        name = "%s/%s" % (d.get("track", "?"), d.get("lab", "?"))
        efforts = sorted({summarize(r, notes).get("effort") for _, r in runs} - {None})
        total_cost = round(sum(summarize(r, notes).get("cost_total", 0) for _, r in runs), 6)
        tmeta = {"source_file": rel, "track": d.get("track"), "lab": d.get("lab"), "runs": len(runs),
                 "efforts": efforts, "job_cost_total": total_cost, "file_cost_total": d.get("cost_total"),
                 "replayed": True, "timing": "run createdAt/completedAt when present, else file ran_utc + wall_s"}
        if isinstance(notes.get("batch_size"), int):
            tmeta["batch_size"] = notes["batch_size"]
        trace_ev = {"id": hid("ev", trace_id), "type": "trace-create", "timestamp": iso(t0),
                       "body": {"id": trace_id, "name": name, "timestamp": iso(t0),
                                "input": job_input(notes) or {"runs": [run_input(r) for _, r in runs if run_input(r)]},
                                "output": {"runs": len(runs), "cost_total": total_cost},
                                "metadata": tmeta,
                                "tags": ["exa-agent-run", "replay", d.get("track", "?")] + ["effort:" + e for e in efforts]}}
        events.append(trace_ev)
        first = t0
        for i, (path, r) in enumerate(runs):
            m = summarize(r, notes)
            m["record_path"] = path
            sc = scores_for(r)
            m["scores_computed"] = sorted(sc)
            obs_id = hid("obs", rel, path, n=16)
            # Server times when the record has them (GET /agent/runs gives createdAt/completedAt);
            # otherwise the file's ran_utc plus the client-measured wall_s.
            start = parse_ts(r["createdAt"]) if isinstance(r.get("createdAt"), str) else t0
            if isinstance(r.get("completedAt"), str):
                end = parse_ts(r["completedAt"])
            else:
                end = start + dt.timedelta(seconds=float(m.get("wall_s") or 0))
            m["timing"] = "server createdAt/completedAt" if isinstance(r.get("createdAt"), str) else "file ran_utc + wall_s"
            first = min(first, start)
            status = m.get("status") or m.get("run_status")
            level = "DEFAULT" if status in ("completed", None) else "WARNING"
            events.append({"id": hid("ev", obs_id), "type": "span-create", "timestamp": iso(start),
                           "body": {"id": obs_id, "traceId": trace_id, "name": "exa.agent.run",
                                    "startTime": iso(start), "endTime": iso(end), "level": level,
                                    "statusMessage": m.get("stopReason") or status,
                                    "metadata": m,
                                    "output": {k: m[k] for k in ("status", "run_status", "stopReason", "cost_total",
                                                                 "rows_count", "rows_back", "citations") if k in m}}})
            for sname, val in sc.items():
                events.append({"id": hid("ev", obs_id, sname), "type": "score-create", "timestamp": iso(end),
                               "body": {"id": hid("score", obs_id, sname), "traceId": trace_id,
                                        "observationId": obs_id, "name": sname, "value": val,
                                        "dataType": "NUMERIC", "comment": "replayed from " + rel,
                                        # without this the score is stamped at push time, so every score sits on one day
                                        "timestamp": iso(end)}})
            ri = run_input(r)
            if m.get("effort") and "effort" not in ri:
                ri["effort"] = m["effort"]
            if ri:
                events[-1 - len(sc)]["body"]["input"] = ri
            m["_input"] = ri
            spans.append((trace_id, obs_id, name, start, end, m, sc))
            rows.append((rel, path, m.get("effort"), m.get("stopReason"), m.get("cost_total"), sc))
        # the job (root span) starts at its earliest run, so server-timed runs never start before it
        trace_ev["timestamp"] = trace_ev["body"]["timestamp"] = iso(first)
    # The same run can sit in several files (a lab file and the GET /agent/runs history). Langfuse sums
    # cost over generations, so only one copy carries it: the one from the earliest file (ran_utc, path).
    owner = {}
    for trace_id, obs_id, job, start, end, m, sc in spans:
        rid = m.get("run_id")
        if rid and (rid not in owner or file_t0[trace_id] < file_t0[owner[rid][0]]):
            owner[rid] = (trace_id, obs_id)
    # A record without run_id cannot be matched to its other copies (the history lists every run on the
    # key), so it keeps its cost in metadata but is not counted. Counted cost then equals the key's ledger.
    effort = {m["run_id"]: m["effort"] for *_, m, sc in spans if m.get("run_id") and m.get("effort")}
    for trace_id, obs_id, job, start, end, m, sc in spans:
        rid = m.get("run_id")
        m["cost_counted"] = bool(rid) and owner[rid] == (trace_id, obs_id)
        if rid and "effort" not in m and rid in effort:
            m["effort"] = effort[rid]
        if m.get("effort") and "effort" not in m.get("_input", {}):
            m["_input"] = dict(m.get("_input") or {}, effort=m["effort"])
    return events, spans, rows


def post(url, body, headers):
    req = urllib.request.Request(url, data=json.dumps(body).encode(), method="POST",
                                 headers=dict({"Content-Type": "application/json"}, **headers))
    with urllib.request.urlopen(req, timeout=60) as resp:
        raw = resp.read()
        try:
            return resp.status, json.loads(raw or b"{}")
        except ValueError:
            return resp.status, raw[:200]


def otlp_attr(k, v):
    if isinstance(v, bool):
        return {"key": k, "value": {"boolValue": v}}
    if isinstance(v, int):
        return {"key": k, "value": {"intValue": str(v)}}
    if isinstance(v, float):
        return {"key": k, "value": {"doubleValue": v}}
    if isinstance(v, list):
        return {"key": k, "value": {"arrayValue": {"values": [{"stringValue": str(x)} for x in v]}}}
    if isinstance(v, dict):
        v = json.dumps(v, ensure_ascii=False)
    return {"key": k, "value": {"stringValue": str(v)}}


def ns(t):
    return str(int(t.timestamp() * 1e9))


def otlp_spans(events, spans, langfuse):
    """Job root span + one child span per run. Langfuse reads langfuse.* attributes
    (https://langfuse.com/integrations/native/opentelemetry); ClickStack keeps exa.* attributes."""
    traces = {e["body"]["id"]: e["body"] for e in events if e["type"] == "trace-create"}
    ends = {}
    for trace_id, obs_id, job, start, end, m, sc in spans:
        ends[trace_id] = max(ends.get(trace_id, end), end)
    out = []
    for tid, t in traces.items():
        root = hid("root", tid, n=16)
        start = parse_ts(t["timestamp"])
        a = [otlp_attr("exa.job", t["name"])] + [otlp_attr("exa.job." + k, v) for k, v in t["metadata"].items()]
        if langfuse:
            # user = lab area (agent, demos, options, ...) so the "by user" charts group by area, not "Unknown"
            a += [otlp_attr("langfuse.user.id", t["name"].split("/")[0])]
            a += [otlp_attr("langfuse.trace.name", t["name"]), otlp_attr("langfuse.trace.tags", t["tags"]),
                  otlp_attr("langfuse.trace.input", t["input"]), otlp_attr("langfuse.trace.output", t["output"]),
                  otlp_attr("langfuse.observation.input", t["input"]),
                  otlp_attr("langfuse.observation.output", t["output"])]
            a += [otlp_attr("langfuse.trace.metadata." + k, v) for k, v in t["metadata"].items()]
        out.append({"traceId": tid, "spanId": root, "name": t["name"], "kind": 1,
                    "startTimeUnixNano": ns(start), "endTimeUnixNano": ns(ends.get(tid, start)),
                    "attributes": a, "status": {"code": 1}})
    for trace_id, obs_id, job, start, end, m, sc in spans:
        st = m.get("status") or m.get("run_status")
        bad = st not in ("completed", None)
        a = [otlp_attr("exa.job", job)] + [otlp_attr("exa." + k, v) for k, v in m.items() if not k.startswith("_")]
        a += [otlp_attr("exa.score." + k, v) for k, v in sc.items()]
        if langfuse:
            outp = {k: m[k] for k in ("status", "run_status", "stopReason", "cost_total", "rows_count",
                                      "rows_back", "citations") if k in m}
            a += [otlp_attr("langfuse.observation.metadata." + k, v) for k, v in m.items() if not k.startswith("_")]
            if m.get("_input"):
                a.append(otlp_attr("langfuse.observation.input", m["_input"]))
            # Langfuse v4 stores trace_name per observation row; without this, run rows show as "Unknown".
            a.append(otlp_attr("langfuse.trace.name", job))
            a.append(otlp_attr("langfuse.user.id", job.split("/")[0]))
            cost = {k[5:]: m[k] for k in m if k.startswith("cost_") and k != "cost_counted"
                    and isinstance(m[k], (int, float))}
            if m.get("cost_counted") and cost:
                # Langfuse counts cost only on generation/embedding observations (cost_details, USD).
                usage = {k[6:]: m[k] for k in m if k.startswith("usage_") and isinstance(m[k], (int, float))}
                a += [otlp_attr("langfuse.observation.type", "generation"),
                      otlp_attr("langfuse.observation.model.name", "exa-agent/" + (m.get("effort") or "unknown")),
                      otlp_attr("langfuse.observation.cost_details", cost)]
                if usage:
                    a.append(otlp_attr("langfuse.observation.usage_details", usage))
            else:
                a.append(otlp_attr("langfuse.observation.type", "span"))
            full = full_run(m.get("run_id"))
            if full:
                outp = {"summary": dict(outp, **shape_summary(full))}
                fo = full.get("output") or {}
                # Keys chosen so Langfuse renders a JSON view: a top-level "text" turns the panel into a chat
                # bubble that hides the summary, the structured answer and the grounding.
                for src, dst in (("structured", "structured"), ("text", "answer_text"), ("grounding", "grounding")):
                    if fo.get(src) is not None:
                        outp[dst] = fo[src]
                if isinstance(full.get("request"), dict):
                    a.append(otlp_attr("langfuse.observation.input",
                                       dict(m.get("_input") or {}, request=full["request"])))
            a += [otlp_attr("langfuse.observation.output", outp),
                  otlp_attr("langfuse.observation.level", "WARNING" if bad else "DEFAULT"),
                  otlp_attr("langfuse.observation.status_message", m.get("stopReason") or st or "")]
        out.append({"traceId": trace_id, "spanId": obs_id, "parentSpanId": hid("root", trace_id, n=16),
                    "name": "exa.agent.run", "kind": 3, "startTimeUnixNano": ns(start),
                    "endTimeUnixNano": ns(end), "attributes": a, "status": {"code": 2 if bad else 1}})
    return {"resourceSpans": [{"resource": {"attributes": [otlp_attr("service.name", "exa-agent-runs"),
                                                           otlp_attr("deployment.environment", "replay")]},
                               "scopeSpans": [{"scope": {"name": "ingest_agent_runs"}, "spans": out}]}]}


def send_langfuse(events, spans):
    host = os.environ["LANGFUSE_HOST"].rstrip("/")
    tok = base64.b64encode(("%s:%s" % (os.environ["LANGFUSE_PUBLIC_KEY"], os.environ["LANGFUSE_SECRET_KEY"])).encode()).decode()
    auth = {"Authorization": "Basic " + tok}
    st, res = post(host + "/api/public/otel/v1/traces", otlp_spans(events, spans, True),
                   dict(auth, **{"x-langfuse-ingestion-version": "4"}))
    print("langfuse otel:", st)
    ok = 0
    for e in events:
        if e["type"] != "score-create":
            continue
        b = dict(e["body"])
        st, res = post(host + "/api/public/scores", b, auth)
        ok += st in (200, 201, 202)
    print("langfuse scores accepted:", ok)


def send_otlp(events, spans):
    ep = os.environ["OTLP_ENDPOINT"].rstrip("/") + "/v1/traces"
    hdr = {"Authorization": os.environ["OTLP_AUTH"]} if os.environ.get("OTLP_AUTH") else {}
    return post(ep, otlp_spans(events, spans, False), hdr)[0]


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if not args:
        sys.exit(__doc__)
    events, spans, rows = build(args[0])
    if "--trace-ids" in sys.argv:  # used by exa-obs-push to clear ClickStack rows before a re-send
        for e in events:
            if e["type"] == "trace-create":
                print(e["body"]["id"])
        return
    traces = sum(1 for e in events if e["type"] == "trace-create")
    nscores = sum(1 for e in events if e["type"] == "score-create")
    print("traces=%d spans=%d scores=%d" % (traces, len(spans), nscores))
    by = {}
    for *_, sc in rows:
        for k in sc:
            by[k] = by.get(k, 0) + 1
    print("runs with each score:", json.dumps(by, sort_keys=True))
    if "--dry-run" in sys.argv:
        return
    send_langfuse(events, spans)
    if os.environ.get("OTLP_ENDPOINT"):
        print("clickstack otlp:", send_otlp(events, spans))


if __name__ == "__main__":
    main()

"""Two Exa Agent runs on a general topic (executive-change signals for public-company accounts; batch of 1 vs 3) whose result records keep the request (query, effort, schema, input row count),
to check how Langfuse shows Input (#74). Run 2026-12-20, $0.05. Estimate $0.05 (2 low runs), cap $0.06.

    python3 agent/input_test.py     -> agent/results/input-test.json
"""
import sys, time
from pathlib import Path
REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "scripts")); sys.path.insert(0, str(REPO / "agent"))
from exa_lab import Lab, spent  # noqa: E402
import agent_report  # noqa: E402

CAP = 0.06
RUNS = [
    {"label": "exec-signals-1", "effort": "low",
     "query": 'For each public company in the input, find C-level or VP-level executive changes (hires, departures, role changes) announced in the last 90 days. Normalize each title (e.g. CFO, CTO, VP Sales). Set verdict to found when at least one change is sourced, none_found when sources show none, cannot_verify otherwise.',
     "input": {"data": [{"company": "Snowflake", "domain": "snowflake.com"}]},
     "outputSchema": {"type": "object", "properties": {"accounts": {"type": "array", "items": {
         "type": "object", "properties": {
             "company": {"type": "string"},
             "verdict": {"type": "string", "enum": ["found", "none_found", "cannot_verify"]},
             "signals": {"type": "array", "items": {"type": "object", "properties": {
                 "type": {"type": "string", "enum": ["exec_hire", "exec_departure", "exec_role_change"]},
                 "title": {"type": "string"},
                 "date": {"type": ["string", "null"]},
                 "source_url": {"type": "string"}},
                 "required": ["type", "title", "date", "source_url"]}}},
         "required": ["company", "verdict", "signals"]}}},
         "required": ["accounts"]}},
    {"label": "exec-signals-3", "effort": "low",
     "query": 'For each public company in the input, find C-level or VP-level executive changes (hires, departures, role changes) announced in the last 90 days. Normalize each title (e.g. CFO, CTO, VP Sales). Set verdict to found when at least one change is sourced, none_found when sources show none, cannot_verify otherwise.',
     "input": {"data": [{"company": "Datadog", "domain": "datadoghq.com"}, {"company": "MongoDB", "domain": "mongodb.com"},
                        {"company": "Okta", "domain": "okta.com"}]},
     "outputSchema": {"type": "object", "properties": {"accounts": {"type": "array", "items": {
         "type": "object", "properties": {
             "company": {"type": "string"},
             "verdict": {"type": "string", "enum": ["found", "none_found", "cannot_verify"]},
             "signals": {"type": "array", "items": {"type": "object", "properties": {
                 "type": {"type": "string", "enum": ["exec_hire", "exec_departure", "exec_role_change"]},
                 "title": {"type": "string"},
                 "date": {"type": ["string", "null"]},
                 "source_url": {"type": "string"}},
                 "required": ["type", "title", "date", "source_url"]}}},
         "required": ["company", "verdict", "signals"]}}},
         "required": ["accounts"]}},
]


def one(lab, spec):
    body = {k: spec[k] for k in ("query", "effort", "outputSchema", "input") if k in spec}
    body["metadata"] = {"lab": "input-test"}
    s, r, _ = lab.call("POST", "/agent/runs", body, label=spec["label"] + " create")
    rid = (r or {}).get("id")
    if not rid:
        return {"label": spec["label"], "effort": spec["effort"], "query": spec["query"], "error": s}
    created = float(((r or {}).get("costDollars") or {}).get("total") or 0)
    t0 = time.time()
    for _ in range(150):
        if (r or {}).get("status") in ("completed", "failed", "cancelled"):
            break
        time.sleep(4)
        _, r, _ = lab.call("GET", f"/agent/runs/{rid}", label=spec["label"] + " poll")
    final = float(((r or {}).get("costDollars") or {}).get("total") or 0)
    if final > created:
        lab.charge(round(final - created, 6), spec["label"] + " (final minus create)")
    rep = agent_report.report(r or {})
    return {"label": spec["label"], "run_id": rid, "effort": spec["effort"],
            # the request, kept so the importer can show it as the run's Input
            "query": spec["query"], "outputSchema": spec["outputSchema"],
            "input_rows": len(spec.get("input", {}).get("data", [])) or None,
            "createdAt": (r or {}).get("createdAt"), "completedAt": (r or {}).get("completedAt"),
            "status": rep["status"], "stopReason": rep["stopReason"],
            "costDollars": (r or {}).get("costDollars"), "usage": (r or {}).get("usage"),
            "wall_s": round(time.time() - t0, 1), "null_leaves": rep["null_leaves"],
            "grounding_entries": rep["grounding_entries"],
            "grounding_without_citations": rep["grounding_without_citations"],
            "confidence": rep["confidence"], "citations": rep["citations"],
            "grounding_level": rep["grounding_level"]}


if __name__ == "__main__":
    print(f"estimate $0.050, cap ${CAP:.2f}, ledger now ${spent():.4f}", file=sys.stderr)
    lab = Lab("agent", "input-test")
    lab.notes = {"runs": []}
    for spec in RUNS:
        lab.notes["runs"].append(one(lab, spec))
        if sum(c["cost"] for c in lab.calls) > CAP:
            print("cap reached; stopping", file=sys.stderr); break
    lab.save()

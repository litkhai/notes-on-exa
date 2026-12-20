"""Exa Agent runs for the Langfuse + ClickStack write-up (#67).

  python3 agent/obs_demo.py run       four new runs at fixed effort (about $0.074, cap $0.10)
  python3 agent/obs_demo.py history   every Agent run on this key, numbers only (free GET /agent/runs)
  python3 agent/obs_demo.py resave    add the request to the saved obs-demo runs from RUNS (no Exa call)

Results keep the run's status, stop reason, cost, usage and grounding counts, and the request
(query, effort, outputSchema, input row count) so Langfuse can show it as Input (#71). `run` also
keeps the structured answers, which are public facts about public projects. `history` keeps no
output, and keeps a run's query and schema only when the query appears in a file this repository
tracks: some runs on the key were made outside it. Input rows and system prompts are never kept.

Langfuse + ClickStack 글을 위한 Exa Agent 실행(#67). `run` 은 고정 effort 로 4회(약 $0.074, 상한 $0.10),
`history` 는 이 키의 Agent 실행 전부를 숫자로 남긴다(무료 GET /agent/runs). 요청(질문, effort, 스키마,
input 행 수)도 남겨 Langfuse Input 으로 보이게 한다(#71). history 는 질문이 저장소 파일에 있을 때만
질문과 스키마를 남긴다. input 행과 system prompt 는 남기지 않는다.
"""
from __future__ import annotations

import json
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from exa_lab import Lab, spent  # noqa: E402
import agent_report  # noqa: E402

CAP = 0.10
LAB_RUN, LAB_HISTORY = "obs-demo", "account-history"
META = {"lab": "obs-demo", "issue": "67"}

RUNS = [
    {"label": "fact", "effort": "minimal",
     "query": "In which file formats does Exa publish its public OpenAPI specification for the Exa API, and at what URLs?",
     "outputSchema": {"type": "object", "properties": {
         "formats": {"type": "array", "items": {"type": "string"}},
         "urls": {"type": "array", "items": {"type": "string"}}},
         "required": ["formats", "urls"]}},
    {"label": "nullable", "effort": "minimal",
     "query": "For the SQLite project: the year it was first released, its license, and the number of full-time "
              "employees of its developer. Use null for any value no public source states.",
     "outputSchema": {"type": "object", "properties": {
         "first_release_year": {"type": ["integer", "null"]},
         "license": {"type": ["string", "null"]},
         "full_time_employees": {"type": ["integer", "null"]}},
         "required": ["first_release_year", "license", "full_time_employees"]}},
    {"label": "rows", "effort": "low",
     "query": "For each open-source project in the input, find its latest stable release as of today and the date "
              "it was published. Set verdict to found when a release is found, none_found otherwise.",
     "input": {"data": [{"project": "PostgreSQL"}, {"project": "Redis"}, {"project": "curl"}]},
     "outputSchema": {"type": "object", "properties": {"projects": {"type": "array", "items": {
         "type": "object", "properties": {
             "project": {"type": "string"},
             "verdict": {"type": "string", "enum": ["found", "none_found"]},
             "latest_version": {"type": ["string", "null"]},
             "release_date": {"type": ["string", "null"]}},
         "required": ["project", "verdict", "latest_version", "release_date"]}}},
         "required": ["projects"]}},
    {"label": "grounded", "effort": "low",
     "query": "Which W3C Recommendations were published in November 2026? Give each title and its publication date.",
     "outputSchema": {"type": "object", "properties": {"recommendations": {"type": "array", "items": {
         "type": "object", "properties": {
             "title": {"type": "string"},
             "date": {"type": ["string", "null"]}},
         "required": ["title", "date"]}}},
         "required": ["recommendations"]}},
]
FIXED = {"minimal": 0.012, "low": 0.025}


def request_of(spec: dict) -> dict:
    """The request as kept in a result record: query, effort, schema, and a count of input rows (never the rows)."""
    rows = ((spec.get("input") or {}).get("data")) or []
    out = {k: spec[k] for k in ("query", "effort", "outputSchema") if k in spec}
    if rows:
        out["input_rows"] = len(rows)
    return out


def one(lab: Lab, spec: dict) -> dict:
    body = {k: spec[k] for k in ("query", "effort", "outputSchema", "input") if k in spec}
    body["metadata"] = META
    s, r, _ = lab.call("POST", "/agent/runs", body, label=f"{spec['label']} create")
    rid = (r or {}).get("id")
    if not rid:
        return {"label": spec["label"], "effort": spec["effort"], "error": r, "http": s}
    created = float((((r or {}).get("costDollars") or {}).get("total")) or 0)
    t0 = time.time()
    for _ in range(150):
        if (r or {}).get("status") in ("completed", "failed", "cancelled"):
            break
        time.sleep(4)
        try:  # status GETs are free; retry a timeout
            _, r, _ = lab.call("GET", f"/agent/runs/{rid}", label=f"{spec['label']} poll")
        except (TimeoutError, OSError) as e:
            print(f"  poll: {type(e).__name__}, retrying", file=sys.stderr)
    final = float((((r or {}).get("costDollars") or {}).get("total")) or 0)
    if final > created:
        lab.charge(round(final - created, 6), f"{spec['label']} (final costDollars minus create)")
    rep = agent_report.report(r or {})
    out = {"label": spec["label"], "run_id": rid, **request_of(spec),
           "status": rep["status"], "stopReason": rep["stopReason"],
           "costDollars": (r or {}).get("costDollars"), "usage": (r or {}).get("usage"),
           "wall_s": round(time.time() - t0, 1),
           "null_leaves": rep["null_leaves"], "grounding_entries": rep["grounding_entries"],
           "grounding_without_citations": rep["grounding_without_citations"],
           "confidence": rep["confidence"], "citations": rep["citations"],
           "grounding_level": rep["grounding_level"],
           "citation_domains": rep["citation_domains"],
           "structured": ((r or {}).get("output") or {}).get("structured")}
    rows = (out["structured"] or {}).get("projects") if spec["label"] == "rows" else None
    if isinstance(rows, list):
        out["rows"] = [{"project": x.get("project"), "verdict": x.get("verdict")} for x in rows]
    return out


def run():
    est = sum(FIXED[s["effort"]] for s in RUNS)
    print(f"estimate ${est:.3f}, cap ${CAP:.2f}, ledger now ${spent():.4f}", file=sys.stderr)
    lab = Lab("agent", LAB_RUN)
    lab.notes = {"issue": 67, "runs": []}
    for spec in RUNS:
        lab.notes["runs"].append(one(lab, spec))
        used = sum(c["cost"] for c in lab.calls)
        if used > CAP:
            print(f"cap reached (${used:.4f}); stopping", file=sys.stderr)
            break
    lab.save()


def resave():
    """Add the request to obs-demo.json's runs from RUNS, matched by label. No Exa call."""
    f = ROOT / "agent" / "results" / f"{LAB_RUN}.json"
    doc = json.loads(f.read_text())
    by = {s["label"]: s for s in RUNS}
    n = 0
    for r in doc["notes"]["runs"]:
        if r.get("label") in by:
            req = request_of(by[r["label"]])
            r.update({k: v for k, v in req.items()})
            n += 1
    doc["notes"]["request_added"] = "2026-12-20, from RUNS in agent/obs_demo.py (#71)"
    f.write_text(json.dumps(doc, ensure_ascii=False, indent=2) + "\n")
    print(f"request added to {n} runs in {f.relative_to(ROOT)}", file=sys.stderr)


def public_text() -> str:
    """Whitespace-normalized text of the files this repository tracks, to tell public lab prompts from others."""
    names = subprocess.run(["git", "-C", str(ROOT), "ls-files", "*.py", "*.md", "*.json", "*.sh"],
                           capture_output=True, text=True, check=True).stdout.split()
    text = "\n".join((ROOT / n).read_text(errors="ignore") for n in names
                     if n != f"agent/results/{LAB_HISTORY}.json" and (ROOT / n).is_file())
    return " ".join(text.replace('"\n', "").replace('" "', "").split())


def history():
    lab = Lab("agent", LAB_HISTORY)
    runs, cur = [], None
    while True:
        _, r, _ = lab.call("GET", "/agent/runs?limit=100" + (f"&cursor={cur}" if cur else ""), label="list runs")
        runs += (r or {}).get("data") or []
        cur = (r or {}).get("nextCursor")
        if not (r or {}).get("hasMore") or not cur:
            break

    def secs(a, b):
        try:
            f = lambda s: datetime.fromisoformat(s.replace("Z", "+00:00"))
            return round((f(b) - f(a)).total_seconds(), 1)
        except (TypeError, ValueError, AttributeError):
            return None

    pub = public_text()
    keep = []
    for x in sorted(runs, key=lambda x: x.get("createdAt") or ""):
        req = x.get("request") or {}
        q = req.get("query") or ""
        rows = (req.get("input") or {}).get("data") or []
        extra = {"input_rows": len(rows)} if rows else {}
        if q and " ".join(q.split())[:60] in pub:
            extra.update({k: req[k] for k in ("query", "outputSchema") if k in req})
        elif q:
            extra["query_withheld"] = True
        keep.append({"run_id": x.get("id"), "effort": req.get("effort"), **extra,
                     "status": x.get("status"), "stopReason": x.get("stopReason"),
                     "costDollars": x.get("costDollars"), "usage": x.get("usage"),
                     "createdAt": x.get("createdAt"), "completedAt": x.get("completedAt"),
                     "wall_s": secs(x.get("createdAt"), x.get("completedAt"))})
    lab.notes = {"issue": 67, "source": "GET /agent/runs, every page; no output kept. Query and schema kept only "
                 "when the query appears in a file this repository tracks (#71); input rows and system prompts never",
                 "runs_total": len(keep), "runs": keep}
    lab.save()


if __name__ == "__main__":
    {"run": run, "history": history, "resave": resave}.get(sys.argv[1] if len(sys.argv) > 1 else "", lambda: sys.exit(__doc__))()

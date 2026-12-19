#!/usr/bin/env python3
"""Read an Exa Agent run the way a client should: status, stop reason, cost, and how well each field is grounded.

    python3 scripts/agent_report.py agent_run_...            # one run, fetched with GET /agent/runs/{id} (free)
    python3 scripts/agent_report.py --stored                 # every run id recorded in demos/*/results/agent-*.json
    python3 scripts/agent_report.py --stored --save          # also write agent/results/reading-results.json
    python3 scripts/agent_report.py --file run.json          # a run object you already hold

Prints shapes and counts only: field paths, citation counts, confidence, source domains. No answer text.
GET /agent/runs/{id} is not billed (docs: admin/billing, read 2026-12-19), so this never writes to the ledger.
"""
import glob
import json
import sys
import time
import urllib.request
from collections import Counter
from pathlib import Path
from urllib.parse import urlparse

sys.path.insert(0, str(Path(__file__).resolve().parent))
import exa_lab  # noqa: E402  (load_env, ROOT)

ROOT = exa_lab.ROOT
DONE = {"completed", "failed", "cancelled"}
LIMIT_STOPS = {"budget_reached", "time_limit_reached", "iteration_limit_reached", "token_limit_reached"}


def fetch(run_id: str) -> dict:
    import os
    exa_lab.load_env()
    req = urllib.request.Request(f"https://api.exa.ai/agent/runs/{run_id}",
                                 headers={"x-api-key": os.environ["EXA_API_KEY"], "User-Agent": "notes-on-exa"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)


def leaves(o, path=""):
    """Yield (path, value) for every leaf of structured output; lists keep their index."""
    if isinstance(o, dict):
        for k, v in o.items():
            yield from leaves(v, f"{path}.{k}" if path else k)
    elif isinstance(o, list):
        if not o:
            yield path, []
        for i, v in enumerate(o):
            yield from leaves(v, f"{path}[{i}]")
    else:
        yield path, o


def covered(path: str, grounded: set[str]) -> bool:
    """A leaf counts as grounded if its own path, or any parent path, carries citations."""
    p = path
    while p:
        if p in grounded:
            return True
        cut = max(p.rfind("."), p.rfind("["))
        p = p[:cut] if cut > 0 else ""
    return False


def level(grounding: list) -> str:
    """How fine the citations are: one entry for a whole list, one per row, or one per field of a row."""
    fields = [g["field"].removeprefix("structured.") for g in grounding]
    if not fields:
        return "none"
    if any("]." in f for f in fields):
        return "per field"
    if any(f.endswith("]") for f in fields):
        return "per row"
    return "whole list"


def report(run: dict) -> dict:
    out = run.get("output") or {}
    structured = out.get("structured")
    grounding = out.get("grounding") or []
    # grounding[].field names a path inside output, e.g. "structured.accounts[0]" (seen 2026-12-19)
    with_cites = {g["field"].removeprefix("structured.") for g in grounding if g.get("citations")}
    lv = list(leaves(structured)) if structured is not None else []
    nulls = [p for p, v in lv if v is None]
    unground = [p for p, v in lv if v is not None and not covered(p, with_cites)]
    cites = [c for g in grounding for c in (g.get("citations") or [])]
    stop = run.get("stopReason")
    return {
        "id": run.get("id"),
        "status": run.get("status"),
        "stopReason": stop,
        "complete_but_limited": stop in LIMIT_STOPS,
        "effort": (run.get("request") or {}).get("effort"),
        "rows_in": len(((run.get("request") or {}).get("input") or {}).get("data") or []),
        "costDollars": run.get("costDollars"),
        "usage": run.get("usage"),
        "structured_leaves": len(lv),
        "null_leaves": len(nulls),
        "null_paths_sample": nulls[:5],
        "ungrounded_leaves": len(unground),
        "ungrounded_paths_sample": unground[:5],
        "grounding_entries": len(grounding),
        "grounding_level": level(grounding),
        "grounding_without_citations": sum(1 for g in grounding if not g.get("citations")),
        "confidence": dict(Counter(str(g.get("confidence")) for g in grounding)),
        "citations": len(cites),
        "citation_domains": dict(Counter(urlparse(c.get("url", "")).hostname or "?" for c in cites).most_common(8)),
        "text_chars": len(out.get("text") or ""),
    }


def show(r: dict) -> None:
    c = r["costDollars"] or {}
    print(f"{r['id']}  {r['status']}/{r['stopReason']}  effort={r['effort']}  rows_in={r['rows_in']}  ${c.get('total')}")
    if r["complete_but_limited"]:
        print("  stopped at a limit: the output is what it found before the limit, not a failure")
    print(f"  structured: {r['structured_leaves']} leaves, {r['null_leaves']} null, {r['ungrounded_leaves']} non-null without citations")
    print(f"  grounding: {r['grounding_entries']} entries ({r['grounding_level']}), {r['grounding_without_citations']} with no citations, confidence {r['confidence']}")
    print(f"  citations: {r['citations']} from {len(r['citation_domains'])}+ domains {list(r['citation_domains'])[:4]}")


def stored_ids() -> list[tuple[str, str]]:
    ids = []
    for f in sorted(glob.glob(str(ROOT / "demos" / "*" / "results" / "agent-*.json"))):
        for c in json.load(open(f))["log"]:
            p = c.get("path") or ""
            if c.get("method") == "GET" and p.startswith("/agent/runs/agent_run_"):
                ids.append((Path(f).relative_to(ROOT).as_posix(), p.rsplit("/", 1)[1]))
                break
    return ids


def main(argv: list[str]) -> None:
    if "--file" in argv:
        show(report(json.load(open(argv[argv.index("--file") + 1]))))
        return
    targets = stored_ids() if "--stored" in argv else [("", a) for a in argv if a.startswith("agent_run_")]
    if not targets:
        sys.exit(__doc__)
    rows = []
    for src, rid in targets:
        r = report(fetch(rid))
        r["source"] = src
        show(r)
        rows.append(r)
        time.sleep(0.3)
    if "--save" in argv:
        dest = ROOT / "agent" / "results" / "reading-results.json"
        dest.write_text(json.dumps({"ran_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                                    "cost_total": 0, "note": "GET /agent/runs/{id} only; counts, no answer text",
                                    "runs": rows}, indent=1) + "\n")
        print(f"-> {dest.relative_to(ROOT)}", file=sys.stderr)


if __name__ == "__main__":
    main(sys.argv[1:])

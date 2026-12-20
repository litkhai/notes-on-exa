#!/usr/bin/env python3
"""Keep each Exa Agent run's full response in a private store, for the observability stack only.

    python3 bin/fetch_outputs.py RESULTS_ROOT [OUTDIR]      (OUTDIR default: ~/.cache/exa-obs/outputs)

- Result files in a public repository keep only summary numbers. The full answer (output.structured,
  output.grounding, ...) is fetched here with GET /agent/runs/{id}, which costs nothing, and written to
  OUTDIR/<run_id>.json (mode 600) on this machine. The importer attaches it as the run's Output, so it
  appears only in the private Langfuse.
- Which runs: every run_id found in RESULTS_ROOT/**/results/*.json, except runs a history export marks
  `query_withheld` (runs not made by this repository's labs). Already fetched runs are skipped.
- Needs EXA_API_KEY in the environment, or in RESULTS_ROOT/.env (read, never printed).
Standard library only.
"""
import glob, json, os, re, sys, urllib.error, urllib.request

API = "https://api.exa.ai"


def key_from(root):
    k = os.environ.get("EXA_API_KEY")
    if k:
        return k
    env = os.path.join(root, ".env")
    if os.path.exists(env):
        for line in open(env):
            if line.strip().startswith("EXA_API_KEY="):
                return line.split("=", 1)[1].strip().strip('"').strip("'")
    sys.exit("EXA_API_KEY not set")


def run_ids(root):
    ids, withheld = set(), set()
    for f in glob.glob(os.path.join(root, "**", "results", "*.json"), recursive=True):
        text = open(f, encoding="utf-8").read()
        ids.update(re.findall(r'"run_id":\s*"(agent_run_[0-9a-f]+)"', text))
        try:
            doc = json.loads(text)
        except ValueError:
            continue
        for r in ((doc.get("notes") or {}).get("runs") or []) if isinstance(doc, dict) else []:
            if isinstance(r, dict) and r.get("query_withheld") and r.get("run_id"):
                withheld.add(r["run_id"])
    return sorted(ids - withheld), len(withheld)


def main():
    root = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else ".")
    out = os.path.expanduser(sys.argv[2] if len(sys.argv) > 2 else "~/.cache/exa-obs/outputs")
    os.makedirs(out, mode=0o700, exist_ok=True)
    ids, nw = run_ids(root)
    key = key_from(root)
    got = skip = fail = 0
    for rid in ids:
        path = os.path.join(out, rid + ".json")
        if os.path.exists(path):
            skip += 1
            continue
        req = urllib.request.Request(f"{API}/agent/runs/{rid}", headers={"x-api-key": key,
                                     "User-Agent": "exa-obs-fetch-outputs"})
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                doc = json.loads(r.read())
        except (urllib.error.URLError, ValueError, TimeoutError) as e:
            fail += 1
            print(f"{rid}: {type(e).__name__}", file=sys.stderr)
            continue
        if doc.get("status") not in ("completed", "failed", "cancelled"):
            continue  # still running; fetch on a later push
        fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
        with os.fdopen(fd, "w") as f:
            json.dump(doc, f, ensure_ascii=False)
        got += 1
    print(f"outputs: fetched {got}, already {skip}, failed {fail}, withheld runs skipped {nw}")


if __name__ == "__main__":
    main()

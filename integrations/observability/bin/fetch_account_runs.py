#!/usr/bin/env python3
"""Keep Agent runs this repository did not make (playground, curl, an SDK) in a private local store.

    python3 bin/fetch_account_runs.py RESULTS_ROOT [STORE] [--min-age MINUTES]
        STORE default: ~/.cache/exa-obs/account      --min-age default: 60

- GET /agent/runs lists every Agent run the key can see, and is free. Searches made in the browser have
  no such list, so they cannot be picked up.
- A run is skipped when any RESULTS_ROOT/**/results/*.json names it, so nothing is counted twice. Runs
  younger than --min-age wait, because a lab may still be about to save its own file.
- STORE/results/<run_id>.json has the shape ingest_agent_runs.py reads: request, status, cost, usage, times.
  The full response goes to STORE/../outputs/<run_id>.json, sent only with EXA_OBS_FULL_OUTPUT=1.
  Both hold queries and answers: mode 600, refused inside RESULTS_ROOT, never to be committed.
- Prints "new N" last. Needs EXA_API_KEY in the environment or in RESULTS_ROOT/.env (never printed).
Standard library only.

이 저장소가 만들지 않은 Agent 실행(플레이그라운드, curl, SDK)을 비공개 로컬 폴더에 둔다. 조회는 무료다.
브라우저 검색은 목록 API 가 없어 가져올 수 없다. 저장소 결과 파일에 있는 실행은 건너뛴다.
"""
import argparse, datetime as dt, glob, json, os, re, sys, urllib.parse, urllib.request
from pathlib import Path

API = os.environ.get("EXA_API_BASE", "https://api.exa.ai")
DONE = ("completed", "failed", "cancelled")
RUN_ID = re.compile(r"agent_run_[0-9a-f]+")


def key_from(root):
    k = os.environ.get("EXA_API_KEY")
    if k:
        return k
    env = root / ".env"
    for line in env.read_text().splitlines() if env.exists() else []:
        if line.strip().startswith("EXA_API_KEY="):
            return line.split("=", 1)[1].strip().strip('"').strip("'")
    sys.exit("EXA_API_KEY not set")


def list_runs(key):
    cursor = None
    while True:
        q = {"limit": 100, **({"cursor": cursor} if cursor else {})}
        req = urllib.request.Request(f"{API}/agent/runs?{urllib.parse.urlencode(q)}",
                                     headers={"x-api-key": key, "User-Agent": "exa-obs-fetch-account"})
        with urllib.request.urlopen(req, timeout=60) as r:
            page = json.loads(r.read())
        yield from page.get("data") or []
        cursor = page.get("nextCursor")
        if not page.get("hasMore") or not cursor:
            return


def known_ids(root):
    ids = set()
    for f in glob.glob(str(root / "**" / "results" / "*.json"), recursive=True):
        ids.update(RUN_ID.findall(Path(f).read_text(encoding="utf-8")))
    return ids


def record(run):
    req = run.get("request") or {}
    rows = (req.get("input") or {}).get("data") or []
    r = {"run_id": run["id"], **{k: run.get(k) for k in ("status", "stopReason", "costDollars", "usage", "createdAt", "completedAt")},
         **{k: req[k] for k in ("effort", "query", "outputSchema") if req.get(k) is not None}}
    if rows:
        r["input_rows"] = len(rows)
    return {"track": "account", "lab": "agent-run", "ran_utc": run["createdAt"],
            "cost_total": (run.get("costDollars") or {}).get("total"), "notes": {"run": r}}


def write(path, doc):
    path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    tmp = path.with_suffix(".tmp")
    with os.fdopen(os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600), "w") as f:
        json.dump(doc, f, ensure_ascii=False)
    os.replace(tmp, path)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("root", type=Path)
    p.add_argument("store", type=Path, nargs="?", default=Path("~/.cache/exa-obs/account"))
    p.add_argument("--min-age", type=float, default=60)
    a = p.parse_args()
    root, store = a.root.resolve(), a.store.expanduser().resolve()
    if store.is_relative_to(root):
        sys.exit("the store must be outside the repository")
    runs = list(list_runs(key_from(root)))  # list first: a run saved meanwhile is then already in known_ids
    known = known_ids(root)
    now = dt.datetime.now(dt.timezone.utc)
    new = have = in_repo = waiting = 0
    for run in runs:
        rid = run.get("id") or ""
        if not RUN_ID.fullmatch(rid):
            continue
        path = store / "results" / f"{rid}.json"
        if rid in known:
            in_repo += 1
        elif path.exists():
            have += 1
        elif run.get("status") not in DONE or not run.get("completedAt") or \
                (now - dt.datetime.fromisoformat(run["completedAt"].replace("Z", "+00:00"))).total_seconds() < a.min_age * 60:
            waiting += 1
        else:
            write(store.parent / "outputs" / f"{rid}.json", run)
            write(path, record(run))
            new += 1
    print(f"account runs: listed {len(runs)}, in the repository {in_repo}, already stored {have}, waiting {waiting}")
    print(f"new {new}")


if __name__ == "__main__":
    main()

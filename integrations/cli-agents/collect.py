"""Integrations 17-19: turn the proxy's records of the CLI agent runs into result files and ledger rows.
Usage, from the repository root: python3 integrations/cli-agents/collect.py <out dir of run.sh>
Run it once per set of runs: it adds each Exa charge to results/ledger.csv.

실습 17-19: 프록시 기록을 결과 파일과 장부 행으로 만든다. 실행 묶음마다 한 번만 돌린다.
"""
import datetime as dt
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
from exa_lab import Lab  # noqa: E402

out = Path(sys.argv[1])
MODEL = "claude-opus-5-5"
LABS = {
    "17-openclaw": ("OpenClaw", {"openclaw": "2026.12.20", "@openclaw/exa-plugin": "2026.12.20", "node": "26"}, {
        "17-a": "agent exec, the ClickHouse question, defaults (Code Mode)",
        "17-b": "agent exec --code-mode direct, three dictated searches",
        "17-c": "agent exec, the same three dictated searches, defaults (Code Mode)"}),
    "18-hermes-agent": ("Hermes Agent", {"hermes-agent": "1.1.0", "exa-py": "2.30.0", "ddgs": "9.16.1"}, {
        "18-a": "hermes -z, no web settings, no Exa key",
        "18-b": "hermes -z, web.backend exa, no Exa key",
        "18-c": "hermes -z, web.backend exa, with the key",
        "18-d": "hermes -z, web.backend exa, with the key, the Exa page's own test prompt"}),
    "19-fx": ("fx", {"fx": "0.0.21"}, {
        "19-a": "fx ask, custom Anthropic connection, keyless Exa MCP"}),
}


def answer(run):
    text = (out / f"{run}.stdout").read_text()
    if run.startswith("17"):
        return json.loads(text)["final"]
    if run.startswith("19"):
        return next(json.loads(l) for l in text.splitlines() if l.startswith('{"type":"result"'))["final_output"]
    body = text.split("\nexit ")[0]
    return body[body.rfind("┘") + 1:].strip()  # after the image's start-up box


def ts(r):
    return dt.datetime.strptime(r["at"], "%Y-%m-%dT%H:%M:%SZ")


for name, (tool, versions, runs) in LABS.items():
    lab = Lab("integrations", name)
    rows = {}
    for run, setup in runs.items():
        recs = [json.loads(l) for l in (out / f"{run}.jsonl").read_text().splitlines()]
        main = [r for r in recs if r["kind"] != "other" and r["path"] != "/v1/models"]
        other = {}
        for r in recs:
            if r["kind"] == "other":
                k = f'{r["method"]} {r["host"]}' + (" (refused by the proxy)" if r.get("blocked") else "")
                other[k] = other.get(k, 0) + 1
        for r in main:
            r.pop("search_tool", None)
            if r["kind"] == "exa":
                lab.charge(r["cost"], f'{run}: {tool} {r["path"]}')
        first, last = main[0], main[-1]
        rows[run] = {"setup": setup, "answer": answer(run), "calls": main, "other_hosts": other,
                     "seconds": round((ts(last) - ts(first)).total_seconds() + last["ms"] / 1000, 1),
                     "exa_cost": round(sum(r["cost"] for r in main if r["kind"] == "exa"), 6),
                     "claude_cost_usd_list_price": round(sum(r.get("cost") or 0 for r in main if r["kind"] == "anthropic"), 6)}
    lab.notes = {"tool": tool, "model": MODEL, "versions": versions, "runs": rows,
                 "exa_cost": round(sum(r["exa_cost"] for r in rows.values()), 6),
                 "claude_cost_usd_list_price": round(sum(r["claude_cost_usd_list_price"] for r in rows.values()), 6)}
    schema = out.parent / "test" / "17-schema.jsonl"
    if name.startswith("17") and schema.exists():
        lab.notes["web_search_as_sent_direct_mode"] = json.loads(schema.read_text().splitlines()[0])["search_tool"]
    if name.startswith("19"):
        size = lambda f: json.loads((out.parent / "test" / f).read_text().splitlines()[0])["request"]
        w, o = size("fx-with.jsonl"), size("fx-without.jsonl")
        lab.notes["first_request_size"] = {"with_exa": {k: w[k] for k in ("system_chars", "tools_chars")},
                                           "without_exa": {k: o[k] for k in ("system_chars", "tools_chars")}}
    lab.save()

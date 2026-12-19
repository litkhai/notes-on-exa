#!/usr/bin/env python3
"""Integrations 10: clients built from Exa's OpenAPI spec, Postman (newman) and Bruno (bru) (#61).

    python3 integrations/api-clients/lab.py import     # free: convert the spec with each tool's own importer
    python3 integrations/api-clients/lab.py build      # free: write the contract collections for both clients
    python3 integrations/api-clients/lab.py run        # paid: run both collections, charge the ledger, save results

Every response is validated against the spec's own response schema for its status code, with Ajv inside
each client's test sandbox. The same nine requests go through both clients:
  teams-me (free GET, on the Websets host each importer produced), search-generated (the importer's own
  example body, unedited), search, contents, answer, agent-create (effort minimal), agent-poll, agent-events,
  agent-list. Stored: status codes, schema errors as paths and keywords, costDollars, timings. No page text.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import exa_lab  # noqa: E402

SPEC = HERE / "spec" / "exa-spec.json"
GEN = HERE / "generated"
POSTMAN = HERE / "postman" / "exa-contract.postman_collection.json"
BRUNO = HERE / "bruno"
REPORTS = HERE / "reports"  # gitignored: raw client reports hold response bodies
OUT = ROOT / "integrations" / "results" / "10-api-clients.json"
BIN = HERE / "node_modules" / ".bin"
CAP = 0.12  # dollars of Exa for #61 (estimate about $0.07, approved 2026-12-20)
AJV_OPTS = {"allErrors": True, "strict": False, "validateFormats": False, "unknownFormats": "ignore"}

SEARCH = {"query": "Exa OpenAPI specification", "numResults": 5}
CONTENTS = {"urls": ["https://exa.ai/docs/admin/openapi-spec"], "text": {"maxCharacters": 500}}
ANSWER = {"query": "What file formats is Exa's public OpenAPI specification published in?"}
AGENT = {"query": "In one sentence: in which file formats does Exa publish its public OpenAPI specification?",
         "effort": "minimal",
         "outputSchema": {"type": "object", "properties": {"answer": {"type": "string"}}, "required": ["answer"]},
         "metadata": {"lab": "integrations-10", "issue": "61"}}

# name, method, path (on {{baseUrl}} unless websets), spec path, body
STEPS = [
    ("teams-me", "GET", "{{websetsBase}}/v0/teams/me", ("/v0/teams/me", "get"), None),
    ("search-generated", "POST", "{{baseUrl}}/search", ("/search", "post"), "GENERATED"),
    ("search", "POST", "{{baseUrl}}/search", ("/search", "post"), SEARCH),
    ("contents", "POST", "{{baseUrl}}/contents", ("/contents", "post"), CONTENTS),
    ("answer", "POST", "{{baseUrl}}/answer", ("/answer", "post"), ANSWER),
    ("agent-create", "POST", "{{baseUrl}}/agent/runs", ("/agent/runs", "post"), AGENT),
    ("agent-poll", "GET", "{{baseUrl}}/agent/runs/{{runId}}", ("/agent/runs/{id}", "get"), None),
    ("agent-events", "GET", "{{baseUrl}}/agent/runs/{{runId}}/events", ("/agent/runs/{id}/events", "get"), None),
    ("agent-list", "GET", "{{baseUrl}}/agent/runs?limit=5", ("/agent/runs", "get"), None),
]


def spec() -> dict:
    return json.loads(SPEC.read_text())


def closure(s: dict, start) -> dict:
    """Every component schema reachable from `start`, for a self-contained Ajv schema."""
    comps, todo, seen = s["components"]["schemas"], [start], {}
    while todo:
        o = todo.pop()
        if isinstance(o, dict):
            ref = o.get("$ref", "")
            if ref.startswith("#/components/schemas/"):
                n = ref.rsplit("/", 1)[1]
                if n not in seen:
                    seen[n] = comps[n]
                    todo.append(comps[n])
            todo.extend(o.values())
        elif isinstance(o, list):
            todo.extend(o)
    return seen


def response_schemas(s: dict, path: str, method: str) -> dict:
    """status code -> self-contained JSON schema, from the spec's responses for that operation."""
    out = {}
    for code, r in s["paths"][path][method]["responses"].items():
        if "$ref" in r:
            r = s["components"]["responses"][r["$ref"].rsplit("/", 1)[1]]
        sch = ((r.get("content") or {}).get("application/json") or {}).get("schema")
        if sch:
            out[code] = {**sch, "components": {"schemas": closure(s, sch)}}
    return out


def generated_search_body(client: str) -> dict:
    if client == "postman":
        c = json.loads((GEN / "postman-collection.json").read_text())

        def walk(items):
            for it in items:
                yield from walk(it["item"]) if "item" in it else [it]
        for it in walk(c["item"]):
            if it["name"] == "Search":
                return json.loads(it["request"]["body"]["raw"])
    text = (GEN / "bruno-exa" / "Search.yml").read_text()
    block = text.split("data: |-\n", 1)[1]
    lines = []
    for ln in block.splitlines():
        if ln.strip() and not ln.startswith("      "):
            break
        lines.append(ln[6:])
    return json.loads("\n".join(lines))


def do_import():
    """Download the spec (https://exa.ai/docs/exa-spec.json) and convert it with each tool's own importer."""
    import urllib.request
    SPEC.parent.mkdir(exist_ok=True)
    with urllib.request.urlopen("https://exa.ai/docs/exa-spec.json", timeout=60) as r:
        SPEC.write_bytes(r.read())
    GEN.mkdir(exist_ok=True)
    subprocess.run([str(BIN / "openapi2postmanv2"), "-s", str(SPEC), "-o", str(GEN / "postman-collection.json"), "-p",
                    "-O", "folderStrategy=Paths,requestParametersResolution=Example"], check=True)
    subprocess.run([str(BIN / "bru"), "import", "openapi", "--source", str(SPEC), "--output", str(GEN),
                    "--collection-name", "bruno-exa"], check=True)


# ------------------------------------------------------------------ test script (shared by both clients)

def test_js(name: str, schemas: dict, ok: tuple, client: str) -> str:
    """JavaScript run after each response. `R` abstracts the two clients' response APIs."""
    head = ("const R = {code: pm.response.code, body: (() => { try { return pm.response.json(); } catch (e) { return null; } })()};\n"
            "const T = (n, f) => pm.test(n, f); const E = pm.expect; const setVar = (k, v) => pm.collectionVariables.set(k, v);\n"
            "const getVar = k => pm.collectionVariables.get(k);\n"
            if client == "postman" else
            "const R = {code: res.getStatus(), body: res.getBody()};\n"
            "const T = (n, f) => test(n, f); const E = expect; const setVar = (k, v) => bru.setVar(k, v);\n"
            "const getVar = k => bru.getVar(k);\n")
    return head + f"""const Ajv = require('ajv');
const SCHEMAS = {json.dumps(schemas)};
const OK = {json.dumps(list(ok))};
T('{name}: status ' + R.code, function () {{ E(OK).to.include(R.code); }});
const sch = SCHEMAS[String(R.code)];
if (!sch) {{
  T('{name}: spec has no schema for ' + R.code, function () {{ E(false).to.equal(true); }});
}} else {{
  const v = new Ajv({json.dumps(AJV_OPTS)}).compile(sch);
  const good = v(R.body);
  const errs = (v.errors || []).slice(0, 12).map(e => (e.instancePath || e.dataPath || '') + ' ' + e.keyword + ' ' +
    JSON.stringify(e.params));
  T('{name}: matches spec schema for ' + R.code + (good ? '' : ' | ' + errs.join(' ; ')), function () {{ E(good).to.equal(true); }});
}}
if ('{name}' === 'agent-create' && R.body && R.body.id) {{ setVar('runId', R.body.id); setVar('polls', '0'); }}
"""


def poll_js(client: str) -> str:
    """After agent-poll: loop until the run is done, at most 60 polls."""
    if client == "postman":
        return ("const b = pm.response.json(); const n = Number(pm.collectionVariables.get('polls') || 0) + 1;\n"
                "pm.collectionVariables.set('polls', String(n));\n"
                "if (!['completed', 'failed', 'cancelled'].includes(b.status) && n < 60) { pm.execution.setNextRequest('agent-poll'); }\n")
    return ("const b = res.getBody(); const n = Number(bru.getVar('polls') || 0) + 1; bru.setVar('polls', String(n));\n"
            "if (!['completed', 'failed', 'cancelled'].includes(b.status) && n < 60) {\n"
            "  (bru.runner && bru.runner.setNextRequest ? bru.runner.setNextRequest : bru.setNextRequest)('agent-poll');\n}\n")


def build():
    s = spec()
    hosts = {"postman": "https://api.exa.ai/websets", "bruno": "https://api.exa.ai"}  # as each importer produced
    # postman
    items = []
    for name, method, url, (p, m), body in STEPS:
        sch = response_schemas(s, p, m)
        ok = (200, 201) if name != "search-generated" else (200, 400, 422)
        if name == "teams-me":
            ok = (200, 404)
        b = generated_search_body("postman") if body == "GENERATED" else body
        ev = [{"listen": "test", "script": {"exec": test_js(name, sch, ok, "postman").splitlines()}}]
        if name == "agent-poll":
            ev[0]["script"]["exec"] += poll_js("postman").splitlines()
            ev.append({"listen": "prerequest", "script": {"exec": [
                "if (Number(pm.collectionVariables.get('polls') || 0) > 0) { setTimeout(() => {}, 4000); }"]}})
        req = {"method": method, "url": url, "header": [{"key": "Content-Type", "value": "application/json"}]}
        if b is not None:
            req["body"] = {"mode": "raw", "raw": json.dumps(b, indent=1), "options": {"raw": {"language": "json"}}}
        items.append({"name": name, "request": req, "event": ev})
    POSTMAN.parent.mkdir(exist_ok=True)
    POSTMAN.write_text(json.dumps({
        "info": {"name": "Exa contract (Integrations 10)",
                 "schema": "https://schema.getpostman.com/json/collection/v2.1.0/collection.json"},
        "auth": {"type": "apikey", "apikey": [{"key": "key", "value": "x-api-key"}, {"key": "value", "value": "{{apiKey}}"},
                                              {"key": "in", "value": "header"}]},
        "variable": [{"key": "baseUrl", "value": "https://api.exa.ai"}, {"key": "websetsBase", "value": hosts["postman"]},
                     {"key": "runId", "value": ""}, {"key": "polls", "value": "0"}],
        "item": items}, indent=1) + "\n")
    # bruno (.bru files; the key comes from the process environment, never from a file)
    BRUNO.mkdir(exist_ok=True)
    for f in BRUNO.glob("*.bru"):
        f.unlink()
    (BRUNO / "bruno.json").write_text(json.dumps({"version": "1", "name": "Exa contract (Integrations 10)",
                                                  "type": "collection"}, indent=1) + "\n")
    (BRUNO / "collection.bru").write_text("auth {\n  mode: apikey\n}\n\nauth:apikey {\n  key: x-api-key\n"
                                          "  value: {{process.env.EXA_API_KEY}}\n  placement: header\n}\n\n"
                                          "vars:pre-request {\n  baseUrl: https://api.exa.ai\n"
                                          f"  websetsBase: {hosts['bruno']}\n}}\n")
    for i, (name, method, url, (p, m), body) in enumerate(STEPS, 1):
        sch = response_schemas(s, p, m)
        ok = (200, 201) if name != "search-generated" else (200, 400, 422)
        if name == "teams-me":
            ok = (200, 404)
        b = generated_search_body("bruno") if body == "GENERATED" else body
        tests = test_js(name, sch, ok, "bruno")
        if name == "agent-poll":
            tests += poll_js("bruno")
        parts = [f"meta {{\n  name: {name}\n  type: http\n  seq: {i}\n}}\n",
                 f"{method.lower()} {{\n  url: {url}\n  body: {'json' if b is not None else 'none'}\n  auth: inherit\n}}\n"]
        if b is not None:
            parts.append("body:json {\n" + "\n".join("  " + ln for ln in json.dumps(b, indent=2).splitlines()) + "\n}\n")
        if name == "agent-poll":
            parts.append("script:pre-request {\n  if (Number(bru.getVar('polls') || 0) > 0) { await bru.sleep(4000); }\n}\n")
        parts.append("tests {\n" + "\n".join("  " + ln for ln in tests.splitlines()) + "\n}\n")
        (BRUNO / f"{i:02d}-{name}.bru").write_text("\n".join(parts))
    print(f"built {POSTMAN.relative_to(ROOT)} and {BRUNO.relative_to(ROOT)}/ ({len(STEPS)} requests each)", file=sys.stderr)


# ------------------------------------------------------------------ run (paid)

def spent() -> float:
    import csv
    return sum(float(r["cost"] or 0) for r in csv.DictReader((ROOT / "results" / "ledger.csv").open())
               if r["track"] == "integrations" and r["lab"] == "10-api-clients")


def cost_of(name: str, body) -> float:
    if not isinstance(body, dict):
        return 0.0
    c = body.get("costDollars")
    if isinstance(c, dict):
        return float(c.get("total") or 0)
    return float(c or 0) if isinstance(c, (int, float)) else 0.0


def shape(name: str, code: int, body) -> dict:
    out = {"status": code}
    if isinstance(body, dict):
        out["keys"] = sorted(body.keys())[:30]
        for k in ("status", "stopReason", "error", "tag"):
            if isinstance(body.get(k), (str, type(None))) and k in body:
                out[k] = body[k]
        if isinstance(body.get("results"), list):
            out["results"] = len(body["results"])
        if name == "agent-list":
            out["rows"] = len(body.get("data") or [])
    return out


def parse_newman(path: Path) -> list[dict]:
    rep = json.loads(path.read_text())
    rows = []
    for ex in rep["run"]["executions"]:
        r = ex.get("response") or {}
        raw = bytes((r.get("stream") or {}).get("data") or []).decode("utf-8", "replace")
        try:
            body = json.loads(raw)
        except ValueError:
            body = None
        rows.append({"name": ex["item"]["name"], "code": r.get("code"), "ms": r.get("responseTime"), "body": body,
                     "tests": [{"name": a["assertion"], "passed": not a.get("error")} for a in ex.get("assertions") or []]})
    return rows


def parse_bruno(path: Path) -> list[dict]:
    rep = json.loads(path.read_text())
    results = rep[0]["results"] if isinstance(rep, list) else rep["results"]
    rows = []
    for r in results:
        resp = r.get("response") or {}
        body = resp.get("data")
        if isinstance(body, str):
            try:
                body = json.loads(body)
            except ValueError:
                pass
        rows.append({"name": (r.get("test") or {}).get("filename", r.get("name", "")).removesuffix(".bru")[3:]
                     if (r.get("test") or {}).get("filename") else r.get("name", ""),
                     "code": resp.get("status"), "ms": resp.get("responseTime"), "body": body,
                     "tests": [{"name": t.get("description"), "passed": t.get("status") == "pass"}
                               for t in r.get("testResults") or []]})
    return rows


def run():
    exa_lab.load_env()
    if spent() + 0.06 > CAP:
        sys.exit(f"cap: ${spent():.4f} spent, a client run is up to about $0.05, cap ${CAP:.2f}")
    REPORTS.mkdir(exist_ok=True)
    env = {**os.environ}
    stamp = time.strftime("%H%M%S")
    out = {"track": "integrations", "lab": "10-api-clients", "ran_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
           "spec_sha256_16": __import__("hashlib").sha256(SPEC.read_bytes()).hexdigest()[:16], "clients": {}}
    lab = exa_lab.Lab("integrations", "10-api-clients")
    for client in ("postman", "bruno"):
        if spent() + 0.06 > CAP:
            print(f"cap reached before {client}", file=sys.stderr)
            break
        rep = REPORTS / f"{client}-{stamp}.json"
        t0 = time.time()
        if client == "postman":
            cmd = [str(BIN / "newman"), "run", str(POSTMAN), "--env-var", f"apiKey={env['EXA_API_KEY']}",
                   "--reporters", "cli,json", "--reporter-json-export", str(rep), "--timeout-request", "120000"]
            p = subprocess.run(cmd, cwd=HERE, env=env, capture_output=True, text=True)
            rows = parse_newman(rep) if rep.exists() else []
        else:
            cmd = [str(BIN / "bru"), "run", "--reporter-json", str(rep)]
            p = subprocess.run(cmd, cwd=BRUNO, env=env, capture_output=True, text=True)
            rows = parse_bruno(rep) if rep.exists() else []
        wall = round(time.time() - t0, 1)
        # cost: each billed response once; for the Agent run, its final poll
        cost, last_poll = 0.0, None
        for r in rows:
            if r["name"] in ("search-generated", "search", "contents", "answer") and r["code"] == 200:
                cost += cost_of(r["name"], r["body"])
            if r["name"] == "agent-poll":
                last_poll = r
        if last_poll is not None:
            cost += cost_of("agent", last_poll["body"])
        else:
            cost += next((cost_of("agent", r["body"]) for r in rows if r["name"] == "agent-create"), 0.0)
        if cost:
            lab.charge(round(cost, 6), f"{client} collection run (summed costDollars)")
        polls = sum(1 for r in rows if r["name"] == "agent-poll")
        out["clients"][client] = {
            "exit_code": p.returncode, "wall_s": wall, "cost": round(cost, 4), "agent_polls": polls,
            "requests": [{"name": r["name"], **shape(r["name"], r["code"], r["body"]), "ms": r["ms"],
                          "cost": cost_of(r["name"], r["body"]) if r["name"] != "agent-poll" else None,
                          "tests": r["tests"]}
                         for r in rows if not (r["name"] == "agent-poll" and r is not last_poll)],
        }
        print(f"{client}: exit {p.returncode}, {len(rows)} executions, {polls} polls, ${cost:.4f}", file=sys.stderr)
    OUT.write_text(json.dumps(out, indent=1) + "\n")
    lab.save = lambda: None  # the ledger rows are written by charge(); the results file is OUT
    print(f"-> {OUT.relative_to(ROOT)}  (ledger ${exa_lab.spent():.4f})", file=sys.stderr)


if __name__ == "__main__":
    a = (sys.argv[1:] or ["?"])[0]
    {"import": do_import, "build": build, "run": run}.get(a, lambda: sys.exit(__doc__))()

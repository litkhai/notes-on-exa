"""Demo 1: a technical due-diligence brief, built two ways (#43).

    python3 demos/research-agent/brief.py agent minimal [low medium]   # A: Exa Agent, fixed effort
    demos/research-agent/.venv/bin/python demos/research-agent/brief.py loop full [highlights]  # B
    python3 demos/research-agent/brief.py check                         # fetch every cited URL once

A sends the task to POST /agent/runs with an outputSchema. B gives claude-opus-5-5 two tools,
Exa /search and /contents, in a manual Messages API loop, and asks for the same schema.
Exa calls go through the lab runner, so each lands in results/ledger.csv; Claude tokens are
priced from `usage` and kept in this demo's result files. Each side stops at its cap.
Briefs are short facts with source URLs; page text is never stored.

데모 1: 같은 기술 실사 브리프를 Exa Agent(A)와 Claude 루프(B)로 만든다. Exa 호출은
장부에, Claude 토큰 비용은 이 데모의 결과 파일에 남긴다. 페이지 본문은 저장하지 않는다.
"""
from __future__ import annotations

import json
import re
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from exa_lab import Lab, now  # noqa: E402

RESULTS = HERE / "results"
EXA_CAP = 0.60      # dollars of Exa for #43, approved 2026-12-19
CLAUDE_CAP = 1.00   # dollars of Claude tokens for #43, approved 2026-12-19
FIXED = {"minimal", "low", "medium"}  # A never sends auto, ultra or xhigh
MODEL = "claude-opus-5-5"
PRICE = {"input": 4.00, "output": 20.00}  # dollars per million tokens, claude-opus-5-5
MAX_TURNS = 12

ENGINES = ["vLLM", "SGLang", "llama.cpp"]
TASK = (
    "Write a short technical due-diligence brief comparing three open-source LLM inference engines: "
    "vLLM, SGLang and llama.cpp. For each engine give: its latest stable release (version string as the "
    "project writes it) and that release's date; its license; the organisation or community that maintains "
    "it; the hardware it supports; and one notable change in a release from the last six months. Every value "
    "must come from a public web page you read, and each engine needs the URL of the page that shows the "
    "latest release and the URL of the page that shows the license. Today is 2026-12-19."
)
SCHEMA = {
    "type": "object",
    "properties": {
        "engines": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "name": {"type": "string"},
                    "latest_release": {"type": "string"},
                    "release_date": {"type": "string", "description": "YYYY-MM-DD"},
                    "release_source": {"type": "string", "description": "URL"},
                    "license": {"type": "string"},
                    "license_source": {"type": "string", "description": "URL"},
                    "maintainer": {"type": "string"},
                    "hardware": {"type": "array", "items": {"type": "string"}},
                    "notable_change": {"type": "string"},
                },
                "required": ["name", "latest_release", "release_date", "release_source", "license",
                             "license_source", "maintainer", "hardware", "notable_change"],
                "additionalProperties": False,
            },
        },
    },
    "required": ["engines"],
    "additionalProperties": False,
}
FIELDS = SCHEMA["properties"]["engines"]["items"]["required"]


def ledger_spent() -> float:
    import csv
    f = ROOT / "results" / "ledger.csv"
    if not f.exists():
        return 0.0
    return sum(float(r["cost"] or 0) for r in csv.DictReader(f.open()) if r["track"] == "demos"
               and r["lab"].startswith("research-agent"))


def claude_spent() -> float:
    total = 0.0
    for f in RESULTS.glob("loop-*.json"):
        total += json.loads(f.read_text())["notes"].get("claude_cost", 0) or 0
    return total


def filled(brief: dict | None) -> dict:
    engines = (brief or {}).get("engines") or []
    by = {e.get("name", ""): e for e in engines if isinstance(e, dict)}
    out = {}
    for name in ENGINES:
        e = next((v for k, v in by.items() if k.lower().replace(" ", "") == name.lower().replace(" ", "")), {})
        out[name] = sum(1 for f in FIELDS if e.get(f) not in (None, "", []))
    return {"per_engine": out, "total": sum(out.values()), "of": len(FIELDS) * len(ENGINES)}


def new_lab(name: str) -> Lab:
    lab = Lab("demos", f"research-agent-{name}")
    lab.out = RESULTS / f"{name}.json"
    return lab


# ---------------------------------------------------------------- A: Exa Agent

def run_agent(effort: str, tag: str):
    assert effort in FIXED, f"refusing effort {effort}"
    if ledger_spent() >= EXA_CAP:
        sys.exit(f"Exa cap reached: ${ledger_spent():.4f} >= ${EXA_CAP:.2f}")
    lab = new_lab(f"agent-{effort}-{tag}")
    t0 = time.time()
    s, r, _ = lab.call("POST", "/agent/runs", {"query": TASK, "effort": effort, "outputSchema": SCHEMA,
                                                "metadata": {"demo": "research-agent", "issue": "43"}},
                       label=f"agent {effort} create")
    rid = (r or {}).get("id")
    created = float((((r or {}).get("costDollars") or {}).get("total")) or 0)
    if not rid:
        lab.notes.update(status=s, error=r); lab.save(); return
    for _ in range(225):
        if (r or {}).get("status") in ("completed", "failed", "cancelled"):
            break
        time.sleep(4)
        _, r, _ = lab.call("GET", f"/agent/runs/{rid}", label=f"agent {effort} poll")
    wall = round(time.time() - t0, 1)
    final = float((((r or {}).get("costDollars") or {}).get("total")) or 0)
    if final > created:
        lab.charge(round(final - created, 6), f"agent {effort} (final costDollars minus create)")
    out = (r or {}).get("output") or {}
    brief = out.get("structured") if isinstance(out, dict) else None
    grounding = out.get("grounding") if isinstance(out, dict) else None
    lab.notes.update(implementation="A", effort=effort, tag=tag, run_status=(r or {}).get("status"),
                     wall_s=wall, brief=brief, filled=filled(brief), usage=(r or {}).get("usage"),
                     costDollars=(r or {}).get("costDollars"), grounding_items=len(grounding or []),
                     grounding_urls=sorted({c.get("url") for g in grounding or [] for c in (g.get("citations") or [])
                                            if isinstance(c, dict) and c.get("url")})[:40])
    lab.save()


# ---------------------------------------------------------------- B: Claude loop

def exa_tools(variant: str) -> list:
    tools = [{
        "name": "exa_search",
        "description": ("Search the web with Exa. Returns up to num_results pages, each with its URL, title, "
                        "published date and the most relevant passages (highlights). Use specific queries, "
                        "for example a project's GitHub releases page or license file."),
        "strict": True,
        "input_schema": {
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "What to search for"},
                "num_results": {"type": "integer", "description": "1 to 8"},
                "include_domains": {"type": "array", "items": {"type": "string"},
                                    "description": "Optional; empty for any domain"},
            },
            "required": ["query", "num_results", "include_domains"],
            "additionalProperties": False,
        },
    }]
    if variant == "full":
        tools.append({
            "name": "exa_contents",
            "description": ("Fetch the text of up to 3 pages by URL with Exa, 4,000 characters each. "
                            "Use it to read a release page or license file before you cite it."),
            "strict": True,
            "input_schema": {
                "type": "object",
                "properties": {"urls": {"type": "array", "items": {"type": "string"}}},
                "required": ["urls"],
                "additionalProperties": False,
            },
        })
    return tools


def exec_tool(lab: Lab, name: str, args: dict, trace: list) -> str:
    if ledger_spent() >= EXA_CAP:
        return json.dumps({"error": "Exa budget for this demo is used up; answer with what you have."})
    if name == "exa_search":
        n = max(1, min(8, int(args.get("num_results") or 5)))
        body = {"query": args["query"], "numResults": n, "contents": {"highlights": True}}
        if args.get("include_domains"):
            body["includeDomains"] = args["include_domains"][:5]
        s, r, _ = lab.call("POST", "/search", body, label=f"loop search: {args['query'][:50]}")
        res = (r or {}).get("results") or []
        trace.append({"tool": name, "query": args["query"], "status": s, "results": len(res),
                      "urls": [x.get("url") for x in res]})
        return json.dumps([{"url": x.get("url"), "title": x.get("title"), "publishedDate": x.get("publishedDate"),
                            "highlights": x.get("highlights")} for x in res], ensure_ascii=False)
    if name == "exa_contents":
        urls = [u for u in (args.get("urls") or []) if isinstance(u, str)][:3]
        s, r, _ = lab.call("POST", "/contents", {"urls": urls, "text": {"maxCharacters": 4000}},
                           label=f"loop contents: {len(urls)} pages")
        res = (r or {}).get("results") or []
        trace.append({"tool": name, "urls": urls, "status": s, "returned": len(res)})
        return json.dumps([{"url": x.get("url"), "title": x.get("title"), "text": x.get("text")} for x in res],
                          ensure_ascii=False)
    return json.dumps({"error": f"unknown tool {name}"})


def run_loop(variant: str, tag: str):
    import anthropic
    if claude_spent() >= CLAUDE_CAP:
        sys.exit(f"Claude cap reached: ${claude_spent():.4f} >= ${CLAUDE_CAP:.2f}")
    key = next(l.split("=", 1)[1].strip() for l in (ROOT / ".env").read_text().splitlines()
               if l.strip().startswith("ANTHROPIC_API_KEY="))
    client = anthropic.Anthropic(api_key=key)
    lab = new_lab(f"loop-{variant}-{tag}")
    tools = exa_tools(variant)
    system = ("You research with the tools given and cite only pages the tools returned. When you have every "
              "field, reply with the brief only, as JSON matching the requested schema.")
    messages = [{"role": "user", "content": TASK}]
    turns, trace, usage_rows, cost, models = 0, [], [], 0.0, []
    stop, brief, t0 = None, None, time.time()
    while turns < MAX_TURNS:
        if claude_spent() + cost >= CLAUDE_CAP:
            stop = "claude_cap"; break
        resp = client.beta.messages.create(
            model=MODEL, max_tokens=16000, system=system, tools=tools, messages=messages,
            output_config={"effort": "medium", "format": {"type": "json_schema", "schema": SCHEMA}},
            betas=["server-side-fallback-2026-07-01"], fallbacks="default",
        )
        turns += 1
        u = resp.usage
        models.append(resp.model)
        turn_cost = (u.input_tokens * PRICE["input"] + u.output_tokens * PRICE["output"]) / 1e6
        cost += turn_cost
        usage_rows.append({"turn": turns, "model": resp.model, "stop_reason": resp.stop_reason,
                           "input_tokens": u.input_tokens, "output_tokens": u.output_tokens,
                           "cache_read": getattr(u, "cache_read_input_tokens", None),
                           "cost": round(turn_cost, 6)})
        if resp.stop_reason == "refusal":
            stop = "refusal"; break
        if resp.stop_reason == "pause_turn":
            messages.append({"role": "assistant", "content": resp.content}); continue
        calls = [b for b in resp.content if b.type == "tool_use"]
        if not calls:
            stop = resp.stop_reason
            text = next((b.text for b in resp.content if b.type == "text"), "")
            try:
                brief = json.loads(text)
            except json.JSONDecodeError:
                brief = None
            break
        messages.append({"role": "assistant", "content": resp.content})
        results = []
        for b in calls:
            try:
                out = exec_tool(lab, b.name, dict(b.input), trace)
                results.append({"type": "tool_result", "tool_use_id": b.id, "content": out})
            except Exception as e:  # report the failure to the model, never drop the result
                results.append({"type": "tool_result", "tool_use_id": b.id, "content": f"Error: {e}",
                                "is_error": True})
        messages.append({"role": "user", "content": results})
    else:
        stop = "max_turns"
    wall = round(time.time() - t0, 1)
    exa = round(sum(c["cost"] for c in lab.calls), 6)
    lab.notes.update(implementation="B", variant=variant, tag=tag, model=MODEL, models_served=sorted(set(models)),
                     effort="medium", stop=stop, turns=turns, wall_s=wall, brief=brief, filled=filled(brief),
                     tool_calls=trace, searches=sum(1 for t in trace if t["tool"] == "exa_search"),
                     pages_read=sum(len(t.get("urls") or []) for t in trace if t["tool"] == "exa_contents"),
                     usage=usage_rows,
                     input_tokens=sum(r["input_tokens"] for r in usage_rows),
                     output_tokens=sum(r["output_tokens"] for r in usage_rows),
                     claude_cost=round(cost, 6), exa_cost=exa, total_cost=round(cost + exa, 6),
                     pricing=f"{MODEL}: ${PRICE['input']}/M input, ${PRICE['output']}/M output")
    lab.save()


# ---------------------------------------------------------------- citation check

def norm(s: str) -> str:
    return re.sub(r"[^a-z0-9.]+", " ", (s or "").lower()).strip()


def license_tokens(lic: str) -> list:
    n = norm(lic)
    m = re.search(r"(apache|mit|bsd|gpl|lgpl|mpl)", n)
    return [m.group(1)] if m else n.split()[:1]


def key(url: str | None) -> str | None:
    """Exa returns URLs without a trailing slash; compare on that form. 끝의 / 를 떼고 비교한다."""
    return url.rstrip("/") if url else url


def check():
    """Fetch each cited URL once and test whether the cited value is on the page.
    인용한 URL 을 한 번씩 가져와, 그 값이 페이지에 있는지 확인한다."""
    briefs = {}
    for f in sorted(RESULTS.glob("*.json")):
        if f.name.startswith(("check", ".")):
            continue
        n = json.loads(f.read_text())["notes"]
        if n.get("brief"):
            briefs[f.stem] = n["brief"]
    urls = sorted({key(e.get(k)) for b in briefs.values() for e in b.get("engines") or []
                   for k in ("release_source", "license_source") if e.get(k)})
    lab = new_lab("check")
    pages = {}
    for i in range(0, len(urls), 10):
        if ledger_spent() >= EXA_CAP:
            break
        batch = urls[i:i + 10]
        _, r, _ = lab.call("POST", "/contents", {"urls": batch, "text": {"maxCharacters": 60000}},
                           label=f"check {len(batch)} pages")
        for x in (r or {}).get("results") or []:
            pages[key(x.get("url"))] = norm(x.get("text") or "")
        for st in (r or {}).get("statuses") or []:
            if st.get("status") != "success":
                pages.setdefault(key(st.get("id")), None)
    rows = []
    for run, b in briefs.items():
        for e in b.get("engines") or []:
            rel, lic = key(e.get("release_source")), key(e.get("license_source"))
            ver = norm(e.get("latest_release", "")).lstrip("v").replace("release ", "")
            rp, lp = pages.get(rel), pages.get(lic)
            rows.append({"run": run, "engine": e.get("name"), "latest_release": e.get("latest_release"),
                         "release_source": rel, "release_page_read": rp is not None,
                         "release_on_page": bool(rp and ver and ver in rp),
                         "license": e.get("license"), "license_source": lic, "license_page_read": lp is not None,
                         "license_on_page": bool(lp and all(t in lp for t in license_tokens(e.get("license", ""))))})
    lab.notes.update(urls=len(urls), pages_read=sum(1 for v in pages.values() if v), rows=rows,
                     note="Only whether each value appears on its cited page is stored, not the page.")
    lab.save()


def main() -> int:
    a = sys.argv[1:]
    if not a:
        print(__doc__); return 2
    if a[0] == "agent":
        for i, eff in enumerate(a[1:]):
            run_agent(eff, f"{now()[11:19].replace(':', '')}")
    elif a[0] == "loop":
        for v in a[1:]:
            assert v in ("full", "highlights"), v
            run_loop(v, f"{now()[11:19].replace(':', '')}")
    elif a[0] == "check":
        check()
    else:
        print(__doc__); return 2
    print(f"Exa ${ledger_spent():.4f} of ${EXA_CAP:.2f}; Claude ${claude_spent():.4f} of ${CLAUDE_CAP:.2f}",
          file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())

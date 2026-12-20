"""Integrations track labs. Usage: python3 integrations/labs.py 01 [05] | all

01 needs no key (hosted MCP at its free rate limit); 05 needs EXA_API_KEY.
통합 트랙 실습. 01 은 키 없이(호스팅 MCP 무료 한도), 05 는 EXA_API_KEY 가 필요하다.
"""
from __future__ import annotations

import json
import re
import sys
import time
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
from exa_lab import Lab, ROOT  # noqa: E402

MCP = "https://mcp.exa.ai/mcp"


def rpc(payload: dict, sid: str | None = None) -> tuple[dict | None, dict, float]:
    h = {"Content-Type": "application/json", "Accept": "application/json, text/event-stream",
         "MCP-Protocol-Version": "2025-06-18", "User-Agent": "notes-on-exa-labs"}
    if sid:
        h["Mcp-Session-Id"] = sid
    req = urllib.request.Request(MCP, data=json.dumps(payload).encode(), headers=h, method="POST")
    t0 = time.perf_counter()
    with urllib.request.urlopen(req, timeout=120) as r:
        body, headers = r.read().decode(), dict(r.headers)
    ms = (time.perf_counter() - t0) * 1000
    m = re.search(r"^data: (\{.*\})$", body, re.M)
    text = m.group(1) if m else body
    return (json.loads(text) if text.strip() else None), headers, ms


def lab01():
    lab = Lab("integrations", "01-mcp-keyless")
    init, hdr, ms_init = rpc({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {
        "protocolVersion": "2025-06-18", "capabilities": {},
        "clientInfo": {"name": "notes-on-exa-labs", "version": "0"}}})
    sid = next((v for k, v in hdr.items() if k.lower() == "mcp-session-id"), None)
    rpc({"jsonrpc": "2.0", "method": "notifications/initialized"}, sid)
    tools, _, ms_list = rpc({"jsonrpc": "2.0", "id": 2, "method": "tools/list"}, sid)
    calls = []
    for q in ["Exa search API highlights", "클릭하우스 MergeTree 병합"]:
        res, _, ms = rpc({"jsonrpc": "2.0", "id": 3, "method": "tools/call", "params": {
            "name": "web_search_exa", "arguments": {"query": q, "numResults": 3}}}, sid)
        content = ((res or {}).get("result") or {}).get("content") or []
        text = "".join(c.get("text", "") for c in content if c.get("type") == "text")
        calls.append({"tool": "web_search_exa", "query": q, "client_ms": round(ms),
                      "isError": ((res or {}).get("result") or {}).get("isError"),
                      "content_blocks": len(content), "text_chars": len(text),
                      "urls": re.findall(r"https?://[^\s)\"']+", text)[:3]})
        print(f"  mcp web_search_exa {q[:28]:<30} {ms:7.0f} ms  {len(text)} chars", file=sys.stderr)
    si = (init or {}).get("result", {}).get("serverInfo", {})
    lab.notes.update(
        server={"name": si.get("name"), "version": si.get("version")},
        protocolVersion=(init or {}).get("result", {}).get("protocolVersion"),
        session_header=bool(sid), init_ms=round(ms_init), list_ms=round(ms_list),
        tools=[{"name": t["name"], "args": list((t.get("inputSchema") or {}).get("properties", {}))}
               for t in (tools or {}).get("result", {}).get("tools", [])],
        calls=calls, key_sent=False)
    lab.save()


def lab05():
    lab = Lab("integrations", "05-openai-compat")
    rows = []
    for model in ("exa", "exa-research"):
        s, r, ms = lab.call("POST", "/chat/completions", {
            "model": model, "messages": [{"role": "user", "content": "What is Exa Websets, in two sentences?"}]},
            label=f"chat.completions model={model}", expect_error=(model != "exa"))
        msg = (((r or {}).get("choices") or [{}])[0].get("message") or {})
        rows.append({"model": model, "status": s, "client_ms": round(ms),
                     "keys": sorted((r or {}).keys()), "answer": (msg.get("content") or "")[:600],
                     "citations": len(msg.get("citations") or (r or {}).get("citations") or []),
                     "usage": (r or {}).get("usage"), "costDollars": (r or {}).get("costDollars"),
                     "error": {k: r.get(k) for k in ("error", "tag") if r and k in r} if s >= 400 else None})
    lab.notes["rows"] = rows
    lab.save()


def lab02():
    """Claude tool use with Exa as a client tool. Needs ANTHROPIC_API_KEY and `pip install anthropic`.
    Claude 도구 사용 + Exa 클라이언트 도구. ANTHROPIC_API_KEY 와 anthropic 패키지가 필요하다."""
    import claude_exa
    lab = Lab("integrations", "02-claude-tool-use")
    questions = ["What is the default index_granularity of a ClickHouse MergeTree table?",
                 "In which Redis version were vector sets introduced as a data type?",
                 "2026년 한국의 최저임금은 시간당 얼마인가? 출처 URL 과 함께 답해줘."]
    system = "Answer from the search results only. Cite the URLs you used. Keep the answer under 80 words."
    lab.notes["rows"] = [{"question": q, **claude_exa.run(lab, q, system=system)} for q in questions]
    lab.notes["prices"] = {"source": "claude-api skill model table, cached 2026-11-03",
                           "per_mtok": claude_exa.PRICE_PER_MTOK}
    lab.save()


def lab03():
    """Exa search fees traced in Langfuse and reconciled with costDollars. Needs a Langfuse
    (the local langfuse-hols v4 stack works), LANGFUSE_HOST/PUBLIC_KEY/SECRET_KEY and `pip install langfuse`.
    Langfuse 에 Exa 검색 요금을 싣고 costDollars 와 대조한다. Langfuse(langfuse-hols 로컬 v4 스택),
    LANGFUSE_HOST/PUBLIC_KEY/SECRET_KEY, langfuse 패키지가 필요하다."""
    import base64, os
    from langfuse import Langfuse
    lab = Lab("integrations", "03-langfuse-tracing")
    host = os.environ.get("LANGFUSE_HOST", "http://localhost:3000").rstrip("/")
    tok = base64.b64encode(f"{os.environ['LANGFUSE_PUBLIC_KEY']}:{os.environ['LANGFUSE_SECRET_KEY']}".encode()).decode()

    def api(method, path, body=None):
        req = urllib.request.Request(host + path, method=method,
                                     data=json.dumps(body).encode() if body is not None else None,
                                     headers={"Authorization": f"Basic {tok}", "Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=30) as r:
            raw = r.read()
        return json.loads(raw) if raw else {}

    # 1. Fee model: Exa /search auto at $7 per 1,000 requests. 요금 모델 등록.
    have = [m for m in api("GET", "/api/public/models?limit=100")["data"] if m["modelName"] == "exa-search-auto"]
    if not have:
        api("POST", "/api/public/models", {"modelName": "exa-search-auto", "matchPattern": "(?i)^exa-search-auto$",
                                           "unit": "REQUESTS", "pricingTiers": [{"name": "Standard", "isDefault": True,
                                           "priority": 0, "conditions": [], "prices": {"requests": 0.007}}]})
    lab.notes["fee_model"] = {"name": "exa-search-auto", "requests": 0.007, "existed": bool(have)}
    lf = Langfuse(base_url=host, public_key=os.environ["LANGFUSE_PUBLIC_KEY"], secret_key=os.environ["LANGFUSE_SECRET_KEY"])
    assert lf.auth_check()
    run = f"exa-lab03-{int(time.time())}"
    queries = ["Langfuse custom model definitions pricing tiers", "Exa search API costDollars field",
               "how to trace tool calls in Langfuse", "Exa highlights versus full text", "Langfuse events_only mode"]
    rows = []
    for q in queries:
        with lf.start_as_current_observation(name="exa-lab03", as_type="span", input={"query": q},
                                             metadata={"run": run}) as root:
            with root.start_as_current_observation(name="search", as_type="tool", input={"query": q}) as tool:
                s, r, ms = lab.call("POST", "/search", {"query": q, "type": "auto", "numResults": 5,
                                                        "contents": {"highlights": True}}, label=f"search: {q[:28]}")
                cost = ((r or {}).get("costDollars") or {}).get("total")
                tool.update(output={"results": len((r or {}).get("results") or [])},
                            metadata={"costDollars": cost, "requestId": (r or {}).get("requestId")})
                # The fee carrier: a generation priced by the model above. 요금을 싣는 generation.
                with tool.start_as_current_observation(name="search-fee", as_type="generation",
                                                       model="exa-search-auto", usage_details={"requests": 1}) as g:
                    g.update(output={"usage": {"requests": 1}})
            # Control: cost set directly on a tool observation. 대조군: tool 에 비용을 직접.
            with root.start_as_current_observation(name="tool-cost-control", as_type="tool",
                                                   cost_details={"total": 0.123}):
                pass
            rows.append({"query": q, "status": s, "client_ms": round(ms), "costDollars": cost,
                         "trace_id": root.trace_id})
    lf.flush()
    # 2. Read back through the public API. 공개 API 로 다시 읽기.
    back = {}
    for i in range(30):
        time.sleep(5)
        obs = []
        for row in rows:
            # v1 /observations is 404 in events_only mode; v2 needs the field groups named.
            d = api("GET", f"/api/public/v2/observations?traceId={row['trace_id']}&limit=50&fields=core,basic,usage,model,metadata")
            obs += d.get("data") or []
        names = [o.get("name") for o in obs]
        if names.count("search-fee") == len(rows) and names.count("tool-cost-control") == len(rows):
            back = obs
            break
    def cost_of(o):
        return o.get("totalCost") if o.get("totalCost") is not None else (o.get("costDetails") or {}).get("total")
    fees = [o for o in back if o.get("name") == "search-fee"]
    ctrl = [o for o in back if o.get("name") == "tool-cost-control"]
    lab.notes.update(run=run, rows=rows, observations_read=len(back),
                     fee_obs_keys=sorted(fees[0].keys()) if fees else [],
                     fee_costs=[cost_of(o) for o in fees], fee_usage=[o.get("usageDetails") for o in fees],
                     control_costs=[cost_of(o) for o in ctrl], control_cost_details=[o.get("costDetails") for o in ctrl],
                     langfuse_fee_total=round(sum(cost_of(o) or 0 for o in fees), 6),
                     exa_costDollars_total=round(sum(r["costDollars"] or 0 for r in rows), 6))
    lab.save()


def lab04():
    """Call the AI SDK route in integrations/vercel-ai-sdk/ while it is deployed. Needs LAB04_URL and
    LAB04_TOKEN; the deployment holds the Exa and Anthropic keys, so remove it right after.
    integrations/vercel-ai-sdk/ 의 AI SDK 라우트를 배포된 동안 부른다. LAB04_URL, LAB04_TOKEN 필요.
    배포에 Exa·Anthropic 키가 들어가므로 끝나면 바로 지운다."""
    import os, urllib.parse, urllib.error
    lab = Lab("integrations", "04-vercel-ai-sdk")
    url, tok = os.environ["LAB04_URL"].rstrip("/"), os.environ["LAB04_TOKEN"]
    rows = []
    # Negative check first: no token must be refused. 토큰 없는 호출은 거절돼야 한다.
    try:
        urllib.request.urlopen(url + "/api/search?q=test", timeout=30)
        lab.notes["no_token_status"] = 200
    except urllib.error.HTTPError as e:
        lab.notes["no_token_status"] = e.code
    for q in ["What is the default index_granularity of a ClickHouse MergeTree table?",
              "In which Redis version were vector sets introduced as a data type?",
              "2026년 한국의 최저임금은 시간당 얼마인가? 출처 URL 과 함께 답해줘."]:
        t0 = time.time()
        req = urllib.request.Request(url + "/api/search?q=" + urllib.parse.quote(q), headers={"x-lab-token": tok})
        with urllib.request.urlopen(req, timeout=120) as r:
            j = json.loads(r.read())
        j["client_ms"] = round((time.time() - t0) * 1000)
        exa = sum(c or 0 for c in j.get("exaCost") or [])
        if exa:
            lab.charge(exa, f"route search: {q[:26]}")
        rows.append({"question": q, **j})
        print(f"  {q[:44]:46s} {j['searches']} search  {j['ms']} ms server  {j['client_ms']} ms client")
    lab.notes.update(rows=rows, package="@exalabs/ai-sdk 2.1.0, ai 6.0.347, @ai-sdk/anthropic 3.0.148")
    lab.save()


def lab06():
    """exa-js (the TypeScript/JavaScript SDK) against plain HTTP: integrations/exa-js/lab.mjs sends
    each request through the SDK, records the body it actually sent, sends that body again with
    plain fetch and compares. Needs `npm install` in integrations/exa-js/ first.
    exa-js 대 일반 HTTP: integrations/exa-js/lab.mjs 가 SDK 로 보내고, 실제로 보낸 본문을 일반
    fetch 로 다시 보내 비교한다. 먼저 integrations/exa-js/ 에서 `npm install`."""
    import subprocess
    lab = Lab("integrations", "06-exa-js")
    here = Path(__file__).resolve().parent / "exa-js"
    p = subprocess.run(["node", "lab.mjs"], cwd=here, capture_output=True, text=True, timeout=600)
    if p.returncode:
        print(p.stderr[-2000:]); raise SystemExit(1)
    out = json.loads(p.stdout)
    for c in out["cases"]:
        for side in ("sdk", "plain"):
            if c[side]["cost"]:
                lab.charge(c[side]["cost"], f"{side}: {c['name']}")
        print(f"  {c['name']:34s} sdk ${c['sdk']['cost']}  plain ${c['plain']['cost']}  same urls {c['sameUrls']}")
    lab.notes.update(out)
    lab.save()


def lab07():
    """exa-py (the Python SDK) against plain HTTP: integrations/exa-py/lab.py runs under the venv in
    integrations/exa-py/.venv (`python3 -m venv .venv && .venv/bin/pip install -r requirements.txt`),
    records the body the SDK sent, sends it again with urllib and compares.
    exa-py 대 일반 HTTP: integrations/exa-py/lab.py 를 그 폴더의 .venv 에서 돌려 SDK 가 보낸 본문을
    남기고, urllib 로 다시 보내 비교한다."""
    import subprocess
    lab = Lab("integrations", "07-exa-py")
    here = Path(__file__).resolve().parent / "exa-py"
    p = subprocess.run([str(here / ".venv" / "bin" / "python"), "lab.py"], cwd=here,
                       capture_output=True, text=True, timeout=600)
    if p.returncode:
        print(p.stderr[-2000:]); raise SystemExit(1)
    out = json.loads(p.stdout)
    for c in out["cases"]:
        for side in ("sdk", "plain"):
            if c[side]["cost"]:
                lab.charge(c[side]["cost"], f"{side}: {c['name']}")
        print(f"  {c['name']:34s} sdk ${c['sdk']['cost']}  plain ${c['plain']['cost']}  same urls {c['sameUrls']}")
    lab.notes.update(out)
    lab.save()

def lab08():
    """LangChain (langchain-exa) and LlamaIndex (llama-index-tools-exa) against plain HTTP: runs
    integrations/frameworks/lab.py once in each of its venvs (see requirements-*.txt there). The
    wrappers' own calls report no cost to the caller, so each is charged from the plain repeat's
    costDollars, which sends the same body.
    LangChain, LlamaIndex 대 일반 HTTP: integrations/frameworks/lab.py 를 venv 마다 한 번 돌린다.
    래퍼 호출은 비용을 돌려주지 않으므로 같은 본문을 보낸 일반 요청의 costDollars 로 기록한다."""
    import subprocess
    lab = Lab("integrations", "08-frameworks")
    here = Path(__file__).resolve().parent / "frameworks"
    runs = []
    for fw in ("langchain", "llamaindex"):
        p = subprocess.run([str(here / f".venv-{fw}" / "bin" / "python"), "lab.py", fw], cwd=here,
                           capture_output=True, text=True, timeout=600)
        if p.returncode:
            print(p.stderr[-2000:]); raise SystemExit(1)
        out = json.loads(p.stdout.strip().splitlines()[-1])
        cost = out["plain"]["cost"] or 0
        lab.charge(cost, f"{fw}: wrapper call (same body as plain)")
        lab.charge(cost, f"{fw}: plain repeat")
        print(f"  {fw:11s} ${cost} x2  same urls {out['sameUrls']}  body {json.dumps(out['sdkBody'])[:120]}")
        runs.append(out)
    lab.notes["runs"] = runs
    lab.save()


OPUS55 = {"input": 4.00, "cache_write_5m": 5.00, "cache_write_1h": 8.00, "cache_read": 0.20, "output": 20.00}


def claude_cost(calls: list[dict]) -> dict:
    """Claude Opus 5.5 cost from the usage of each Messages response, at the list prices per million
    tokens on https://platform.claude.com/docs/en/about-claude/pricing (read 2026-12-20).
    Messages 응답마다의 usage 로 계산한 Claude Opus 5.5 비용. 정가는 위 페이지(2026-12-20 확인)."""
    t = {"input": 0, "cache_write_5m": 0, "cache_write_1h": 0, "cache_read": 0, "output": 0}
    n = 0
    for c in calls:
        if c.get("host") != "anthropic":
            continue
        n += 1
        u = c.get("usage") or {}
        t["input"] += u.get("input_tokens") or 0
        t["output"] += u.get("output_tokens") or 0
        t["cache_read"] += u.get("cache_read_input_tokens") or 0
        cc = u.get("cache_creation") or {}
        w5, w1 = cc.get("ephemeral_5m_input_tokens") or 0, cc.get("ephemeral_1h_input_tokens") or 0
        if not (w5 or w1):
            w5 = u.get("cache_creation_input_tokens") or 0
        t["cache_write_5m"] += w5
        t["cache_write_1h"] += w1
    cost = sum(t[k] * OPUS55[k] for k in t) / 1e6
    return {"requests": n, "tokens": t, "cost_usd_list_price": round(cost, 4), "price_per_mtok": OPUS55,
            "price_source": "platform.claude.com/docs/en/about-claude/pricing, read 2026-12-20"}


def _framework(num: str, fw: str, name: str, mode: str | None = None):
    """One framework from integrations/agent-frameworks/lab.py, run in its own venv. Exa calls are
    charged from the costDollars each response carried (seen by the spy); Claude tokens are priced
    with claude_exa.PRICE_PER_MTOK and kept in the result file, not the Exa ledger.
    프레임워크 하나를 자기 venv 에서 돌린다. Exa 비용은 스파이가 본 응답의 costDollars, Claude 토큰은
    결과 파일에만 남긴다."""
    import os
    import subprocess
    from exa_lab import budget, spent
    if spent() >= budget():
        raise SystemExit(f"budget reached: ledger ${spent():.4f} >= ${budget():.2f}")
    lab = Lab("integrations", f"{num}-{name}")
    here = Path(__file__).resolve().parent / "agent-frameworks"
    p = subprocess.run([str(here / f".venv-{fw}" / "bin" / "python"), "lab.py", mode or fw], cwd=here,
                       capture_output=True, text=True, timeout=900, env=dict(os.environ))
    lines = p.stdout.strip().splitlines()
    if not lines:
        print(p.stderr[-3000:]); raise SystemExit(1)
    out = json.loads(lines[-1])
    exa = [c for c in out["calls"] if c["host"] == "exa"]
    for i, c in enumerate(exa, 1):
        lab.charge(c.get("costDollars") or 0, f"{fw}: Exa {c['method']} {c['path']} #{i} (cost from the response)")
    out["claude"] = claude_cost(out["calls"])
    out["exa_cost"] = round(sum(c.get("costDollars") or 0 for c in exa), 6)
    lab.notes = out
    print(f"  {fw}: exa calls {len(exa)} ${out['exa_cost']}  claude {out['claude']['requests']} req "
          f"${out['claude']['cost_usd_list_price']}  error {out['error']}", file=sys.stderr)
    lab.save()


def lab11():
    _framework("11", "crewai", "crewai")


def lab12():
    _framework("12", "ag2", "ag2")


def lab13():
    _framework("13", "pydanticai", "pydantic-ai")


def lab14():
    _framework("14", "pydanticai", "assistant-tools", mode="assistant-tools")


def lab16():
    """Keyless /search and /contents: the 402 challenge for x402, MPP and World AgentKit. No payment
    header is sent, so nothing is paid. The headers are read with urllib directly, since Lab.call keeps
    only the body.
    키 없는 /search, /contents: x402, MPP, World AgentKit 의 402 응답. 결제 헤더를 보내지 않으므로
    지불은 없다."""
    import base64
    import urllib.error
    lab = Lab("integrations", "16-payments-402")
    rows = []
    for path, body in (("/search", {"query": "ClickHouse lightweight updates", "numResults": 1}),
                       ("/contents", {"urls": ["https://clickhouse.com/docs"]})):
        req = urllib.request.Request("https://api.exa.ai" + path, data=json.dumps(body).encode(), method="POST",
                                     headers={"Content-Type": "application/json", "User-Agent": "notes-on-exa-labs"})
        t0 = time.perf_counter()
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                status, hdrs, raw = r.status, dict(r.headers), r.read()
        except urllib.error.HTTPError as e:
            status, hdrs, raw = e.code, dict(e.headers), e.read()
        ms = round((time.perf_counter() - t0) * 1000)
        decoded = {}
        for k, v in hdrs.items():
            if k.lower() in ("payment-required", "x-payment-required"):
                try:
                    decoded[k] = json.loads(base64.b64decode(v + "=" * (-len(v) % 4)))
                except Exception:
                    decoded[k] = None
        try:
            jb = json.loads(raw) if raw else None
        except ValueError:
            jb = {"_raw": raw[:800].decode("utf-8", "replace")}
        rows.append({"path": path, "body": body, "status": status, "client_ms": ms,
                     "headers": {k: v for k, v in hdrs.items() if k.lower() not in ("set-cookie", "cf-ray", "date")},
                     "decoded": decoded, "response": jb})
        lab.charge(0.0, f"keyless {path}: status {status}, no payment sent")
        print(f"  keyless {path:<10} {status}  {ms} ms  headers {sorted(hdrs)}", file=sys.stderr)
    lab.notes["rows"] = rows
    lab.save()


LABS = {"01": lab01, "02": lab02, "03": lab03, "04": lab04, "05": lab05, "06": lab06, "07": lab07, "08": lab08, "11": lab11, "12": lab12, "13": lab13, "14": lab14, "16": lab16}

if __name__ == "__main__":
    picks = list(LABS) if sys.argv[1:] == ["all"] else sys.argv[1:]
    for k in picks:
        print(f"integrations {k}", file=sys.stderr)
        LABS[k]()

"""mitmproxy addon for Integrations 17-19: records what a CLI agent sends, holds the keys, stops the spend.

The agent's container shares this container's network, and its HTTPS is redirected here, so nothing in
the agent's configuration changes. The agent only has placeholder keys; the real ones are put in here,
on requests that already carry a key header, for api.anthropic.com and api.exa.ai alone.
Each call becomes one JSON line in /out/<run>.jsonl: no page text, no system prompt text.
Once the recorded cost of all runs reaches a cap, further requests to that API get a 402 from here.
POSTs to hosts not listed in ALLOW_POST are refused and recorded.

실습 17-19 용 mitmproxy 애드온. 에이전트가 보낸 것을 기록하고, 키를 대신 갖고, 비용을 막는다.
에이전트 컨테이너는 자리표시 키만 갖고, 실제 키는 키 헤더가 있는 요청에만 여기서 넣는다.
호출마다 /out/<run>.jsonl 에 한 줄(페이지 본문과 시스템 프롬프트 본문은 남기지 않음).
"""
import glob
import json
import os
import time

from mitmproxy import http

OUT = "/out"
CAP = {"exa": float(os.environ["CAP_EXA"]), "anthropic": float(os.environ["CAP_CLAUDE"])}
KEYS = {"api.exa.ai": os.environ["REAL_EXA"], "api.anthropic.com": os.environ["REAL_ANTHROPIC"]}
KIND = {"api.exa.ai": "exa", "mcp.exa.ai": "exa-mcp", "api.anthropic.com": "anthropic"}
ALLOW_POST = set(KIND) | {"github.com", "search.parallel.ai", "api.firecrawl.dev", "api.keenable.ai"}
# $ per million tokens: input, 5-minute cache write, 1-hour cache write, cache read, output.
PRICE = {"claude-opus-5-5": (4, 5, 8, 0.20, 20)}
UNKNOWN = (10, 12.5, 20, 1, 50)  # a model not in the table counts high, so the cap errs early


def run_name():
    try:
        return open(f"{OUT}/current").read().strip() or "none"
    except OSError:
        return "none"


def total(kind):
    t = 0.0
    for p in glob.glob(f"{OUT}/*.jsonl"):
        for line in open(p):
            r = json.loads(line)
            if r["kind"] == kind:
                t += r.get("cost") or 0
    return t


def write(rec):
    with open(f"{OUT}/{run_name()}.jsonl", "a") as f:
        f.write(json.dumps(rec, ensure_ascii=False) + "\n")


def jload(s):
    try:
        return json.loads(s)
    except (ValueError, TypeError):
        return None


def events(text):
    return [e for e in (jload(l[5:].strip()) for l in text.splitlines() if l.startswith("data:")) if isinstance(e, dict)]


def search_tool(body):
    """The web search tool's definition as it was sent to Claude, if there is one."""
    tools = (body.get("tools") or []) if isinstance(body, dict) else []
    return next((t for t in tools if t.get("name") == "web_search"), None)


def shape(body):
    """What a Messages request looks like, without its text."""
    s = body.get("system")
    return {"model": body.get("model"), "max_tokens": body.get("max_tokens"), "stream": body.get("stream"),
            "thinking": body.get("thinking"), "output_config": body.get("output_config"),
            "system_chars": len(s if isinstance(s, str) else "".join(b.get("text", "") for b in s or [])),
            "tools": [t.get("name") for t in body.get("tools") or []],
            "tools_chars": len(json.dumps(body.get("tools") or [])),
            "messages": len(body["messages"])}


def claude_cost(model, u):
    i, w5, w1, r, o = PRICE.get(model, UNKNOWN)
    split = u.get("cache_creation") or {}
    h1 = split.get("ephemeral_1h_input_tokens") or 0
    m5 = (u.get("cache_creation_input_tokens") or 0) - h1
    return ((u.get("input_tokens") or 0) * i + m5 * w5 + h1 * w1
            + (u.get("cache_read_input_tokens") or 0) * r + (u.get("output_tokens") or 0) * o) / 1e6


def claude_response(text):
    """usage, stop reason and tool calls, streamed or not."""
    d = jload(text)
    if isinstance(d, dict):
        tools = [{"name": b.get("name"), "input": json.dumps(b.get("input"), ensure_ascii=False)[:600]}
                 for b in d.get("content") or [] if b.get("type") == "tool_use"]
        return d.get("usage") or {}, d.get("stop_reason"), tools, d.get("error")
    usage, stop, blocks, err = {}, None, {}, None
    for e in events(text):
        t = e.get("type")
        if t == "message_start":
            usage.update(e["message"].get("usage") or {})
        elif t == "message_delta":
            usage.update({k: v for k, v in (e.get("usage") or {}).items() if v is not None})
            stop = (e.get("delta") or {}).get("stop_reason") or stop
        elif t == "content_block_start" and e["content_block"].get("type") == "tool_use":
            blocks[e["index"]] = {"name": e["content_block"].get("name"), "input": ""}
        elif t == "content_block_delta" and e["index"] in blocks:
            blocks[e["index"]]["input"] += (e.get("delta") or {}).get("partial_json") or ""
        elif t == "error":
            err = e.get("error")
    for b in blocks.values():
        b["input"] = b["input"][:600]
    return usage, stop, list(blocks.values()), err


def request(flow: http.HTTPFlow):
    host, req = flow.request.pretty_host, flow.request
    flow.metadata["t0"] = time.time()
    kind = KIND.get(host)
    if req.method not in ("GET", "HEAD") and host not in ALLOW_POST:
        flow.metadata["blocked"] = "host not allowed"
        flow.response = http.Response.make(403, b'{"error":"blocked by lab proxy"}', {"content-type": "application/json"})
        return
    if kind in CAP and total(kind) >= CAP[kind]:
        flow.metadata["blocked"] = "cap reached"
        flow.response = http.Response.make(402, b'{"error":"lab cap reached"}', {"content-type": "application/json"})
        return
    if host in KEYS:
        had = [h for h in ("x-api-key", "authorization") if h in req.headers]
        flow.metadata["key_header"] = had
        if had:
            for h in had:
                del req.headers[h]
            req.headers["x-api-key"] = KEYS[host]
    elif host == "mcp.exa.ai":
        flow.metadata["key_header"] = [h for h in ("x-api-key", "authorization") if h in req.headers]


def response(flow: http.HTTPFlow):
    req, res = flow.request, flow.response
    host = req.pretty_host
    kind = KIND.get(host, "other")
    rec = {"at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(flow.metadata["t0"])), "kind": kind, "host": host,
           "method": req.method, "path": req.path.split("?")[0], "status": res.status_code,
           "ms": round((time.time() - flow.metadata["t0"]) * 1000)}
    if flow.metadata.get("blocked"):
        rec["blocked"] = flow.metadata["blocked"]
        rec["request_bytes"] = len(req.raw_content or b"")
        body = jload(req.get_text(strict=False) or "")
        rec["search_tool"] = search_tool(body)
        if isinstance(body, dict) and "messages" in body:
            rec["request"] = shape(body)
        write(rec)
        return
    body = jload(req.get_text(strict=False) or "")
    text = "" if kind == "other" else (res.get_text(strict=False) or "")
    rec["user_agent"] = req.headers.get("user-agent")
    if kind != "other":
        rec["key_header"] = flow.metadata.get("key_header")
    if kind == "exa":
        d = jload(text) or {}
        rec["integration"] = req.headers.get("x-exa-integration")
        rec["body"] = body
        rec["cost"] = float(((d.get("costDollars") or {}).get("total")) or 0)
        rec["requestId"] = d.get("requestId")
        rec["urls"] = [r.get("url") for r in d.get("results") or []]
        rec["chars"] = {k: sum(len(r.get(k) or "") if k != "highlights" else sum(map(len, r.get(k) or []))
                               for r in d.get("results") or []) for k in ("text", "highlights", "summary")}
        if res.status_code >= 400:
            rec["error"] = d.get("error")
    elif kind == "exa-mcp":
        msgs = body if isinstance(body, list) else [body] if isinstance(body, dict) else []
        rec["rpc"] = [{"method": m.get("method"), **({"tool": m["params"].get("name"), "arguments": m["params"].get("arguments")}
                       if m.get("method") == "tools/call" else {})} for m in msgs]
        rec["query"] = dict(req.query)
        rec["response_chars"] = len(text)
        for e in events(text) + ([jload(text)] if isinstance(jload(text), dict) else []):
            r = e.get("result") or {}
            if e.get("error") or r.get("isError"):
                rec["error"] = json.dumps(e.get("error") or r.get("content"))[:300]
            if r.get("tools"):
                rec["tools"] = [t["name"] for t in r["tools"]]
            if r.get("serverInfo"):
                rec["server"] = r["serverInfo"]
    elif kind == "anthropic":
        rec["integration"] = None
        if isinstance(body, dict) and "messages" in body:
            rec["request"] = shape(body)
            rec["search_tool"] = search_tool(body)
        usage, stop, tools, err = claude_response(text)
        rec.update(usage=usage, stop_reason=stop, tool_calls=tools)
        if req.path.split("?")[0] == "/v1/messages":
            rec["cost"] = round(claude_cost((body or {}).get("model"), usage), 6)
        if err:
            rec["error"] = err
    elif req.method != "GET":
        # The keyless pool's other vendors: which tool was asked, nothing else.
        rec["rpc"] = [{"method": (body or {}).get("method"), "tool": ((body or {}).get("params") or {}).get("name")}]
        rec["response_bytes"] = len(res.raw_content or b"")
    write(rec)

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


LABS = {"01": lab01, "02": lab02, "05": lab05}

if __name__ == "__main__":
    picks = list(LABS) if sys.argv[1:] == ["all"] else sys.argv[1:]
    for k in picks:
        print(f"integrations {k}", file=sys.stderr)
        LABS[k]()

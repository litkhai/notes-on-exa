"""Integrations 11-13: CrewAI, AG2 and Pydantic AI with their Exa tools and Claude as the model.
Run under one of the venvs here (see requirements-*.txt): `.venv-crewai/bin/python lab.py crewai`,
`.venv-ag2/bin/python lab.py ag2`, `.venv-pydanticai/bin/python lab.py pydanticai`.
A spy on requests and httpx records each call to api.exa.ai and api.anthropic.com: the request
body, the status, Exa's costDollars and Anthropic's usage. Prints one JSON document.
Run through `python3 integrations/labs.py 11 12 13`, which loads the keys and keeps the ledger.

Integrations 11-13: CrewAI, AG2, Pydantic AI 의 Exa 도구, 모델은 Claude. 여기 venv 중 하나로 돌린다.
requests 와 httpx 스파이가 api.exa.ai, api.anthropic.com 호출마다 요청 본문, 상태, Exa 의
costDollars, Anthropic 의 usage 를 남긴다. JSON 하나를 출력한다.
"""
import importlib.metadata as md
import json
import os
import sys
import time

import httpx
import requests

which = sys.argv[1]
MODEL = "claude-opus-5-5"
Q = ("Which ClickHouse release added lightweight UPDATE statements, and when was it released? "
     "Answer in two sentences and give the source URL.")
calls = []


def _host(url):
    u = str(url)
    return "exa" if "api.exa.ai" in u else "anthropic" if "api.anthropic.com" in u else None


def _record(host, method, url, body, status, data):
    path = "/" + str(url).split("://", 1)[1].split("/", 1)[1].split("?")[0]
    rec = {"host": host, "method": method, "path": path, "status": status}
    if isinstance(body, (bytes, str)) and body:
        try:
            body = json.loads(body)
        except ValueError:
            body = None
    if host == "exa":
        rec["body"] = body
        if isinstance(data, dict):
            rec["costDollars"] = (data.get("costDollars") or {}).get("total")
            rec["results"] = len(data.get("results") or [])
    else:
        if isinstance(body, dict):
            rec["body_keys"] = sorted(body)
            rec["model"] = body.get("model")
            rec["stream"] = body.get("stream")
            rec["tools"] = [t.get("name") for t in body.get("tools") or []]
            rec["temperature"] = body.get("temperature")
        if isinstance(data, dict):
            rec["usage"] = data.get("usage")
            rec["stop_reason"] = data.get("stop_reason")
            if status >= 400:
                rec["error"] = data.get("error")
    calls.append(rec)


_rsend = requests.Session.send


def rsend(self, req, **kw):
    r = _rsend(self, req, **kw)
    h = _host(req.url)
    if h:
        try:
            data = r.json()
        except ValueError:
            data = None
        _record(h, req.method, req.url, req.body, r.status_code, data)
    return r


requests.Session.send = rsend


def _sse_usage(text):
    """Usage from a streamed Messages response: message_start then message_delta events."""
    usage, stop = {}, None
    for line in text.splitlines():
        if not line.startswith("data: "):
            continue
        try:
            ev = json.loads(line[6:])
        except ValueError:
            continue
        if ev.get("type") == "message_start":
            usage.update(ev["message"].get("usage") or {})
        elif ev.get("type") == "message_delta":
            usage.update({k: v for k, v in (ev.get("usage") or {}).items() if v is not None})
            stop = (ev.get("delta") or {}).get("stop_reason") or stop
    return {"usage": usage, "stop_reason": stop}


def _hx_data(r):
    ct = r.headers.get("content-type", "")
    if "text/event-stream" in ct:
        return _sse_usage(r.text)
    try:
        return r.json()
    except ValueError:
        return None


_hsend, _asend = httpx.Client.send, httpx.AsyncClient.send


def hsend(self, req, **kw):
    stream = kw.pop("stream", False)
    r = _hsend(self, req, stream=False, **kw) if _host(req.url) else _hsend(self, req, stream=stream, **kw)
    h = _host(req.url)
    if h:
        _record(h, req.method, req.url, req.content, r.status_code, _hx_data(r))
    return r


async def asend(self, req, **kw):
    stream = kw.pop("stream", False)
    h = _host(req.url)
    r = await _asend(self, req, stream=False if h else stream, **kw)
    if h:
        _record(h, req.method, req.url, req.content, r.status_code, _hx_data(r))
    return r


httpx.Client.send, httpx.AsyncClient.send = hsend, asend


def _patch(mod):
    """The anthropic SDK 2.x sends through `httpx2`, a separate package with httpx's API."""
    s, a = mod.Client.send, mod.AsyncClient.send

    def send(self, req, **kw):
        stream = kw.pop("stream", False)
        h = _host(req.url)
        r = s(self, req, stream=False if h else stream, **kw)
        if h:
            _record(h, req.method, req.url, req.content, r.status_code, _hx_data(r))
        return r

    async def asend2(self, req, **kw):
        stream = kw.pop("stream", False)
        h = _host(req.url)
        r = await a(self, req, stream=False if h else stream, **kw)
        if h:
            _record(h, req.method, req.url, req.content, r.status_code, _hx_data(r))
        return r

    mod.Client.send, mod.AsyncClient.send = send, asend2


try:
    import httpx2
    _patch(httpx2)
except ImportError:
    pass

t0 = time.time()
answer, err, pkgs, setup = None, None, [], ""
try:
    if which == "crewai":
        # The page's custom tool, with the import that works on crewai-tools 1.x
        # (the page's `from crewai_tools import tool` raises ImportError). memory=True is left
        # out: it needs an embeddings provider, which the page does not set up.
        from crewai import LLM, Agent, Crew, Task
        from crewai.tools import tool
        from exa_py import Exa

        @tool("Exa search and get contents")
        def search_and_get_contents_tool(question: str) -> str:
            """Tool using Exa's Python SDK to run semantic search and return result highlights."""
            exa = Exa(api_key=os.environ["EXA_API_KEY"])
            response = exa.search(question, type="auto", num_results=10, contents={"highlights": True})
            return "".join(
                f"<Title id={i}>{r.title}</Title><URL id={i}>{r.url}</URL>"
                f"<Highlight id={i}>{''.join(r.highlights or [])}</Highlight>"
                for i, r in enumerate(response.results))

        llm = LLM(model=f"anthropic/{MODEL}")
        researcher = Agent(role="Researcher", goal="Answer questions about databases with sources",
                           backstory="You check facts against primary sources.",
                           tools=[search_and_get_contents_tool], llm=llm, allow_delegation=False,
                           verbose=False)
        task = Task(description=Q, expected_output="Two sentences and a source URL.", agent=researcher)
        answer = str(Crew(agents=[researcher], tasks=[task], verbose=False).kickoff())
        pkgs = ["crewai", "crewai-tools", "exa-py", "anthropic"]
        setup = "page's custom @tool (exa.search, num_results=10, highlights), one Researcher agent, one Task"
    elif which == "ag2":
        import asyncio

        from ag2 import Agent
        from ag2.config import AnthropicConfig
        from ag2.extensions.tools.search import ExaToolkit

        agent = Agent("researcher", config=AnthropicConfig(model=MODEL), tools=[ExaToolkit()])

        async def main():
            reply = await agent.ask(Q)
            return await reply.content()

        answer = asyncio.run(main())
        pkgs = ["ag2", "exa-py", "anthropic"]
        setup = "page's example: Agent(config=AnthropicConfig, tools=[ExaToolkit()]), agent.ask"
    elif which == "pydanticai":
        from pydantic_ai import Agent
        from pydantic_ai_harness.exa import ExaSearch

        agent = Agent(f"anthropic:{MODEL}", capabilities=[ExaSearch()])
        res = agent.run_sync(Q)
        answer = res.output
        pkgs = ["pydantic-ai-slim", "pydantic-ai-harness", "exa-py", "anthropic"]
        setup = "page's example: Agent('anthropic:...', capabilities=[ExaSearch()]), run_sync"
    elif which == "assistant-tools":
        # The page "Search and fetch tools for assistants": its two tool descriptions verbatim,
        # its request settings, its failure messages, its grounding rules; Claude via the anthropic SDK.
        import datetime as dt

        import anthropic
        TODAY = dt.date.today().isoformat()
        H = {"x-api-key": os.environ["EXA_API_KEY"], "Content-Type": "application/json"}
        FAIL = [  # statuses[].error.tag -> the page's message
            (("CRAWL_NOT_FOUND", "ENTITY_NOT_FOUND", "CRAWL_HTTP_404", "CRAWL_HTTP_410"),
             "Exa could not retrieve the page at this URL. Do not retry it; search for another URL or source"),
            (("CRAWL_TIMEOUT", "CRAWL_LIVECRAWL_TIMEOUT", "CRAWL_HTTP_408"),
             "Fetching the page timed out. One retry may work; otherwise use another source"),
            (("SOURCE_NOT_AVAILABLE", "CRAWL_MODERATED_", "CRAWL_HTTP_403"),
             "Exa could not fetch this page: the site blocked or restricted access, or the fetch was stopped. Retrying will not help; use another source"),
            (("CRAWL_HTTP_429",), "The site is limiting requests. Retrying now will not help; try again later or use another source"),
            (("CRAWL_HTTP_401",), "This page needs a login. Retrying will not help; use another source"),
            (("CRAWL_EMPTY_CONTENT", "CRAWL_UNEXPECTED_CONTENT_TYPE", "CRAWL_HTML_TOO_LARGE", "CRAWL_RESPONSE_CONVERSION_ERROR"),
             "Exa could not get readable text from this page, as happens with search pages, app pages and videos. Use a different URL for this content"),
            (("CRAWL_SSL_ERROR", "CRAWL_REDIRECT_LOOP"),
             "The site's redirects or security certificate are broken. Retrying will not help; use another URL or source"),
            (("CRAWL_NETWORK_ERROR", "CRAWL_HTTP_5"),
             "The site could not be reached or returned a server error. One retry may work; otherwise use another source"),
            (("CONTENT_NOT_CACHED",), "Exa has no stored copy of this page. Use another source"),
        ]

        def fail_msg(tag):
            for tags, msg in FAIL:
                if any(tag == t or (t.endswith("_") or t == "CRAWL_HTTP_5") and tag.startswith(t) for t in tags):
                    return msg
            return f"{tag}: the page could not be read"

        def web_search(query, objective, include_domains=None):
            body = {"query": query, "objective": objective, "type": "auto", "contents": {"highlights": True}}
            if include_domains:
                body["includeDomains"] = include_domains
            r = requests.post("https://api.exa.ai/search", json=body, headers=H, timeout=120).json()
            if include_domains and not r.get("results"):
                body.pop("includeDomains")  # the page: search once more without a filter we added
                r = requests.post("https://api.exa.ai/search", json=body, headers=H, timeout=120).json()
            return "\n\n".join(f"{x.get('title')}\n{x.get('url')}\n" + " ".join(x.get("highlights") or [])
                                for x in r.get("results", [])) or "No results."

        def web_fetch(urls, need_current=False):
            body = {"urls": urls, "text": {"maxCharacters": 15000}}
            if need_current:
                body["maxAgeHours"] = 0
            r = requests.post("https://api.exa.ai/contents", json=body, headers=H, timeout=180).json()
            st = {s.get("id"): s for s in r.get("statuses") or []}
            out = []
            for u in urls:
                s = st.get(u) or {}
                res = next((x for x in r.get("results", []) if x.get("url") == u or x.get("id") == u), None)
                if s.get("status") == "error" or res is None:
                    tag = (s.get("error") or {}).get("tag") or "UNKNOWN"
                    out.append(f"{u}\nERROR {tag}: {fail_msg(tag)}")
                    continue
                mark = "" if s.get("source") == "crawled" else "\n[possibly out of date: not crawled for this request]"
                out.append(f"{u}{mark}\n{(res.get('text') or '')[:15000]}")
            return "\n\n---\n\n".join(out)

        tools = [
            {"name": "web_search",
             "description": f"Search the web. Call it before answering whenever the answer could have changed since your training data, or when you need a page you do not have. Today is {TODAY}. Describe the page you want instead of listing keywords. An empty result does not prove a thing does not exist, so reword the query before giving up.",
             "input_schema": {"type": "object", "required": ["query", "objective"], "properties": {
                 "query": {"type": "string", "description": "The page you want, described in natural language."},
                 "objective": {"type": "string", "description": "Goal for this search turn; say which documents should rank first, which should be excluded, and what specific facts or figures to pull from them."},
                 "include_domains": {"type": "array", "items": {"type": "string"}, "description": "Restrict results to these sites. Use only when the user named the site."}}}},
            {"name": "web_fetch",
             "description": "Read web pages or PDFs as text. Set need_current to true when the answer depends on a value that changes, such as a price, stock or opening hours. When a page fails, follow the message after its error. Never state a price or availability from a copy marked as possibly out of date as current.",
             "input_schema": {"type": "object", "required": ["urls"], "properties": {
                 "urls": {"type": "array", "items": {"type": "string"}, "description": "Full URLs, including https://."},
                 "need_current": {"type": "boolean", "description": "true when you need the value as it is right now."}}}},
        ]
        system = ("Cite the page each fact came from, or leave the fact out. Call a price, stock level or open "
                  "status current only when it came from a page read with need_current whose source is crawled. "
                  "When no result has a required fact, say so and give the best link. Keep answers under 80 words.")
        client = anthropic.Anthropic()
        QS = ["What does a Raspberry Pi 5 with 8GB cost right now on the official Raspberry Pi site?",
              "Summarise https://clickhouse.com/docs/en/sql-reference/statements/this-page-does-not-exist in one sentence."]
        rows = []
        for q in QS:
            msgs, used = [{"role": "user", "content": q}], []
            for _ in range(8):
                resp = client.messages.create(model=MODEL, max_tokens=8000, system=system, tools=tools,
                                              messages=msgs, output_config={"effort": "medium"})
                msgs.append({"role": "assistant", "content": resp.content})
                if resp.stop_reason != "tool_use":
                    break
                results = []
                for b in resp.content:
                    if b.type == "tool_use":
                        used.append({"tool": b.name, "input": b.input})
                        txt = web_search(**b.input) if b.name == "web_search" else web_fetch(**b.input)
                        used[-1]["result_head"] = txt[:400]
                        results.append({"type": "tool_result", "tool_use_id": b.id, "content": txt})
                msgs.append({"role": "user", "content": results})
            rows.append({"question": q, "tool_calls": used, "stop_reason": resp.stop_reason,
                         "answer": "".join(b.text for b in resp.content if b.type == "text")})
        answer = rows
        pkgs = ["anthropic", "requests"]
        setup = "the page's two tools and settings, written by hand; Claude via the anthropic SDK, effort medium"
except Exception as e:  # recorded, not hidden
    err = f"{type(e).__name__}: {str(e)[:600]}"

ver = {}
for p in pkgs:
    try:
        ver[p] = md.version(p)
    except md.PackageNotFoundError:
        ver[p] = None
print(json.dumps({"framework": which, "model": MODEL, "question": Q, "setup": setup,
                  "versions": ver, "python": sys.version.split()[0], "seconds": round(time.time() - t0, 1),
                  "answer": answer, "error": err, "calls": calls}, ensure_ascii=False))

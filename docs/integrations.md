---
layout: default
title: Integrations
permalink: /integrations/
---

# Integrations

<div class="lang" data-lang="en" markdown="1">

## English

<div class="warn" markdown="1">
**Status: run 2026-12-14, 15, 19 and 20**

- All 17 labs ran (09, Exa in Slack, in a DM on 2026-12-19 and a channel on 2026-12-20; 10 to 16 and 21 on 2026-12-20; 16 records the payment challenge without paying; 17 to 20 and 22 to 24 are planned in [#87](https://github.com/litkhai/notes-on-exa/issues/87) and [#88](https://github.com/litkhai/notes-on-exa/issues/88))
- Lab 04's Vercel deployment removed after the run
- API facts from the Exa docs, read 2026-12-14
- Design notes draw on the [Langfuse search benchmark]({{ '/benchmark/' | relative_url }}) of 2026-12-13 and its [lab code](https://github.com/litkhai/langfuse-hols/tree/main/labs/v4/search-bench)
</div>

Exa inside the tools you already use: an MCP server for chat clients and coding agents, a client tool in your own model loop, SDK adapters, and tracing so you can see what each search cost.

### Key concepts

| Way in | What it is | Key needed |
|---|---|---|
| Exa MCP | Hosted server at `https://mcp.exa.ai/mcp`: web search, page fetch, Exa Agent, Exa Connect | Search and fetch work without one at a free rate limit; Agent needs sign-in or a key |
| Claude Code plugin | `claude plugin install exa@claude-plugins-official` | Sign-in |
| Client tool | A `search(query)` tool you define; your code calls Exa and returns results to the model | Yes |
| OpenAI SDK compatibility | Exa endpoints as a drop-in for chat completions and responses | Yes |
| AI SDK by Vercel | The `@exalabs/ai-sdk` package | Yes |
| Exa in Slack | A Slack app installed from the dashboard: mention @Exa in a channel or DM it, and it answers in a thread. Each request is an Exa Agent run billed to the team | No key; installed from the dashboard through Slack's OAuth |
| OpenAPI spec | `https://exa.ai/docs/exa-spec.json` (or `.yaml`), which the docs call the source of truth for request and response schemas. API clients such as Postman and Bruno import it as a collection | Yes, to call; no, to import |

Sources: [Exa MCP](https://exa.ai/docs/get-started/exa-mcp.md), [Anthropic tool calling](https://exa.ai/docs/integrations/tool-calling/anthropic.md), [OpenAI SDK compatibility](https://exa.ai/docs/integrations/openai-sdk.md), [AI SDK by Vercel](https://exa.ai/docs/integrations/vercel/ai-sdk.md).

### Design notes

- **Client tool or server tool.** A model provider's built-in web search runs inside one model call, picks its own engine and puts result pages into the input. A client tool adds a second model call but lets you pick the engine and the result format. In the benchmark, Exa as a client tool with highlights cost 0.64× the provider's server tool per correct answer, with no accuracy difference detected, and was 0.16 s faster per question on `claude-haiku-5-5`.
- **The tool definition can stay tiny.** The benchmark's whole tool was a name, one sentence and a single `query` string; the loop allowed at most 3 searches of 5 results each. Lab 02 starts from that definition.
- **Model price decides what to optimise.** On a $1-per-million-token model, search fees were 44–60% of cost and result size mattered most; at $0.10 they were 81–93%, and the fee per search and searches per question mattered most.
- **Tracing search fees in Langfuse.** In Langfuse 4.56.0, usage and cost on a `tool` observation were dropped. Carrying each search's fee on a small `generation` with a custom model priced per `requests` made Langfuse compute it, and the result matched Exa's own `costDollars` to the cent. Lab 03 reuses that pattern.

### Labs

| Lab | Covers | Source page |
|---|---|---|
| [01 Exa MCP in Claude Code]({{ '/integrations/exa-mcp/' | relative_url }}) | The plugin, then the hosted server without a key; which tools appear | [Exa in Claude Code](https://exa.ai/docs/integrations/claude-web-desktop.md) |
| [02 Claude tool use with Exa]({{ '/integrations/claude-tool-use/' | relative_url }}) | A client-tool loop: tool definition, search, second turn, citations | [Anthropic tool calling](https://exa.ai/docs/integrations/tool-calling/anthropic.md) |
| [03 Tracing with Langfuse]({{ '/integrations/langfuse-tracing/' | relative_url }}) | Search fees as generations, reconciled with `costDollars` | [Search reference](https://exa.ai/docs/reference/search.md) |
| [04 AI SDK on Vercel]({{ '/integrations/vercel-ai-sdk/' | relative_url }}) | `@exalabs/ai-sdk` in a route on this site's own Vercel project | [AI SDK by Vercel](https://exa.ai/docs/integrations/vercel/ai-sdk.md) |
| [05 OpenAI SDK compatibility]({{ '/integrations/openai-compat/' | relative_url }}) | The OpenAI client pointed at Exa; what maps and what does not | [OpenAI SDK compatibility](https://exa.ai/docs/integrations/openai-sdk.md) |
| [06 exa-js against plain HTTP]({{ '/integrations/exa-js/' | relative_url }}) | The same requests through the TypeScript/JavaScript SDK and through `fetch`: what the SDK adds | [SDK Quickstart](https://exa.ai/docs/sdks/quickstart.md) |
| [07 exa-py against plain HTTP]({{ '/integrations/exa-py/' | relative_url }}) | The same five requests through the Python SDK and through `urllib` | [SDK Quickstart](https://exa.ai/docs/sdks/quickstart.md) |
| [08 LangChain and LlamaIndex]({{ '/integrations/langchain-llamaindex/' | relative_url }}) | Each framework's Exa retriever, called without an LLM: the request it sends and what comes back | [LangChain](https://exa.ai/docs/integrations/langchain.md), [LlamaIndex](https://exa.ai/docs/integrations/llamaindex.md) |
| [09 Exa in Slack]({{ '/integrations/exa-slack/' | relative_url }}) | Install, three questions in a DM (one a thread follow-up, one naming an Exa Connect provider), then two in a channel with a follow-up: what each run is sent and what it costs | [Exa in Slack](https://exa.ai/docs/integrations/exa-slack.md) |
| [10 OpenAPI-built clients: Postman and Bruno]({{ '/integrations/api-clients/' | relative_url }}) | Import the spec with each tool's own converter, then run the same nine requests in both, each response checked against the spec's schema for its status | [OpenAPI Specification](https://exa.ai/docs/admin/openapi-spec.md) |
| [11 CrewAI]({{ '/integrations/crewai/' | relative_url }}) | The page's Exa tool in one CrewAI agent with Claude: every call to Exa and Anthropic, and what it cost | [CrewAI](https://exa.ai/docs/integrations/crewai.md) |
| [12 AG2]({{ '/integrations/ag2/' | relative_url }}) | `ExaToolkit` in an AG2 agent with Claude, the same question and the same record | [AG2](https://exa.ai/docs/integrations/ag2.md) |
| [13 Pydantic AI]({{ '/integrations/pydantic-ai/' | relative_url }}) | The `ExaSearch` capability in a Pydantic AI agent with Claude, the same question and the same record | [Pydantic AI](https://exa.ai/docs/integrations/pydantic-ai.md) |
| [14 Search and fetch tools for assistants]({{ '/integrations/assistant-tools/' | relative_url }}) | The guide's `web_search` and `web_fetch` written by hand for Claude: a price that must be current and a URL that does not exist | [Search and fetch tools for assistants](https://exa.ai/docs/integrations/tool-calling/assistant-tools.md) |
| [15 n8n]({{ '/integrations/n8n/' | relative_url }}) | Self-hosted n8n in Docker with the community Exa node, run from the CLI: two Search nodes and what each returns | [n8n](https://exa.ai/docs/integrations/n8n.md) |
| [16 Paying per request: the 402 challenge]({{ '/integrations/payments-402/' | relative_url }}) | A keyless `/search` and `/contents`: the x402 and MPP challenge Exa returns, decoded, with nothing paid | [x402](https://exa.ai/docs/integrations/payments/x402/quickstart.md), [MPP](https://exa.ai/docs/integrations/payments/mpp/quickstart.md) |
| [21 Vercel AI Gateway]({{ '/integrations/ai-gateway/' | relative_url }}) | `gateway.tools.exaSearch()` on the gateway's free tier: who calls Exa, whose options win, and what the gateway bills | [Vercel AI Gateway](https://exa.ai/docs/integrations/vercel/ai-gateway.md) |

### Results

Run 2026-12-14 and 2026-12-15 from Seoul on the Starter plan. Labs 01 and 05 call the HTTP API with the Python standard library; lab 02 uses the Anthropic Python SDK 2.20.0, lab 03 the Langfuse Python SDK, lab 04 a Node function on Vercel, lab 06 exa-js, lab 07 exa-py and lab 08 LangChain and LlamaIndex (versions in each row). Records: [`integrations/results/`](https://github.com/litkhai/notes-on-exa/tree/main/integrations/results), script [`integrations/labs.py`](https://github.com/litkhai/notes-on-exa/tree/main/integrations/labs.py).

<figure class="shot"><img src="{{ '/assets/shots/run-integrations.png' | relative_url }}" alt="Terminal capture of the Integrations lab runs"><figcaption>Billed calls of the track as recorded in <code>results/ledger.csv</code>, drawn by <code>scripts/render-shots.py</code>. Polling calls are left out.</figcaption></figure>

| Lab | What came back |
|---|---|
| 01 Exa MCP, no key | JSON-RPC over streamable HTTP to `https://mcp.exa.ai/mcp`. Server `exa-search-server` 3.7.0, protocol `2025-06-18`, a session header on `initialize`. Two tools: `web_search_exa` (`query`, `numResults`, `objective`) and `web_fetch_exa` (`urls`, `maxCharacters`, `offset`). A Korean query returned ClickHouse's Korean docs in 550 ms, 8,008 characters of text. Another call hit the free rate limit: the answer was a tool result with `isError: true` and a message to create a key, not a JSON-RPC or HTTP error |
| 02 Claude tool use with Exa | `claude-opus-5-5` at effort `medium` through the Anthropic Python SDK's tool runner ([`scripts/claude_exa.py`](https://github.com/litkhai/notes-on-exa/blob/main/scripts/claude_exa.py)), one `web_search` tool that calls Exa `/search` (`auto`, 5 results, highlights). Three questions (ClickHouse `index_granularity`, Redis vector sets, Korea's 2026 minimum wage in Korean): each took one search and two model turns, 4.1–6.2 s end to end, and cited the URLs it used. Answers: 8192 rows; Redis 8.0; 10,320 won an hour, citing the labour ministry. Per question: $0.007 of Exa search and $0.019–$0.025 of model tokens (3,200–4,600 in, about 300 out) |
| 03 Tracing with Langfuse | Run 2026-12-15 on the local Langfuse v4.56.0 stack from langfuse-hols (OSS, `events_only`), Python SDK 4.17.0. Five Exa searches, each traced as a `search` tool with a `search-fee` generation under it whose model `exa-search-auto` is priced at $0.007 per request. Read back through the public API: Langfuse priced the five fees at $0.035, the same as the $0.035 Exa returned in `costDollars`. A control `tool` observation sent with `cost_details {total: 0.123}` was stored with no cost. On this deployment `GET /api/public/observations` and `/traces` return 404 (*not available … in Langfuse v4 events_only mode*); `GET /api/public/v2/observations` works but returns cost only when asked for the field groups (`fields=core,basic,usage,model,metadata`) |
| 04 AI SDK on Vercel | Run 2026-12-15. A route in [`integrations/vercel-ai-sdk/`](https://github.com/litkhai/notes-on-exa/tree/main/integrations/vercel-ai-sdk) (`@exalabs/ai-sdk` 2.1.0, `ai` 6.0.347, `@ai-sdk/anthropic` 3.0.148, `claude-opus-5-5`, `webSearch({numResults: 5})`), deployed to a throwaway Vercel project with the keys and a token, called, then deleted about four minutes later (the URL answered 404 twelve seconds after). A call without the token got 401. The same three questions as lab 02 each took one search and two model steps, 4.1–6.1 s in the function (region `iad1`), with the same answers. The tool returns Exa's whole response, `costDollars` included ($0.007 a search). Read from the package source: it sends `contents.text` of 3,000 characters and `livecrawl: "fallback"` unless told otherwise; the docs page lists `maxAgeHours` as the freshness default |
| 05 OpenAI SDK compatibility | `POST /chat/completions` with `model: exa`: 200 in 1.5 s, OpenAI-shaped (`choices`, `usage` with zero tokens), 8 citations, no `costDollars`. The dashboard counted it as one Answer ($0.005). `model: exa-research` returned `410 RESEARCH_RETIRED` |
| 06 exa-js against plain HTTP | Run 2026-12-24 with exa-js 2.31.0 on Node 26 (first run 2026-12-15 with 2.30.0; the bodies sent were identical) ([`integrations/exa-js/`](https://github.com/litkhai/notes-on-exa/tree/main/integrations/exa-js)). Each call went through a `fetch` hook that kept the body the SDK sent; the same body was then sent with plain `fetch`. Five cases (search three ways, `getContents`, `answer`): one HTTP request each, the same URLs and the same `costDollars` both ways (one five-result search came back in a different order), so the SDK changes nothing on the wire beyond what it puts in the body. What it puts there: `search(query)` with no options adds `contents.text.maxCharacters: 10000`, so ten results came back with 84,767 characters of page text for the same $0.007 as `contents: false`, which returned none; `answer` adds `stream: false, text: false, model: "exa"`. Headers: `content-type`, `x-api-key` and `User-Agent: exa-node 2.31.0`. Read from the package source: the 10,000 is `DEFAULT_MAX_CHARACTERS`, and the client takes a `fetch` option, which is what made the hook possible |
| 07 exa-py against plain HTTP | Run 2026-12-15 with exa-py 2.30.0 on Python 3.15 ([`integrations/exa-py/`](https://github.com/litkhai/notes-on-exa/tree/main/integrations/exa-py)), the five requests of lab 06, each sent through the SDK, which a spy on `requests.post` recorded, then again with `urllib`. exa-py sent the same bodies as exa-js 2.30.0, including the default `contents.text.maxCharacters: 10000` on search, except for `answer`, where it left out `"model": "exa"`; the answer still came back with 8 citations. Every SDK request matched its plain repeat in URLs, characters and cost. One HTTP call per method, User-Agent `exa-py/2.30.0`. The SDK returns objects (`SearchResponse`, `AnswerResponse`) with snake_case fields such as `cost_dollars` |
| 08 LangChain and LlamaIndex | Run 2026-12-15 ([`integrations/frameworks/`](https://github.com/litkhai/notes-on-exa/tree/main/integrations/frameworks)), one search each, three results, no LLM, each repeated with `urllib`. Both wrap exa-py and send one HTTP call. **LangChain** (`langchain-exa` 1.2.0, `langchain-core` 1.9.5, exa-py 2.30.0): `ExaSearchRetriever(k=3, highlights=True)`, the docs' example, also asked for full text with no cap (`contents: {text: true, highlights: true}`), so each document carried 6,633 to 29,568 characters; exa-py raised a `DeprecationWarning` for the `search_and_contents()` it uses. **LlamaIndex** (`llama-index-tools-exa` 0.7.0, `llama-index-core` 0.14.26): it pins `exa-py<2`, so pip installed exa-py 1.16.2, a major version behind lab 07; it sends User-Agent `llama-index`, asks for highlights only, and returns documents with the highlight text and no metadata, not even the URL. Both cost $0.007, the same as the plain repeat, which returned the same three URLs |
| 09 Exa in Slack | Run 2026-12-19 ([#55](https://github.com/litkhai/notes-on-exa/issues/55)). Installed from Dashboard → Exa in Slack with Slack's OAuth. The app asks for 15 scopes, among them `channels:history`, `groups:history` and `users:read.email`; Exa receives only channels it is invited to and its own DMs. Questions went to a DM. **Each DM message became one Exa Agent run.** Q1 (*What changed in the Exa API docs this month? Cite the pages.*) was sent as a 274-character rewrite with `effort: "auto"`, `budget.maxCostDollars: 5` and a system prompt on formatting, citations, tables, answer language and the user's local time; 10 searches, 58 s, **$0.167**. The reply led with a one-line answer, then two tables (7 documentation changes, 4 SDK releases) with links to exa.ai pages and GitHub releases. A question asked earlier by hand was rewritten the same way and cost $0.291 (23 searches, 87 s). **Q2, a reply in Q1's thread with no mention, made no new run**: it answered with the four changes that touch `/search`, and the balance fell by exactly Q1 plus Q3 across the three. **Q3 named Fiber.ai**: it went unrewritten, with `effort: "low"`, no budget and `dataSources: [{provider: "fiber"}]`; 37 s, a table of five companies, and **$0.645, of which $0.62 was seven Fiber calls**. The dashboard's Agent tab lists Slack runs, with the rewritten query, but shows no cost; `GET /agent/runs/{id}` with the team's key returns it, while `GET /agent/runs` did not list them. **In a channel on 2026-12-20 ([#80](https://github.com/litkhai/notes-on-exa/issues/80)) every run went at `effort: "low"` with no budget, $0.025 each, and a thread reply with no mention did make a new run.** Details and screens: [the lab page]({{ '/integrations/exa-slack/' | relative_url }}) |
| 10 OpenAPI-built clients | Run 2026-12-20 ([#61](https://github.com/litkhai/notes-on-exa/issues/61), [`integrations/api-clients/`](https://github.com/litkhai/notes-on-exa/tree/main/integrations/api-clients)). The spec (OpenAPI 3.1.0, 64 operations on 42 paths) was converted with Postman's own `openapi-to-postmanv2` 6.4.6 and with `bru import openapi` from `@usebruno/cli` 4.4.0, then run with `newman` 6.2.3 and `bru run`. Each response was validated with Ajv inside the client's own test sandbox. **Both importers made a Search example that fails:** each filled the optional `compliance` field with its only enum value, `"hipaa"`, which the spec itself marks *Enterprise-only*, so the unedited example returned `403 FEATURE_DISABLED` in both (not billed). Postman's example also sends `"<string>"` and `"<dateTime>"` placeholders. **Bruno dropped the path-level `servers`** that move Websets to `https://api.exa.ai/websets`: its `GET /v0/teams/me` went to `api.exa.ai` and got 404, while Postman's (a second base URL, `baseUrl1`) got 200. **Postman's Agent example uses `effort: "auto"`**, the metered default; Bruno's uses `minimal`. A request built by filling in Postman's example runs metered unless `effort` is changed. Every other response matched its schema in both clients: Search, Contents, Answer, the 403 error, Agent create, the finished run, the run list and team info. **The run's events did not:** they came in eight types, five of them outside the spec's five-value enum (`function_call_arguments.done`, `output_item.added`, `search_trace`, `source.added`, `source.truncated`). The Agent flow (create, poll until `completed`, events) ran as a loop inside each collection with `setNextRequest`; two polls each. A broken schema, injected by hand, failed in both runners |
| 11–13 Agent frameworks | Run 2026-12-20 ([#85](https://github.com/litkhai/notes-on-exa/issues/85), [`integrations/agent-frameworks/`](https://github.com/litkhai/notes-on-exa/tree/main/integrations/agent-frameworks)), each page's example with `claude-opus-5-5`, one question, every HTTP call recorded. All three answered 25.7, July 24, 2025. **CrewAI** 1.15.54: the page's `from crewai_tools import tool` raises `ImportError` (it is `crewai.tools`); one search, five Anthropic calls including three `count_tokens`, Claude $0.033. **AG2** 1.4.4: `ExaToolkit` asked for 10,000 characters of text per result and the page texts went back to Claude, 34,253 tokens written to the cache, Claude $0.178. **Pydantic AI** 2.83.0: two searches of five results with highlights, Claude $0.083. Request history tags AG2 only; CrewAI and Pydantic AI show as `EXA-PY-SDK`. Details: [11]({{ '/integrations/crewai/' | relative_url }}), [12]({{ '/integrations/ag2/' | relative_url }}), [13]({{ '/integrations/pydantic-ai/' | relative_url }}) |
| 14 Search and fetch tools | Run 2026-12-20. The guide's two tools written by hand for Claude. A product page fetched with `maxAgeHours: 0` came back crawled but with no price, so Claude searched and gave the April 2026 brief's $175 with its caveats; a missing URL came back as `CRAWL_NOT_FOUND` at $0 and Claude said so instead of guessing. Exa $0.015, Claude $0.096. [Details]({{ '/integrations/assistant-tools/' | relative_url }}) |
| 15 n8n | Run 2026-12-20, n8n 3.6.8 in Docker, `n8n-nodes-exa-official` 0.5.2, CLI only. *Results Only* gives one item per result without `costDollars`; *Text* gives an answer with grounding. Credential import needs one server start first, and `n8n execute` cannot run beside the server. Request history tags `N8N`. $0.014. [Details]({{ '/integrations/n8n/' | relative_url }}) |
| 16 Paying per request | Run 2026-12-20, $0. A keyless `/search` and `/contents` return 402 `X402_PAYMENT_REQUIRED` with an x402 v2 `payment-required` header (seven USDC offers on Base, Solana, World Chain and Arc; $0.007 and $0.001, the key price) and an MPP `WWW-Authenticate: Payment` challenge on Tempo. Nothing was paid. [Details]({{ '/integrations/payments-402/' | relative_url }}) |
| 21 Vercel AI Gateway | Run 2026-12-20 ([#88](https://github.com/litkhai/notes-on-exa/issues/88)), `ai` 7.1.15, on the litkhai team's free gateway credit. Claude is not on the free tier (403), so `mistral/mistral-5-nano`. The gateway runs the search inside the generation and returns Exa's `requestId` and `costDollars`; options set in `exaSearch()` override what the model asks for. Each search was billed at exactly $0.007 in gateway credit, $0.016 for two runs, and none appears in our Exa request history. [Details]({{ '/integrations/ai-gateway/' | relative_url }}) |

<figure class="shot"><img src="{{ '/assets/shots/detail-exa-js.png' | relative_url }}" alt="exa-js lab table: five cases with the body the SDK sent, characters returned, cost, and whether plain fetch gave the same URLs and cost"><figcaption>Integrations 06: the body exa-js sent for each case. Same URLs and cost as plain <code>fetch</code> every time.</figcaption></figure>

<figure class="shot"><img src="{{ '/assets/shots/langfuse-lab03-fee.png' | relative_url }}" alt="Local Langfuse trace for lab 03: under exa-lab03, a search tool with a search-fee generation priced $0.007 with model exa-search-auto and usage requests 1, and a tool-cost-control observation with no cost. The organization name is hidden"><figcaption>Lab 03 in the local Langfuse: the fee on the generation is priced, the cost sent on <code>tool-cost-control</code> is not. Organization name hidden.</figcaption></figure>

### In the dashboard

Screens of [dashboard.exa.ai](https://dashboard.exa.ai) taken 2026-12-15 on the account that ran the labs.

- **Request history names the client.** Each request carries a source: `API` for plain HTTP, plus `EXA-JS-SDK` for exa-js (lab 06, whose SDK and plain rows alternate with the same query and cost) and `VERCEL-AI-SDK` for `@exalabs/ai-sdk` (lab 04, the Korean minimum-wage and Redis questions). Lab 06's plain `fetch` calls sent the same body and show only `API`, so the tag follows the client, not the request body.

<figure class="shot"><img src="{{ '/assets/shots/dashboard-requests.png' | relative_url }}" alt="Request History: rows of the same query alternating between source API and API plus EXA-JS-SDK, and rows with VERCEL-AI-SDK for the lab 04 questions, each $0.0070"><figcaption>Request history: lab 06's SDK and plain calls side by side, and lab 04's calls through the AI SDK. Name, email, team ID, key and balance hidden.</figcaption></figure>

- **exa-py has its own tag.** Lab 07's SDK calls show `API` plus `EXA-PY-SDK`, and their `urllib` repeats show only `API`. The Answer tab puts every client side by side: `EXA-PY-SDK` (lab 07), `EXA-JS-SDK` (lab 06), plain `API` and `PLAYGROUND`.

<figure class="shot"><img src="{{ '/assets/shots/dashboard-requests-answer-sources.png' | relative_url }}" alt="Request History, Answer tab: the Redis vector sets question from source API plus EXA-PY-SDK and from API alone, a playground question with source PLAYGROUND, and the same Redis question from API plus EXA-JS-SDK, each $0.0050 with 8 results"><figcaption>The Answer tab: one source per client, the playground included.</figcaption></figure>

- **LlamaIndex has a tag, LangChain does not.** Lab 08's LlamaIndex call shows `LLAMAINDEX-INTEGRATION`; the LangChain call shows only `EXA-PY-SDK`, the same as a direct exa-py call, so request history cannot tell LangChain traffic apart.

<figure class="shot"><img src="{{ '/assets/shots/dashboard-requests-frameworks.png' | relative_url }}" alt="Request History, Search tab: four rows of the ClickHouse lightweight deletes query at $0.0070 with 3 results, sources API, API plus LLAMAINDEX-INTEGRATION, API, and API plus EXA-PY-SDK, below them lab 08's monitor run as a fast search"><figcaption>Lab 08: LlamaIndex has its own tag; LangChain shows up as exa-py.</figcaption></figure>

- **Exa in Slack.** The dashboard page lists the installation (workspace, date, who installed it) and what the app does. Slack runs appear on the Agent tab of request history with the rewritten query, status and duration, but no cost (screens taken 2026-12-19).

<figure class="shot"><img src="{{ '/assets/shots/dashboard-exa-in-slack.png' | relative_url }}" alt="Dashboard, Exa in Slack: an Add Exa Agent to Slack card with an Install button, an Installations table with one row installed December 19 2026 at 22:07, and three cards: Ask Exa anywhere, Exa Connect providers, Structured lists and tables"><figcaption>Dashboard → Exa in Slack after the install. Workspace, name, email and balance hidden.</figcaption></figure>

<figure class="shot"><img src="{{ '/assets/shots/slack-dm-thread.png' | relative_url }}" alt="Slack DM with Exa: two questions in the channel, and Q1's thread on the right with Exa's one-line answer about the December changelog entries and the start of a table of documentation changes"><figcaption>Lab 09, Q1 in a DM with Exa: a one-line answer, then tables with links. Workspace, names and avatars hidden.</figcaption></figure>

<figure class="shot"><img src="{{ '/assets/shots/slack-dm-fiber.png' | relative_url }}" alt="Slack DM with Exa: Q3 naming Fiber.ai and its thread on the right with a Companies and headquarters table listing Oracle in Austin, Texas and NVIDIA, Intel and AMD in Santa Clara, California"><figcaption>Lab 09, Q3: the Fiber.ai question. Seven Fiber calls cost $0.62 of its $0.645.</figcaption></figure>

### Observability

[Agent runs in Langfuse and ClickStack]({{ '/integrations/langfuse-clickstack/' | relative_url }}): Exa Agent results loaded into a self-hosted Langfuse and ClickStack on one ClickHouse, with four scores computed from Exa's grounding and four new runs traced end to end ($0.074, 2026-12-20).

### Cost

The keyless MCP calls cost nothing; the one `/chat/completions` call was billed as an Answer, $0.005; lab 02's three searches cost $0.021; lab 03's searches $0.070 (a first run stopped at the read-back step and was run again); lab 04's $0.028 including one local check before deploying; lab 06's $0.112 over two runs and lab 07's $0.056, each run sending its five requests twice (SDK and plain); lab 08's $0.028, two searches each repeated. Lab 10 cost $0.05: $0.025 for each client's run of the same collection (Search $0.007, Contents $0.001, Answer $0.005, Agent `minimal` $0.012). Lab 09's six Slack runs cost $1.178: in the DM $0.291 for the question asked by hand, $0.167 for Q1 and $0.645 for Q3, with Q2 free; in the channel $0.025 for each of three runs. Labs 11 to 14 cost $0.050 of Exa search ($0.007, $0.007, $0.021 over two runs, and $0.015), lab 15 $0.014, lab 16 nothing, and lab 21 nothing on our account: its two searches were billed by Vercel, $0.016 of the team's free gateway credit including model tokens. The track used $1.612 of Exa credit, $0.264 before lab 09. Claude tokens at list price, $0.068 for lab 02, $0.091 for lab 04 and $0.390 for labs 11 to 14 ($0.033, $0.178, $0.083 and $0.096; lab 13's first run was not measured), are billed by Anthropic and kept in the result files, not in the Exa ledger. Lab 04's Vercel function ran on the litkhai team's plan for about four minutes.

### Not covered

Paid requests with x402 or MPP (they need a funded wallet), and the n8n editor UI (it needs an n8n account). Other integrations on Exa's list are in [#81](https://github.com/litkhai/notes-on-exa/issues/81). In Slack: `!ultra` (Agent Ultra) and `!max`, and file attachments. For lab 10: importing into the Postman desktop app (signed out, its lightweight API Client sends single requests; collections and environments need a signed-in workspace, per Postman's docs read 2026-12-20), Insomnia, and the Websets, Monitors and Batches endpoints.

</div>

<div class="lang" data-lang="ko" markdown="1">

## 한국어

<div class="warn" markdown="1">
**상태: 2026-12-14, 15, 19, 20 실행**

- 실습 17개 모두 실행(09 Exa in Slack 은 DM 2026-12-19, 채널 2026-12-20, 10 ~ 16 과 21 은 2026-12-20, 16 은 결제 없이 결제 요구만 기록, 17 ~ 20 과 22 ~ 24 는 [#87](https://github.com/litkhai/notes-on-exa/issues/87), [#88](https://github.com/litkhai/notes-on-exa/issues/88) 에 계획)
- 실습 04 의 Vercel 배포는 실행 뒤 삭제
- API 사실은 Exa 문서(2026-12-14 확인)에서
- 설계 포인트는 2026-12-13 의 [Langfuse 검색 벤치마크]({{ '/benchmark/' | relative_url }})와 [실습 코드](https://github.com/litkhai/langfuse-hols/tree/main/labs/v4/search-bench) 참고
</div>

이미 쓰는 도구 안의 Exa. 채팅 클라이언트와 코딩 에이전트를 위한 MCP 서버, 내 모델 루프 안의 클라이언트 도구, SDK 어댑터, 그리고 검색마다 비용을 볼 수 있게 하는 트레이싱입니다.

### 핵심 개념

| 연결 방식 | 무엇인가 | 키 필요 |
|---|---|---|
| Exa MCP | `https://mcp.exa.ai/mcp` 의 호스팅 서버. 웹 검색, 페이지 가져오기, Exa Agent, Exa Connect | 검색·가져오기는 키 없이 무료 속도 제한으로, Agent 는 로그인이나 키 필요 |
| Claude Code 플러그인 | `claude plugin install exa@claude-plugins-official` | 로그인 |
| 클라이언트 도구 | 직접 정의한 `search(query)` 도구. 내 코드가 Exa 를 부르고 결과를 모델에 돌려준다 | 예 |
| OpenAI SDK 호환 | chat completions·responses 를 대체하는 Exa 엔드포인트 | 예 |
| AI SDK by Vercel | `@exalabs/ai-sdk` 패키지 | 예 |
| Exa in Slack | 대시보드에서 설치하는 Slack 앱. 채널에서 @Exa 를 멘션하거나 DM 을 보내면 스레드로 답한다. 요청 하나가 팀에 청구되는 Exa Agent 실행 하나 | 키 없음. 대시보드에서 Slack OAuth 로 설치 |
| OpenAPI 스펙 | `https://exa.ai/docs/exa-spec.json`(또는 `.yaml`). 문서는 요청과 응답 스키마의 기준이라고 함. Postman, Bruno 같은 API 클라이언트가 컬렉션으로 가져옴 | 호출에는 필요, 가져오기에는 불필요 |

출처: [Exa MCP](https://exa.ai/docs/get-started/exa-mcp.md), [Anthropic tool calling](https://exa.ai/docs/integrations/tool-calling/anthropic.md), [OpenAI SDK compatibility](https://exa.ai/docs/integrations/openai-sdk.md), [AI SDK by Vercel](https://exa.ai/docs/integrations/vercel/ai-sdk.md).

### 설계 포인트

- **클라이언트 도구냐 서버 도구냐.** 모델 제공자의 내장 웹 검색은 모델 호출 한 번 안에서 돌고, 엔진을 스스로 고르고, 결과 페이지를 입력에 넣습니다. 클라이언트 도구는 모델 호출이 한 번 더 들지만 엔진과 결과 형식을 고를 수 있습니다. 벤치마크에서 highlights 를 쓴 클라이언트 도구 Exa 는 정답당 비용이 제공자 서버 도구의 0.64배였고, 정확도 차이는 검출되지 않았으며, `claude-haiku-5-5` 에서 질문당 0.16초 빨랐습니다.
- **도구 정의는 작아도 됩니다.** 벤치마크의 도구는 이름, 한 문장 설명, `query` 문자열 하나가 전부였고, 루프는 결과 5개짜리 검색을 최대 3번 허용했습니다. 실습 02 는 그 정의에서 시작합니다.
- **모델 가격이 무엇을 최적화할지 정합니다.** 100만 토큰당 $1 모델에서는 검색 요금이 비용의 44–60% 였고 결과 크기가 가장 중요했습니다. $0.10 에서는 81–93% 였고 검색당 요금과 질문당 검색 수가 가장 중요했습니다.
- **Langfuse 에서 검색 요금 추적.** Langfuse 4.56.0 에서 `tool` observation 의 사용량과 비용은 저장되지 않았습니다. 검색마다 요금을 `requests` 단위 커스텀 모델을 쓴 작은 `generation` 에 실으면 Langfuse 가 계산했고, 그 값은 Exa 의 `costDollars` 와 센트 단위까지 같았습니다. 실습 03 은 그 방식을 그대로 씁니다.

### 실습

| 실습 | 다루는 것 | 출처 페이지 |
|---|---|---|
| [01 Claude Code 의 Exa MCP]({{ '/integrations/exa-mcp/' | relative_url }}) | 플러그인, 그다음 키 없는 호스팅 서버. 어떤 도구가 보이는지 | [Exa in Claude Code](https://exa.ai/docs/integrations/claude-web-desktop.md) |
| [02 Exa 를 쓰는 Claude tool use]({{ '/integrations/claude-tool-use/' | relative_url }}) | 클라이언트 도구 루프: 도구 정의, 검색, 두 번째 턴, 인용 | [Anthropic tool calling](https://exa.ai/docs/integrations/tool-calling/anthropic.md) |
| [03 Langfuse 트레이싱]({{ '/integrations/langfuse-tracing/' | relative_url }}) | generation 으로 실은 검색 요금, `costDollars` 와 대조 | [Search reference](https://exa.ai/docs/reference/search.md) |
| [04 Vercel 의 AI SDK]({{ '/integrations/vercel-ai-sdk/' | relative_url }}) | 이 사이트 Vercel 프로젝트의 라우트에서 `@exalabs/ai-sdk` | [AI SDK by Vercel](https://exa.ai/docs/integrations/vercel/ai-sdk.md) |
| [05 OpenAI SDK 호환]({{ '/integrations/openai-compat/' | relative_url }}) | Exa 를 가리키는 OpenAI 클라이언트, 무엇이 맞고 무엇이 안 맞는지 | [OpenAI SDK compatibility](https://exa.ai/docs/integrations/openai-sdk.md) |
| [06 exa-js 대 일반 HTTP]({{ '/integrations/exa-js/' | relative_url }}) | 같은 요청을 TypeScript/JavaScript SDK 와 `fetch` 로: SDK 가 덧붙이는 것 | [SDK Quickstart](https://exa.ai/docs/sdks/quickstart.md) |
| [07 exa-py 대 일반 HTTP]({{ '/integrations/exa-py/' | relative_url }}) | 같은 요청 다섯 가지를 Python SDK 와 `urllib` 로 | [SDK Quickstart](https://exa.ai/docs/sdks/quickstart.md) |
| [08 LangChain 과 LlamaIndex]({{ '/integrations/langchain-llamaindex/' | relative_url }}) | 각 프레임워크의 Exa 검색기를 LLM 없이 호출: 보내는 요청과 돌아오는 것 | [LangChain](https://exa.ai/docs/integrations/langchain.md), [LlamaIndex](https://exa.ai/docs/integrations/llamaindex.md) |
| [09 Exa in Slack]({{ '/integrations/exa-slack/' | relative_url }}) | 설치, DM 질문 세 개(하나는 스레드 후속 질문, 하나는 Exa Connect 제공자 지정), 그다음 채널 질문 두 개와 후속 질문: 실행마다 무엇이 보내지고 얼마인지 | [Exa in Slack](https://exa.ai/docs/integrations/exa-slack.md) |
| [10 OpenAPI 로 만든 클라이언트: Postman 과 Bruno]({{ '/integrations/api-clients/' | relative_url }}) | 각 도구의 변환기로 스펙을 가져오고, 같은 요청 9개를 둘 다에서 돌려 응답마다 상태 코드별 스펙 스키마로 검증 | [OpenAPI Specification](https://exa.ai/docs/admin/openapi-spec.md) |
| [11 CrewAI]({{ '/integrations/crewai/' | relative_url }}) | 페이지의 Exa 도구를 Claude 와 함께 CrewAI 에이전트 하나에: Exa 와 Anthropic 으로 간 모든 호출과 비용 | [CrewAI](https://exa.ai/docs/integrations/crewai.md) |
| [12 AG2]({{ '/integrations/ag2/' | relative_url }}) | AG2 에이전트의 `ExaToolkit` 과 Claude, 같은 질문과 같은 기록 | [AG2](https://exa.ai/docs/integrations/ag2.md) |
| [13 Pydantic AI]({{ '/integrations/pydantic-ai/' | relative_url }}) | Pydantic AI 에이전트의 `ExaSearch` 기능과 Claude, 같은 질문과 같은 기록 | [Pydantic AI](https://exa.ai/docs/integrations/pydantic-ai.md) |
| [14 어시스턴트용 검색·페치 도구]({{ '/integrations/assistant-tools/' | relative_url }}) | 가이드의 `web_search` 와 `web_fetch` 를 Claude 용으로 직접 작성: 최신이어야 하는 가격과 없는 URL | [Search and fetch tools for assistants](https://exa.ai/docs/integrations/tool-calling/assistant-tools.md) |
| [15 n8n]({{ '/integrations/n8n/' | relative_url }}) | Docker 에 직접 띄운 n8n 과 Exa 커뮤니티 노드를 CLI 로: Search 노드 두 개가 각각 돌려주는 것 | [n8n](https://exa.ai/docs/integrations/n8n.md) |
| [16 요청마다 결제: 402 응답]({{ '/integrations/payments-402/' | relative_url }}) | 키 없는 `/search` 와 `/contents`: Exa 가 돌려주는 x402, MPP 결제 요구를 결제 없이 풀어 봄 | [x402](https://exa.ai/docs/integrations/payments/x402/quickstart.md), [MPP](https://exa.ai/docs/integrations/payments/mpp/quickstart.md) |
| [21 Vercel AI Gateway]({{ '/integrations/ai-gateway/' | relative_url }}) | 게이트웨이 무료 등급에서 `gateway.tools.exaSearch()`: 누가 Exa 를 부르고, 누구의 옵션이 이기며, 게이트웨이가 얼마를 청구하나 | [Vercel AI Gateway](https://exa.ai/docs/integrations/vercel/ai-gateway.md) |

### 결과

2026-12-14 과 2026-12-15 서울에서 Starter 플랜으로 실행. 실습 01, 05 는 Python 표준 라이브러리로 HTTP API 를 호출하고, 02 는 Anthropic Python SDK 2.20.0, 03 은 Langfuse Python SDK, 04 는 Vercel 의 Node 함수, 06 은 exa-js, 07 은 exa-py, 08 은 LangChain 과 LlamaIndex 를 씁니다(버전은 행마다 적었습니다). 기록: [`integrations/results/`](https://github.com/litkhai/notes-on-exa/tree/main/integrations/results), 스크립트 [`integrations/labs.py`](https://github.com/litkhai/notes-on-exa/tree/main/integrations/labs.py).

<figure class="shot"><img src="{{ '/assets/shots/run-integrations.png' | relative_url }}" alt="Integrations 실습 실행 화면"><figcaption><code>results/ledger.csv</code> 에 기록된 이 트랙의 과금 호출을 <code>scripts/render-shots.py</code> 로 그린 것. 폴링 호출은 뺐습니다.</figcaption></figure>

| 실습 | 결과 |
|---|---|
| 01 키 없는 Exa MCP | `https://mcp.exa.ai/mcp` 에 streamable HTTP 로 JSON-RPC. 서버 `exa-search-server` 3.7.0, 프로토콜 `2025-06-18`, `initialize` 응답에 세션 헤더. 도구 두 개: `web_search_exa`(`query`, `numResults`, `objective`)와 `web_fetch_exa`(`urls`, `maxCharacters`, `offset`). 한국어 질의는 550 ms 에 ClickHouse 한국어 문서를 8,008자로 돌려줬습니다. 다른 호출 하나는 무료 한도에 걸렸는데, JSON-RPC 나 HTTP 에러가 아니라 `isError: true` 인 도구 결과로 키를 만들라는 안내가 왔습니다 |
| 02 Exa 를 쓰는 Claude tool use | Anthropic Python SDK 의 tool runner 로 `claude-opus-5-5`, effort `medium`([`scripts/claude_exa.py`](https://github.com/litkhai/notes-on-exa/blob/main/scripts/claude_exa.py)). Exa `/search`(`auto`, 결과 5개, highlights)를 부르는 `web_search` 도구 하나. 질문 세 개(ClickHouse `index_granularity`, Redis vector sets, 한국어로 2026년 최저임금): 모두 검색 1회, 모델 턴 2회, 전체 4.1–6.2초였고 쓴 URL 을 인용했습니다. 답: 8192행, Redis 8.0, 시간당 10,320원(고용노동부 인용). 질문당 Exa 검색 $0.007, 모델 토큰 $0.019–$0.025(입력 3,200–4,600, 출력 약 300) |
| 03 Langfuse 트레이싱 | 2026-12-15, langfuse-hols 의 로컬 Langfuse v4.56.0 스택(OSS, `events_only`), Python SDK 4.17.0 에서 실행. Exa 검색 5회를 각각 `search` tool 로 기록하고, 그 아래에 요청당 $0.007 로 가격을 매긴 모델 `exa-search-auto` 의 `search-fee` generation 을 달았습니다. 공개 API 로 다시 읽으니 Langfuse 가 계산한 요금 5건은 $0.035 로, Exa 가 `costDollars` 로 돌려준 $0.035 와 같았습니다. 대조군으로 `cost_details {total: 0.123}` 을 실은 `tool` observation 은 비용 없이 저장됐습니다. 이 배포에서 `GET /api/public/observations` 와 `/traces` 는 404(*Langfuse v4 events_only 모드에서는 쓸 수 없음*)였고, `GET /api/public/v2/observations` 는 동작하지만 필드 묶음(`fields=core,basic,usage,model,metadata`)을 지정해야 비용이 나옵니다 |
| 04 Vercel 의 AI SDK | 2026-12-15 실행. [`integrations/vercel-ai-sdk/`](https://github.com/litkhai/notes-on-exa/tree/main/integrations/vercel-ai-sdk) 의 라우트(`@exalabs/ai-sdk` 2.1.0, `ai` 6.0.347, `@ai-sdk/anthropic` 3.0.148, `claude-opus-5-5`, `webSearch({numResults: 5})`)를 키와 토큰을 넣은 임시 Vercel 프로젝트에 배포해 부르고, 약 4분 뒤 지웠습니다(12초 뒤 주소가 404). 토큰 없는 호출은 401 이었습니다. 실습 02 와 같은 세 질문이 각각 검색 1회, 모델 단계 2회로 함수 안에서 4.1–6.1초(리전 `iad1`) 걸렸고 답도 같았습니다. 도구는 Exa 응답 전체를 돌려주므로 `costDollars`(검색당 $0.007)도 들어 있습니다. 패키지 소스를 읽어 보면 따로 지정하지 않을 때 `contents.text` 3,000자와 `livecrawl: "fallback"` 을 보냅니다. 문서는 신선도 기본값을 `maxAgeHours` 로 적고 있습니다 |
| 05 OpenAI SDK 호환 | `model: exa` 로 `POST /chat/completions`: 1.5초에 200, OpenAI 모양(`choices`, 토큰이 0 인 `usage`), 인용 8개, `costDollars` 없음. 대시보드는 Answer 1회($0.005)로 집계했습니다. `model: exa-research` 는 `410 RESEARCH_RETIRED` |
| 06 exa-js 대 일반 HTTP | 2026-12-24, Node 26 에서 exa-js 2.31.0 으로 실행(첫 실행은 2026-12-15, 2.30.0. 보낸 본문은 똑같았음)([`integrations/exa-js/`](https://github.com/litkhai/notes-on-exa/tree/main/integrations/exa-js)). 호출마다 SDK 가 보낸 본문을 `fetch` 훅으로 남기고, 같은 본문을 일반 `fetch` 로 다시 보냈습니다. 다섯 경우(search 세 가지, `getContents`, `answer`) 모두 HTTP 요청 1회였고, 두 쪽의 URL 과 `costDollars` 가 같았습니다(결과 5개짜리 검색 하나는 순서만 달랐음). 즉 SDK 는 본문에 넣는 것 말고는 바꾸는 게 없습니다. 넣는 것: 옵션 없는 `search(query)` 는 `contents.text.maxCharacters: 10000` 을 덧붙여, 결과 10개에 페이지 본문 84,767자가 왔고 비용은 본문이 없는 `contents: false` 와 같은 $0.007 였습니다. `answer` 는 `stream: false, text: false, model: "exa"` 를 덧붙입니다. 헤더는 `content-type`, `x-api-key`, `User-Agent: exa-node 2.31.0`. 패키지 소스에서 확인: 10,000 은 `DEFAULT_MAX_CHARACTERS` 이고, 클라이언트가 `fetch` 옵션을 받아서 훅을 걸 수 있었습니다 |
| 07 exa-py 대 일반 HTTP | 2026-12-15, Python 3.15 에서 exa-py 2.30.0 으로 실행([`integrations/exa-py/`](https://github.com/litkhai/notes-on-exa/tree/main/integrations/exa-py)). 실습 06 의 요청 다섯 가지를 SDK 로 보내 `requests.post` 스파이로 기록하고, `urllib` 로 다시 보냈습니다. exa-py 는 exa-js 2.30.0 과 같은 본문을 보냈고, 검색의 기본값 `contents.text.maxCharacters: 10000` 도 같았습니다. 다른 점은 `answer` 하나로, `"model": "exa"` 를 빼고 보냈지만 답은 똑같이 인용 8개와 함께 왔습니다. SDK 요청마다 일반 요청과 URL, 글자 수, 비용이 같았습니다. 메서드당 HTTP 호출 1회, User-Agent `exa-py/2.30.0`. SDK 는 `cost_dollars` 처럼 snake_case 필드를 가진 객체(`SearchResponse`, `AnswerResponse`)를 돌려줍니다 |
| 08 LangChain 과 LlamaIndex | 2026-12-15 실행([`integrations/frameworks/`](https://github.com/litkhai/notes-on-exa/tree/main/integrations/frameworks)). 각각 검색 1회, 결과 3개, LLM 없이, `urllib` 로 다시 보내 비교했습니다. 둘 다 exa-py 를 감싸고 HTTP 호출은 1회입니다. **LangChain**(`langchain-exa` 1.2.0, `langchain-core` 1.9.5, exa-py 2.30.0): 문서 예제 그대로인 `ExaSearchRetriever(k=3, highlights=True)` 가 상한 없는 전체 본문까지 요청해(`contents: {text: true, highlights: true}`) 문서마다 6,633 ~ 29,568자가 왔고, 내부에서 쓰는 `search_and_contents()` 에 exa-py 가 `DeprecationWarning` 을 냈습니다. **LlamaIndex**(`llama-index-tools-exa` 0.7.0, `llama-index-core` 0.14.26): `exa-py<2` 로 고정되어 있어 pip 가 exa-py 1.16.2 를 설치했습니다. 실습 07 보다 메이저 버전 하나 뒤입니다. User-Agent 는 `llama-index` 이고, 하이라이트만 요청하며, 하이라이트 본문만 있고 URL 조차 없는 메타데이터 없는 문서를 돌려줍니다. 둘 다 $0.007 로 일반 요청과 같았고, 일반 요청도 같은 URL 3개를 돌려줬습니다 |
| 09 Exa in Slack | 2026-12-19 실행([#55](https://github.com/litkhai/notes-on-exa/issues/55)). 대시보드 → Exa in Slack 에서 Slack OAuth 로 설치. 앱은 권한 15개를 요청하고 그중에 `channels:history`, `groups:history`, `users:read.email` 이 있습니다. Exa 는 초대받은 채널과 자기 DM 만 받습니다. 질문은 DM 으로 보냈습니다. **DM 메시지 하나가 Exa Agent 실행 하나가 됐습니다.** Q1(*What changed in the Exa API docs this month? Cite the pages.*)은 274자로 다시 쓰여 `effort: "auto"`, `budget.maxCostDollars: 5`, 그리고 형식·인용·표·답 언어·사용자 현지 시각을 정한 시스템 프롬프트와 함께 보내졌습니다. 검색 10회, 58초, **$0.167**. 답은 한 줄 답으로 시작해 표 두 개(문서 변경 7행, SDK 릴리스 4행)에 exa.ai 페이지와 GitHub 릴리스 링크를 달았습니다. 앞서 손으로 보낸 질문도 같은 식으로 다시 쓰였고 $0.291(검색 23회, 87초)이었습니다. **멘션 없이 Q1 스레드에 단 답글인 Q2 는 새 실행을 만들지 않았습니다.** `/search` 에 닿는 변경 네 가지로 답했고, 세 질문 동안 잔액은 정확히 Q1 과 Q3 만큼 줄었습니다. **Q3 은 Fiber.ai 를 지정했습니다.** 다시 쓰이지 않았고 `effort: "low"`, 예산 없음, `dataSources: [{provider: "fiber"}]` 로 갔습니다. 37초, 회사 다섯 곳의 표, **$0.645, 그중 $0.62 가 Fiber 호출 7회**. 대시보드 Agent 탭은 Slack 실행을 다시 쓴 질의와 함께 보여 주지만 비용은 없습니다. 팀 키로 `GET /agent/runs/{id}` 를 부르면 나오고, `GET /agent/runs` 목록에는 나오지 않았습니다. **2026-12-20 채널에서는([#80](https://github.com/litkhai/notes-on-exa/issues/80)) 모든 실행이 `effort: "low"`, 예산 없이 각 $0.025 였고, 멘션 없는 스레드 답글도 새 실행을 만들었습니다.** 자세한 내용과 화면: [실습 페이지]({{ '/integrations/exa-slack/' | relative_url }}) |
| 10 OpenAPI 로 만든 클라이언트 | 2026-12-20 실행([#61](https://github.com/litkhai/notes-on-exa/issues/61), [`integrations/api-clients/`](https://github.com/litkhai/notes-on-exa/tree/main/integrations/api-clients)). 스펙(OpenAPI 3.1.0, 경로 42개에 작업 64개)을 Postman 자체 변환기 `openapi-to-postmanv2` 6.4.6 과 `@usebruno/cli` 4.4.0 의 `bru import openapi` 로 바꾼 뒤 `newman` 6.2.3 과 `bru run` 으로 돌렸습니다. 응답은 각 클라이언트의 테스트 샌드박스 안에서 Ajv 로 검증했습니다. **두 가져오기 모두 실패하는 Search 예제를 만들었습니다.** 선택 필드 `compliance` 를 유일한 enum 값 `"hipaa"` 로 채웠는데, 스펙 자체가 이를 *Enterprise 전용*이라고 적어 둔 값이라 손대지 않은 예제는 둘 다 `403 FEATURE_DISABLED`(과금 없음)를 받았습니다. Postman 예제는 `"<string>"`, `"<dateTime>"` 자리표시자도 보냅니다. **Bruno 는 Websets 를 `https://api.exa.ai/websets` 로 옮기는 경로 단위 `servers` 를 버렸습니다.** 그래서 `GET /v0/teams/me` 가 `api.exa.ai` 로 가서 404 였고, Postman(두 번째 기준 URL `baseUrl1`)은 200 이었습니다. **Postman 의 Agent 예제는 `effort: "auto"`**, 즉 사용량 과금 기본값입니다. Bruno 는 `minimal` 입니다. Postman 예제에 값만 채워 보내면 `effort` 를 바꾸지 않는 한 사용량 과금으로 돌아갑니다. 나머지 응답은 두 클라이언트 모두 스키마와 맞았습니다: Search, Contents, Answer, 403 오류, Agent 생성, 끝난 실행, 실행 목록, 팀 정보. **실행 이벤트는 맞지 않았습니다.** 여덟 종류로 왔고 그중 다섯(`function_call_arguments.done`, `output_item.added`, `search_trace`, `source.added`, `source.truncated`)은 스펙의 다섯 값 enum 밖이었습니다. Agent 흐름(생성, `completed` 까지 폴링, 이벤트)은 `setNextRequest` 로 컬렉션 안에서 반복했고, 각각 두 번 폴링했습니다. 손으로 망가뜨린 스키마는 두 실행기 모두에서 실패했습니다 |
| 11–13 에이전트 프레임워크 | 2026-12-20 실행([#85](https://github.com/litkhai/notes-on-exa/issues/85), [`integrations/agent-frameworks/`](https://github.com/litkhai/notes-on-exa/tree/main/integrations/agent-frameworks)). 각 페이지 예제를 `claude-opus-5-5` 로, 질문 하나, 모든 HTTP 호출 기록. 셋 다 25.7, 2025-07-24 로 답했습니다. **CrewAI** 1.15.54: 페이지의 `from crewai_tools import tool` 은 `ImportError`(맞는 위치는 `crewai.tools`). 검색 1회, `count_tokens` 3회를 포함한 Anthropic 호출 5회, Claude $0.033. **AG2** 1.4.4: `ExaToolkit` 이 결과마다 본문 10,000자를 요청했고 그 본문이 Claude 로 돌아가 캐시 쓰기 34,253 토큰, Claude $0.178. **Pydantic AI** 2.83.0: 결과 5개·하이라이트 검색 2회, Claude $0.083. 요청 기록에는 AG2 만 태그가 있고 CrewAI 와 Pydantic AI 는 `EXA-PY-SDK` 로 보입니다. 자세히: [11]({{ '/integrations/crewai/' | relative_url }}), [12]({{ '/integrations/ag2/' | relative_url }}), [13]({{ '/integrations/pydantic-ai/' | relative_url }}) |
| 14 검색·페치 도구 | 2026-12-20 실행. 가이드의 도구 두 개를 Claude 용으로 직접 작성. `maxAgeHours: 0` 으로 가져온 제품 페이지는 새로 크롤링됐지만 가격이 없어, Claude 가 검색해 2026년 4월 브리프의 $175 를 단서와 함께 답했고, 없는 URL 은 `CRAWL_NOT_FOUND`, $0 으로 돌아와 추측 없이 그렇다고 답했습니다. Exa $0.015, Claude $0.096. [자세히]({{ '/integrations/assistant-tools/' | relative_url }}) |
| 15 n8n | 2026-12-20 실행, Docker 의 n8n 3.6.8, `n8n-nodes-exa-official` 0.5.2, CLI 만. *Results Only* 는 결과마다 아이템 하나, `costDollars` 없음. *Text* 는 grounding 이 붙은 답. 자격 증명 가져오기는 서버를 한 번 띄운 뒤에야 되고, 서버가 떠 있으면 `n8n execute` 가 안 됩니다. 요청 기록 태그 `N8N`. $0.014. [자세히]({{ '/integrations/n8n/' | relative_url }}) |
| 16 요청마다 결제 | 2026-12-20 실행, $0. 키 없는 `/search` 와 `/contents` 는 402 `X402_PAYMENT_REQUIRED` 와 함께 x402 v2 `payment-required` 헤더(Base, Solana, World Chain, Arc 의 USDC 제안 7개, 키 가격과 같은 $0.007, $0.001)와 Tempo 의 MPP `WWW-Authenticate: Payment` 요구를 돌려줍니다. 결제는 하지 않았습니다. [자세히]({{ '/integrations/payments-402/' | relative_url }}) |
| 21 Vercel AI Gateway | 2026-12-20 실행([#88](https://github.com/litkhai/notes-on-exa/issues/88)), `ai` 7.1.15, litkhai 팀의 무료 게이트웨이 크레딧. 무료 등급에 Claude 가 없어(403) `mistral/mistral-5-nano` 를 썼습니다. 게이트웨이가 생성 안에서 검색을 돌리고 Exa 의 `requestId` 와 `costDollars` 를 돌려주며, `exaSearch()` 에 정한 옵션이 모델의 요청을 이깁니다. 검색마다 게이트웨이 크레딧에서 정확히 $0.007, 두 실행에 $0.016 이 나갔고, 우리 Exa 요청 기록에는 하나도 없습니다. [자세히]({{ '/integrations/ai-gateway/' | relative_url }}) |

<figure class="shot"><img src="{{ '/assets/shots/detail-exa-js.png' | relative_url }}" alt="exa-js 실습 표: 다섯 경우마다 SDK 가 보낸 본문, 받은 글자 수, 비용, 일반 fetch 와 URL·비용이 같은지"><figcaption>Integrations 06: 경우마다 exa-js 가 보낸 본문. 매번 일반 <code>fetch</code> 와 URL, 비용이 같았습니다.</figcaption></figure>

<figure class="shot"><img src="{{ '/assets/shots/langfuse-lab03-fee.png' | relative_url }}" alt="실습 03 의 로컬 Langfuse trace: exa-lab03 아래 search tool 과 그 아래 모델 exa-search-auto, usage requests 1, $0.007 로 계산된 search-fee generation, 비용이 없는 tool-cost-control observation. 조직 이름은 가렸다"><figcaption>로컬 Langfuse 의 실습 03: generation 에 실은 요금은 계산되고, <code>tool-cost-control</code> 에 보낸 비용은 계산되지 않습니다. 조직 이름은 가렸습니다.</figcaption></figure>

### 대시보드에서

실습을 실행한 계정으로 2026-12-15 에 찍은 [dashboard.exa.ai](https://dashboard.exa.ai) 화면입니다.

- **요청 기록에 클라이언트가 나옵니다.** 요청마다 출처가 붙습니다. 일반 HTTP 는 `API`, exa-js 는 `EXA-JS-SDK`(실습 06: 같은 질의와 비용의 SDK 행과 일반 행이 번갈아 있음), `@exalabs/ai-sdk` 는 `VERCEL-AI-SDK`(실습 04: 최저임금, Redis 질문)입니다. 실습 06 의 일반 `fetch` 호출은 같은 본문을 보냈는데도 `API` 만 붙어 있어, 이 표시는 요청 본문이 아니라 클라이언트를 따라갑니다.

<figure class="shot"><img src="{{ '/assets/shots/dashboard-requests.png' | relative_url }}" alt="요청 기록: 같은 질의가 출처 API 와 API·EXA-JS-SDK 로 번갈아 있는 행, 실습 04 질문의 VERCEL-AI-SDK 행, 모두 $0.0070"><figcaption>요청 기록: 나란히 있는 실습 06 의 SDK 호출과 일반 호출, AI SDK 를 거친 실습 04 의 호출. 이름, 이메일, 팀 ID, 키, 잔액은 가렸습니다.</figcaption></figure>

- **exa-py 에도 태그가 있습니다.** 실습 07 의 SDK 호출은 `API` 와 `EXA-PY-SDK` 가, `urllib` 로 다시 보낸 호출은 `API` 만 붙습니다. Answer 탭에서는 모든 클라이언트가 나란히 보입니다: `EXA-PY-SDK`(실습 07), `EXA-JS-SDK`(실습 06), 일반 `API`, `PLAYGROUND`.

<figure class="shot"><img src="{{ '/assets/shots/dashboard-requests-answer-sources.png' | relative_url }}" alt="요청 기록 Answer 탭: 출처가 API·EXA-PY-SDK 인 행과 API 만인 행의 Redis vector sets 질문, 출처 PLAYGROUND 인 놀이터 질문, API·EXA-JS-SDK 인 같은 Redis 질문, 모두 $0.0050, 결과 8"><figcaption>Answer 탭: 클라이언트마다 출처 하나, 놀이터도 포함.</figcaption></figure>

- **LlamaIndex 는 태그가 있고 LangChain 은 없습니다.** 실습 08 의 LlamaIndex 호출에는 `LLAMAINDEX-INTEGRATION` 이 붙고, LangChain 호출에는 직접 exa-py 를 쓸 때와 같은 `EXA-PY-SDK` 만 붙습니다. 요청 기록으로는 LangChain 트래픽을 구분할 수 없습니다.

<figure class="shot"><img src="{{ '/assets/shots/dashboard-requests-frameworks.png' | relative_url }}" alt="요청 기록 Search 탭: ClickHouse lightweight deletes 질의 4행, 모두 $0.0070, 결과 3, 출처는 API, API·LLAMAINDEX-INTEGRATION, API, API·EXA-PY-SDK, 그 아래 fast 검색으로 기록된 실습 08 모니터 실행"><figcaption>실습 08: LlamaIndex 는 자기 태그가 있고, LangChain 은 exa-py 로 보입니다.</figcaption></figure>

- **Exa in Slack.** 대시보드 페이지에 설치(워크스페이스, 날짜, 설치한 사람)와 앱이 하는 일이 나옵니다. Slack 실행은 요청 기록의 Agent 탭에 다시 쓴 질의, 상태, 시간과 함께 나오지만 비용은 없습니다(2026-12-19 에 찍은 화면).

<figure class="shot"><img src="{{ '/assets/shots/dashboard-exa-in-slack.png' | relative_url }}" alt="대시보드 Exa in Slack: Install 버튼이 있는 Add Exa Agent to Slack 카드, 2026년 12월 19일 22:07 에 설치된 한 행이 있는 Installations 표, 그리고 Ask Exa anywhere, Exa Connect providers, Structured lists and tables 카드"><figcaption>설치 뒤의 대시보드 → Exa in Slack. 워크스페이스, 이름, 이메일, 잔액은 가렸습니다.</figcaption></figure>

<figure class="shot"><img src="{{ '/assets/shots/slack-dm-thread.png' | relative_url }}" alt="Exa 와의 Slack DM: 질문 두 개와 오른쪽의 Q1 스레드, 12월 변경 기록에 대한 Exa 의 한 줄 답과 문서 변경 표의 시작"><figcaption>실습 09, Exa 와의 DM 에서 Q1: 한 줄 답 뒤에 링크가 달린 표. 워크스페이스, 이름, 아바타는 가렸습니다.</figcaption></figure>

<figure class="shot"><img src="{{ '/assets/shots/slack-dm-fiber.png' | relative_url }}" alt="Exa 와의 Slack DM: Fiber.ai 를 지정한 Q3 과 오른쪽 스레드의 Companies and headquarters 표, Oracle 은 Austin, Texas, NVIDIA, Intel, AMD 는 Santa Clara, California"><figcaption>실습 09, Q3: Fiber.ai 질문. $0.645 중 $0.62 가 Fiber 호출 7회였습니다.</figcaption></figure>

### 관측

[Agent runs in Langfuse and ClickStack]({{ '/integrations/langfuse-clickstack/' | relative_url }}): Exa Agent 결과를 ClickHouse 하나를 쓰는 셀프호스팅 Langfuse 와 ClickStack 에 넣고, Exa grounding 으로 점수 네 개를 계산하고, 새 실행 4개를 끝까지 추적했습니다($0.074, 2026-12-20).

### 비용

키 없는 MCP 호출은 무료였고, `/chat/completions` 1회는 Answer 로 $0.005, 실습 02 의 검색 3회는 $0.021, 실습 03 의 검색은 $0.070(첫 실행이 다시 읽기 단계에서 멈춰 한 번 더 돌림), 실습 04 는 배포 전 로컬 확인 1회를 포함해 $0.028, 실습 06 과 07 은 실행마다 요청 다섯 가지를 두 번씩(SDK, 일반) 보내 $0.112(두 번 실행)와 $0.056, 실습 08 은 검색 2회를 한 번씩 다시 보내 $0.028 이었습니다. 이 실습 10 은 $0.05 였습니다. 같은 컬렉션을 클라이언트마다 한 번씩 돌려 각 $0.025(Search $0.007, Contents $0.001, Answer $0.005, Agent `minimal` $0.012). 실습 09 의 Slack 실행 여섯 번은 $1.178 이었습니다: DM 에서 손으로 보낸 질문 $0.291, Q1 $0.167, Q3 $0.645, Q2 는 무료, 채널에서 세 번 각 $0.025. 실습 11 ~ 14 의 Exa 검색은 $0.050($0.007, $0.007, 두 번 돌린 $0.021, $0.015), 실습 15 는 $0.014, 실습 16 은 무료, 실습 21 은 우리 계정에서 무료였습니다. 그 검색 두 번은 Vercel 이 청구해 팀의 무료 게이트웨이 크레딧에서 모델 토큰 포함 $0.016 이 나갔습니다. 트랙은 Exa 크레딧을 $1.612 썼고, 실습 09 전에는 $0.264 였습니다. Claude 토큰 비용은 정가 기준 실습 02 가 $0.068, 실습 04 가 $0.091, 실습 11 ~ 14 가 $0.390($0.033, $0.178, $0.083, $0.096, 실습 13 첫 실행은 측정 못 함)이며, Anthropic 이 청구하므로 Exa 장부가 아니라 결과 파일에 남깁니다. 실습 04 의 Vercel 함수는 litkhai 팀 플랜에서 약 4분 돌았습니다.

### 다루지 않는 것

x402, MPP 로 실제 결제한 요청(자금이 든 지갑이 필요), n8n 편집기 UI(n8n 계정이 필요). Exa 목록의 다른 연동은 [#81](https://github.com/litkhai/notes-on-exa/issues/81) 에. Slack 에서는 `!ultra`(Agent Ultra)와 `!max`, 파일 첨부. 실습 10 에서는 Postman 데스크톱 앱으로 가져오기(로그인하지 않으면 lightweight API Client 로 요청을 하나씩만 보낼 수 있고, 컬렉션과 환경은 로그인한 워크스페이스가 필요함. Postman 문서 2026-12-20 확인), Insomnia, 그리고 Websets, Monitors, Batches 엔드포인트.

</div>

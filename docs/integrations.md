---
layout: default
title: Integrations
permalink: /integrations/
---

# Integrations

<div class="lang" data-lang="en" markdown="1">

## English

<div class="warn" markdown="1">
**Status: run 2026-12-14.** Labs 01, 02 and 05 ran; 03 and 04 need a Langfuse project or a key on Vercel. API facts are from the Exa docs, read 2026-12-14. Design notes draw on the [Langfuse search benchmark](https://clickhouse.litkhai.dev/en/articles/langfuse/langfuse-search-engine-bench/) of 2026-12-13 and its [lab code](https://github.com/litkhai/langfuse-hols/tree/main/labs/v4/search-bench).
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

Sources: [Exa MCP](https://exa.ai/docs/get-started/exa-mcp.md), [Anthropic tool calling](https://exa.ai/docs/integrations/tool-calling/anthropic.md), [OpenAI SDK compatibility](https://exa.ai/docs/integrations/openai-sdk.md), [AI SDK by Vercel](https://exa.ai/docs/integrations/vercel/ai-sdk.md).

### Design notes

- **Client tool or server tool.** A model provider's built-in web search runs inside one model call, picks its own engine and puts result pages into the input. A client tool adds a second model call but lets you pick the engine and the result format. In the benchmark, Exa as a client tool with highlights cost 0.64× the provider's server tool per correct answer, with no accuracy difference detected, and was 0.16 s faster per question on `claude-haiku-5-5`.
- **The tool definition can stay tiny.** The benchmark's whole tool was a name, one sentence and a single `query` string; the loop allowed at most 3 searches of 5 results each. Lab 02 starts from that definition.
- **Model price decides what to optimise.** On a $1-per-million-token model, search fees were 44–60% of cost and result size mattered most; at $0.10 they were 81–93%, and the fee per search and searches per question mattered most.
- **Tracing search fees in Langfuse.** In Langfuse 4.56.0, usage and cost on a `tool` observation were dropped. Carrying each search's fee on a small `generation` with a custom model priced per `requests` made Langfuse compute it, and the result matched Exa's own `costDollars` to the cent. Lab 03 reuses that pattern.

### Labs

| Lab | Covers | Source page |
|---|---|---|
| 01 Exa MCP in Claude Code | The plugin, then the hosted server without a key; which tools appear | [Exa in Claude Code](https://exa.ai/docs/integrations/claude-web-desktop.md) |
| 02 Claude tool use with Exa | A client-tool loop: tool definition, search, second turn, citations | [Anthropic tool calling](https://exa.ai/docs/integrations/tool-calling/anthropic.md) |
| 03 Tracing with Langfuse | Search fees as generations, reconciled with `costDollars` | [Search reference](https://exa.ai/docs/reference/search.md) |
| 04 AI SDK on Vercel | `@exalabs/ai-sdk` in a route on this site's own Vercel project | [AI SDK by Vercel](https://exa.ai/docs/integrations/vercel/ai-sdk.md) |
| 05 OpenAI SDK compatibility | The OpenAI client pointed at Exa; what maps and what does not | [OpenAI SDK compatibility](https://exa.ai/docs/integrations/openai-sdk.md) |

### Results

Run 2026-12-14 from Seoul on the Starter plan, Python standard library over HTTPS (no SDK); lab 02's Claude calls use the Anthropic Python SDK 2.20.0. Records: [`integrations/results/`](https://github.com/litkhai/notes-on-exa/tree/main/integrations/results), script [`integrations/labs.py`](https://github.com/litkhai/notes-on-exa/tree/main/integrations/labs.py).

<figure class="shot"><img src="{{ '/assets/shots/run-integrations.png' | relative_url }}" alt="Terminal capture of the Integrations lab runs"><figcaption>Billed calls of the track as recorded in <code>results/ledger.csv</code>, drawn by <code>scripts/render-shots.py</code>. Polling calls are left out.</figcaption></figure>

| Lab | What came back |
|---|---|
| 01 Exa MCP, no key | JSON-RPC over streamable HTTP to `https://mcp.exa.ai/mcp`. Server `exa-search-server` 3.7.0, protocol `2025-06-18`, a session header on `initialize`. Two tools: `web_search_exa` (`query`, `numResults`, `objective`) and `web_fetch_exa` (`urls`, `maxCharacters`, `offset`). A Korean query returned ClickHouse's Korean docs in 550 ms, 8,008 characters of text. Another call hit the free rate limit: the answer was a tool result with `isError: true` and a message to create a key, not a JSON-RPC or HTTP error |
| 05 OpenAI SDK compatibility | `POST /chat/completions` with `model: exa`: 200 in 1.5 s, OpenAI-shaped (`choices`, `usage` with zero tokens), 8 citations, no `costDollars`. The dashboard counted it as one Answer ($0.005). `model: exa-research` returned `410 RESEARCH_RETIRED` |
| 02 Claude tool use with Exa | `claude-opus-5-5` at effort `medium` through the Anthropic Python SDK's tool runner ([`scripts/claude_exa.py`](https://github.com/litkhai/notes-on-exa/blob/main/scripts/claude_exa.py)), one `web_search` tool that calls Exa `/search` (`auto`, 5 results, highlights). Three questions (ClickHouse `index_granularity`, Redis vector sets, Korea's 2026 minimum wage in Korean): each took one search and two model turns, 4.1–6.2 s end to end, and cited the URLs it used. Answers: 8192 rows; Redis 8.0; 10,320 won an hour, citing the labour ministry. Per question: $0.007 of Exa search and $0.019–$0.025 of model tokens (3,200–4,600 in, about 300 out) |
| 03, 04 | Not run: 03 needs a Langfuse project, 04 a key on the Vercel project |

### Cost

The keyless MCP calls cost nothing; the one `/chat/completions` call was billed as an Answer, $0.005; lab 02's three searches cost $0.021. The track used $0.026 of Exa credit. Lab 02's Claude tokens, $0.068 at the list price of $4 / $20 per million, are billed by Anthropic and kept in the result file, not in the Exa ledger.

### Not covered

The long tail of framework integrations (LangChain, LlamaIndex, CrewAI and others), and paying per request without a key (x402, MPP).

</div>

<div class="lang" data-lang="ko" markdown="1">

## 한국어

<div class="warn" markdown="1">
**상태: 2026-12-14 실행.** 실습 01, 02, 05 를 실행했습니다. 03 과 04 는 Langfuse 프로젝트나 Vercel 의 키가 필요합니다. API 관련 사실은 2026-12-14 에 읽은 Exa 문서에서 왔습니다. 설계 포인트는 2026-12-13 의 [Langfuse 검색 벤치마크](https://clickhouse.litkhai.dev/articles/langfuse/langfuse-search-engine-bench/)와 그 [실습 코드](https://github.com/litkhai/langfuse-hols/tree/main/labs/v4/search-bench)를 참고했습니다.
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

출처: [Exa MCP](https://exa.ai/docs/get-started/exa-mcp.md), [Anthropic tool calling](https://exa.ai/docs/integrations/tool-calling/anthropic.md), [OpenAI SDK compatibility](https://exa.ai/docs/integrations/openai-sdk.md), [AI SDK by Vercel](https://exa.ai/docs/integrations/vercel/ai-sdk.md).

### 설계 포인트

- **클라이언트 도구냐 서버 도구냐.** 모델 제공자의 내장 웹 검색은 모델 호출 한 번 안에서 돌고, 엔진을 스스로 고르고, 결과 페이지를 입력에 넣습니다. 클라이언트 도구는 모델 호출이 한 번 더 들지만 엔진과 결과 형식을 고를 수 있습니다. 벤치마크에서 highlights 를 쓴 클라이언트 도구 Exa 는 정답당 비용이 제공자 서버 도구의 0.64배였고, 정확도 차이는 검출되지 않았으며, `claude-haiku-5-5` 에서 질문당 0.16초 빨랐습니다.
- **도구 정의는 작아도 됩니다.** 벤치마크의 도구는 이름, 한 문장 설명, `query` 문자열 하나가 전부였고, 루프는 결과 5개짜리 검색을 최대 3번 허용했습니다. 실습 02 는 그 정의에서 시작합니다.
- **모델 가격이 무엇을 최적화할지 정합니다.** 100만 토큰당 $1 모델에서는 검색 요금이 비용의 44–60% 였고 결과 크기가 가장 중요했습니다. $0.10 에서는 81–93% 였고 검색당 요금과 질문당 검색 수가 가장 중요했습니다.
- **Langfuse 에서 검색 요금 추적.** Langfuse 4.56.0 에서 `tool` observation 의 사용량과 비용은 저장되지 않았습니다. 검색마다 요금을 `requests` 단위 커스텀 모델을 쓴 작은 `generation` 에 실으면 Langfuse 가 계산했고, 그 값은 Exa 의 `costDollars` 와 센트 단위까지 같았습니다. 실습 03 은 그 방식을 그대로 씁니다.

### 실습

| 실습 | 다루는 것 | 출처 페이지 |
|---|---|---|
| 01 Claude Code 의 Exa MCP | 플러그인, 그다음 키 없는 호스팅 서버. 어떤 도구가 보이는지 | [Exa in Claude Code](https://exa.ai/docs/integrations/claude-web-desktop.md) |
| 02 Exa 를 쓰는 Claude tool use | 클라이언트 도구 루프: 도구 정의, 검색, 두 번째 턴, 인용 | [Anthropic tool calling](https://exa.ai/docs/integrations/tool-calling/anthropic.md) |
| 03 Langfuse 트레이싱 | generation 으로 실은 검색 요금, `costDollars` 와 대조 | [Search reference](https://exa.ai/docs/reference/search.md) |
| 04 Vercel 의 AI SDK | 이 사이트 Vercel 프로젝트의 라우트에서 `@exalabs/ai-sdk` | [AI SDK by Vercel](https://exa.ai/docs/integrations/vercel/ai-sdk.md) |
| 05 OpenAI SDK 호환 | Exa 를 가리키는 OpenAI 클라이언트, 무엇이 맞고 무엇이 안 맞는지 | [OpenAI SDK compatibility](https://exa.ai/docs/integrations/openai-sdk.md) |

### 결과

2026-12-14 서울에서 Starter 플랜으로 실행, Python 표준 라이브러리로 HTTPS 호출(SDK 미사용). 실습 02 의 Claude 호출만 Anthropic Python SDK 2.20.0 을 씁니다. 기록: [`integrations/results/`](https://github.com/litkhai/notes-on-exa/tree/main/integrations/results), 스크립트 [`integrations/labs.py`](https://github.com/litkhai/notes-on-exa/tree/main/integrations/labs.py).

<figure class="shot"><img src="{{ '/assets/shots/run-integrations.png' | relative_url }}" alt="Integrations 실습 실행 화면"><figcaption><code>results/ledger.csv</code> 에 기록된 이 트랙의 과금 호출을 <code>scripts/render-shots.py</code> 로 그린 것. 폴링 호출은 뺐습니다.</figcaption></figure>

| 실습 | 결과 |
|---|---|
| 01 키 없는 Exa MCP | `https://mcp.exa.ai/mcp` 에 streamable HTTP 로 JSON-RPC. 서버 `exa-search-server` 3.7.0, 프로토콜 `2025-06-18`, `initialize` 응답에 세션 헤더. 도구 두 개: `web_search_exa`(`query`, `numResults`, `objective`)와 `web_fetch_exa`(`urls`, `maxCharacters`, `offset`). 한국어 질의는 550 ms 에 ClickHouse 한국어 문서를 8,008자로 돌려줬습니다. 다른 호출 하나는 무료 한도에 걸렸는데, JSON-RPC 나 HTTP 에러가 아니라 `isError: true` 인 도구 결과로 키를 만들라는 안내가 왔습니다 |
| 05 OpenAI SDK 호환 | `model: exa` 로 `POST /chat/completions`: 1.5초에 200, OpenAI 모양(`choices`, 토큰이 0 인 `usage`), 인용 8개, `costDollars` 없음. 대시보드는 Answer 1회($0.005)로 집계했습니다. `model: exa-research` 는 `410 RESEARCH_RETIRED` |
| 02 Exa 를 쓰는 Claude tool use | Anthropic Python SDK 의 tool runner 로 `claude-opus-5-5`, effort `medium`([`scripts/claude_exa.py`](https://github.com/litkhai/notes-on-exa/blob/main/scripts/claude_exa.py)). Exa `/search`(`auto`, 결과 5개, highlights)를 부르는 `web_search` 도구 하나. 질문 세 개(ClickHouse `index_granularity`, Redis vector sets, 한국어로 2026년 최저임금): 모두 검색 1회, 모델 턴 2회, 전체 4.1–6.2초였고 쓴 URL 을 인용했습니다. 답: 8192행, Redis 8.0, 시간당 10,320원(고용노동부 인용). 질문당 Exa 검색 $0.007, 모델 토큰 $0.019–$0.025(입력 3,200–4,600, 출력 약 300) |
| 03, 04 | 실행하지 않음: 03 은 Langfuse 프로젝트, 04 는 Vercel 프로젝트에 키가 필요합니다 |

### 비용

키 없는 MCP 호출은 무료였고, `/chat/completions` 1회는 Answer 로 $0.005, 실습 02 의 검색 3회는 $0.021 이었습니다. 이 트랙은 Exa 크레딧을 $0.026 썼습니다. 실습 02 의 Claude 토큰 비용은 정가(100만 토큰당 $4 / $20) 기준 $0.068 이며, Anthropic 이 청구하므로 Exa 장부가 아니라 결과 파일에 남깁니다.

### 다루지 않는 것

프레임워크 연동의 긴 꼬리(LangChain, LlamaIndex, CrewAI 등)와 키 없이 요청마다 결제하는 방식(x402, MPP).

</div>

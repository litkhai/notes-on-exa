---
layout: default
title: Integrations
permalink: /integrations/
---

# Integrations

<div class="lang" data-lang="en" markdown="1">

## English

<div class="warn" markdown="1">
**Status: planned, not run.** API facts are from the Exa docs, read 2026-12-14. Design notes draw on the [Langfuse search benchmark](https://clickhouse.litkhai.dev/en/articles/langfuse/langfuse-search-engine-bench/) of 2026-12-13 and its [lab code](https://github.com/litkhai/langfuse-hols/tree/main/labs/v4/search-bench).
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

### Cost

Exa's side is a handful of searches per lab, under $1 for the track. Model calls are billed by the model provider and recorded separately.

### Not covered

The long tail of framework integrations (LangChain, LlamaIndex, CrewAI and others), and paying per request without a key (x402, MPP).

</div>

<div class="lang" data-lang="ko" markdown="1">

## 한국어

<div class="warn" markdown="1">
**상태: 계획, 미실행.** API 관련 사실은 2026-12-14 에 읽은 Exa 문서에서 왔습니다. 설계 포인트는 2026-12-13 의 [Langfuse 검색 벤치마크](https://clickhouse.litkhai.dev/articles/langfuse/langfuse-search-engine-bench/)와 그 [실습 코드](https://github.com/litkhai/langfuse-hols/tree/main/labs/v4/search-bench)를 참고했습니다.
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

### 비용

Exa 쪽은 실습마다 검색 몇 번, 트랙 전체 $1 미만입니다. 모델 호출은 모델 제공자가 과금하며 따로 기록합니다.

### 다루지 않는 것

프레임워크 연동의 긴 꼬리(LangChain, LlamaIndex, CrewAI 등)와 키 없이 요청마다 결제하는 방식(x402, MPP).

</div>

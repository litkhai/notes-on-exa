---
layout: default
title: Overview
permalink: /
---

<div class="hero" markdown="0">
  <h1>Notes on Exa</h1>
  <p>Practical labs for Exa, the web search API built for AI agents. One track per API surface — Search, Contents, Agent, Websets — and one for wiring Exa into the tools you already use.</p>
  <p class="hero-meta">UNOFFICIAL · EN / 한국어 · DOCS-SOURCED, RUN-VERIFIED</p>
</div>

<div class="lang" data-lang="en" markdown="1">

## English

<div class="warn" markdown="1">
**Status: planned.** No lab has been run yet. Each track below lists what it will cover; a lab moves to *run* only after it has been executed end to end against the live API, with the date and SDK version recorded on its page.
</div>

### What Exa is

A search engine whose users are programs rather than people. An agent sends a query and gets back ranked web results, page contents or a researched answer, in a form meant to go straight into a model's context.

The Exa docs (read 2026-12-14) group the API into Search, Agent, and a set of other APIs — Contents, Monitors, Batch — with Websets as a separate product and SDKs and integrations around them. The tracks here follow that grouping. Start with the [Exa docs](https://exa.ai/docs).

<div class="cards" markdown="0">
  <div class="card">
    <h3><a href="{{ '/setup/' | relative_url }}">Setup</a></h3>
    <p>API key, SDK check, MCP connection.</p>
    <span class="badge planned">Start here</span>
  </div>
  <div class="card">
    <h3><a href="{{ '/search/' | relative_url }}">Search</a></h3>
    <p>Queries, filters, highlights, Deep Search.</p>
    <span class="badge planned">Planned</span>
  </div>
  <div class="card">
    <h3><a href="{{ '/contents/' | relative_url }}">Contents</a></h3>
    <p>Page text for known URLs, Monitors, Batch.</p>
    <span class="badge planned">Planned</span>
  </div>
  <div class="card">
    <h3><a href="{{ '/agent/' | relative_url }}">Agent</a></h3>
    <p>Multi-step research handed to Exa.</p>
    <span class="badge planned">Planned</span>
  </div>
  <div class="card">
    <h3><a href="{{ '/websets/' | relative_url }}">Websets</a></h3>
    <p>Lists of entities built and enriched from the web.</p>
    <span class="badge planned">Planned</span>
  </div>
  <div class="card">
    <h3><a href="{{ '/integrations/' | relative_url }}">Integrations</a></h3>
    <p>MCP, Claude Code, tool calling, SDKs.</p>
    <span class="badge planned">Planned</span>
  </div>
</div>

### Reference material

| Source | What the labs take from it |
|---|---|
| [Exa docs](https://exa.ai/docs) and [llms.txt](https://exa.ai/docs/llms.txt) | Every API fact, with the date read. The [OpenAPI spec](https://exa.ai/docs/exa-spec.yaml) is the authority on request and response shapes |
| [Choosing search for an agent, measured in Langfuse](https://clickhouse.litkhai.dev/en/articles/langfuse/langfuse-search-engine-bench/) ([lab](https://github.com/litkhai/langfuse-hols/tree/main/labs/v4/search-bench)) | Highlights against text, where Exa's accuracy comes from, how cost splits on cheap and expensive models, client tool against server tool, tracing search fees in Langfuse |
| [Pricing](https://exa.ai/docs/admin/pricing.md) | The cost line on every lab page |

### Free credit budget

The Starter plan's $10 a month covers every track; the split below is a plan at list prices, replaced by `costDollars` totals as labs run.

| Track | Planned |
|---|---|
| Setup | < $0.01 |
| Search | < $2 |
| Contents | < $1 |
| Agent | < $3 |
| Websets | < $2 |
| Integrations | < $1 |

### How the labs are written

| | |
|---|---|
| Evidence | Request and response excerpts come from a real run; the page names the date and SDK version |
| Languages | Python first; TypeScript where the SDK differs |
| Cost | Each lab states what it spends before you run it |
| Keys | `EXA_API_KEY` in a gitignored `.env`, never in a file that is committed |

</div>

<div class="lang" data-lang="ko" markdown="1">

## 한국어

<div class="warn" markdown="1">
**상태: 계획.** 아직 실행한 실습은 없습니다. 아래 각 트랙은 다룰 내용을 적어 두었고, 실제 API 에 처음부터 끝까지 실행해 날짜와 SDK 버전을 페이지에 기록한 뒤에야 *실행됨* 으로 바뀝니다.
</div>

### Exa 란

사람이 아니라 프로그램이 쓰는 검색 엔진입니다. 에이전트가 쿼리를 보내면 순위가 매겨진 웹 결과, 페이지 본문, 또는 조사된 답을 모델 컨텍스트에 바로 넣을 수 있는 형태로 돌려받습니다.

Exa 문서(2026-12-14 확인)는 API 를 Search, Agent, 그리고 기타 API(Contents, Monitors, Batch)로 묶고, Websets 를 별도 제품으로, 그 주변에 SDK 와 통합을 둡니다. 이 랩의 트랙도 그 구분을 따릅니다. 시작은 [Exa 문서](https://exa.ai/docs)에서.

<div class="cards" markdown="0">
  <div class="card">
    <h3><a href="{{ '/setup/' | relative_url }}">Setup</a></h3>
    <p>API 키, SDK 확인, MCP 연결.</p>
    <span class="badge planned">여기서 시작</span>
  </div>
  <div class="card">
    <h3><a href="{{ '/search/' | relative_url }}">Search</a></h3>
    <p>쿼리, 필터, 하이라이트, Deep Search.</p>
    <span class="badge planned">계획</span>
  </div>
  <div class="card">
    <h3><a href="{{ '/contents/' | relative_url }}">Contents</a></h3>
    <p>알려진 URL 의 본문, Monitors, Batch.</p>
    <span class="badge planned">계획</span>
  </div>
  <div class="card">
    <h3><a href="{{ '/agent/' | relative_url }}">Agent</a></h3>
    <p>여러 단계의 조사를 Exa 에 맡기기.</p>
    <span class="badge planned">계획</span>
  </div>
  <div class="card">
    <h3><a href="{{ '/websets/' | relative_url }}">Websets</a></h3>
    <p>웹에서 만들고 보강하는 엔티티 목록.</p>
    <span class="badge planned">계획</span>
  </div>
  <div class="card">
    <h3><a href="{{ '/integrations/' | relative_url }}">Integrations</a></h3>
    <p>MCP, Claude Code, 툴 콜링, SDK.</p>
    <span class="badge planned">계획</span>
  </div>
</div>

### 참고 자료

| 자료 | 실습이 가져오는 것 |
|---|---|
| [Exa 문서](https://exa.ai/docs)와 [llms.txt](https://exa.ai/docs/llms.txt) | 모든 API 사실과 읽은 날짜. 요청·응답 모양은 [OpenAPI 스펙](https://exa.ai/docs/exa-spec.yaml)을 기준으로 삼는다 |
| [에이전트에 붙일 검색, Langfuse로 재고 고르기](https://clickhouse.litkhai.dev/articles/langfuse/langfuse-search-engine-bench/) ([실습](https://github.com/litkhai/langfuse-hols/tree/main/labs/v4/search-bench)) | highlights 대 text, Exa 정확도가 어디서 나오는지, 싼 모델과 비싼 모델에서 비용이 갈리는 방식, 클라이언트 도구 대 서버 도구, Langfuse 에서 검색 요금 추적 |
| [Pricing](https://exa.ai/docs/admin/pricing.md) | 실습 페이지마다 있는 비용 항목 |

### 무료 크레딧 예산

Starter 플랜의 월 $10 으로 모든 트랙을 덮습니다. 아래 배분은 정가 기준 계획이며, 실습을 돌리면서 `costDollars` 합계로 바꿉니다.

| 트랙 | 계획 |
|---|---|
| Setup | < $0.01 |
| Search | < $2 |
| Contents | < $1 |
| Agent | < $3 |
| Websets | < $2 |
| Integrations | < $1 |

### 실습 작성 원칙

| | |
|---|---|
| 근거 | 요청·응답 발췌는 실제 실행에서 나오며, 날짜와 SDK 버전을 페이지에 적는다 |
| 언어 | Python 우선, SDK 가 다른 곳은 TypeScript 도 |
| 비용 | 실행 전에 각 실습이 쓰는 비용을 밝힌다 |
| 키 | `EXA_API_KEY` 는 gitignore 된 `.env` 에만, 커밋되는 파일에는 절대 넣지 않는다 |

</div>

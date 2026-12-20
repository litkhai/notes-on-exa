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
**Status: run 2026-12-14 to 18**

- 50 of 53 labs ran against the live API; one monitor is running: Contents 08 until 2026-12-22
- The other two wait on the plan for Snapshot ([#7](https://github.com/litkhai/notes-on-exa/issues/7)) and on Exa enabling Batch ([#8](https://github.com/litkhai/notes-on-exa/issues/8))
- All within the free $10 a month except the last $0.908, approved for the account enrichment demo, Integrations 10, the Langfuse and ClickStack runs, the Slack channel test and Integrations 11–16
- Prices, docs and SDKs checked weekly; every lab re-run each quarter ([#10](https://github.com/litkhai/notes-on-exa/issues/10))
</div>

### What Exa is

A search engine whose users are programs rather than people. An agent sends a query and gets back ranked web results, page contents or a researched answer, in a form meant to go straight into a model's context.

The Exa docs (read 2026-12-14) group the API into Search, Agent, and a set of other APIs — Contents, Monitors, Batch — with Websets as a separate product and SDKs and integrations around them. The tracks here follow that grouping. Start with the [Exa docs](https://exa.ai/docs).

<div class="cards" markdown="0">
  <div class="card">
    <h3><a href="{{ '/setup/' | relative_url }}">Setup</a></h3>
    <p>API key check and the first call.</p>
    <span class="badge ready">Run · 1/1</span>
  </div>
  <div class="card">
    <h3><a href="{{ '/search/' | relative_url }}">Search</a></h3>
    <p>Queries, filters, highlights, Deep Search, Decisions, Answer.</p>
    <span class="badge ready">Run · 9/10</span>
  </div>
  <div class="card">
    <h3><a href="{{ '/contents/' | relative_url }}">Contents</a></h3>
    <p>Page text for known URLs, subpages, Monitors with webhooks, Batch.</p>
    <span class="badge ready">Run · 7/9</span>
  </div>
  <div class="card">
    <h3><a href="{{ '/agent/' | relative_url }}">Agent</a></h3>
    <p>Multi-step research handed to Exa, at fixed effort, with two Exa Connect partners.</p>
    <span class="badge ready">Run · 9/9</span>
  </div>
  <div class="card">
    <h3><a href="{{ '/websets/' | relative_url }}">Websets</a></h3>
    <p>Entity lists built and enriched from the web; webhook signatures, monitors.</p>
    <span class="badge ready">Run · 7/7</span>
  </div>
  <div class="card">
    <h3><a href="{{ '/integrations/' | relative_url }}">Integrations</a></h3>
    <p>MCP, Claude tool use, Langfuse, AI SDK, OpenAI SDK, exa-js, exa-py, LangChain, LlamaIndex, Exa in Slack, Postman and Bruno.</p>
    <span class="badge ready">Run · 10/10</span>
  </div>
  <div class="card">
    <h3><a href="{{ '/options/' | relative_url }}">Options</a></h3>
    <p>Every request option in the spec, one page per product, measured one at a time.</p>
    <span class="badge ready">Measured · 6/6</span>
  </div>
  <div class="card">
    <h3><a href="{{ '/demos/' | relative_url }}">Demos</a></h3>
    <p>Industry tasks built with Exa, run end to end and costed: research agent, deal sourcing, advisory triage, rule tracker, exec-change leads and account enrichment.</p>
    <span class="badge ready">Run · 6/6</span>
  </div>
</div>

### Reference material

| Source | What the labs take from it |
|---|---|
| [Exa docs](https://exa.ai/docs) and [llms.txt](https://exa.ai/docs/llms.txt) | Every API fact, with the date read. The [OpenAPI spec](https://exa.ai/docs/exa-spec.yaml) is the authority on request and response shapes |
| [Choosing search for an agent, measured in Langfuse]({{ '/benchmark/' | relative_url }}) ([lab](https://github.com/litkhai/langfuse-hols/tree/main/labs/v4/search-bench)) | Highlights against text, where Exa's accuracy comes from, how cost splits on cheap and expensive models, client tool against server tool, tracing search fees in Langfuse |
| [Pricing](https://exa.ai/docs/admin/pricing.md) | The cost line on every lab page |

### Free credit budget

The Starter plan's $10 a month covered every track; the sixth demo, Integrations 10 and the Langfuse and ClickStack runs went $0.769 past it, with approval. *Planned* is at list prices; *Spent* is summed `costDollars` from [`results/ledger.csv`](https://github.com/litkhai/notes-on-exa/blob/main/results/ledger.csv), with the calls that return no cost (one OpenAI-compatible chat, four monitor runs) taken from the dashboard.

| Track | Planned | Spent, to 2026-12-19 |
|---|---|---|
| Setup | < $0.01 | $0.004 |
| Search | < $2 | $0.458 |
| Contents | < $1 | $0.252 |
| Agent | < $3 | $0.994 |
| Websets | < $2 | $0.405 |
| Integrations | < $1 | $1.556 |
| Options | < $6 | $3.431 |
| Demos | < $4.40 | $3.781 |
| Dashboard captures | — | $0.027 |
| **Total** | | **$10.908** |

<figure class="shot"><img src="{{ '/assets/shots/dashboard-usage-spend.png' | relative_url }}" alt="Exa dashboard Usage page, Spend view, 2026-11-15 to 2026-12-14 Pacific: $1.54 total, Exa Agent $0.92, Search $0.56, Answer $0.04, Contents $0.03"><figcaption>Exa dashboard, Usage → Spend, read 2026-12-15 after the labs: $1.54, against the ledger's $1.542 for the labs (the dashboard captures had not shown up yet). Exa Agent includes Websets; monitor runs count as Search. Name, email and balance hidden.</figcaption></figure>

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
**상태: 2026-12-14 ~ 18 실행**

- 실습 53개 중 50개를 실제 API 로 실행, 모니터 하나가 실행 중: Contents 08 은 2026-12-22 까지
- 남은 2개: Snapshot 은 플랜([#7](https://github.com/litkhai/notes-on-exa/issues/7)), Batch 는 Exa 의 활성화([#8](https://github.com/litkhai/notes-on-exa/issues/8)) 대기
- 마지막 $0.908 을 빼고 모두 월 무료 $10 안에서 진행. 그 $0.908 은 account enrichment 데모, Integrations 10, Langfuse 와 ClickStack 실행, Slack 채널 시험, Integrations 11–16 에 대해 승인
- 매주 가격·문서·SDK 변화 확인, 분기마다 전체 재실행([#10](https://github.com/litkhai/notes-on-exa/issues/10))
</div>

### Exa 란

사람이 아니라 프로그램이 쓰는 검색 엔진입니다. 에이전트가 쿼리를 보내면 순위가 매겨진 웹 결과, 페이지 본문, 또는 조사된 답을 모델 컨텍스트에 바로 넣을 수 있는 형태로 돌려받습니다.

Exa 문서(2026-12-14 확인)는 API 를 Search, Agent, 그리고 기타 API(Contents, Monitors, Batch)로 묶고, Websets 를 별도 제품으로, 그 주변에 SDK 와 통합을 둡니다. 이 랩의 트랙도 그 구분을 따릅니다. 시작은 [Exa 문서](https://exa.ai/docs)에서.

<div class="cards" markdown="0">
  <div class="card">
    <h3><a href="{{ '/setup/' | relative_url }}">Setup</a></h3>
    <p>API 키 확인과 첫 호출.</p>
    <span class="badge ready">실행 · 1/1</span>
  </div>
  <div class="card">
    <h3><a href="{{ '/search/' | relative_url }}">Search</a></h3>
    <p>쿼리, 필터, 하이라이트, Deep Search, Decisions, Answer.</p>
    <span class="badge ready">실행 · 9/10</span>
  </div>
  <div class="card">
    <h3><a href="{{ '/contents/' | relative_url }}">Contents</a></h3>
    <p>알려진 URL 의 본문, 하위 페이지, 웹훅까지 받는 Monitors, Batch.</p>
    <span class="badge ready">실행 · 7/9</span>
  </div>
  <div class="card">
    <h3><a href="{{ '/agent/' | relative_url }}">Agent</a></h3>
    <p>여러 단계의 조사를 고정 effort 로 Exa 에 맡기기. Exa Connect 파트너 둘 포함.</p>
    <span class="badge ready">실행 · 9/9</span>
  </div>
  <div class="card">
    <h3><a href="{{ '/websets/' | relative_url }}">Websets</a></h3>
    <p>웹에서 만들고 보강하는 엔티티 목록, 웹훅 서명, 모니터.</p>
    <span class="badge ready">실행 · 7/7</span>
  </div>
  <div class="card">
    <h3><a href="{{ '/integrations/' | relative_url }}">Integrations</a></h3>
    <p>MCP, Claude 도구 사용, Langfuse, AI SDK, OpenAI SDK, exa-js, exa-py, LangChain, LlamaIndex, Exa in Slack, Postman, Bruno.</p>
    <span class="badge ready">실행 · 10/10</span>
  </div>
  <div class="card">
    <h3><a href="{{ '/options/' | relative_url }}">Options</a></h3>
    <p>spec 의 요청 옵션 전부, 제품마다 한 페이지, 옵션 하나씩 실측.</p>
    <span class="badge ready">실측 · 6/6</span>
  </div>
  <div class="card">
    <h3><a href="{{ '/demos/' | relative_url }}">Demos</a></h3>
    <p>Exa 로 만든 산업 과제, 처음부터 끝까지 실행하고 비용 계산. research agent, deal sourcing, advisory triage, rule tracker, exec-change leads, account enrichment.</p>
    <span class="badge ready">실행 · 6/6</span>
  </div>
</div>

### 참고 자료

| 자료 | 실습이 가져오는 것 |
|---|---|
| [Exa 문서](https://exa.ai/docs)와 [llms.txt](https://exa.ai/docs/llms.txt) | 모든 API 사실과 읽은 날짜. 요청·응답 모양은 [OpenAPI 스펙](https://exa.ai/docs/exa-spec.yaml)을 기준으로 삼는다 |
| [에이전트에 붙일 검색, Langfuse로 재고 고르기]({{ '/benchmark/' | relative_url }}) ([실습](https://github.com/litkhai/langfuse-hols/tree/main/labs/v4/search-bench)) | highlights 대 text, Exa 정확도가 어디서 나오는지, 싼 모델과 비싼 모델에서 비용이 갈리는 방식, 클라이언트 도구 대 서버 도구, Langfuse 에서 검색 요금 추적 |
| [Pricing](https://exa.ai/docs/admin/pricing.md) | 실습 페이지마다 있는 비용 항목 |

### 무료 크레딧 예산

Starter 플랜의 월 $10 으로 모든 트랙을 덮었고, 여섯 번째 데모, Integrations 10, Langfuse 와 ClickStack 실행이 승인을 받아 $0.769 넘었습니다. *계획* 은 정가 기준이고, *지출* 은 [`results/ledger.csv`](https://github.com/litkhai/notes-on-exa/blob/main/results/ledger.csv) 의 `costDollars` 합계입니다. 비용을 돌려주지 않는 호출(OpenAI 호환 채팅 1회, 모니터 실행 4회)은 대시보드 값을 썼습니다.

| 트랙 | 계획 | 지출, 2026-12-19 까지 |
|---|---|---|
| Setup | < $0.01 | $0.004 |
| Search | < $2 | $0.458 |
| Contents | < $1 | $0.252 |
| Agent | < $3 | $0.994 |
| Websets | < $2 | $0.405 |
| Integrations | < $1 | $1.556 |
| Options | < $6 | $3.431 |
| Demos | < $4.40 | $3.781 |
| 대시보드 캡처 | — | $0.027 |
| **합계** | | **$10.908** |

<figure class="shot"><img src="{{ '/assets/shots/dashboard-usage-spend.png' | relative_url }}" alt="Exa 대시보드 Usage 페이지 Spend 보기, 태평양 시간 2026-11-15 ~ 2026-12-14: 합계 $1.54, Exa Agent $0.92, Search $0.56, Answer $0.04, Contents $0.03"><figcaption>실습을 마친 뒤 2026-12-15 에 읽은 Exa 대시보드 Usage → Spend: $1.54 로, 장부의 실습 합계 $1.542 와 맞습니다(대시보드 캡처 비용은 아직 반영되지 않았습니다). Exa Agent 에 Websets 가, Search 에 모니터 실행이 들어갑니다. 이름, 이메일, 잔액은 가렸습니다.</figcaption></figure>

### 실습 작성 원칙

| | |
|---|---|
| 근거 | 요청·응답 발췌는 실제 실행에서 나오며, 날짜와 SDK 버전을 페이지에 적는다 |
| 언어 | Python 우선, SDK 가 다른 곳은 TypeScript 도 |
| 비용 | 실행 전에 각 실습이 쓰는 비용을 밝힌다 |
| 키 | `EXA_API_KEY` 는 gitignore 된 `.env` 에만, 커밋되는 파일에는 절대 넣지 않는다 |

</div>

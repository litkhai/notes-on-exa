---
layout: default
title: Findings
permalink: /findings/
---

# Where Exa behaved differently from its docs

<div class="lang" data-lang="en" markdown="1">

## English

<div class="note" markdown="1">
**Status: compiled 2026-12-15**

- Collected from the labs run on 2026-12-14 and 2026-12-15; each row names the lab it came from
- Docs read on the same days; a later docs or API change may already have settled a row
- No new API calls were made for this page
</div>

Each lab page says what it observed. This page gathers the cases where what happened was not what the docs, the spec or an example led us to expect, and the ones that cost money or failed quietly. Every row links to the lab with the details.

### The docs and the API disagree

| The docs say | What happened | Lab |
|---|---|---|
| The pricing page lists Monitors at $2 per 1,000 requests | Each monitor run was billed as one `fast` search, $0.007. The run itself reports no cost; the figure is read from the dashboard's request history | [Contents 04, 06, 08]({{ '/contents/' | relative_url }}) |
| A daily monitor's schedule is anchored to its creation time | Created at 13:22 UTC, its `nextRunAt` was 18:11 UTC | [Contents 08]({{ '/contents/' | relative_url }}) |
| `subpageTarget` finds specific subpages | On `postgresql.org` and `exa.ai/docs`, three different targets returned the same pages as no target, in link order | [Contents 07]({{ '/contents/' | relative_url }}) |
| The spec's enum lists five Agent event types | One `medium` run's events came in eleven types | [Agent 03]({{ '/agent/' | relative_url }}) |
| The LangChain guide's retriever is *grabbing 3 results and parsing highlights* | `ExaSearchRetriever(k=3, highlights=True)` also asks for full text with no cap: 6,633 to 29,568 characters per document | [Integrations 08]({{ '/integrations/' | relative_url }}) |
| The AI SDK page gives `maxAgeHours` as the freshness default | The package sends `livecrawl: "fallback"` and 3,000 characters of text unless told otherwise (read from its source) | [Integrations 04]({{ '/integrations/' | relative_url }}) |
| The spec's `category` enum has six values | The playground's *Result category* also offers GitHub; the spec takes other strings as hints | [Search 09]({{ '/search/' | relative_url }}) |
| `lite` answers in about 200 ms | 450 ms at the client from Seoul; the API's own `searchTime` was 145 ms, so most of the gap is the round trip | [Search 02]({{ '/search/' | relative_url }}) |

### Billed when you might not expect it

| Case | What was billed | Lab |
|---|---|---|
| A search whose connection dropped before any response | $0.007, shown as 200 in request history; the client saw only a reset | [Search 09]({{ '/search/' | relative_url }}) |
| `POST /cancel` on a `minimal` Agent run | The cancel returned 200 and the run was still billed $0.012 | [Agent 04]({{ '/agent/' | relative_url }}) |
| A graceful `/stop` on a `high` Agent run at about 20 s | The full $0.50 | [Agent 06]({{ '/agent/' | relative_url }}) |
| `/chat/completions` (OpenAI-compatible) | One Answer, $0.005, though the response carries no `costDollars` | [Integrations 05]({{ '/integrations/' | relative_url }}) |
| An Agent run with a paid Exa Connect partner | $0.022 on the finished run; the create response showed only the $0.012 flat price | [Agent 08]({{ '/agent/' | relative_url }}) |

And one case cheaper than expected: subpages requested as `contents.subpages` inside a search came at no extra charge ($0.007 for the search), while `/contents` bills $0.001 for every page ([Contents 07]({{ '/contents/' | relative_url }})).

### Failures that do not look like failures

| Case | What came back | Lab |
|---|---|---|
| `subpages` at the top level of `/search` | HTTP 200, the field ignored, and only an `IGNORED_FIELD` entry in `warnings` | [Contents 07]({{ '/contents/' | relative_url }}) |
| The keyless MCP server's free rate limit | A tool result with `isError: true` and a message to create a key, not an HTTP or JSON-RPC error | [Integrations 01]({{ '/integrations/' | relative_url }}) |
| A missing or blocked URL in `/contents` | HTTP 200 for the request; the failure only in that URL's entry in `statuses` | [Contents 03]({{ '/contents/' | relative_url }}) |
| Reading a Websets webhook back | No `secret` field: the secret exists only in the creation response | [Websets 05]({{ '/websets/' | relative_url }}) |
| People search by name | A profile of a different person with the same name, among the results | [Search 10]({{ '/search/' | relative_url }}) |

### Clients that change the request

| Client | What it changes | Lab |
|---|---|---|
| exa-js 2.30.0, exa-py 2.30.0 | A search with no content options gets `contents.text.maxCharacters: 10000`: 81,165 characters for ten results through exa-js and 86,731 through exa-py, on the same query | [Integrations 06, 07]({{ '/integrations/' | relative_url }}) |
| exa-py 2.30.0 | `answer` leaves out `"model": "exa"`, which exa-js sends; the answers matched | [Integrations 07]({{ '/integrations/' | relative_url }}) |
| `langchain-exa` 1.2.0 | Uncapped full text on top of highlights, through the deprecated `search_and_contents()`; request history shows it only as `EXA-PY-SDK` | [Integrations 08]({{ '/integrations/' | relative_url }}) |
| `llama-index-tools-exa` 0.7.0 | Pins `exa-py<2` (1.16.2 installed); returns documents with no metadata, not even the URL | [Integrations 08]({{ '/integrations/' | relative_url }}) |
| `@exalabs/ai-sdk` 2.1.0 | `livecrawl: "fallback"` and 3,000 characters of text by default | [Integrations 04]({{ '/integrations/' | relative_url }}) |

</div>

<div class="lang" data-lang="ko" markdown="1">

## 한국어

<div class="note" markdown="1">
**상태: 2026-12-15 정리**

- 2026-12-14, 15 에 실행한 실습에서 모았고, 행마다 출처 실습을 적었습니다
- 문서도 같은 날 읽었으므로, 이후 문서나 API 가 바뀌어 이미 해소된 행이 있을 수 있습니다
- 이 페이지를 위해 새로 호출한 API 는 없습니다
</div>

실습 페이지마다 관찰한 것을 적었습니다. 이 페이지는 그중 문서, spec, 예제가 예상하게 한 것과 실제가 달랐던 경우, 그리고 돈이 들었거나 조용히 실패한 경우를 모았습니다. 행마다 자세한 내용이 있는 실습으로 연결됩니다.

### 문서와 API 가 다른 것

| 문서 | 실제 | 실습 |
|---|---|---|
| 가격표는 Monitors 를 1,000요청당 $2 로 적음 | 모니터 실행마다 `fast` 검색 1회 $0.007 로 과금. 실행 자체는 비용을 돌려주지 않아 대시보드 요청 기록에서 읽음 | [Contents 04, 06, 08]({{ '/contents/' | relative_url }}) |
| 일일 모니터의 일정은 생성 시각에 맞춰짐 | 13:22 UTC 에 만들었는데 `nextRunAt` 은 18:11 UTC | [Contents 08]({{ '/contents/' | relative_url }}) |
| `subpageTarget` 은 특정 하위 페이지를 찾음 | `postgresql.org` 와 `exa.ai/docs` 에서 대상 세 가지 모두 대상이 없을 때와 같은 페이지를 링크 순서대로 돌려줌 | [Contents 07]({{ '/contents/' | relative_url }}) |
| spec 의 enum 은 Agent 이벤트 종류를 다섯 가지로 적음 | `medium` 실행 하나의 이벤트가 열한 가지 | [Agent 03]({{ '/agent/' | relative_url }}) |
| LangChain 가이드의 검색기는 *결과 3개를 가져와 하이라이트를 파싱* | `ExaSearchRetriever(k=3, highlights=True)` 가 상한 없는 전체 본문도 요청해 문서마다 6,633 ~ 29,568자 | [Integrations 08]({{ '/integrations/' | relative_url }}) |
| AI SDK 페이지는 신선도 기본값을 `maxAgeHours` 로 적음 | 패키지는 따로 정하지 않으면 `livecrawl: "fallback"` 과 본문 3,000자를 보냄(소스에서 읽음) | [Integrations 04]({{ '/integrations/' | relative_url }}) |
| spec 의 `category` enum 은 여섯 가지 | 놀이터의 *Result category* 에는 GitHub 도 있음. spec 은 다른 문자열을 힌트로 받음 | [Search 09]({{ '/search/' | relative_url }}) |
| `lite` 는 약 200 ms | 서울의 클라이언트에서 450 ms. API 자체의 `searchTime` 은 145 ms 로, 차이의 대부분은 왕복 시간 | [Search 02]({{ '/search/' | relative_url }}) |

### 예상하지 못한 때 과금된 것

| 경우 | 과금 | 실습 |
|---|---|---|
| 응답 전에 연결이 끊긴 검색 | $0.007, 요청 기록에는 200. 클라이언트는 연결 끊김만 받음 | [Search 09]({{ '/search/' | relative_url }}) |
| `minimal` Agent 실행에 `POST /cancel` | 취소는 200 이었고 실행은 그대로 $0.012 과금 | [Agent 04]({{ '/agent/' | relative_url }}) |
| `high` Agent 실행을 약 20초에 `/stop` 으로 정상 중지 | 전액 $0.50 | [Agent 06]({{ '/agent/' | relative_url }}) |
| `/chat/completions`(OpenAI 호환) | 응답에 `costDollars` 가 없지만 Answer 1회 $0.005 | [Integrations 05]({{ '/integrations/' | relative_url }}) |
| 유료 Exa Connect 파트너를 붙인 Agent 실행 | 끝난 실행은 $0.022. 생성 응답에는 정액 $0.012 만 있었음 | [Agent 08]({{ '/agent/' | relative_url }}) |

예상보다 싼 경우도 하나 있습니다. 검색 안에서 `contents.subpages` 로 요청한 하위 페이지는 추가 비용이 없었고(검색 $0.007), `/contents` 는 페이지마다 $0.001 을 받습니다([Contents 07]({{ '/contents/' | relative_url }})).

### 실패처럼 보이지 않는 실패

| 경우 | 돌아온 것 | 실습 |
|---|---|---|
| `/search` 최상위의 `subpages` | HTTP 200, 필드는 무시되고 `warnings` 에 `IGNORED_FIELD` 만 남음 | [Contents 07]({{ '/contents/' | relative_url }}) |
| 키 없는 MCP 서버의 무료 한도 | HTTP 나 JSON-RPC 오류가 아니라 `isError: true` 와 키를 만들라는 메시지가 든 도구 결과 | [Integrations 01]({{ '/integrations/' | relative_url }}) |
| `/contents` 의 없거나 막힌 URL | 요청은 HTTP 200. 실패는 `statuses` 의 해당 URL 항목에만 | [Contents 03]({{ '/contents/' | relative_url }}) |
| Websets 웹훅 다시 읽기 | `secret` 필드가 없음. 비밀값은 생성 응답에만 있음 | [Websets 05]({{ '/websets/' | relative_url }}) |
| 이름으로 한 사람 검색 | 결과에 이름만 같은 다른 사람의 프로필 | [Search 10]({{ '/search/' | relative_url }}) |

### 요청을 바꾸는 클라이언트

| 클라이언트 | 바꾸는 것 | 실습 |
|---|---|---|
| exa-js 2.30.0, exa-py 2.30.0 | 본문 옵션 없는 검색에 `contents.text.maxCharacters: 10000` 을 붙임. 같은 질의의 결과 10개가 exa-js 로 81,165자, exa-py 로 86,731자 | [Integrations 06, 07]({{ '/integrations/' | relative_url }}) |
| exa-py 2.30.0 | `answer` 에서 exa-js 가 보내는 `"model": "exa"` 를 뺌. 답은 같았음 | [Integrations 07]({{ '/integrations/' | relative_url }}) |
| `langchain-exa` 1.2.0 | 지원 중단 예정인 `search_and_contents()` 로 하이라이트에 더해 상한 없는 전체 본문 요청. 요청 기록에는 `EXA-PY-SDK` 로만 보임 | [Integrations 08]({{ '/integrations/' | relative_url }}) |
| `llama-index-tools-exa` 0.7.0 | `exa-py<2` 로 고정(1.16.2 설치). URL 조차 없는 메타데이터 없는 문서를 돌려줌 | [Integrations 08]({{ '/integrations/' | relative_url }}) |
| `@exalabs/ai-sdk` 2.1.0 | 기본으로 `livecrawl: "fallback"` 과 본문 3,000자 | [Integrations 04]({{ '/integrations/' | relative_url }}) |

</div>

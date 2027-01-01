---
layout: default
title: Findings
permalink: /findings/
---

# Where Exa behaved differently from its docs

<div class="lang" data-lang="en" markdown="1">

## English

<div class="note" markdown="1">
**Status: compiled 2026-12-15, extended 2026-12-19, 2026-12-20 and 2026-12-24**

- Collected from the labs run 2026-12-14 to 2026-12-15 and the option measurements of 2026-12-19; each row names where it came from
- Docs and spec read on the same days; a later docs or API change may already have settled a row
- No new billed calls were made for this page; the Agent rows re-read stored runs with the free `GET /agent/runs/{id}` on 2026-12-19
</div>

Each lab page says what it observed. This page gathers the cases where what happened was not what the docs, the spec or an example led us to expect, and the ones that cost money or failed quietly. Every row links to the lab or options page with the details.

### The docs and the API disagree

| The docs say | What happened | Lab |
|---|---|---|
| The pricing page lists Monitors at $2 per 1,000 requests | Each monitor run was billed as one `fast` search, $0.007. The run itself reports no cost; the figure is read from the dashboard's request history. The Admin API later counted $0.002 a run, as the pricing page says ([Setup]({{ '/setup/' | relative_url }})) | [Contents 04, 06, 08]({{ '/contents/' | relative_url }}) |
| The Admin API lists `websets` as its own product | This team's Websets costs came back as `agent` with `actor: null`, and so did Slack's. No `websets` row in eleven days | [Setup]({{ '/setup/' | relative_url }}) |
| A daily monitor's schedule is anchored to its creation time | Created at 13:22 UTC, its eight scheduled runs started between 18:10 and 18:36 UTC | [Contents 08]({{ '/contents/' | relative_url }}) |
| `subpageTarget` finds specific subpages | On `postgresql.org` and `exa.ai/docs`, three different targets returned the same pages as no target, in link order | [Contents 07]({{ '/contents/' | relative_url }}) |
| The spec's enum lists five Agent event types | One `medium` run's events came in eleven types | [Agent 03]({{ '/agent/' | relative_url }}) |
| The terms of service tell customers to follow the DPA *available at [LINK]* | `[LINK]` is a placeholder, not a link (page 4 of the PDF that `exa.ai/terms` serves; the file was created 2025-03-05 and carries no date in its text). The DPA itself is in the Trust Center | [Data and privacy]({{ '/data-privacy/' | relative_url }}) |
| The pricing FAQ heads one answer *What does Exa retain, and for how long?* | The answer covers only teams with ZDR. For teams without it, no page states a retention period: the privacy policy has no retention section and the terms none either | [Data and privacy]({{ '/data-privacy/' | relative_url }}) |
| The LangChain guide's retriever is *grabbing 3 results and parsing highlights* | `ExaSearchRetriever(k=3, highlights=True)` also asks for full text with no cap: 6,633 to 29,568 characters per document | [Integrations 08]({{ '/integrations/' | relative_url }}) |
| The AI SDK page gives `maxAgeHours` as the freshness default | The package sends `livecrawl: "fallback"` and 3,000 characters of text unless told otherwise (read from its source) | [Integrations 04]({{ '/integrations/' | relative_url }}) |
| The spec's `category` enum has six values | The playground's *Result category* also offers GitHub; the spec takes other strings as hints | [Search 09]({{ '/search/' | relative_url }}) |
| `lite` answers in about 200 ms | 450 ms at the client from Seoul; the API's own `searchTime` was 145 ms, so most of the gap is the round trip | [Search 02]({{ '/search/' | relative_url }}) |
| The spec lets `type` take values beyond its enum | `"bogus"` is 400, and the error lists twelve accepted values, five of them not in the spec: `neural`, `keyword`, `hybrid`, `blue`, `image` | [Search options]({{ '/options/search/' | relative_url }}) |
| `maxAgeHours` ranges from −1 to 720 | −2 and 721 were accepted and billed, on `/search` and on `/contents` | [Search options]({{ '/options/search/' | relative_url }}), [Contents options]({{ '/options/contents/' | relative_url }}) |
| The response carries `resolvedSearchType` | An empty string on all 146 searches that returned it, whatever `type` was sent | [Search options]({{ '/options/search/' | relative_url }}) |
| `text.includeSections` and `excludeSections` select parts of a page | No change in size on three pages, at the default verbosity and with `full` | [Contents options]({{ '/options/contents/' | relative_url }}) |
| `highlights.maxCharacters` caps a highlight | 200 held; 2,000 returned 5,308 characters on the Wikipedia page | [Contents options]({{ '/options/contents/' | relative_url }}) |
| `/contents` is priced per page *per content type* | `text` and `highlights` in one call returned both for $0.003, with `costDollars` listing `text` only (one call) | [Contents options]({{ '/options/contents/' | relative_url }}) |
| The pricing page has no line for `/findSimilar` | $0.004 a call, `lite`'s price; $0.001 for each result over 10 | [Search options]({{ '/options/search/' | relative_url }}) |
| The spec lists seven Agent `effort` values | The server's list has eight: `base` as well | [Agent options]({{ '/options/agent/' | relative_url }}) |
| The spec gives `budget.maxCostDollars` and `maxDurationSeconds` no bounds | `maxCostDollars` must be at least 1; `maxDurationSeconds` at least 300, and only with `ultra` | [Agent options]({{ '/options/agent/' | relative_url }}) |
| The spec calls `grounding` *field-level citations* | One entry per row in 8 of 13 stored runs, per field in 2, and one entry for the whole list in 3 (232–352 leaves sharing one set of citations); `confidence` was `high` on 211 of 216 entries | [Agent, reading a result]({{ '/agent/' | relative_url }}#reading-a-runs-result) |
| The OpenClaw page lists `type` and `contents` among *what agents can request*, and `count` up to 100 | In OpenClaw 2026.12.20's direct mode, the tool definition sent to Claude had neither, and `count` stopped at 10. A dictated `contents` arrived as a string and was refused; Code Mode passed it | [Integrations 17]({{ '/integrations/openclaw/' | relative_url }}) |
| The Hermes page says Hermes can use Exa through its keyless pool | The v1.1.0 container image ships `ddgs`, which comes before that pool, so nothing reached Exa until `web.backend` was set to `exa` | [Integrations 18]({{ '/integrations/hermes-agent/' | relative_url }}) |
| The spec says a monitor's schedule is anchored to its creation time | The create response has `nextRunAt` null for `1h`, `1d`, `7d` and `2w` alike | [Monitors options]({{ '/options/monitors/' | relative_url }}) |

### Billed when you might not expect it

| Case | What was billed | Lab |
|---|---|---|
| A search whose connection dropped before any response | $0.007, shown as 200 in request history; the client saw only a reset | [Search 09]({{ '/search/' | relative_url }}) |
| `POST /cancel` on a `minimal` Agent run | The cancel returned 200 and the run was still billed $0.012 | [Agent 04]({{ '/agent/' | relative_url }}) |
| A graceful `/stop` on a `high` Agent run at about 20 s | The full $0.50 | [Agent 06]({{ '/agent/' | relative_url }}) |
| `/chat/completions` (OpenAI-compatible) | One Answer, $0.005, though the response carries no `costDollars` | [Integrations 05]({{ '/integrations/' | relative_url }}) |
| Two Agent runs at `effort: "auto"` on a narrow question, capped at $1 | $0.0163, and $0.0175 with `browse: true` ($0.0009 of it for the browser), both under `low`'s flat $0.025; the create response showed $0 | [Agent 10]({{ '/agent/' | relative_url }}) |
| An Agent run with a paid Exa Connect partner | $0.022 on the finished run; the create response showed only the $0.012 flat price | [Agent 08]({{ '/agent/' | relative_url }}) |
| `type: "fast"`, which the spec maps to `lite` | `lite`'s results (9–10 of 10 the same) at $0.007 instead of $0.004 | [Search options]({{ '/options/search/' | relative_url }}) |
| `/contents` with `urls` and no content type | Full text, billed as `text` | [Contents options]({{ '/options/contents/' | relative_url }}) |

And one case cheaper than expected: subpages requested as `contents.subpages` inside a search came at no extra charge ($0.007 for the search), while `/contents` bills $0.001 for every page ([Contents 07]({{ '/contents/' | relative_url }})).

### Failures that do not look like failures

| Case | What came back | Lab |
|---|---|---|
| `subpages` at the top level of `/search` | HTTP 200, the field ignored, and only an `IGNORED_FIELD` entry in `warnings` | [Contents 07]({{ '/contents/' | relative_url }}) |
| The keyless MCP server's free rate limit | A tool result with `isError: true` and a message to create a key, not an HTTP or JSON-RPC error | [Integrations 01]({{ '/integrations/' | relative_url }}) |
| A missing or blocked URL in `/contents` | HTTP 200 for the request; the failure only in that URL's entry in `statuses` | [Contents 03]({{ '/contents/' | relative_url }}) |
| Reading a Websets webhook back | No `secret` field: the secret exists only in the creation response | [Websets 05]({{ '/websets/' | relative_url }}) |
| People search by name | A profile of a different person with the same name, among the results | [Search 10]({{ '/search/' | relative_url }}) |
| An unknown or misspelled field (`"foo": 1`) | HTTP 200, the field ignored, and no `warnings` entry, unlike the top-level `subpages` above | [Search options]({{ '/options/search/' | relative_url }}), [Contents options]({{ '/options/contents/' | relative_url }}) |
| `excludeSections: ["body"]` on `/contents` | HTTP 200, every page `error` with no reason given, nothing billed | [Contents options]({{ '/options/contents/' | relative_url }}) |
| A URL monitor triggered again within a minute | `completed` with `hasChange: false`, but the page was compared with the same copy of itself: `fetchedAt` equals `previousFetchedAt`, and it is billed all the same. Scheduled runs are at least an hour apart, so this concerns manual triggers | [Contents 10]({{ '/contents/' | relative_url }}) |
| An Agent run that ran out of steps | `status: completed` with `stopReason: iteration_limit_reached` on 6 of 13 stored runs; only `stopReason` says it stopped at a limit | [Agent, reading a result]({{ '/agent/' | relative_url }}#reading-a-runs-result) |
| `endPublishedDate` on `/search` | Undated pages pass the filter: 7 of 10 results undated on one query, 10 of 10 on another. `startPublishedDate` returned only dated pages | [Search options]({{ '/options/search/' | relative_url }}) |
| `highlights.verbosity` or `dynamic` without the `Exa-Beta: dynamic-highlights-2026-08-28` header | 400, on `/search` and `/contents`; the error names the header. [Exa's changelog](https://exa.ai/docs/changelog.md) said on 2026-12-16 that neither these options nor the header is needed any more; re-checked 2026-12-24, sending them without the header is still a 400 | [Search options]({{ '/options/search/' | relative_url }}) |

### Clients that change the request

| Client | What it changes | Lab |
|---|---|---|
| exa-js 2.31.0, exa-py 2.30.0 | A search with no content options gets `contents.text.maxCharacters: 10000`: 84,767 characters for ten results through exa-js (2026-12-24) and 86,731 through exa-py (2026-12-15), on the same query | [Integrations 06, 07]({{ '/integrations/' | relative_url }}) |
| exa-py 2.30.0 | `answer` leaves out `"model": "exa"`, which exa-js sends; the answers matched | [Integrations 07]({{ '/integrations/' | relative_url }}) |
| `langchain-exa` 1.2.0 | Uncapped full text on top of highlights, through the deprecated `search_and_contents()`; request history shows it only as `EXA-PY-SDK` | [Integrations 08]({{ '/integrations/' | relative_url }}) |
| `llama-index-tools-exa` 0.7.0 | Pins `exa-py<2` (1.16.2 installed); returns documents with no metadata, not even the URL | [Integrations 08]({{ '/integrations/' | relative_url }}) |
| `@exalabs/ai-sdk` 2.1.0 | `livecrawl: "fallback"` and 3,000 characters of text by default | [Integrations 04]({{ '/integrations/' | relative_url }}) |
| Postman `openapi-to-postmanv2` 6.4.6, Bruno CLI 4.4.0 importing the spec | Both fill the Search example's optional `compliance` with `"hipaa"`, the spec's only and *Enterprise-only* value, so the unedited example gets `403 FEATURE_DISABLED`. Postman's Agent example uses `effort: "auto"` (metered); Bruno drops the path-level `servers`, so Websets requests go to the wrong host and get 404 | [Integrations 10]({{ '/integrations/' | relative_url }}) |

</div>

<div class="lang" data-lang="ko" markdown="1">

## 한국어

<div class="note" markdown="1">
**상태: 2026-12-15 정리, 2026-12-19, 2026-12-20, 2026-12-24 추가**

- 2026-12-14 ~ 15 의 실습과 2026-12-19 의 옵션 실측에서 모았고, 행마다 출처를 적었습니다
- 문서와 spec 도 같은 날 읽었으므로, 이후 문서나 API 가 바뀌어 이미 해소된 행이 있을 수 있습니다
- 이 페이지를 위해 과금되는 호출은 새로 하지 않았습니다. Agent 행은 저장된 실행을 무료인 `GET /agent/runs/{id}` 로 2026-12-19 에 다시 읽었습니다
</div>

실습 페이지마다 관찰한 것을 적었습니다. 이 페이지는 그중 문서, spec, 예제가 예상하게 한 것과 실제가 달랐던 경우, 그리고 돈이 들었거나 조용히 실패한 경우를 모았습니다. 행마다 자세한 내용이 있는 실습이나 옵션 페이지로 연결됩니다.

### 문서와 API 가 다른 것

| 문서 | 실제 | 실습 |
|---|---|---|
| 가격표는 Monitors 를 1,000요청당 $2 로 적음 | 모니터 실행마다 `fast` 검색 1회 $0.007 로 과금. 실행 자체는 비용을 돌려주지 않아 대시보드 요청 기록에서 읽음. 나중에 Admin API 로 보니 가격표대로 1회 $0.002 였음([Setup]({{ '/setup/' | relative_url }})) | [Contents 04, 06, 08]({{ '/contents/' | relative_url }}) |
| Admin API 는 `websets` 를 별도 제품으로 적음 | 이 팀의 Websets 비용은 `actor: null` 인 `agent` 로 나왔고 Slack 비용도 같음. 11일 동안 `websets` 행은 없었음 | [Setup]({{ '/setup/' | relative_url }}) |
| 일일 모니터의 일정은 생성 시각에 맞춰짐 | 13:22 UTC 에 만들었는데 예약 실행 8회는 18:10–18:36 UTC 에 시작 | [Contents 08]({{ '/contents/' | relative_url }}) |
| `subpageTarget` 은 특정 하위 페이지를 찾음 | `postgresql.org` 와 `exa.ai/docs` 에서 대상 세 가지 모두 대상이 없을 때와 같은 페이지를 링크 순서대로 돌려줌 | [Contents 07]({{ '/contents/' | relative_url }}) |
| spec 의 enum 은 Agent 이벤트 종류를 다섯 가지로 적음 | `medium` 실행 하나의 이벤트가 열한 가지 | [Agent 03]({{ '/agent/' | relative_url }}) |
| 이용약관은 *available at [LINK]* 의 DPA 를 따르라고 함 | `[LINK]` 는 링크가 아니라 자리표시자(`exa.ai/terms` 가 보내는 PDF 4쪽. 파일은 2025-03-05 에 만들어졌고 본문에 날짜가 없음). DPA 자체는 Trust Center 에 있음 | [Data and privacy]({{ '/data-privacy/' | relative_url }}) |
| 가격 FAQ 의 한 답 제목이 *What does Exa retain, and for how long?* | 답은 ZDR 팀만 다룸. ZDR 이 없는 팀의 보존 기간은 어느 페이지에도 없음: 개인정보처리방침에 보존 섹션이 없고 이용약관에도 없음 | [Data and privacy]({{ '/data-privacy/' | relative_url }}) |
| LangChain 가이드의 검색기는 *결과 3개를 가져와 하이라이트를 파싱* | `ExaSearchRetriever(k=3, highlights=True)` 가 상한 없는 전체 본문도 요청해 문서마다 6,633 ~ 29,568자 | [Integrations 08]({{ '/integrations/' | relative_url }}) |
| AI SDK 페이지는 신선도 기본값을 `maxAgeHours` 로 적음 | 패키지는 따로 정하지 않으면 `livecrawl: "fallback"` 과 본문 3,000자를 보냄(소스에서 읽음) | [Integrations 04]({{ '/integrations/' | relative_url }}) |
| spec 의 `category` enum 은 여섯 가지 | 놀이터의 *Result category* 에는 GitHub 도 있음. spec 은 다른 문자열을 힌트로 받음 | [Search 09]({{ '/search/' | relative_url }}) |
| `lite` 는 약 200 ms | 서울의 클라이언트에서 450 ms. API 자체의 `searchTime` 은 145 ms 로, 차이의 대부분은 왕복 시간 | [Search 02]({{ '/search/' | relative_url }}) |
| spec 은 `type` 에 enum 밖의 값도 허용 | `"bogus"` 는 400 이고, 오류가 허용 값 열두 개를 알려 줌. 그중 다섯은 spec 에 없음: `neural`, `keyword`, `hybrid`, `blue`, `image` | [Search options]({{ '/options/search/' | relative_url }}) |
| `maxAgeHours` 범위는 −1 ~ 720 | −2, 721 을 받아들이고 과금. `/search`, `/contents` 모두 | [Search options]({{ '/options/search/' | relative_url }}), [Contents options]({{ '/options/contents/' | relative_url }}) |
| 응답에 `resolvedSearchType` 이 있음 | 보낸 `type` 과 관계없이 이 필드가 온 검색 146회 모두 빈 문자열 | [Search options]({{ '/options/search/' | relative_url }}) |
| `text.includeSections`, `excludeSections` 는 페이지의 부분을 고름 | 세 페이지 모두 크기 변화 없음. 기본 verbosity 와 `full` 둘 다 | [Contents options]({{ '/options/contents/' | relative_url }}) |
| `highlights.maxCharacters` 는 하이라이트 길이의 상한 | 200 은 지켜졌고, 2,000 은 위키백과 페이지에서 5,308자 | [Contents options]({{ '/options/contents/' | relative_url }}) |
| `/contents` 는 *본문 종류마다* 페이지당 과금 | 한 호출에 `text` 와 `highlights` 를 요청하자 둘 다 오고 $0.003, `costDollars` 에는 `text` 만(1회) | [Contents options]({{ '/options/contents/' | relative_url }}) |
| 가격표에 `/findSimilar` 항목이 없음 | 1회 $0.004, `lite` 가격. 10개 초과 결과마다 $0.001 | [Search options]({{ '/options/search/' | relative_url }}) |
| spec 은 Agent `effort` 값을 일곱 개로 적음 | 서버 목록은 `base` 까지 여덟 개 | [Agent options]({{ '/options/agent/' | relative_url }}) |
| spec 은 `budget.maxCostDollars`, `maxDurationSeconds` 에 범위를 적지 않음 | `maxCostDollars` 는 최소 1, `maxDurationSeconds` 는 최소 300 이고 `ultra` 에서만 | [Agent options]({{ '/options/agent/' | relative_url }}) |
| spec 은 `grounding` 을 *필드 단위 인용*이라 함 | 저장된 실행 13개 중 8개는 행마다 항목 하나, 2개는 필드마다, 3개는 목록 전체에 항목 하나(잎 232–352개가 인용 한 묶음을 같이 씀). `confidence` 는 216개 중 211개가 `high` | [Agent, 실행 결과 읽기]({{ '/agent/' | relative_url }}) |
| OpenClaw 페이지는 *에이전트가 요청할 수 있는 것* 에 `type` 과 `contents` 를 들고 `count` 는 100 까지라고 함 | OpenClaw 2026.12.20 의 direct 모드가 Claude 에 보낸 도구 정의에는 둘 다 없고 `count` 는 최대 10. 지정한 `contents` 는 문자열로 와서 거절됐고 Code Mode 에서는 통함 | [Integrations 17]({{ '/integrations/openclaw/' | relative_url }}) |
| Hermes 페이지는 Hermes 가 키 없는 풀로 Exa 를 쓸 수 있다고 함 | v1.1.0 컨테이너 이미지에는 그 풀보다 앞서는 `ddgs` 가 들어 있어, `web.backend` 를 `exa` 로 두기 전에는 Exa 로 간 요청이 없음 | [Integrations 18]({{ '/integrations/hermes-agent/' | relative_url }}) |
| spec 은 모니터 일정이 생성 시각에 맞춰진다고 함 | 생성 응답의 `nextRunAt` 은 `1h`, `1d`, `7d`, `2w` 모두 null | [Monitors options]({{ '/options/monitors/' | relative_url }}) |

### 예상하지 못한 때 과금된 것

| 경우 | 과금 | 실습 |
|---|---|---|
| 응답 전에 연결이 끊긴 검색 | $0.007, 요청 기록에는 200. 클라이언트는 연결 끊김만 받음 | [Search 09]({{ '/search/' | relative_url }}) |
| `minimal` Agent 실행에 `POST /cancel` | 취소는 200 이었고 실행은 그대로 $0.012 과금 | [Agent 04]({{ '/agent/' | relative_url }}) |
| `high` Agent 실행을 약 20초에 `/stop` 으로 정상 중지 | 전액 $0.50 | [Agent 06]({{ '/agent/' | relative_url }}) |
| `/chat/completions`(OpenAI 호환) | 응답에 `costDollars` 가 없지만 Answer 1회 $0.005 | [Integrations 05]({{ '/integrations/' | relative_url }}) |
| 좁은 질문 하나에 `effort: "auto"` 실행 2회, 상한 $1 | $0.0163, `browse: true` 로는 $0.0175(그중 브라우저 $0.0009). 둘 다 `low` 의 정액 $0.025 보다 적음. 생성 응답에는 $0 | [Agent 10]({{ '/agent/' | relative_url }}) |
| 유료 Exa Connect 파트너를 붙인 Agent 실행 | 끝난 실행은 $0.022. 생성 응답에는 정액 $0.012 만 있었음 | [Agent 08]({{ '/agent/' | relative_url }}) |
| spec 이 `lite` 로 대응시키는 `type: "fast"` | `lite` 와 같은 결과(10개 중 9–10개 동일)를 $0.004 가 아닌 $0.007 에 | [Search options]({{ '/options/search/' | relative_url }}) |
| 본문 종류 없이 `urls` 만 보낸 `/contents` | 전체 텍스트가 오고 `text` 로 과금 | [Contents options]({{ '/options/contents/' | relative_url }}) |

예상보다 싼 경우도 하나 있습니다. 검색 안에서 `contents.subpages` 로 요청한 하위 페이지는 추가 비용이 없었고(검색 $0.007), `/contents` 는 페이지마다 $0.001 을 받습니다([Contents 07]({{ '/contents/' | relative_url }})).

### 실패처럼 보이지 않는 실패

| 경우 | 돌아온 것 | 실습 |
|---|---|---|
| `/search` 최상위의 `subpages` | HTTP 200, 필드는 무시되고 `warnings` 에 `IGNORED_FIELD` 만 남음 | [Contents 07]({{ '/contents/' | relative_url }}) |
| 키 없는 MCP 서버의 무료 한도 | HTTP 나 JSON-RPC 오류가 아니라 `isError: true` 와 키를 만들라는 메시지가 든 도구 결과 | [Integrations 01]({{ '/integrations/' | relative_url }}) |
| `/contents` 의 없거나 막힌 URL | 요청은 HTTP 200. 실패는 `statuses` 의 해당 URL 항목에만 | [Contents 03]({{ '/contents/' | relative_url }}) |
| Websets 웹훅 다시 읽기 | `secret` 필드가 없음. 비밀값은 생성 응답에만 있음 | [Websets 05]({{ '/websets/' | relative_url }}) |
| 이름으로 한 사람 검색 | 결과에 이름만 같은 다른 사람의 프로필 | [Search 10]({{ '/search/' | relative_url }}) |
| 모르는 필드나 오타 난 필드(`"foo": 1`) | HTTP 200, 필드는 무시되고 위의 최상위 `subpages` 와 달리 `warnings` 도 없음 | [Search options]({{ '/options/search/' | relative_url }}), [Contents options]({{ '/options/contents/' | relative_url }}) |
| `/contents` 의 `excludeSections: ["body"]` | HTTP 200, 모든 페이지가 이유 없이 `error`, 과금 없음 | [Contents options]({{ '/options/contents/' | relative_url }}) |
| 직전 실행 뒤 1분 안에 다시 돌린 URL 모니터 | `completed` 에 `hasChange: false` 지만, 페이지를 자기 자신의 같은 사본과 비교함: `fetchedAt` 이 `previousFetchedAt` 과 같고 과금은 그대로. 예약 실행은 최소 간격이 1시간이라 손으로 돌릴 때의 이야기 | [Contents 10]({{ '/contents/' | relative_url }}) |
| 단계가 다 떨어진 Agent 실행 | 저장된 실행 13개 중 6개가 `status: completed` 에 `stopReason: iteration_limit_reached`. 한도에서 멈췄다는 것은 `stopReason` 만 알려 줌 | [Agent, 실행 결과 읽기]({{ '/agent/' | relative_url }}) |
| `/search` 의 `endPublishedDate` | 날짜 없는 페이지는 필터를 통과: 한 질의에서 10개 중 7개, 다른 질의에서 10개 모두 날짜 없음. `startPublishedDate` 는 날짜 있는 페이지만 돌려줌 | [Search options]({{ '/options/search/' | relative_url }}) |
| `Exa-Beta: dynamic-highlights-2026-08-28` 헤더 없이 `highlights.verbosity`, `dynamic` | `/search`, `/contents` 모두 400. 오류 메시지가 헤더를 알려 줌. [Exa changelog](https://exa.ai/docs/changelog.md) 는 2026-12-16 에 이 옵션들과 헤더가 더는 필요 없다고 했지만, 2026-12-24 에 다시 보니 헤더 없이 보내면 여전히 400 | [Search options]({{ '/options/search/' | relative_url }}) |

### 요청을 바꾸는 클라이언트

| 클라이언트 | 바꾸는 것 | 실습 |
|---|---|---|
| exa-js 2.31.0, exa-py 2.30.0 | 본문 옵션 없는 검색에 `contents.text.maxCharacters: 10000` 을 붙임. 같은 질의의 결과 10개가 exa-js 로 84,767자(2026-12-24), exa-py 로 86,731자(2026-12-15) | [Integrations 06, 07]({{ '/integrations/' | relative_url }}) |
| exa-py 2.30.0 | `answer` 에서 exa-js 가 보내는 `"model": "exa"` 를 뺌. 답은 같았음 | [Integrations 07]({{ '/integrations/' | relative_url }}) |
| `langchain-exa` 1.2.0 | 지원 중단 예정인 `search_and_contents()` 로 하이라이트에 더해 상한 없는 전체 본문 요청. 요청 기록에는 `EXA-PY-SDK` 로만 보임 | [Integrations 08]({{ '/integrations/' | relative_url }}) |
| `llama-index-tools-exa` 0.7.0 | `exa-py<2` 로 고정(1.16.2 설치). URL 조차 없는 메타데이터 없는 문서를 돌려줌 | [Integrations 08]({{ '/integrations/' | relative_url }}) |
| `@exalabs/ai-sdk` 2.1.0 | 기본으로 `livecrawl: "fallback"` 과 본문 3,000자 | [Integrations 04]({{ '/integrations/' | relative_url }}) |
| Postman `openapi-to-postmanv2` 6.4.6, Bruno CLI 4.4.0 의 스펙 가져오기 | 둘 다 Search 예제의 선택 필드 `compliance` 를 스펙의 유일한 값이자 *Enterprise 전용*인 `"hipaa"` 로 채워, 손대지 않은 예제는 `403 FEATURE_DISABLED`. Postman 의 Agent 예제는 `effort: "auto"`(사용량 과금). Bruno 는 경로 단위 `servers` 를 버려 Websets 요청이 잘못된 호스트로 가서 404 | [Integrations 10]({{ '/integrations/' | relative_url }}) |

</div>

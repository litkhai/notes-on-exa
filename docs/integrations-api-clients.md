---
layout: default
title: "10 OpenAPI-built clients: Postman and Bruno"
permalink: /integrations/api-clients/
---

# 10 OpenAPI-built clients: Postman and Bruno

<div class="lang" data-lang="en" markdown="1">

## English

<div class="warn" markdown="1">
**Status: Run 2026-12-20**

- Part of the [Integrations]({{ '/integrations/' | relative_url }}) track.
- Exa doc: [OpenAPI Specification](https://exa.ai/docs/admin/openapi-spec.md)
- Code: [`integrations/api-clients/`](https://github.com/litkhai/notes-on-exa/tree/main/integrations/api-clients/)
- Result file: [`integrations/results/10-api-clients.json`](https://github.com/litkhai/notes-on-exa/blob/main/integrations/results/10-api-clients.json)
</div>

### What it is

| Way in | What it is | Key needed |
|---|---|---|
| OpenAPI spec | `https://exa.ai/docs/exa-spec.json` (or `.yaml`), which the docs call the source of truth for request and response schemas. API clients such as Postman and Bruno import it as a collection | Yes, to call; no, to import |

### What was run

Import the spec with each tool's own converter, then run the same nine requests in both, each response checked against the spec's schema for its status

### Results

Run 2026-12-20 ([#61](https://github.com/litkhai/notes-on-exa/issues/61), [`integrations/api-clients/`](https://github.com/litkhai/notes-on-exa/tree/main/integrations/api-clients)). The spec (OpenAPI 3.1.0, 64 operations on 42 paths) was converted with Postman's own `openapi-to-postmanv2` 6.4.6 and with `bru import openapi` from `@usebruno/cli` 4.4.0, then run with `newman` 6.2.3 and `bru run`. Each response was validated with Ajv inside the client's own test sandbox. **Both importers made a Search example that fails:** each filled the optional `compliance` field with its only enum value, `"hipaa"`, which the spec itself marks *Enterprise-only*, so the unedited example returned `403 FEATURE_DISABLED` in both (not billed). Postman's example also sends `"<string>"` and `"<dateTime>"` placeholders. **Bruno dropped the path-level `servers`** that move Websets to `https://api.exa.ai/websets`: its `GET /v0/teams/me` went to `api.exa.ai` and got 404, while Postman's (a second base URL, `baseUrl1`) got 200. **Postman's Agent example uses `effort: "auto"`**, the metered default; Bruno's uses `minimal`. A request built by filling in Postman's example runs metered unless `effort` is changed. Every other response matched its schema in both clients: Search, Contents, Answer, the 403 error, Agent create, the finished run, the run list and team info. **The run's events did not:** they came in eight types, five of them outside the spec's five-value enum (`function_call_arguments.done`, `output_item.added`, `search_trace`, `source.added`, `source.truncated`). The Agent flow (create, poll until `completed`, events) ran as a loop inside each collection with `setNextRequest`; two polls each. A broken schema, injected by hand, failed in both runners

### Screens

<figure class="shot"><img src="{{ '/assets/shots/detail-api-clients.png' | relative_url }}" alt="OpenAPI-built clients: Postman and Bruno: terminal rendering of the result file"><figcaption>Drawn by <code>scripts/render-detail-shots.py</code> from <code>integrations/results/10-api-clients.json</code>; numbers unchanged.</figcaption></figure>

[← All integration labs]({{ '/integrations/' | relative_url }})

</div>

<div class="lang" data-lang="ko" markdown="1">

## 한국어

<div class="warn" markdown="1">
**상태: 실행 2026-12-20**

- [Integrations]({{ '/integrations/' | relative_url }}) 트랙의 한 실습입니다.
- Exa 문서: [OpenAPI Specification](https://exa.ai/docs/admin/openapi-spec.md)
- 코드: [`integrations/api-clients/`](https://github.com/litkhai/notes-on-exa/tree/main/integrations/api-clients/)
- 결과 파일: [`integrations/results/10-api-clients.json`](https://github.com/litkhai/notes-on-exa/blob/main/integrations/results/10-api-clients.json)
</div>

### 무엇인가

| 방식 | 무엇인가 | 키 |
|---|---|---|
| OpenAPI 스펙 | `https://exa.ai/docs/exa-spec.json`(또는 `.yaml`). 문서는 요청과 응답 스키마의 기준이라고 함. Postman, Bruno 같은 API 클라이언트가 컬렉션으로 가져옴 | 호출에는 필요, 가져오기에는 불필요 |

### 무엇을 돌렸나

각 도구의 변환기로 스펙을 가져오고, 같은 요청 9개를 둘 다에서 돌려 응답마다 상태 코드별 스펙 스키마로 검증

### 결과

2026-12-20 실행([#61](https://github.com/litkhai/notes-on-exa/issues/61), [`integrations/api-clients/`](https://github.com/litkhai/notes-on-exa/tree/main/integrations/api-clients)). 스펙(OpenAPI 3.1.0, 경로 42개에 작업 64개)을 Postman 자체 변환기 `openapi-to-postmanv2` 6.4.6 과 `@usebruno/cli` 4.4.0 의 `bru import openapi` 로 바꾼 뒤 `newman` 6.2.3 과 `bru run` 으로 돌렸습니다. 응답은 각 클라이언트의 테스트 샌드박스 안에서 Ajv 로 검증했습니다. **두 가져오기 모두 실패하는 Search 예제를 만들었습니다.** 선택 필드 `compliance` 를 유일한 enum 값 `"hipaa"` 로 채웠는데, 스펙 자체가 이를 *Enterprise 전용*이라고 적어 둔 값이라 손대지 않은 예제는 둘 다 `403 FEATURE_DISABLED`(과금 없음)를 받았습니다. Postman 예제는 `"<string>"`, `"<dateTime>"` 자리표시자도 보냅니다. **Bruno 는 Websets 를 `https://api.exa.ai/websets` 로 옮기는 경로 단위 `servers` 를 버렸습니다.** 그래서 `GET /v0/teams/me` 가 `api.exa.ai` 로 가서 404 였고, Postman(두 번째 기준 URL `baseUrl1`)은 200 이었습니다. **Postman 의 Agent 예제는 `effort: "auto"`**, 즉 사용량 과금 기본값입니다. Bruno 는 `minimal` 입니다. Postman 예제에 값만 채워 보내면 `effort` 를 바꾸지 않는 한 사용량 과금으로 돌아갑니다. 나머지 응답은 두 클라이언트 모두 스키마와 맞았습니다: Search, Contents, Answer, 403 오류, Agent 생성, 끝난 실행, 실행 목록, 팀 정보. **실행 이벤트는 맞지 않았습니다.** 여덟 종류로 왔고 그중 다섯(`function_call_arguments.done`, `output_item.added`, `search_trace`, `source.added`, `source.truncated`)은 스펙의 다섯 값 enum 밖이었습니다. Agent 흐름(생성, `completed` 까지 폴링, 이벤트)은 `setNextRequest` 로 컬렉션 안에서 반복했고, 각각 두 번 폴링했습니다. 손으로 망가뜨린 스키마는 두 실행기 모두에서 실패했습니다

### 화면

<figure class="shot"><img src="{{ '/assets/shots/detail-api-clients.png' | relative_url }}" alt="OpenAPI 로 만든 클라이언트: Postman 과 Bruno: 결과 파일을 그린 터미널 화면"><figcaption><code>scripts/render-detail-shots.py</code> 가 <code>integrations/results/10-api-clients.json</code> 에서 그린 화면. 숫자는 그대로입니다.</figcaption></figure>

[← 연동 실습 전체]({{ '/integrations/' | relative_url }})

</div>

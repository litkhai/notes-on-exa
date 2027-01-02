---
layout: default
title: "04 AI SDK on Vercel"
permalink: /integrations/vercel-ai-sdk/
---

# 04 AI SDK on Vercel

<div class="lang" data-lang="en" markdown="1">

## English

<div class="warn" markdown="1">
**Status: Run 2026-12-15; packages re-checked 2027-01-02**

- Part of the [Integrations]({{ '/integrations/' | relative_url }}) track.
- Exa doc: [AI SDK by Vercel](https://exa.ai/docs/integrations/vercel/ai-sdk.md)
- Code: [`integrations/vercel-ai-sdk/`](https://github.com/litkhai/notes-on-exa/tree/main/integrations/vercel-ai-sdk/)
- Result file: [`integrations/results/04-vercel-ai-sdk.json`](https://github.com/litkhai/notes-on-exa/blob/main/integrations/results/04-vercel-ai-sdk.json)
</div>

### What it is

| Way in | What it is | Key needed |
|---|---|---|
| AI SDK by Vercel | The `@exalabs/ai-sdk` package | Yes |

### What was run

`@exalabs/ai-sdk` in a route on this site's own Vercel project

### Results

Run 2026-12-15. A route in [`integrations/vercel-ai-sdk/`](https://github.com/litkhai/notes-on-exa/tree/main/integrations/vercel-ai-sdk) (`@exalabs/ai-sdk` 2.1.0, `ai` 6.0.347, `@ai-sdk/anthropic` 3.0.148, `claude-opus-5-5`, `webSearch({numResults: 5})`), deployed to a throwaway Vercel project with the keys and a token, called, then deleted about four minutes later (the URL answered 404 twelve seconds after). A call without the token got 401. The same three questions as lab 02 each took one search and two model steps, 4.1–6.1 s in the function (region `iad1`), with the same answers. The tool returns Exa's whole response, `costDollars` included ($0.007 a search). Read from the package source: it sends `contents.text` of 3,000 characters and `livecrawl: "fallback"` unless told otherwise; the docs page lists `maxAgeHours` as the freshness default

### Screens

<figure class="shot"><img src="{{ '/assets/shots/detail-vercel.png' | relative_url }}" alt="AI SDK on Vercel: terminal rendering of the result file"><figcaption>Drawn by <code>scripts/render-detail-shots.py</code> from <code>integrations/results/04-vercel-ai-sdk.json</code>; numbers unchanged.</figcaption></figure>

### Newer AI SDK versions

Re-checked 2027-01-02 with the same function and questions, run locally instead of deployed ([result](https://github.com/litkhai/notes-on-exa/blob/main/integrations/results/04-ai-sdk-recheck.json)):

| `ai` | `@ai-sdk/anthropic` | Questions answered | Searches | Exa cost |
|---|---|---|---|---|
| 6.0.356 | 3.0.150 | 3 of 3 | 3 | $0.021 |
| 7.1.23 | 4.0.129 | 3 of 3 | 3 | $0.021 |

Every answer gave the same fact as in December, and each took one search and two model steps.

- **Use `ai` 6 with this package.** `@exalabs/ai-sdk` 2.1.0, the latest version, declares `ai` `^6.0.0`. Installing it next to `ai` 7 stops with `ERESOLVE`.
- **Version 7 worked here when forced.** We installed it with `npm install --legacy-peer-deps`. Exa does not declare support for it, and we tested only `generateText` with `webSearch`. The lab's own code stays on version 6.

- **Request history names the client.** Each request carries a source: `API` for plain HTTP, plus `EXA-JS-SDK` for exa-js (lab 06, whose SDK and plain rows alternate with the same query and cost) and `VERCEL-AI-SDK` for `@exalabs/ai-sdk` (lab 04, the Korean minimum-wage and Redis questions). Lab 06's plain `fetch` calls sent the same body and show only `API`, so the tag follows the client, not the request body.

<figure class="shot"><img src="{{ '/assets/shots/dashboard-requests.png' | relative_url }}" alt="Request History: rows of the same query alternating between source API and API plus EXA-JS-SDK, and rows with VERCEL-AI-SDK for the lab 04 questions, each $0.0070"><figcaption>Request history: lab 06's SDK and plain calls side by side, and lab 04's calls through the AI SDK. Name, email, team ID, key and balance hidden.</figcaption></figure>

[← All integration labs]({{ '/integrations/' | relative_url }})

</div>

<div class="lang" data-lang="ko" markdown="1">

## 한국어

<div class="warn" markdown="1">
**상태: 실행 2026-12-15, 패키지 재확인 2027-01-02**

- [Integrations]({{ '/integrations/' | relative_url }}) 트랙의 한 실습입니다.
- Exa 문서: [AI SDK by Vercel](https://exa.ai/docs/integrations/vercel/ai-sdk.md)
- 코드: [`integrations/vercel-ai-sdk/`](https://github.com/litkhai/notes-on-exa/tree/main/integrations/vercel-ai-sdk/)
- 결과 파일: [`integrations/results/04-vercel-ai-sdk.json`](https://github.com/litkhai/notes-on-exa/blob/main/integrations/results/04-vercel-ai-sdk.json)
</div>

### 무엇인가

| 방식 | 무엇인가 | 키 |
|---|---|---|
| AI SDK by Vercel | `@exalabs/ai-sdk` 패키지 | 예 |

### 무엇을 돌렸나

이 사이트 Vercel 프로젝트의 라우트에서 `@exalabs/ai-sdk`

### 결과

2026-12-15 실행. [`integrations/vercel-ai-sdk/`](https://github.com/litkhai/notes-on-exa/tree/main/integrations/vercel-ai-sdk) 의 라우트(`@exalabs/ai-sdk` 2.1.0, `ai` 6.0.347, `@ai-sdk/anthropic` 3.0.148, `claude-opus-5-5`, `webSearch({numResults: 5})`)를 키와 토큰을 넣은 임시 Vercel 프로젝트에 배포해 부르고, 약 4분 뒤 지웠습니다(12초 뒤 주소가 404). 토큰 없는 호출은 401 이었습니다. 실습 02 와 같은 세 질문이 각각 검색 1회, 모델 단계 2회로 함수 안에서 4.1–6.1초(리전 `iad1`) 걸렸고 답도 같았습니다. 도구는 Exa 응답 전체를 돌려주므로 `costDollars`(검색당 $0.007)도 들어 있습니다. 패키지 소스를 읽어 보면 따로 지정하지 않을 때 `contents.text` 3,000자와 `livecrawl: "fallback"` 을 보냅니다. 문서는 신선도 기본값을 `maxAgeHours` 로 적고 있습니다

### 화면

<figure class="shot"><img src="{{ '/assets/shots/detail-vercel.png' | relative_url }}" alt="Vercel 의 AI SDK: 결과 파일을 그린 터미널 화면"><figcaption><code>scripts/render-detail-shots.py</code> 가 <code>integrations/results/04-vercel-ai-sdk.json</code> 에서 그린 화면. 숫자는 그대로입니다.</figcaption></figure>

### 더 새로운 AI SDK 버전

2027-01-02 에 같은 함수와 질문으로 다시 확인했습니다. 이번에는 배포하지 않고 로컬에서 돌렸습니다([결과](https://github.com/litkhai/notes-on-exa/blob/main/integrations/results/04-ai-sdk-recheck.json)).

| `ai` | `@ai-sdk/anthropic` | 답한 질문 | 검색 | Exa 비용 |
|---|---|---|---|---|
| 6.0.356 | 3.0.150 | 3개 중 3개 | 3회 | $0.021 |
| 7.1.23 | 4.0.129 | 3개 중 3개 | 3회 | $0.021 |

모든 답의 내용이 12월과 같았고, 질문마다 검색 1회와 모델 단계 2회가 걸렸습니다.

- **이 패키지에는 `ai` 6 을 쓰세요.** 최신판인 `@exalabs/ai-sdk` 2.1.0 은 `ai` `^6.0.0` 을 요구합니다. `ai` 7 과 함께 설치하면 `ERESOLVE` 로 멈춥니다.
- **7 버전도 강제로 설치하면 동작했습니다.** `npm install --legacy-peer-deps` 로 설치했습니다. Exa 가 지원한다고 밝힌 조합은 아니고, `generateText` 와 `webSearch` 만 시험했습니다. 실습 코드는 6 버전을 그대로 씁니다.

- **요청 기록에 클라이언트가 나옵니다.** 요청마다 출처가 붙습니다. 일반 HTTP 는 `API`, exa-js 는 `EXA-JS-SDK`(실습 06: 같은 질의와 비용의 SDK 행과 일반 행이 번갈아 있음), `@exalabs/ai-sdk` 는 `VERCEL-AI-SDK`(실습 04: 최저임금, Redis 질문)입니다. 실습 06 의 일반 `fetch` 호출은 같은 본문을 보냈는데도 `API` 만 붙어 있어, 이 표시는 요청 본문이 아니라 클라이언트를 따라갑니다.

<figure class="shot"><img src="{{ '/assets/shots/dashboard-requests.png' | relative_url }}" alt="요청 기록: 같은 질의가 출처 API 와 API·EXA-JS-SDK 로 번갈아 있는 행, 실습 04 질문의 VERCEL-AI-SDK 행, 모두 $0.0070"><figcaption>요청 기록: 나란히 있는 실습 06 의 SDK 호출과 일반 호출, AI SDK 를 거친 실습 04 의 호출. 이름, 이메일, 팀 ID, 키, 잔액은 가렸습니다.</figcaption></figure>

[← 연동 실습 전체]({{ '/integrations/' | relative_url }})

</div>

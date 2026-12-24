---
layout: default
title: "06 exa-js against plain HTTP"
permalink: /integrations/exa-js/
---

# 06 exa-js against plain HTTP

<div class="lang" data-lang="en" markdown="1">

## English

<div class="warn" markdown="1">
**Status: Run 2026-12-15**

- Part of the [Integrations]({{ '/integrations/' | relative_url }}) track.
- Exa doc: [SDK Quickstart](https://exa.ai/docs/sdks/quickstart.md)
- Code: [`integrations/exa-js/`](https://github.com/litkhai/notes-on-exa/tree/main/integrations/exa-js/)
- Result file: [`integrations/results/06-exa-js.json`](https://github.com/litkhai/notes-on-exa/blob/main/integrations/results/06-exa-js.json)
</div>

### What was run

The same requests through the TypeScript/JavaScript SDK and through `fetch`: what the SDK adds

### Results

Run 2026-12-24 with exa-js 2.31.0 on Node 26 (first run 2026-12-15 with 2.30.0; the bodies sent were identical) ([`integrations/exa-js/`](https://github.com/litkhai/notes-on-exa/tree/main/integrations/exa-js)). Each call went through a `fetch` hook that kept the body the SDK sent; the same body was then sent with plain `fetch`. Five cases (search three ways, `getContents`, `answer`): one HTTP request each, the same URLs and the same `costDollars` both ways (one five-result search came back in a different order), so the SDK changes nothing on the wire beyond what it puts in the body. What it puts there: `search(query)` with no options adds `contents.text.maxCharacters: 10000`, so ten results came back with 84,767 characters of page text for the same $0.007 as `contents: false`, which returned none; `answer` adds `stream: false, text: false, model: "exa"`. Headers: `content-type`, `x-api-key` and `User-Agent: exa-node 2.31.0`. Read from the package source: the 10,000 is `DEFAULT_MAX_CHARACTERS`, and the client takes a `fetch` option, which is what made the hook possible

### Screens

<figure class="shot"><img src="{{ '/assets/shots/detail-exa-js.png' | relative_url }}" alt="exa-js against plain HTTP: terminal rendering of the result file"><figcaption>Drawn by <code>scripts/render-detail-shots.py</code> from <code>integrations/results/06-exa-js.json</code>; numbers unchanged.</figcaption></figure>

- **Request history names the client.** Each request carries a source: `API` for plain HTTP, plus `EXA-JS-SDK` for exa-js (lab 06, whose SDK and plain rows alternate with the same query and cost) and `VERCEL-AI-SDK` for `@exalabs/ai-sdk` (lab 04, the Korean minimum-wage and Redis questions). Lab 06's plain `fetch` calls sent the same body and show only `API`, so the tag follows the client, not the request body.

<figure class="shot"><img src="{{ '/assets/shots/dashboard-requests.png' | relative_url }}" alt="Request History: rows of the same query alternating between source API and API plus EXA-JS-SDK, and rows with VERCEL-AI-SDK for the lab 04 questions, each $0.0070"><figcaption>Request history: lab 06's SDK and plain calls side by side, and lab 04's calls through the AI SDK. Name, email, team ID, key and balance hidden.</figcaption></figure>

- **exa-py has its own tag.** Lab 07's SDK calls show `API` plus `EXA-PY-SDK`, and their `urllib` repeats show only `API`. The Answer tab puts every client side by side: `EXA-PY-SDK` (lab 07), `EXA-JS-SDK` (lab 06), plain `API` and `PLAYGROUND`.

<figure class="shot"><img src="{{ '/assets/shots/dashboard-requests-answer-sources.png' | relative_url }}" alt="Request History, Answer tab: the Redis vector sets question from source API plus EXA-PY-SDK and from API alone, a playground question with source PLAYGROUND, and the same Redis question from API plus EXA-JS-SDK, each $0.0050 with 8 results"><figcaption>The Answer tab: one source per client, the playground included.</figcaption></figure>

[← All integration labs]({{ '/integrations/' | relative_url }})

</div>

<div class="lang" data-lang="ko" markdown="1">

## 한국어

<div class="warn" markdown="1">
**상태: 실행 2026-12-14**

- [Integrations]({{ '/integrations/' | relative_url }}) 트랙의 한 실습입니다.
- Exa 문서: [SDK Quickstart](https://exa.ai/docs/sdks/quickstart.md)
- 코드: [`integrations/exa-js/`](https://github.com/litkhai/notes-on-exa/tree/main/integrations/exa-js/)
- 결과 파일: [`integrations/results/06-exa-js.json`](https://github.com/litkhai/notes-on-exa/blob/main/integrations/results/06-exa-js.json)
</div>

### 무엇을 돌렸나

같은 요청을 TypeScript/JavaScript SDK 와 `fetch` 로: SDK 가 덧붙이는 것

### 결과

2026-12-24, Node 26 에서 exa-js 2.31.0 으로 실행(첫 실행은 2026-12-15, 2.30.0. 보낸 본문은 똑같았음)([`integrations/exa-js/`](https://github.com/litkhai/notes-on-exa/tree/main/integrations/exa-js)). 호출마다 SDK 가 보낸 본문을 `fetch` 훅으로 남기고, 같은 본문을 일반 `fetch` 로 다시 보냈습니다. 다섯 경우(search 세 가지, `getContents`, `answer`) 모두 HTTP 요청 1회였고, 두 쪽의 URL 과 `costDollars` 가 같았습니다(결과 5개짜리 검색 하나는 순서만 달랐음). 즉 SDK 는 본문에 넣는 것 말고는 바꾸는 게 없습니다. 넣는 것: 옵션 없는 `search(query)` 는 `contents.text.maxCharacters: 10000` 을 덧붙여, 결과 10개에 페이지 본문 84,767자가 왔고 비용은 본문이 없는 `contents: false` 와 같은 $0.007 였습니다. `answer` 는 `stream: false, text: false, model: "exa"` 를 덧붙입니다. 헤더는 `content-type`, `x-api-key`, `User-Agent: exa-node 2.31.0`. 패키지 소스에서 확인: 10,000 은 `DEFAULT_MAX_CHARACTERS` 이고, 클라이언트가 `fetch` 옵션을 받아서 훅을 걸 수 있었습니다

### 화면

<figure class="shot"><img src="{{ '/assets/shots/detail-exa-js.png' | relative_url }}" alt="exa-js 대 일반 HTTP: 결과 파일을 그린 터미널 화면"><figcaption><code>scripts/render-detail-shots.py</code> 가 <code>integrations/results/06-exa-js.json</code> 에서 그린 화면. 숫자는 그대로입니다.</figcaption></figure>

- **요청 기록에 클라이언트가 나옵니다.** 요청마다 출처가 붙습니다. 일반 HTTP 는 `API`, exa-js 는 `EXA-JS-SDK`(실습 06: 같은 질의와 비용의 SDK 행과 일반 행이 번갈아 있음), `@exalabs/ai-sdk` 는 `VERCEL-AI-SDK`(실습 04: 최저임금, Redis 질문)입니다. 실습 06 의 일반 `fetch` 호출은 같은 본문을 보냈는데도 `API` 만 붙어 있어, 이 표시는 요청 본문이 아니라 클라이언트를 따라갑니다.

<figure class="shot"><img src="{{ '/assets/shots/dashboard-requests.png' | relative_url }}" alt="요청 기록: 같은 질의가 출처 API 와 API·EXA-JS-SDK 로 번갈아 있는 행, 실습 04 질문의 VERCEL-AI-SDK 행, 모두 $0.0070"><figcaption>요청 기록: 나란히 있는 실습 06 의 SDK 호출과 일반 호출, AI SDK 를 거친 실습 04 의 호출. 이름, 이메일, 팀 ID, 키, 잔액은 가렸습니다.</figcaption></figure>

- **exa-py 에도 태그가 있습니다.** 실습 07 의 SDK 호출은 `API` 와 `EXA-PY-SDK` 가, `urllib` 로 다시 보낸 호출은 `API` 만 붙습니다. Answer 탭에서는 모든 클라이언트가 나란히 보입니다: `EXA-PY-SDK`(실습 07), `EXA-JS-SDK`(실습 06), 일반 `API`, `PLAYGROUND`.

<figure class="shot"><img src="{{ '/assets/shots/dashboard-requests-answer-sources.png' | relative_url }}" alt="요청 기록 Answer 탭: 출처가 API·EXA-PY-SDK 인 행과 API 만인 행의 Redis vector sets 질문, 출처 PLAYGROUND 인 놀이터 질문, API·EXA-JS-SDK 인 같은 Redis 질문, 모두 $0.0050, 결과 8"><figcaption>Answer 탭: 클라이언트마다 출처 하나, 놀이터도 포함.</figcaption></figure>

[← 연동 실습 전체]({{ '/integrations/' | relative_url }})

</div>

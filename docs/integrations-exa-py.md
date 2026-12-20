---
layout: default
title: "07 exa-py against plain HTTP"
permalink: /integrations/exa-py/
---

# 07 exa-py against plain HTTP

<div class="lang" data-lang="en" markdown="1">

## English

<div class="warn" markdown="1">
**Status: Run 2026-12-15**

- Part of the [Integrations]({{ '/integrations/' | relative_url }}) track.
- Exa doc: [SDK Quickstart](https://exa.ai/docs/sdks/quickstart.md)
- Code: [`integrations/exa-py/`](https://github.com/litkhai/notes-on-exa/tree/main/integrations/exa-py/)
- Result file: [`integrations/results/07-exa-py.json`](https://github.com/litkhai/notes-on-exa/blob/main/integrations/results/07-exa-py.json)
</div>

### What was run

The same five requests through the Python SDK and through `urllib`

### Results

Run 2026-12-15 with exa-py 2.30.0 on Python 3.15 ([`integrations/exa-py/`](https://github.com/litkhai/notes-on-exa/tree/main/integrations/exa-py)), the five requests of lab 06, each sent through the SDK, which a spy on `requests.post` recorded, then again with `urllib`. exa-py sent the same bodies as exa-js 2.30.0, including the default `contents.text.maxCharacters: 10000` on search, except for `answer`, where it left out `"model": "exa"`; the answer still came back with 8 citations. Every SDK request matched its plain repeat in URLs, characters and cost. One HTTP call per method, User-Agent `exa-py/2.30.0`. The SDK returns objects (`SearchResponse`, `AnswerResponse`) with snake_case fields such as `cost_dollars`

### Screens

<figure class="shot"><img src="{{ '/assets/shots/detail-exa-py.png' | relative_url }}" alt="exa-py against plain HTTP: terminal rendering of the result file"><figcaption>Drawn by <code>scripts/render-detail-shots.py</code> from <code>integrations/results/07-exa-py.json</code>; numbers unchanged.</figcaption></figure>

- **exa-py has its own tag.** Lab 07's SDK calls show `API` plus `EXA-PY-SDK`, and their `urllib` repeats show only `API`. The Answer tab puts every client side by side: `EXA-PY-SDK` (lab 07), `EXA-JS-SDK` (lab 06), plain `API` and `PLAYGROUND`.

<figure class="shot"><img src="{{ '/assets/shots/dashboard-requests-answer-sources.png' | relative_url }}" alt="Request History, Answer tab: the Redis vector sets question from source API plus EXA-PY-SDK and from API alone, a playground question with source PLAYGROUND, and the same Redis question from API plus EXA-JS-SDK, each $0.0050 with 8 results"><figcaption>The Answer tab: one source per client, the playground included.</figcaption></figure>

[← All integration labs]({{ '/integrations/' | relative_url }})

</div>

<div class="lang" data-lang="ko" markdown="1">

## 한국어

<div class="warn" markdown="1">
**상태: 실행 2026-12-15**

- [Integrations]({{ '/integrations/' | relative_url }}) 트랙의 한 실습입니다.
- Exa 문서: [SDK Quickstart](https://exa.ai/docs/sdks/quickstart.md)
- 코드: [`integrations/exa-py/`](https://github.com/litkhai/notes-on-exa/tree/main/integrations/exa-py/)
- 결과 파일: [`integrations/results/07-exa-py.json`](https://github.com/litkhai/notes-on-exa/blob/main/integrations/results/07-exa-py.json)
</div>

### 무엇을 돌렸나

같은 요청 다섯 가지를 Python SDK 와 `urllib` 로

### 결과

2026-12-15, Python 3.15 에서 exa-py 2.30.0 으로 실행([`integrations/exa-py/`](https://github.com/litkhai/notes-on-exa/tree/main/integrations/exa-py)). 실습 06 의 요청 다섯 가지를 SDK 로 보내 `requests.post` 스파이로 기록하고, `urllib` 로 다시 보냈습니다. exa-py 는 exa-js 2.30.0 과 같은 본문을 보냈고, 검색의 기본값 `contents.text.maxCharacters: 10000` 도 같았습니다. 다른 점은 `answer` 하나로, `"model": "exa"` 를 빼고 보냈지만 답은 똑같이 인용 8개와 함께 왔습니다. SDK 요청마다 일반 요청과 URL, 글자 수, 비용이 같았습니다. 메서드당 HTTP 호출 1회, User-Agent `exa-py/2.30.0`. SDK 는 `cost_dollars` 처럼 snake_case 필드를 가진 객체(`SearchResponse`, `AnswerResponse`)를 돌려줍니다

### 화면

<figure class="shot"><img src="{{ '/assets/shots/detail-exa-py.png' | relative_url }}" alt="exa-py 대 일반 HTTP: 결과 파일을 그린 터미널 화면"><figcaption><code>scripts/render-detail-shots.py</code> 가 <code>integrations/results/07-exa-py.json</code> 에서 그린 화면. 숫자는 그대로입니다.</figcaption></figure>

- **exa-py 에도 태그가 있습니다.** 실습 07 의 SDK 호출은 `API` 와 `EXA-PY-SDK` 가, `urllib` 로 다시 보낸 호출은 `API` 만 붙습니다. Answer 탭에서는 모든 클라이언트가 나란히 보입니다: `EXA-PY-SDK`(실습 07), `EXA-JS-SDK`(실습 06), 일반 `API`, `PLAYGROUND`.

<figure class="shot"><img src="{{ '/assets/shots/dashboard-requests-answer-sources.png' | relative_url }}" alt="요청 기록 Answer 탭: 출처가 API·EXA-PY-SDK 인 행과 API 만인 행의 Redis vector sets 질문, 출처 PLAYGROUND 인 놀이터 질문, API·EXA-JS-SDK 인 같은 Redis 질문, 모두 $0.0050, 결과 8"><figcaption>Answer 탭: 클라이언트마다 출처 하나, 놀이터도 포함.</figcaption></figure>

[← 연동 실습 전체]({{ '/integrations/' | relative_url }})

</div>

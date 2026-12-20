---
layout: default
title: "14 Search and fetch tools for assistants"
permalink: /integrations/assistant-tools/
---

# 14 Search and fetch tools for assistants

<div class="lang" data-lang="en" markdown="1">

## English

<div class="warn" markdown="1">
**Status: Run 2026-12-20**

- Part of the [Integrations]({{ '/integrations/' | relative_url }}) track.
- Exa doc: [Search and fetch tools for assistants](https://exa.ai/docs/integrations/tool-calling/assistant-tools.md)
- Code: [`integrations/agent-frameworks/`](https://github.com/litkhai/notes-on-exa/tree/main/integrations/agent-frameworks/)
- Result file: [`integrations/results/14-assistant-tools.json`](https://github.com/litkhai/notes-on-exa/blob/main/integrations/results/14-assistant-tools.json)
</div>

### What was run

The guide's two tools written by hand and given to Claude Opus 5.5 through the anthropic SDK (effort `medium`, up to 8 turns), with the guide's grounding rules as the system prompt:

- `web_search(query, objective, include_domains)`: `/search` with `type: auto` and highlights; if a domain filter returns nothing, retried once without it.
- `web_fetch(urls, need_current)`: `/contents` with `text.maxCharacters` 15000, plus `maxAgeHours: 0` when the page must be current; reads `statuses`, turns each error tag into the guide's message, and marks pages that were not freshly crawled.

Two questions that exercise the guide's cases: a price that must be current, and a URL that does not exist.

### Results

Run 2026-12-20, anthropic 2.23.0, Python 3.15.2. Exa $0.015 (two searches, one fetch at $0.001, one failed fetch at $0); Claude 6 requests, 17,823 input and 1,247 output tokens, $0.096.

- **Current price.** Claude fetched the Raspberry Pi 5 product page with `need_current`, so `maxAgeHours: 0`; the page came back crawled, with no price on it. It then searched raspberrypi.com and answered $175 from the April 2026 product brief, noting that the October and November 2026 increases covered only the 2GB and 16GB models, and that resellers' prices may differ.
- **Missing page.** The fetch came back with status `error` and tag `CRAWL_NOT_FOUND`, cost $0. Following the guide's message, Claude said it could not summarise the page, did not guess its content, and searched clickhouse.com for the nearest real page.

### Screens

<figure class="shot"><img src="{{ '/assets/shots/detail-assistant-tools.png' | relative_url }}" alt="Search and fetch tools: terminal rendering of the result file, each question with its tool calls, results and answer"><figcaption>Drawn by <code>scripts/render-detail-shots.py</code> from <code>integrations/results/14-assistant-tools.json</code>; numbers unchanged.</figcaption></figure>

<figure class="shot"><img src="{{ '/assets/shots/dashboard-requests-lab11-15.webp' | relative_url }}" alt="Request History, Search tab: two n8n rows of the ClickHouse UPDATE question at $0.0070 with 3 results and source API plus N8N, then lab 14's two searches with source API only, lab 13's search with API plus EXA-PY-SDK, lab 12's with API plus AG2, and lab 13's three earlier searches with API plus EXA-PY-SDK"><figcaption>Labs 11 to 15 in request history: n8n and AG2 have their own tag, Pydantic AI and CrewAI show up as exa-py, a hand-written tool shows only API.</figcaption></figure>

- **A hand-written tool has no tag.** Its searches show only `API`.

[← All integration labs]({{ '/integrations/' | relative_url }})

</div>

<div class="lang" data-lang="ko" markdown="1">

## 한국어

<div class="warn" markdown="1">
**상태: 실행 2026-12-20**

- [Integrations]({{ '/integrations/' | relative_url }}) 트랙의 한 실습입니다.
- Exa 문서: [Search and fetch tools for assistants](https://exa.ai/docs/integrations/tool-calling/assistant-tools.md)
- 코드: [`integrations/agent-frameworks/`](https://github.com/litkhai/notes-on-exa/tree/main/integrations/agent-frameworks/)
- 결과 파일: [`integrations/results/14-assistant-tools.json`](https://github.com/litkhai/notes-on-exa/blob/main/integrations/results/14-assistant-tools.json)
</div>

### 무엇을 돌렸나

가이드의 도구 두 개를 직접 써서 anthropic SDK 로 Claude Opus 5.5 에 주고(effort `medium`, 최대 8턴), 가이드의 근거 규칙을 시스템 프롬프트로 넣었습니다.

- `web_search(query, objective, include_domains)`: `type: auto` 와 하이라이트로 `/search`. 도메인 필터에서 결과가 없으면 필터 없이 한 번 더.
- `web_fetch(urls, need_current)`: `text.maxCharacters` 15000 으로 `/contents`, 최신이어야 하면 `maxAgeHours: 0` 추가. `statuses` 를 읽어 오류 태그마다 가이드의 메시지로 바꾸고, 새로 크롤링하지 않은 페이지는 표시합니다.

가이드가 다루는 경우를 건드리는 질문 두 개: 최신이어야 하는 가격, 존재하지 않는 URL.

### 결과

2026-12-20 실행, anthropic 2.23.0, Python 3.15.2. Exa $0.015(검색 2회, 페치 1회 $0.001, 실패한 페치 1회 $0). Claude 요청 6회, 입력 17,823, 출력 1,247 토큰, $0.096.

- **최신 가격.** Claude 는 `need_current` 로 Raspberry Pi 5 제품 페이지를 가져왔고(`maxAgeHours: 0`), 페이지는 새로 크롤링되어 왔지만 가격이 없었습니다. 이어서 raspberrypi.com 을 검색해 2026년 4월 제품 브리프의 $175 를 답했고, 2026년 10월과 11월 인상은 2GB 와 16GB 모델만 해당하며 리셀러 가격은 다를 수 있다고 덧붙였습니다.
- **없는 페이지.** 페치는 상태 `error`, 태그 `CRAWL_NOT_FOUND`, 비용 $0 으로 돌아왔습니다. 가이드의 메시지대로 Claude 는 요약할 수 없다고 말하고 내용을 추측하지 않았으며, clickhouse.com 에서 가장 가까운 실제 페이지를 찾았습니다.

### 화면

<figure class="shot"><img src="{{ '/assets/shots/detail-assistant-tools.png' | relative_url }}" alt="검색·페치 도구: 결과 파일을 그린 터미널 화면, 질문마다 도구 호출, 결과, 답"><figcaption><code>scripts/render-detail-shots.py</code> 가 <code>integrations/results/14-assistant-tools.json</code> 에서 그린 화면. 숫자는 그대로입니다.</figcaption></figure>

<figure class="shot"><img src="{{ '/assets/shots/dashboard-requests-lab11-15.webp' | relative_url }}" alt="요청 기록 Search 탭: ClickHouse UPDATE 질문의 n8n 2행($0.0070, 결과 3, 출처 API·N8N), 이어서 출처가 API 뿐인 실습 14 의 검색 2회, API·EXA-PY-SDK 인 실습 13 검색, API·AG2 인 실습 12 검색, API·EXA-PY-SDK 인 실습 13 의 앞선 검색 3회"><figcaption>요청 기록의 실습 11 ~ 15: n8n 과 AG2 는 자기 태그가 있고, Pydantic AI 와 CrewAI 는 exa-py 로, 직접 쓴 도구는 API 로만 보입니다.</figcaption></figure>

- **직접 쓴 도구는 태그가 없습니다.** 검색이 `API` 로만 보입니다.

[← 연동 실습 전체]({{ '/integrations/' | relative_url }})

</div>

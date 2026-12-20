---
layout: default
title: "02 Claude tool use with Exa"
permalink: /integrations/claude-tool-use/
---

# 02 Claude tool use with Exa

<div class="lang" data-lang="en" markdown="1">

## English

<div class="warn" markdown="1">
**Status: Run 2026-12-14**

- Part of the [Integrations]({{ '/integrations/' | relative_url }}) track.
- Exa doc: [Anthropic tool calling](https://exa.ai/docs/integrations/tool-calling/anthropic.md)
- Code: [`integrations/labs.py`](https://github.com/litkhai/notes-on-exa/blob/main/integrations/labs.py), [`scripts/claude_exa.py`](https://github.com/litkhai/notes-on-exa/blob/main/scripts/claude_exa.py)
- Result file: [`integrations/results/02-claude-tool-use.json`](https://github.com/litkhai/notes-on-exa/blob/main/integrations/results/02-claude-tool-use.json)
</div>

### What it is

| Way in | What it is | Key needed |
|---|---|---|
| Client tool | A `search(query)` tool you define; your code calls Exa and returns results to the model | Yes |

### What was run

A client-tool loop: tool definition, search, second turn, citations

### Results

`claude-opus-5-5` at effort `medium` through the Anthropic Python SDK's tool runner ([`scripts/claude_exa.py`](https://github.com/litkhai/notes-on-exa/blob/main/scripts/claude_exa.py)), one `web_search` tool that calls Exa `/search` (`auto`, 5 results, highlights). Three questions (ClickHouse `index_granularity`, Redis vector sets, Korea's 2026 minimum wage in Korean): each took one search and two model turns, 4.1–6.2 s end to end, and cited the URLs it used. Answers: 8192 rows; Redis 8.0; 10,320 won an hour, citing the labour ministry. Per question: $0.007 of Exa search and $0.019–$0.025 of model tokens (3,200–4,600 in, about 300 out)

### Screens

<figure class="shot"><img src="{{ '/assets/shots/detail-tool-use.png' | relative_url }}" alt="Claude tool use with Exa: terminal rendering of the result file"><figcaption>Drawn by <code>scripts/render-detail-shots.py</code> from <code>integrations/results/02-claude-tool-use.json</code>; numbers unchanged.</figcaption></figure>

[← All integration labs]({{ '/integrations/' | relative_url }})

</div>

<div class="lang" data-lang="ko" markdown="1">

## 한국어

<div class="warn" markdown="1">
**상태: 실행 2026-12-14**

- [Integrations]({{ '/integrations/' | relative_url }}) 트랙의 한 실습입니다.
- Exa 문서: [Anthropic tool calling](https://exa.ai/docs/integrations/tool-calling/anthropic.md)
- 코드: [`integrations/labs.py`](https://github.com/litkhai/notes-on-exa/blob/main/integrations/labs.py), [`scripts/claude_exa.py`](https://github.com/litkhai/notes-on-exa/blob/main/scripts/claude_exa.py)
- 결과 파일: [`integrations/results/02-claude-tool-use.json`](https://github.com/litkhai/notes-on-exa/blob/main/integrations/results/02-claude-tool-use.json)
</div>

### 무엇인가

| 방식 | 무엇인가 | 키 |
|---|---|---|
| 클라이언트 도구 | 직접 정의한 `search(query)` 도구. 내 코드가 Exa 를 부르고 결과를 모델에 돌려준다 | 예 |

### 무엇을 돌렸나

클라이언트 도구 루프: 도구 정의, 검색, 두 번째 턴, 인용

### 결과

Anthropic Python SDK 의 tool runner 로 `claude-opus-5-5`, effort `medium`([`scripts/claude_exa.py`](https://github.com/litkhai/notes-on-exa/blob/main/scripts/claude_exa.py)). Exa `/search`(`auto`, 결과 5개, highlights)를 부르는 `web_search` 도구 하나. 질문 세 개(ClickHouse `index_granularity`, Redis vector sets, 한국어로 2026년 최저임금): 모두 검색 1회, 모델 턴 2회, 전체 4.1–6.2초였고 쓴 URL 을 인용했습니다. 답: 8192행, Redis 8.0, 시간당 10,320원(고용노동부 인용). 질문당 Exa 검색 $0.007, 모델 토큰 $0.019–$0.025(입력 3,200–4,600, 출력 약 300)

### 화면

<figure class="shot"><img src="{{ '/assets/shots/detail-tool-use.png' | relative_url }}" alt="Exa 를 쓰는 Claude tool use: 결과 파일을 그린 터미널 화면"><figcaption><code>scripts/render-detail-shots.py</code> 가 <code>integrations/results/02-claude-tool-use.json</code> 에서 그린 화면. 숫자는 그대로입니다.</figcaption></figure>

[← 연동 실습 전체]({{ '/integrations/' | relative_url }})

</div>

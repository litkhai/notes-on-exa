---
layout: default
title: "12 AG2"
permalink: /integrations/ag2/
---

# 12 AG2

<div class="lang" data-lang="en" markdown="1">

## English

<div class="warn" markdown="1">
**Status: Run 2026-12-20**

- Part of the [Integrations]({{ '/integrations/' | relative_url }}) track.
- Exa doc: [AG2](https://exa.ai/docs/integrations/ag2.md)
- Code: [`integrations/agent-frameworks/`](https://github.com/litkhai/notes-on-exa/tree/main/integrations/agent-frameworks/)
- Result file: [`integrations/results/12-ag2.json`](https://github.com/litkhai/notes-on-exa/blob/main/integrations/results/12-ag2.json)
</div>

### What was run

The page's example: `Agent(config=AnthropicConfig(...), tools=[ExaToolkit()])` and `agent.ask`, with Claude Opus 5.5; the same question in all three: which ClickHouse release added lightweight `UPDATE` statements, and when.

`integrations/agent-frameworks/lab.py` patches `requests`, `httpx` and `httpx2` (anthropic 2.23.0 sends through `httpx2`) and records every call to `api.exa.ai` and `api.anthropic.com`: body, status, `costDollars` and token usage. Claude cost is token usage at Claude Opus 5.5 list prices (input $4, 5-minute cache write $5, cache read $0.20, output $20 per million tokens; [pricing page](https://platform.claude.com/docs/en/about-claude/pricing), read 2026-12-20). The Claude cost is not in the Exa ledger.

### Results

Run 2026-12-20, ag2 1.4.4, exa-py 2.31.0, Python 3.15.2.

- **One search**, $0.007. `ExaToolkit` asked for `contents.text.maxCharacters` 10000 and sent no `numResults`, so the default of 10 results came back with up to 10,000 characters each.
- **Two calls to Anthropic**, not streamed, no temperature. The second wrote 33,441 tokens to the 5-minute cache: the full page texts went back to the model as the tool result. 34,253 cache-write tokens in all, 812 read, 330 output: **$0.178**, the most of the three frameworks for the same answer.
- **Answer**: 25.7, July 24, 2025 from the changelog, and the blog post on August 8, 2025. 5.7 s.

### Screens

<figure class="shot"><img src="{{ '/assets/shots/detail-agentfw-ag2.png' | relative_url }}" alt="AG2: terminal rendering of the result file, every HTTP call to Exa and Anthropic in order"><figcaption>Drawn by <code>scripts/render-detail-shots.py</code> from <code>integrations/results/12-ag2.json</code>; numbers unchanged.</figcaption></figure>

<figure class="shot"><img src="{{ '/assets/shots/dashboard-requests-lab11-15.webp' | relative_url }}" alt="Request History, Search tab: two n8n rows of the ClickHouse UPDATE question at $0.0070 with 3 results and source API plus N8N, then lab 14's two searches with source API only, lab 13's search with API plus EXA-PY-SDK, lab 12's with API plus AG2, and lab 13's three earlier searches with API plus EXA-PY-SDK"><figcaption>Labs 11 to 15 in request history: n8n and AG2 have their own tag, Pydantic AI and CrewAI show up as exa-py, a hand-written tool shows only API.</figcaption></figure>

- **AG2 has its own tag.** Its search shows `AG2` next to `API` in request history.

[← All integration labs]({{ '/integrations/' | relative_url }})

</div>

<div class="lang" data-lang="ko" markdown="1">

## 한국어

<div class="warn" markdown="1">
**상태: 실행 2026-12-20**

- [Integrations]({{ '/integrations/' | relative_url }}) 트랙의 한 실습입니다.
- Exa 문서: [AG2](https://exa.ai/docs/integrations/ag2.md)
- 코드: [`integrations/agent-frameworks/`](https://github.com/litkhai/notes-on-exa/tree/main/integrations/agent-frameworks/)
- 결과 파일: [`integrations/results/12-ag2.json`](https://github.com/litkhai/notes-on-exa/blob/main/integrations/results/12-ag2.json)
</div>

### 무엇을 돌렸나

페이지 예제 그대로: `Agent(config=AnthropicConfig(...), tools=[ExaToolkit()])` 와 `agent.ask`, 모델은 Claude Opus 5.5. 세 실습 모두 같은 질문: ClickHouse 의 어느 릴리스가 가벼운 `UPDATE` 문을 추가했고 언제 나왔나.

`integrations/agent-frameworks/lab.py` 가 `requests`, `httpx`, `httpx2`(anthropic 2.23.0 은 `httpx2` 로 보냅니다)를 가로채 `api.exa.ai` 와 `api.anthropic.com` 으로 간 모든 호출의 본문, 상태, `costDollars`, 토큰 사용량을 기록합니다. Claude 비용은 토큰 사용량에 Claude Opus 5.5 정가(백만 토큰당 입력 $4, 5분 캐시 쓰기 $5, 캐시 읽기 $0.20, 출력 $20; [가격 페이지](https://platform.claude.com/docs/en/about-claude/pricing), 2026-12-20 확인)를 곱한 값이며, Exa 장부에는 들어가지 않습니다.

### 결과

2026-12-20 실행, ag2 1.4.4, exa-py 2.31.0, Python 3.15.2.

- **검색 1회**, $0.007. `ExaToolkit` 은 `contents.text.maxCharacters` 10000 을 요청하고 `numResults` 는 보내지 않아, 기본값 10개 결과가 각각 최대 10,000자씩 왔습니다.
- **Anthropic 호출 2회**, 스트리밍 없이, temperature 없이. 두 번째 호출이 5분 캐시에 33,441 토큰을 썼습니다. 페이지 본문 전체가 도구 결과로 모델에 돌아갔기 때문입니다. 캐시 쓰기 합계 34,253, 읽기 812, 출력 330 토큰: **$0.178**, 같은 답에 세 프레임워크 중 가장 많습니다.
- **답**: 변경 기록 기준 25.7, 2025-07-24, 블로그 글은 2025-08-08. 5.7초.

### 화면

<figure class="shot"><img src="{{ '/assets/shots/detail-agentfw-ag2.png' | relative_url }}" alt="AG2: 결과 파일을 그린 터미널 화면, Exa 와 Anthropic 으로 간 HTTP 호출을 순서대로"><figcaption><code>scripts/render-detail-shots.py</code> 가 <code>integrations/results/12-ag2.json</code> 에서 그린 화면. 숫자는 그대로입니다.</figcaption></figure>

<figure class="shot"><img src="{{ '/assets/shots/dashboard-requests-lab11-15.webp' | relative_url }}" alt="요청 기록 Search 탭: ClickHouse UPDATE 질문의 n8n 2행($0.0070, 결과 3, 출처 API·N8N), 이어서 출처가 API 뿐인 실습 14 의 검색 2회, API·EXA-PY-SDK 인 실습 13 검색, API·AG2 인 실습 12 검색, API·EXA-PY-SDK 인 실습 13 의 앞선 검색 3회"><figcaption>요청 기록의 실습 11 ~ 15: n8n 과 AG2 는 자기 태그가 있고, Pydantic AI 와 CrewAI 는 exa-py 로, 직접 쓴 도구는 API 로만 보입니다.</figcaption></figure>

- **AG2 는 자기 태그가 있습니다.** 요청 기록에서 검색 옆에 `API` 와 함께 `AG2` 가 붙습니다.

[← 연동 실습 전체]({{ '/integrations/' | relative_url }})

</div>

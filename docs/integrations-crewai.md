---
layout: default
title: "11 CrewAI"
permalink: /integrations/crewai/
---

# 11 CrewAI

<div class="lang" data-lang="en" markdown="1">

## English

<div class="warn" markdown="1">
**Status: Run 2026-12-20**

- Part of the [Integrations]({{ '/integrations/' | relative_url }}) track.
- Exa doc: [CrewAI](https://exa.ai/docs/integrations/crewai.md)
- Code: [`integrations/agent-frameworks/`](https://github.com/litkhai/notes-on-exa/tree/main/integrations/agent-frameworks/)
- Result file: [`integrations/results/11-crewai.json`](https://github.com/litkhai/notes-on-exa/blob/main/integrations/results/11-crewai.json)
</div>

### What was run

The page's custom Exa tool in one CrewAI agent and one task, with Claude Opus 5.5 as the model; the same question in all three: which ClickHouse release added lightweight `UPDATE` statements, and when.

`integrations/agent-frameworks/lab.py` patches `requests`, `httpx` and `httpx2` (anthropic 2.23.0 sends through `httpx2`) and records every call to `api.exa.ai` and `api.anthropic.com`: body, status, `costDollars` and token usage. Claude cost is token usage at Claude Opus 5.5 list prices (input $4, 5-minute cache write $5, cache read $0.20, output $20 per million tokens; [pricing page](https://platform.claude.com/docs/en/about-claude/pricing), read 2026-12-20). The Claude cost is not in the Exa ledger.

### Results

Run 2026-12-20, crewai 1.15.54, crewai-tools 1.15.54, exa-py 2.31.0, Python 3.12.16 (on 3.15 the install failed: tiktoken has no wheel and did not build).

- **The page's import is broken.** `from crewai_tools import tool` raises `ImportError` in crewai-tools 1.15.54; the decorator is `from crewai.tools import tool`. The page's `memory=True` was left out because it needs an embeddings provider.
- **One search**, `numResults` 10 with highlights, as the page's tool sets it: $0.007.
- **Five calls to Anthropic**: two `/v1/messages` and three `/v1/messages/count_tokens`, which CrewAI sends on its own. 5,478 input tokens, 531 written to and 531 read from the cache, 401 output: $0.033.
- **Answer**: 25.7, July 24, 2025, from the GitHub changelog, with the release blog as a second link. 12.8 s.

### Screens

<figure class="shot"><img src="{{ '/assets/shots/detail-agentfw-crewai.png' | relative_url }}" alt="CrewAI: terminal rendering of the result file, every HTTP call to Exa and Anthropic in order"><figcaption>Drawn by <code>scripts/render-detail-shots.py</code> from <code>integrations/results/11-crewai.json</code>; numbers unchanged.</figcaption></figure>

<figure class="shot"><img src="{{ '/assets/shots/dashboard-requests-lab11-15.webp' | relative_url }}" alt="Request History, Search tab: two n8n rows of the ClickHouse UPDATE question at $0.0070 with 3 results and source API plus N8N, then lab 14's two searches with source API only, lab 13's search with API plus EXA-PY-SDK, lab 12's with API plus AG2, and lab 13's three earlier searches with API plus EXA-PY-SDK"><figcaption>Labs 11 to 15 in request history: n8n and AG2 have their own tag, Pydantic AI and CrewAI show up as exa-py, a hand-written tool shows only API.</figcaption></figure>

- **CrewAI has no tag.** Its search shows `EXA-PY-SDK`, because the page's tool calls exa-py directly.

[← All integration labs]({{ '/integrations/' | relative_url }})

</div>

<div class="lang" data-lang="ko" markdown="1">

## 한국어

<div class="warn" markdown="1">
**상태: 실행 2026-12-20**

- [Integrations]({{ '/integrations/' | relative_url }}) 트랙의 한 실습입니다.
- Exa 문서: [CrewAI](https://exa.ai/docs/integrations/crewai.md)
- 코드: [`integrations/agent-frameworks/`](https://github.com/litkhai/notes-on-exa/tree/main/integrations/agent-frameworks/)
- 결과 파일: [`integrations/results/11-crewai.json`](https://github.com/litkhai/notes-on-exa/blob/main/integrations/results/11-crewai.json)
</div>

### 무엇을 돌렸나

페이지의 Exa 도구를 CrewAI 에이전트 하나, 태스크 하나에 넣고 모델은 Claude Opus 5.5. 세 실습 모두 같은 질문: ClickHouse 의 어느 릴리스가 가벼운 `UPDATE` 문을 추가했고 언제 나왔나.

`integrations/agent-frameworks/lab.py` 가 `requests`, `httpx`, `httpx2`(anthropic 2.23.0 은 `httpx2` 로 보냅니다)를 가로채 `api.exa.ai` 와 `api.anthropic.com` 으로 간 모든 호출의 본문, 상태, `costDollars`, 토큰 사용량을 기록합니다. Claude 비용은 토큰 사용량에 Claude Opus 5.5 정가(백만 토큰당 입력 $4, 5분 캐시 쓰기 $5, 캐시 읽기 $0.20, 출력 $20; [가격 페이지](https://platform.claude.com/docs/en/about-claude/pricing), 2026-12-20 확인)를 곱한 값이며, Exa 장부에는 들어가지 않습니다.

### 결과

2026-12-20 실행, crewai 1.15.54, crewai-tools 1.15.54, exa-py 2.31.0, Python 3.12.16(3.15 에서는 tiktoken 휠이 없고 빌드도 실패해 설치되지 않았습니다).

- **페이지의 import 가 깨져 있습니다.** crewai-tools 1.15.54 에서 `from crewai_tools import tool` 은 `ImportError` 를 냅니다. 데코레이터는 `from crewai.tools import tool` 입니다. 페이지의 `memory=True` 는 임베딩 제공자가 필요해서 뺐습니다.
- **검색 1회**, 페이지 도구 설정대로 `numResults` 10 과 하이라이트: $0.007.
- **Anthropic 호출 5회**: `/v1/messages` 2회와 CrewAI 가 스스로 보내는 `/v1/messages/count_tokens` 3회. 입력 5,478, 캐시 쓰기 531, 캐시 읽기 531, 출력 401 토큰: $0.033.
- **답**: 25.7, 2025-07-24, GitHub 변경 기록 출처, 릴리스 블로그를 두 번째 링크로. 12.8초.

### 화면

<figure class="shot"><img src="{{ '/assets/shots/detail-agentfw-crewai.png' | relative_url }}" alt="CrewAI: 결과 파일을 그린 터미널 화면, Exa 와 Anthropic 으로 간 HTTP 호출을 순서대로"><figcaption><code>scripts/render-detail-shots.py</code> 가 <code>integrations/results/11-crewai.json</code> 에서 그린 화면. 숫자는 그대로입니다.</figcaption></figure>

<figure class="shot"><img src="{{ '/assets/shots/dashboard-requests-lab11-15.webp' | relative_url }}" alt="요청 기록 Search 탭: ClickHouse UPDATE 질문의 n8n 2행($0.0070, 결과 3, 출처 API·N8N), 이어서 출처가 API 뿐인 실습 14 의 검색 2회, API·EXA-PY-SDK 인 실습 13 검색, API·AG2 인 실습 12 검색, API·EXA-PY-SDK 인 실습 13 의 앞선 검색 3회"><figcaption>요청 기록의 실습 11 ~ 15: n8n 과 AG2 는 자기 태그가 있고, Pydantic AI 와 CrewAI 는 exa-py 로, 직접 쓴 도구는 API 로만 보입니다.</figcaption></figure>

- **CrewAI 는 태그가 없습니다.** 페이지의 도구가 exa-py 를 직접 부르므로 검색이 `EXA-PY-SDK` 로 보입니다.

[← 연동 실습 전체]({{ '/integrations/' | relative_url }})

</div>

---
layout: default
title: "13 Pydantic AI"
permalink: /integrations/pydantic-ai/
---

# 13 Pydantic AI

<div class="lang" data-lang="en" markdown="1">

## English

<div class="warn" markdown="1">
**Status: Run 2026-12-20**

- Part of the [Integrations]({{ '/integrations/' | relative_url }}) track.
- Exa doc: [Pydantic AI](https://exa.ai/docs/integrations/pydantic-ai.md)
- Code: [`integrations/agent-frameworks/`](https://github.com/litkhai/notes-on-exa/tree/main/integrations/agent-frameworks/)
- Result file: [`integrations/results/13-pydantic-ai.json`](https://github.com/litkhai/notes-on-exa/blob/main/integrations/results/13-pydantic-ai.json)
</div>

### What was run

The page's example: `Agent('anthropic:claude-opus-5-5', capabilities=[ExaSearch()])` and `run_sync`; the same question in all three: which ClickHouse release added lightweight `UPDATE` statements, and when.

`integrations/agent-frameworks/lab.py` patches `requests`, `httpx` and `httpx2` (anthropic 2.23.0 sends through `httpx2`) and records every call to `api.exa.ai` and `api.anthropic.com`: body, status, `costDollars` and token usage. Claude cost is token usage at Claude Opus 5.5 list prices (input $4, 5-minute cache write $5, cache read $0.20, output $20 per million tokens; [pricing page](https://platform.claude.com/docs/en/about-claude/pricing), read 2026-12-20). The Claude cost is not in the Exa ledger.

### Results

Run 2026-12-20, pydantic-ai-slim 2.83.0, pydantic-ai-harness 0.83.0, exa-py 2.31.0, Python 3.15.2. Run twice: the first run's spy patched `httpx` only and missed Claude's calls, which go through `httpx2`. Its Exa cost ($0.007) is in the ledger and its answer is kept in the result file under `first_run`.

- **Two searches** in the second run, `numResults` 5 with highlights: $0.014. Three searches over both runs, $0.021.
- **Three calls to Anthropic**, no caching: 17,600 input tokens, 645 output, $0.083.
- **Answer**: 25.7, July 24, 2025, and it said it could not open the changelog page to confirm the date. 9.3 s.

### Screens

<figure class="shot"><img src="{{ '/assets/shots/detail-agentfw-pydanticai.png' | relative_url }}" alt="Pydantic AI: terminal rendering of the result file, every HTTP call to Exa and Anthropic in order"><figcaption>Drawn by <code>scripts/render-detail-shots.py</code> from <code>integrations/results/13-pydantic-ai.json</code>; numbers unchanged.</figcaption></figure>

<figure class="shot"><img src="{{ '/assets/shots/dashboard-requests-lab11-15.webp' | relative_url }}" alt="Request History, Search tab: two n8n rows of the ClickHouse UPDATE question at $0.0070 with 3 results and source API plus N8N, then lab 14's two searches with source API only, lab 13's search with API plus EXA-PY-SDK, lab 12's with API plus AG2, and lab 13's three earlier searches with API plus EXA-PY-SDK"><figcaption>Labs 11 to 15 in request history: n8n and AG2 have their own tag, Pydantic AI and CrewAI show up as exa-py, a hand-written tool shows only API.</figcaption></figure>

- **Pydantic AI has no tag.** Its searches show `EXA-PY-SDK`.

[← All integration labs]({{ '/integrations/' | relative_url }})

</div>

<div class="lang" data-lang="ko" markdown="1">

## 한국어

<div class="warn" markdown="1">
**상태: 실행 2026-12-20**

- [Integrations]({{ '/integrations/' | relative_url }}) 트랙의 한 실습입니다.
- Exa 문서: [Pydantic AI](https://exa.ai/docs/integrations/pydantic-ai.md)
- 코드: [`integrations/agent-frameworks/`](https://github.com/litkhai/notes-on-exa/tree/main/integrations/agent-frameworks/)
- 결과 파일: [`integrations/results/13-pydantic-ai.json`](https://github.com/litkhai/notes-on-exa/blob/main/integrations/results/13-pydantic-ai.json)
</div>

### 무엇을 돌렸나

페이지 예제 그대로: `Agent('anthropic:claude-opus-5-5', capabilities=[ExaSearch()])` 와 `run_sync`. 세 실습 모두 같은 질문: ClickHouse 의 어느 릴리스가 가벼운 `UPDATE` 문을 추가했고 언제 나왔나.

`integrations/agent-frameworks/lab.py` 가 `requests`, `httpx`, `httpx2`(anthropic 2.23.0 은 `httpx2` 로 보냅니다)를 가로채 `api.exa.ai` 와 `api.anthropic.com` 으로 간 모든 호출의 본문, 상태, `costDollars`, 토큰 사용량을 기록합니다. Claude 비용은 토큰 사용량에 Claude Opus 5.5 정가(백만 토큰당 입력 $4, 5분 캐시 쓰기 $5, 캐시 읽기 $0.20, 출력 $20; [가격 페이지](https://platform.claude.com/docs/en/about-claude/pricing), 2026-12-20 확인)를 곱한 값이며, Exa 장부에는 들어가지 않습니다.

### 결과

2026-12-20 실행, pydantic-ai-slim 2.83.0, pydantic-ai-harness 0.83.0, exa-py 2.31.0, Python 3.15.2. 두 번 돌렸습니다. 첫 실행의 가로채기는 `httpx` 만 패치해 `httpx2` 로 가는 Claude 호출을 놓쳤습니다. 그 실행의 Exa 비용($0.007)은 장부에 있고, 답은 결과 파일의 `first_run` 에 남겼습니다.

- 두 번째 실행에서 **검색 2회**, `numResults` 5 와 하이라이트: $0.014. 두 실행 합계 검색 3회, $0.021.
- **Anthropic 호출 3회**, 캐시 없이: 입력 17,600, 출력 645 토큰, $0.083.
- **답**: 25.7, 2025-07-24. 날짜를 확인하려고 변경 기록 페이지를 열지 못했다고 스스로 밝혔습니다. 9.3초.

### 화면

<figure class="shot"><img src="{{ '/assets/shots/detail-agentfw-pydanticai.png' | relative_url }}" alt="Pydantic AI: 결과 파일을 그린 터미널 화면, Exa 와 Anthropic 으로 간 HTTP 호출을 순서대로"><figcaption><code>scripts/render-detail-shots.py</code> 가 <code>integrations/results/13-pydantic-ai.json</code> 에서 그린 화면. 숫자는 그대로입니다.</figcaption></figure>

<figure class="shot"><img src="{{ '/assets/shots/dashboard-requests-lab11-15.webp' | relative_url }}" alt="요청 기록 Search 탭: ClickHouse UPDATE 질문의 n8n 2행($0.0070, 결과 3, 출처 API·N8N), 이어서 출처가 API 뿐인 실습 14 의 검색 2회, API·EXA-PY-SDK 인 실습 13 검색, API·AG2 인 실습 12 검색, API·EXA-PY-SDK 인 실습 13 의 앞선 검색 3회"><figcaption>요청 기록의 실습 11 ~ 15: n8n 과 AG2 는 자기 태그가 있고, Pydantic AI 와 CrewAI 는 exa-py 로, 직접 쓴 도구는 API 로만 보입니다.</figcaption></figure>

- **Pydantic AI 는 태그가 없습니다.** 검색이 `EXA-PY-SDK` 로 보입니다.

[← 연동 실습 전체]({{ '/integrations/' | relative_url }})

</div>

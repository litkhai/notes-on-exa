---
layout: default
title: "01 Exa MCP in Claude Code"
permalink: /integrations/exa-mcp/
---

# 01 Exa MCP in Claude Code

<div class="lang" data-lang="en" markdown="1">

## English

<div class="warn" markdown="1">
**Status: Run 2026-12-14**

- Part of the [Integrations]({{ '/integrations/' | relative_url }}) track.
- Exa doc: [Exa in Claude Code](https://exa.ai/docs/integrations/claude-web-desktop.md)
- Code: [`integrations/labs.py`](https://github.com/litkhai/notes-on-exa/blob/main/integrations/labs.py)
- Result file: [`integrations/results/01-mcp-keyless.json`](https://github.com/litkhai/notes-on-exa/blob/main/integrations/results/01-mcp-keyless.json)
</div>

### What it is

| Way in | What it is | Key needed |
|---|---|---|
| Exa MCP | Hosted server at `https://mcp.exa.ai/mcp`: web search, page fetch, Exa Agent, Exa Connect | Search and fetch work without one at a free rate limit; Agent needs sign-in or a key |
| Claude Code plugin | `claude plugin install exa@claude-plugins-official` | Sign-in |

### What was run

The plugin, then the hosted server without a key; which tools appear

### Results

JSON-RPC over streamable HTTP to `https://mcp.exa.ai/mcp`. Server `exa-search-server` 3.7.0, protocol `2025-06-18`, a session header on `initialize`. Two tools: `web_search_exa` (`query`, `numResults`, `objective`) and `web_fetch_exa` (`urls`, `maxCharacters`, `offset`). A Korean query returned ClickHouse's Korean docs in 550 ms, 8,008 characters of text. Another call hit the free rate limit: the answer was a tool result with `isError: true` and a message to create a key, not a JSON-RPC or HTTP error

### Screens

<figure class="shot"><img src="{{ '/assets/shots/detail-mcp.png' | relative_url }}" alt="Exa MCP in Claude Code: terminal rendering of the result file"><figcaption>Drawn by <code>scripts/render-detail-shots.py</code> from <code>integrations/results/01-mcp-keyless.json</code>; numbers unchanged.</figcaption></figure>

[← All integration labs]({{ '/integrations/' | relative_url }})

</div>

<div class="lang" data-lang="ko" markdown="1">

## 한국어

<div class="warn" markdown="1">
**상태: 실행 2026-12-14**

- [Integrations]({{ '/integrations/' | relative_url }}) 트랙의 한 실습입니다.
- Exa 문서: [Exa in Claude Code](https://exa.ai/docs/integrations/claude-web-desktop.md)
- 코드: [`integrations/labs.py`](https://github.com/litkhai/notes-on-exa/blob/main/integrations/labs.py)
- 결과 파일: [`integrations/results/01-mcp-keyless.json`](https://github.com/litkhai/notes-on-exa/blob/main/integrations/results/01-mcp-keyless.json)
</div>

### 무엇인가

| 방식 | 무엇인가 | 키 |
|---|---|---|
| Exa MCP | `https://mcp.exa.ai/mcp` 의 호스팅 서버. 웹 검색, 페이지 가져오기, Exa Agent, Exa Connect | 검색·가져오기는 키 없이 무료 속도 제한으로, Agent 는 로그인이나 키 필요 |
| Claude Code 플러그인 | `claude plugin install exa@claude-plugins-official` | 로그인 |

### 무엇을 돌렸나

플러그인, 그다음 키 없는 호스팅 서버. 어떤 도구가 보이는지

### 결과

`https://mcp.exa.ai/mcp` 에 streamable HTTP 로 JSON-RPC. 서버 `exa-search-server` 3.7.0, 프로토콜 `2025-06-18`, `initialize` 응답에 세션 헤더. 도구 두 개: `web_search_exa`(`query`, `numResults`, `objective`)와 `web_fetch_exa`(`urls`, `maxCharacters`, `offset`). 한국어 질의는 550 ms 에 ClickHouse 한국어 문서를 8,008자로 돌려줬습니다. 다른 호출 하나는 무료 한도에 걸렸는데, JSON-RPC 나 HTTP 에러가 아니라 `isError: true` 인 도구 결과로 키를 만들라는 안내가 왔습니다

### 화면

<figure class="shot"><img src="{{ '/assets/shots/detail-mcp.png' | relative_url }}" alt="Claude Code 의 Exa MCP: 결과 파일을 그린 터미널 화면"><figcaption><code>scripts/render-detail-shots.py</code> 가 <code>integrations/results/01-mcp-keyless.json</code> 에서 그린 화면. 숫자는 그대로입니다.</figcaption></figure>

[← 연동 실습 전체]({{ '/integrations/' | relative_url }})

</div>

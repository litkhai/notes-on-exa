---
layout: default
title: "19 fx by Vercel Labs"
permalink: /integrations/fx/
---

# 19 fx by Vercel Labs

<div class="lang" data-lang="en" markdown="1">

## English

<div class="warn" markdown="1">
**Status: Run 2026-12-24**

- Part of the [Integrations]({{ '/integrations/' | relative_url }}) track.
- Exa doc: [fx by Vercel Labs](https://exa.ai/docs/integrations/vercel/fx.md)
- Code: [`integrations/cli-agents/`](https://github.com/litkhai/notes-on-exa/tree/main/integrations/cli-agents/)
- Result file: [`integrations/results/19-fx.json`](https://github.com/litkhai/notes-on-exa/blob/main/integrations/results/19-fx.json)
</div>

### What was run

fx 0.0.21 with `fx ask`, the Exa page's keyless `mcp.json`, and the question from labs 11 to 13. For the model, fx's [custom connection](https://fx.sh/docs/configure-fx/custom-model-connections) to Anthropic's own API with an ordinary API key, so no AI Gateway account is needed. Both files are in [`fx-home/`](https://github.com/litkhai/notes-on-exa/tree/main/integrations/cli-agents/fx-home).

### How it was measured

The agent runs in Docker, and its HTTPS goes through a recording proxy ([`spy.py`](https://github.com/litkhai/notes-on-exa/blob/main/integrations/cli-agents/spy.py)) in the same network. The agent only has placeholder keys; the proxy puts the real ones in, and stops requests once Exa or Claude spending reaches a cap. The agent's own settings stay as the docs give them. Claude cost is token usage at Claude Opus 5.5 list prices, as in [lab 13]({{ '/integrations/pydantic-ai/' | relative_url }}), and is not in the Exa ledger.

### Results

One run: 10.1 s, Exa $0, Claude $0.129 over four requests. The answer was right: 25.7, July 24, 2025.

- **Exa's tools load only when needed**, as the page says. fx contacted `mcp.exa.ai` after the model asked for a web search tool, not before. Adding Exa left the tool list unchanged and made the system prompt 279 characters longer (6,632 against 6,353), so it is close to free on other turns.
- **Loading costs a turn.** The model first looks the tool up with fx's `toolbox`, then calls it.
- **Each MCP call is reviewed by a model.** In the default `auto` permission mode, fx sent the search to Claude Opus 5.5 for a safety decision first: $0.019, 15% of the run. A custom connection reviews with the selected model unless `reviewer_model` names another.
- **A custom connection has no web search of its own.** fx's built-in `web_search` needs AI Gateway, so Exa MCP is what adds it. fx's `web_fetch` is there either way.
- **No prompt caching** on this connection: the usage shows no cache reads or writes, so each request paid full price for its input.
- **Protocol**: fx first tried MCP version `2026-07-28`. Exa's server (3.7.0) answered 400 with the versions it supports, the newest being `2025-11-25`, and fx fell back without a visible error.

Keyless MCP calls do not appear in request history, so there is no dashboard screen.

### Screens

<figure class="shot"><img src="{{ '/assets/shots/detail-cli-fx.png' | relative_url }}" alt="fx: terminal rendering of the result file, each run with its calls to Claude and Exa in order"><figcaption>Drawn by <code>scripts/render-detail-shots.py</code> from the result file; numbers unchanged.</figcaption></figure>

[← All integration labs]({{ '/integrations/' | relative_url }})

</div>

<div class="lang" data-lang="ko" markdown="1">

## 한국어

<div class="warn" markdown="1">
**상태: 실행 2026-12-24**

- [Integrations]({{ '/integrations/' | relative_url }}) 트랙의 한 실습입니다.
- Exa 문서: [fx by Vercel Labs](https://exa.ai/docs/integrations/vercel/fx.md)
- 코드: [`integrations/cli-agents/`](https://github.com/litkhai/notes-on-exa/tree/main/integrations/cli-agents/)
- 결과 파일: [`integrations/results/19-fx.json`](https://github.com/litkhai/notes-on-exa/blob/main/integrations/results/19-fx.json)
</div>

### 무엇을 돌렸나

fx 0.0.21 의 `fx ask`, Exa 페이지의 키 없는 `mcp.json`, 실습 11 ~ 13 과 같은 질문. 모델은 fx 의 [사용자 지정 연결](https://fx.sh/docs/configure-fx/custom-model-connections)로 일반 API 키를 써서 Anthropic API 에 바로 연결했으므로 AI Gateway 계정이 필요 없습니다. 두 설정 파일은 [`fx-home/`](https://github.com/litkhai/notes-on-exa/tree/main/integrations/cli-agents/fx-home) 에 있습니다.

### 어떻게 쟀나

에이전트는 Docker 에서 돌고, HTTPS 는 같은 네트워크의 기록 프록시([`spy.py`](https://github.com/litkhai/notes-on-exa/blob/main/integrations/cli-agents/spy.py))를 지납니다. 에이전트에는 자리표시 키만 있고 실제 키는 프록시가 넣으며, Exa 나 Claude 비용이 상한에 닿으면 프록시가 요청을 막습니다. 에이전트 설정은 문서 그대로입니다. Claude 비용은 [실습 13]({{ '/integrations/pydantic-ai/' | relative_url }}) 처럼 토큰 사용량에 Claude Opus 5.5 정가를 곱한 값이며 Exa 장부에는 들어가지 않습니다.

### 결과

한 번 실행: 10.1초, Exa $0, Claude 요청 네 번에 $0.129. 답은 맞았습니다: 25.7, 2025-07-24.

- **Exa 도구는 필요할 때만 불러옵니다.** 페이지 설명대로입니다. fx 는 모델이 웹 검색 도구를 찾은 뒤에야 `mcp.exa.ai` 에 접속했습니다. Exa 를 추가해도 도구 목록은 그대로고 시스템 프롬프트만 279자 늘어(6,353 → 6,632) 다른 턴에서는 거의 공짜입니다.
- **대신 불러오는 데 한 턴이 듭니다.** 모델이 fx 의 `toolbox` 로 도구를 먼저 찾고, 그다음에 부릅니다.
- **MCP 호출은 매번 모델이 심사합니다.** 기본 권한 모드 `auto` 에서 fx 는 검색을 보내기 전에 Claude Opus 5.5 에 안전한지 물었습니다. $0.019, 전체의 15% 입니다. 사용자 지정 연결은 `reviewer_model` 로 다른 모델을 정하지 않으면 선택한 모델로 심사합니다.
- **사용자 지정 연결에는 자체 웹 검색이 없습니다.** fx 내장 `web_search` 는 AI Gateway 가 필요하므로 Exa MCP 가 그 자리를 채웁니다. `web_fetch` 는 어느 쪽이든 있습니다.
- **이 연결에서는 프롬프트 캐시를 쓰지 않습니다.** 사용량에 캐시 읽기와 쓰기가 없어, 요청마다 입력을 정가로 냈습니다.
- **프로토콜**: fx 는 먼저 MCP `2026-07-28` 버전을 시도했습니다. Exa 서버(3.7.0)는 400 과 함께 지원 버전을 돌려줬고(가장 새 것이 `2025-11-25`), fx 는 오류를 드러내지 않고 그 버전으로 넘어갔습니다.

키 없는 MCP 호출은 요청 기록에 남지 않아 대시보드 화면은 없습니다.

### 화면

<figure class="shot"><img src="{{ '/assets/shots/detail-cli-fx.png' | relative_url }}" alt="fx: 결과 파일을 그린 터미널 화면, 실행마다 Claude 와 Exa 로 간 호출을 순서대로"><figcaption><code>scripts/render-detail-shots.py</code> 가 결과 파일에서 그린 화면. 숫자는 그대로입니다.</figcaption></figure>

[← 연동 실습 전체]({{ '/integrations/' | relative_url }})

</div>

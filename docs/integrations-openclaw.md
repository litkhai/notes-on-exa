---
layout: default
title: "17 OpenClaw"
permalink: /integrations/openclaw/
---

# 17 OpenClaw

<div class="lang" data-lang="en" markdown="1">

## English

<div class="warn" markdown="1">
**Status: Run 2026-12-24**

- Part of the [Integrations]({{ '/integrations/' | relative_url }}) track.
- Exa doc: [OpenClaw](https://exa.ai/docs/integrations/openclaw.md)
- Code: [`integrations/cli-agents/`](https://github.com/litkhai/notes-on-exa/tree/main/integrations/cli-agents/)
- Result file: [`integrations/results/17-openclaw.json`](https://github.com/litkhai/notes-on-exa/blob/main/integrations/results/17-openclaw.json)
</div>

### What was run

OpenClaw 2026.12.20 with `@openclaw/exa-plugin` 2026.12.20 and `tools.web.search.provider: "exa"`, one turn at a time with `openclaw agent exec`, which needs no gateway. It runs commands without asking for approval, so keep it in a container.

1. The question labs 11 to 13 used: which ClickHouse release added lightweight `UPDATE` statements, and when.
2. Three dictated searches with `--code-mode direct`: one with `contents` (text and summary) and `date_after`, the same one again, and one with `type: "instant"` and `freshness: "month"`.
3. The same three with the default settings, where OpenClaw used Code Mode with this model.

### How it was measured

The agent runs in Docker, and its HTTPS goes through a recording proxy ([`spy.py`](https://github.com/litkhai/notes-on-exa/blob/main/integrations/cli-agents/spy.py)) in the same network. The agent only has placeholder keys; the proxy puts the real ones in, and stops requests once Exa or Claude spending reaches a cap. The agent's own settings stay as the docs give them. Claude cost is token usage at Claude Opus 5.5 list prices, as in [lab 13]({{ '/integrations/pydantic-ai/' | relative_url }}), and is not in the Exa ledger.

### Results

| Run | Searches that reached Exa | Exa | Claude | Time |
|---|---|---|---|---|
| Question, Code Mode | 1 | $0.007 | $0.094 | 5.3 s |
| Dictated, direct | 1 of 3 | $0.004 | $0.113 | 9.6 s |
| Dictated, Code Mode | 2 of 3 (one from cache) | $0.014 | $0.048 | 14.6 s |

- **The answer was right**: 25.7, July 24, 2025. OpenClaw's own `costUsd` matches the proxy's figure.
- **In direct mode Claude is not told about `type` or `contents`.** The Exa page lists both as what agents can request, and `count` up to 100. The `web_search` definition OpenClaw sent has neither, and caps `count` at 10. Told to send `contents` anyway, Claude sent it as a JSON string, and OpenClaw refused both calls with `invalid_contents` before Exa saw them. `type` is missing from the definition too, but it worked when dictated.
- **In Code Mode the same `contents` went through** as an object: 1,494 characters of text and 820 of summary came back, for $0.010. The agent reported only a `snippet` field per result, not separate `text` and `summary`.
- **The 15-minute cache works.** The repeated search came back marked `cached: true` and nothing was sent to Exa. `agent exec` deletes its state afterwards, and the later run did search again.
- **Defaults**: `type: "auto"` with highlights. The model chose 6 results.
- **The third run's Claude cost is low because of order**: its first request read part of its prompt from the cache an earlier run had written.

One run each, so the string `contents` is one observation (two calls in one run), not a rate.

### Screens

<figure class="shot"><img src="{{ '/assets/shots/detail-cli-openclaw.png' | relative_url }}" alt="OpenClaw: terminal rendering of the result file, each run with its calls to Claude and Exa in order"><figcaption>Drawn by <code>scripts/render-detail-shots.py</code> from the result file; numbers unchanged.</figcaption></figure>

<figure class="shot"><img src="{{ '/assets/shots/dashboard-requests-lab17-18.webp' | relative_url }}" alt="Request History: two searches with source API and HERMES-AGENT at $0.0070 with 10 results, and four with API and OPENCLAW: instant at $0.0040, auto at $0.010 with 3 results, instant at $0.0040, auto at $0.0070 with 6 results"><figcaption>Labs 17 and 18 in request history (Korean time). Each has its own tag, and the costs match the record.</figcaption></figure>

[← All integration labs]({{ '/integrations/' | relative_url }})

</div>

<div class="lang" data-lang="ko" markdown="1">

## 한국어

<div class="warn" markdown="1">
**상태: 실행 2026-12-24**

- [Integrations]({{ '/integrations/' | relative_url }}) 트랙의 한 실습입니다.
- Exa 문서: [OpenClaw](https://exa.ai/docs/integrations/openclaw.md)
- 코드: [`integrations/cli-agents/`](https://github.com/litkhai/notes-on-exa/tree/main/integrations/cli-agents/)
- 결과 파일: [`integrations/results/17-openclaw.json`](https://github.com/litkhai/notes-on-exa/blob/main/integrations/results/17-openclaw.json)
</div>

### 무엇을 돌렸나

OpenClaw 2026.12.20 과 `@openclaw/exa-plugin` 2026.12.20, 설정은 `tools.web.search.provider: "exa"`. 게이트웨이가 필요 없는 `openclaw agent exec` 로 한 번에 한 턴씩 돌렸습니다. 승인을 묻지 않고 명령을 실행하므로 컨테이너 안에서 쓰세요.

1. 실습 11 ~ 13 과 같은 질문: ClickHouse 의 어느 릴리스가 가벼운 `UPDATE` 문을 추가했고 언제 나왔나.
2. `--code-mode direct` 로 지정한 검색 세 번: `contents`(본문과 요약)와 `date_after` 를 쓴 검색, 똑같은 검색 한 번 더, `type: "instant"` 와 `freshness: "month"` 를 쓴 검색.
3. 같은 세 번을 기본 설정으로. 이 모델에서는 OpenClaw 가 Code Mode 를 썼습니다.

### 어떻게 쟀나

에이전트는 Docker 에서 돌고, HTTPS 는 같은 네트워크의 기록 프록시([`spy.py`](https://github.com/litkhai/notes-on-exa/blob/main/integrations/cli-agents/spy.py))를 지납니다. 에이전트에는 자리표시 키만 있고 실제 키는 프록시가 넣으며, Exa 나 Claude 비용이 상한에 닿으면 프록시가 요청을 막습니다. 에이전트 설정은 문서 그대로입니다. Claude 비용은 [실습 13]({{ '/integrations/pydantic-ai/' | relative_url }}) 처럼 토큰 사용량에 Claude Opus 5.5 정가를 곱한 값이며 Exa 장부에는 들어가지 않습니다.

### 결과

| 실행 | Exa 까지 간 검색 | Exa | Claude | 시간 |
|---|---|---|---|---|
| 질문, Code Mode | 1 | $0.007 | $0.094 | 5.3초 |
| 지정 검색, direct | 3회 중 1회 | $0.004 | $0.113 | 9.6초 |
| 지정 검색, Code Mode | 3회 중 2회(1회는 캐시) | $0.014 | $0.048 | 14.6초 |

- **답은 맞았습니다**: 25.7, 2025-07-24. OpenClaw 가 스스로 보고한 `costUsd` 도 프록시가 계산한 값과 같습니다.
- **direct 모드에서는 Claude 가 `type` 과 `contents` 를 모릅니다.** Exa 페이지는 둘 다 에이전트가 요청할 수 있다고 하고 `count` 는 100 까지라고 합니다. OpenClaw 가 보낸 `web_search` 정의에는 둘 다 없고 `count` 는 최대 10 입니다. 그래도 `contents` 를 보내라고 하자 Claude 는 JSON 문자열로 보냈고, OpenClaw 는 두 호출을 Exa 에 보내기 전에 `invalid_contents` 로 거절했습니다. `type` 도 정의에는 없지만 지정하면 통했습니다.
- **Code Mode 에서는 같은 `contents` 가** 객체로 전달됐습니다. 본문 1,494자와 요약 820자가 $0.010 에 돌아왔습니다. 다만 에이전트는 결과마다 `text`, `summary` 가 따로 있지 않고 `snippet` 하나만 있다고 보고했습니다.
- **15분 캐시는 작동합니다.** 되풀이한 검색은 `cached: true` 로 돌아왔고 Exa 로는 아무것도 가지 않았습니다. `agent exec` 는 끝나면 상태를 지우며, 다음 실행은 다시 검색했습니다.
- **기본값**: `type: "auto"` 와 하이라이트. 결과 수 6 은 모델이 골랐습니다.
- **세 번째 실행의 Claude 비용이 낮은 것은 순서 때문입니다.** 첫 요청이 앞 실행이 써 둔 캐시에서 프롬프트 일부를 읽었습니다.

실행은 각 한 번입니다. 문자열로 온 `contents` 는 한 실행의 두 호출에서 본 것이지 비율이 아닙니다.

### 화면

<figure class="shot"><img src="{{ '/assets/shots/detail-cli-openclaw.png' | relative_url }}" alt="OpenClaw: 결과 파일을 그린 터미널 화면, 실행마다 Claude 와 Exa 로 간 호출을 순서대로"><figcaption><code>scripts/render-detail-shots.py</code> 가 결과 파일에서 그린 화면. 숫자는 그대로입니다.</figcaption></figure>

<figure class="shot"><img src="{{ '/assets/shots/dashboard-requests-lab17-18.webp' | relative_url }}" alt="요청 기록: 출처 API 와 HERMES-AGENT 인 검색 두 번($0.0070, 결과 10), API 와 OPENCLAW 인 검색 네 번(instant $0.0040, auto $0.010 결과 3, instant $0.0040, auto $0.0070 결과 6)"><figcaption>요청 기록의 실습 17 과 18(한국 시간). 각각 자기 태그가 있고 비용은 기록과 일치합니다.</figcaption></figure>

[← 연동 실습 전체]({{ '/integrations/' | relative_url }})

</div>

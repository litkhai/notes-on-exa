---
layout: default
title: "18 Hermes Agent"
permalink: /integrations/hermes-agent/
---

# 18 Hermes Agent

<div class="lang" data-lang="en" markdown="1">

## English

<div class="warn" markdown="1">
**Status: Run 2026-12-24**

- Part of the [Integrations]({{ '/integrations/' | relative_url }}) track.
- Exa doc: [Hermes Agent](https://exa.ai/docs/integrations/hermes-agent.md)
- Code: [`integrations/cli-agents/`](https://github.com/litkhai/notes-on-exa/tree/main/integrations/cli-agents/)
- Result file: [`integrations/results/18-hermes-agent.json`](https://github.com/litkhai/notes-on-exa/blob/main/integrations/results/18-hermes-agent.json)
</div>

### What was run

Hermes Agent v1.1.0 from the project's container image (PyPI stops at 0.19.0), one prompt at a time with `hermes -z`:

1. No web settings and no Exa key, with the question from labs 11 to 13.
2. `hermes config set web.backend exa`, still no key.
3. The same with `EXA_API_KEY`.
4. With the key, the Exa page's own test: search for the latest Exa product updates, then read the most relevant result.

### How it was measured

The agent runs in Docker, and its HTTPS goes through a recording proxy ([`spy.py`](https://github.com/litkhai/notes-on-exa/blob/main/integrations/cli-agents/spy.py)) in the same network. The agent only has placeholder keys; the proxy puts the real ones in, and stops requests once Exa or Claude spending reaches a cap. The agent's own settings stay as the docs give them. Claude cost is token usage at Claude Opus 5.5 list prices, as in [lab 13]({{ '/integrations/pydantic-ai/' | relative_url }}), and is not in the Exa ledger.

### Results

| Run | Where the searches went | Exa | Claude | Time |
|---|---|---|---|---|
| No settings, no key | General search sites, never Exa | $0 | $0.125 | 16.8 s |
| `web.backend: exa`, no key | Exa MCP, `web_search_exa` | $0 | $0.038 | 7.1 s |
| `web.backend: exa`, key | `/search` | $0.007 | $0.042 | 5.8 s |
| Same, search then read | `/search`, then `/contents` | $0.008 | $0.081 | 6.1 s |

- **Without settings, this image does not use Exa.** The Exa page says Hermes can use Exa through its keyless pool. The pool is the last resort in Hermes' source, tried only when no key is set *and* the `ddgs` package cannot be imported. The image ships `ddgs` 9.16.1, so the searches went to Brave, Yahoo, Mojeek, Wikipedia and others. Set `web.backend` to `exa` to be sure.
- **With Exa selected, no key is needed.** Hermes calls the hosted MCP server directly, with no key header. With a key it switches to exa-py 2.30.0: ten results with highlights, no `type`.
- **`web_extract` is `/contents` with `text: true`**: 19,205 characters came back for $0.001. The model had asked for `char_limit: 4000`; Hermes applies that itself, after Exa returns the page.
- **Three of the four answers gave the full date** (or, for the last, the right changelog entries). The keyless Exa run said *late July 2025* and that it had not confirmed the day.
- **Other traffic**: at startup Hermes also contacts its plugin catalog, GitHub and OpenRouter's model list.

**Don't compare the first run's time or cost with the others.** The proxy refused its POST requests to Startpage and DuckDuckGo, and its first request paid for writing the prompt cache that the next runs read. It also called `web_extract`, but the proxy saw no page request, and the answer says it couldn't open the page.

### Screens

<figure class="shot"><img src="{{ '/assets/shots/detail-cli-hermes-agent.png' | relative_url }}" alt="Hermes Agent: terminal rendering of the result file, each run with its calls to Claude and Exa in order"><figcaption>Drawn by <code>scripts/render-detail-shots.py</code> from the result file; numbers unchanged.</figcaption></figure>

<figure class="shot"><img src="{{ '/assets/shots/dashboard-requests-lab17-18.webp' | relative_url }}" alt="Request History: two searches with source API and HERMES-AGENT at $0.0070 with 10 results, and four with API and OPENCLAW: instant at $0.0040, auto at $0.010 with 3 results, instant at $0.0040, auto at $0.0070 with 6 results"><figcaption>Labs 17 and 18 in request history (Korean time). Each has its own tag, and the costs match the record.</figcaption></figure>

[← All integration labs]({{ '/integrations/' | relative_url }})

</div>

<div class="lang" data-lang="ko" markdown="1">

## 한국어

<div class="warn" markdown="1">
**상태: 실행 2026-12-24**

- [Integrations]({{ '/integrations/' | relative_url }}) 트랙의 한 실습입니다.
- Exa 문서: [Hermes Agent](https://exa.ai/docs/integrations/hermes-agent.md)
- 코드: [`integrations/cli-agents/`](https://github.com/litkhai/notes-on-exa/tree/main/integrations/cli-agents/)
- 결과 파일: [`integrations/results/18-hermes-agent.json`](https://github.com/litkhai/notes-on-exa/blob/main/integrations/results/18-hermes-agent.json)
</div>

### 무엇을 돌렸나

프로젝트의 컨테이너 이미지로 Hermes Agent v1.1.0 을 썼습니다(PyPI 는 0.19.0 까지만 있음). `hermes -z` 로 한 번에 프롬프트 하나씩:

1. 웹 설정도 Exa 키도 없이, 실습 11 ~ 13 과 같은 질문.
2. `hermes config set web.backend exa`, 키는 없이.
3. 같은 설정에 `EXA_API_KEY`.
4. 키를 두고 Exa 페이지의 시험 프롬프트: 최신 Exa 제품 소식을 검색한 뒤 가장 관련 있는 결과를 읽기.

### 어떻게 쟀나

에이전트는 Docker 에서 돌고, HTTPS 는 같은 네트워크의 기록 프록시([`spy.py`](https://github.com/litkhai/notes-on-exa/blob/main/integrations/cli-agents/spy.py))를 지납니다. 에이전트에는 자리표시 키만 있고 실제 키는 프록시가 넣으며, Exa 나 Claude 비용이 상한에 닿으면 프록시가 요청을 막습니다. 에이전트 설정은 문서 그대로입니다. Claude 비용은 [실습 13]({{ '/integrations/pydantic-ai/' | relative_url }}) 처럼 토큰 사용량에 Claude Opus 5.5 정가를 곱한 값이며 Exa 장부에는 들어가지 않습니다.

### 결과

| 실행 | 검색이 간 곳 | Exa | Claude | 시간 |
|---|---|---|---|---|
| 설정 없음, 키 없음 | 일반 검색 사이트, Exa 는 0회 | $0 | $0.125 | 16.8초 |
| `web.backend: exa`, 키 없음 | Exa MCP `web_search_exa` | $0 | $0.038 | 7.1초 |
| `web.backend: exa`, 키 있음 | `/search` | $0.007 | $0.042 | 5.8초 |
| 같은 설정, 검색 후 읽기 | `/search` 다음 `/contents` | $0.008 | $0.081 | 6.1초 |

- **설정이 없으면 이 이미지는 Exa 를 쓰지 않습니다.** Exa 페이지는 Hermes 가 키 없는 풀로 Exa 를 쓸 수 있다고 합니다. Hermes 소스에서 이 풀은 마지막 수단으로, 키가 없고 *동시에* `ddgs` 패키지도 불러올 수 없을 때만 씁니다. 이미지에는 `ddgs` 9.16.1 이 들어 있어 검색이 Brave, Yahoo, Mojeek, Wikipedia 등으로 갔습니다. 확실히 하려면 `web.backend` 를 `exa` 로 두세요.
- **Exa 를 고르면 키가 없어도 됩니다.** Hermes 가 호스팅 MCP 서버를 키 헤더 없이 직접 부릅니다. 키가 있으면 exa-py 2.30.0 으로 바뀌어 하이라이트가 붙은 결과 10개를 요청하고 `type` 은 보내지 않습니다.
- **`web_extract` 는 `text: true` 인 `/contents`** 입니다. 19,205자가 $0.001 에 돌아왔습니다. 모델은 `char_limit: 4000` 을 요청했는데, 이 제한은 Exa 가 페이지를 돌려준 뒤 Hermes 가 적용합니다.
- **답 넷 중 셋은 날짜를 끝까지 맞혔습니다**(마지막은 맞는 변경 기록 항목). 키 없는 Exa 실행은 *2025년 7월 말* 이라고만 하고 날짜는 확인하지 못했다고 밝혔습니다.
- **그 밖의 통신**: 시작할 때 자기 플러그인 목록, GitHub, OpenRouter 모델 목록에도 접속합니다.

**첫 실행의 시간과 비용을 나머지와 비교하지 마세요.** 프록시가 Startpage 와 DuckDuckGo 로 가는 POST 를 막았고, 첫 요청은 다음 실행들이 읽은 프롬프트 캐시를 만드는 비용을 냈습니다. `web_extract` 도 불렀지만 프록시에는 페이지 요청이 보이지 않았고, 답은 페이지를 열지 못했다고 밝혔습니다.

### 화면

<figure class="shot"><img src="{{ '/assets/shots/detail-cli-hermes-agent.png' | relative_url }}" alt="Hermes Agent: 결과 파일을 그린 터미널 화면, 실행마다 Claude 와 Exa 로 간 호출을 순서대로"><figcaption><code>scripts/render-detail-shots.py</code> 가 결과 파일에서 그린 화면. 숫자는 그대로입니다.</figcaption></figure>

<figure class="shot"><img src="{{ '/assets/shots/dashboard-requests-lab17-18.webp' | relative_url }}" alt="요청 기록: 출처 API 와 HERMES-AGENT 인 검색 두 번($0.0070, 결과 10), API 와 OPENCLAW 인 검색 네 번(instant $0.0040, auto $0.010 결과 3, instant $0.0040, auto $0.0070 결과 6)"><figcaption>요청 기록의 실습 17 과 18(한국 시간). 각각 자기 태그가 있고 비용은 기록과 일치합니다.</figcaption></figure>

[← 연동 실습 전체]({{ '/integrations/' | relative_url }})

</div>

---
layout: default
title: Agent options
permalink: /options/agent/
---

# Agent options

<div class="lang" data-lang="en" markdown="1">

## English

<div class="warn" markdown="1">
**Status: measured 2026-12-19**

- Every request option of `/agent/runs`, from the OpenAPI spec
- Measured one at a time on one fixed task: 15 billed runs, $0.757, one of them `high` ([#33](https://github.com/litkhai/notes-on-exa/issues/33))
- `xhigh` ($1.00) and the metered `auto` and `ultra` were not run here
- What the product does and the labs: [Agent]({{ '/agent/' | relative_url }})
</div>

The tables are generated from [`options/inventory.json`](https://github.com/litkhai/notes-on-exa/blob/main/options/inventory.json) by `options/render.py`; how to read them and how options are measured is on [Options]({{ '/options/' | relative_url }}).

### Options from the spec

<!-- options:begin agent en -->
Spec read: 2026-12-24 (`exa-spec.json` 2.0.0)

#### `POST /agent/runs` (16 options)

| Option | Type | Default | Limits | Status |
|---|---|---|---|---|
| `query` | string | — | ≥ 1 chars; required | [measured](https://github.com/litkhai/notes-on-exa/blob/main/options/results/agent-limits.json) |
| `systemPrompt` | string | — | — | [measured](https://github.com/litkhai/notes-on-exa/blob/main/options/results/agent-system.json) |
| `effort` | string | `"auto"` | one of `minimal`, `low`, `medium`, `high`, `xhigh`, `auto`, `ultra` | [measured](https://github.com/litkhai/notes-on-exa/blob/main/options/results/agent-limits.json) |
| `input` | object | — | — | spec |
| `input.data` | array of object | — | — | [measured](https://github.com/litkhai/notes-on-exa/blob/main/options/results/agent-data.json) |
| `input.exclusion` | array of object | — | — | [measured](https://github.com/litkhai/notes-on-exa/blob/main/options/results/agent-exclusion.json) |
| `outputSchema` | object | — | null allowed | [measured](https://github.com/litkhai/notes-on-exa/blob/main/options/results/agent-noschema.json) |
| `previousRunId` | string | — | 1–200 chars | [measured](https://github.com/litkhai/notes-on-exa/blob/main/options/results/agent-limits.json) |
| `metadata` | object | — | — | [measured](https://github.com/litkhai/notes-on-exa/blob/main/options/results/agent-metadata.json) |
| `dataSources` | array of object | — | ≤ 5 items | [measured](https://github.com/litkhai/notes-on-exa/blob/main/options/results/agent-sources.json) |
| `dataSources[].provider` | string | — | ≥ 1 chars; required | [measured](https://github.com/litkhai/notes-on-exa/blob/main/options/results/agent-limits.json) |
| `budget` | object | — | — | spec |
| `budget.maxCostDollars` | number | — | — | [measured](https://github.com/litkhai/notes-on-exa/blob/main/options/results/agent-budget.json) |
| `budget.maxDurationSeconds` | integer | — | — | [measured](https://github.com/litkhai/notes-on-exa/blob/main/options/results/agent-duration.json) |
| `userIdentifier` | string | — | 1–64 chars; null allowed | [measured](https://github.com/litkhai/notes-on-exa/blob/main/options/results/agent-limits.json) |
| `browse` | boolean | — | — | spec |

<!-- options:end -->

### Measured

Run 2026-12-19 02:14–02:17 UTC from Seoul, Starter plan, Python standard library (no SDK). There were 15 billed runs and 10 rejected requests, $0.757 by `costDollars`, $0.50 of it the one `high` run. Records: [`options/results/agent-*.json`](https://github.com/litkhai/notes-on-exa/tree/main/options/results), script [`options/agent_labs.py`](https://github.com/litkhai/notes-on-exa/blob/main/options/agent_labs.py).

**Method.**
- **Task.** Agent lab 02's task throughout: five companies that sell a web search API for AI agents, each with its website and headquarters city. Its `outputSchema` asks for name, website and city.
- **Effort.** `minimal`, except where `effort` is the option. `auto` and `ultra` were never sent.
- **Recorded per run.** The companies named, the fields filled, stop reason, duration, events, `usage` and `costDollars`.

**Noise.** The baseline sent twice named the same five companies in a different order, each in 4.5–4.7 s with 3 searches, so a change of two or more names is the option's doing. Linkup's city came back as New York City both times; Agent lab 02's `minimal` run said Paris on 2026-12-14.

**Price.** Every `minimal` run cost $0.012 (3 searches, no compute units), whatever the option. Every request rejected with 400 was free.

| Option | Value | Result | Duration, cost |
|---|---|---|---|
| `effort` | `minimal` (baseline) | 15 of 15 fields; 3 searches | 4.5–4.7 s, $0.012 |
| | `low` | 15 of 15; 4 of 5 names shared; 3 searches and 0.1 compute units | 4.5 s, $0.025 |
| | `medium` | 15 of 15; 3 shared; 12 searches, 0.4 compute units, code-tool events | 46.6 s, $0.10 |
| | `high` | 15 of 15; **1 shared**, mostly lesser-known companies; 60 searches, 2 compute units, 15 grounding items | 29.9 s, $0.50 |
| `systemPrompt` | "Use only each company's own website. Prefer companies based outside the US." | Followed: five non-US companies (Paris, Nice, Brighton, Frankfurt, Singapore), none shared | 13.0 s, $0.012 |
| `outputSchema` | left out | No `structured` output; a 463-character text answer instead | 4.5 s, $0.012 |
| `input.data` | Exa, Tavily, Linkup as seeds | All three kept, two more added; the baseline already had them, so no visible effect here | 4.5 s, $0.012 |
| `input.exclusion` | Exa, Tavily | Both left out; five others named | 4.5 s, $0.012 |
| `previousRunId` | the baseline run, asking for founding years | Completed, as text: no schema was sent with the follow-up, and none was carried over | 17.2 s, $0.012 |
| `metadata` | `{"lab": "options", "issue": "33"}` | Echoed back under `request.metadata` when the run is read, not at the top level | 4.5 s, $0.012 |
| `dataSources` | `polymarket` | Accepted; 67 events instead of 17; no partner charge | 12.9 s, $0.012 |
| `budget.maxCostDollars` | 1 | Accepted at `minimal`, billed the flat $0.012 | 4.5 s |
| | 0.5 | 400: minimum 1 | free |
| `budget.maxDurationSeconds` | 60 / 300 | 400: minimum 300. At 300, "supported only for ultra" | free |
| `userIdentifier` | `options-lab-user-1` | Accepted, no visible change | 4.5 s, $0.012 |

**Rejected, free.** Agent's errors are the most specific of the products measured so far. Each comes with a code and the bound:
- empty `query`: minimum 1;
- `effort: "bogus"`: the list of accepted values, `minimal`, `low`, **`base`**, `medium`, `high`, `xhigh`, `ultra`, `auto`. `base` is not in the spec;
- six `dataSources`: `INVALID_DATA_SOURCE`, maximum 5;
- an unknown provider: `INVALID_DATA_SOURCE`;
- `userIdentifier` with `@`: the regex;
- an unknown `previousRunId`: `PREVIOUS_RUN_NOT_FOUND`.

**An unknown field is rejected here.** `"foo": 1` returned 400 `unrecognized_keys`. The other products measured so far (Search, Contents, Answer) accept it, ignore it and bill the call.

**Not measured here.** `xhigh` ($1.00), `auto` (metered, up to $5) and `ultra`. `auto` without and with `browse` ran in [Agent 10]({{ '/agent/' | relative_url }}) on 2026-12-24: $0.0163 and $0.0175. Quality is not judged: the companies are recorded as returned.

### Recipes

From the runs above.

- **Start at `minimal`.** It filled every field of this task in under 5 s for $0.012. `low` and `medium` filled no more.
- **Higher effort changes the answer, not just the depth.** `high` searched 20 times as much and named mostly different, lesser-known companies. Use it when you want breadth beyond the obvious names, and check them.
- **Steer with `systemPrompt` and `input.exclusion`.** Both changed the result at no extra cost. Use `exclusion` to page past names you already have.
- **Always send an `outputSchema`, also on follow-ups.** Without one, the result is text only, and `previousRunId` does not carry the schema over.
- **Tag runs with `metadata`.** It is stored with the request and readable later from `request.metadata`.
- **`budget` cannot make fixed effort cheaper.** `maxCostDollars` starts at $1, above `high`. `maxDurationSeconds` is for `ultra` only, from 300 s.

</div>

<div class="lang" data-lang="ko" markdown="1">

## 한국어

<div class="warn" markdown="1">
**상태: 2026-12-19 실측**

- `/agent/runs`의 요청 옵션 전부, OpenAPI spec 기준
- 고정 과제 하나로 옵션 하나씩 실측: 과금 실행 15회, $0.757, 그중 하나는 `high`([#33](https://github.com/litkhai/notes-on-exa/issues/33))
- `xhigh`($1.00)와 사용량 과금인 `auto`, `ultra` 는 여기서 실행하지 않았습니다
- 제품이 하는 일과 실습: [Agent]({{ '/agent/' | relative_url }})
</div>

표는 `options/render.py` 가 [`options/inventory.json`](https://github.com/litkhai/notes-on-exa/blob/main/options/inventory.json) 에서 만듭니다. 표 읽는 법과 측정 방법은 [Options]({{ '/options/' | relative_url }}) 에 있습니다.

### spec 의 옵션

<!-- options:begin agent ko -->
spec 확인: 2026-12-24 (`exa-spec.json` 2.0.0)

#### `POST /agent/runs` (옵션 16개)

| 옵션 | 타입 | 기본값 | 제약 | 상태 |
|---|---|---|---|---|
| `query` | string | — | ≥ 1 자; 필수 | [실측](https://github.com/litkhai/notes-on-exa/blob/main/options/results/agent-limits.json) |
| `systemPrompt` | string | — | — | [실측](https://github.com/litkhai/notes-on-exa/blob/main/options/results/agent-system.json) |
| `effort` | string | `"auto"` | `minimal`, `low`, `medium`, `high`, `xhigh`, `auto`, `ultra` 중 하나 | [실측](https://github.com/litkhai/notes-on-exa/blob/main/options/results/agent-limits.json) |
| `input` | object | — | — | spec |
| `input.data` | array (항목 object) | — | — | [실측](https://github.com/litkhai/notes-on-exa/blob/main/options/results/agent-data.json) |
| `input.exclusion` | array (항목 object) | — | — | [실측](https://github.com/litkhai/notes-on-exa/blob/main/options/results/agent-exclusion.json) |
| `outputSchema` | object | — | null 허용 | [실측](https://github.com/litkhai/notes-on-exa/blob/main/options/results/agent-noschema.json) |
| `previousRunId` | string | — | 1–200 자 | [실측](https://github.com/litkhai/notes-on-exa/blob/main/options/results/agent-limits.json) |
| `metadata` | object | — | — | [실측](https://github.com/litkhai/notes-on-exa/blob/main/options/results/agent-metadata.json) |
| `dataSources` | array (항목 object) | — | ≤ 5 개 | [실측](https://github.com/litkhai/notes-on-exa/blob/main/options/results/agent-sources.json) |
| `dataSources[].provider` | string | — | ≥ 1 자; 필수 | [실측](https://github.com/litkhai/notes-on-exa/blob/main/options/results/agent-limits.json) |
| `budget` | object | — | — | spec |
| `budget.maxCostDollars` | number | — | — | [실측](https://github.com/litkhai/notes-on-exa/blob/main/options/results/agent-budget.json) |
| `budget.maxDurationSeconds` | integer | — | — | [실측](https://github.com/litkhai/notes-on-exa/blob/main/options/results/agent-duration.json) |
| `userIdentifier` | string | — | 1–64 자; null 허용 | [실측](https://github.com/litkhai/notes-on-exa/blob/main/options/results/agent-limits.json) |
| `browse` | boolean | — | — | spec |

<!-- options:end -->

### 실측

2026-12-19 02:14–02:17 UTC, 서울, Starter 플랜, Python 표준 라이브러리(SDK 미사용). 과금된 실행 15회와 거절된 요청 10회였고, `costDollars` 기준 $0.757 중 $0.50 은 `high` 실행 한 번입니다. 기록: [`options/results/agent-*.json`](https://github.com/litkhai/notes-on-exa/tree/main/options/results), 스크립트 [`options/agent_labs.py`](https://github.com/litkhai/notes-on-exa/blob/main/options/agent_labs.py).

**방법.**
- **과제.** 내내 Agent 실습 02 의 과제를 씁니다: AI 에이전트용 웹 검색 API 를 파는 회사 다섯 곳과 각 회사의 웹사이트, 본사 도시. `outputSchema` 는 이름, 웹사이트, 도시를 요구합니다.
- **effort.** `effort` 자체를 바꾸는 경우가 아니면 `minimal`. `auto`, `ultra` 는 보내지 않았습니다.
- **실행마다 기록한 것.** 회사 이름, 채운 필드, 멈춘 이유, 시간, 이벤트, `usage`, `costDollars`.

**잡음.** 기준 실행을 두 번 보내면 같은 회사 다섯 곳이 순서만 바뀌어 나왔고, 각각 4.5–4.7초에 검색 3회였습니다. 그러니 이름이 두 개 이상 바뀌면 옵션의 효과입니다. Linkup 의 도시는 두 번 모두 New York City 였는데, 2026-12-14 Agent 실습 02 의 `minimal` 실행은 Paris 라고 했습니다.

**가격.** `minimal` 실행은 옵션과 관계없이 모두 $0.012(검색 3회, compute unit 0)였습니다. 400 으로 거절된 요청은 모두 무료였습니다.

| 옵션 | 값 | 결과 | 시간, 비용 |
|---|---|---|---|
| `effort` | `minimal` (기준) | 필드 15개 중 15개, 검색 3회 | 4.5–4.7초, $0.012 |
| | `low` | 15개 중 15개, 이름 5개 중 4개 같음, 검색 3회와 compute unit 0.1 | 4.5초, $0.025 |
| | `medium` | 15개 중 15개, 3개 같음, 검색 12회, compute unit 0.4, 코드 도구 이벤트 | 46.6초, $0.10 |
| | `high` | 15개 중 15개, **1개만 같음**, 대부분 덜 알려진 회사, 검색 60회, compute unit 2, 근거 15개 | 29.9초, $0.50 |
| `systemPrompt` | "각 회사의 자기 웹사이트만 쓰고, 미국 밖 회사를 우선하라" | 따름: 미국 밖 회사 다섯 곳(파리, 니스, 브라이턴, 프랑크푸르트, 싱가포르), 겹침 없음 | 13.0초, $0.012 |
| `outputSchema` | 생략 | `structured` 출력이 없고 463자 텍스트 답만 | 4.5초, $0.012 |
| `input.data` | 씨앗으로 Exa, Tavily, Linkup | 셋 다 남기고 둘을 더함. 기준에도 셋이 있었으므로 여기서는 효과가 보이지 않음 | 4.5초, $0.012 |
| `input.exclusion` | Exa, Tavily | 둘 다 빼고 다른 다섯 곳 | 4.5초, $0.012 |
| `previousRunId` | 기준 실행에 설립 연도 요청 | 텍스트로 완료: 후속 요청에 스키마를 보내지 않았고, 이전 실행의 스키마도 이어지지 않음 | 17.2초, $0.012 |
| `metadata` | `{"lab": "options", "issue": "33"}` | 실행을 다시 읽으면 최상위가 아니라 `request.metadata` 아래에 있음 | 4.5초, $0.012 |
| `dataSources` | `polymarket` | 받아들임. 이벤트가 17개 대신 67개, 파트너 요금 없음 | 12.9초, $0.012 |
| `budget.maxCostDollars` | 1 | `minimal` 에서 받아들이고 정액 $0.012 과금 | 4.5초 |
| | 0.5 | 400: 최소 1 | 무료 |
| `budget.maxDurationSeconds` | 60 / 300 | 400: 최소 300. 300 은 "ultra 에서만 지원" | 무료 |
| `userIdentifier` | `options-lab-user-1` | 받아들이고 보이는 변화 없음 | 4.5초, $0.012 |

**거절, 무료.** 지금까지 잰 제품 중 Agent 의 오류가 가장 구체적입니다. 오류마다 코드와 한도를 함께 줍니다:
- 빈 `query`: 최소 1
- `effort: "bogus"`: 허용 값 목록 `minimal`, `low`, **`base`**, `medium`, `high`, `xhigh`, `ultra`, `auto`. `base` 는 spec 에 없음
- `dataSources` 6개: `INVALID_DATA_SOURCE`, 최대 5
- 모르는 제공자: `INVALID_DATA_SOURCE`
- `@` 가 든 `userIdentifier`: 정규식
- 없는 `previousRunId`: `PREVIOUS_RUN_NOT_FOUND`

**모르는 필드는 여기서 거절됩니다.** `"foo": 1` 은 400 `unrecognized_keys` 였습니다. 지금까지 잰 다른 제품(Search, Contents, Answer)은 받아들이고 무시한 채 과금합니다.

**여기서 재지 않은 것.** `xhigh`($1.00), `auto`(사용량 과금, 최대 $5), `ultra`. `auto` 는 2026-12-24 에 [Agent 10]({{ '/agent/' | relative_url }})에서 `browse` 없이, 켜고 실행했습니다: $0.0163, $0.0175. 품질은 판단하지 않았고, 회사는 돌아온 그대로 기록했습니다.

### 레시피

위 실측 기준입니다.

- **`minimal` 부터 시작하세요.** 이 과제의 필드를 5초 안에 $0.012 로 모두 채웠습니다. `low`, `medium` 이 더 채운 것은 없었습니다.
- **effort 를 올리면 깊이만이 아니라 답이 바뀝니다.** `high` 는 검색을 20배 하고 대부분 다른, 덜 알려진 회사를 꼽았습니다. 뻔한 이름 너머로 넓게 찾고 싶을 때 쓰고, 결과는 확인하세요.
- **`systemPrompt` 와 `input.exclusion` 으로 방향을 잡으세요.** 둘 다 추가 비용 없이 결과를 바꿨습니다. 이미 가진 이름을 넘겨 더 찾을 때는 `exclusion` 을 쓰세요.
- **`outputSchema` 는 후속 요청에도 항상 보내세요.** 없으면 결과가 텍스트뿐이고, `previousRunId` 는 스키마를 이어 주지 않습니다.
- **실행에 `metadata` 로 꼬리표를 다세요.** 요청과 함께 저장되고, 나중에 `request.metadata` 로 읽을 수 있습니다.
- **`budget` 으로 고정 effort 를 싸게 만들 수는 없습니다.** `maxCostDollars` 는 $1 부터라 `high` 보다 높습니다. `maxDurationSeconds` 는 `ultra` 전용이고 300초부터입니다.

</div>

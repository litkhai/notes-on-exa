---
layout: default
title: Answer options
permalink: /options/answer/
---

# Answer options

<div class="lang" data-lang="en" markdown="1">

## English

<div class="warn" markdown="1">
**Status: measured 2026-12-19**

- Every request option of `/answer`, from the OpenAPI spec
- Measured one at a time on three fixed questions: 39 calls, $0.170 ([#32](https://github.com/litkhai/notes-on-exa/issues/32))
- The Answer lab is Search 08 on [Search]({{ '/search/' | relative_url }})
</div>

The tables are generated from [`options/inventory.json`](https://github.com/litkhai/notes-on-exa/blob/main/options/inventory.json) by `options/render.py`; how to read them and how options are measured is on [Options]({{ '/options/' | relative_url }}).

### Options from the spec

<!-- options:begin answer en -->
Spec read: 2026-12-24 (`exa-spec.json` 2.0.0)

#### `POST /answer` (16 options)

| Option | Type | Default | Limits | Status |
|---|---|---|---|---|
| `query` | string | — | ≥ 1 chars; required | [measured](https://github.com/litkhai/notes-on-exa/blob/main/options/results/answer-limits.json) |
| `stream` | boolean | `false` | — | [measured](https://github.com/litkhai/notes-on-exa/blob/main/options/results/answer-stream.json) |
| `text` | boolean | `false` | — | [measured](https://github.com/litkhai/notes-on-exa/blob/main/options/results/answer-text.json) |
| `model` | string | `"exa"` | one of `exa`, `exa-pro`, `exa-research`, `exa-fast` | [measured](https://github.com/litkhai/notes-on-exa/blob/main/options/results/answer-research.json) |
| `systemPrompt` | string | — | — | [measured](https://github.com/litkhai/notes-on-exa/blob/main/options/results/answer-system.json) |
| `userLocation` | string or object | — | null allowed | [measured](https://github.com/litkhai/notes-on-exa/blob/main/options/results/answer-location.json) |
| `userLocation.country` | string | — | required | spec |
| `userLocation.latitude` | number | — | -90–90; required | [measured](https://github.com/litkhai/notes-on-exa/blob/main/options/results/answer-limits.json) |
| `userLocation.longitude` | number | — | -180–180; required | spec |
| `outputSchema` | object | — | — | [measured](https://github.com/litkhai/notes-on-exa/blob/main/options/results/answer-schema.json) |
| `outputSchema.type` | string | — | — | spec |
| `outputSchema.properties` | object | — | — | spec |
| `outputSchema.required` | array of string | — | — | spec |
| `outputSchema.description` | string | — | — | spec |
| `outputSchema.additionalProperties` | boolean | `false` | — | [measured](https://github.com/litkhai/notes-on-exa/blob/main/options/results/answer-schema.json) |
| `userIdentifier` | string | — | 1–64 chars; null allowed | [measured](https://github.com/litkhai/notes-on-exa/blob/main/options/results/answer-limits.json) |

<!-- options:end -->

### Measured

Run 2026-12-19 02:05–02:06 UTC from Seoul, Starter plan, Python standard library (no SDK): 39 calls, $0.170 by `costDollars`. Records: [`options/results/answer-*.json`](https://github.com/litkhai/notes-on-exa/tree/main/options/results), script [`options/answer_labs.py`](https://github.com/litkhai/notes-on-exa/blob/main/options/answer_labs.py).

**Method.** There are three fixed questions:
- fact: *What is the latest stable version of PostgreSQL?*
- recent: *What did the EU AI Act require of general-purpose AI model providers in 2026?*
- compare: *How do Exa, Tavily and Brave Search APIs differ for AI agents?*

The baseline is `model: "exa"`, and each call changes one option. Recorded: the answer's length, its cited URLs, how many of them the baseline also cited, latency and `costDollars`. The answer text is not stored.

**Noise.** The same baseline sent twice cited the same 8 URLs every time. Its answer length moved, though: 100 and 58 characters on the fact question, 700 and 743, and 1,088 and 1,174 on the others. Length differences of that size are noise.

**Price.** Every successful call was billed $0.005, whatever the option, with `costDollars` holding only `total`.

| Option | Value | Result | Latency |
|---|---|---|---|
| `model` | `exa` (baseline) | 8 citations | 0.9 / 1.6 / 1.5 s (fact / recent / compare) |
| | `exa-fast` | The same 8 citations; length within noise | 0.9 / 1.4 / 1.5 s |
| | `exa-pro` | The same 8 citations; length within noise | 0.9 / 1.6 / 1.5 s |
| | `exa-research` | The same 8 citations; length within noise | 0.9 / 1.6 / 1.5 s |
| | left out | The same as `exa`, the spec's default | 0.9 s |
| `text` | `true` | Each citation gains `text`, the page's full text: 102k / 439k / 88k characters over 8 citations, at no extra charge | 1.1 / 1.4 / 1.8 s |
| `stream` | `true` | `text/event-stream`, OpenAI-style `choices[].delta.content` chunks; citations and `costDollars` arrive in their own events. First event at 0.8 / 1.2 / 0.8 s, done at 1.0 / 1.6 / 1.6 s; 8 / 12 / 18 events | The total is the same as without streaming |
| `systemPrompt` | "Answer in Korean, in at most two sentences." | Obeyed: 40–67% of characters Hangul, answers of 84 / 174 / 260 characters; 7–8 of 8 citations shared | 0.9 / 1.2 / 1.3 s |
| `outputSchema` | an object with `answer`, `confidence` (enum), `as_of` | `answer` becomes an object with exactly those three keys, `as_of` included though not required; citations unchanged | +0.1 to +0.8 s |
| `outputSchema.additionalProperties` | `true` | No extra keys | |
| `userLocation` | `"KR"` and a Seoul object | No change on the fact question | |
| `userIdentifier` | `options-lab-user-1` | Accepted, no change | |

**Limits and invalid values,** all on the fact question:
- **Rejected with 400, unbilled.** The messages name the rule:
  - an empty `query`;
  - `model: "bogus"`: the error lists the four accepted values;
  - `userLocation.latitude` 91;
  - a 65-character `userIdentifier`;
  - an `outputSchema` that is a string.
- **Accepted and ignored, billed.** An unknown field (`"foo": 1`).

**What these runs cannot tell.**
- The four `model` values gave the same citations, price and latency on these three questions. Whether they differ in answer quality, or on harder questions, is not measured here.
- `userLocation` may matter for a question whose answer depends on place. The fact question does not.

### Recipes

From the runs above.

- **Pick `model` for its name only after testing it on your questions.** Here all four were the same price and gave the same citations.
- **Want the sources too?** Add `text: true`. It is free, but it adds the full text of every citation, up to 439k characters on one question. Read them, or drop it.
- **Show the answer as it arrives:** `stream: true`. The first text came in 0.8–1.2 s, and the citations and cost arrive as their own events.
- **Language and length:** `systemPrompt` was followed in all three cases.
- **Structured answers:** `outputSchema` returns the object directly in `answer`, at the same price. Optional fields may be filled anyway.
- **Check names before sending.** A misspelled option is billed and ignored; a wrong `model` value is rejected with the list of valid ones.

</div>

<div class="lang" data-lang="ko" markdown="1">

## 한국어

<div class="warn" markdown="1">
**상태: 2026-12-19 실측**

- `/answer`의 요청 옵션 전부, OpenAPI spec 기준
- 고정 질문 세 개로 옵션 하나씩 실측: 39회, $0.170([#32](https://github.com/litkhai/notes-on-exa/issues/32))
- Answer 실습은 [Search]({{ '/search/' | relative_url }}) 의 Search 08
</div>

표는 `options/render.py` 가 [`options/inventory.json`](https://github.com/litkhai/notes-on-exa/blob/main/options/inventory.json) 에서 만듭니다. 표 읽는 법과 측정 방법은 [Options]({{ '/options/' | relative_url }}) 에 있습니다.

### spec 의 옵션

<!-- options:begin answer ko -->
spec 확인: 2026-12-24 (`exa-spec.json` 2.0.0)

#### `POST /answer` (옵션 16개)

| 옵션 | 타입 | 기본값 | 제약 | 상태 |
|---|---|---|---|---|
| `query` | string | — | ≥ 1 자; 필수 | [실측](https://github.com/litkhai/notes-on-exa/blob/main/options/results/answer-limits.json) |
| `stream` | boolean | `false` | — | [실측](https://github.com/litkhai/notes-on-exa/blob/main/options/results/answer-stream.json) |
| `text` | boolean | `false` | — | [실측](https://github.com/litkhai/notes-on-exa/blob/main/options/results/answer-text.json) |
| `model` | string | `"exa"` | `exa`, `exa-pro`, `exa-research`, `exa-fast` 중 하나 | [실측](https://github.com/litkhai/notes-on-exa/blob/main/options/results/answer-research.json) |
| `systemPrompt` | string | — | — | [실측](https://github.com/litkhai/notes-on-exa/blob/main/options/results/answer-system.json) |
| `userLocation` | string 또는 object | — | null 허용 | [실측](https://github.com/litkhai/notes-on-exa/blob/main/options/results/answer-location.json) |
| `userLocation.country` | string | — | 필수 | spec |
| `userLocation.latitude` | number | — | -90–90; 필수 | [실측](https://github.com/litkhai/notes-on-exa/blob/main/options/results/answer-limits.json) |
| `userLocation.longitude` | number | — | -180–180; 필수 | spec |
| `outputSchema` | object | — | — | [실측](https://github.com/litkhai/notes-on-exa/blob/main/options/results/answer-schema.json) |
| `outputSchema.type` | string | — | — | spec |
| `outputSchema.properties` | object | — | — | spec |
| `outputSchema.required` | array (항목 string) | — | — | spec |
| `outputSchema.description` | string | — | — | spec |
| `outputSchema.additionalProperties` | boolean | `false` | — | [실측](https://github.com/litkhai/notes-on-exa/blob/main/options/results/answer-schema.json) |
| `userIdentifier` | string | — | 1–64 자; null 허용 | [실측](https://github.com/litkhai/notes-on-exa/blob/main/options/results/answer-limits.json) |

<!-- options:end -->

### 실측

2026-12-19 02:05–02:06 UTC, 서울, Starter 플랜, Python 표준 라이브러리(SDK 미사용): 39회 호출, `costDollars` 기준 $0.170. 기록: [`options/results/answer-*.json`](https://github.com/litkhai/notes-on-exa/tree/main/options/results), 스크립트 [`options/answer_labs.py`](https://github.com/litkhai/notes-on-exa/blob/main/options/answer_labs.py).

**방법.** 고정 질문은 세 개입니다:
- 사실: *What is the latest stable version of PostgreSQL?*
- 최근: *What did the EU AI Act require of general-purpose AI model providers in 2026?*
- 비교: *How do Exa, Tavily and Brave Search APIs differ for AI agents?*

기준 요청은 `model: "exa"` 이고, 호출마다 옵션 하나만 바꿉니다. 기록한 것: 답의 길이, 인용 URL, 그중 기준 요청도 인용한 수, 지연, `costDollars`. 답 본문은 저장하지 않습니다.

**잡음.** 같은 기준 요청을 두 번 보내면 매번 같은 URL 8개를 인용했습니다. 답 길이는 달라졌습니다: 사실 질문은 100자와 58자, 나머지는 700자와 743자, 1,088자와 1,174자. 이 정도 길이 차이는 잡음입니다.

**가격.** 성공한 호출은 옵션과 관계없이 모두 $0.005 였고, `costDollars` 에는 `total` 만 있었습니다.

| 옵션 | 값 | 결과 | 지연 |
|---|---|---|---|
| `model` | `exa` (기준) | 인용 8개 | 0.9 / 1.6 / 1.5초 (사실 / 최근 / 비교) |
| | `exa-fast` | 같은 인용 8개, 길이는 잡음 범위 | 0.9 / 1.4 / 1.5초 |
| | `exa-pro` | 같은 인용 8개, 길이는 잡음 범위 | 0.9 / 1.6 / 1.5초 |
| | `exa-research` | 같은 인용 8개, 길이는 잡음 범위 | 0.9 / 1.6 / 1.5초 |
| | 생략 | spec 의 기본값인 `exa` 와 같음 | 0.9초 |
| `text` | `true` | 인용마다 페이지 전체 텍스트 `text` 가 붙음: 인용 8개에 10만 2천 / 43만 9천 / 8만 8천 자, 추가 과금 없음 | 1.1 / 1.4 / 1.8초 |
| `stream` | `true` | `text/event-stream`, OpenAI 형식의 `choices[].delta.content` 조각. 인용과 `costDollars` 는 별도 이벤트. 첫 이벤트 0.8 / 1.2 / 0.8초, 끝 1.0 / 1.6 / 1.6초, 이벤트 8 / 12 / 18개 | 스트림 없을 때와 총 시간 같음 |
| `systemPrompt` | "Answer in Korean, in at most two sentences." | 따름: 글자의 40–67% 가 한글, 답 길이 84 / 174 / 260자. 인용 8개 중 7–8개 같음 | 0.9 / 1.2 / 1.3초 |
| `outputSchema` | `answer`, `confidence`(enum), `as_of` 를 가진 객체 | `answer` 가 정확히 그 세 키를 가진 객체가 됨. 필수가 아닌 `as_of` 도 채움. 인용은 그대로 | 0.1–0.8초 증가 |
| `outputSchema.additionalProperties` | `true` | 추가 키 없음 | |
| `userLocation` | `"KR"`, 서울 객체 | 사실 질문에서 변화 없음 | |
| `userIdentifier` | `options-lab-user-1` | 받아들이고 변화 없음 | |

**경계와 잘못된 값.** 모두 사실 질문으로 확인했습니다.
- **400 으로 거절, 과금 안 됨.** 메시지가 규칙을 알려 줍니다:
  - 빈 `query`
  - `model: "bogus"`: 오류가 허용 값 네 개를 나열함
  - `userLocation.latitude` 91
  - 65자 `userIdentifier`
  - 문자열인 `outputSchema`
- **받아들이고 무시, 과금됨.** 모르는 필드(`"foo": 1`).

**이 실측으로 알 수 없는 것.**
- `model` 네 값은 이 세 질문에서 인용, 가격, 지연이 같았습니다. 답의 품질이나 더 어려운 질문에서 다른지는 재지 않았습니다.
- `userLocation` 은 장소에 따라 답이 달라지는 질문에서는 의미가 있을 수 있습니다. 사실 질문은 그렇지 않습니다.

### 레시피

위 실측 기준입니다.

- **`model` 은 이름만 보고 고르지 말고 자기 질문으로 먼저 시험하세요.** 여기서는 네 값 모두 같은 가격에 같은 인용을 돌려줬습니다.
- **출처 본문도 필요하면** `text: true` 를 붙이세요. 무료지만 인용마다 전체 텍스트가 붙어 질문 하나에 43만 9천 자까지 늘었습니다. 읽을 게 아니면 빼세요.
- **답이 오는 대로 보여 주려면:** `stream: true`. 첫 글자가 0.8–1.2초에 오고, 인용과 비용은 별도 이벤트로 옵니다.
- **언어와 길이:** `systemPrompt` 는 세 번 모두 지켜졌습니다.
- **구조화된 답:** `outputSchema` 는 같은 가격에 `answer` 자리에 객체를 바로 돌려줍니다. 선택 필드도 채워질 수 있습니다.
- **보내기 전에 이름을 확인하세요.** 옵션 이름을 잘못 쓰면 과금되고 무시됩니다. 잘못된 `model` 값은 허용 목록과 함께 거절됩니다.

</div>

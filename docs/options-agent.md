---
layout: default
title: Agent options
permalink: /options/agent/
---

# Agent options

<div class="lang" data-lang="en" markdown="1">

## English

<div class="warn" markdown="1">
**Status: spec only**

- Every request option of `/agent/runs`, from the OpenAPI spec
- None measured yet ([#33](https://github.com/litkhai/notes-on-exa/issues/33))
- `effort` above `high` costs $1 or more a run: those levels are checked by request shape only unless approved
- What the product does and the labs: [Agent]({{ '/agent/' | relative_url }})
</div>

The tables are generated from [`options/inventory.json`](https://github.com/litkhai/notes-on-exa/blob/main/options/inventory.json) by `options/render.py`; how to read them and how options are measured is on [Options]({{ '/options/' | relative_url }}).

### Options from the spec

<!-- options:begin agent en -->
Spec read: 2026-12-19 (`exa-spec.json` 2.0.0)

#### `POST /agent/runs` (15 options)

| Option | Type | Default | Limits | Status |
|---|---|---|---|---|
| `query` | string | — | ≥ 1 chars; required | spec |
| `systemPrompt` | string | — | — | spec |
| `effort` | string | `"auto"` | one of `minimal`, `low`, `medium`, `high`, `xhigh`, `auto`, `ultra` | spec |
| `input` | object | — | — | spec |
| `input.data` | array of object | — | — | spec |
| `input.exclusion` | array of object | — | — | spec |
| `outputSchema` | object | — | null allowed | spec |
| `previousRunId` | string | — | 1–200 chars | spec |
| `metadata` | object | — | — | spec |
| `dataSources` | array of object | — | ≤ 5 items | spec |
| `dataSources[].provider` | string | — | ≥ 1 chars; required | spec |
| `budget` | object | — | — | spec |
| `budget.maxCostDollars` | number | — | — | spec |
| `budget.maxDurationSeconds` | integer | — | — | spec |
| `userIdentifier` | string | — | 1–64 chars; null allowed | spec |

<!-- options:end -->

### Measured

Nothing yet.

### Recipes

Written once the options are measured.

</div>

<div class="lang" data-lang="ko" markdown="1">

## 한국어

<div class="warn" markdown="1">
**상태: spec 만 정리**

- `/agent/runs`의 요청 옵션 전부, OpenAPI spec 기준
- 아직 실측 없음([#33](https://github.com/litkhai/notes-on-exa/issues/33))
- `high` 보다 높은 `effort` 는 한 번에 $1 이상이라, 승인 없이는 요청 형태만 확인합니다
- 제품이 하는 일과 실습: [Agent]({{ '/agent/' | relative_url }})
</div>

표는 `options/render.py` 가 [`options/inventory.json`](https://github.com/litkhai/notes-on-exa/blob/main/options/inventory.json) 에서 만듭니다. 표 읽는 법과 측정 방법은 [Options]({{ '/options/' | relative_url }}) 에 있습니다.

### spec 의 옵션

<!-- options:begin agent ko -->
spec 확인: 2026-12-19 (`exa-spec.json` 2.0.0)

#### `POST /agent/runs` (옵션 15개)

| 옵션 | 타입 | 기본값 | 제약 | 상태 |
|---|---|---|---|---|
| `query` | string | — | ≥ 1 자; 필수 | spec |
| `systemPrompt` | string | — | — | spec |
| `effort` | string | `"auto"` | `minimal`, `low`, `medium`, `high`, `xhigh`, `auto`, `ultra` 중 하나 | spec |
| `input` | object | — | — | spec |
| `input.data` | array (항목 object) | — | — | spec |
| `input.exclusion` | array (항목 object) | — | — | spec |
| `outputSchema` | object | — | null 허용 | spec |
| `previousRunId` | string | — | 1–200 자 | spec |
| `metadata` | object | — | — | spec |
| `dataSources` | array (항목 object) | — | ≤ 5 개 | spec |
| `dataSources[].provider` | string | — | ≥ 1 자; 필수 | spec |
| `budget` | object | — | — | spec |
| `budget.maxCostDollars` | number | — | — | spec |
| `budget.maxDurationSeconds` | integer | — | — | spec |
| `userIdentifier` | string | — | 1–64 자; null 허용 | spec |

<!-- options:end -->

### 실측

아직 없습니다.

### 레시피

옵션을 실측한 뒤 씁니다.

</div>

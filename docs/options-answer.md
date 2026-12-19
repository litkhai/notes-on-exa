---
layout: default
title: Answer options
permalink: /options/answer/
---

# Answer options

<div class="lang" data-lang="en" markdown="1">

## English

<div class="warn" markdown="1">
**Status: spec only**

- Every request option of `/answer`, from the OpenAPI spec
- None measured yet ([#32](https://github.com/litkhai/notes-on-exa/issues/32))
- What the product does and the labs: [Answer]({{ '/answer/' | relative_url }})
</div>

The tables are generated from [`options/inventory.json`](https://github.com/litkhai/notes-on-exa/blob/main/options/inventory.json) by `options/render.py`; how to read them and how options are measured is on [Options]({{ '/options/' | relative_url }}).

### Options from the spec

<!-- options:begin answer en -->
Spec read: 2026-12-19 (`exa-spec.json` 2.0.0)

#### `POST /answer` (16 options)

| Option | Type | Default | Limits | Status |
|---|---|---|---|---|
| `query` | string | — | ≥ 1 chars; required | spec |
| `stream` | boolean | `false` | — | spec |
| `text` | boolean | `false` | — | spec |
| `model` | string | `"exa"` | one of `exa`, `exa-pro`, `exa-research`, `exa-fast` | spec |
| `systemPrompt` | string | — | — | spec |
| `userLocation` | string or object | — | null allowed | spec |
| `userLocation.country` | string | — | required | spec |
| `userLocation.latitude` | number | — | -90–90; required | spec |
| `userLocation.longitude` | number | — | -180–180; required | spec |
| `outputSchema` | object | — | — | spec |
| `outputSchema.type` | string | — | — | spec |
| `outputSchema.properties` | object | — | — | spec |
| `outputSchema.required` | array of string | — | — | spec |
| `outputSchema.description` | string | — | — | spec |
| `outputSchema.additionalProperties` | boolean | `false` | — | spec |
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

- `/answer`의 요청 옵션 전부, OpenAPI spec 기준
- 아직 실측 없음([#32](https://github.com/litkhai/notes-on-exa/issues/32))
- 제품이 하는 일과 실습: [Answer]({{ '/answer/' | relative_url }})
</div>

표는 `options/render.py` 가 [`options/inventory.json`](https://github.com/litkhai/notes-on-exa/blob/main/options/inventory.json) 에서 만듭니다. 표 읽는 법과 측정 방법은 [Options]({{ '/options/' | relative_url }}) 에 있습니다.

### spec 의 옵션

<!-- options:begin answer ko -->
spec 확인: 2026-12-19 (`exa-spec.json` 2.0.0)

#### `POST /answer` (옵션 16개)

| 옵션 | 타입 | 기본값 | 제약 | 상태 |
|---|---|---|---|---|
| `query` | string | — | ≥ 1 자; 필수 | spec |
| `stream` | boolean | `false` | — | spec |
| `text` | boolean | `false` | — | spec |
| `model` | string | `"exa"` | `exa`, `exa-pro`, `exa-research`, `exa-fast` 중 하나 | spec |
| `systemPrompt` | string | — | — | spec |
| `userLocation` | string 또는 object | — | null 허용 | spec |
| `userLocation.country` | string | — | 필수 | spec |
| `userLocation.latitude` | number | — | -90–90; 필수 | spec |
| `userLocation.longitude` | number | — | -180–180; 필수 | spec |
| `outputSchema` | object | — | — | spec |
| `outputSchema.type` | string | — | — | spec |
| `outputSchema.properties` | object | — | — | spec |
| `outputSchema.required` | array (항목 string) | — | — | spec |
| `outputSchema.description` | string | — | — | spec |
| `outputSchema.additionalProperties` | boolean | `false` | — | spec |
| `userIdentifier` | string | — | 1–64 자; null 허용 | spec |

<!-- options:end -->

### 실측

아직 없습니다.

### 레시피

옵션을 실측한 뒤 씁니다.

</div>

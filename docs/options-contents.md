---
layout: default
title: Contents options
permalink: /options/contents/
---

# Contents options

<div class="lang" data-lang="en" markdown="1">

## English

<div class="warn" markdown="1">
**Status: spec only**

- Every request option of `/contents` and `/batches`, from the OpenAPI spec
- None measured yet ([#31](https://github.com/litkhai/notes-on-exa/issues/31))
- Batch is disabled for this team ([#8](https://github.com/litkhai/notes-on-exa/issues/8)); its options are listed from the spec only
- What the product does and the labs: [Contents]({{ '/contents/' | relative_url }})
</div>

The tables are generated from [`options/inventory.json`](https://github.com/litkhai/notes-on-exa/blob/main/options/inventory.json) by `options/render.py`; how to read them and how options are measured is on [Options]({{ '/options/' | relative_url }}).

### Options from the spec

<!-- options:begin contents en -->
Spec read: 2026-12-19 (`exa-spec.json` 2.0.0)

#### `POST /contents` (36 options)

| Option | Type | Default | Limits | Status |
|---|---|---|---|---|
| `ids` | array of string | — | 1–100 items | spec |
| `urls` | array of string | — | 1–100 items | spec |
| `compliance` | string | — | one of `hipaa`; null allowed | spec |
| `userIdentifier` | string | — | 1–64 chars; null allowed | spec |
| `text` | boolean or object | — | null allowed | spec |
| `text.maxCharacters` | integer | — | 1–5000000; null allowed | spec |
| `text.includeHtmlTags` | boolean | `false` | null allowed | spec |
| `text.linkStyle` | string | — | one of `full`, `citation`; null allowed | spec |
| `text.verbosity` | string | `"compact"` | one of `compact`, `standard`, `full`; null allowed | spec |
| `text.includeSections` | array of string | — | one of `header`, `navigation`, `banner`, `body`, `sidebar`, `footer`, `metadata`; null allowed | spec |
| `text.excludeSections` | array of string | — | one of `header`, `navigation`, `banner`, `body`, `sidebar`, `footer`, `metadata`; null allowed | spec |
| `highlights` | boolean or object | — | null allowed | spec |
| `highlights.query` | string | — | null allowed | spec |
| `highlights.verbosity` | string | — | one of `low`, `medium`, `high`; null allowed; beta | spec |
| `highlights.dynamic` | boolean | — | null allowed; beta | spec |
| `highlights.maxCharacters` | integer | — | 1–1000000; null allowed | spec |
| `highlights.numSentences` | integer | — | ≥ 1; null allowed; deprecated → `maxCharacters` | spec |
| `highlights.highlightsPerUrl` | integer | — | ≥ 1; null allowed; deprecated | spec |
| `summary` | object | — | null allowed | spec |
| `summary.query` | string | — | null allowed | spec |
| `summary.schema` | object | — | null allowed | spec |
| `extras` | object | — | null allowed | spec |
| `extras.links` | integer | `0` | 0–1000; null allowed | spec |
| `extras.imageLinks` | integer | `0` | 0–1000; null allowed | spec |
| `extras.richImageLinks` | integer | `0` | 0–1000; null allowed | spec |
| `extras.richLinks` | integer | `0` | 0–1000; null allowed | spec |
| `extras.codeBlocks` | integer | `0` | 0–1000; null allowed | spec |
| `livecrawlTimeout` | integer | `10000` | ≤ 90000; null allowed | spec |
| `maxAgeHours` | integer | — | -1–720; null allowed | spec |
| `snapshotAsOf` | string | — | null allowed | spec |
| `subpages` | integer | `0` | 0–100; null allowed | spec |
| `subpageTarget` | string or array | — | null allowed | spec |
| `context` | boolean or object | — | null allowed; deprecated → `highlights`, `text` | spec |
| `context.maxCharacters` | integer | — | 1–1000000 | spec |
| `livecrawl` | string | — | one of `never`, `always`, `fallback`, `preferred`; null allowed; deprecated → `maxAgeHours` | spec |
| `crawledBeforeDate` | string | — | date-time; null allowed; deprecated → `snapshotAsOf` | spec |

#### `POST /batches` (6 options)

| Option | Type | Default | Limits | Status |
|---|---|---|---|---|
| `requests` | array of object | — | ≥ 1 items; required | spec |
| `requests[].customId` | string | — | 1–64 chars; required | spec |
| `requests[].method` | string | — | `POST`; required | spec |
| `requests[].url` | string | — | one of `/search`, `/agent/runs`; required | spec |
| `requests[].body` | object | — | required | spec |
| `metadata` | object | — | — | spec |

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

- `/contents` 와 `/batches`의 요청 옵션 전부, OpenAPI spec 기준
- 아직 실측 없음([#31](https://github.com/litkhai/notes-on-exa/issues/31))
- Batch 는 이 팀에 꺼져 있어([#8](https://github.com/litkhai/notes-on-exa/issues/8)) spec 으로만 적습니다
- 제품이 하는 일과 실습: [Contents]({{ '/contents/' | relative_url }})
</div>

표는 `options/render.py` 가 [`options/inventory.json`](https://github.com/litkhai/notes-on-exa/blob/main/options/inventory.json) 에서 만듭니다. 표 읽는 법과 측정 방법은 [Options]({{ '/options/' | relative_url }}) 에 있습니다.

### spec 의 옵션

<!-- options:begin contents ko -->
spec 확인: 2026-12-19 (`exa-spec.json` 2.0.0)

#### `POST /contents` (옵션 36개)

| 옵션 | 타입 | 기본값 | 제약 | 상태 |
|---|---|---|---|---|
| `ids` | array (항목 string) | — | 1–100 개 | spec |
| `urls` | array (항목 string) | — | 1–100 개 | spec |
| `compliance` | string | — | `hipaa` 중 하나; null 허용 | spec |
| `userIdentifier` | string | — | 1–64 자; null 허용 | spec |
| `text` | boolean 또는 object | — | null 허용 | spec |
| `text.maxCharacters` | integer | — | 1–5000000; null 허용 | spec |
| `text.includeHtmlTags` | boolean | `false` | null 허용 | spec |
| `text.linkStyle` | string | — | `full`, `citation` 중 하나; null 허용 | spec |
| `text.verbosity` | string | `"compact"` | `compact`, `standard`, `full` 중 하나; null 허용 | spec |
| `text.includeSections` | array (항목 string) | — | `header`, `navigation`, `banner`, `body`, `sidebar`, `footer`, `metadata` 중 하나; null 허용 | spec |
| `text.excludeSections` | array (항목 string) | — | `header`, `navigation`, `banner`, `body`, `sidebar`, `footer`, `metadata` 중 하나; null 허용 | spec |
| `highlights` | boolean 또는 object | — | null 허용 | spec |
| `highlights.query` | string | — | null 허용 | spec |
| `highlights.verbosity` | string | — | `low`, `medium`, `high` 중 하나; null 허용; beta | spec |
| `highlights.dynamic` | boolean | — | null 허용; beta | spec |
| `highlights.maxCharacters` | integer | — | 1–1000000; null 허용 | spec |
| `highlights.numSentences` | integer | — | ≥ 1; null 허용; 폐기 예정 → `maxCharacters` | spec |
| `highlights.highlightsPerUrl` | integer | — | ≥ 1; null 허용; 폐기 예정 | spec |
| `summary` | object | — | null 허용 | spec |
| `summary.query` | string | — | null 허용 | spec |
| `summary.schema` | object | — | null 허용 | spec |
| `extras` | object | — | null 허용 | spec |
| `extras.links` | integer | `0` | 0–1000; null 허용 | spec |
| `extras.imageLinks` | integer | `0` | 0–1000; null 허용 | spec |
| `extras.richImageLinks` | integer | `0` | 0–1000; null 허용 | spec |
| `extras.richLinks` | integer | `0` | 0–1000; null 허용 | spec |
| `extras.codeBlocks` | integer | `0` | 0–1000; null 허용 | spec |
| `livecrawlTimeout` | integer | `10000` | ≤ 90000; null 허용 | spec |
| `maxAgeHours` | integer | — | -1–720; null 허용 | spec |
| `snapshotAsOf` | string | — | null 허용 | spec |
| `subpages` | integer | `0` | 0–100; null 허용 | spec |
| `subpageTarget` | string 또는 array | — | null 허용 | spec |
| `context` | boolean 또는 object | — | null 허용; 폐기 예정 → `highlights`, `text` | spec |
| `context.maxCharacters` | integer | — | 1–1000000 | spec |
| `livecrawl` | string | — | `never`, `always`, `fallback`, `preferred` 중 하나; null 허용; 폐기 예정 → `maxAgeHours` | spec |
| `crawledBeforeDate` | string | — | date-time; null 허용; 폐기 예정 → `snapshotAsOf` | spec |

#### `POST /batches` (옵션 6개)

| 옵션 | 타입 | 기본값 | 제약 | 상태 |
|---|---|---|---|---|
| `requests` | array (항목 object) | — | ≥ 1 개; 필수 | spec |
| `requests[].customId` | string | — | 1–64 자; 필수 | spec |
| `requests[].method` | string | — | `POST`; 필수 | spec |
| `requests[].url` | string | — | `/search`, `/agent/runs` 중 하나; 필수 | spec |
| `requests[].body` | object | — | 필수 | spec |
| `metadata` | object | — | — | spec |

<!-- options:end -->

### 실측

아직 없습니다.

### 레시피

옵션을 실측한 뒤 씁니다.

</div>

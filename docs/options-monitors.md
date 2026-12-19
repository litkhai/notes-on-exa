---
layout: default
title: Monitors options
permalink: /options/monitors/
---

# Monitors options

<div class="lang" data-lang="en" markdown="1">

## English

<div class="warn" markdown="1">
**Status: spec only**

- Every request option of `/monitors`, search and URL monitors, from the OpenAPI spec
- None measured yet ([#35](https://github.com/litkhai/notes-on-exa/issues/35))
- `PATCH /monitors/{id}` takes the same fields as create and is not listed twice; Websets monitors are on the [Websets options]({{ '/options/websets/' | relative_url }}) page
- What the product does and the labs: Contents labs 04, 06 and 08 on [Contents]({{ '/contents/' | relative_url }})
</div>

The tables are generated from [`options/inventory.json`](https://github.com/litkhai/notes-on-exa/blob/main/options/inventory.json) by `options/render.py`; how to read them and how options are measured is on [Options]({{ '/options/' | relative_url }}).

### Options from the spec

<!-- options:begin monitors en -->
Spec read: 2026-12-19 (`exa-spec.json` 2.0.0)

#### `POST /monitors` (70 options)

| Option | Type | Default | Limits | Status |
|---|---|---|---|---|
| `[type=search].type` | string | — | `search` | spec |
| `[type=search].url` | any | — | — | spec |
| `[type=search].name` | string | — | — | spec |
| `[type=search].search` | object | — | required | spec |
| `[type=search].search.query` | string | — | ≥ 1 chars; required | spec |
| `[type=search].search.numResults` | integer | `10` | 1–100 | spec |
| `[type=search].search.includeDomains` | array of string | — | — | spec |
| `[type=search].search.excludeDomains` | array of string | — | — | spec |
| `[type=search].search.contents` | object | — | — | spec |
| `[type=search].search.contents.text` | boolean or object | — | — | spec |
| `[type=search].search.contents.text.maxCharacters` | integer | — | 1–1000000; null allowed | spec |
| `[type=search].search.contents.text.includeHtmlTags` | boolean | `false` | null allowed | spec |
| `[type=search].search.contents.text.verbosity` | string | `"compact"` | one of `compact`, `standard`, `full`; null allowed | spec |
| `[type=search].search.contents.text.includeSections` | array of string | — | one of `header`, `navigation`, `banner`, `body`, `sidebar`, `footer`, `metadata`; null allowed | spec |
| `[type=search].search.contents.text.excludeSections` | array of string | — | one of `header`, `navigation`, `banner`, `body`, `sidebar`, `footer`, `metadata`; null allowed | spec |
| `[type=search].search.contents.highlights` | boolean or object | — | — | spec |
| `[type=search].search.contents.highlights.query` | string | — | null allowed | spec |
| `[type=search].search.contents.highlights.verbosity` | string | — | one of `low`, `medium`, `high`; null allowed; beta | spec |
| `[type=search].search.contents.highlights.dynamic` | boolean | — | null allowed; beta | spec |
| `[type=search].search.contents.highlights.maxCharacters` | integer | — | 1–1000000; null allowed | spec |
| `[type=search].search.contents.highlights.numSentences` | integer | — | ≥ 1; null allowed; deprecated → `maxCharacters` | spec |
| `[type=search].search.contents.highlights.highlightsPerUrl` | integer | — | ≥ 1; null allowed; deprecated | spec |
| `[type=search].search.contents.summary` | boolean or object | — | — | spec |
| `[type=search].search.contents.summary.query` | string | — | null allowed | spec |
| `[type=search].search.contents.summary.maxTokens` | integer | — | ≥ 1; deprecated | spec |
| `[type=search].search.contents.extras` | object | — | — | spec |
| `[type=search].search.contents.extras.links` | integer | `0` | 0–1000; null allowed | spec |
| `[type=search].search.contents.extras.imageLinks` | integer | `0` | 0–1000; null allowed | spec |
| `[type=search].search.contents.extras.richImageLinks` | integer | `0` | 0–1000; null allowed | spec |
| `[type=search].search.contents.extras.richLinks` | integer | `0` | 0–1000; null allowed; deprecated | spec |
| `[type=search].search.contents.extras.codeBlocks` | integer | `0` | 0–1000; null allowed; deprecated | spec |
| `[type=search].search.contents.livecrawlTimeout` | integer | `10000` | ≤ 90000 | spec |
| `[type=search].search.contents.maxAgeHours` | integer | — | -1–720 | spec |
| `[type=search].search.contents.filterEmptyResults` | boolean | — | — | spec |
| `[type=search].search.contents.subpages` | integer | `0` | 0–100 | spec |
| `[type=search].search.contents.subpageTarget` | string or array | — | — | spec |
| `[type=search].search.contents.context` | boolean or object | — | deprecated → `highlights`, `text` | spec |
| `[type=search].search.contents.context.maxCharacters` | integer | — | 1–1000000 | spec |
| `[type=search].search.contents.livecrawl` | string | — | deprecated → `maxAgeHours` | spec |
| `[type=search].trigger` | object | — | — | spec |
| `[type=search].trigger.type` | string | `"interval"` | `interval`; required | spec |
| `[type=search].trigger.period` | string | — | required | spec |
| `[type=search].outputSchema` | object | — | null allowed | spec |
| `[type=search].outputSchema.type` | string | — | one of `text`, `object`; required | spec |
| `[type=search].outputSchema.description` | string | — | — | spec |
| `[type=search].outputSchema.properties` | object | — | — | spec |
| `[type=search].outputSchema.required` | array of string | — | — | spec |
| `[type=search].outputSchema.additionalProperties` | boolean | — | — | spec |
| `[type=search].metadata` | object | — | — | spec |
| `[type=search].webhook` | object | — | required | spec |
| `[type=search].webhook.url` | string | — | uri; required | spec |
| `[type=search].webhook.events` | array of string | — | one of `monitor.created`, `monitor.updated`, `monitor.deleted`, `monitor.run.created`, `monitor.run.completed` | spec |
| `[type=url].name` | string | — | — | spec |
| `[type=url].trigger` | object | — | — | spec |
| `[type=url].trigger.type` | string | `"interval"` | one of `interval`; required | spec |
| `[type=url].trigger.period` | string | — | required | spec |
| `[type=url].metadata` | object | — | — | spec |
| `[type=url].webhook` | object | — | required | spec |
| `[type=url].webhook.url` | string | — | uri; required | spec |
| `[type=url].webhook.events` | array of string | — | one of `monitor.created`, `monitor.updated`, `monitor.deleted`, `monitor.run.created`, `monitor.run.completed` | spec |
| `[type=url].type` | string | — | one of `url`; required | spec |
| `[type=url].url` | string | — | ≤ 2048 chars; uri | spec |
| `[type=url].urls` | array of string | — | 1–100 items | spec |
| `[type=url].instructions` | string | — | ≤ 4096 chars | spec |
| `[type=url].outputSchema` | object | — | null allowed | spec |
| `[type=url].outputSchema.type` | string | — | one of `text`, `object`; required | spec |
| `[type=url].outputSchema.description` | string | — | — | spec |
| `[type=url].outputSchema.properties` | object | — | — | spec |
| `[type=url].outputSchema.required` | array of string | — | — | spec |
| `[type=url].outputSchema.additionalProperties` | boolean | — | — | spec |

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

- `/monitors` 의 검색 모니터와 URL 모니터의 요청 옵션 전부, OpenAPI spec 기준
- 아직 실측 없음([#35](https://github.com/litkhai/notes-on-exa/issues/35))
- `PATCH /monitors/{id}` 는 생성과 같은 필드를 받아 두 번 적지 않습니다. Websets 모니터는 [Websets 옵션]({{ '/options/websets/' | relative_url }}) 페이지에 있습니다
- 제품이 하는 일과 실습: [Contents]({{ '/contents/' | relative_url }}) 의 Contents 실습 04, 06, 08
</div>

표는 `options/render.py` 가 [`options/inventory.json`](https://github.com/litkhai/notes-on-exa/blob/main/options/inventory.json) 에서 만듭니다. 표 읽는 법과 측정 방법은 [Options]({{ '/options/' | relative_url }}) 에 있습니다.

### spec 의 옵션

<!-- options:begin monitors ko -->
spec 확인: 2026-12-19 (`exa-spec.json` 2.0.0)

#### `POST /monitors` (옵션 70개)

| 옵션 | 타입 | 기본값 | 제약 | 상태 |
|---|---|---|---|---|
| `[type=search].type` | string | — | `search` | spec |
| `[type=search].url` | any | — | — | spec |
| `[type=search].name` | string | — | — | spec |
| `[type=search].search` | object | — | 필수 | spec |
| `[type=search].search.query` | string | — | ≥ 1 자; 필수 | spec |
| `[type=search].search.numResults` | integer | `10` | 1–100 | spec |
| `[type=search].search.includeDomains` | array (항목 string) | — | — | spec |
| `[type=search].search.excludeDomains` | array (항목 string) | — | — | spec |
| `[type=search].search.contents` | object | — | — | spec |
| `[type=search].search.contents.text` | boolean 또는 object | — | — | spec |
| `[type=search].search.contents.text.maxCharacters` | integer | — | 1–1000000; null 허용 | spec |
| `[type=search].search.contents.text.includeHtmlTags` | boolean | `false` | null 허용 | spec |
| `[type=search].search.contents.text.verbosity` | string | `"compact"` | `compact`, `standard`, `full` 중 하나; null 허용 | spec |
| `[type=search].search.contents.text.includeSections` | array (항목 string) | — | `header`, `navigation`, `banner`, `body`, `sidebar`, `footer`, `metadata` 중 하나; null 허용 | spec |
| `[type=search].search.contents.text.excludeSections` | array (항목 string) | — | `header`, `navigation`, `banner`, `body`, `sidebar`, `footer`, `metadata` 중 하나; null 허용 | spec |
| `[type=search].search.contents.highlights` | boolean 또는 object | — | — | spec |
| `[type=search].search.contents.highlights.query` | string | — | null 허용 | spec |
| `[type=search].search.contents.highlights.verbosity` | string | — | `low`, `medium`, `high` 중 하나; null 허용; beta | spec |
| `[type=search].search.contents.highlights.dynamic` | boolean | — | null 허용; beta | spec |
| `[type=search].search.contents.highlights.maxCharacters` | integer | — | 1–1000000; null 허용 | spec |
| `[type=search].search.contents.highlights.numSentences` | integer | — | ≥ 1; null 허용; 폐기 예정 → `maxCharacters` | spec |
| `[type=search].search.contents.highlights.highlightsPerUrl` | integer | — | ≥ 1; null 허용; 폐기 예정 | spec |
| `[type=search].search.contents.summary` | boolean 또는 object | — | — | spec |
| `[type=search].search.contents.summary.query` | string | — | null 허용 | spec |
| `[type=search].search.contents.summary.maxTokens` | integer | — | ≥ 1; 폐기 예정 | spec |
| `[type=search].search.contents.extras` | object | — | — | spec |
| `[type=search].search.contents.extras.links` | integer | `0` | 0–1000; null 허용 | spec |
| `[type=search].search.contents.extras.imageLinks` | integer | `0` | 0–1000; null 허용 | spec |
| `[type=search].search.contents.extras.richImageLinks` | integer | `0` | 0–1000; null 허용 | spec |
| `[type=search].search.contents.extras.richLinks` | integer | `0` | 0–1000; null 허용; 폐기 예정 | spec |
| `[type=search].search.contents.extras.codeBlocks` | integer | `0` | 0–1000; null 허용; 폐기 예정 | spec |
| `[type=search].search.contents.livecrawlTimeout` | integer | `10000` | ≤ 90000 | spec |
| `[type=search].search.contents.maxAgeHours` | integer | — | -1–720 | spec |
| `[type=search].search.contents.filterEmptyResults` | boolean | — | — | spec |
| `[type=search].search.contents.subpages` | integer | `0` | 0–100 | spec |
| `[type=search].search.contents.subpageTarget` | string 또는 array | — | — | spec |
| `[type=search].search.contents.context` | boolean 또는 object | — | 폐기 예정 → `highlights`, `text` | spec |
| `[type=search].search.contents.context.maxCharacters` | integer | — | 1–1000000 | spec |
| `[type=search].search.contents.livecrawl` | string | — | 폐기 예정 → `maxAgeHours` | spec |
| `[type=search].trigger` | object | — | — | spec |
| `[type=search].trigger.type` | string | `"interval"` | `interval`; 필수 | spec |
| `[type=search].trigger.period` | string | — | 필수 | spec |
| `[type=search].outputSchema` | object | — | null 허용 | spec |
| `[type=search].outputSchema.type` | string | — | `text`, `object` 중 하나; 필수 | spec |
| `[type=search].outputSchema.description` | string | — | — | spec |
| `[type=search].outputSchema.properties` | object | — | — | spec |
| `[type=search].outputSchema.required` | array (항목 string) | — | — | spec |
| `[type=search].outputSchema.additionalProperties` | boolean | — | — | spec |
| `[type=search].metadata` | object | — | — | spec |
| `[type=search].webhook` | object | — | 필수 | spec |
| `[type=search].webhook.url` | string | — | uri; 필수 | spec |
| `[type=search].webhook.events` | array (항목 string) | — | `monitor.created`, `monitor.updated`, `monitor.deleted`, `monitor.run.created`, `monitor.run.completed` 중 하나 | spec |
| `[type=url].name` | string | — | — | spec |
| `[type=url].trigger` | object | — | — | spec |
| `[type=url].trigger.type` | string | `"interval"` | `interval` 중 하나; 필수 | spec |
| `[type=url].trigger.period` | string | — | 필수 | spec |
| `[type=url].metadata` | object | — | — | spec |
| `[type=url].webhook` | object | — | 필수 | spec |
| `[type=url].webhook.url` | string | — | uri; 필수 | spec |
| `[type=url].webhook.events` | array (항목 string) | — | `monitor.created`, `monitor.updated`, `monitor.deleted`, `monitor.run.created`, `monitor.run.completed` 중 하나 | spec |
| `[type=url].type` | string | — | `url` 중 하나; 필수 | spec |
| `[type=url].url` | string | — | ≤ 2048 자; uri | spec |
| `[type=url].urls` | array (항목 string) | — | 1–100 개 | spec |
| `[type=url].instructions` | string | — | ≤ 4096 자 | spec |
| `[type=url].outputSchema` | object | — | null 허용 | spec |
| `[type=url].outputSchema.type` | string | — | `text`, `object` 중 하나; 필수 | spec |
| `[type=url].outputSchema.description` | string | — | — | spec |
| `[type=url].outputSchema.properties` | object | — | — | spec |
| `[type=url].outputSchema.required` | array (항목 string) | — | — | spec |
| `[type=url].outputSchema.additionalProperties` | boolean | — | — | spec |

<!-- options:end -->

### 실측

아직 없습니다.

### 레시피

옵션을 실측한 뒤 씁니다.

</div>

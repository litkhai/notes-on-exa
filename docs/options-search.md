---
layout: default
title: Search options
permalink: /options/search/
---

# Search options

<div class="lang" data-lang="en" markdown="1">

## English

<div class="warn" markdown="1">
**Status: spec only**

- Every request option of `/search` and `/findSimilar`, from the OpenAPI spec
- None measured yet ([#30](https://github.com/litkhai/notes-on-exa/issues/30))
- What the product does and the labs: [Search]({{ '/search/' | relative_url }})
</div>

The tables are generated from [`options/inventory.json`](https://github.com/litkhai/notes-on-exa/blob/main/options/inventory.json) by `options/render.py`; how to read them and how options are measured is on [Options]({{ '/options/' | relative_url }}).

### Options from the spec

<!-- options:begin search en -->
Spec read: 2026-12-19 (`exa-spec.json` 2.0.0)

#### `POST /search` (67 options)

| Option | Type | Default | Limits | Status |
|---|---|---|---|---|
| `includeDomains` | array of string | — | ≤ 1200 items; null allowed | spec |
| `excludeDomains` | array of string | — | ≤ 1200 items; null allowed | spec |
| `startPublishedDate` | string | — | date-time; null allowed | spec |
| `endPublishedDate` | string | — | date-time; null allowed | spec |
| `numResults` | integer | `10` | 1–100; null allowed | spec |
| `moderation` | boolean | `false` | null allowed | spec |
| `contents` | object | — | null allowed | spec |
| `contents.text` | boolean or object | — | null allowed | spec |
| `contents.text.maxCharacters` | integer | — | 1–1000000; null allowed | spec |
| `contents.text.includeHtmlTags` | boolean | `false` | null allowed | spec |
| `contents.text.linkStyle` | string | — | one of `full`, `citation`; null allowed | spec |
| `contents.text.verbosity` | string | `"compact"` | one of `compact`, `standard`, `full`; null allowed | spec |
| `contents.text.includeSections` | array of string | — | one of `header`, `navigation`, `banner`, `body`, `sidebar`, `footer`, `metadata`; null allowed | spec |
| `contents.text.excludeSections` | array of string | — | one of `header`, `navigation`, `banner`, `body`, `sidebar`, `footer`, `metadata`; null allowed | spec |
| `contents.highlights` | boolean or object | — | null allowed | spec |
| `contents.highlights.query` | string | — | null allowed | spec |
| `contents.highlights.verbosity` | string | — | one of `low`, `medium`, `high`; null allowed; beta | spec |
| `contents.highlights.dynamic` | boolean | — | null allowed; beta | spec |
| `contents.highlights.maxCharacters` | integer | — | 1–1000000; null allowed | spec |
| `contents.highlights.numSentences` | integer | — | ≥ 1; null allowed; deprecated → `maxCharacters` | spec |
| `contents.highlights.highlightsPerUrl` | integer | — | ≥ 1; null allowed; deprecated | spec |
| `contents.summary` | object | — | null allowed | spec |
| `contents.summary.query` | string | — | null allowed | spec |
| `contents.summary.schema` | object | — | null allowed | spec |
| `contents.extras` | object | — | null allowed | spec |
| `contents.extras.links` | integer | `0` | 0–1000; null allowed | spec |
| `contents.extras.imageLinks` | integer | `0` | 0–1000; null allowed | spec |
| `contents.extras.richImageLinks` | integer | `0` | 0–1000; null allowed | spec |
| `contents.extras.richLinks` | integer | `0` | 0–1000; null allowed; deprecated | spec |
| `contents.extras.codeBlocks` | integer | `0` | 0–1000; null allowed; deprecated | spec |
| `contents.livecrawlTimeout` | integer | `10000` | ≤ 90000; null allowed | spec |
| `contents.maxAgeHours` | integer | — | -1–720; null allowed | spec |
| `contents.snapshotAsOf` | string | — | null allowed | spec |
| `contents.context` | boolean or object | — | null allowed; deprecated → `highlights`, `text` | spec |
| `contents.context.maxCharacters` | integer | — | 1–1000000 | spec |
| `contents.livecrawl` | string | — | one of `never`, `always`, `fallback`, `preferred`; null allowed; deprecated → `maxAgeHours` | spec |
| `contents.crawledBeforeDate` | string | — | date-time; null allowed; deprecated → `snapshotAsOf` | spec |
| `contents.subpages` | integer | `0` | 0–100; null allowed; deprecated | spec |
| `contents.subpageTarget` | string or array | — | null allowed; deprecated | spec |
| `query` | string | — | ≥ 1 chars; required | spec |
| `additionalQueries` | array of string | — | 1–10 items; null allowed | spec |
| `type` | string | `"auto"` | one of `auto`, `lite`, `deep-lite`, `deep`, `instant` (legacy → `lite`), `fast` (legacy → `lite`), `deep-reasoning` (legacy → `deep`) (or another string); null allowed | spec |
| `category` | string | — | one of `company`, `publication`, `news`, `personal site`, `financial report`, `people`; null allowed | spec |
| `userLocation` | string or object | — | null allowed | spec |
| `userLocation.country` | string | — | required | spec |
| `userLocation.latitude` | number | — | -90–90; required | spec |
| `userLocation.longitude` | number | — | -180–180; required | spec |
| `compliance` | string | — | one of `hipaa`; null allowed | spec |
| `outputSchema` | object | — | null allowed | spec |
| `outputSchema.type` | string | — | one of `text`, `object`; required | spec |
| `outputSchema.description` | string | — | — | spec |
| `outputSchema.properties` | object | — | — | spec |
| `outputSchema.required` | array of string | — | — | spec |
| `outputSchema.additionalProperties` | boolean | — | — | spec |
| `objective` | string | — | ≤ 4096 chars; null allowed | spec |
| `userIdentifier` | string | — | 1–64 chars; null allowed | spec |
| `systemPrompt` | string | — | null allowed | spec |
| `decisions` | object | — | null allowed | spec |
| `decisions.questions` | object | — | required | spec |
| `decisions.decisionPrompt` | string | — | ≤ 5000 chars | spec |
| `stream` | boolean | `false` | null allowed | spec |
| `startCrawlDate` | string | — | date-time; null allowed; deprecated | spec |
| `endCrawlDate` | string | — | date-time; null allowed; deprecated | spec |
| `includeText` | array of string | — | ≤ 50 items; null allowed; deprecated | spec |
| `excludeText` | array of string | — | ≤ 50 items; null allowed; deprecated | spec |
| `context` | boolean or object | — | null allowed; deprecated → `highlights`, `text` | spec |
| `context.maxCharacters` | integer | — | 1–1000000 | spec |

#### `POST /findSimilar` (45 options)

| Option | Type | Default | Limits | Status |
|---|---|---|---|---|
| `includeDomains` | array of string | — | ≤ 1200 items; null allowed | spec |
| `excludeDomains` | array of string | — | ≤ 1200 items; null allowed | spec |
| `startPublishedDate` | string | — | date-time; null allowed | spec |
| `endPublishedDate` | string | — | date-time; null allowed | spec |
| `numResults` | integer | `10` | 1–100; null allowed | spec |
| `contents` | object | — | null allowed | spec |
| `contents.text` | boolean or object | — | null allowed | spec |
| `contents.text.maxCharacters` | integer | — | 1–1000000; null allowed | spec |
| `contents.text.includeHtmlTags` | boolean | `false` | null allowed | spec |
| `contents.text.linkStyle` | string | — | one of `full`, `citation`; null allowed | spec |
| `contents.text.verbosity` | string | `"compact"` | one of `compact`, `standard`, `full`; null allowed | spec |
| `contents.text.includeSections` | array of string | — | one of `header`, `navigation`, `banner`, `body`, `sidebar`, `footer`, `metadata`; null allowed | spec |
| `contents.text.excludeSections` | array of string | — | one of `header`, `navigation`, `banner`, `body`, `sidebar`, `footer`, `metadata`; null allowed | spec |
| `contents.highlights` | boolean or object | — | null allowed | spec |
| `contents.highlights.query` | string | — | null allowed | spec |
| `contents.highlights.verbosity` | string | — | one of `low`, `medium`, `high`; null allowed; beta | spec |
| `contents.highlights.dynamic` | boolean | — | null allowed; beta | spec |
| `contents.highlights.maxCharacters` | integer | — | 1–1000000; null allowed | spec |
| `contents.highlights.numSentences` | integer | — | ≥ 1; null allowed; deprecated → `maxCharacters` | spec |
| `contents.highlights.highlightsPerUrl` | integer | — | ≥ 1; null allowed; deprecated | spec |
| `contents.summary` | object | — | null allowed | spec |
| `contents.summary.query` | string | — | null allowed | spec |
| `contents.summary.schema` | object | — | null allowed | spec |
| `contents.extras` | object | — | null allowed | spec |
| `contents.extras.links` | integer | `0` | 0–1000; null allowed | spec |
| `contents.extras.imageLinks` | integer | `0` | 0–1000; null allowed | spec |
| `contents.extras.richImageLinks` | integer | `0` | 0–1000; null allowed | spec |
| `contents.extras.richLinks` | integer | `0` | 0–1000; null allowed; deprecated | spec |
| `contents.extras.codeBlocks` | integer | `0` | 0–1000; null allowed; deprecated | spec |
| `contents.livecrawlTimeout` | integer | `10000` | ≤ 90000; null allowed | spec |
| `contents.maxAgeHours` | integer | — | -1–720; null allowed | spec |
| `contents.snapshotAsOf` | string | — | null allowed | spec |
| `contents.context` | boolean or object | — | null allowed; deprecated → `highlights`, `text` | spec |
| `contents.context.maxCharacters` | integer | — | 1–1000000 | spec |
| `contents.livecrawl` | string | — | one of `never`, `always`, `fallback`, `preferred`; null allowed; deprecated → `maxAgeHours` | spec |
| `contents.crawledBeforeDate` | string | — | date-time; null allowed; deprecated → `snapshotAsOf` | spec |
| `contents.subpages` | integer | `0` | 0–100; null allowed; deprecated | spec |
| `contents.subpageTarget` | string or array | — | null allowed; deprecated | spec |
| `url` | string | — | ≥ 3 chars; required | spec |
| `category` | string | — | one of `company`, `publication`, `news`, `personal site`, `financial report`, `people`; null allowed | spec |
| `excludeSourceDomain` | boolean | — | null allowed | spec |
| `startCrawlDate` | string | — | date-time; null allowed; deprecated | spec |
| `endCrawlDate` | string | — | date-time; null allowed; deprecated | spec |
| `includeText` | array of string | — | ≤ 50 items; null allowed; deprecated | spec |
| `excludeText` | array of string | — | ≤ 50 items; null allowed; deprecated | spec |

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

- `/search` 와 `/findSimilar`의 요청 옵션 전부, OpenAPI spec 기준
- 아직 실측 없음([#30](https://github.com/litkhai/notes-on-exa/issues/30))
- 제품이 하는 일과 실습: [Search]({{ '/search/' | relative_url }})
</div>

표는 `options/render.py` 가 [`options/inventory.json`](https://github.com/litkhai/notes-on-exa/blob/main/options/inventory.json) 에서 만듭니다. 표 읽는 법과 측정 방법은 [Options]({{ '/options/' | relative_url }}) 에 있습니다.

### spec 의 옵션

<!-- options:begin search ko -->
spec 확인: 2026-12-19 (`exa-spec.json` 2.0.0)

#### `POST /search` (옵션 67개)

| 옵션 | 타입 | 기본값 | 제약 | 상태 |
|---|---|---|---|---|
| `includeDomains` | array (항목 string) | — | ≤ 1200 개; null 허용 | spec |
| `excludeDomains` | array (항목 string) | — | ≤ 1200 개; null 허용 | spec |
| `startPublishedDate` | string | — | date-time; null 허용 | spec |
| `endPublishedDate` | string | — | date-time; null 허용 | spec |
| `numResults` | integer | `10` | 1–100; null 허용 | spec |
| `moderation` | boolean | `false` | null 허용 | spec |
| `contents` | object | — | null 허용 | spec |
| `contents.text` | boolean 또는 object | — | null 허용 | spec |
| `contents.text.maxCharacters` | integer | — | 1–1000000; null 허용 | spec |
| `contents.text.includeHtmlTags` | boolean | `false` | null 허용 | spec |
| `contents.text.linkStyle` | string | — | `full`, `citation` 중 하나; null 허용 | spec |
| `contents.text.verbosity` | string | `"compact"` | `compact`, `standard`, `full` 중 하나; null 허용 | spec |
| `contents.text.includeSections` | array (항목 string) | — | `header`, `navigation`, `banner`, `body`, `sidebar`, `footer`, `metadata` 중 하나; null 허용 | spec |
| `contents.text.excludeSections` | array (항목 string) | — | `header`, `navigation`, `banner`, `body`, `sidebar`, `footer`, `metadata` 중 하나; null 허용 | spec |
| `contents.highlights` | boolean 또는 object | — | null 허용 | spec |
| `contents.highlights.query` | string | — | null 허용 | spec |
| `contents.highlights.verbosity` | string | — | `low`, `medium`, `high` 중 하나; null 허용; beta | spec |
| `contents.highlights.dynamic` | boolean | — | null 허용; beta | spec |
| `contents.highlights.maxCharacters` | integer | — | 1–1000000; null 허용 | spec |
| `contents.highlights.numSentences` | integer | — | ≥ 1; null 허용; 폐기 예정 → `maxCharacters` | spec |
| `contents.highlights.highlightsPerUrl` | integer | — | ≥ 1; null 허용; 폐기 예정 | spec |
| `contents.summary` | object | — | null 허용 | spec |
| `contents.summary.query` | string | — | null 허용 | spec |
| `contents.summary.schema` | object | — | null 허용 | spec |
| `contents.extras` | object | — | null 허용 | spec |
| `contents.extras.links` | integer | `0` | 0–1000; null 허용 | spec |
| `contents.extras.imageLinks` | integer | `0` | 0–1000; null 허용 | spec |
| `contents.extras.richImageLinks` | integer | `0` | 0–1000; null 허용 | spec |
| `contents.extras.richLinks` | integer | `0` | 0–1000; null 허용; 폐기 예정 | spec |
| `contents.extras.codeBlocks` | integer | `0` | 0–1000; null 허용; 폐기 예정 | spec |
| `contents.livecrawlTimeout` | integer | `10000` | ≤ 90000; null 허용 | spec |
| `contents.maxAgeHours` | integer | — | -1–720; null 허용 | spec |
| `contents.snapshotAsOf` | string | — | null 허용 | spec |
| `contents.context` | boolean 또는 object | — | null 허용; 폐기 예정 → `highlights`, `text` | spec |
| `contents.context.maxCharacters` | integer | — | 1–1000000 | spec |
| `contents.livecrawl` | string | — | `never`, `always`, `fallback`, `preferred` 중 하나; null 허용; 폐기 예정 → `maxAgeHours` | spec |
| `contents.crawledBeforeDate` | string | — | date-time; null 허용; 폐기 예정 → `snapshotAsOf` | spec |
| `contents.subpages` | integer | `0` | 0–100; null 허용; 폐기 예정 | spec |
| `contents.subpageTarget` | string 또는 array | — | null 허용; 폐기 예정 | spec |
| `query` | string | — | ≥ 1 자; 필수 | spec |
| `additionalQueries` | array (항목 string) | — | 1–10 개; null 허용 | spec |
| `type` | string | `"auto"` | `auto`, `lite`, `deep-lite`, `deep`, `instant` (레거시 → `lite`), `fast` (레거시 → `lite`), `deep-reasoning` (레거시 → `deep`) 중 하나 (또는 다른 문자열); null 허용 | spec |
| `category` | string | — | `company`, `publication`, `news`, `personal site`, `financial report`, `people` 중 하나; null 허용 | spec |
| `userLocation` | string 또는 object | — | null 허용 | spec |
| `userLocation.country` | string | — | 필수 | spec |
| `userLocation.latitude` | number | — | -90–90; 필수 | spec |
| `userLocation.longitude` | number | — | -180–180; 필수 | spec |
| `compliance` | string | — | `hipaa` 중 하나; null 허용 | spec |
| `outputSchema` | object | — | null 허용 | spec |
| `outputSchema.type` | string | — | `text`, `object` 중 하나; 필수 | spec |
| `outputSchema.description` | string | — | — | spec |
| `outputSchema.properties` | object | — | — | spec |
| `outputSchema.required` | array (항목 string) | — | — | spec |
| `outputSchema.additionalProperties` | boolean | — | — | spec |
| `objective` | string | — | ≤ 4096 자; null 허용 | spec |
| `userIdentifier` | string | — | 1–64 자; null 허용 | spec |
| `systemPrompt` | string | — | null 허용 | spec |
| `decisions` | object | — | null 허용 | spec |
| `decisions.questions` | object | — | 필수 | spec |
| `decisions.decisionPrompt` | string | — | ≤ 5000 자 | spec |
| `stream` | boolean | `false` | null 허용 | spec |
| `startCrawlDate` | string | — | date-time; null 허용; 폐기 예정 | spec |
| `endCrawlDate` | string | — | date-time; null 허용; 폐기 예정 | spec |
| `includeText` | array (항목 string) | — | ≤ 50 개; null 허용; 폐기 예정 | spec |
| `excludeText` | array (항목 string) | — | ≤ 50 개; null 허용; 폐기 예정 | spec |
| `context` | boolean 또는 object | — | null 허용; 폐기 예정 → `highlights`, `text` | spec |
| `context.maxCharacters` | integer | — | 1–1000000 | spec |

#### `POST /findSimilar` (옵션 45개)

| 옵션 | 타입 | 기본값 | 제약 | 상태 |
|---|---|---|---|---|
| `includeDomains` | array (항목 string) | — | ≤ 1200 개; null 허용 | spec |
| `excludeDomains` | array (항목 string) | — | ≤ 1200 개; null 허용 | spec |
| `startPublishedDate` | string | — | date-time; null 허용 | spec |
| `endPublishedDate` | string | — | date-time; null 허용 | spec |
| `numResults` | integer | `10` | 1–100; null 허용 | spec |
| `contents` | object | — | null 허용 | spec |
| `contents.text` | boolean 또는 object | — | null 허용 | spec |
| `contents.text.maxCharacters` | integer | — | 1–1000000; null 허용 | spec |
| `contents.text.includeHtmlTags` | boolean | `false` | null 허용 | spec |
| `contents.text.linkStyle` | string | — | `full`, `citation` 중 하나; null 허용 | spec |
| `contents.text.verbosity` | string | `"compact"` | `compact`, `standard`, `full` 중 하나; null 허용 | spec |
| `contents.text.includeSections` | array (항목 string) | — | `header`, `navigation`, `banner`, `body`, `sidebar`, `footer`, `metadata` 중 하나; null 허용 | spec |
| `contents.text.excludeSections` | array (항목 string) | — | `header`, `navigation`, `banner`, `body`, `sidebar`, `footer`, `metadata` 중 하나; null 허용 | spec |
| `contents.highlights` | boolean 또는 object | — | null 허용 | spec |
| `contents.highlights.query` | string | — | null 허용 | spec |
| `contents.highlights.verbosity` | string | — | `low`, `medium`, `high` 중 하나; null 허용; beta | spec |
| `contents.highlights.dynamic` | boolean | — | null 허용; beta | spec |
| `contents.highlights.maxCharacters` | integer | — | 1–1000000; null 허용 | spec |
| `contents.highlights.numSentences` | integer | — | ≥ 1; null 허용; 폐기 예정 → `maxCharacters` | spec |
| `contents.highlights.highlightsPerUrl` | integer | — | ≥ 1; null 허용; 폐기 예정 | spec |
| `contents.summary` | object | — | null 허용 | spec |
| `contents.summary.query` | string | — | null 허용 | spec |
| `contents.summary.schema` | object | — | null 허용 | spec |
| `contents.extras` | object | — | null 허용 | spec |
| `contents.extras.links` | integer | `0` | 0–1000; null 허용 | spec |
| `contents.extras.imageLinks` | integer | `0` | 0–1000; null 허용 | spec |
| `contents.extras.richImageLinks` | integer | `0` | 0–1000; null 허용 | spec |
| `contents.extras.richLinks` | integer | `0` | 0–1000; null 허용; 폐기 예정 | spec |
| `contents.extras.codeBlocks` | integer | `0` | 0–1000; null 허용; 폐기 예정 | spec |
| `contents.livecrawlTimeout` | integer | `10000` | ≤ 90000; null 허용 | spec |
| `contents.maxAgeHours` | integer | — | -1–720; null 허용 | spec |
| `contents.snapshotAsOf` | string | — | null 허용 | spec |
| `contents.context` | boolean 또는 object | — | null 허용; 폐기 예정 → `highlights`, `text` | spec |
| `contents.context.maxCharacters` | integer | — | 1–1000000 | spec |
| `contents.livecrawl` | string | — | `never`, `always`, `fallback`, `preferred` 중 하나; null 허용; 폐기 예정 → `maxAgeHours` | spec |
| `contents.crawledBeforeDate` | string | — | date-time; null 허용; 폐기 예정 → `snapshotAsOf` | spec |
| `contents.subpages` | integer | `0` | 0–100; null 허용; 폐기 예정 | spec |
| `contents.subpageTarget` | string 또는 array | — | null 허용; 폐기 예정 | spec |
| `url` | string | — | ≥ 3 자; 필수 | spec |
| `category` | string | — | `company`, `publication`, `news`, `personal site`, `financial report`, `people` 중 하나; null 허용 | spec |
| `excludeSourceDomain` | boolean | — | null 허용 | spec |
| `startCrawlDate` | string | — | date-time; null 허용; 폐기 예정 | spec |
| `endCrawlDate` | string | — | date-time; null 허용; 폐기 예정 | spec |
| `includeText` | array (항목 string) | — | ≤ 50 개; null 허용; 폐기 예정 | spec |
| `excludeText` | array (항목 string) | — | ≤ 50 개; null 허용; 폐기 예정 | spec |

<!-- options:end -->

### 실측

아직 없습니다.

### 레시피

옵션을 실측한 뒤 씁니다.

</div>

---
layout: default
title: Websets options
permalink: /options/websets/
---

# Websets options

<div class="lang" data-lang="en" markdown="1">

## English

<div class="warn" markdown="1">
**Status: spec only**

- Every request option of Websets, its searches, enrichments, preview, imports, webhooks and monitors, from the OpenAPI spec
- None measured yet ([#34](https://github.com/litkhai/notes-on-exa/issues/34))
- What the product does and the labs: [Websets]({{ '/websets/' | relative_url }})
</div>

The tables are generated from [`options/inventory.json`](https://github.com/litkhai/notes-on-exa/blob/main/options/inventory.json) by `options/render.py`; how to read them and how options are measured is on [Options]({{ '/options/' | relative_url }}).

### Options from the spec

<!-- options:begin websets en -->
Spec read: 2026-12-19 (`exa-spec.json` 2.0.0)

#### `POST /v0/websets` (35 options)

| Option | Type | Default | Limits | Status |
|---|---|---|---|---|
| `title` | string | — | ≥ 1 chars; null allowed | spec |
| `search` | object | — | — | spec |
| `search.query` | string | — | 1–5000 chars; required | spec |
| `search.count` | number | `10` | ≥ 1 | spec |
| `search.entity` | object | — | — | spec |
| `search.entity.type` | string | `"company"` | one of `company`, `person`, `article`, `research_paper`, `custom`; required | spec |
| `search.entity.description` | string | — | 2–200 chars; required | spec |
| `search.criteria` | array of object | — | 1–5 items | spec |
| `search.criteria[].description` | string | — | 1–1000 chars; required | spec |
| `search.maxPeoplePerCompany` | integer | — | ≥ 1 | spec |
| `search.recall` | boolean | — | — | spec |
| `search.exclude` | array of object | — | — | spec |
| `search.exclude[].source` | string | — | one of `import`, `webset`; required | spec |
| `search.exclude[].id` | string | — | ≥ 1 chars; required | spec |
| `search.scope` | array of object | — | — | spec |
| `search.scope[].source` | string | — | one of `import`, `webset`; required | spec |
| `search.scope[].id` | string | — | ≥ 1 chars; required | spec |
| `search.scope[].relationship` | object | — | — | spec |
| `search.scope[].relationship.definition` | string | — | required | spec |
| `search.scope[].relationship.limit` | number | — | 1–10; required | spec |
| `import` | array of object | — | — | spec |
| `import[].source` | string | — | one of `import`, `webset`; required | spec |
| `import[].id` | string | — | ≥ 1 chars; required | spec |
| `import[].evaluate` | boolean | — | — | spec |
| `enrichments` | array of object | — | — | spec |
| `enrichments[].description` | string | — | 1–5000 chars; required | spec |
| `enrichments[].format` | string | — | one of `text`, `date`, `number`, `options`, `email`, `phone`, `url` | spec |
| `enrichments[].options` | array of object | — | 1–150 items | spec |
| `enrichments[].options[].label` | string | — | required | spec |
| `enrichments[].metadata` | object | — | — | spec |
| `exclude` | array of object | — | — | spec |
| `exclude[].source` | string | — | one of `import`, `webset`; required | spec |
| `exclude[].id` | string | — | ≥ 1 chars; required | spec |
| `externalId` | string | — | ≤ 300 chars | spec |
| `metadata` | object | — | — | spec |

#### `POST /v0/websets/{webset}/searches` (20 options)

| Option | Type | Default | Limits | Status |
|---|---|---|---|---|
| `count` | number | — | ≥ 1; required | spec |
| `query` | string | — | 1–5000 chars; required | spec |
| `entity` | object | — | — | spec |
| `entity.type` | string | `"company"` | one of `company`, `person`, `article`, `research_paper`, `custom`; required | spec |
| `entity.description` | string | — | 2–200 chars; required | spec |
| `criteria` | array of object | — | 1–5 items | spec |
| `criteria[].description` | string | — | 1–1000 chars; required | spec |
| `maxPeoplePerCompany` | integer | — | ≥ 1 | spec |
| `exclude` | array of object | — | — | spec |
| `exclude[].source` | string | — | one of `import`, `webset`; required | spec |
| `exclude[].id` | string | — | ≥ 1 chars; required | spec |
| `scope` | array of object | — | — | spec |
| `scope[].source` | string | — | one of `import`, `webset`; required | spec |
| `scope[].id` | string | — | ≥ 1 chars; required | spec |
| `scope[].relationship` | object | — | — | spec |
| `scope[].relationship.definition` | string | — | required | spec |
| `scope[].relationship.limit` | number | — | 1–10; required | spec |
| `recall` | boolean | — | — | spec |
| `behavior` | string | `"override"` | one of `override`, `append` | spec |
| `metadata` | object | — | — | spec |

#### `POST /v0/websets/{webset}/enrichments` (5 options)

| Option | Type | Default | Limits | Status |
|---|---|---|---|---|
| `description` | string | — | 1–5000 chars; required | spec |
| `format` | string | — | one of `text`, `date`, `number`, `options`, `email`, `phone`, `url` | spec |
| `options` | array of object | — | 1–150 items | spec |
| `options[].label` | string | — | required | spec |
| `metadata` | object | — | — | spec |

#### `POST /v0/websets/preview` (6 options)

| Option | Type | Default | Limits | Status |
|---|---|---|---|---|
| `search` | object | — | required | spec |
| `search.query` | string | — | 1–5000 chars; required | spec |
| `search.entity` | object | — | — | spec |
| `search.entity.type` | string | `"company"` | one of `company`, `person`, `article`, `research_paper`, `custom`; required | spec |
| `search.entity.description` | string | — | 2–200 chars; required | spec |
| `search.count` | number | `10` | 1–10 | spec |

#### `POST /v0/imports` (10 options)

| Option | Type | Default | Limits | Status |
|---|---|---|---|---|
| `size` | number | — | ≤ 50000000; required | spec |
| `count` | number | — | required | spec |
| `title` | string | — | — | spec |
| `format` | string | — | one of `csv`; required | spec |
| `metadata` | object | — | — | spec |
| `entity` | object | — | required | spec |
| `entity.type` | string | `"company"` | one of `company`, `person`, `article`, `research_paper`, `custom`; required | spec |
| `entity.description` | string | — | 2–200 chars; required | spec |
| `csv` | object | — | — | spec |
| `csv.identifier` | integer | — | ≥ 0 | spec |

#### `POST /v0/webhooks` (3 options)

| Option | Type | Default | Limits | Status |
|---|---|---|---|---|
| `events` | array of string | — | one of `webset.created`, `webset.deleted`, `webset.paused`, `webset.idle`, `webset.search.created`, `webset.search.canceled`, `webset.search.completed`, `webset.search.updated`, `import.created`, `import.completed`, `webset.item.created`, `webset.item.enriched`, `monitor.created`, `monitor.updated`, `monitor.deleted`, `monitor.run.created`, `monitor.run.completed`, `webset.export.created`, `webset.export.completed`; 1–19 items; required | spec |
| `url` | string | — | uri; required | spec |
| `metadata` | object | — | — | spec |

#### `POST /v0/monitors` (16 options)

| Option | Type | Default | Limits | Status |
|---|---|---|---|---|
| `websetId` | string | — | required | spec |
| `cadence` | object | — | required | spec |
| `cadence.cron` | string | — | required | spec |
| `cadence.timezone` | string | `"Etc/UTC"` | — | spec |
| `behavior` | object | — | required | spec |
| `behavior.config` | object | — | required | spec |
| `behavior.config.query` | string | — | 2–10000 chars | spec |
| `behavior.config.criteria` | array of object | — | ≤ 5 items | spec |
| `behavior.config.criteria[].description` | string | — | 2–1000 chars; required | spec |
| `behavior.config.entity` | object | — | — | spec |
| `behavior.config.entity.type` | string | `"company"` | one of `company`, `person`, `article`, `research_paper`, `custom`; required | spec |
| `behavior.config.entity.description` | string | — | 2–200 chars; required | spec |
| `behavior.config.count` | number | — | required | spec |
| `behavior.config.behavior` | string | `"append"` | one of `override`, `append` | spec |
| `behavior.type` | string | `"search"` | `search`; required | spec |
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

- Webset 과 그 검색, 보강, 미리보기, imports, 웹훅, 모니터의 요청 옵션 전부, OpenAPI spec 기준
- 아직 실측 없음([#34](https://github.com/litkhai/notes-on-exa/issues/34))
- 제품이 하는 일과 실습: [Websets]({{ '/websets/' | relative_url }})
</div>

표는 `options/render.py` 가 [`options/inventory.json`](https://github.com/litkhai/notes-on-exa/blob/main/options/inventory.json) 에서 만듭니다. 표 읽는 법과 측정 방법은 [Options]({{ '/options/' | relative_url }}) 에 있습니다.

### spec 의 옵션

<!-- options:begin websets ko -->
spec 확인: 2026-12-19 (`exa-spec.json` 2.0.0)

#### `POST /v0/websets` (옵션 35개)

| 옵션 | 타입 | 기본값 | 제약 | 상태 |
|---|---|---|---|---|
| `title` | string | — | ≥ 1 자; null 허용 | spec |
| `search` | object | — | — | spec |
| `search.query` | string | — | 1–5000 자; 필수 | spec |
| `search.count` | number | `10` | ≥ 1 | spec |
| `search.entity` | object | — | — | spec |
| `search.entity.type` | string | `"company"` | `company`, `person`, `article`, `research_paper`, `custom` 중 하나; 필수 | spec |
| `search.entity.description` | string | — | 2–200 자; 필수 | spec |
| `search.criteria` | array (항목 object) | — | 1–5 개 | spec |
| `search.criteria[].description` | string | — | 1–1000 자; 필수 | spec |
| `search.maxPeoplePerCompany` | integer | — | ≥ 1 | spec |
| `search.recall` | boolean | — | — | spec |
| `search.exclude` | array (항목 object) | — | — | spec |
| `search.exclude[].source` | string | — | `import`, `webset` 중 하나; 필수 | spec |
| `search.exclude[].id` | string | — | ≥ 1 자; 필수 | spec |
| `search.scope` | array (항목 object) | — | — | spec |
| `search.scope[].source` | string | — | `import`, `webset` 중 하나; 필수 | spec |
| `search.scope[].id` | string | — | ≥ 1 자; 필수 | spec |
| `search.scope[].relationship` | object | — | — | spec |
| `search.scope[].relationship.definition` | string | — | 필수 | spec |
| `search.scope[].relationship.limit` | number | — | 1–10; 필수 | spec |
| `import` | array (항목 object) | — | — | spec |
| `import[].source` | string | — | `import`, `webset` 중 하나; 필수 | spec |
| `import[].id` | string | — | ≥ 1 자; 필수 | spec |
| `import[].evaluate` | boolean | — | — | spec |
| `enrichments` | array (항목 object) | — | — | spec |
| `enrichments[].description` | string | — | 1–5000 자; 필수 | spec |
| `enrichments[].format` | string | — | `text`, `date`, `number`, `options`, `email`, `phone`, `url` 중 하나 | spec |
| `enrichments[].options` | array (항목 object) | — | 1–150 개 | spec |
| `enrichments[].options[].label` | string | — | 필수 | spec |
| `enrichments[].metadata` | object | — | — | spec |
| `exclude` | array (항목 object) | — | — | spec |
| `exclude[].source` | string | — | `import`, `webset` 중 하나; 필수 | spec |
| `exclude[].id` | string | — | ≥ 1 자; 필수 | spec |
| `externalId` | string | — | ≤ 300 자 | spec |
| `metadata` | object | — | — | spec |

#### `POST /v0/websets/{webset}/searches` (옵션 20개)

| 옵션 | 타입 | 기본값 | 제약 | 상태 |
|---|---|---|---|---|
| `count` | number | — | ≥ 1; 필수 | spec |
| `query` | string | — | 1–5000 자; 필수 | spec |
| `entity` | object | — | — | spec |
| `entity.type` | string | `"company"` | `company`, `person`, `article`, `research_paper`, `custom` 중 하나; 필수 | spec |
| `entity.description` | string | — | 2–200 자; 필수 | spec |
| `criteria` | array (항목 object) | — | 1–5 개 | spec |
| `criteria[].description` | string | — | 1–1000 자; 필수 | spec |
| `maxPeoplePerCompany` | integer | — | ≥ 1 | spec |
| `exclude` | array (항목 object) | — | — | spec |
| `exclude[].source` | string | — | `import`, `webset` 중 하나; 필수 | spec |
| `exclude[].id` | string | — | ≥ 1 자; 필수 | spec |
| `scope` | array (항목 object) | — | — | spec |
| `scope[].source` | string | — | `import`, `webset` 중 하나; 필수 | spec |
| `scope[].id` | string | — | ≥ 1 자; 필수 | spec |
| `scope[].relationship` | object | — | — | spec |
| `scope[].relationship.definition` | string | — | 필수 | spec |
| `scope[].relationship.limit` | number | — | 1–10; 필수 | spec |
| `recall` | boolean | — | — | spec |
| `behavior` | string | `"override"` | `override`, `append` 중 하나 | spec |
| `metadata` | object | — | — | spec |

#### `POST /v0/websets/{webset}/enrichments` (옵션 5개)

| 옵션 | 타입 | 기본값 | 제약 | 상태 |
|---|---|---|---|---|
| `description` | string | — | 1–5000 자; 필수 | spec |
| `format` | string | — | `text`, `date`, `number`, `options`, `email`, `phone`, `url` 중 하나 | spec |
| `options` | array (항목 object) | — | 1–150 개 | spec |
| `options[].label` | string | — | 필수 | spec |
| `metadata` | object | — | — | spec |

#### `POST /v0/websets/preview` (옵션 6개)

| 옵션 | 타입 | 기본값 | 제약 | 상태 |
|---|---|---|---|---|
| `search` | object | — | 필수 | spec |
| `search.query` | string | — | 1–5000 자; 필수 | spec |
| `search.entity` | object | — | — | spec |
| `search.entity.type` | string | `"company"` | `company`, `person`, `article`, `research_paper`, `custom` 중 하나; 필수 | spec |
| `search.entity.description` | string | — | 2–200 자; 필수 | spec |
| `search.count` | number | `10` | 1–10 | spec |

#### `POST /v0/imports` (옵션 10개)

| 옵션 | 타입 | 기본값 | 제약 | 상태 |
|---|---|---|---|---|
| `size` | number | — | ≤ 50000000; 필수 | spec |
| `count` | number | — | 필수 | spec |
| `title` | string | — | — | spec |
| `format` | string | — | `csv` 중 하나; 필수 | spec |
| `metadata` | object | — | — | spec |
| `entity` | object | — | 필수 | spec |
| `entity.type` | string | `"company"` | `company`, `person`, `article`, `research_paper`, `custom` 중 하나; 필수 | spec |
| `entity.description` | string | — | 2–200 자; 필수 | spec |
| `csv` | object | — | — | spec |
| `csv.identifier` | integer | — | ≥ 0 | spec |

#### `POST /v0/webhooks` (옵션 3개)

| 옵션 | 타입 | 기본값 | 제약 | 상태 |
|---|---|---|---|---|
| `events` | array (항목 string) | — | `webset.created`, `webset.deleted`, `webset.paused`, `webset.idle`, `webset.search.created`, `webset.search.canceled`, `webset.search.completed`, `webset.search.updated`, `import.created`, `import.completed`, `webset.item.created`, `webset.item.enriched`, `monitor.created`, `monitor.updated`, `monitor.deleted`, `monitor.run.created`, `monitor.run.completed`, `webset.export.created`, `webset.export.completed` 중 하나; 1–19 개; 필수 | spec |
| `url` | string | — | uri; 필수 | spec |
| `metadata` | object | — | — | spec |

#### `POST /v0/monitors` (옵션 16개)

| 옵션 | 타입 | 기본값 | 제약 | 상태 |
|---|---|---|---|---|
| `websetId` | string | — | 필수 | spec |
| `cadence` | object | — | 필수 | spec |
| `cadence.cron` | string | — | 필수 | spec |
| `cadence.timezone` | string | `"Etc/UTC"` | — | spec |
| `behavior` | object | — | 필수 | spec |
| `behavior.config` | object | — | 필수 | spec |
| `behavior.config.query` | string | — | 2–10000 자 | spec |
| `behavior.config.criteria` | array (항목 object) | — | ≤ 5 개 | spec |
| `behavior.config.criteria[].description` | string | — | 2–1000 자; 필수 | spec |
| `behavior.config.entity` | object | — | — | spec |
| `behavior.config.entity.type` | string | `"company"` | `company`, `person`, `article`, `research_paper`, `custom` 중 하나; 필수 | spec |
| `behavior.config.entity.description` | string | — | 2–200 자; 필수 | spec |
| `behavior.config.count` | number | — | 필수 | spec |
| `behavior.config.behavior` | string | `"append"` | `override`, `append` 중 하나 | spec |
| `behavior.type` | string | `"search"` | `search`; 필수 | spec |
| `metadata` | object | — | — | spec |

<!-- options:end -->

### 실측

아직 없습니다.

### 레시피

옵션을 실측한 뒤 씁니다.

</div>

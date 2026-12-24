---
layout: default
title: Websets options
permalink: /options/websets/
---

# Websets options

<div class="lang" data-lang="en" markdown="1">

## English

<div class="warn" markdown="1">
**Status: measured 2026-12-19**

- Every request option of Websets, its searches, enrichments, preview, imports, webhooks and monitors, from the OpenAPI spec
- Measured one at a time with small Websets: 160 calls, 18 searches billed, $0.890, everything deleted afterwards ([#34](https://github.com/litkhai/notes-on-exa/issues/34))
- What the product does and the labs: [Websets]({{ '/websets/' | relative_url }})
</div>

The tables are generated from [`options/inventory.json`](https://github.com/litkhai/notes-on-exa/blob/main/options/inventory.json) by `options/render.py`; how to read them and how options are measured is on [Options]({{ '/options/' | relative_url }}).

### Options from the spec

<!-- options:begin websets en -->
Spec read: 2026-12-24 (`exa-spec.json` 2.0.0)

#### `POST /v0/websets` (35 options)

| Option | Type | Default | Limits | Status |
|---|---|---|---|---|
| `title` | string | — | ≥ 1 chars; null allowed | spec |
| `search` | object | — | — | [measured](https://github.com/litkhai/notes-on-exa/blob/main/options/results/websets-searches.json) |
| `search.query` | string | — | 1–5000 chars; required | spec |
| `search.count` | number | `10` | ≥ 1 | [measured](https://github.com/litkhai/notes-on-exa/blob/main/options/results/websets-limits.json) |
| `search.entity` | object | — | — | spec |
| `search.entity.type` | string | `"company"` | one of `company`, `person`, `article`, `research_paper`, `custom`; required | [measured](https://github.com/litkhai/notes-on-exa/blob/main/options/results/websets-limits.json) |
| `search.entity.description` | string | — | 2–200 chars; required | spec |
| `search.criteria` | array of object | — | 1–5 items | [measured](https://github.com/litkhai/notes-on-exa/blob/main/options/results/websets-limits.json) |
| `search.criteria[].description` | string | — | 1–1000 chars; required | spec |
| `search.maxPeoplePerCompany` | integer | — | ≥ 1 | [measured](https://github.com/litkhai/notes-on-exa/blob/main/options/results/websets-recall.json) |
| `search.recall` | boolean | — | — | [measured](https://github.com/litkhai/notes-on-exa/blob/main/options/results/websets-recall.json) |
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
| `enrichments` | array of object | — | — | [measured](https://github.com/litkhai/notes-on-exa/blob/main/options/results/websets-enrich.json) |
| `enrichments[].description` | string | — | 1–5000 chars; required | [measured](https://github.com/litkhai/notes-on-exa/blob/main/options/results/websets-enrich.json) |
| `enrichments[].format` | string | — | one of `text`, `date`, `number`, `options`, `email`, `phone`, `url` | [measured](https://github.com/litkhai/notes-on-exa/blob/main/options/results/websets-limits.json) |
| `enrichments[].options` | array of object | — | 1–150 items | [measured](https://github.com/litkhai/notes-on-exa/blob/main/options/results/websets-limits.json) |
| `enrichments[].options[].label` | string | — | required | [measured](https://github.com/litkhai/notes-on-exa/blob/main/options/results/websets-enrich.json) |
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
| `exclude` | array of object | — | — | [measured](https://github.com/litkhai/notes-on-exa/blob/main/options/results/websets-searches.json) |
| `exclude[].source` | string | — | one of `import`, `webset`; required | spec |
| `exclude[].id` | string | — | ≥ 1 chars; required | spec |
| `scope` | array of object | — | — | spec |
| `scope[].source` | string | — | one of `import`, `webset`; required | spec |
| `scope[].id` | string | — | ≥ 1 chars; required | spec |
| `scope[].relationship` | object | — | — | [measured](https://github.com/litkhai/notes-on-exa/blob/main/options/results/websets-scope.json) |
| `scope[].relationship.definition` | string | — | required | spec |
| `scope[].relationship.limit` | number | — | 1–10; required | spec |
| `recall` | boolean | — | — | spec |
| `behavior` | string | `"override"` | one of `override`, `append` | [measured](https://github.com/litkhai/notes-on-exa/blob/main/options/results/websets-searches.json) |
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
| `search.entity` | object | — | — | [measured](https://github.com/litkhai/notes-on-exa/blob/main/options/results/websets-preview.json) |
| `search.entity.type` | string | `"company"` | one of `company`, `person`, `article`, `research_paper`, `custom`; required | [measured](https://github.com/litkhai/notes-on-exa/blob/main/options/results/websets-preview.json) |
| `search.entity.description` | string | — | 2–200 chars; required | spec |
| `search.count` | number | `10` | 1–10 | [measured](https://github.com/litkhai/notes-on-exa/blob/main/options/results/websets-preview.json) |

#### `POST /v0/imports` (10 options)

| Option | Type | Default | Limits | Status |
|---|---|---|---|---|
| `size` | number | — | ≤ 50000000; required | [measured](https://github.com/litkhai/notes-on-exa/blob/main/options/results/websets-imports.json) |
| `count` | number | — | required | spec |
| `title` | string | — | — | spec |
| `format` | string | — | one of `csv`; required | [measured](https://github.com/litkhai/notes-on-exa/blob/main/options/results/websets-imports.json) |
| `metadata` | object | — | — | spec |
| `entity` | object | — | required | spec |
| `entity.type` | string | `"company"` | one of `company`, `person`, `article`, `research_paper`, `custom`; required | spec |
| `entity.description` | string | — | 2–200 chars; required | spec |
| `csv` | object | — | — | spec |
| `csv.identifier` | integer | — | ≥ 0 | [measured](https://github.com/litkhai/notes-on-exa/blob/main/options/results/websets-imports.json) |

#### `POST /v0/webhooks` (3 options)

| Option | Type | Default | Limits | Status |
|---|---|---|---|---|
| `events` | array of string | — | one of `webset.created`, `webset.deleted`, `webset.paused`, `webset.idle`, `webset.search.created`, `webset.search.canceled`, `webset.search.completed`, `webset.search.updated`, `import.created`, `import.completed`, `webset.item.created`, `webset.item.enriched`, `monitor.created`, `monitor.updated`, `monitor.deleted`, `monitor.run.created`, `monitor.run.completed`, `webset.export.created`, `webset.export.completed`; 1–19 items; required | [measured](https://github.com/litkhai/notes-on-exa/blob/main/options/results/websets-webhooks.json) |
| `url` | string | — | uri; required | [measured](https://github.com/litkhai/notes-on-exa/blob/main/options/results/websets-webhooks.json) |
| `metadata` | object | — | — | spec |

#### `POST /v0/monitors` (16 options)

| Option | Type | Default | Limits | Status |
|---|---|---|---|---|
| `websetId` | string | — | required | spec |
| `cadence` | object | — | required | [measured](https://github.com/litkhai/notes-on-exa/blob/main/options/results/websets-monitors.json) |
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
| `behavior.config.count` | number | — | required | [measured](https://github.com/litkhai/notes-on-exa/blob/main/options/results/websets-monitors.json) |
| `behavior.config.behavior` | string | `"append"` | one of `override`, `append` | spec |
| `behavior.type` | string | `"search"` | `search`; required | spec |
| `metadata` | object | — | — | spec |

<!-- options:end -->

### Measured

Run 2026-12-19 03:21–03:31 UTC from Seoul, Starter plan, Python standard library (no SDK). There were 160 calls, 18 searches billed, $0.890 by the `costDollars` on each search, against the $0.60 estimate and the $1.00 cap. Records: [`options/results/websets-*.json`](https://github.com/litkhai/notes-on-exa/tree/main/options/results), script [`options/websets_labs.py`](https://github.com/litkhai/notes-on-exa/blob/main/options/websets_labs.py). Every Webset, import, webhook and monitor created was deleted, and each deletion was checked with a 404. The names of people returned by person searches are not stored.

**Method.**
- **Query.** Agent lab 02's query (*companies that sell a web search API built for AI agents or LLM applications*) with one criterion and `count: 2`, except where the option changes them.
- **Recorded per Webset.** Time to `idle`, candidates analysed and found, items, criteria results, enrichment fields filled, and every `costDollars` in the Webset.

**Noise.** The baseline sent twice found two companies each time, with one name in common, in 23–25 s for $0.036–$0.040, after analysing 48 candidates. Which two companies come back is not stable, so the table compares counts, time and cost, not names.

**Price.** Only searches carry `costDollars`. Preview, imports, webhooks, monitors and reads carried none. A 2-item search cost $0.025–$0.05; the cost rises with the number of candidates analysed.

| Option | Value | Result | Time, cost |
|---|---|---|---|
| `search` | baseline, twice | 2 of 2 found, 48 analysed | 23–25 s, $0.036–$0.040 |
| `search.entity.type` | `person` | 2 people found, 50 analysed | 23 s, $0.048 |
| | `article` | **0 found after 590 analysed** | 33 s, $0.122 |
| | `research_paper` | 2 papers, 42 analysed | 23 s, $0.025 |
| | `custom` ("an open-source LLM inference engine") | 0 analysed, 0 found | 13 s, $0.018 |
| `search.criteria` | none | 2 found, 48 analysed | 23 s, $0.045 |
| | five | 2 found, every criterion `yes` for both | 23 s, $0.049 |
| `search.recall` | `true` | 2 found, plus an estimate of the total: about 180 (100–280, confidence medium) with its reasoning | 23 s, $0.026 |
| `search.maxPeoplePerCompany` | 1, `count: 3`, people | 3 people found | 23 s, $0.087 |
| `enrichments` | `text`, `date`, `number`, `options`, `url` | `text`, `options` and `url` filled for both items; `date` (founded) and `number` (employees) empty for both | 32 s, $0.054 |
| `behavior` (new search on a Webset) | `append` | 2 more items, 4 in all; 384 analysed, since the first two had to be skipped | 23 s, $0.072 |
| | `override` | the items replaced by the new 2 | 23 s, $0.036 |
| `exclude` | another Webset (2 companies) | Neither excluded company came back | 23 s, $0.090 |
| `scope[].relationship` | founders of the companies in the Webset, `append` | 400: the entity (`person`) differs from the Webset's (`company`); `override` is required. Not measured further | free |
| `/v0/websets/preview` | four entity types; entity left out | The entity type is echoed back, or `company` when left out; two criteria generated, no items, no cost | free |
| | `count` 10 / 11 | 10 accepted; 11 rejected, maximum 10 | free |
| `/v0/imports` | a 3-row CSV with `metadata` | Upload URL returned, `PUT` 200, `completed` with 3 rows, `metadata` echoed | free |
| `/v0/webhooks` | one event; all 19 events | Created with a `secret`, which a read-back does not return | free |
| | `url` with `http://` | **Accepted** and active (deleted at once). Monitors reject it | free |
| `/v0/monitors` | `cron: "0 9 1 1 *"`, `timezone: Asia/Seoul` | `enabled`, `nextRunAt` 2027-01-01 00:00 UTC, which is 09:00 in Seoul. Deleted before it ran | free |
| | `cron: "bogus"`; `count` left out | 400: cron must be valid and run at most once a day; `count` is required | free |

**Rejected, free.** Every Websets error names the field and the bound: `search.count` 0 (minimum 1), six criteria (maximum 5), 151 options (maximum 150), import `size` over 50,000,000, import `format` other than `csv`, 20 webhook events (maximum 19), an unknown event (the list of 19). An unknown entity type returns only *Invalid input*. **An unknown field is rejected** (`Unrecognized key: "foo"`), as on Agent.

**Not measured.** `email` and `phone` enrichments, `search.scope` with `override`, `import` into a Webset, `externalId`, and the `PATCH` and cancel endpoints. Quality is not judged.

### Recipes

From the runs above.

- **Start with `preview`.** It is free, shows the entity type and the criteria Exa would use, and caps `count` at 10.
- **Keep counts small until the criteria work.** Cost follows the candidates analysed: an `article` search that found nothing still analysed 590 and cost three times the baseline.
- **Use `recall: true` for a sizing question.** It returned an estimate of how many items exist, with a range, for less than the baseline.
- **`append` costs more than the first search.** The new search must analyse past the items already found (384 against 48 candidates here).
- **Use `exclude` for lists you already have.** Items from the excluded Webset did not come back.
- **Expect empty `date` and `number` enrichments** on small companies, and check them before relying on a column.
- **Set `timezone` on monitors.** `cadence.cron` is read in that zone, and a schedule that runs more than once a day is rejected.
- **Webhooks: keep the `secret` from the create response.** It is not returned again. Use `https`, although `http` is accepted here.

</div>

<div class="lang" data-lang="ko" markdown="1">

## 한국어

<div class="warn" markdown="1">
**상태: 2026-12-19 실측**

- Webset 과 그 검색, 보강, 미리보기, imports, 웹훅, 모니터의 요청 옵션 전부, OpenAPI spec 기준
- 작은 Webset 으로 옵션 하나씩 실측: 호출 160회, 과금 검색 18회, $0.890, 끝난 뒤 모두 삭제([#34](https://github.com/litkhai/notes-on-exa/issues/34))
- 제품이 하는 일과 실습: [Websets]({{ '/websets/' | relative_url }})
</div>

표는 `options/render.py` 가 [`options/inventory.json`](https://github.com/litkhai/notes-on-exa/blob/main/options/inventory.json) 에서 만듭니다. 표 읽는 법과 측정 방법은 [Options]({{ '/options/' | relative_url }}) 에 있습니다.

### spec 의 옵션

<!-- options:begin websets ko -->
spec 확인: 2026-12-24 (`exa-spec.json` 2.0.0)

#### `POST /v0/websets` (옵션 35개)

| 옵션 | 타입 | 기본값 | 제약 | 상태 |
|---|---|---|---|---|
| `title` | string | — | ≥ 1 자; null 허용 | spec |
| `search` | object | — | — | [실측](https://github.com/litkhai/notes-on-exa/blob/main/options/results/websets-searches.json) |
| `search.query` | string | — | 1–5000 자; 필수 | spec |
| `search.count` | number | `10` | ≥ 1 | [실측](https://github.com/litkhai/notes-on-exa/blob/main/options/results/websets-limits.json) |
| `search.entity` | object | — | — | spec |
| `search.entity.type` | string | `"company"` | `company`, `person`, `article`, `research_paper`, `custom` 중 하나; 필수 | [실측](https://github.com/litkhai/notes-on-exa/blob/main/options/results/websets-limits.json) |
| `search.entity.description` | string | — | 2–200 자; 필수 | spec |
| `search.criteria` | array (항목 object) | — | 1–5 개 | [실측](https://github.com/litkhai/notes-on-exa/blob/main/options/results/websets-limits.json) |
| `search.criteria[].description` | string | — | 1–1000 자; 필수 | spec |
| `search.maxPeoplePerCompany` | integer | — | ≥ 1 | [실측](https://github.com/litkhai/notes-on-exa/blob/main/options/results/websets-recall.json) |
| `search.recall` | boolean | — | — | [실측](https://github.com/litkhai/notes-on-exa/blob/main/options/results/websets-recall.json) |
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
| `enrichments` | array (항목 object) | — | — | [실측](https://github.com/litkhai/notes-on-exa/blob/main/options/results/websets-enrich.json) |
| `enrichments[].description` | string | — | 1–5000 자; 필수 | [실측](https://github.com/litkhai/notes-on-exa/blob/main/options/results/websets-enrich.json) |
| `enrichments[].format` | string | — | `text`, `date`, `number`, `options`, `email`, `phone`, `url` 중 하나 | [실측](https://github.com/litkhai/notes-on-exa/blob/main/options/results/websets-limits.json) |
| `enrichments[].options` | array (항목 object) | — | 1–150 개 | [실측](https://github.com/litkhai/notes-on-exa/blob/main/options/results/websets-limits.json) |
| `enrichments[].options[].label` | string | — | 필수 | [실측](https://github.com/litkhai/notes-on-exa/blob/main/options/results/websets-enrich.json) |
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
| `exclude` | array (항목 object) | — | — | [실측](https://github.com/litkhai/notes-on-exa/blob/main/options/results/websets-searches.json) |
| `exclude[].source` | string | — | `import`, `webset` 중 하나; 필수 | spec |
| `exclude[].id` | string | — | ≥ 1 자; 필수 | spec |
| `scope` | array (항목 object) | — | — | spec |
| `scope[].source` | string | — | `import`, `webset` 중 하나; 필수 | spec |
| `scope[].id` | string | — | ≥ 1 자; 필수 | spec |
| `scope[].relationship` | object | — | — | [실측](https://github.com/litkhai/notes-on-exa/blob/main/options/results/websets-scope.json) |
| `scope[].relationship.definition` | string | — | 필수 | spec |
| `scope[].relationship.limit` | number | — | 1–10; 필수 | spec |
| `recall` | boolean | — | — | spec |
| `behavior` | string | `"override"` | `override`, `append` 중 하나 | [실측](https://github.com/litkhai/notes-on-exa/blob/main/options/results/websets-searches.json) |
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
| `search.entity` | object | — | — | [실측](https://github.com/litkhai/notes-on-exa/blob/main/options/results/websets-preview.json) |
| `search.entity.type` | string | `"company"` | `company`, `person`, `article`, `research_paper`, `custom` 중 하나; 필수 | [실측](https://github.com/litkhai/notes-on-exa/blob/main/options/results/websets-preview.json) |
| `search.entity.description` | string | — | 2–200 자; 필수 | spec |
| `search.count` | number | `10` | 1–10 | [실측](https://github.com/litkhai/notes-on-exa/blob/main/options/results/websets-preview.json) |

#### `POST /v0/imports` (옵션 10개)

| 옵션 | 타입 | 기본값 | 제약 | 상태 |
|---|---|---|---|---|
| `size` | number | — | ≤ 50000000; 필수 | [실측](https://github.com/litkhai/notes-on-exa/blob/main/options/results/websets-imports.json) |
| `count` | number | — | 필수 | spec |
| `title` | string | — | — | spec |
| `format` | string | — | `csv` 중 하나; 필수 | [실측](https://github.com/litkhai/notes-on-exa/blob/main/options/results/websets-imports.json) |
| `metadata` | object | — | — | spec |
| `entity` | object | — | 필수 | spec |
| `entity.type` | string | `"company"` | `company`, `person`, `article`, `research_paper`, `custom` 중 하나; 필수 | spec |
| `entity.description` | string | — | 2–200 자; 필수 | spec |
| `csv` | object | — | — | spec |
| `csv.identifier` | integer | — | ≥ 0 | [실측](https://github.com/litkhai/notes-on-exa/blob/main/options/results/websets-imports.json) |

#### `POST /v0/webhooks` (옵션 3개)

| 옵션 | 타입 | 기본값 | 제약 | 상태 |
|---|---|---|---|---|
| `events` | array (항목 string) | — | `webset.created`, `webset.deleted`, `webset.paused`, `webset.idle`, `webset.search.created`, `webset.search.canceled`, `webset.search.completed`, `webset.search.updated`, `import.created`, `import.completed`, `webset.item.created`, `webset.item.enriched`, `monitor.created`, `monitor.updated`, `monitor.deleted`, `monitor.run.created`, `monitor.run.completed`, `webset.export.created`, `webset.export.completed` 중 하나; 1–19 개; 필수 | [실측](https://github.com/litkhai/notes-on-exa/blob/main/options/results/websets-webhooks.json) |
| `url` | string | — | uri; 필수 | [실측](https://github.com/litkhai/notes-on-exa/blob/main/options/results/websets-webhooks.json) |
| `metadata` | object | — | — | spec |

#### `POST /v0/monitors` (옵션 16개)

| 옵션 | 타입 | 기본값 | 제약 | 상태 |
|---|---|---|---|---|
| `websetId` | string | — | 필수 | spec |
| `cadence` | object | — | 필수 | [실측](https://github.com/litkhai/notes-on-exa/blob/main/options/results/websets-monitors.json) |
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
| `behavior.config.count` | number | — | 필수 | [실측](https://github.com/litkhai/notes-on-exa/blob/main/options/results/websets-monitors.json) |
| `behavior.config.behavior` | string | `"append"` | `override`, `append` 중 하나 | spec |
| `behavior.type` | string | `"search"` | `search`; 필수 | spec |
| `metadata` | object | — | — | spec |

<!-- options:end -->

### 실측

2026-12-19 03:21–03:31 UTC, 서울, Starter 플랜, Python 표준 라이브러리(SDK 미사용). 호출 160회, 과금된 검색 18회였고, 검색마다 붙은 `costDollars` 기준 $0.890 입니다. 견적은 $0.60, 상한은 $1.00 이었습니다. 기록: [`options/results/websets-*.json`](https://github.com/litkhai/notes-on-exa/tree/main/options/results), 스크립트 [`options/websets_labs.py`](https://github.com/litkhai/notes-on-exa/blob/main/options/websets_labs.py). 만든 Webset, import, 웹훅, 모니터는 모두 지웠고, 지울 때마다 404 로 확인했습니다. 사람 검색이 돌려준 사람 이름은 저장하지 않았습니다.

**방법.**
- **질의.** 옵션이 바꾸지 않는 한 Agent 실습 02 의 질의(*AI 에이전트나 LLM 앱용 웹 검색 API 를 파는 회사*)에 기준 하나, `count: 2`.
- **Webset 마다 기록한 것.** `idle` 까지 걸린 시간, 분석한 후보와 찾은 수, 항목, 기준 결과, 채워진 보강 필드, Webset 안의 모든 `costDollars`.

**잡음.** 기준 실행을 두 번 보내면 두 번 다 회사 둘을 찾았지만 겹친 이름은 하나였고, 23–25초에 $0.036–$0.040, 후보 48개를 분석했습니다. 어떤 회사가 나오는지는 안정적이지 않으므로 표는 이름이 아니라 수, 시간, 비용을 비교합니다.

**가격.** `costDollars` 는 검색에만 붙었습니다. 미리보기, imports, 웹훅, 모니터, 읽기에는 없었습니다. 항목 2개짜리 검색은 $0.025–$0.05 였고, 분석한 후보가 많을수록 비쌌습니다.

| 옵션 | 값 | 결과 | 시간, 비용 |
|---|---|---|---|
| `search` | 기준, 두 번 | 2개 중 2개, 후보 48개 분석 | 23–25초, $0.036–$0.040 |
| `search.entity.type` | `person` | 사람 2명, 후보 50개 | 23초, $0.048 |
| | `article` | **후보 590개를 분석하고 0개** | 33초, $0.122 |
| | `research_paper` | 논문 2편, 후보 42개 | 23초, $0.025 |
| | `custom`("오픈소스 LLM 추론 엔진") | 분석 0, 찾음 0 | 13초, $0.018 |
| `search.criteria` | 없음 | 2개, 후보 48개 | 23초, $0.045 |
| | 다섯 개 | 2개, 둘 다 모든 기준 `yes` | 23초, $0.049 |
| `search.recall` | `true` | 2개와 함께 전체 수 추정: 약 180(100–280, 신뢰도 medium)과 그 근거 | 23초, $0.026 |
| `search.maxPeoplePerCompany` | 1, `count: 3`, 사람 | 사람 3명 | 23초, $0.087 |
| `enrichments` | `text`, `date`, `number`, `options`, `url` | 두 항목 모두 `text`, `options`, `url` 은 채워졌고 `date`(설립일), `number`(직원 수)는 비어 있음 | 32초, $0.054 |
| `behavior`(Webset 위의 새 검색) | `append` | 2개 더해 4개. 앞의 둘을 건너뛰어야 해서 후보 384개 분석 | 23초, $0.072 |
| | `override` | 항목이 새 2개로 바뀜 | 23초, $0.036 |
| `exclude` | 다른 Webset(회사 2곳) | 뺀 회사는 둘 다 나오지 않음 | 23초, $0.090 |
| `scope[].relationship` | Webset 안 회사의 창업자, `append` | 400: 엔티티(`person`)가 Webset 의 엔티티(`company`)와 달라 `override` 가 필요. 더 재지 않음 | 무료 |
| `/v0/websets/preview` | 엔티티 타입 넷, 엔티티 생략 | 보낸 엔티티 타입을 그대로, 생략하면 `company`. 기준 둘을 만들고 항목과 비용은 없음 | 무료 |
| | `count` 10 / 11 | 10 은 받고 11 은 거절, 최대 10 | 무료 |
| `/v0/imports` | `metadata` 를 붙인 3행 CSV | 업로드 URL 반환, `PUT` 200, 3행으로 `completed`, `metadata` 그대로 | 무료 |
| `/v0/webhooks` | 이벤트 하나, 19개 전부 | `secret` 과 함께 생성. 다시 읽으면 `secret` 이 없음 | 무료 |
| | `http://` `url` | **받아들여** 활성화(바로 지움). Monitors 는 거절 | 무료 |
| `/v0/monitors` | `cron: "0 9 1 1 *"`, `timezone: Asia/Seoul` | `enabled`, `nextRunAt` 2027-01-01 00:00 UTC, 서울 09:00. 실행 전에 지움 | 무료 |
| | `cron: "bogus"`, `count` 생략 | 400: cron 은 유효하고 하루 한 번 이하여야 하며, `count` 는 필수 | 무료 |

**거절, 무료.** Websets 오류는 모두 필드와 한도를 알려 줍니다: `search.count` 0(최소 1), 기준 6개(최대 5), 선택지 151개(최대 150), 50,000,000 넘는 import `size`, `csv` 가 아닌 import `format`, 웹훅 이벤트 20개(최대 19), 모르는 이벤트(19개 목록). 모르는 엔티티 타입만 *Invalid input* 뿐입니다. Agent 처럼 **모르는 필드는 거절됩니다**(`Unrecognized key: "foo"`).

**재지 않은 것.** `email`, `phone` 보강, `override` 로 보내는 `search.scope`, Webset 으로의 `import`, `externalId`, `PATCH` 와 취소 엔드포인트. 품질은 판단하지 않았습니다.

### 레시피

위 실측 기준입니다.

- **`preview` 로 시작하세요.** 무료이고, Exa 가 쓸 엔티티 타입과 기준을 보여 주며, `count` 는 10 까지입니다.
- **기준이 맞을 때까지 수를 작게 두세요.** 비용은 분석한 후보 수를 따릅니다. 아무것도 못 찾은 `article` 검색도 후보 590개를 분석해 기준의 세 배가 들었습니다.
- **규모를 묻는다면 `recall: true` 를 쓰세요.** 기준보다 싸게, 항목이 몇 개쯤 있는지 범위와 함께 추정해 줬습니다.
- **`append` 는 첫 검색보다 비쌉니다.** 이미 찾은 항목을 넘어 분석해야 해서(여기서는 후보 48개 대신 384개).
- **이미 가진 목록은 `exclude` 로 빼세요.** 뺀 Webset 의 항목은 다시 나오지 않았습니다.
- **작은 회사의 `date`, `number` 보강은 비어 있을 수 있습니다.** 그 열에 기대기 전에 확인하세요.
- **모니터에는 `timezone` 을 넣으세요.** `cadence.cron` 은 그 시간대로 읽히고, 하루 두 번 이상 도는 일정은 거절됩니다.
- **웹훅의 `secret` 은 생성 응답에서 보관하세요.** 다시 주지 않습니다. 여기서 `http` 도 받아들였지만 `https` 를 쓰세요.

</div>

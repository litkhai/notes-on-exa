---
layout: default
title: Monitors options
permalink: /options/monitors/
---

# Monitors options

<div class="lang" data-lang="en" markdown="1">

## English

<div class="warn" markdown="1">
**Status: measured 2026-12-19**

- Every request option of `/monitors`, search and URL monitors, from the OpenAPI spec
- Measured one at a time: 17 runs triggered by hand, $0.112, every monitor deleted afterwards ([#35](https://github.com/litkhai/notes-on-exa/issues/35))
- `PATCH /monitors/{id}` takes the same fields as create and is not listed twice; Websets monitors are on the [Websets options]({{ '/options/websets/' | relative_url }}) page
- What the product does and the labs: Contents labs 04, 06 and 08 on [Contents]({{ '/contents/' | relative_url }})
</div>

The tables are generated from [`options/inventory.json`](https://github.com/litkhai/notes-on-exa/blob/main/options/inventory.json) by `options/render.py`; how to read them and how options are measured is on [Options]({{ '/options/' | relative_url }}).

### Options from the spec

<!-- options:begin monitors en -->
Spec read: 2026-12-24 (`exa-spec.json` 2.0.0)

#### `POST /monitors` (70 options)

| Option | Type | Default | Limits | Status |
|---|---|---|---|---|
| `[type=search].type` | string | — | `search` | [measured](https://github.com/litkhai/notes-on-exa/blob/main/options/results/monitors-limits.json) |
| `[type=search].url` | any | — | — | spec |
| `[type=search].name` | string | — | — | [measured](https://github.com/litkhai/notes-on-exa/blob/main/options/results/monitors-meta.json) |
| `[type=search].search` | object | — | required | [measured](https://github.com/litkhai/notes-on-exa/blob/main/options/results/monitors-baseline.json) |
| `[type=search].search.query` | string | — | ≥ 1 chars; required | spec |
| `[type=search].search.numResults` | integer | `10` | 1–100 | [measured](https://github.com/litkhai/notes-on-exa/blob/main/options/results/monitors-search.json) |
| `[type=search].search.includeDomains` | array of string | — | — | [measured](https://github.com/litkhai/notes-on-exa/blob/main/options/results/monitors-search.json) |
| `[type=search].search.excludeDomains` | array of string | — | — | [measured](https://github.com/litkhai/notes-on-exa/blob/main/options/results/monitors-search.json) |
| `[type=search].search.contents` | object | — | — | spec |
| `[type=search].search.contents.text` | boolean or object | — | — | spec |
| `[type=search].search.contents.text.maxCharacters` | integer | — | 1–1000000; null allowed | [measured](https://github.com/litkhai/notes-on-exa/blob/main/options/results/monitors-contents.json) |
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
| `[type=search].search.contents.summary` | boolean or object | — | — | [measured](https://github.com/litkhai/notes-on-exa/blob/main/options/results/monitors-contents.json) |
| `[type=search].search.contents.summary.query` | string | — | null allowed | spec |
| `[type=search].search.contents.summary.maxTokens` | integer | — | ≥ 1; deprecated | spec |
| `[type=search].search.contents.extras` | object | — | — | spec |
| `[type=search].search.contents.extras.links` | integer | `0` | 0–1000; null allowed | [measured](https://github.com/litkhai/notes-on-exa/blob/main/options/results/monitors-contents.json) |
| `[type=search].search.contents.extras.imageLinks` | integer | `0` | 0–1000; null allowed | spec |
| `[type=search].search.contents.extras.richImageLinks` | integer | `0` | 0–1000; null allowed | spec |
| `[type=search].search.contents.extras.richLinks` | integer | `0` | 0–1000; null allowed; deprecated | spec |
| `[type=search].search.contents.extras.codeBlocks` | integer | `0` | 0–1000; null allowed; deprecated | spec |
| `[type=search].search.contents.livecrawlTimeout` | integer | `10000` | ≤ 90000 | spec |
| `[type=search].search.contents.maxAgeHours` | integer | — | -1–720 | [measured](https://github.com/litkhai/notes-on-exa/blob/main/options/results/monitors-contents.json) |
| `[type=search].search.contents.filterEmptyResults` | boolean | — | — | [measured](https://github.com/litkhai/notes-on-exa/blob/main/options/results/monitors-contents.json) |
| `[type=search].search.contents.subpages` | integer | `0` | 0–100 | spec |
| `[type=search].search.contents.subpageTarget` | string or array | — | — | spec |
| `[type=search].search.contents.context` | boolean or object | — | deprecated → `highlights`, `text` | spec |
| `[type=search].search.contents.context.maxCharacters` | integer | — | 1–1000000 | spec |
| `[type=search].search.contents.livecrawl` | string | — | deprecated → `maxAgeHours` | spec |
| `[type=search].trigger` | object | — | — | spec |
| `[type=search].trigger.type` | string | `"interval"` | `interval`; required | spec |
| `[type=search].trigger.period` | string | — | required | [measured](https://github.com/litkhai/notes-on-exa/blob/main/options/results/monitors-trigger.json) |
| `[type=search].outputSchema` | object | — | null allowed | [measured](https://github.com/litkhai/notes-on-exa/blob/main/options/results/monitors-schema.json) |
| `[type=search].outputSchema.type` | string | — | one of `text`, `object`; required | spec |
| `[type=search].outputSchema.description` | string | — | — | spec |
| `[type=search].outputSchema.properties` | object | — | — | spec |
| `[type=search].outputSchema.required` | array of string | — | — | spec |
| `[type=search].outputSchema.additionalProperties` | boolean | — | — | spec |
| `[type=search].metadata` | object | — | — | [measured](https://github.com/litkhai/notes-on-exa/blob/main/options/results/monitors-meta.json) |
| `[type=search].webhook` | object | — | required | [measured](https://github.com/litkhai/notes-on-exa/blob/main/options/results/monitors-limits.json) |
| `[type=search].webhook.url` | string | — | uri; required | [measured](https://github.com/litkhai/notes-on-exa/blob/main/options/results/monitors-limits.json) |
| `[type=search].webhook.events` | array of string | — | one of `monitor.created`, `monitor.updated`, `monitor.deleted`, `monitor.run.created`, `monitor.run.completed` | [measured](https://github.com/litkhai/notes-on-exa/blob/main/options/results/monitors-meta.json) |
| `[type=url].name` | string | — | — | spec |
| `[type=url].trigger` | object | — | — | spec |
| `[type=url].trigger.type` | string | `"interval"` | one of `interval`; required | spec |
| `[type=url].trigger.period` | string | — | required | spec |
| `[type=url].metadata` | object | — | — | spec |
| `[type=url].webhook` | object | — | required | spec |
| `[type=url].webhook.url` | string | — | uri; required | spec |
| `[type=url].webhook.events` | array of string | — | one of `monitor.created`, `monitor.updated`, `monitor.deleted`, `monitor.run.created`, `monitor.run.completed` | spec |
| `[type=url].type` | string | — | one of `url`; required | spec |
| `[type=url].url` | string | — | ≤ 2048 chars; uri | [measured](https://github.com/litkhai/notes-on-exa/blob/main/options/results/monitors-url.json) |
| `[type=url].urls` | array of string | — | 1–100 items | [measured](https://github.com/litkhai/notes-on-exa/blob/main/options/results/monitors-url.json) |
| `[type=url].instructions` | string | — | ≤ 4096 chars | [measured](https://github.com/litkhai/notes-on-exa/blob/main/options/results/monitors-url.json) |
| `[type=url].outputSchema` | object | — | null allowed | [measured](https://github.com/litkhai/notes-on-exa/blob/main/options/results/monitors-url.json) |
| `[type=url].outputSchema.type` | string | — | one of `text`, `object`; required | spec |
| `[type=url].outputSchema.description` | string | — | — | spec |
| `[type=url].outputSchema.properties` | object | — | — | spec |
| `[type=url].outputSchema.required` | array of string | — | — | spec |
| `[type=url].outputSchema.additionalProperties` | boolean | — | — | spec |

<!-- options:end -->

### Measured

Run 2026-12-19 03:21–03:28 UTC from Seoul, Starter plan, Python standard library (no SDK). There were 25 monitors created, 17 runs triggered by hand and 8 rejected requests. A run carries no `costDollars`; the dashboard billed them $0.112 in all. Records: [`options/results/monitors-*.json`](https://github.com/litkhai/notes-on-exa/tree/main/options/results), script [`options/monitors_labs.py`](https://github.com/litkhai/notes-on-exa/blob/main/options/monitors_labs.py). Every monitor was deleted after its one run, and each deletion was checked with a 404; none was left on a schedule.

**Method.**
- **Search monitors.** The query of Contents lab 08 (*new releases of open-source LLM inference engines such as vLLM, SGLang and llama.cpp*), `numResults: 5`, highlights, a webhook to this site, one option changed at a time.
- **URL monitors.** Three public pages: a PostgreSQL docs page, the Wikipedia article on the EU AI Act, and exa.ai.
- **Recorded per run.** Status, duration, results, the characters of text, highlights and summaries, links, the `output.content` and its grounding.

**Noise.** The baseline run twice took 16.5 s both times and returned 4 and 3 results, where 5 were asked for, with an `output.content` text of 330–410 characters and one grounding entry.

**Price.** A run carries no `costDollars`; the dashboard's Requests page lists each run as an ordinary request on the API key ([`monitors-dashboard.json`](https://github.com/litkhai/notes-on-exa/blob/main/options/results/monitors-dashboard.json)). A search monitor run is one `fast` search: $0.007, $0.012 with summaries, $0.017 with `numResults: 20` (the dashboard shows 20 results; the run returned 11). A URL monitor run is a `/contents` call at $0.001 a page. The pricing page's $2 per 1,000 requests did not apply to any run here. Creating, reading and deleting monitors was free.

| Option | Value | Result | Duration |
|---|---|---|---|
| `search` | baseline, twice | 4 and 3 of 5 results, highlights, a short `content` text | 16.5 s |
| `search.numResults` | 1 / 20 | 1 result; 11 results for 20 | 11.2 s / 65.1 s |
| `search.includeDomains` | `github.com` | 3 results, all on github.com | 21.8 s |
| `search.excludeDomains` | `github.com` | 3 results, none on github.com | 27.2 s |
| `search.contents.text.maxCharacters` | 1000 | 4 results of exactly 1,000 characters; no highlights, since `contents` was replaced | 22.5 s |
| `search.contents.summary` | `true` | Summaries on all 4 results, 1,338 characters in all | 27.7 s |
| `search.contents.extras.links` | 3 | 6 links over 4 results | 27.4 s |
| `search.contents.filterEmptyResults` | `true` | 3 results | 27.4 s |
| `search.contents.maxAgeHours` | 0 | 5 results | 21.9 s |
| `outputSchema` | `text` | `content` text, 351 characters | 16.5 s |
| | `object` (project, version, date) | `content` an object with those three keys; 1 result, 3 grounding entries | 16.8 s |
| `trigger.period` | `1h`, `1d`, `7d`, `2w` | Accepted; **`nextRunAt` null in every create response** | not run |
| | `30m`, `bogus` | 400 | free |
| `name`, `metadata` | set | Echoed back | not run |
| `webhook.events` | all five; left out | Accepted; left out, the monitor shows no events | not run |
| `[type=url].url` | one page | 1 result; no text, highlights or `content` | 6.0 s |
| `[type=url].urls` | three pages | 3 results, the same shape | 5.9 s |
| `[type=url].instructions` | changes to provider obligations | 1 result, no `content` on this first run | 6.0 s |
| `[type=url].outputSchema` | `object` (changed, summary) | 1 result, no `content` on this first run | 5.9 s |

**Rejected, free.** No `webhook`, an `http` webhook URL, 101 `urls`, `numResults` 101, an unknown `type`, a URL monitor with no URL and a `period` under an hour each returned 400 with only `Validation failed` and `INVALID_REQUEST`, without the field. **An unknown field is accepted**: `"foo": 1` created the monitor.

**Not measured.** `PATCH`, pausing, a scheduled run, `search.contents.subpages`, the beta highlight options and the `type` of search inside a monitor. What a URL monitor's later runs report when a page changes is in [Contents 10]({{ '/contents/' | relative_url }}).

### Recipes

From the runs above.

- **Budget a search monitor run as one `fast` search.** $0.007 at 5 results; summaries and more results raise it, as on `/search`. A URL monitor costs $0.001 a page.
- **Trigger once by hand after creating.** A new monitor reports no `nextRunAt`, so a manual run is the way to see its output straight away.
- **Expect fewer results than `numResults`.** 5 asked gave 3–4; 20 gave 11.
- **Use `outputSchema` `object` for a field you will act on.** It returned the fields asked for, with grounding.
- **Set `contents` in full.** Setting `text` alone replaced the default highlights.
- **Use domain filters to split sources.** `includeDomains` and `excludeDomains` were followed exactly.
- **A URL monitor's first run is a baseline.** It returned the pages without `content`, even with `instructions` and an `outputSchema`.
- **Check field names yourself.** An unknown field is accepted silently, and the error for a bad value does not name the field.

</div>

<div class="lang" data-lang="ko" markdown="1">

## 한국어

<div class="warn" markdown="1">
**상태: 2026-12-19 실측**

- `/monitors` 의 검색 모니터와 URL 모니터의 요청 옵션 전부, OpenAPI spec 기준
- 옵션 하나씩 실측: 수동 실행 17회, $0.112, 끝난 뒤 모니터 모두 삭제([#35](https://github.com/litkhai/notes-on-exa/issues/35))
- `PATCH /monitors/{id}` 는 생성과 같은 필드를 받아 두 번 적지 않습니다. Websets 모니터는 [Websets 옵션]({{ '/options/websets/' | relative_url }}) 페이지에 있습니다
- 제품이 하는 일과 실습: [Contents]({{ '/contents/' | relative_url }}) 의 Contents 실습 04, 06, 08
</div>

표는 `options/render.py` 가 [`options/inventory.json`](https://github.com/litkhai/notes-on-exa/blob/main/options/inventory.json) 에서 만듭니다. 표 읽는 법과 측정 방법은 [Options]({{ '/options/' | relative_url }}) 에 있습니다.

### spec 의 옵션

<!-- options:begin monitors ko -->
spec 확인: 2026-12-24 (`exa-spec.json` 2.0.0)

#### `POST /monitors` (옵션 70개)

| 옵션 | 타입 | 기본값 | 제약 | 상태 |
|---|---|---|---|---|
| `[type=search].type` | string | — | `search` | [실측](https://github.com/litkhai/notes-on-exa/blob/main/options/results/monitors-limits.json) |
| `[type=search].url` | any | — | — | spec |
| `[type=search].name` | string | — | — | [실측](https://github.com/litkhai/notes-on-exa/blob/main/options/results/monitors-meta.json) |
| `[type=search].search` | object | — | 필수 | [실측](https://github.com/litkhai/notes-on-exa/blob/main/options/results/monitors-baseline.json) |
| `[type=search].search.query` | string | — | ≥ 1 자; 필수 | spec |
| `[type=search].search.numResults` | integer | `10` | 1–100 | [실측](https://github.com/litkhai/notes-on-exa/blob/main/options/results/monitors-search.json) |
| `[type=search].search.includeDomains` | array (항목 string) | — | — | [실측](https://github.com/litkhai/notes-on-exa/blob/main/options/results/monitors-search.json) |
| `[type=search].search.excludeDomains` | array (항목 string) | — | — | [실측](https://github.com/litkhai/notes-on-exa/blob/main/options/results/monitors-search.json) |
| `[type=search].search.contents` | object | — | — | spec |
| `[type=search].search.contents.text` | boolean 또는 object | — | — | spec |
| `[type=search].search.contents.text.maxCharacters` | integer | — | 1–1000000; null 허용 | [실측](https://github.com/litkhai/notes-on-exa/blob/main/options/results/monitors-contents.json) |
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
| `[type=search].search.contents.summary` | boolean 또는 object | — | — | [실측](https://github.com/litkhai/notes-on-exa/blob/main/options/results/monitors-contents.json) |
| `[type=search].search.contents.summary.query` | string | — | null 허용 | spec |
| `[type=search].search.contents.summary.maxTokens` | integer | — | ≥ 1; 폐기 예정 | spec |
| `[type=search].search.contents.extras` | object | — | — | spec |
| `[type=search].search.contents.extras.links` | integer | `0` | 0–1000; null 허용 | [실측](https://github.com/litkhai/notes-on-exa/blob/main/options/results/monitors-contents.json) |
| `[type=search].search.contents.extras.imageLinks` | integer | `0` | 0–1000; null 허용 | spec |
| `[type=search].search.contents.extras.richImageLinks` | integer | `0` | 0–1000; null 허용 | spec |
| `[type=search].search.contents.extras.richLinks` | integer | `0` | 0–1000; null 허용; 폐기 예정 | spec |
| `[type=search].search.contents.extras.codeBlocks` | integer | `0` | 0–1000; null 허용; 폐기 예정 | spec |
| `[type=search].search.contents.livecrawlTimeout` | integer | `10000` | ≤ 90000 | spec |
| `[type=search].search.contents.maxAgeHours` | integer | — | -1–720 | [실측](https://github.com/litkhai/notes-on-exa/blob/main/options/results/monitors-contents.json) |
| `[type=search].search.contents.filterEmptyResults` | boolean | — | — | [실측](https://github.com/litkhai/notes-on-exa/blob/main/options/results/monitors-contents.json) |
| `[type=search].search.contents.subpages` | integer | `0` | 0–100 | spec |
| `[type=search].search.contents.subpageTarget` | string 또는 array | — | — | spec |
| `[type=search].search.contents.context` | boolean 또는 object | — | 폐기 예정 → `highlights`, `text` | spec |
| `[type=search].search.contents.context.maxCharacters` | integer | — | 1–1000000 | spec |
| `[type=search].search.contents.livecrawl` | string | — | 폐기 예정 → `maxAgeHours` | spec |
| `[type=search].trigger` | object | — | — | spec |
| `[type=search].trigger.type` | string | `"interval"` | `interval`; 필수 | spec |
| `[type=search].trigger.period` | string | — | 필수 | [실측](https://github.com/litkhai/notes-on-exa/blob/main/options/results/monitors-trigger.json) |
| `[type=search].outputSchema` | object | — | null 허용 | [실측](https://github.com/litkhai/notes-on-exa/blob/main/options/results/monitors-schema.json) |
| `[type=search].outputSchema.type` | string | — | `text`, `object` 중 하나; 필수 | spec |
| `[type=search].outputSchema.description` | string | — | — | spec |
| `[type=search].outputSchema.properties` | object | — | — | spec |
| `[type=search].outputSchema.required` | array (항목 string) | — | — | spec |
| `[type=search].outputSchema.additionalProperties` | boolean | — | — | spec |
| `[type=search].metadata` | object | — | — | [실측](https://github.com/litkhai/notes-on-exa/blob/main/options/results/monitors-meta.json) |
| `[type=search].webhook` | object | — | 필수 | [실측](https://github.com/litkhai/notes-on-exa/blob/main/options/results/monitors-limits.json) |
| `[type=search].webhook.url` | string | — | uri; 필수 | [실측](https://github.com/litkhai/notes-on-exa/blob/main/options/results/monitors-limits.json) |
| `[type=search].webhook.events` | array (항목 string) | — | `monitor.created`, `monitor.updated`, `monitor.deleted`, `monitor.run.created`, `monitor.run.completed` 중 하나 | [실측](https://github.com/litkhai/notes-on-exa/blob/main/options/results/monitors-meta.json) |
| `[type=url].name` | string | — | — | spec |
| `[type=url].trigger` | object | — | — | spec |
| `[type=url].trigger.type` | string | `"interval"` | `interval` 중 하나; 필수 | spec |
| `[type=url].trigger.period` | string | — | 필수 | spec |
| `[type=url].metadata` | object | — | — | spec |
| `[type=url].webhook` | object | — | 필수 | spec |
| `[type=url].webhook.url` | string | — | uri; 필수 | spec |
| `[type=url].webhook.events` | array (항목 string) | — | `monitor.created`, `monitor.updated`, `monitor.deleted`, `monitor.run.created`, `monitor.run.completed` 중 하나 | spec |
| `[type=url].type` | string | — | `url` 중 하나; 필수 | spec |
| `[type=url].url` | string | — | ≤ 2048 자; uri | [실측](https://github.com/litkhai/notes-on-exa/blob/main/options/results/monitors-url.json) |
| `[type=url].urls` | array (항목 string) | — | 1–100 개 | [실측](https://github.com/litkhai/notes-on-exa/blob/main/options/results/monitors-url.json) |
| `[type=url].instructions` | string | — | ≤ 4096 자 | [실측](https://github.com/litkhai/notes-on-exa/blob/main/options/results/monitors-url.json) |
| `[type=url].outputSchema` | object | — | null 허용 | [실측](https://github.com/litkhai/notes-on-exa/blob/main/options/results/monitors-url.json) |
| `[type=url].outputSchema.type` | string | — | `text`, `object` 중 하나; 필수 | spec |
| `[type=url].outputSchema.description` | string | — | — | spec |
| `[type=url].outputSchema.properties` | object | — | — | spec |
| `[type=url].outputSchema.required` | array (항목 string) | — | — | spec |
| `[type=url].outputSchema.additionalProperties` | boolean | — | — | spec |

<!-- options:end -->

### 실측

2026-12-19 03:21–03:28 UTC, 서울, Starter 플랜, Python 표준 라이브러리(SDK 미사용). 모니터 25개를 만들어 손으로 17회 실행했고, 거절된 요청이 8회였습니다. 실행에는 `costDollars` 가 없고, 대시보드 기준 합계 $0.112 입니다. 기록: [`options/results/monitors-*.json`](https://github.com/litkhai/notes-on-exa/tree/main/options/results), 스크립트 [`options/monitors_labs.py`](https://github.com/litkhai/notes-on-exa/blob/main/options/monitors_labs.py). 모니터는 한 번 실행한 뒤 모두 지웠고 지울 때마다 404 로 확인했습니다. 일정이 남은 모니터는 없습니다.

**방법.**
- **검색 모니터.** Contents 실습 08 의 질의(*vLLM, SGLang, llama.cpp 같은 오픈소스 LLM 추론 엔진의 새 릴리스*), `numResults: 5`, 하이라이트, 이 사이트로 가는 웹훅. 옵션은 한 번에 하나만 바꿈.
- **URL 모니터.** 공개 페이지 세 개: PostgreSQL 문서 페이지, EU AI Act 위키백과 문서, exa.ai.
- **실행마다 기록한 것.** 상태, 시간, 결과 수, 본문·하이라이트·요약 글자 수, 링크, `output.content` 와 근거.

**잡음.** 기준을 두 번 실행하면 두 번 다 16.5초였고, 5개를 요청했는데 결과는 4개와 3개였습니다. `output.content` 텍스트는 330–410자, 근거는 하나였습니다.

**가격.** 실행에는 `costDollars` 가 없고, 대시보드의 Requests 페이지에 실행마다 API 키의 일반 요청으로 나옵니다([`monitors-dashboard.json`](https://github.com/litkhai/notes-on-exa/blob/main/options/results/monitors-dashboard.json)). 검색 모니터 실행은 `fast` 검색 1회: $0.007, 요약을 넣으면 $0.012, `numResults: 20` 이면 $0.017(대시보드는 결과 20개, 실행이 돌려준 것은 11개). URL 모니터 실행은 페이지당 $0.001 인 `/contents` 호출입니다. 가격표의 요청 1천 건당 $2 는 여기의 어떤 실행에도 적용되지 않았습니다. 모니터를 만들고 읽고 지우는 것은 무료였습니다.

| 옵션 | 값 | 결과 | 시간 |
|---|---|---|---|
| `search` | 기준, 두 번 | 5개 중 4개와 3개, 하이라이트, 짧은 `content` 텍스트 | 16.5초 |
| `search.numResults` | 1 / 20 | 1개. 20 에는 11개 | 11.2초 / 65.1초 |
| `search.includeDomains` | `github.com` | 3개, 모두 github.com | 21.8초 |
| `search.excludeDomains` | `github.com` | 3개, github.com 없음 | 27.2초 |
| `search.contents.text.maxCharacters` | 1000 | 정확히 1,000자짜리 결과 4개. `contents` 를 통째로 바꿔 하이라이트는 없음 | 22.5초 |
| `search.contents.summary` | `true` | 결과 4개 모두 요약, 합계 1,338자 | 27.7초 |
| `search.contents.extras.links` | 3 | 결과 4개에 링크 6개 | 27.4초 |
| `search.contents.filterEmptyResults` | `true` | 3개 | 27.4초 |
| `search.contents.maxAgeHours` | 0 | 5개 | 21.9초 |
| `outputSchema` | `text` | `content` 텍스트 351자 | 16.5초 |
| | `object`(project, version, date) | `content` 가 그 세 키를 가진 객체. 결과 1개, 근거 3개 | 16.8초 |
| `trigger.period` | `1h`, `1d`, `7d`, `2w` | 받아들임. **생성 응답의 `nextRunAt` 은 모두 null** | 실행 안 함 |
| | `30m`, `bogus` | 400 | 무료 |
| `name`, `metadata` | 지정 | 그대로 돌려줌 | 실행 안 함 |
| `webhook.events` | 다섯 개 전부, 생략 | 받아들임. 생략하면 이벤트가 없다고 나옴 | 실행 안 함 |
| `[type=url].url` | 페이지 하나 | 1개. 본문, 하이라이트, `content` 없음 | 6.0초 |
| `[type=url].urls` | 페이지 셋 | 3개, 같은 모양 | 5.9초 |
| `[type=url].instructions` | 제공자 의무의 변경 | 1개, 이 첫 실행에는 `content` 없음 | 6.0초 |
| `[type=url].outputSchema` | `object`(changed, summary) | 1개, 이 첫 실행에는 `content` 없음 | 5.9초 |

**거절, 무료.** `webhook` 없음, `http` 웹훅 URL, `urls` 101개, `numResults` 101, 모르는 `type`, URL 없는 URL 모니터, 한 시간 미만의 `period` 는 모두 필드 이름 없이 `Validation failed`, `INVALID_REQUEST` 만 돌려줬습니다. **모르는 필드는 받아들입니다**: `"foo": 1` 로도 모니터가 만들어졌습니다.

**재지 않은 것.** `PATCH`, 일시 정지, 일정에 따른 실행, `search.contents.subpages`, 베타 하이라이트 옵션, 모니터 안의 검색 `type`. 페이지가 바뀌었을 때 URL 모니터의 이후 실행이 무엇을 알려 주는지는 [Contents 10]({{ '/contents/' | relative_url }})에 있습니다.

### 레시피

위 실측 기준입니다.

- **검색 모니터 실행은 `fast` 검색 1회로 잡으세요.** 결과 5개면 $0.007 이고, `/search` 처럼 요약과 결과 수가 늘면 올라갑니다. URL 모니터는 페이지당 $0.001 입니다.
- **만든 뒤 손으로 한 번 실행하세요.** 새 모니터는 `nextRunAt` 을 알려 주지 않으니, 결과를 바로 보려면 수동 실행이 방법입니다.
- **`numResults` 보다 적게 나온다고 보세요.** 5 를 요청하면 3–4개, 20 이면 11개였습니다.
- **행동으로 옮길 필드는 `outputSchema` `object` 로 받으세요.** 요청한 필드를 근거와 함께 돌려줬습니다.
- **`contents` 는 전부 적으세요.** `text` 만 넣으니 기본 하이라이트가 사라졌습니다.
- **출처를 나눌 때는 도메인 필터를 쓰세요.** `includeDomains`, `excludeDomains` 는 정확히 지켜졌습니다.
- **URL 모니터의 첫 실행은 기준점입니다.** `instructions` 와 `outputSchema` 가 있어도 `content` 없이 페이지만 돌려줬습니다.
- **필드 이름은 직접 확인하세요.** 모르는 필드는 조용히 받아들여지고, 잘못된 값의 오류도 필드를 알려 주지 않습니다.

</div>

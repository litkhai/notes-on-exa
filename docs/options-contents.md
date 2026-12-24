---
layout: default
title: Contents options
permalink: /options/contents/
---

# Contents options

<div class="lang" data-lang="en" markdown="1">

## English

<div class="warn" markdown="1">
**Status: measured 2026-12-19**

- Every request option of `/contents` and `/batches`, from the OpenAPI spec
- Measured one at a time on three fixed pages: 67 calls, $0.160 ([#31](https://github.com/litkhai/notes-on-exa/issues/31))
- Batch is still disabled for this team (403, [#8](https://github.com/litkhai/notes-on-exa/issues/8)); its options are listed from the spec only
- What the product does and the labs: [Contents]({{ '/contents/' | relative_url }})
</div>

The tables are generated from [`options/inventory.json`](https://github.com/litkhai/notes-on-exa/blob/main/options/inventory.json) by `options/render.py`; how to read them and how options are measured is on [Options]({{ '/options/' | relative_url }}).

### Options from the spec

<!-- options:begin contents en -->
Spec read: 2026-12-24 (`exa-spec.json` 2.0.0)

#### `POST /contents` (36 options)

| Option | Type | Default | Limits | Status |
|---|---|---|---|---|
| `ids` | array of string | — | 1–100 items | [measured](https://github.com/litkhai/notes-on-exa/blob/main/options/results/contents-ids.json) |
| `urls` | array of string | — | 1–100 items | [measured](https://github.com/litkhai/notes-on-exa/blob/main/options/results/contents-limits.json) |
| `compliance` | string | — | one of `hipaa`; null allowed | [measured](https://github.com/litkhai/notes-on-exa/blob/main/options/results/contents-access.json) |
| `userIdentifier` | string | — | 1–64 chars; null allowed | [measured](https://github.com/litkhai/notes-on-exa/blob/main/options/results/contents-limits.json) |
| `text` | boolean or object | — | null allowed | [measured](https://github.com/litkhai/notes-on-exa/blob/main/options/results/contents-baseline.json) |
| `text.maxCharacters` | integer | — | 1–5000000; null allowed | [measured](https://github.com/litkhai/notes-on-exa/blob/main/options/results/contents-text.json) |
| `text.includeHtmlTags` | boolean | `false` | null allowed | [measured](https://github.com/litkhai/notes-on-exa/blob/main/options/results/contents-text.json) |
| `text.linkStyle` | string | — | one of `full`, `citation`; null allowed | [measured](https://github.com/litkhai/notes-on-exa/blob/main/options/results/contents-text.json) |
| `text.verbosity` | string | `"compact"` | one of `compact`, `standard`, `full`; null allowed | [measured](https://github.com/litkhai/notes-on-exa/blob/main/options/results/contents-text.json) |
| `text.includeSections` | array of string | — | one of `header`, `navigation`, `banner`, `body`, `sidebar`, `footer`, `metadata`; null allowed | [measured](https://github.com/litkhai/notes-on-exa/blob/main/options/results/contents-text.json) |
| `text.excludeSections` | array of string | — | one of `header`, `navigation`, `banner`, `body`, `sidebar`, `footer`, `metadata`; null allowed | [measured](https://github.com/litkhai/notes-on-exa/blob/main/options/results/contents-text.json) |
| `highlights` | boolean or object | — | null allowed | [measured](https://github.com/litkhai/notes-on-exa/blob/main/options/results/contents-highlights.json) |
| `highlights.query` | string | — | null allowed | [measured](https://github.com/litkhai/notes-on-exa/blob/main/options/results/contents-highlights.json) |
| `highlights.verbosity` | string | — | one of `low`, `medium`, `high`; null allowed; beta | [measured](https://github.com/litkhai/notes-on-exa/blob/main/options/results/search-highlights-ga.json) |
| `highlights.dynamic` | boolean | — | null allowed; beta | [measured](https://github.com/litkhai/notes-on-exa/blob/main/options/results/contents-highlights.json) |
| `highlights.maxCharacters` | integer | — | 1–1000000; null allowed | [measured](https://github.com/litkhai/notes-on-exa/blob/main/options/results/contents-highlights.json) |
| `highlights.numSentences` | integer | — | ≥ 1; null allowed; deprecated → `maxCharacters` | [measured](https://github.com/litkhai/notes-on-exa/blob/main/options/results/contents-deprecated.json) |
| `highlights.highlightsPerUrl` | integer | — | ≥ 1; null allowed; deprecated | [measured](https://github.com/litkhai/notes-on-exa/blob/main/options/results/contents-deprecated.json) |
| `summary` | object | — | null allowed | [measured](https://github.com/litkhai/notes-on-exa/blob/main/options/results/contents-summary.json) |
| `summary.query` | string | — | null allowed | [measured](https://github.com/litkhai/notes-on-exa/blob/main/options/results/contents-summary.json) |
| `summary.schema` | object | — | null allowed | [measured](https://github.com/litkhai/notes-on-exa/blob/main/options/results/contents-summary.json) |
| `extras` | object | — | null allowed | spec |
| `extras.links` | integer | `0` | 0–1000; null allowed | [measured](https://github.com/litkhai/notes-on-exa/blob/main/options/results/contents-limits.json) |
| `extras.imageLinks` | integer | `0` | 0–1000; null allowed | [measured](https://github.com/litkhai/notes-on-exa/blob/main/options/results/contents-extras.json) |
| `extras.richImageLinks` | integer | `0` | 0–1000; null allowed | [measured](https://github.com/litkhai/notes-on-exa/blob/main/options/results/contents-extras.json) |
| `extras.richLinks` | integer | `0` | 0–1000; null allowed | [measured](https://github.com/litkhai/notes-on-exa/blob/main/options/results/contents-deprecated.json) |
| `extras.codeBlocks` | integer | `0` | 0–1000; null allowed | [measured](https://github.com/litkhai/notes-on-exa/blob/main/options/results/contents-deprecated.json) |
| `livecrawlTimeout` | integer | `10000` | ≤ 90000; null allowed | [measured](https://github.com/litkhai/notes-on-exa/blob/main/options/results/contents-limits.json) |
| `maxAgeHours` | integer | — | -1–720; null allowed | [measured](https://github.com/litkhai/notes-on-exa/blob/main/options/results/contents-limits.json) |
| `snapshotAsOf` | string | — | null allowed | [measured](https://github.com/litkhai/notes-on-exa/blob/main/options/results/contents-access.json) |
| `subpages` | integer | `0` | 0–100; null allowed | [measured](https://github.com/litkhai/notes-on-exa/blob/main/options/results/contents-subpages.json) |
| `subpageTarget` | string or array | — | null allowed | [measured](https://github.com/litkhai/notes-on-exa/blob/main/options/results/contents-subpages.json) |
| `context` | boolean or object | — | null allowed; deprecated → `highlights`, `text` | [measured](https://github.com/litkhai/notes-on-exa/blob/main/options/results/contents-deprecated.json) |
| `context.maxCharacters` | integer | — | 1–1000000 | [measured](https://github.com/litkhai/notes-on-exa/blob/main/options/results/contents-deprecated.json) |
| `livecrawl` | string | — | one of `never`, `always`, `fallback`, `preferred`; null allowed; deprecated → `maxAgeHours` | [measured](https://github.com/litkhai/notes-on-exa/blob/main/options/results/contents-deprecated.json) |
| `crawledBeforeDate` | string | — | date-time; null allowed; deprecated → `snapshotAsOf` | [measured](https://github.com/litkhai/notes-on-exa/blob/main/options/results/contents-deprecated.json) |

#### `POST /batches` (6 options)

| Option | Type | Default | Limits | Status |
|---|---|---|---|---|
| `requests` | array of object | — | ≥ 1 items; required | [measured](https://github.com/litkhai/notes-on-exa/blob/main/options/results/contents-batches.json) |
| `requests[].customId` | string | — | 1–64 chars; required | spec |
| `requests[].method` | string | — | `POST`; required | spec |
| `requests[].url` | string | — | one of `/search`, `/agent/runs`; required | spec |
| `requests[].body` | object | — | required | spec |
| `metadata` | object | — | — | spec |

<!-- options:end -->

### Measured

Run 2026-12-19 01:37–01:38 UTC from Seoul, Starter plan, Python standard library (no SDK): 67 calls, $0.160 by `costDollars`. Records: [`options/results/contents-*.json`](https://github.com/litkhai/notes-on-exa/tree/main/options/results), script [`options/contents_labs.py`](https://github.com/litkhai/notes-on-exa/blob/main/options/contents_labs.py).

**Method.** Every call asks for the same three public pages: a PostgreSQL documentation page (tech), the Wikipedia article on the EU AI Act (topic) and exa.ai (company). The baseline is `text: true`; each call changes one option. Sizes are per page, in characters. The baseline sent twice returned identical sizes (35,415 / 39,292 / 6,641), so a size change of any amount is the option's effect, not noise.

**Price.** Every successful call with three pages was billed $0.003 ($1 per 1k pages), whatever the option, except:
- `subpages`, where each subpage is billed as a page;
- `ids` on two pages, $0.002;
- pages that failed, which were not billed.

Latency was 0.2–0.45 s, except `summary` (1.5–1.9 s) and `maxAgeHours: 0` (1.1 s).

#### Text

| Option | Value | Result (tech / topic / company, characters) |
|---|---|---|
| `text` | `true` (baseline) | 35,415 / 39,292 / 6,641: no cap by default |
| `text.maxCharacters` | 500 / 5,000 | Exactly 500 and 5,000 per page |
| `text.includeHtmlTags` | `true` | 40,684 / 42,655 / 7,998: tags add 9–20% |
| `text.linkStyle` | `full` | 42,297 / 73,652 / 8,328: links written inline; the Wikipedia page grows 87% |
| | `citation` | 43,336 / 78,376 / 8,788: links as numbered citations, slightly longer still |
| `text.verbosity` | `compact` | Identical to the baseline: `compact` is the default |
| | `standard` / `full` | Identical to each other; only the topic page grew (+387) |
| `text.includeSections` | `["body"]`, `["header"]` | No change, also with `verbosity: full` |
| `text.excludeSections` | `["navigation", "footer"]` | No change, also with `verbosity: full` |
| | `["body"]` | HTTP 200 but every page has status `error` and no text; not billed |

#### Highlights

`highlights: true` in place of `text`. Every page returned one highlight.

| Option | Value | Highlight characters (tech / topic / company) |
|---|---|---|
| `highlights` | `true` | 252 / 6,519 / 728 |
| `highlights.query` | "asynchronous I/O settings" | 6,996 / 246 / 255: the highlight follows the query, not the page's main topic |
| `highlights.maxCharacters` | 200 | 193 / 208 / 199 |
| | 2,000 | 252 / **5,308** / 439: the topic page went over the cap |
| `highlights.verbosity` | `low` without the beta header | 400: needs `Exa-Beta: dynamic-highlights-2026-08-28`; the same on 2026-12-24 |
| | `low` / `medium` / `high` with it | 252 / 2,482 / 252, then the default sizes, then 1,281 / 11,014 / 2,700 |
| `highlights.dynamic` | `true` with the header | 857 / 9,405 / 1,736 |

**Two content types, one charge.** `text` and `highlights` in one call returned both and were billed $0.003, with `costDollars.contents` listing `text` only. The pricing page says $1 per 1k pages *per content type*. This is a single call, so treat it as a hint.

#### Summary, extras, freshness, subpages

| Option | Value | Result |
|---|---|---|
| `summary` | `{}` | 325 / 797 / 602 characters, 1.6 s, $0.003 (billed under `summary`) |
| `summary.query` | "what does this page cover" | 372–411 characters each, 1.7 s |
| `summary.schema` | an object with `topic`, `audience` | JSON of 194–762 characters, 1.9 s |
| `extras.links` | 5 | 15 links: 5 per page |
| `extras.imageLinks` | 5 | 2 image links across the three pages |
| `extras.richImageLinks` | 5 | None returned |
| `maxAgeHours` | `-1` / `24` | 0.32 s and 0.23 s: the cached copy |
| | `0` | 1.07 s and the same sizes: crawled live |
| `livecrawlTimeout` | 1,000 with `maxAgeHours: 0` | 0.44 s |
| `subpages` | 2 | 1 / 2 / 2 subpages, **$0.008**: 8 pages billed |
| `subpageTarget` | `"docs"` | The same subpages and price |

#### Ids, access, limits

- **`ids` instead of `urls`:** two ids from a `lite` search returned two pages, $0.002. Sending `ids` and `urls` together is 400.
- **Plan-gated:** `snapshotAsOf` is 403 (Snapshot is not on the free plan, [#7](https://github.com/litkhai/notes-on-exa/issues/7)). `compliance: "hipaa"` is 403 `FEATURE_DISABLED`, enterprise only. `userIdentifier` is accepted with no change.
- **Rejected, unbilled:** `urls` `[]` or 101 items, `text.maxCharacters` 0 or 5,000,001, `extras.links` 1,001, `livecrawlTimeout` 90,001, `userIdentifier` with `@`. Most messages say only "Invalid input at …", without the limit.
- **Failed per page, HTTP 200, unbilled:** a string that is not a URL gives status `error` with `UNSUPPORTED_URL`; a missing page gives `CRAWL_NOT_FOUND`. Check `statuses`, not the HTTP code.
- **Accepted beyond the spec, billed:** `maxAgeHours` −2 and 721 (spec: −1 to 720), as on `/search`.
- **Ignored:** an unknown field (`"foo": 1`) returned the baseline.
- **No content type:** `urls` alone returned full text and was billed as `text`.

#### Deprecated options

- `context: true` returns a top-level `context` string of 81,755 characters for the three pages. `context.maxCharacters: 2000` gives 1,998.
- `crawledBeforeDate` is 403, the Snapshot error.
- `numSentences`, `highlightsPerUrl`, `livecrawl: "always"`, `extras.richLinks` and `extras.codeBlocks` are accepted with no visible effect; the last two returned nothing.

#### `/batches`

Still 403 `FEATURE_DISABLED` ("not enabled for your team"), so its options stay spec-only ([#8](https://github.com/litkhai/notes-on-exa/issues/8)).

### Recipes

From the runs above.

- **Bound the text.** Without `text.maxCharacters` a single Wikipedia article was 39k characters; the cap is exact.
- **Keep links only when you need them.** The default text drops them. `linkStyle: full` nearly doubled the Wikipedia article.
- **For a passage, not the page:** highlights with a `query`. Without one, the highlight follows the page's own topic, not your question.
- **Shorter highlights:** `maxCharacters` up to a few hundred held; 2,000 did not cap one page. `verbosity: low` (beta header) is the other way.
- **Section filters did nothing here.** Do not rely on `includeSections` or `excludeSections` without checking them on your own pages. Excluding `body` empties the result.
- **Fresh pages:** `maxAgeHours: 0` crawls live for about 1 s more; `livecrawlTimeout` bounds it.
- **Read `statuses`.** A bad or missing URL fails inside an HTTP 200 and is not billed.
- **Subpages multiply the bill:** each subpage is a page.

</div>

<div class="lang" data-lang="ko" markdown="1">

## 한국어

<div class="warn" markdown="1">
**상태: 2026-12-19 실측**

- `/contents` 와 `/batches`의 요청 옵션 전부, OpenAPI spec 기준
- 고정 페이지 세 개로 옵션 하나씩 실측: 67회, $0.160([#31](https://github.com/litkhai/notes-on-exa/issues/31))
- Batch 는 여전히 이 팀에 꺼져 있어(403, [#8](https://github.com/litkhai/notes-on-exa/issues/8)) spec 으로만 적습니다
- 제품이 하는 일과 실습: [Contents]({{ '/contents/' | relative_url }})
</div>

표는 `options/render.py` 가 [`options/inventory.json`](https://github.com/litkhai/notes-on-exa/blob/main/options/inventory.json) 에서 만듭니다. 표 읽는 법과 측정 방법은 [Options]({{ '/options/' | relative_url }}) 에 있습니다.

### spec 의 옵션

<!-- options:begin contents ko -->
spec 확인: 2026-12-24 (`exa-spec.json` 2.0.0)

#### `POST /contents` (옵션 36개)

| 옵션 | 타입 | 기본값 | 제약 | 상태 |
|---|---|---|---|---|
| `ids` | array (항목 string) | — | 1–100 개 | [실측](https://github.com/litkhai/notes-on-exa/blob/main/options/results/contents-ids.json) |
| `urls` | array (항목 string) | — | 1–100 개 | [실측](https://github.com/litkhai/notes-on-exa/blob/main/options/results/contents-limits.json) |
| `compliance` | string | — | `hipaa` 중 하나; null 허용 | [실측](https://github.com/litkhai/notes-on-exa/blob/main/options/results/contents-access.json) |
| `userIdentifier` | string | — | 1–64 자; null 허용 | [실측](https://github.com/litkhai/notes-on-exa/blob/main/options/results/contents-limits.json) |
| `text` | boolean 또는 object | — | null 허용 | [실측](https://github.com/litkhai/notes-on-exa/blob/main/options/results/contents-baseline.json) |
| `text.maxCharacters` | integer | — | 1–5000000; null 허용 | [실측](https://github.com/litkhai/notes-on-exa/blob/main/options/results/contents-text.json) |
| `text.includeHtmlTags` | boolean | `false` | null 허용 | [실측](https://github.com/litkhai/notes-on-exa/blob/main/options/results/contents-text.json) |
| `text.linkStyle` | string | — | `full`, `citation` 중 하나; null 허용 | [실측](https://github.com/litkhai/notes-on-exa/blob/main/options/results/contents-text.json) |
| `text.verbosity` | string | `"compact"` | `compact`, `standard`, `full` 중 하나; null 허용 | [실측](https://github.com/litkhai/notes-on-exa/blob/main/options/results/contents-text.json) |
| `text.includeSections` | array (항목 string) | — | `header`, `navigation`, `banner`, `body`, `sidebar`, `footer`, `metadata` 중 하나; null 허용 | [실측](https://github.com/litkhai/notes-on-exa/blob/main/options/results/contents-text.json) |
| `text.excludeSections` | array (항목 string) | — | `header`, `navigation`, `banner`, `body`, `sidebar`, `footer`, `metadata` 중 하나; null 허용 | [실측](https://github.com/litkhai/notes-on-exa/blob/main/options/results/contents-text.json) |
| `highlights` | boolean 또는 object | — | null 허용 | [실측](https://github.com/litkhai/notes-on-exa/blob/main/options/results/contents-highlights.json) |
| `highlights.query` | string | — | null 허용 | [실측](https://github.com/litkhai/notes-on-exa/blob/main/options/results/contents-highlights.json) |
| `highlights.verbosity` | string | — | `low`, `medium`, `high` 중 하나; null 허용; beta | [실측](https://github.com/litkhai/notes-on-exa/blob/main/options/results/search-highlights-ga.json) |
| `highlights.dynamic` | boolean | — | null 허용; beta | [실측](https://github.com/litkhai/notes-on-exa/blob/main/options/results/contents-highlights.json) |
| `highlights.maxCharacters` | integer | — | 1–1000000; null 허용 | [실측](https://github.com/litkhai/notes-on-exa/blob/main/options/results/contents-highlights.json) |
| `highlights.numSentences` | integer | — | ≥ 1; null 허용; 폐기 예정 → `maxCharacters` | [실측](https://github.com/litkhai/notes-on-exa/blob/main/options/results/contents-deprecated.json) |
| `highlights.highlightsPerUrl` | integer | — | ≥ 1; null 허용; 폐기 예정 | [실측](https://github.com/litkhai/notes-on-exa/blob/main/options/results/contents-deprecated.json) |
| `summary` | object | — | null 허용 | [실측](https://github.com/litkhai/notes-on-exa/blob/main/options/results/contents-summary.json) |
| `summary.query` | string | — | null 허용 | [실측](https://github.com/litkhai/notes-on-exa/blob/main/options/results/contents-summary.json) |
| `summary.schema` | object | — | null 허용 | [실측](https://github.com/litkhai/notes-on-exa/blob/main/options/results/contents-summary.json) |
| `extras` | object | — | null 허용 | spec |
| `extras.links` | integer | `0` | 0–1000; null 허용 | [실측](https://github.com/litkhai/notes-on-exa/blob/main/options/results/contents-limits.json) |
| `extras.imageLinks` | integer | `0` | 0–1000; null 허용 | [실측](https://github.com/litkhai/notes-on-exa/blob/main/options/results/contents-extras.json) |
| `extras.richImageLinks` | integer | `0` | 0–1000; null 허용 | [실측](https://github.com/litkhai/notes-on-exa/blob/main/options/results/contents-extras.json) |
| `extras.richLinks` | integer | `0` | 0–1000; null 허용 | [실측](https://github.com/litkhai/notes-on-exa/blob/main/options/results/contents-deprecated.json) |
| `extras.codeBlocks` | integer | `0` | 0–1000; null 허용 | [실측](https://github.com/litkhai/notes-on-exa/blob/main/options/results/contents-deprecated.json) |
| `livecrawlTimeout` | integer | `10000` | ≤ 90000; null 허용 | [실측](https://github.com/litkhai/notes-on-exa/blob/main/options/results/contents-limits.json) |
| `maxAgeHours` | integer | — | -1–720; null 허용 | [실측](https://github.com/litkhai/notes-on-exa/blob/main/options/results/contents-limits.json) |
| `snapshotAsOf` | string | — | null 허용 | [실측](https://github.com/litkhai/notes-on-exa/blob/main/options/results/contents-access.json) |
| `subpages` | integer | `0` | 0–100; null 허용 | [실측](https://github.com/litkhai/notes-on-exa/blob/main/options/results/contents-subpages.json) |
| `subpageTarget` | string 또는 array | — | null 허용 | [실측](https://github.com/litkhai/notes-on-exa/blob/main/options/results/contents-subpages.json) |
| `context` | boolean 또는 object | — | null 허용; 폐기 예정 → `highlights`, `text` | [실측](https://github.com/litkhai/notes-on-exa/blob/main/options/results/contents-deprecated.json) |
| `context.maxCharacters` | integer | — | 1–1000000 | [실측](https://github.com/litkhai/notes-on-exa/blob/main/options/results/contents-deprecated.json) |
| `livecrawl` | string | — | `never`, `always`, `fallback`, `preferred` 중 하나; null 허용; 폐기 예정 → `maxAgeHours` | [실측](https://github.com/litkhai/notes-on-exa/blob/main/options/results/contents-deprecated.json) |
| `crawledBeforeDate` | string | — | date-time; null 허용; 폐기 예정 → `snapshotAsOf` | [실측](https://github.com/litkhai/notes-on-exa/blob/main/options/results/contents-deprecated.json) |

#### `POST /batches` (옵션 6개)

| 옵션 | 타입 | 기본값 | 제약 | 상태 |
|---|---|---|---|---|
| `requests` | array (항목 object) | — | ≥ 1 개; 필수 | [실측](https://github.com/litkhai/notes-on-exa/blob/main/options/results/contents-batches.json) |
| `requests[].customId` | string | — | 1–64 자; 필수 | spec |
| `requests[].method` | string | — | `POST`; 필수 | spec |
| `requests[].url` | string | — | `/search`, `/agent/runs` 중 하나; 필수 | spec |
| `requests[].body` | object | — | 필수 | spec |
| `metadata` | object | — | — | spec |

<!-- options:end -->

### 실측

2026-12-19 01:37–01:38 UTC, 서울, Starter 플랜, Python 표준 라이브러리(SDK 미사용): 67회 호출, `costDollars` 기준 $0.160. 기록: [`options/results/contents-*.json`](https://github.com/litkhai/notes-on-exa/tree/main/options/results), 스크립트 [`options/contents_labs.py`](https://github.com/litkhai/notes-on-exa/blob/main/options/contents_labs.py).

**방법.** 매번 같은 공개 페이지 세 개를 요청합니다: PostgreSQL 문서 페이지(기술), 위키백과 EU AI Act 문서(주제), exa.ai(회사). 기준 요청은 `text: true` 이고 호출마다 옵션 하나만 바꿉니다. 크기는 페이지별 글자 수입니다. 기준 요청을 두 번 보내면 크기가 똑같았으므로(35,415 / 39,292 / 6,641), 크기가 조금이라도 바뀌면 잡음이 아니라 옵션의 효과입니다.

**가격.** 성공한 3페이지 호출은 옵션과 상관없이 모두 $0.003(1천 페이지당 $1)이었습니다. 예외는 다음과 같습니다.
- `subpages`: 하위 페이지도 한 페이지씩 과금됩니다.
- `ids`로 두 페이지를 요청한 호출: $0.002.
- 실패한 페이지: 과금되지 않았습니다.

지연은 0.2–0.45초였고, `summary`(1.5–1.9초)와 `maxAgeHours: 0`(1.1초)만 더 걸렸습니다.

#### 텍스트

| 옵션 | 값 | 결과(기술 / 주제 / 회사, 글자 수) |
|---|---|---|
| `text` | `true` (기준) | 35,415 / 39,292 / 6,641: 기본값에는 상한이 없음 |
| `text.maxCharacters` | 500 / 5,000 | 페이지당 정확히 500, 5,000 |
| `text.includeHtmlTags` | `true` | 40,684 / 42,655 / 7,998: 태그로 9–20% 증가 |
| `text.linkStyle` | `full` | 42,297 / 73,652 / 8,328: 링크를 본문에 씀. 위키백과는 87% 증가 |
| | `citation` | 43,336 / 78,376 / 8,788: 링크를 번호 인용으로, 조금 더 김 |
| `text.verbosity` | `compact` | 기준과 동일: 기본값이 `compact` |
| | `standard` / `full` | 둘이 동일. 주제 페이지만 늘어남(+387) |
| `text.includeSections` | `["body"]`, `["header"]` | 변화 없음. `verbosity: full` 과 함께여도 같음 |
| `text.excludeSections` | `["navigation", "footer"]` | 변화 없음. `verbosity: full` 과 함께여도 같음 |
| | `["body"]` | HTTP 200 이지만 모든 페이지가 `error` 상태이고 텍스트 없음. 과금 안 됨 |

#### 하이라이트

`text` 대신 `highlights: true`. 페이지마다 하이라이트가 하나씩 왔습니다.

| 옵션 | 값 | 하이라이트 글자 수(기술 / 주제 / 회사) |
|---|---|---|
| `highlights` | `true` | 252 / 6,519 / 728 |
| `highlights.query` | "asynchronous I/O settings" | 6,996 / 246 / 255: 페이지 주제가 아니라 질의를 따라감 |
| `highlights.maxCharacters` | 200 | 193 / 208 / 199 |
| | 2,000 | 252 / **5,308** / 439: 주제 페이지는 상한을 넘음 |
| `highlights.verbosity` | beta 헤더 없이 `low` | 400: `Exa-Beta: dynamic-highlights-2026-08-28` 필요. 2026-12-24 에도 같음 |
| | 헤더와 함께 `low` / `medium` / `high` | 252 / 2,482 / 252, 다음은 기본값과 같은 크기, 다음은 1,281 / 11,014 / 2,700 |
| `highlights.dynamic` | 헤더와 함께 `true` | 857 / 9,405 / 1,736 |

**본문 두 종류에 과금은 한 번.** `text` 와 `highlights` 를 한 호출에 요청하자 둘 다 왔고 $0.003 이 과금됐습니다. `costDollars.contents` 에는 `text` 만 적혀 있었습니다. 가격표는 *본문 종류마다* 1천 페이지당 $1 이라고 합니다. 한 번 호출한 결과이므로 단서로만 보세요.

#### 요약, extras, 최신성, 하위 페이지

| 옵션 | 값 | 결과 |
|---|---|---|
| `summary` | `{}` | 325 / 797 / 602자, 1.6초, $0.003(`summary` 로 과금) |
| `summary.query` | "what does this page cover" | 각 372–411자, 1.7초 |
| `summary.schema` | `topic`, `audience` 객체 | 194–762자 JSON, 1.9초 |
| `extras.links` | 5 | 링크 15개: 페이지당 5개 |
| `extras.imageLinks` | 5 | 세 페이지 합쳐 이미지 링크 2개 |
| `extras.richImageLinks` | 5 | 하나도 오지 않음 |
| `maxAgeHours` | `-1` / `24` | 0.32초, 0.23초: 캐시본 |
| | `0` | 1.07초, 크기는 같음: 실시간 크롤 |
| `livecrawlTimeout` | 1,000, `maxAgeHours: 0` 과 함께 | 0.44초 |
| `subpages` | 2 | 하위 페이지 1 / 2 / 2개, **$0.008**: 8페이지 과금 |
| `subpageTarget` | `"docs"` | 하위 페이지와 가격 동일 |

#### ids, 권한, 경계

- **`urls` 대신 `ids`:** `lite` 검색에서 받은 id 두 개로 두 페이지가 왔고 $0.002 였습니다. `ids` 와 `urls` 를 함께 보내면 400 입니다.
- **플랜 제한:** `snapshotAsOf` 는 403 입니다(무료 플랜에 Snapshot 없음, [#7](https://github.com/litkhai/notes-on-exa/issues/7)). `compliance: "hipaa"` 는 403 `FEATURE_DISABLED` 로 엔터프라이즈 전용입니다. `userIdentifier` 는 받아들이고 결과는 같았습니다.
- **거절, 과금 안 됨:** `urls` 가 `[]` 이거나 101개, `text.maxCharacters` 0 또는 5,000,001, `extras.links` 1,001, `livecrawlTimeout` 90,001, `@` 가 든 `userIdentifier`. 대부분 "Invalid input at …" 만 말하고 한도는 알려 주지 않습니다.
- **페이지별 실패, HTTP 200, 과금 안 됨:** URL 이 아닌 문자열은 `UNSUPPORTED_URL`, 없는 페이지는 `CRAWL_NOT_FOUND` 로 `error` 상태가 됩니다. HTTP 코드가 아니라 `statuses` 를 확인하세요.
- **spec 범위 밖인데 받아들이고 과금:** `maxAgeHours` −2, 721(spec: −1~720). `/search` 와 같습니다.
- **무시:** 모르는 필드(`"foo": 1`)는 기준과 같은 결과였습니다.
- **본문 종류 없음:** `urls` 만 보내도 전체 텍스트가 왔고 `text` 로 과금됐습니다.

#### 폐기 예정 옵션

- `context: true` 는 최상위 `context` 문자열을 돌려줍니다. 세 페이지에 81,755자였고, `context.maxCharacters: 2000` 을 주면 1,998자였습니다.
- `crawledBeforeDate` 는 403, Snapshot 오류입니다.
- `numSentences`, `highlightsPerUrl`, `livecrawl: "always"`, `extras.richLinks`, `extras.codeBlocks` 는 받아들이지만 보이는 효과가 없었습니다. 뒤의 둘은 아무것도 돌려주지 않았습니다.

#### `/batches`

여전히 403 `FEATURE_DISABLED`("팀에 켜져 있지 않음")이므로 옵션은 spec 으로만 적습니다([#8](https://github.com/litkhai/notes-on-exa/issues/8)).

### 레시피

위 실측 기준입니다.

- **텍스트에 상한을 두세요.** `text.maxCharacters` 가 없으면 위키백과 문서 하나가 3만 9천 자였습니다. 상한은 정확히 지켜집니다.
- **링크는 필요할 때만.** 기본 텍스트에는 링크가 빠져 있습니다. `linkStyle: full` 은 위키백과 문서를 거의 두 배로 늘렸습니다.
- **페이지가 아니라 단락이 필요하면:** `query` 를 준 하이라이트. 없으면 하이라이트가 질문이 아니라 페이지 자체의 주제를 따라갑니다.
- **하이라이트 줄이기:** 수백 자 수준의 `maxCharacters` 는 지켜졌지만 2,000 은 한 페이지에서 넘었습니다. 다른 방법은 beta 헤더와 함께 `verbosity: low` 입니다.
- **섹션 필터는 여기서 아무 효과가 없었습니다.** 자기 페이지에서 확인하기 전에는 `includeSections`, `excludeSections` 에 기대지 마세요. `body` 를 빼면 결과가 비어 버립니다.
- **최신 페이지:** `maxAgeHours: 0` 은 약 1초 더 걸려 실시간으로 크롤합니다. `livecrawlTimeout` 으로 시간을 묶으세요.
- **`statuses` 를 읽으세요.** 잘못된 URL 이나 없는 페이지는 HTTP 200 안에서 실패하고 과금되지 않습니다.
- **하위 페이지는 비용을 곱합니다:** 하위 페이지마다 한 페이지로 과금됩니다.

</div>

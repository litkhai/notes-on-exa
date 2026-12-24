---
layout: default
title: Search options
permalink: /options/search/
---

# Search options

<div class="lang" data-lang="en" markdown="1">

## English

<div class="warn" markdown="1">
**Status: measured 2026-12-19**

- Every request option of `/search` and `/findSimilar`, from the OpenAPI spec
- Measured one at a time on three queries: 199 calls, $1.356 ([#30](https://github.com/litkhai/notes-on-exa/issues/30))
- `highlights.verbosity` and `dynamic` need a beta header; `fast` costs more than `lite` for the same results
- What the product does and the labs: [Search]({{ '/search/' | relative_url }})
</div>

The tables are generated from [`options/inventory.json`](https://github.com/litkhai/notes-on-exa/blob/main/options/inventory.json) by `options/render.py`; how to read them and how options are measured is on [Options]({{ '/options/' | relative_url }}).

### Options from the spec

<!-- options:begin search en -->
Spec read: 2026-12-24 (`exa-spec.json` 2.0.0)

#### `POST /search` (67 options)

| Option | Type | Default | Limits | Status |
|---|---|---|---|---|
| `includeDomains` | array of string | — | ≤ 1200 items; null allowed | [measured](https://github.com/litkhai/notes-on-exa/blob/main/options/results/search-limits.json) |
| `excludeDomains` | array of string | — | ≤ 1200 items; null allowed | [measured](https://github.com/litkhai/notes-on-exa/blob/main/options/results/search-filters.json) |
| `startPublishedDate` | string | — | date-time; null allowed | [measured](https://github.com/litkhai/notes-on-exa/blob/main/options/results/search-limits.json) |
| `endPublishedDate` | string | — | date-time; null allowed | [measured](https://github.com/litkhai/notes-on-exa/blob/main/options/results/search-filters.json) |
| `numResults` | integer | `10` | 1–100; null allowed | [measured](https://github.com/litkhai/notes-on-exa/blob/main/options/results/search-numresults.json) |
| `moderation` | boolean | `false` | null allowed | [measured](https://github.com/litkhai/notes-on-exa/blob/main/options/results/search-filters.json) |
| `contents` | object | — | null allowed | [measured](https://github.com/litkhai/notes-on-exa/blob/main/options/results/search-baseline.json) |
| `contents.text` | boolean or object | — | null allowed | [measured](https://github.com/litkhai/notes-on-exa/blob/main/options/results/search-contents.json) |
| `contents.text.maxCharacters` | integer | — | 1–1000000; null allowed | [measured](https://github.com/litkhai/notes-on-exa/blob/main/options/results/search-limits.json) |
| `contents.text.includeHtmlTags` | boolean | `false` | null allowed | [measured](https://github.com/litkhai/notes-on-exa/blob/main/options/results/search-contents.json) |
| `contents.text.linkStyle` | string | — | one of `full`, `citation`; null allowed | [measured](https://github.com/litkhai/notes-on-exa/blob/main/options/results/search-contents.json) |
| `contents.text.verbosity` | string | `"compact"` | one of `compact`, `standard`, `full`; null allowed | [measured](https://github.com/litkhai/notes-on-exa/blob/main/options/results/search-contents.json) |
| `contents.text.includeSections` | array of string | — | one of `header`, `navigation`, `banner`, `body`, `sidebar`, `footer`, `metadata`; null allowed | [measured](https://github.com/litkhai/notes-on-exa/blob/main/options/results/search-contents.json) |
| `contents.text.excludeSections` | array of string | — | one of `header`, `navigation`, `banner`, `body`, `sidebar`, `footer`, `metadata`; null allowed | [measured](https://github.com/litkhai/notes-on-exa/blob/main/options/results/search-contents.json) |
| `contents.highlights` | boolean or object | — | null allowed | [measured](https://github.com/litkhai/notes-on-exa/blob/main/options/results/search-highlights-ga.json) |
| `contents.highlights.query` | string | — | null allowed | [measured](https://github.com/litkhai/notes-on-exa/blob/main/options/results/search-contents.json) |
| `contents.highlights.verbosity` | string | — | one of `low`, `medium`, `high`; null allowed; beta | [measured](https://github.com/litkhai/notes-on-exa/blob/main/options/results/search-highlights-ga.json) |
| `contents.highlights.dynamic` | boolean | — | null allowed; beta | [measured](https://github.com/litkhai/notes-on-exa/blob/main/options/results/search-highlights-ga.json) |
| `contents.highlights.maxCharacters` | integer | — | 1–1000000; null allowed | [measured](https://github.com/litkhai/notes-on-exa/blob/main/options/results/search-limits.json) |
| `contents.highlights.numSentences` | integer | — | ≥ 1; null allowed; deprecated → `maxCharacters` | [measured](https://github.com/litkhai/notes-on-exa/blob/main/options/results/search-deprecated.json) |
| `contents.highlights.highlightsPerUrl` | integer | — | ≥ 1; null allowed; deprecated | [measured](https://github.com/litkhai/notes-on-exa/blob/main/options/results/search-deprecated.json) |
| `contents.summary` | object | — | null allowed | [measured](https://github.com/litkhai/notes-on-exa/blob/main/options/results/search-summary.json) |
| `contents.summary.query` | string | — | null allowed | [measured](https://github.com/litkhai/notes-on-exa/blob/main/options/results/search-summary.json) |
| `contents.summary.schema` | object | — | null allowed | [measured](https://github.com/litkhai/notes-on-exa/blob/main/options/results/search-summary.json) |
| `contents.extras` | object | — | null allowed | spec |
| `contents.extras.links` | integer | `0` | 0–1000; null allowed | [measured](https://github.com/litkhai/notes-on-exa/blob/main/options/results/search-limits.json) |
| `contents.extras.imageLinks` | integer | `0` | 0–1000; null allowed | [measured](https://github.com/litkhai/notes-on-exa/blob/main/options/results/search-contents.json) |
| `contents.extras.richImageLinks` | integer | `0` | 0–1000; null allowed | [measured](https://github.com/litkhai/notes-on-exa/blob/main/options/results/search-contents.json) |
| `contents.extras.richLinks` | integer | `0` | 0–1000; null allowed; deprecated | [measured](https://github.com/litkhai/notes-on-exa/blob/main/options/results/search-deprecated.json) |
| `contents.extras.codeBlocks` | integer | `0` | 0–1000; null allowed; deprecated | [measured](https://github.com/litkhai/notes-on-exa/blob/main/options/results/search-deprecated.json) |
| `contents.livecrawlTimeout` | integer | `10000` | ≤ 90000; null allowed | [measured](https://github.com/litkhai/notes-on-exa/blob/main/options/results/search-limits.json) |
| `contents.maxAgeHours` | integer | — | -1–720; null allowed | [measured](https://github.com/litkhai/notes-on-exa/blob/main/options/results/search-limits.json) |
| `contents.snapshotAsOf` | string | — | null allowed | [measured](https://github.com/litkhai/notes-on-exa/blob/main/options/results/search-contents.json) |
| `contents.context` | boolean or object | — | null allowed; deprecated → `highlights`, `text` | [measured](https://github.com/litkhai/notes-on-exa/blob/main/options/results/search-deprecated.json) |
| `contents.context.maxCharacters` | integer | — | 1–1000000 | [measured](https://github.com/litkhai/notes-on-exa/blob/main/options/results/search-deprecated.json) |
| `contents.livecrawl` | string | — | one of `never`, `always`, `fallback`, `preferred`; null allowed; deprecated → `maxAgeHours` | [measured](https://github.com/litkhai/notes-on-exa/blob/main/options/results/search-deprecated.json) |
| `contents.crawledBeforeDate` | string | — | date-time; null allowed; deprecated → `snapshotAsOf` | [measured](https://github.com/litkhai/notes-on-exa/blob/main/options/results/search-deprecated.json) |
| `contents.subpages` | integer | `0` | 0–100; null allowed; deprecated | [measured](https://github.com/litkhai/notes-on-exa/blob/main/options/results/search-deprecated.json) |
| `contents.subpageTarget` | string or array | — | null allowed; deprecated | [measured](https://github.com/litkhai/notes-on-exa/blob/main/options/results/search-deprecated.json) |
| `query` | string | — | ≥ 1 chars; required | [measured](https://github.com/litkhai/notes-on-exa/blob/main/options/results/search-limits.json) |
| `additionalQueries` | array of string | — | 1–10 items; null allowed | [measured](https://github.com/litkhai/notes-on-exa/blob/main/options/results/search-limits.json) |
| `type` | string | `"auto"` | one of `auto`, `lite`, `deep-lite`, `deep`, `instant` (legacy → `lite`), `fast` (legacy → `lite`), `deep-reasoning` (legacy → `deep`) (or another string); null allowed | [measured](https://github.com/litkhai/notes-on-exa/blob/main/options/results/search-type.json) |
| `category` | string | — | one of `company`, `publication`, `news`, `personal site`, `financial report`, `people`; null allowed; legacy → `query` | [measured](https://github.com/litkhai/notes-on-exa/blob/main/options/results/search-limits.json) |
| `userLocation` | string or object | — | null allowed | [measured](https://github.com/litkhai/notes-on-exa/blob/main/options/results/search-filters.json) |
| `userLocation.country` | string | — | required | spec |
| `userLocation.latitude` | number | — | -90–90; required | [measured](https://github.com/litkhai/notes-on-exa/blob/main/options/results/search-limits.json) |
| `userLocation.longitude` | number | — | -180–180; required | spec |
| `compliance` | string | — | one of `hipaa`; null allowed | [measured](https://github.com/litkhai/notes-on-exa/blob/main/options/results/search-limits.json) |
| `outputSchema` | object | — | null allowed | [measured](https://github.com/litkhai/notes-on-exa/blob/main/options/results/search-schema.json) |
| `outputSchema.type` | string | — | one of `text`, `object`; required | spec |
| `outputSchema.description` | string | — | — | spec |
| `outputSchema.properties` | object | — | — | spec |
| `outputSchema.required` | array of string | — | — | spec |
| `outputSchema.additionalProperties` | boolean | — | — | spec |
| `objective` | string | — | ≤ 4096 chars; null allowed | [measured](https://github.com/litkhai/notes-on-exa/blob/main/options/results/search-limits.json) |
| `userIdentifier` | string | — | 1–64 chars; null allowed | [measured](https://github.com/litkhai/notes-on-exa/blob/main/options/results/search-limits.json) |
| `systemPrompt` | string | — | null allowed | [measured](https://github.com/litkhai/notes-on-exa/blob/main/options/results/search-schema.json) |
| `decisions` | object | — | null allowed | [measured](https://github.com/litkhai/notes-on-exa/blob/main/options/results/search-schema.json) |
| `decisions.questions` | object | — | required | spec |
| `decisions.decisionPrompt` | string | — | ≤ 5000 chars | spec |
| `stream` | boolean | `false` | null allowed | [measured](https://github.com/litkhai/notes-on-exa/blob/main/options/results/search-schema.json) |
| `startCrawlDate` | string | — | date-time; null allowed; deprecated | [measured](https://github.com/litkhai/notes-on-exa/blob/main/options/results/search-deprecated.json) |
| `endCrawlDate` | string | — | date-time; null allowed; deprecated | [measured](https://github.com/litkhai/notes-on-exa/blob/main/options/results/search-deprecated.json) |
| `includeText` | array of string | — | ≤ 50 items; null allowed; deprecated | [measured](https://github.com/litkhai/notes-on-exa/blob/main/options/results/search-deprecated.json) |
| `excludeText` | array of string | — | ≤ 50 items; null allowed; deprecated | [measured](https://github.com/litkhai/notes-on-exa/blob/main/options/results/search-deprecated.json) |
| `context` | boolean or object | — | null allowed; deprecated → `highlights`, `text` | [measured](https://github.com/litkhai/notes-on-exa/blob/main/options/results/search-deprecated.json) |
| `context.maxCharacters` | integer | — | 1–1000000 | spec |

#### `POST /findSimilar` (45 options)

| Option | Type | Default | Limits | Status |
|---|---|---|---|---|
| `includeDomains` | array of string | — | ≤ 1200 items; null allowed | spec |
| `excludeDomains` | array of string | — | ≤ 1200 items; null allowed | spec |
| `startPublishedDate` | string | — | date-time; null allowed | [measured](https://github.com/litkhai/notes-on-exa/blob/main/options/results/search-findsimilar.json) |
| `endPublishedDate` | string | — | date-time; null allowed | spec |
| `numResults` | integer | `10` | 1–100; null allowed | [measured](https://github.com/litkhai/notes-on-exa/blob/main/options/results/search-findsimilar.json) |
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
| `url` | string | — | ≥ 3 chars; required | [measured](https://github.com/litkhai/notes-on-exa/blob/main/options/results/search-findsimilar.json) |
| `category` | string | — | one of `company`, `publication`, `news`, `personal site`, `financial report`, `people`; null allowed | spec |
| `excludeSourceDomain` | boolean | — | null allowed | [measured](https://github.com/litkhai/notes-on-exa/blob/main/options/results/search-findsimilar.json) |
| `startCrawlDate` | string | — | date-time; null allowed; deprecated | spec |
| `endCrawlDate` | string | — | date-time; null allowed; deprecated | spec |
| `includeText` | array of string | — | ≤ 50 items; null allowed; deprecated | spec |
| `excludeText` | array of string | — | ≤ 50 items; null allowed; deprecated | spec |

<!-- options:end -->

### Measured

Run 2026-12-19 00:45–00:51 UTC from Seoul, Starter plan, Python standard library (no SDK): 193 calls, $1.342 by `costDollars`. Six more calls on 2026-12-24 re-checked the highlight options, $0.014 ([#92](https://github.com/litkhai/notes-on-exa/issues/92)). Records: [`options/results/search-*.json`](https://github.com/litkhai/notes-on-exa/tree/main/options/results), script [`options/labs.py`](https://github.com/litkhai/notes-on-exa/blob/main/options/labs.py).

**Method.** Three queries: *news coverage of the EU AI Act* (news), *PostgreSQL 18 asynchronous I/O* (tech), *companies that sell a web search API built for AI agents* (company). The baseline is `type: auto`, `numResults: 10`, `contents.highlights: true`. Each call changes one option and is compared with the baseline's first run of the same query: how many of the top 10 URLs are shared, and how far the shared ones moved. One run per variant, so a single difference is a hint, not a law.

**Noise first.** The same baseline sent twice shared 10 of 10 URLs for news (mean rank shift 1.2) and tech (0), but only **5 of 10 for company**. On the company query, anything that still shares 5 or more is within noise.

#### Search type

| `type` | Billed | Client ms (searchTime) | Shared with `auto` (news / tech / company) | Note |
|---|---|---|---|---|
| `auto` (baseline) | $0.007 | 470–640 (290–440) | — | |
| `lite` | $0.004 | 280–320 (90–140) | 9 / 8 / 6 | Rejects `outputSchema` with 400 |
| `fast` (legacy) | **$0.007** | 280–340 (90–140) | 9 / 8 / 6 | Returns `lite`'s results (9, 10, 10 of 10 the same) at `auto`'s price |
| `instant` (legacy) | $0.004 | 320–370 (130–170) | 6 / 5 / 4 | Not the same as `lite`: 5–7 of 10 shared with it |
| `deep-lite` | $0.012 | 1,180–1,380 | 3 / 7 / 5 | |
| `deep` | $0.012 | 6,000–20,000 | 0 / 4 / 3 | The slowest, and the furthest from `auto` |
| `deep-reasoning` (legacy) | $0.015 | 5,900–9,900 | 0 / 3 / 3 | 5 of 10 shared with `deep`; faster than `deep` on news (6 s against 20 s) |

`resolvedSearchType` came back as an empty string on every call. `type: "bogus"` is rejected (400) with the server's own list: `neural`, `keyword`, `auto`, `hybrid`, `fast`, `blue`, `deep-reasoning`, `deep-lite`, `deep`, `instant`, `lite`, `image`, five more than the spec names. The spec's "other values" are not accepted.

#### Results and filters

| Option | Value | What changed | Cost, latency |
|---|---|---|---|
| `numResults` | 1 | One result, from the baseline's top 10 | $0.007 |
| | 25 | 25 results; of the first 10, 8 / 10 / 5 shared with the baseline | $0.022 ($0.001 for each result over 10) |
| | 100 | 100 results (news) | $0.097, 950 ms |
| | 101 | 400 `NUM_RESULTS_EXCEEDED`: "above what your plan allows". The limit is the plan's | not billed |
| `includeDomains` | the baseline's top domain | 10 of 10 from that domain, every query | $0.007 |
| `excludeDomains` | the same | 0 of 10 from it | $0.007 |
| `startPublishedDate` | 2026-06-01 | Every result dated, every date on or after it; 0–1 of 10 shared with baseline | $0.007 |
| `endPublishedDate` | 2025-12-31 | Every dated result on or before it, **but undated pages pass**: 7 of 10 undated for tech, 10 of 10 for company | $0.007 |
| `category` | `news` | News sites (reuters.com, cnbc.com, politico.eu) | $0.007 |
| | `company` | Company home pages; results carry `entities` and no `publishedDate` | |
| | `publication` | doi.org, dl.acm.org, arxiv.org; with `author` and `entities` | |
| | `personal site` | Personal blogs and profiles | |
| | `financial report` | sec.gov, all 10 | |
| | `people` | linkedin.com profiles with `entities` | |
| | `"bogus"` | Accepted, results within noise: other strings are hints, as the spec says | $0.007 |
| `userLocation` | `"KR"` | News 6 of 10 shared, tech 10, company 5 (noise): a small change on the news query | $0.007 |
| `moderation` | `true` | Results within noise; **+1.4 to 2.1 s** | $0.007 |
| `objective` | "Rank primary sources first …" | The largest reordering of any `auto` option: 0 / 5 / 3 shared | $0.007 |
| `additionalQueries` | one rephrasing, with `deep-lite` | 4 / 7 / 5 shared; `[]` and 11 items are 400 | $0.012 |
| `compliance` | `hipaa` | 403 `FEATURE_DISABLED`, enterprise only; `gdpr` is 400 | not billed |
| `userIdentifier` | `options-lab-user-1` | Results within noise; `@` or 65 characters is 400 | $0.007 |

#### Synthesized output

| Option | Result | Cost, latency |
|---|---|---|
| `outputSchema` `{type: text}` | `output` of about 1,000 characters with one grounding entry; results within noise | $0.007, no extra charge; client time +1.2 to 1.5 s while `searchTime` stayed at 0.38 s |
| `outputSchema` object | `output` of about 230 characters, two grounding entries | $0.007, 1.3 s |
| `systemPrompt` | Accepted with `outputSchema`; output 900 characters | $0.007 |
| `stream: true` | `text/event-stream`, 22 events, first after 1.1 s, done at 1.8 s | $0.007, read from the event stream |
| `decisions` | One `noul` answer per query (0.32, 0.99, 0.86) | $0.007, no added latency |

#### Contents on search

Measured on the news and tech queries. **No content option changed the price**: every call was $0.007 except `summary`.

| Option | Value | Result |
|---|---|---|
| `highlights` | `true` (baseline) | 10 highlights of about 2,500 characters each at most (24,994–25,000 in all on tech and company) |
| `highlights.maxCharacters` | 200 / 2,000 | 2,000 and 14,600–19,900 characters in all: a per-result cap |
| `highlights.query` | a focus phrase | Same size; on news only 2 of 10 URLs were shared with the baseline, on tech 9 |
| `highlights.verbosity` | `low` / `medium` / `high` | **400 without the header** `Exa-Beta: dynamic-highlights-2026-08-28`. With it: about 1,000 / 2,500 / 5,000 characters per result (tech: 9,936 / 24,994 / 49,994). `medium` is the default. [Exa's changelog](https://exa.ai/docs/changelog.md) said on 2026-12-16 that neither these options nor the header is needed any more; re-checked 2026-12-24, sending them without the header is still a 400. `highlights: true` alone returned 24,996 characters, the same as before |
| `highlights.dynamic` | `true` | Needs the same header; 9,700–12,000 characters in all |
| `text` | `true` | With no cap set: news 31,041 characters, tech 145,916, for 10 pages |
| `text.maxCharacters` | 500 / 5,000 | 3,784–4,957 and 20,614–45,457 in all: a per-page cap |
| `text.includeHtmlTags` | `true` | HTML tags in all 10 texts |
| `text.linkStyle` | `full` / `citation` | No difference under a 5,000-character cap on tech |
| `text.verbosity` | `compact` / `standard` / `full` | Tech: 178,809 / 162,983 / 162,983. `compact`, the default, was the longest. The result sets differ by a page or so, so treat this as unresolved |
| `text.includeSections` | `["body"]` | Identical to the default |
| `text.excludeSections` | `["navigation", "footer"]` | News longer (48,474), tech shorter (137,429), results differ by 2 pages: no clear effect |
| `extras.links` / `imageLinks` | 5 | 40–41 links and 11–15 image links over 10 results (5 asked per result) |
| `extras.richImageLinks` | 5 | None returned |
| `maxAgeHours` | `0` / `24` / `-1` | News: 10.5 s with `0`, 5.4 s with `24`, 0.9 s with `-1`; tech stayed at 0.5 s for all three. No change in price |
| `livecrawlTimeout` | 1,000 with `maxAgeHours: 0` | 2.2 s on news instead of 10.5 s |
| `summary` | `true` / `query` / `schema` | $0.017 ($0.001 a page), +1.8 to 2.6 s; a `schema` summary is short (530–610 characters in all) and faster (1.5 s) |
| `snapshotAsOf` | 2026-09-01 | 403, Snapshot is not on the free plan ([#7](https://github.com/litkhai/notes-on-exa/issues/7)) |

#### Limits and invalid values

All checked on the tech query. Every 400 and 403 was unbilled.

- **Rejected as the spec says.** `query: ""`, `numResults` 0 or `"ten"`, 1,201 `includeDomains`, `additionalQueries` `[]` or 11 items, `text.maxCharacters` 0 or 1,000,001, `highlights.maxCharacters` 0, `extras.links` −1 or 1,001, `livecrawlTimeout` 90,001, a 4,097-character `objective`, `userLocation.latitude` 91, `startPublishedDate: "not-a-date"`, `outputSchema` with `lite`.
- **Accepted beyond the spec's range, and billed.** `maxAgeHours` −2 and 721 (spec: −1 to 720).
- **Accepted and silently ignored.** An unknown top-level field (`"foo": 1`) returned 200 with results within noise. A misspelled option fails quietly.

#### Deprecated options

All checked on the tech query, at $0.007 each. All are still accepted except one.

- `crawledBeforeDate` returns 403, the Snapshot error, consistent with the spec naming `snapshotAsOf` as its replacement.
- `contents.context` returns a top-level `context` string: 26,727 characters, or exactly 2,000 with `maxCharacters: 2000`.
- `subpages: 1` returned 7 subpages, and 8 with `subpageTarget: "docs"`.
- `includeText` and `excludeText` changed the results (6 and 5 of 10 shared).
- `startCrawlDate`, `endCrawlDate`, `livecrawl: "always"`, `numSentences`, `highlightsPerUrl`, `richLinks`, `codeBlocks` and top-level `context` showed no effect beyond noise.

#### `/findSimilar`

- **Price:** $0.004 a call, `lite`'s price, which the pricing page does not list. 25 results cost $0.019.
- **Stability:** two runs per URL were identical (10 of 10).
- **`excludeSourceDomain`:** no observable effect. The source domain did not appear with `true`, with `false`, or with the option omitted (0 of 10 each time), so what it removes was never there to remove.

### Recipes

From the runs above. The price is per call with 10 results.

- **Cheapest fast lookup:** `type: lite` with highlights, at $0.004 and about 300 ms. Avoid `fast`: it returns `lite`'s results at $0.007.
- **Limit the context you pass a model:** `highlights: {maxCharacters: 1000}`, or `verbosity: low` with the beta header. The default sends up to 2,500 characters per result, and the size does not change the price.
- **Full page text, bounded:** always set `text.maxCharacters`. With no cap, ten technical pages came to 146k characters.
- **Fresh news:** use `startPublishedDate`. It drops undated pages, and `endPublishedDate` does not. For a strictly bounded window, check `publishedDate` on each result.
- **One site or a set of sites:** `includeDomains` was exact (10 of 10). `excludeDomains` removed every hit.
- **Steer ranking without paying more:** `objective` moved the results more than any other `auto` option, at no extra cost.
- **Live freshness:** `maxAgeHours: 0` can add seconds, 10 s on news. Pair it with `livecrawlTimeout` to bound the wait.
- **A short answer next to the results:** `outputSchema: {type: "text"}` costs nothing extra and adds about 1.5 s; `stream: true` delivers the first event after about 1.1 s.
- **Typos:** unknown fields are ignored, not rejected, so check a new option's effect once before relying on it.

</div>

<div class="lang" data-lang="ko" markdown="1">

## 한국어

<div class="warn" markdown="1">
**상태: 2026-12-19 실측**

- `/search` 와 `/findSimilar`의 요청 옵션 전부, OpenAPI spec 기준
- 질의 세 개로 옵션 하나씩 실측: 199회, $1.356([#30](https://github.com/litkhai/notes-on-exa/issues/30))
- `highlights.verbosity` 와 `dynamic` 은 beta 헤더가 필요하고, `fast` 는 `lite` 와 같은 결과에 더 비쌈
- 제품이 하는 일과 실습: [Search]({{ '/search/' | relative_url }})
</div>

표는 `options/render.py` 가 [`options/inventory.json`](https://github.com/litkhai/notes-on-exa/blob/main/options/inventory.json) 에서 만듭니다. 표 읽는 법과 측정 방법은 [Options]({{ '/options/' | relative_url }}) 에 있습니다.

### spec 의 옵션

<!-- options:begin search ko -->
spec 확인: 2026-12-24 (`exa-spec.json` 2.0.0)

#### `POST /search` (옵션 67개)

| 옵션 | 타입 | 기본값 | 제약 | 상태 |
|---|---|---|---|---|
| `includeDomains` | array (항목 string) | — | ≤ 1200 개; null 허용 | [실측](https://github.com/litkhai/notes-on-exa/blob/main/options/results/search-limits.json) |
| `excludeDomains` | array (항목 string) | — | ≤ 1200 개; null 허용 | [실측](https://github.com/litkhai/notes-on-exa/blob/main/options/results/search-filters.json) |
| `startPublishedDate` | string | — | date-time; null 허용 | [실측](https://github.com/litkhai/notes-on-exa/blob/main/options/results/search-limits.json) |
| `endPublishedDate` | string | — | date-time; null 허용 | [실측](https://github.com/litkhai/notes-on-exa/blob/main/options/results/search-filters.json) |
| `numResults` | integer | `10` | 1–100; null 허용 | [실측](https://github.com/litkhai/notes-on-exa/blob/main/options/results/search-numresults.json) |
| `moderation` | boolean | `false` | null 허용 | [실측](https://github.com/litkhai/notes-on-exa/blob/main/options/results/search-filters.json) |
| `contents` | object | — | null 허용 | [실측](https://github.com/litkhai/notes-on-exa/blob/main/options/results/search-baseline.json) |
| `contents.text` | boolean 또는 object | — | null 허용 | [실측](https://github.com/litkhai/notes-on-exa/blob/main/options/results/search-contents.json) |
| `contents.text.maxCharacters` | integer | — | 1–1000000; null 허용 | [실측](https://github.com/litkhai/notes-on-exa/blob/main/options/results/search-limits.json) |
| `contents.text.includeHtmlTags` | boolean | `false` | null 허용 | [실측](https://github.com/litkhai/notes-on-exa/blob/main/options/results/search-contents.json) |
| `contents.text.linkStyle` | string | — | `full`, `citation` 중 하나; null 허용 | [실측](https://github.com/litkhai/notes-on-exa/blob/main/options/results/search-contents.json) |
| `contents.text.verbosity` | string | `"compact"` | `compact`, `standard`, `full` 중 하나; null 허용 | [실측](https://github.com/litkhai/notes-on-exa/blob/main/options/results/search-contents.json) |
| `contents.text.includeSections` | array (항목 string) | — | `header`, `navigation`, `banner`, `body`, `sidebar`, `footer`, `metadata` 중 하나; null 허용 | [실측](https://github.com/litkhai/notes-on-exa/blob/main/options/results/search-contents.json) |
| `contents.text.excludeSections` | array (항목 string) | — | `header`, `navigation`, `banner`, `body`, `sidebar`, `footer`, `metadata` 중 하나; null 허용 | [실측](https://github.com/litkhai/notes-on-exa/blob/main/options/results/search-contents.json) |
| `contents.highlights` | boolean 또는 object | — | null 허용 | [실측](https://github.com/litkhai/notes-on-exa/blob/main/options/results/search-highlights-ga.json) |
| `contents.highlights.query` | string | — | null 허용 | [실측](https://github.com/litkhai/notes-on-exa/blob/main/options/results/search-contents.json) |
| `contents.highlights.verbosity` | string | — | `low`, `medium`, `high` 중 하나; null 허용; beta | [실측](https://github.com/litkhai/notes-on-exa/blob/main/options/results/search-highlights-ga.json) |
| `contents.highlights.dynamic` | boolean | — | null 허용; beta | [실측](https://github.com/litkhai/notes-on-exa/blob/main/options/results/search-highlights-ga.json) |
| `contents.highlights.maxCharacters` | integer | — | 1–1000000; null 허용 | [실측](https://github.com/litkhai/notes-on-exa/blob/main/options/results/search-limits.json) |
| `contents.highlights.numSentences` | integer | — | ≥ 1; null 허용; 폐기 예정 → `maxCharacters` | [실측](https://github.com/litkhai/notes-on-exa/blob/main/options/results/search-deprecated.json) |
| `contents.highlights.highlightsPerUrl` | integer | — | ≥ 1; null 허용; 폐기 예정 | [실측](https://github.com/litkhai/notes-on-exa/blob/main/options/results/search-deprecated.json) |
| `contents.summary` | object | — | null 허용 | [실측](https://github.com/litkhai/notes-on-exa/blob/main/options/results/search-summary.json) |
| `contents.summary.query` | string | — | null 허용 | [실측](https://github.com/litkhai/notes-on-exa/blob/main/options/results/search-summary.json) |
| `contents.summary.schema` | object | — | null 허용 | [실측](https://github.com/litkhai/notes-on-exa/blob/main/options/results/search-summary.json) |
| `contents.extras` | object | — | null 허용 | spec |
| `contents.extras.links` | integer | `0` | 0–1000; null 허용 | [실측](https://github.com/litkhai/notes-on-exa/blob/main/options/results/search-limits.json) |
| `contents.extras.imageLinks` | integer | `0` | 0–1000; null 허용 | [실측](https://github.com/litkhai/notes-on-exa/blob/main/options/results/search-contents.json) |
| `contents.extras.richImageLinks` | integer | `0` | 0–1000; null 허용 | [실측](https://github.com/litkhai/notes-on-exa/blob/main/options/results/search-contents.json) |
| `contents.extras.richLinks` | integer | `0` | 0–1000; null 허용; 폐기 예정 | [실측](https://github.com/litkhai/notes-on-exa/blob/main/options/results/search-deprecated.json) |
| `contents.extras.codeBlocks` | integer | `0` | 0–1000; null 허용; 폐기 예정 | [실측](https://github.com/litkhai/notes-on-exa/blob/main/options/results/search-deprecated.json) |
| `contents.livecrawlTimeout` | integer | `10000` | ≤ 90000; null 허용 | [실측](https://github.com/litkhai/notes-on-exa/blob/main/options/results/search-limits.json) |
| `contents.maxAgeHours` | integer | — | -1–720; null 허용 | [실측](https://github.com/litkhai/notes-on-exa/blob/main/options/results/search-limits.json) |
| `contents.snapshotAsOf` | string | — | null 허용 | [실측](https://github.com/litkhai/notes-on-exa/blob/main/options/results/search-contents.json) |
| `contents.context` | boolean 또는 object | — | null 허용; 폐기 예정 → `highlights`, `text` | [실측](https://github.com/litkhai/notes-on-exa/blob/main/options/results/search-deprecated.json) |
| `contents.context.maxCharacters` | integer | — | 1–1000000 | [실측](https://github.com/litkhai/notes-on-exa/blob/main/options/results/search-deprecated.json) |
| `contents.livecrawl` | string | — | `never`, `always`, `fallback`, `preferred` 중 하나; null 허용; 폐기 예정 → `maxAgeHours` | [실측](https://github.com/litkhai/notes-on-exa/blob/main/options/results/search-deprecated.json) |
| `contents.crawledBeforeDate` | string | — | date-time; null 허용; 폐기 예정 → `snapshotAsOf` | [실측](https://github.com/litkhai/notes-on-exa/blob/main/options/results/search-deprecated.json) |
| `contents.subpages` | integer | `0` | 0–100; null 허용; 폐기 예정 | [실측](https://github.com/litkhai/notes-on-exa/blob/main/options/results/search-deprecated.json) |
| `contents.subpageTarget` | string 또는 array | — | null 허용; 폐기 예정 | [실측](https://github.com/litkhai/notes-on-exa/blob/main/options/results/search-deprecated.json) |
| `query` | string | — | ≥ 1 자; 필수 | [실측](https://github.com/litkhai/notes-on-exa/blob/main/options/results/search-limits.json) |
| `additionalQueries` | array (항목 string) | — | 1–10 개; null 허용 | [실측](https://github.com/litkhai/notes-on-exa/blob/main/options/results/search-limits.json) |
| `type` | string | `"auto"` | `auto`, `lite`, `deep-lite`, `deep`, `instant` (레거시 → `lite`), `fast` (레거시 → `lite`), `deep-reasoning` (레거시 → `deep`) 중 하나 (또는 다른 문자열); null 허용 | [실측](https://github.com/litkhai/notes-on-exa/blob/main/options/results/search-type.json) |
| `category` | string | — | `company`, `publication`, `news`, `personal site`, `financial report`, `people` 중 하나; null 허용; 레거시 → `query` | [실측](https://github.com/litkhai/notes-on-exa/blob/main/options/results/search-limits.json) |
| `userLocation` | string 또는 object | — | null 허용 | [실측](https://github.com/litkhai/notes-on-exa/blob/main/options/results/search-filters.json) |
| `userLocation.country` | string | — | 필수 | spec |
| `userLocation.latitude` | number | — | -90–90; 필수 | [실측](https://github.com/litkhai/notes-on-exa/blob/main/options/results/search-limits.json) |
| `userLocation.longitude` | number | — | -180–180; 필수 | spec |
| `compliance` | string | — | `hipaa` 중 하나; null 허용 | [실측](https://github.com/litkhai/notes-on-exa/blob/main/options/results/search-limits.json) |
| `outputSchema` | object | — | null 허용 | [실측](https://github.com/litkhai/notes-on-exa/blob/main/options/results/search-schema.json) |
| `outputSchema.type` | string | — | `text`, `object` 중 하나; 필수 | spec |
| `outputSchema.description` | string | — | — | spec |
| `outputSchema.properties` | object | — | — | spec |
| `outputSchema.required` | array (항목 string) | — | — | spec |
| `outputSchema.additionalProperties` | boolean | — | — | spec |
| `objective` | string | — | ≤ 4096 자; null 허용 | [실측](https://github.com/litkhai/notes-on-exa/blob/main/options/results/search-limits.json) |
| `userIdentifier` | string | — | 1–64 자; null 허용 | [실측](https://github.com/litkhai/notes-on-exa/blob/main/options/results/search-limits.json) |
| `systemPrompt` | string | — | null 허용 | [실측](https://github.com/litkhai/notes-on-exa/blob/main/options/results/search-schema.json) |
| `decisions` | object | — | null 허용 | [실측](https://github.com/litkhai/notes-on-exa/blob/main/options/results/search-schema.json) |
| `decisions.questions` | object | — | 필수 | spec |
| `decisions.decisionPrompt` | string | — | ≤ 5000 자 | spec |
| `stream` | boolean | `false` | null 허용 | [실측](https://github.com/litkhai/notes-on-exa/blob/main/options/results/search-schema.json) |
| `startCrawlDate` | string | — | date-time; null 허용; 폐기 예정 | [실측](https://github.com/litkhai/notes-on-exa/blob/main/options/results/search-deprecated.json) |
| `endCrawlDate` | string | — | date-time; null 허용; 폐기 예정 | [실측](https://github.com/litkhai/notes-on-exa/blob/main/options/results/search-deprecated.json) |
| `includeText` | array (항목 string) | — | ≤ 50 개; null 허용; 폐기 예정 | [실측](https://github.com/litkhai/notes-on-exa/blob/main/options/results/search-deprecated.json) |
| `excludeText` | array (항목 string) | — | ≤ 50 개; null 허용; 폐기 예정 | [실측](https://github.com/litkhai/notes-on-exa/blob/main/options/results/search-deprecated.json) |
| `context` | boolean 또는 object | — | null 허용; 폐기 예정 → `highlights`, `text` | [실측](https://github.com/litkhai/notes-on-exa/blob/main/options/results/search-deprecated.json) |
| `context.maxCharacters` | integer | — | 1–1000000 | spec |

#### `POST /findSimilar` (옵션 45개)

| 옵션 | 타입 | 기본값 | 제약 | 상태 |
|---|---|---|---|---|
| `includeDomains` | array (항목 string) | — | ≤ 1200 개; null 허용 | spec |
| `excludeDomains` | array (항목 string) | — | ≤ 1200 개; null 허용 | spec |
| `startPublishedDate` | string | — | date-time; null 허용 | [실측](https://github.com/litkhai/notes-on-exa/blob/main/options/results/search-findsimilar.json) |
| `endPublishedDate` | string | — | date-time; null 허용 | spec |
| `numResults` | integer | `10` | 1–100; null 허용 | [실측](https://github.com/litkhai/notes-on-exa/blob/main/options/results/search-findsimilar.json) |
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
| `url` | string | — | ≥ 3 자; 필수 | [실측](https://github.com/litkhai/notes-on-exa/blob/main/options/results/search-findsimilar.json) |
| `category` | string | — | `company`, `publication`, `news`, `personal site`, `financial report`, `people` 중 하나; null 허용 | spec |
| `excludeSourceDomain` | boolean | — | null 허용 | [실측](https://github.com/litkhai/notes-on-exa/blob/main/options/results/search-findsimilar.json) |
| `startCrawlDate` | string | — | date-time; null 허용; 폐기 예정 | spec |
| `endCrawlDate` | string | — | date-time; null 허용; 폐기 예정 | spec |
| `includeText` | array (항목 string) | — | ≤ 50 개; null 허용; 폐기 예정 | spec |
| `excludeText` | array (항목 string) | — | ≤ 50 개; null 허용; 폐기 예정 | spec |

<!-- options:end -->

### 실측

2026-12-19 00:45–00:51 UTC, 서울, Starter 플랜, Python 표준 라이브러리(SDK 미사용): 193회 호출, `costDollars` 기준 $1.342. 2026-12-24 에 6회를 더 돌려 하이라이트 옵션을 다시 확인했습니다, $0.014([#92](https://github.com/litkhai/notes-on-exa/issues/92)). 기록: [`options/results/search-*.json`](https://github.com/litkhai/notes-on-exa/tree/main/options/results), 스크립트 [`options/labs.py`](https://github.com/litkhai/notes-on-exa/blob/main/options/labs.py).

**방법.** 질의 세 개: *news coverage of the EU AI Act*(뉴스), *PostgreSQL 18 asynchronous I/O*(기술), *companies that sell a web search API built for AI agents*(회사). 기준 요청은 `type: auto`, `numResults: 10`, `contents.highlights: true`. 호출마다 옵션 하나만 바꾸고, 같은 질의의 기준 요청 첫 실행과 비교합니다: 상위 10개 URL 중 겹치는 수, 겹친 URL 의 순위 이동. 변형마다 한 번씩만 돌렸으므로 차이 하나는 단서이지 법칙이 아닙니다.

**잡음부터.** 같은 기준 요청을 두 번 보내면 뉴스(평균 순위 이동 1.2)와 기술(0)은 10개 중 10개가 겹쳤지만 **회사 질의는 10개 중 5개**뿐이었습니다. 회사 질의에서는 5개 이상 겹치면 잡음 범위입니다.

#### 검색 타입

| `type` | 과금 | 클라이언트 ms (searchTime) | `auto` 와 겹침 (뉴스 / 기술 / 회사) | 비고 |
|---|---|---|---|---|
| `auto` (기준) | $0.007 | 470–640 (290–440) | — | |
| `lite` | $0.004 | 280–320 (90–140) | 9 / 8 / 6 | `outputSchema` 는 400 으로 거절 |
| `fast` (레거시) | **$0.007** | 280–340 (90–140) | 9 / 8 / 6 | `lite` 와 같은 결과(10개 중 9, 10, 10개 동일)를 `auto` 가격에 돌려줌 |
| `instant` (레거시) | $0.004 | 320–370 (130–170) | 6 / 5 / 4 | `lite` 와 다름: `lite` 와 5–7개만 겹침 |
| `deep-lite` | $0.012 | 1,180–1,380 | 3 / 7 / 5 | |
| `deep` | $0.012 | 6,000–20,000 | 0 / 4 / 3 | 가장 느리고 `auto` 와 가장 다름 |
| `deep-reasoning` (레거시) | $0.015 | 5,900–9,900 | 0 / 3 / 3 | `deep` 과 10개 중 5개 겹침. 뉴스에서는 `deep` 보다 빠름(6초 대 20초) |

`resolvedSearchType` 은 모든 호출에서 빈 문자열이었습니다. `type: "bogus"` 는 400 으로 거절되며 서버가 허용 목록을 알려 줍니다: `neural`, `keyword`, `auto`, `hybrid`, `fast`, `blue`, `deep-reasoning`, `deep-lite`, `deep`, `instant`, `lite`, `image`. spec 보다 다섯 개가 많습니다. spec 의 "다른 값"은 받지 않습니다.

#### 결과 수와 필터

| 옵션 | 값 | 달라진 것 | 비용, 지연 |
|---|---|---|---|
| `numResults` | 1 | 결과 1개, 기준 상위 10개 안의 것 | $0.007 |
| | 25 | 결과 25개. 앞 10개 중 기준과 8 / 10 / 5개 겹침 | $0.022 (10개 초과분 1개당 $0.001) |
| | 100 | 결과 100개(뉴스) | $0.097, 950 ms |
| | 101 | 400 `NUM_RESULTS_EXCEEDED`: "플랜이 허용하는 수 초과". 한도는 플랜에 따름 | 과금 안 됨 |
| `includeDomains` | 기준 1위 도메인 | 모든 질의에서 10개 모두 그 도메인 | $0.007 |
| `excludeDomains` | 같은 도메인 | 그 도메인 0개 | $0.007 |
| `startPublishedDate` | 2026-06-01 | 결과 모두 날짜가 있고 모두 그 이후. 기준과 0–1개 겹침 | $0.007 |
| `endPublishedDate` | 2025-12-31 | 날짜가 있는 결과는 모두 그 이전, **하지만 날짜 없는 페이지는 통과**: 기술 10개 중 7개, 회사 10개 모두 날짜 없음 | $0.007 |
| `category` | `news` | 뉴스 사이트(reuters.com, cnbc.com, politico.eu) | $0.007 |
| | `company` | 회사 홈페이지. 결과에 `entities` 가 붙고 `publishedDate` 는 없음 | |
| | `publication` | doi.org, dl.acm.org, arxiv.org. `author`, `entities` 포함 | |
| | `personal site` | 개인 블로그와 프로필 | |
| | `financial report` | 10개 모두 sec.gov | |
| | `people` | `entities` 가 붙은 linkedin.com 프로필 | |
| | `"bogus"` | 받아들이고 결과는 잡음 범위. spec 대로 다른 문자열은 힌트 | $0.007 |
| `userLocation` | `"KR"` | 뉴스 10개 중 6개 겹침, 기술 10, 회사 5(잡음). 뉴스에서 약간 변화 | $0.007 |
| `moderation` | `true` | 결과는 잡음 범위, **1.4–2.1초 증가** | $0.007 |
| `objective` | "1차 출처를 먼저 …" | `auto` 옵션 중 순위를 가장 크게 바꿈: 0 / 5 / 3개 겹침 | $0.007 |
| `additionalQueries` | 바꿔 쓴 질의 1개, `deep-lite` 와 함께 | 4 / 7 / 5개 겹침. `[]` 와 11개는 400 | $0.012 |
| `compliance` | `hipaa` | 403 `FEATURE_DISABLED`, 엔터프라이즈 전용. `gdpr` 은 400 | 과금 안 됨 |
| `userIdentifier` | `options-lab-user-1` | 결과는 잡음 범위. `@` 포함이나 65자는 400 | $0.007 |

#### 합성 출력

| 옵션 | 결과 | 비용, 지연 |
|---|---|---|
| `outputSchema` `{type: text}` | 근거 1개가 붙은 약 1,000자 `output`. 결과는 잡음 범위 | $0.007, 추가 과금 없음. `searchTime` 은 0.38초 그대로, 클라이언트 시간 1.2–1.5초 증가 |
| `outputSchema` 객체 | 근거 2개가 붙은 약 230자 `output` | $0.007, 1.3초 |
| `systemPrompt` | `outputSchema` 와 함께 받아들임. 출력 900자 | $0.007 |
| `stream: true` | `text/event-stream`, 이벤트 22개, 첫 이벤트 1.1초, 끝 1.8초 | $0.007, 이벤트 스트림에서 읽음 |
| `decisions` | 질의마다 `noul` 답 하나(0.32, 0.99, 0.86) | $0.007, 지연 증가 없음 |

#### 검색에 붙이는 본문

뉴스와 기술 질의로 쟀습니다. **본문 옵션은 가격을 바꾸지 않았습니다**: `summary` 를 빼면 모두 $0.007.

| 옵션 | 값 | 결과 |
|---|---|---|
| `highlights` | `true` (기준) | 하이라이트 10개, 결과당 최대 약 2,500자(기술·회사 합계 24,994–25,000자) |
| `highlights.maxCharacters` | 200 / 2,000 | 합계 2,000자, 14,600–19,900자: 결과당 상한 |
| `highlights.query` | 초점 문구 | 크기는 같음. 뉴스는 기준과 URL 10개 중 2개만 겹쳤고 기술은 9개 |
| `highlights.verbosity` | `low` / `medium` / `high` | **헤더 없이는 400**: `Exa-Beta: dynamic-highlights-2026-08-28`. 헤더를 붙이면 결과당 약 1,000 / 2,500 / 5,000자(기술: 9,936 / 24,994 / 49,994). 기본값은 `medium` 과 같음. [Exa changelog](https://exa.ai/docs/changelog.md) 는 2026-12-16 에 이 옵션들과 헤더가 더는 필요 없다고 했지만, 2026-12-24 에 다시 보니 헤더 없이 보내면 여전히 400. `highlights: true` 만 보내면 24,996자로 전과 같음 |
| `highlights.dynamic` | `true` | 같은 헤더 필요. 합계 9,700–12,000자 |
| `text` | `true` | 상한을 두지 않으면 페이지 10개에 뉴스 31,041자, 기술 145,916자 |
| `text.maxCharacters` | 500 / 5,000 | 합계 3,784–4,957자, 20,614–45,457자: 페이지당 상한 |
| `text.includeHtmlTags` | `true` | 텍스트 10개 모두 HTML 태그 포함 |
| `text.linkStyle` | `full` / `citation` | 기술에서 5,000자 상한 안에서는 차이 없음 |
| `text.verbosity` | `compact` / `standard` / `full` | 기술: 178,809 / 162,983 / 162,983. 기본값 `compact` 가 가장 길었음. 결과가 한두 페이지씩 달라 아직 판단 보류 |
| `text.includeSections` | `["body"]` | 기본과 동일 |
| `text.excludeSections` | `["navigation", "footer"]` | 뉴스는 길어지고(48,474) 기술은 짧아짐(137,429). 결과가 2페이지 다름: 뚜렷한 효과 없음 |
| `extras.links` / `imageLinks` | 5 | 결과 10개에 링크 40–41개, 이미지 링크 11–15개(결과당 5개 요청) |
| `extras.richImageLinks` | 5 | 하나도 오지 않음 |
| `maxAgeHours` | `0` / `24` / `-1` | 뉴스: `0` 은 10.5초, `24` 는 5.4초, `-1` 은 0.9초. 기술은 셋 다 0.5초. 가격 변화 없음 |
| `livecrawlTimeout` | 1,000, `maxAgeHours: 0` 과 함께 | 뉴스 10.5초가 2.2초로 |
| `summary` | `true` / `query` / `schema` | $0.017(페이지당 $0.001), 1.8–2.6초 증가. `schema` 요약은 짧고(합계 530–610자) 빠름(1.5초) |
| `snapshotAsOf` | 2026-09-01 | 403, 무료 플랜에 Snapshot 없음([#7](https://github.com/litkhai/notes-on-exa/issues/7)) |

#### 경계와 잘못된 값

모두 기술 질의로 확인했습니다. 400, 403 은 모두 과금되지 않았습니다.

- **spec 대로 거절.** `query: ""`, `numResults` 0 또는 `"ten"`, `includeDomains` 1,201개, `additionalQueries` `[]` 또는 11개, `text.maxCharacters` 0 또는 1,000,001, `highlights.maxCharacters` 0, `extras.links` −1 또는 1,001, `livecrawlTimeout` 90,001, 4,097자 `objective`, `userLocation.latitude` 91, `startPublishedDate: "not-a-date"`, `lite` 와 함께 쓴 `outputSchema`.
- **spec 범위 밖인데 받아들이고 과금.** `maxAgeHours` −2, 721(spec: −1~720).
- **받아들이고 조용히 무시.** 모르는 최상위 필드(`"foo": 1`)도 200 이었고 결과는 잡음 범위였습니다. 옵션 이름을 잘못 써도 오류 없이 넘어갑니다.

#### 폐기 예정 옵션

모두 기술 질의로 확인했고 각 $0.007 입니다. 하나만 빼고 모두 아직 받습니다.

- `crawledBeforeDate` 는 403, Snapshot 오류입니다. spec 이 대체로 `snapshotAsOf` 를 가리키는 것과 맞습니다.
- `contents.context` 는 최상위 `context` 문자열을 돌려줍니다. 26,727자이고, `maxCharacters: 2000` 을 주면 정확히 2,000자입니다.
- `subpages: 1` 은 하위 페이지 7개를, `subpageTarget: "docs"` 를 함께 주면 8개를 돌려줬습니다.
- `includeText`, `excludeText` 는 결과를 바꿨습니다(10개 중 6, 5개 겹침).
- `startCrawlDate`, `endCrawlDate`, `livecrawl: "always"`, `numSentences`, `highlightsPerUrl`, `richLinks`, `codeBlocks`, 최상위 `context` 는 잡음 이상의 효과가 없었습니다.

#### `/findSimilar`

- **가격:** 1회 $0.004 로 `lite` 와 같습니다. 가격표에는 없습니다. 결과 25개는 $0.019.
- **안정성:** URL 마다 두 번씩 돌린 결과가 똑같았습니다(10개 중 10개).
- **`excludeSourceDomain`:** 확인할 수 있는 효과가 없었습니다. `true`, `false`, 생략 모두 출처 도메인이 나오지 않았으니(매번 10개 중 0개), 이 옵션이 빼는 대상이 처음부터 없었습니다.

### 레시피

위 실측 기준입니다. 가격은 결과 10개 호출 1회 기준입니다.

- **가장 싸고 빠른 조회:** 하이라이트를 붙인 `type: lite`, $0.004, 약 300 ms. `fast` 는 피하세요. `lite` 결과를 $0.007 에 줍니다.
- **모델에 넘길 컨텍스트 줄이기:** `highlights: {maxCharacters: 1000}`, 또는 beta 헤더와 함께 `verbosity: low`. 기본값은 결과당 최대 2,500자를 보내며, 크기는 가격에 영향이 없습니다.
- **본문 전체, 단 상한을 두고:** `text.maxCharacters` 는 항상 지정하세요. 상한이 없으면 기술 페이지 10개가 14만 6천 자였습니다.
- **최근 뉴스:** `startPublishedDate` 를 쓰세요. 날짜 없는 페이지를 빼지만, `endPublishedDate` 는 빼지 않습니다. 기간을 엄격히 지키려면 결과마다 `publishedDate` 를 확인하세요.
- **특정 사이트만, 또는 사이트 묶음만:** `includeDomains` 는 정확했습니다(10개 중 10개). `excludeDomains` 는 해당 도메인을 모두 뺐습니다.
- **추가 비용 없이 순위 조정:** `objective` 가 `auto` 옵션 중 결과를 가장 크게 바꿨고 추가 비용이 없습니다.
- **실시간 최신성:** `maxAgeHours: 0` 은 몇 초를 더할 수 있습니다(뉴스 10초). `livecrawlTimeout` 과 함께 써서 대기 시간을 묶으세요.
- **결과 옆에 짧은 답:** `outputSchema: {type: "text"}` 는 추가 비용 없이 약 1.5초가 더 걸립니다. `stream: true` 면 첫 이벤트가 약 1.1초에 옵니다.
- **오타:** 모르는 필드는 거절되지 않고 무시되므로, 새 옵션은 한 번 효과를 확인한 뒤 의존하세요.

</div>

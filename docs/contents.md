---
layout: default
title: Contents
permalink: /contents/
---

# Contents

<div class="lang" data-lang="en" markdown="1">

## English

<div class="warn" markdown="1">
**Status: run 2026-12-14 to 24**

- 9 of 10 labs ran against the live API
- Lab 05 (Batch) not enabled for this team ([#8](https://github.com/litkhai/notes-on-exa/issues/8))
- Lab 08, a daily monitor, ran 2026-12-15 to 22 and is deleted
- API facts from the Exa docs, read 2026-12-14
</div>

Search finds pages; Contents reads pages you already have. `POST /contents` takes a list of URLs and returns clean text, highlights or summaries, handling JavaScript-rendered pages and PDFs ([Contents API](https://exa.ai/docs/contents/quickstart.md)). The same docs group two more APIs here: Monitors, which repeat a search on a schedule, and Batch, which runs requests asynchronously.

### Key concepts

| API | Does | Price (docs) |
|---|---|---|
| `/contents` | Text, highlights, summary for given URLs | $1 per 1,000 pages per content type; summary $1 per 1,000 pages |
| Monitors | A search on a schedule; new results only, sent to a webhook | $2 per 1,000 requests |
| Batch | Many API requests submitted at once, run asynchronously | Each request at its own rate |

- **`statuses`.** Every URL gets its own entry with `status` and `source` (for example `cached`). A request can succeed while some URLs fail, so the labs read `statuses`, not only `results`.
- **Highlights take a query.** On Contents, `highlights.query` says what to extract from the page; without it there is no search query to size excerpts against.
- **Monitors deduplicate.** Each run searches recent content and drops what earlier runs already returned ([Create a monitor](https://exa.ai/docs/reference/monitors/create-a-monitor.md)).
- **Bulk actions preview by default.** The monitors batch action has `dry_run` defaulting to `true`; deleting needs it set to `false` explicitly.

### Design notes

- **Highlights first, for the same reason as on Search.** In the [Langfuse search benchmark]({{ '/benchmark/' | relative_url }}), page text doubled input tokens without improving answers. Lab 01 measures the three content types on the same URLs, so the choice comes with numbers.
- **Search with contents, or search then Contents.** `/search` already attaches contents for up to 10 results. A separate `/contents` call earns its cost when the URLs come from somewhere else — a list you have, a citation to check, a page to re-read later.
- **Freshness has a price in time.** A low `maxAgeHours` makes Exa fetch the page live instead of serving its cache; lab 02 measures the difference from Seoul.
- **A webhook needs somewhere to land.** Lab 04 had none, so it could only read runs back. Lab 06 sent deliveries to a Vercel function from this repository (`websets/webhook-receiver/`), deployed to a throwaway project for the run and deleted afterwards.

### Labs

| Lab | Covers | Source page |
|---|---|---|
| 01 Three views of one page | Highlights with a query, text with `maxCharacters`, summary: size and cost | [Contents API](https://exa.ai/docs/contents/quickstart.md) |
| 02 Cached or live | `maxAgeHours` and the `source` in `statuses`; latency of each | [Contents reference](https://exa.ai/docs/reference/get-contents.md) |
| 03 Failure per URL | A mix of good, missing and blocked URLs; reading `statuses` | [Contents reference](https://exa.ai/docs/reference/get-contents.md) |
| 04 A monitor | Create, trigger by hand, receive new results, pause, delete | [Monitors API](https://exa.ai/docs/monitors/quickstart.md) |
| 05 Batch | Submit searches as a batch, poll, compare with sequential calls | [Batch API](https://exa.ai/docs/batch/quickstart.md) |
| 06 Monitors end to end | Deliveries to a receiver that verifies them, a second run that drops what the first returned, `outputSchema` | [Monitors API](https://exa.ai/docs/monitors/quickstart.md) |
| 07 Subpages | `subpages` and `subpageTarget` on one page: how many come back, which, and what they cost | [Contents reference](https://exa.ai/docs/reference/get-contents.md) |
| 08 A monitor for a week | A daily monitor left running for seven days: what each run brings, what repeats, what it costs | [Monitors API](https://exa.ai/docs/monitors/quickstart.md) |
| 09 Subpages at the limit | `subpages: 100`, the spec's maximum, on the same docs root, and 101 | [Contents reference](https://exa.ai/docs/reference/get-contents.md) |
| 10 A URL monitor | Pages of your choice instead of a search: the baseline, a change, and what a run bills | [URL monitors](https://exa.ai/docs/monitors/url-monitors.md) |

### Results

Run 2026-12-14 (labs 06–09 on 2026-12-15; lab 08 until 2026-12-22; lab 10 on 2026-12-24) from Seoul on the Starter plan, Python standard library over HTTPS (no SDK). Records: [`contents/results/`](https://github.com/litkhai/notes-on-exa/tree/main/contents/results), script [`contents/labs.py`](https://github.com/litkhai/notes-on-exa/tree/main/contents/labs.py).

<figure class="shot"><img src="{{ '/assets/shots/run-contents.png' | relative_url }}" alt="Terminal capture of the Contents lab runs"><figcaption>Billed calls of the track as recorded in <code>results/ledger.csv</code>, drawn by <code>scripts/render-shots.py</code>. Polling calls are left out.</figcaption></figure>

| Lab | What came back |
|---|---|
| 01 Three views of one page | Three URLs per request, $0.003 each time, so $0.001 per page for highlights, text or summary alike. Highlights with a query: 253, 831 and 6,411 characters (2.6 s, one page crawled live). Full text: 4,613, 66,972 and 51,865. `maxCharacters: 5000` capped the two long pages exactly. Summaries: 450–615 characters in 2.2 s |
| 02 Cached or live | Default and `maxAgeHours: 24`: all three pages `cached`, about 200 ms. `maxAgeHours: 0`: two of three `crawled`, 1,093 ms; the same request repeated at once came back `cached` in 190 ms |
| 03 Failure per URL | The request returned HTTP 200; failures were per URL in `statuses`: `CRAWL_NOT_FOUND` (404) for a missing page, `CRAWL_NETWORK_ERROR` for an unresolvable host, `CRAWL_SSL_ERROR` for a TLS failure. Only the page that succeeded was billed: $0.001 |
| 04 A monitor | `webhook` is required: without it, `400 INVALID_REQUEST` (*Invalid input*); the URL must be public HTTPS. Created (201) with a `webhookSecret` in the response and `nextRunAt` null; a manual trigger produced a run that completed in 21.2 s with `output.content`, `grounding` and 2 `results`. The run carried no `costDollars`. Deleted afterwards |
| 05 Batch | `403 FEATURE_DISABLED`: *The batch endpoint is not enabled for your team*. Not run |
| 06 Monitors end to end | Run 2026-12-15, following lab 04, which had nowhere to receive. Two monitors pointed at the receiver in [`websets/webhook-receiver/`](https://github.com/litkhai/notes-on-exa/tree/main/websets/webhook-receiver), deployed to a throwaway Vercel project with both one-time secrets: A, highlights and a `1h` interval; B, manual only, with an `outputSchema` (project, version, date). A ran twice by hand and B once. Each run completed in 27–38 s and Exa sent one `monitor.run.completed` per run, 3 in all, each verified with its own monitor's secret and answered 200 within a second of being sent. Monitors keep no delivery history, so the receiver logged each delivery and the lab read the Vercel log. A's second run returned 2 results and repeated none of the first run's 3 URLs, as the docs describe. A's `content` is a text summary with numbered citations; B's is an object matching the schema (ClickHouse stable releases with dates) with 15 `grounding` entries, one per field. Created on a `1h` interval, A had `nextRunAt` null when created and, after the manual runs, a time about an hour after creation. A read of a monitor never returns `webhookSecret`. Both monitors and the Vercel project were deleted before A's first scheduled run |
| 07 Subpages | Run 2026-12-15 on `postgresql.org/docs/current/` and `exa.ai/docs`, text capped at 300 characters. Billing is per page, the root plus each subpage at $0.001: 0 subpages $0.001, 3 $0.004, 10 $0.011. Subpages came back in link order (preface, what is PostgreSQL, history…). `subpageTarget` changed nothing on either site: `release notes`, `[indexes, json]` and, on exa.ai, `pricing` returned the same pages as no target. The spec marks `subpages` deprecated on `/search`; sent at the top level it was ignored with an `IGNORED_FIELD` warning (*Send it as contents.subpages*). `contents.subpages: 3` worked, and that search, three subpages included, cost $0.007 like any other |
| 08 A monitor for a week | Run 2026-12-15 to 2026-12-22. One monitor, `period: 1d`, five results with highlights, for *new releases of open-source LLM inference engines such as vLLM, SGLang and llama.cpp*; the webhook pointed at this site, as in lab 04, and runs were read back through `GET /monitors/{id}/runs`. Nine runs, one triggered by hand at creation and eight scheduled, all `completed` in 7.8–58.3 s. **Schedule:** created 13:22 UTC, but the scheduled runs started between 18:10 and 18:36 UTC, not at the creation time the spec describes. **New results only:** each run's search found 5 results (request history) and the run delivered 1 to 5, 30 in all over 29 URLs. That fits the docs, which say a run drops results matching earlier ones; the dropped results are not listed. The one URL delivered twice was a daily digest page, two days apart. **What it found:** 24 of the 30 were llama.cpp builds or pull requests, 3 SGLang, 3 digest pages, and none was a page about a vLLM release. **Highlights:** requested on every run, missing from the first two (6 results) and present on all 24 results after that. Exa's [changelog](https://exa.ai/docs/changelog.md) made a new highlights model the default on 2026-12-16, the day they first appeared; that is a coincidence in time, not a confirmed cause. **Cost:** nine `fast` searches, $0.063. Deleted 2026-12-22 |
| 09 Subpages at the limit | Run 2026-12-15 on `postgresql.org/docs/current/`, text capped at 300 characters. `subpages: 101` returned `400 INVALID_REQUEST_BODY` (*expected an integer from 0 to 100*), not billed. `subpages: 100` returned all 100 in 461 ms from the cache, all distinct, all under the root, for $0.101: the root and 100 subpages at $0.001 each. They are the root page's own links in page order, from the preface to the glossary: a fetch of the page found 106 links, and the 100 came in the same order, the first ten the same as lab 07's. So `subpages` reads the links of the page you give it, one level down, not a crawl of the site |
| 10 A URL monitor | Run 2026-12-24. One monitor of `type: "url"` on three pages: the Hacker News front page, Wikipedia's Current events portal and a PostgreSQL docs page. No schedule; three runs triggered by hand within 42 seconds. **Baseline:** the first run returned `hasChange: false` and `previousFetchedAt: null` for every page, as the docs say. **A page is not always read again:** the second run, 21 seconds later, compared Hacker News and PostgreSQL with the very copy the first run had used (`fetchedAt` equal to `previousFetchedAt`), so it could not have found a change. In these runs copies up to 53 seconds old were reused, and the two that were over a minute old were fetched again. **A change:** the third run fetched Hacker News anew and reported `hasChange: true` with a written summary of 1,246 characters and a unified diff of 2,805 (14 lines added, 14 removed). Most of it was points, comment counts and rank moves; no `instructions` were set to leave those out. Runs took 1.3, 1.5 and 8.1 s, the longest being the one that wrote a summary. **Cost:** $0.001 a page and run, $0.009 in all, charged for reused copies and unchanged pages too. Deleted after the third run |

<figure class="shot"><img src="{{ '/assets/shots/detail-monitors.png' | relative_url }}" alt="Receiver log lines: a rejected curl probe and three verified monitor.run.completed deliveries; below, the three runs with result counts, grounding and no cost field"><figcaption>Contents 06: what the receiver logged, and the three runs read back. A2 repeated none of A1's URLs.</figcaption></figure>

<figure class="shot"><img src="{{ '/assets/shots/detail-monitor-week.png' | relative_url }}" alt="Nine runs of the lab 08 monitor from 2026-12-15 to 2026-12-22 with start time, completed status, duration, number of results, results with highlights and repeated URLs, then the delete call answered 200"><figcaption>Contents 08: the nine runs, each with its first result. Runs 1 and 2 came without highlights; run 5 repeated one URL.</figcaption></figure>

<figure class="shot"><img src="{{ '/assets/shots/detail-url-monitor.png' | relative_url }}" alt="Three runs of the lab 10 URL monitor: per page the time it was fetched, the copy it was compared with, whether it changed, and the size of summary and diff; only Hacker News in run 3 changed"><figcaption>Lab 10, drawn by <code>scripts/render-detail-shots.py</code> from <code>contents/results/10-url-monitor.json</code>. Page text, diffs and summaries are not stored, only their sizes.</figcaption></figure>

<figure class="shot"><img src="{{ '/assets/shots/dashboard-monitors.png' | relative_url }}" alt="Exa dashboard Monitors playground: query box, daily schedule, structured outputs toggle, webhook URL field, templates list and generated Python code. Team, user and balance hidden"><figcaption>The dashboard's Monitors playground offers a temporary public webhook.site URL when the field is left blank. Team, user and balance hidden.</figcaption></figure>

### In the dashboard

Screens of [dashboard.exa.ai](https://dashboard.exa.ai) taken 2026-12-15 on the account that ran the labs; the request histories of labs 08 and 10 were taken 2026-12-24.

- **Contents playground.** URLs in, one per line; highlights are on by default, with switches for full text, an AI summary, page links and media, and subpages. Under *Content freshness*, Snapshot reads *Not available on Free plans* — the same refusal as Search lab 06 ([#7](https://github.com/litkhai/notes-on-exa/issues/7)) — and livecrawl is a menu. `exa.ai` came back `CACHED` in 0.024 s.
- **Monitor runs are billed as searches.** Request history lists each monitor run as a Search row with search type `fast`, source `API` and a cost of $0.0070: the lab 04 run at 23:07 and the three lab 06 runs at 00:27–00:28 (KST), each with the monitor's own query. The run objects carry no cost and Usage has no Monitors entry, so this list is the only place the charge shows. Four runs, $0.028.

<figure class="shot"><img src="{{ '/assets/shots/dashboard-contents.png' | relative_url }}" alt="Contents playground: exa.ai as the URL, highlights on, switches for full text, AI summary, links and subpages; content freshness with Snapshot not available on Free plans; result cached in 0.024 s"><figcaption>Contents playground. Snapshot is greyed out on the free plan. Name, email, team ID, key and balance hidden.</figcaption></figure>

<figure class="shot"><img src="{{ '/assets/shots/dashboard-requests.png' | relative_url }}" alt="Request History, Search tab, 30 days: rows with time, query, request ID, source (API, EXA-JS-SDK, VERCEL-AI-SDK), API key, status, duration, cost $0.0070, search type and results; three monitor queries with search type fast"><figcaption>Request history. The three rows with type <code>fast</code> are the lab 06 monitor runs.</figcaption></figure>

- **Subpages in request history.** The *Contents* tab lists lab 07's calls at 8–23 ms each, so the pages came from the cache, with *Results 1* even when ten subpages came back; only the cost ($0.0010, $0.0040, $0.011) shows how many pages were billed.

<figure class="shot"><img src="{{ '/assets/shots/dashboard-requests-subpages.png' | relative_url }}" alt="Request History, Contents tab: rows for postgresql.org/docs/current and exa.ai/docs, durations 8 to 23 ms, costs $0.0010, $0.0040, $0.0060 and $0.011, results 1 on every row"><figcaption>Lab 07 in request history: one result per row, the subpages visible only in the cost.</figcaption></figure>

- **Monitors page.** The list shows lab 08's monitor as *Every day*. The create form says a blank webhook URL gets a temporary public webhook.site URL, so deliveries would go to a third-party site anyone with the link can read.

<figure class="shot"><img src="{{ '/assets/shots/dashboard-monitors-daily.png' | relative_url }}" alt="Monitors page: create form with a Daily cadence, a Webhook URL field noting that a blank value uses a temporary public webhook.site URL, and the active list with the notes-on-exa lab 08 monitor scheduled every day"><figcaption>Lab 08's monitor in the Monitors list. A blank webhook URL would mean a public webhook.site URL.</figcaption></figure>

- **A week of runs in request history.** Lab 08's nine runs are nine Search rows, type `fast`, $0.0070 each, always with *Results 5*. That is what the search found; the run itself delivered between 1 and 5.

<figure class="shot"><img src="{{ '/assets/shots/dashboard-requests-monitor-week.webp' | relative_url }}" alt="Request History filtered to type fast: the lab 08 monitor query on Dec 20, 21, 22 and 23 KST, around 03:10 to 03:22, each with status 200, 169 to 278 ms, cost $0.0070 and 5 results"><figcaption>Lab 08's last four runs in request history, times in KST. Billing is per search, whatever number of results the run delivers.</figcaption></figure>

- **A URL monitor in request history.** Lab 10's runs are *Contents* rows, one per page, $0.0010 each. The pages fetched anew took 358 to 620 ms, the reused copies 17 to 34 ms, at the same price.

<figure class="shot"><img src="{{ '/assets/shots/dashboard-requests-url-monitor.webp' | relative_url }}" alt="Request History, Contents tab, Dec 24 KST: nine rows at 09:51:29, 09:51:49 to 50 and 09:52:12 for news.ycombinator.com, the Wikipedia Current events portal and a PostgreSQL docs page, each $0.0010 with 1 result; between them three rows from other labs, one a 400"><figcaption>Lab 10's three runs, three rows each, times in KST. The two <code>exa.ai</code> rows and the 400 belong to Integrations 06 and the options re-check of the same day.</figcaption></figure>

### Cost

The track used $0.317: by summed `costDollars`, 31 pages at $0.001 for labs 01–03 and 06, $0.085 for lab 07 (run twice; the second run added the exa.ai and `contents.subpages` cases) and $0.101 for lab 09; and thirteen monitor runs at $0.007 (four in labs 04 and 06, nine in lab 08), read from the dashboard's request history because the runs report no cost. Each run was billed as one `fast` search, not at the $2 per 1,000 requests the pricing page lists for Monitors. Lab 10's three URL monitor runs were nine page reads at $0.001, also read from the request history. Lab 06's Vercel function ran on the litkhai team's plan for about three minutes. Contents is the cheapest call Exa has: 100 pages with highlights is $0.10.

### Not covered

Crawling a whole site: `subpages` stops at 100 and, in lab 09, read only the links of the page it was given, one level down.

</div>

<div class="lang" data-lang="ko" markdown="1">

## 한국어

<div class="warn" markdown="1">
**상태: 2026-12-14 ~ 24 실행**

- 실습 10개 중 9개를 실제 API 로 실행
- 실습 05(Batch)는 이 팀에 열려 있지 않음([#8](https://github.com/litkhai/notes-on-exa/issues/8))
- 실습 08 의 일일 모니터는 2026-12-15 ~ 22 에 돌았고 삭제함
- API 사실은 Exa 문서(2026-12-14 확인)에서
</div>

Search 는 페이지를 찾고, Contents 는 이미 가진 페이지를 읽습니다. `POST /contents` 는 URL 목록을 받아 깨끗한 본문, 하이라이트, 요약을 돌려주며 JavaScript 로 그리는 페이지와 PDF 도 처리합니다([Contents API](https://exa.ai/docs/contents/quickstart.md)). 같은 문서는 API 두 개를 여기에 함께 묶습니다. 정해진 주기로 검색을 반복하는 Monitors, 요청을 비동기로 돌리는 Batch 입니다.

### 핵심 개념

| API | 하는 일 | 요금 (문서) |
|---|---|---|
| `/contents` | 주어진 URL 의 본문, 하이라이트, 요약 | 콘텐츠 종류별 1,000페이지당 $1, 요약 1,000페이지당 $1 |
| Monitors | 주기적인 검색, 새 결과만 웹훅으로 | 1,000건당 $2 |
| Batch | 여러 API 요청을 한꺼번에 제출해 비동기로 실행 | 각 요청의 요금 그대로 |

- **`statuses`.** URL 마다 `status` 와 `source`(예: `cached`)를 담은 항목이 따로 옵니다. 요청은 성공해도 일부 URL 은 실패할 수 있으므로 실습은 `results` 만이 아니라 `statuses` 를 읽습니다.
- **하이라이트는 쿼리를 받습니다.** Contents 에서는 `highlights.query` 가 페이지에서 무엇을 뽑을지 정합니다. 없으면 발췌 크기를 맞출 검색 쿼리가 없습니다.
- **Monitors 는 중복을 뺍니다.** 매 실행이 최근 콘텐츠를 검색하고 앞선 실행이 이미 돌려준 것은 버립니다([Create a monitor](https://exa.ai/docs/reference/monitors/create-a-monitor.md)).
- **일괄 작업은 기본이 미리 보기.** monitors 일괄 작업의 `dry_run` 기본값은 `true` 이고, 삭제하려면 `false` 로 명시해야 합니다.

### 설계 포인트

- **Search 와 같은 이유로 highlights 먼저.** [Langfuse 검색 벤치마크]({{ '/benchmark/' | relative_url }})에서 페이지 본문은 입력 토큰을 두 배로 늘렸지만 답은 나아지지 않았습니다. 실습 01 은 같은 URL 에서 세 가지 콘텐츠 종류를 재서 숫자와 함께 고르게 합니다.
- **본문 붙인 검색이냐, 검색 후 Contents 냐.** `/search` 는 결과 10개까지 본문을 이미 붙여 줍니다. 따로 `/contents` 를 부를 가치가 있는 것은 URL 이 다른 데서 올 때입니다. 가진 목록, 확인할 인용, 나중에 다시 읽을 페이지.
- **신선도는 시간으로 값을 치릅니다.** `maxAgeHours` 를 낮추면 Exa 는 캐시 대신 페이지를 실시간으로 가져옵니다. 실습 02 가 서울에서 그 차이를 잽니다.
- **웹훅은 받을 곳이 필요합니다.** 실습 04 는 받을 곳이 없어 실행 결과를 다시 읽기만 했습니다. 실습 06 은 이 저장소의 Vercel 함수(`websets/webhook-receiver/`)를 실행 동안만 임시 프로젝트에 배포해 전달을 받고, 끝난 뒤 지웠습니다.

### 실습

| 실습 | 다루는 것 | 출처 페이지 |
|---|---|---|
| 01 한 페이지의 세 가지 모습 | 쿼리 붙인 하이라이트, `maxCharacters` 본문, 요약: 크기와 비용 | [Contents API](https://exa.ai/docs/contents/quickstart.md) |
| 02 캐시냐 실시간이냐 | `maxAgeHours` 와 `statuses` 의 `source`, 각각의 지연 | [Contents reference](https://exa.ai/docs/reference/get-contents.md) |
| 03 URL 별 실패 | 정상·없음·차단 URL 을 섞어 `statuses` 읽기 | [Contents reference](https://exa.ai/docs/reference/get-contents.md) |
| 04 모니터 하나 | 만들기, 수동 실행, 새 결과 받기, 일시 정지, 삭제 | [Monitors API](https://exa.ai/docs/monitors/quickstart.md) |
| 05 Batch | 검색을 배치로 제출, 폴링, 순차 호출과 비교 | [Batch API](https://exa.ai/docs/batch/quickstart.md) |
| 06 Monitors 끝까지 | 검증하는 수신처로 전달, 첫 실행 결과를 빼는 두 번째 실행, `outputSchema` | [Monitors API](https://exa.ai/docs/monitors/quickstart.md) |
| 07 하위 페이지 | 한 페이지에 `subpages`, `subpageTarget`: 몇 개가, 어떤 페이지가 오고 얼마인지 | [Contents reference](https://exa.ai/docs/reference/get-contents.md) |
| 08 일주일 도는 모니터 | 일주일 동안 두는 일일 모니터: 실행마다 무엇이 오고, 무엇이 반복되고, 얼마인지 | [Monitors API](https://exa.ai/docs/monitors/quickstart.md) |
| 09 상한까지 하위 페이지 | 같은 문서 루트에 spec 최대값인 `subpages: 100`, 그리고 101 | [Contents reference](https://exa.ai/docs/reference/get-contents.md) |
| 10 URL 모니터 | 검색 대신 직접 고른 페이지를 본다: 기준, 변경, 실행의 과금 | [URL monitors](https://exa.ai/docs/monitors/url-monitors.md) |

### 결과

2026-12-14(실습 06–09 는 2026-12-15, 실습 08 은 2026-12-22 까지, 실습 10 은 2026-12-24) 서울에서 Starter 플랜으로 실행, Python 표준 라이브러리로 HTTPS 호출(SDK 미사용). 기록: [`contents/results/`](https://github.com/litkhai/notes-on-exa/tree/main/contents/results), 스크립트 [`contents/labs.py`](https://github.com/litkhai/notes-on-exa/tree/main/contents/labs.py).

<figure class="shot"><img src="{{ '/assets/shots/run-contents.png' | relative_url }}" alt="Contents 실습 실행 화면"><figcaption><code>results/ledger.csv</code> 에 기록된 이 트랙의 과금 호출을 <code>scripts/render-shots.py</code> 로 그린 것. 폴링 호출은 뺐습니다.</figcaption></figure>

| 실습 | 결과 |
|---|---|
| 01 한 페이지의 세 가지 보기 | 요청당 URL 3개, 매번 $0.003 으로 highlights, text, summary 모두 페이지당 $0.001 였습니다. 질의를 준 highlights: 253, 831, 6,411자(2.6초, 한 페이지는 실시간 크롤). 전체 text: 4,613, 66,972, 51,865자. `maxCharacters: 5000` 은 긴 두 페이지를 정확히 잘랐습니다. summary: 2.2초에 450–615자 |
| 02 캐시 대 실시간 | 기본값과 `maxAgeHours: 24`: 세 페이지 모두 `cached`, 약 200 ms. `maxAgeHours: 0`: 셋 중 둘이 `crawled`, 1,093 ms. 같은 요청을 바로 다시 보내니 190 ms 에 `cached` 로 왔습니다 |
| 03 URL 별 실패 | 요청 자체는 HTTP 200 이고, 실패는 `statuses` 에 URL 별로 왔습니다: 없는 페이지는 `CRAWL_NOT_FOUND`(404), 이름을 풀 수 없는 호스트는 `CRAWL_NETWORK_ERROR`, TLS 실패는 `CRAWL_SSL_ERROR`. 성공한 페이지만 과금됐습니다: $0.001 |
| 04 모니터 | `webhook` 은 필수입니다. 없으면 `400 INVALID_REQUEST`(*Invalid input*), URL 은 공개 HTTPS 여야 합니다. 생성(201) 응답에 `webhookSecret` 이 있었고 `nextRunAt` 은 null. 수동 실행은 21.2초에 끝났고 `output.content`, `grounding`, `results` 2건이 왔습니다. 실행에는 `costDollars` 가 없었습니다. 끝나고 삭제했습니다 |
| 05 Batch | `403 FEATURE_DISABLED`: *The batch endpoint is not enabled for your team*. 실행하지 못했습니다 |
| 06 Monitors 끝까지 | 2026-12-15 실행. 받을 곳이 없던 실습 04 에 이어서. 모니터 둘을 [`websets/webhook-receiver/`](https://github.com/litkhai/notes-on-exa/tree/main/websets/webhook-receiver) 의 수신처로 보냈고, 수신처는 두 모니터의 일회용 secret 을 넣어 임시 Vercel 프로젝트에 배포했습니다. A 는 highlights 와 `1h` 주기, B 는 수동 전용에 `outputSchema`(프로젝트, 버전, 날짜). A 를 두 번, B 를 한 번 수동으로 돌렸습니다. 실행은 각각 27–38초에 끝났고 Exa 는 실행마다 `monitor.run.completed` 를 하나씩, 모두 3건 보냈으며, 각각 자기 모니터의 secret 으로 검증돼 보낸 지 1초 안에 200 을 받았습니다. Monitors 는 전달 기록을 남기지 않으므로 수신처가 전달마다 로그를 남기고 실습이 Vercel 로그를 읽었습니다. A 의 두 번째 실행은 결과 2건으로, 첫 실행의 URL 3개를 하나도 되풀이하지 않았습니다(문서 설명대로). A 의 `content` 는 번호 인용이 달린 텍스트 요약이고, B 의 `content` 는 스키마에 맞는 객체(날짜가 붙은 ClickHouse stable 릴리스)이며 `grounding` 은 필드마다 하나씩 15개였습니다. `1h` 주기로 만든 A 는 만들 때 `nextRunAt` 이 null 이었고, 수동 실행 뒤에는 생성 약 1시간 뒤 시각이 들어 있었습니다. 모니터를 다시 읽어도 `webhookSecret` 은 나오지 않습니다. 두 모니터와 Vercel 프로젝트는 A 의 첫 예약 실행 전에 지웠습니다 |
| 07 하위 페이지 | 2026-12-15, `postgresql.org/docs/current/` 와 `exa.ai/docs` 에서 본문을 300자로 잘라 실행. 과금은 페이지 단위로, 루트와 하위 페이지마다 $0.001 입니다. 하위 0개 $0.001, 3개 $0.004, 10개 $0.011. 하위 페이지는 링크 순서대로 왔습니다(preface, what is PostgreSQL, history…). `subpageTarget` 은 두 사이트 모두에서 아무것도 바꾸지 않았습니다. `release notes`, `[indexes, json]`, exa.ai 의 `pricing` 모두 대상이 없을 때와 같은 페이지였습니다. spec 은 `/search` 의 `subpages` 를 deprecated 로 표시하고, 최상위에 보내면 `IGNORED_FIELD` 경고(*Send it as contents.subpages*)와 함께 무시됐습니다. `contents.subpages: 3` 은 동작했고, 하위 페이지 3개를 포함한 그 검색도 다른 검색처럼 $0.007 이었습니다 |
| 08 일주일 도는 모니터 | 2026-12-15 ~ 2026-12-22 실행. 모니터 하나, `period: 1d`, 하이라이트 붙은 결과 5개, 질의는 *new releases of open-source LLM inference engines such as vLLM, SGLang and llama.cpp*. 웹훅은 실습 04 처럼 이 사이트를 가리켰고, 실행 결과는 `GET /monitors/{id}/runs` 로 읽었습니다. 실행은 9회로, 만들 때 수동 1회와 예약 8회이며 모두 7.8–58.3초에 `completed` 로 끝났습니다. **일정:** 13:22 UTC 에 만들었지만 예약 실행은 18:10–18:36 UTC 에 시작했습니다. spec 이 설명하는 생성 시각이 아닙니다. **새 결과만:** 실행마다 검색은 5건을 찾았고(요청 기록) 전달된 것은 1–5건, 모두 30건에 URL 29개입니다. 이전 실행과 겹치는 결과는 뺀다는 문서 설명과 맞지만, 무엇이 빠졌는지는 나오지 않습니다. 두 번 온 URL 하나는 이틀 간격으로 온 일일 다이제스트 페이지입니다. **찾은 것:** 30건 중 24건이 llama.cpp 빌드나 풀 리퀘스트, 3건이 SGLang, 3건이 다이제스트였고, vLLM 릴리스를 다룬 페이지는 없었습니다. **하이라이트:** 매번 요청했지만 처음 두 실행(6건)에는 없었고 그 뒤 24건에는 모두 있었습니다. Exa [changelog](https://exa.ai/docs/changelog.md) 에 따르면 새 하이라이트 모델이 기본이 된 날이 2026-12-16 으로, 처음 오기 시작한 날과 같습니다. 시점이 겹친다는 것이고 원인으로 확인한 것은 아닙니다. **비용:** `fast` 검색 9회, $0.063. 2026-12-22 에 삭제했습니다 |
| 09 상한까지 하위 페이지 | 2026-12-15, `postgresql.org/docs/current/` 에서 본문을 300자로 잘라 실행. `subpages: 101` 은 `400 INVALID_REQUEST_BODY`(*expected an integer from 0 to 100*)로 과금되지 않았습니다. `subpages: 100` 은 캐시에서 461 ms 에 100개를 모두 돌려줬고, 모두 서로 다르고 루트 아래였으며, 비용은 $0.101 로 루트와 하위 100개가 각각 $0.001 입니다. 100개는 루트 페이지 자체의 링크를 페이지 순서대로, 머리말부터 용어집까지 담은 것입니다. 페이지를 직접 받아 보니 링크가 106개였고, 100개가 같은 순서로 왔으며 앞 10개는 실습 07 과 같았습니다. 즉 `subpages` 는 사이트를 크롤링하는 게 아니라 준 페이지의 링크를 한 단계 읽습니다 |
| 10 URL 모니터 | 2026-12-24 실행. `type: "url"` 모니터 하나로 세 페이지를 봤습니다: Hacker News 첫 화면, Wikipedia 의 Current events 포털, PostgreSQL 문서 한 쪽. 일정 없이 42초 안에 손으로 세 번 실행했습니다. **기준:** 첫 실행은 문서대로 모든 페이지에 `hasChange: false`, `previousFetchedAt: null` 을 돌려줬습니다. **페이지를 매번 다시 읽지는 않습니다:** 21초 뒤의 두 번째 실행은 Hacker News 와 PostgreSQL 을 첫 실행이 쓴 바로 그 사본과 비교했습니다(`fetchedAt` 과 `previousFetchedAt` 이 같음). 변경을 찾을 수 없는 비교입니다. 이 실행들에서 53초까지 된 사본은 다시 쓰였고, 1분이 넘은 사본 두 개는 새로 읽혔습니다. **변경:** 세 번째 실행은 Hacker News 를 새로 읽고 `hasChange: true` 와 함께 글로 쓴 요약 1,246자, unified diff 2,805자(추가 14줄, 삭제 14줄)를 돌려줬습니다. 대부분 점수, 댓글 수, 순위 이동이었습니다. 이런 것을 빼 달라는 `instructions` 는 넣지 않았습니다. 실행 시간은 1.3, 1.5, 8.1초였고, 요약을 쓴 실행이 가장 길었습니다. **비용:** 페이지와 실행마다 $0.001, 모두 $0.009. 다시 쓴 사본과 바뀌지 않은 페이지도 과금됩니다. 세 번째 실행 뒤 삭제했습니다 |

<figure class="shot"><img src="{{ '/assets/shots/detail-monitors.png' | relative_url }}" alt="수신처 로그: 거절된 curl 확인 요청 1건과 검증된 monitor.run.completed 전달 3건, 아래에 결과 수와 grounding, 비용 필드가 없는 실행 3건"><figcaption>Contents 06: 수신처가 남긴 로그와 다시 읽은 실행 3건. A2 는 A1 의 URL 을 하나도 되풀이하지 않았습니다.</figcaption></figure>

<figure class="shot"><img src="{{ '/assets/shots/detail-monitor-week.png' | relative_url }}" alt="실습 08 모니터의 2026-12-15 ~ 2026-12-22 실행 9회: 시작 시각, completed 상태, 소요 시간, 결과 수, 하이라이트가 있는 결과 수, 되풀이된 URL 수, 그리고 200 을 받은 삭제 호출"><figcaption>Contents 08: 실행 9회와 각 실행의 첫 결과. 1, 2회차에는 하이라이트가 없었고, 5회차에 URL 하나가 되풀이됐습니다.</figcaption></figure>

<figure class="shot"><img src="{{ '/assets/shots/detail-url-monitor.png' | relative_url }}" alt="실습 10 URL 모니터의 실행 세 번: 페이지마다 읽은 시각, 비교한 사본, 변경 여부, 요약과 diff 의 크기. 세 번째 실행의 Hacker News 만 바뀜"><figcaption>실습 10. <code>scripts/render-detail-shots.py</code> 가 <code>contents/results/10-url-monitor.json</code> 에서 그린 화면. 페이지 글, diff, 요약은 저장하지 않고 크기만 남깁니다.</figcaption></figure>

<figure class="shot"><img src="{{ '/assets/shots/dashboard-monitors.png' | relative_url }}" alt="Exa 대시보드 Monitors 플레이그라운드: 쿼리 입력, 매일 주기, 구조화 출력 토글, 웹훅 URL 칸, 템플릿 목록, 생성된 Python 코드. 팀, 사용자, 잔액은 가렸다"><figcaption>대시보드의 Monitors 플레이그라운드는 웹훅 칸을 비우면 임시 공개 webhook.site URL 을 쓰게 해 줍니다. 팀, 사용자, 잔액은 가렸습니다.</figcaption></figure>

### 대시보드에서

실습을 실행한 계정으로 2026-12-15 에 찍은 [dashboard.exa.ai](https://dashboard.exa.ai) 화면입니다. 실습 08 과 10 의 요청 기록만 2026-12-24 에 찍었습니다.

- **Contents 놀이터.** URL 을 한 줄에 하나씩 넣습니다. 하이라이트가 기본으로 켜져 있고, 전체 본문, AI 요약, 페이지 링크와 미디어, 서브페이지 스위치가 있습니다. *Content freshness* 아래 Snapshot 은 *Not available on Free plans* 로, Search 실습 06 이 받은 거절과 같습니다([#7](https://github.com/litkhai/notes-on-exa/issues/7)). livecrawl 은 메뉴로 고릅니다. `exa.ai` 는 0.024초에 `CACHED` 로 왔습니다.
- **모니터 실행은 검색으로 과금됩니다.** 요청 기록(Request history)에 모니터 실행이 하나씩 Search 행으로 남아 있고, 검색 유형 `fast`, 출처 `API`, 비용 $0.0070 입니다. 실습 04 의 23:07 실행 1회와 실습 06 의 00:27–00:28(KST) 실행 3회로, 각 모니터의 질의가 그대로 적혀 있습니다. 실행 객체에는 비용이 없고 Usage 에도 Monitors 항목이 없어서, 과금은 이 목록에서만 보입니다. 4회 $0.028.

<figure class="shot"><img src="{{ '/assets/shots/dashboard-contents.png' | relative_url }}" alt="Contents 놀이터: URL exa.ai, 하이라이트 켬, 전체 본문·AI 요약·링크·서브페이지 스위치, Snapshot 이 무료 플랜 불가로 표시된 신선도 설정, 0.024초에 캐시에서 온 결과"><figcaption>Contents 놀이터. 무료 플랜에서는 Snapshot 이 비활성입니다. 이름, 이메일, 팀 ID, 키, 잔액은 가렸습니다.</figcaption></figure>

<figure class="shot"><img src="{{ '/assets/shots/dashboard-requests.png' | relative_url }}" alt="요청 기록, Search 탭, 30일: 시각, 질의, 요청 ID, 출처(API, EXA-JS-SDK, VERCEL-AI-SDK), 키, 상태, 소요 시간, 비용 $0.0070, 검색 유형, 결과 수. 검색 유형이 fast 인 모니터 질의 3건"><figcaption>요청 기록. 유형이 <code>fast</code> 인 세 행이 실습 06 의 모니터 실행입니다.</figcaption></figure>

- **요청 기록의 하위 페이지.** *Contents* 탭에 실습 07 의 호출이 건당 8–23 ms 로 나옵니다. 캐시에서 왔다는 뜻이고, 하위 페이지가 10개 와도 *Results* 는 1 입니다. 몇 페이지가 과금됐는지는 비용($0.0010, $0.0040, $0.011)으로만 보입니다.

<figure class="shot"><img src="{{ '/assets/shots/dashboard-requests-subpages.png' | relative_url }}" alt="요청 기록 Contents 탭: postgresql.org/docs/current 와 exa.ai/docs 행, 지연 8–23 ms, 비용 $0.0010, $0.0040, $0.0060, $0.011, 모든 행의 결과 1"><figcaption>요청 기록의 실습 07: 행마다 결과 1, 하위 페이지는 비용에만 보입니다.</figcaption></figure>

- **Monitors 페이지.** 목록에 실습 08 의 모니터가 *Every day* 로 보입니다. 만들기 양식에는 웹훅 URL 을 비우면 임시 공개 webhook.site URL 을 쓴다고 적혀 있습니다. 링크만 있으면 누구나 볼 수 있는 외부 사이트로 전달이 간다는 뜻입니다.

<figure class="shot"><img src="{{ '/assets/shots/dashboard-monitors-daily.png' | relative_url }}" alt="Monitors 페이지: Daily 주기의 만들기 양식, 비우면 임시 공개 webhook.site URL 을 쓴다는 Webhook URL 칸, 매일 도는 notes-on-exa 실습 08 모니터가 있는 활성 목록"><figcaption>Monitors 목록의 실습 08 모니터. 웹훅 URL 을 비우면 공개 webhook.site URL 이 됩니다.</figcaption></figure>

- **요청 기록의 일주일.** 실습 08 의 실행 9회는 Search 행 9개로, 모두 유형 `fast`, $0.0070, *Results* 5 입니다. 이 숫자는 검색이 찾은 수이고, 실행이 전달한 것은 1–5건입니다.

<figure class="shot"><img src="{{ '/assets/shots/dashboard-requests-monitor-week.webp' | relative_url }}" alt="유형 fast 로 거른 요청 기록: 실습 08 모니터의 질의가 KST 12월 20, 21, 22, 23일 03:10–03:22 무렵에 있고, 모두 상태 200, 169–278 ms, 비용 $0.0070, 결과 5"><figcaption>요청 기록에 남은 실습 08 의 마지막 실행 4회(KST). 전달된 결과 수와 상관없이 검색 단위로 과금됩니다.</figcaption></figure>

- **요청 기록의 URL 모니터.** 실습 10 의 실행은 *Contents* 행으로, 페이지마다 한 행, 각 $0.0010 입니다. 새로 읽은 페이지는 358–620 ms, 다시 쓴 사본은 17–34 ms 걸렸고 값은 같습니다.

<figure class="shot"><img src="{{ '/assets/shots/dashboard-requests-url-monitor.webp' | relative_url }}" alt="요청 기록 Contents 탭, KST 12월 24일: 09:51:29, 09:51:49–50, 09:52:12 에 news.ycombinator.com, Wikipedia Current events 포털, PostgreSQL 문서가 세 행씩 모두 아홉 행, 각 $0.0010, 결과 1. 사이에 다른 실습의 행 세 개가 있고 하나는 400"><figcaption>실습 10 의 실행 세 번, 실행마다 세 행. 시각은 KST. <code>exa.ai</code> 두 행과 400 은 같은 날의 Integrations 06 과 옵션 재확인입니다.</figcaption></figure>

### 비용

이 트랙은 $0.317 을 썼습니다. `costDollars` 합계로 실습 01–03, 06 의 31페이지 × $0.001, 실습 07 의 $0.085(두 번 실행, 두 번째에 exa.ai 와 `contents.subpages` 경우를 더함), 실습 09 의 $0.101, 그리고 모니터 실행 13회 × $0.007(실습 04, 06 의 4회와 실습 08 의 9회)입니다. 모니터 실행은 비용을 돌려주지 않아 대시보드 요청 기록에서 읽었습니다. 실행마다 `fast` 검색 1회로 과금됐고, 가격표가 Monitors 에 적은 1,000요청당 $2 가 아니었습니다. 실습 10 의 URL 모니터 실행 3회는 $0.001 짜리 페이지 읽기 9건이었고, 이것도 요청 기록에서 읽었습니다. 실습 06 의 Vercel 함수는 litkhai 팀 플랜에서 약 3분 돌았습니다. Contents 는 Exa 에서 가장 싼 호출로, highlights 100페이지가 $0.10 입니다.

### 다루지 않는 것

사이트 전체 크롤링. `subpages` 는 100개에서 멈추고, 실습 09 에서는 준 페이지의 링크만 한 단계 읽었습니다.

</div>

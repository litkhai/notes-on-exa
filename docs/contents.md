---
layout: default
title: Contents
permalink: /contents/
---

# Contents

<div class="lang" data-lang="en" markdown="1">

## English

<div class="warn" markdown="1">
**Status: run 2026-12-14.** Labs 01–04 ran against the live API; Batch (lab 05) is not enabled for this team. API facts are from the Exa docs, read 2026-12-14.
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

- **Highlights first, for the same reason as on Search.** In the [Langfuse search benchmark](https://clickhouse.litkhai.dev/en/articles/langfuse/langfuse-search-engine-bench/), page text doubled input tokens without improving answers. Lab 01 measures the three content types on the same URLs, so the choice comes with numbers.
- **Search with contents, or search then Contents.** `/search` already attaches contents for up to 10 results. A separate `/contents` call earns its cost when the URLs come from somewhere else — a list you have, a citation to check, a page to re-read later.
- **Freshness has a price in time.** A low `maxAgeHours` makes Exa fetch the page live instead of serving its cache; lab 02 measures the difference from Seoul.
- **A webhook needs somewhere to land.** The Monitors lab receives events on a local endpoint behind a tunnel, or on a Vercel function in this repository's project — decided when the lab is written.

### Labs

| Lab | Covers | Source page |
|---|---|---|
| 01 Three views of one page | Highlights with a query, text with `maxCharacters`, summary: size and cost | [Contents API](https://exa.ai/docs/contents/quickstart.md) |
| 02 Cached or live | `maxAgeHours` and the `source` in `statuses`; latency of each | [Contents reference](https://exa.ai/docs/reference/get-contents.md) |
| 03 Failure per URL | A mix of good, missing and blocked URLs; reading `statuses` | [Contents reference](https://exa.ai/docs/reference/get-contents.md) |
| 04 A monitor | Create, trigger by hand, receive new results, pause, delete | [Monitors API](https://exa.ai/docs/monitors/quickstart.md) |
| 05 Batch | Submit searches as a batch, poll, compare with sequential calls | [Batch API](https://exa.ai/docs/batch/quickstart.md) |

### Results

Run 2026-12-14 from Seoul on the Starter plan, Python standard library over HTTPS (no SDK). Records: [`contents/results/`](https://github.com/litkhai/notes-on-exa/tree/main/contents/results), script [`contents/labs.py`](https://github.com/litkhai/notes-on-exa/tree/main/contents/labs.py).

<figure class="shot"><img src="{{ '/assets/shots/run-contents.png' | relative_url }}" alt="Terminal capture of the Contents lab runs"><figcaption>Billed calls of the track as recorded in <code>results/ledger.csv</code>, drawn by <code>scripts/render-shots.py</code>. Polling calls are left out.</figcaption></figure>

| Lab | What came back |
|---|---|
| 01 Three views of one page | Three URLs per request, $0.003 each time, so $0.001 per page for highlights, text or summary alike. Highlights with a query: 253, 831 and 6,411 characters (2.6 s, one page crawled live). Full text: 4,613, 66,972 and 51,865. `maxCharacters: 5000` capped the two long pages exactly. Summaries: 450–615 characters in 2.2 s |
| 02 Cached or live | Default and `maxAgeHours: 24`: all three pages `cached`, about 200 ms. `maxAgeHours: 0`: two of three `crawled`, 1,093 ms; the same request repeated at once came back `cached` in 190 ms |
| 03 Failure per URL | The request returned HTTP 200; failures were per URL in `statuses`: `CRAWL_NOT_FOUND` (404) for a missing page, `CRAWL_NETWORK_ERROR` for an unresolvable host, `CRAWL_SSL_ERROR` for a TLS failure. Only the page that succeeded was billed: $0.001 |
| 04 A monitor | `webhook` is required: without it, `400 INVALID_REQUEST` (*Invalid input*); the URL must be public HTTPS. Created (201) with a `webhookSecret` in the response and `nextRunAt` null; a manual trigger produced a run that completed in 21.2 s with `output.content`, `grounding` and 2 `results`. The run carried no `costDollars`. Deleted afterwards |
| 05 Batch | `403 FEATURE_DISABLED`: *The batch endpoint is not enabled for your team*. Not run |

### Cost

The track used $0.031 by summed `costDollars`: 31 pages at $0.001. The monitor run reported no cost. Contents is the cheapest call Exa has: 100 pages with highlights is $0.10.

### Not covered

Crawling a whole site. Subpage options exist on Contents but are left until the single-page labs run.

</div>

<div class="lang" data-lang="ko" markdown="1">

## 한국어

<div class="warn" markdown="1">
**상태: 2026-12-14 실행.** 실습 01–04 를 실제 API 로 실행했고, Batch(실습 05)는 이 팀에 열려 있지 않았습니다. API 관련 사실은 2026-12-14 에 읽은 Exa 문서에서 왔습니다.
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

- **Search 와 같은 이유로 highlights 먼저.** [Langfuse 검색 벤치마크](https://clickhouse.litkhai.dev/articles/langfuse/langfuse-search-engine-bench/)에서 페이지 본문은 입력 토큰을 두 배로 늘렸지만 답은 나아지지 않았습니다. 실습 01 은 같은 URL 에서 세 가지 콘텐츠 종류를 재서 숫자와 함께 고르게 합니다.
- **본문 붙인 검색이냐, 검색 후 Contents 냐.** `/search` 는 결과 10개까지 본문을 이미 붙여 줍니다. 따로 `/contents` 를 부를 가치가 있는 것은 URL 이 다른 데서 올 때입니다. 가진 목록, 확인할 인용, 나중에 다시 읽을 페이지.
- **신선도는 시간으로 값을 치릅니다.** `maxAgeHours` 를 낮추면 Exa 는 캐시 대신 페이지를 실시간으로 가져옵니다. 실습 02 가 서울에서 그 차이를 잽니다.
- **웹훅은 받을 곳이 필요합니다.** Monitors 실습은 터널 뒤 로컬 엔드포인트나 이 저장소 프로젝트의 Vercel 함수로 이벤트를 받습니다. 실습을 쓸 때 정합니다.

### 실습

| 실습 | 다루는 것 | 출처 페이지 |
|---|---|---|
| 01 한 페이지의 세 가지 모습 | 쿼리 붙인 하이라이트, `maxCharacters` 본문, 요약: 크기와 비용 | [Contents API](https://exa.ai/docs/contents/quickstart.md) |
| 02 캐시냐 실시간이냐 | `maxAgeHours` 와 `statuses` 의 `source`, 각각의 지연 | [Contents reference](https://exa.ai/docs/reference/get-contents.md) |
| 03 URL 별 실패 | 정상·없음·차단 URL 을 섞어 `statuses` 읽기 | [Contents reference](https://exa.ai/docs/reference/get-contents.md) |
| 04 모니터 하나 | 만들기, 수동 실행, 새 결과 받기, 일시 정지, 삭제 | [Monitors API](https://exa.ai/docs/monitors/quickstart.md) |
| 05 Batch | 검색을 배치로 제출, 폴링, 순차 호출과 비교 | [Batch API](https://exa.ai/docs/batch/quickstart.md) |

### 결과

2026-12-14 서울에서 Starter 플랜으로 실행, Python 표준 라이브러리로 HTTPS 호출(SDK 미사용). 기록: [`contents/results/`](https://github.com/litkhai/notes-on-exa/tree/main/contents/results), 스크립트 [`contents/labs.py`](https://github.com/litkhai/notes-on-exa/tree/main/contents/labs.py).

<figure class="shot"><img src="{{ '/assets/shots/run-contents.png' | relative_url }}" alt="Contents 실습 실행 화면"><figcaption><code>results/ledger.csv</code> 에 기록된 이 트랙의 과금 호출을 <code>scripts/render-shots.py</code> 로 그린 것. 폴링 호출은 뺐습니다.</figcaption></figure>

| 실습 | 결과 |
|---|---|
| 01 한 페이지의 세 가지 보기 | 요청당 URL 3개, 매번 $0.003 으로 highlights, text, summary 모두 페이지당 $0.001 였습니다. 질의를 준 highlights: 253, 831, 6,411자(2.6초, 한 페이지는 실시간 크롤). 전체 text: 4,613, 66,972, 51,865자. `maxCharacters: 5000` 은 긴 두 페이지를 정확히 잘랐습니다. summary: 2.2초에 450–615자 |
| 02 캐시 대 실시간 | 기본값과 `maxAgeHours: 24`: 세 페이지 모두 `cached`, 약 200 ms. `maxAgeHours: 0`: 셋 중 둘이 `crawled`, 1,093 ms. 같은 요청을 바로 다시 보내니 190 ms 에 `cached` 로 왔습니다 |
| 03 URL 별 실패 | 요청 자체는 HTTP 200 이고, 실패는 `statuses` 에 URL 별로 왔습니다: 없는 페이지는 `CRAWL_NOT_FOUND`(404), 이름을 풀 수 없는 호스트는 `CRAWL_NETWORK_ERROR`, TLS 실패는 `CRAWL_SSL_ERROR`. 성공한 페이지만 과금됐습니다: $0.001 |
| 04 모니터 | `webhook` 은 필수입니다. 없으면 `400 INVALID_REQUEST`(*Invalid input*), URL 은 공개 HTTPS 여야 합니다. 생성(201) 응답에 `webhookSecret` 이 있었고 `nextRunAt` 은 null. 수동 실행은 21.2초에 끝났고 `output.content`, `grounding`, `results` 2건이 왔습니다. 실행에는 `costDollars` 가 없었습니다. 끝나고 삭제했습니다 |
| 05 Batch | `403 FEATURE_DISABLED`: *The batch endpoint is not enabled for your team*. 실행하지 못했습니다 |

### 비용

이 트랙은 `costDollars` 합계로 $0.031 을 썼습니다: 31페이지 × $0.001. 모니터 실행은 비용을 보고하지 않았습니다. Contents 는 Exa 에서 가장 싼 호출로, highlights 100페이지가 $0.10 입니다.

### 다루지 않는 것

사이트 전체 크롤링. Contents 에 서브페이지 옵션이 있지만 단일 페이지 실습을 돌린 다음으로 미룹니다.

</div>

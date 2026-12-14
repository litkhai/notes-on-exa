---
layout: default
title: Contents
permalink: /contents/
---

# Contents

<div class="lang" data-lang="en" markdown="1">

## English

<div class="warn" markdown="1">
**Status: planned, not run.** API facts are from the Exa docs, read 2026-12-14.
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

### Cost

Contents is the cheapest call Exa has: 100 pages with highlights is $0.10. A monitor triggered ten times is $0.02 plus any results above 10. The track is planned at under $1.

### Not covered

Crawling a whole site. Subpage options exist on Contents but are left until the single-page labs run.

</div>

<div class="lang" data-lang="ko" markdown="1">

## 한국어

<div class="warn" markdown="1">
**상태: 계획, 미실행.** API 관련 사실은 2026-12-14 에 읽은 Exa 문서에서 왔습니다.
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

### 비용

Contents 는 Exa 에서 가장 싼 호출입니다. 하이라이트 100페이지에 $0.10. 모니터를 열 번 실행하면 $0.02 에 10개를 넘는 결과 요금이 더해집니다. 트랙 전체를 $1 아래로 잡았습니다.

### 다루지 않는 것

사이트 전체 크롤링. Contents 에 서브페이지 옵션이 있지만 단일 페이지 실습을 돌린 다음으로 미룹니다.

</div>

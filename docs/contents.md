---
layout: default
title: Contents
permalink: /contents/
---

# Contents

<div class="lang" data-lang="en" markdown="1">

## English

<div class="warn" markdown="1">
**Status: run 2026-12-14 and 2026-12-15.** Labs 01–04 and 06 ran against the live API; Batch (lab 05) is not enabled for this team ([#8](https://github.com/litkhai/notes-on-exa/issues/8)). API facts are from the Exa docs, read 2026-12-14.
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

### Results

Run 2026-12-14 (lab 06 on 2026-12-15) from Seoul on the Starter plan, Python standard library over HTTPS (no SDK). Records: [`contents/results/`](https://github.com/litkhai/notes-on-exa/tree/main/contents/results), script [`contents/labs.py`](https://github.com/litkhai/notes-on-exa/tree/main/contents/labs.py).

<figure class="shot"><img src="{{ '/assets/shots/run-contents.png' | relative_url }}" alt="Terminal capture of the Contents lab runs"><figcaption>Billed calls of the track as recorded in <code>results/ledger.csv</code>, drawn by <code>scripts/render-shots.py</code>. Polling calls are left out.</figcaption></figure>

| Lab | What came back |
|---|---|
| 01 Three views of one page | Three URLs per request, $0.003 each time, so $0.001 per page for highlights, text or summary alike. Highlights with a query: 253, 831 and 6,411 characters (2.6 s, one page crawled live). Full text: 4,613, 66,972 and 51,865. `maxCharacters: 5000` capped the two long pages exactly. Summaries: 450–615 characters in 2.2 s |
| 02 Cached or live | Default and `maxAgeHours: 24`: all three pages `cached`, about 200 ms. `maxAgeHours: 0`: two of three `crawled`, 1,093 ms; the same request repeated at once came back `cached` in 190 ms |
| 03 Failure per URL | The request returned HTTP 200; failures were per URL in `statuses`: `CRAWL_NOT_FOUND` (404) for a missing page, `CRAWL_NETWORK_ERROR` for an unresolvable host, `CRAWL_SSL_ERROR` for a TLS failure. Only the page that succeeded was billed: $0.001 |
| 04 A monitor | `webhook` is required: without it, `400 INVALID_REQUEST` (*Invalid input*); the URL must be public HTTPS. Created (201) with a `webhookSecret` in the response and `nextRunAt` null; a manual trigger produced a run that completed in 21.2 s with `output.content`, `grounding` and 2 `results`. The run carried no `costDollars`. Deleted afterwards |
| 05 Batch | `403 FEATURE_DISABLED`: *The batch endpoint is not enabled for your team*. Not run |
| 06 Monitors end to end | Run 2026-12-15, following lab 04, which had nowhere to receive. Two monitors pointed at the receiver in [`websets/webhook-receiver/`](https://github.com/litkhai/notes-on-exa/tree/main/websets/webhook-receiver), deployed to a throwaway Vercel project with both one-time secrets: A, highlights and a `1h` interval; B, manual only, with an `outputSchema` (project, version, date). A ran twice by hand and B once. Each run completed in 27–38 s and Exa sent one `monitor.run.completed` per run, 3 in all, each verified with its own monitor's secret and answered 200 within a second of being sent. Monitors keep no delivery history, so the receiver logged each delivery and the lab read the Vercel log. A's second run returned 2 results and repeated none of the first run's 3 URLs, as the docs describe. A's `content` is a text summary with numbered citations; B's is an object matching the schema (ClickHouse stable releases with dates) with 15 `grounding` entries, one per field. Created on a `1h` interval, A had `nextRunAt` null when created and, after the manual runs, a time about an hour after creation. A read of a monitor never returns `webhookSecret`. Both monitors and the Vercel project were deleted before A's first scheduled run |

<figure class="shot"><img src="{{ '/assets/shots/detail-monitors.png' | relative_url }}" alt="Receiver log lines: a rejected curl probe and three verified monitor.run.completed deliveries; below, the three runs with result counts, grounding and no cost field"><figcaption>Contents 06: what the receiver logged, and the three runs read back. A2 repeated none of A1's URLs.</figcaption></figure>

<figure class="shot"><img src="{{ '/assets/shots/dashboard-monitors.png' | relative_url }}" alt="Exa dashboard Monitors playground: query box, daily schedule, structured outputs toggle, webhook URL field, templates list and generated Python code. Team, user and balance hidden"><figcaption>The dashboard's Monitors playground offers a temporary public webhook.site URL when the field is left blank. Team, user and balance hidden.</figcaption></figure>

### Cost

The track used $0.031 by summed `costDollars`: 31 pages at $0.001. Monitor runs report no cost, so the four (one in lab 04, three in lab 06) are not in that sum; at the list price of $2 per 1,000 requests they come to about $0.008 (unmeasured: the dashboard shows usage a few hours late and had not counted them when this page was written). Lab 06's Vercel function ran on the litkhai team's plan for about three minutes. Contents is the cheapest call Exa has: 100 pages with highlights is $0.10.

### Not covered

Crawling a whole site. Contents has subpage options; no lab covers them yet.

</div>

<div class="lang" data-lang="ko" markdown="1">

## 한국어

<div class="warn" markdown="1">
**상태: 2026-12-14, 2026-12-15 실행.** 실습 01–04 와 06 을 실제 API 로 실행했고, Batch(실습 05)는 이 팀에 열려 있지 않았습니다([#8](https://github.com/litkhai/notes-on-exa/issues/8)). API 관련 사실은 2026-12-14 에 읽은 Exa 문서에서 왔습니다.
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

### 결과

2026-12-14(실습 06 은 2026-12-15) 서울에서 Starter 플랜으로 실행, Python 표준 라이브러리로 HTTPS 호출(SDK 미사용). 기록: [`contents/results/`](https://github.com/litkhai/notes-on-exa/tree/main/contents/results), 스크립트 [`contents/labs.py`](https://github.com/litkhai/notes-on-exa/tree/main/contents/labs.py).

<figure class="shot"><img src="{{ '/assets/shots/run-contents.png' | relative_url }}" alt="Contents 실습 실행 화면"><figcaption><code>results/ledger.csv</code> 에 기록된 이 트랙의 과금 호출을 <code>scripts/render-shots.py</code> 로 그린 것. 폴링 호출은 뺐습니다.</figcaption></figure>

| 실습 | 결과 |
|---|---|
| 01 한 페이지의 세 가지 보기 | 요청당 URL 3개, 매번 $0.003 으로 highlights, text, summary 모두 페이지당 $0.001 였습니다. 질의를 준 highlights: 253, 831, 6,411자(2.6초, 한 페이지는 실시간 크롤). 전체 text: 4,613, 66,972, 51,865자. `maxCharacters: 5000` 은 긴 두 페이지를 정확히 잘랐습니다. summary: 2.2초에 450–615자 |
| 02 캐시 대 실시간 | 기본값과 `maxAgeHours: 24`: 세 페이지 모두 `cached`, 약 200 ms. `maxAgeHours: 0`: 셋 중 둘이 `crawled`, 1,093 ms. 같은 요청을 바로 다시 보내니 190 ms 에 `cached` 로 왔습니다 |
| 03 URL 별 실패 | 요청 자체는 HTTP 200 이고, 실패는 `statuses` 에 URL 별로 왔습니다: 없는 페이지는 `CRAWL_NOT_FOUND`(404), 이름을 풀 수 없는 호스트는 `CRAWL_NETWORK_ERROR`, TLS 실패는 `CRAWL_SSL_ERROR`. 성공한 페이지만 과금됐습니다: $0.001 |
| 04 모니터 | `webhook` 은 필수입니다. 없으면 `400 INVALID_REQUEST`(*Invalid input*), URL 은 공개 HTTPS 여야 합니다. 생성(201) 응답에 `webhookSecret` 이 있었고 `nextRunAt` 은 null. 수동 실행은 21.2초에 끝났고 `output.content`, `grounding`, `results` 2건이 왔습니다. 실행에는 `costDollars` 가 없었습니다. 끝나고 삭제했습니다 |
| 05 Batch | `403 FEATURE_DISABLED`: *The batch endpoint is not enabled for your team*. 실행하지 못했습니다 |
| 06 Monitors 끝까지 | 2026-12-15 실행. 받을 곳이 없던 실습 04 에 이어서. 모니터 둘을 [`websets/webhook-receiver/`](https://github.com/litkhai/notes-on-exa/tree/main/websets/webhook-receiver) 의 수신처로 보냈고, 수신처는 두 모니터의 일회용 secret 을 넣어 임시 Vercel 프로젝트에 배포했습니다. A 는 highlights 와 `1h` 주기, B 는 수동 전용에 `outputSchema`(프로젝트, 버전, 날짜). A 를 두 번, B 를 한 번 수동으로 돌렸습니다. 실행은 각각 27–38초에 끝났고 Exa 는 실행마다 `monitor.run.completed` 를 하나씩, 모두 3건 보냈으며, 각각 자기 모니터의 secret 으로 검증돼 보낸 지 1초 안에 200 을 받았습니다. Monitors 는 전달 기록을 남기지 않으므로 수신처가 전달마다 로그를 남기고 실습이 Vercel 로그를 읽었습니다. A 의 두 번째 실행은 결과 2건으로, 첫 실행의 URL 3개를 하나도 되풀이하지 않았습니다(문서 설명대로). A 의 `content` 는 번호 인용이 달린 텍스트 요약이고, B 의 `content` 는 스키마에 맞는 객체(날짜가 붙은 ClickHouse stable 릴리스)이며 `grounding` 은 필드마다 하나씩 15개였습니다. `1h` 주기로 만든 A 는 만들 때 `nextRunAt` 이 null 이었고, 수동 실행 뒤에는 생성 약 1시간 뒤 시각이 들어 있었습니다. 모니터를 다시 읽어도 `webhookSecret` 은 나오지 않습니다. 두 모니터와 Vercel 프로젝트는 A 의 첫 예약 실행 전에 지웠습니다 |

<figure class="shot"><img src="{{ '/assets/shots/detail-monitors.png' | relative_url }}" alt="수신처 로그: 거절된 curl 확인 요청 1건과 검증된 monitor.run.completed 전달 3건, 아래에 결과 수와 grounding, 비용 필드가 없는 실행 3건"><figcaption>Contents 06: 수신처가 남긴 로그와 다시 읽은 실행 3건. A2 는 A1 의 URL 을 하나도 되풀이하지 않았습니다.</figcaption></figure>

<figure class="shot"><img src="{{ '/assets/shots/dashboard-monitors.png' | relative_url }}" alt="Exa 대시보드 Monitors 플레이그라운드: 쿼리 입력, 매일 주기, 구조화 출력 토글, 웹훅 URL 칸, 템플릿 목록, 생성된 Python 코드. 팀, 사용자, 잔액은 가렸다"><figcaption>대시보드의 Monitors 플레이그라운드는 웹훅 칸을 비우면 임시 공개 webhook.site URL 을 쓰게 해 줍니다. 팀, 사용자, 잔액은 가렸습니다.</figcaption></figure>

### 비용

이 트랙은 `costDollars` 합계로 $0.031 을 썼습니다: 31페이지 × $0.001. 모니터 실행은 비용을 돌려주지 않으므로 4회(실습 04 에서 1회, 06 에서 3회)는 이 합계에 없습니다. 정가 1,000요청당 $2 로 계산하면 약 $0.008 입니다(측정 아님: 대시보드 사용량은 몇 시간 늦게 반영되며, 이 페이지를 쓸 때는 아직 집계되지 않았습니다). 실습 06 의 Vercel 함수는 litkhai 팀 플랜에서 약 3분 돌았습니다. Contents 는 Exa 에서 가장 싼 호출로, highlights 100페이지가 $0.10 입니다.

### 다루지 않는 것

사이트 전체 크롤링. Contents 에 서브페이지 옵션이 있지만 아직 다루는 실습이 없습니다.

</div>

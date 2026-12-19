---
layout: default
title: Websets
permalink: /websets/
---

# Websets

<div class="lang" data-lang="en" markdown="1">

## English

<div class="warn" markdown="1">
**Status: run 2026-12-14 to 18**

- 7 of 7 labs ran against the live API
- Lab 07's daily monitor ran three times (2026-12-16 to 18), then was deleted with its Webset
- Lab 06's signature receiver ran only for the run, then removed
- API facts from the Exa docs, read 2026-12-14
</div>

A Webset is a list of companies, people or other entities built from the web: a natural-language query, a target count, criteria every item must pass, and enrichment fields filled in for each accepted item. It runs asynchronously; results arrive through the API, webhooks or the dashboard ([Websets](https://exa.ai/docs/websets/quickstart.md)).

### Key concepts

| Part | Does |
|---|---|
| Search | Finds candidates for the query and checks each against the criteria; only matches become items |
| Criteria | Rules every item must satisfy |
| Enrichments | Data points per item — text, number, date, multiple choice |
| Imports | Your own records (CSV), to enrich, to search within, or to exclude from searches |
| Monitors | A `cron` schedule that searches for new items |
| Webhooks | Events delivered to your URL as items are added or enriched, signed |

- **`count` is a target.** Websets searches until it has that many items or runs out of candidates, so it can return fewer. Small websets finish in minutes.
- **Preview first.** `preview` returns how a query will be interpreted — the detected entity and the generated criteria — before anything is created ([Preview a webset](https://exa.ai/docs/websets/api/websets/preview-a-webset.md)).
- **Pricing.** $0.10 per Agent Compute Unit plus $5 per 1,000 searches ([Websets pricing](https://exa.ai/docs/websets/pricing.md)).

### Design notes

- **Websets or Agent.** Both build lists. Websets keeps a list as a standing object — items, enrichments, monitors, webhooks — that you return to; an Agent run returns one result. The docs point exhaustive lists to Agent Ultra. Lab 04 builds the same small list both ways.
- **Cost per item is not known in advance.** ACUs per item depend on how hard the criteria and enrichments are. Lab 02 builds 5 items with one enrichment and records the cost per item before anything larger runs.
- **Read the generated criteria.** The preview shows what Websets understood. A criterion that is looser than intended is the cheapest thing to fix, and the most expensive one to miss.
- **Verify webhook signatures.** Webhooks are signed, and reading a webhook back does not return its signing secret, so labs save it from the creation response; lab 06 keeps it in a mode-600 file outside the repository and deletes it with the webhook ([Verifying signatures](https://exa.ai/docs/websets/api/webhooks/verifying-signatures.md)).

### Labs

| Lab | Covers | Source page |
|---|---|---|
| 01 Preview | Query interpretation, detected entity, generated criteria; no Webset created | [Preview a webset](https://exa.ai/docs/websets/api/websets/preview-a-webset.md) |
| 02 A small Webset | `count: 5`, one criterion, one enrichment; time and cost per item | [Create a webset](https://exa.ai/docs/websets/api/websets/create-a-webset.md) |
| 03 Imports | A CSV of known URLs, enriched and used as an exclusion list | [How to use imports](https://exa.ai/docs/websets/imports-and-search.md) |
| 04 Websets against Agent | The same 5-item list from a Webset and from an Agent run | [Agent Ultra](https://exa.ai/docs/agent/agent-ultra.md) |
| 05 Webhooks | Creating a webhook and the events it records | [Create a webhook](https://exa.ai/docs/websets/api/webhooks/create-a-webhook.md) |
| 06 Webhook signatures | A receiver that checks `Exa-Signature`, deployed for the run | [Verifying signatures](https://exa.ai/docs/websets/api/webhooks/verifying-signatures.md) |
| 07 A monitor for three days | A two-item Webset with a daily monitor that searches for two more each run: what each run adds, whether it repeats items, what it costs | [Create a Websets monitor](https://exa.ai/docs/websets/api/monitors/create-a-monitor.md) |

### Results

Run 2026-12-14 (lab 06 on 2026-12-15, lab 07 from 2026-12-15 to 18) from Seoul on the Starter plan, Python standard library over HTTPS (no SDK). Websets is served from `https://api.exa.ai/websets` (the spec gives it its own server); `/v0/...` on the main host returns 404. Records: [`websets/results/`](https://github.com/litkhai/notes-on-exa/tree/main/websets/results), script [`websets/labs.py`](https://github.com/litkhai/notes-on-exa/tree/main/websets/labs.py).

<figure class="shot"><img src="{{ '/assets/shots/run-websets.png' | relative_url }}" alt="Terminal capture of the Websets lab runs"><figcaption>Billed calls of the track as recorded in <code>results/ledger.csv</code>, drawn by <code>scripts/render-shots.py</code>. Polling calls are left out.</figcaption></figure>

| Lab | What came back |
|---|---|
| 01 Preview | 6.2 s. Entity detected as `company`, two criteria generated (sells a web search API; marketed for AI agents or LLM apps), no enrichments suggested, no items. No cost field |
| 02 A small Webset | `count: 5`, one criterion, one text enrichment (headquarters city). Idle after 36 s: 49 candidates analysed, 5 found, every criterion `yes`, the enrichment filled for all 5. `costDollars` on the search: $0.0302 (agent compute $0.0152 + search $0.015). Deleted afterwards |
| 03 Imports | Five known vendors as a CSV: `POST /v0/imports` returned an `uploadUrl`; the CSV went up with a `PUT` (200) and the import was `completed` with 5 rows. A Webset made from the import with a headquarters enrichment took 374 s to go idle and filled all five. A search for 3 more companies with the import in `exclude` analysed 4 candidates and returned three not in the list (Octen, Ceramic.ai, Seltz) in 44 s, for $0.0675, all agent compute |
| 04 Websets against Agent | The same question as Agent lab 02. Agent named the well-known vendors (Exa, Tavily, You.com, Linkup, Ceramic.ai or Brave); the Webset returned Ceramic.ai, OrbitScraper, Linkup, Querit AI and Context.dev, with only Ceramic.ai and Linkup in common. $0.030 against $0.025 for the `low` Agent run. Both gave Linkup's headquarters as New York |
| 05 Webhooks | Created with a `secret` in the response; read back, the webhook has no `secret` field. Lab 03 run under it produced 88 delivery attempts across six event types, every one `404` from this static site, retried up to attempt 6. `GET /v0/events` listed the same events without a receiver. Deleted afterwards |
| 06 Webhook signatures | Run 2026-12-15. A webhook for four event types pointed at a Vercel function in [`websets/webhook-receiver/`](https://github.com/litkhai/notes-on-exa/tree/main/websets/webhook-receiver) that recomputes HMAC SHA256 over `t.` plus the raw body with the webhook's secret, as the docs describe, and answers with its verdict. Checked first with requests the lab signed itself: a correct signature got 200, a forged one 400, the right signature over a body one byte longer 400. Then a `count: 2` Webset: Exa made 5 deliveries in 54 s (`webset.created`, `webset.search.created`, `webset.item.created` ×2, `webset.idle`), each header carried one `v1`, every one verified and answered 200 on the first attempt; the attempts list stores the receiver's response body, so the verdicts were read back from Exa. Webset, webhook, secret file and the Vercel project were deleted afterwards (404 nine seconds later) |
| 07 A monitor for three days | **Run 2026-12-15 to 2026-12-18.** A Webset of `count: 2` for the lab 02 query and criterion (Ceramic.ai and Querit AI, 49 candidates analysed, $0.0367), then a monitor with `cadence: {cron: "0 0 * * *", timezone: Etc/UTC}` that appends a search for two more each run. The spec allows a schedule that fires at most once a day. Created 14:30 UTC; its `nextRunAt` was 2026-12-16 00:00 UTC, on the cron, unlike Contents lab 08's interval monitor. The three runs started 1 to 3½ minutes after midnight UTC (00:01:06, 00:03:22, 00:02:18) and completed in 32–36 s. Each added exactly two companies, none seen before: Keenable.ai and Mojeek; Parallel Web Systems and Tavily; You.com and Serpex. Eight items in all, every criterion `yes`. Each run's search analysed far more candidates than the first (398, 368, 304 against 49) and cost about twice as much: $0.0936, $0.0774, $0.0720, of which search was $0.06, $0.05, $0.045 and the rest agent compute. Monitor runs carry no cost field, so each run's search was read from the Webset and charged from its `costDollars`: $0.280 for the lab. Stopped by hand 2026-12-18 23:56 UTC, four minutes before a fourth run (the scheduled stop started at 01:30 UTC but halted before it ran): deleting the monitor returned 200, then deleting the Webset a second later returned 404, though it had been read a second before. Nine seconds later both returned 404, so the Webset appears to be deleted with its monitor; that was not tested on its own |

### In the dashboard

Screens of [dashboard.exa.ai](https://dashboard.exa.ai) taken 2026-12-15 on the account that ran the labs.

- **Create Webset** holds the same request as the API: entity type, number of results (default 10, up to 1,000), enrichments and exclusions. The list of past Websets is empty, because every lab deleted its Webset.
- **Events outlive the Webset.** *Websets Settings → Events* still lists lab 06's run — `webset.search.created` through `webset.deleted` — with each event's full JSON, including the title `notes-on-exa lab 06 webhook signatures`. *Webhooks* sits next to it.

<figure class="shot"><img src="{{ '/assets/shots/dashboard-websets.png' | relative_url }}" alt="Websets playground: Create Webset with query box, request panel with entity type, number of results default 10 max 1,000, enrichments and webset exclusions; example websets"><figcaption>Create Webset: the request as a form. Name, email, team ID, key and balance hidden.</figcaption></figure>

<figure class="shot"><img src="{{ '/assets/shots/dashboard-websets-events.png' | relative_url }}" alt="Websets Events page: event names and times from webset.search.created to webset.deleted on Dec 15, 2026, and the selected event's JSON with the title notes-on-exa lab 06 webhook signatures"><figcaption>Events for lab 06's Webset, kept after it was deleted.</figcaption></figure>

### Cost

The track used $0.405 by `costDollars`: $0.030 for lab 02 (about $0.006 per verified, enriched item), $0.068 for lab 03's excluding search, $0.028 for lab 06's two-item Webset and $0.280 for lab 07 ($0.037 for its first search, $0.243 for three monitor runs). Lab 06's Vercel function ran on the litkhai team's plan for about three minutes. Enriching the imported list reported no cost of its own. The dashboard counts Websets under Exa Agent.

### Not covered

The dashboard's CRM and email integrations. Websets monitors are in lab 07 (three runs); Contents lab 08 leaves a search monitor running for a week.

</div>

<div class="lang" data-lang="ko" markdown="1">

## 한국어

<div class="warn" markdown="1">
**상태: 2026-12-14 ~ 18 실행**

- 실습 7개를 모두 실제 API 로 실행
- 실습 07 의 일일 모니터는 세 번(2026-12-16 ~ 18) 돌고 Webset 과 함께 삭제
- 실습 06 의 서명 수신처는 실행 동안만 띄우고 삭제
- API 사실은 Exa 문서(2026-12-14 확인)에서
</div>

Webset 은 웹에서 만든 기업, 사람, 그 밖의 엔티티 목록입니다. 자연어 쿼리, 목표 개수, 모든 항목이 통과해야 하는 기준, 통과한 항목마다 채울 보강 필드로 이루어집니다. 비동기로 돌고, 결과는 API·웹훅·대시보드로 받습니다([Websets](https://exa.ai/docs/websets/quickstart.md)).

### 핵심 개념

| 구성 요소 | 하는 일 |
|---|---|
| Search | 쿼리에 맞는 후보를 찾고 각각을 기준과 대조해, 맞는 것만 항목이 된다 |
| Criteria | 모든 항목이 만족해야 하는 규칙 |
| Enrichments | 항목마다 채우는 데이터. 텍스트, 숫자, 날짜, 선택지 |
| Imports | 내 레코드(CSV). 보강하거나, 그 안에서 검색하거나, 검색에서 빼거나 |
| Monitors | 새 항목을 찾는 `cron` 일정 |
| Webhooks | 항목이 추가·보강될 때 내 URL 로 보내는 서명된 이벤트 |

- **`count` 는 목표입니다.** 그만큼 찾거나 후보가 바닥날 때까지 검색하므로 더 적게 나올 수 있습니다. 작은 Webset 은 몇 분이면 끝납니다.
- **먼저 미리 보기.** `preview` 는 아무것도 만들기 전에 쿼리를 어떻게 해석할지(감지한 엔티티, 생성한 기준)를 보여 줍니다([Preview a webset](https://exa.ai/docs/websets/api/websets/preview-a-webset.md)).
- **요금.** Agent Compute Unit 당 $0.10 에 1,000 검색당 $5 ([Websets pricing](https://exa.ai/docs/websets/pricing.md)).

### 설계 포인트

- **Websets 냐 Agent 냐.** 둘 다 목록을 만듭니다. Websets 는 목록을 항목·보강·모니터·웹훅을 가진 상시 객체로 남겨 두고 다시 돌아오게 하고, Agent run 은 결과 하나를 돌려줍니다. 문서는 빠짐없는 큰 목록을 Agent Ultra 로 안내합니다. 실습 04 는 같은 작은 목록을 두 방식으로 만듭니다.
- **항목당 비용은 미리 모릅니다.** 항목당 ACU 는 기준과 보강이 얼마나 어려운지에 달려 있습니다. 실습 02 가 보강 하나로 5개를 만들어 항목당 비용을 기록한 뒤에야 더 큰 것을 돌립니다.
- **생성된 기준을 읽기.** 미리 보기는 Websets 가 무엇을 이해했는지 보여 줍니다. 의도보다 느슨한 기준은 고치기 가장 싸고, 놓치면 가장 비쌉니다.
- **웹훅 서명 검증.** 웹훅은 서명되고, 웹훅을 다시 조회하면 서명 비밀값은 돌아오지 않습니다. 그래서 실습은 생성 응답에서 받아 둡니다. 실습 06 은 저장소 밖의 권한 600 파일에 두고 웹훅과 함께 지웁니다([Verifying signatures](https://exa.ai/docs/websets/api/webhooks/verifying-signatures.md)).

### 실습

| 실습 | 다루는 것 | 출처 페이지 |
|---|---|---|
| 01 미리 보기 | 쿼리 해석, 감지한 엔티티, 생성한 기준. Webset 은 만들지 않음 | [Preview a webset](https://exa.ai/docs/websets/api/websets/preview-a-webset.md) |
| 02 작은 Webset | `count: 5`, 기준 하나, 보강 하나. 항목당 시간과 비용 | [Create a webset](https://exa.ai/docs/websets/api/websets/create-a-webset.md) |
| 03 Imports | 알려진 URL CSV 를 보강하고 제외 목록으로 쓰기 | [How to use imports](https://exa.ai/docs/websets/imports-and-search.md) |
| 04 Websets 대 Agent | 같은 5개 목록을 Webset 과 Agent run 으로 | [Agent Ultra](https://exa.ai/docs/agent/agent-ultra.md) |
| 05 웹훅 | 웹훅 만들기와 기록되는 이벤트 | [Create a webhook](https://exa.ai/docs/websets/api/webhooks/create-a-webhook.md) |
| 06 웹훅 서명 | `Exa-Signature` 를 검사하는 수신처를 실행 동안만 배포 | [Verifying signatures](https://exa.ai/docs/websets/api/webhooks/verifying-signatures.md) |
| 07 사흘 도는 모니터 | 항목 2개짜리 Webset 에 실행마다 2개씩 더 찾는 일일 모니터: 실행마다 무엇이 더해지고, 항목이 반복되는지, 얼마인지 | [Create a Websets monitor](https://exa.ai/docs/websets/api/monitors/create-a-monitor.md) |

### 결과

2026-12-14(실습 06 은 2026-12-15, 실습 07 은 2026-12-15 ~ 18) 서울에서 Starter 플랜으로 실행, Python 표준 라이브러리로 HTTPS 호출(SDK 미사용). Websets 는 `https://api.exa.ai/websets` 에서 제공됩니다(스펙에 서버가 따로 적혀 있음). 기본 호스트의 `/v0/...` 는 404 를 돌려줍니다. 기록: [`websets/results/`](https://github.com/litkhai/notes-on-exa/tree/main/websets/results), 스크립트 [`websets/labs.py`](https://github.com/litkhai/notes-on-exa/tree/main/websets/labs.py).

<figure class="shot"><img src="{{ '/assets/shots/run-websets.png' | relative_url }}" alt="Websets 실습 실행 화면"><figcaption><code>results/ledger.csv</code> 에 기록된 이 트랙의 과금 호출을 <code>scripts/render-shots.py</code> 로 그린 것. 폴링 호출은 뺐습니다.</figcaption></figure>

| 실습 | 결과 |
|---|---|
| 01 미리보기 | 6.2초. 엔터티는 `company` 로 감지했고, 조건 두 개(웹 검색 API 를 판다, AI 에이전트나 LLM 앱용으로 내세운다)를 만들었으며, 제안한 보강 항목과 결과 항목은 없었습니다. 비용 필드 없음 |
| 02 작은 Webset | `count: 5`, 조건 1개, 텍스트 보강 1개(본사 도시). 36초 뒤 idle: 후보 49개를 분석해 5개를 찾았고, 조건은 모두 `yes`, 보강은 5개 모두 채워졌습니다. 검색의 `costDollars`: $0.0302(에이전트 연산 $0.0152 + 검색 $0.015). 끝나고 삭제했습니다 |
| 03 Imports | 알고 있는 업체 5곳을 CSV 로: `POST /v0/imports` 가 `uploadUrl` 을 돌려주고, CSV 를 `PUT`(200)으로 올리니 import 가 5행으로 `completed` 됐습니다. 이 import 로 만든 Webset 에 본사 도시 보강을 붙이니 idle 까지 374초가 걸렸고 다섯 곳 모두 채워졌습니다. import 를 `exclude` 에 넣고 3곳을 더 찾으니 후보 4개를 분석해 목록에 없는 세 곳(Octen, Ceramic.ai, Seltz)을 44초, $0.0675(전부 에이전트 연산)에 돌려줬습니다 |
| 04 Websets 대 Agent | Agent 실습 02 와 같은 질문. Agent 는 잘 알려진 업체(Exa, Tavily, You.com, Linkup, Ceramic.ai 또는 Brave)를, Webset 은 Ceramic.ai, OrbitScraper, Linkup, Querit AI, Context.dev 를 돌려줬고 겹친 것은 Ceramic.ai 와 Linkup 뿐이었습니다. 비용은 $0.030 대 `low` Agent 실행 $0.025. 둘 다 Linkup 본사를 New York 으로 답했습니다 |
| 05 웹훅 | 생성 응답에는 `secret` 이 있었고, 다시 읽으면 `secret` 필드가 없습니다. 이 웹훅을 건 채 실습 03 을 돌리니 이벤트 6종에 걸쳐 전달 시도 88건이 생겼고, 모두 정적 사이트의 `404` 였으며 6번째 시도까지 재시도했습니다. 수신처 없이도 `GET /v0/events` 로 같은 이벤트를 볼 수 있었습니다. 끝나고 삭제했습니다 |
| 06 웹훅 서명 | 2026-12-15 실행. 이벤트 4종을 받는 웹훅을 [`websets/webhook-receiver/`](https://github.com/litkhai/notes-on-exa/tree/main/websets/webhook-receiver) 의 Vercel 함수로 보냈습니다. 함수는 문서대로 `t.` 와 원본 본문을 웹훅 secret 으로 HMAC SHA256 해 다시 계산하고, 판정을 응답으로 돌려줍니다. 먼저 실습이 직접 서명한 요청으로 확인했습니다: 올바른 서명은 200, 위조 서명은 400, 올바른 서명에 본문만 1바이트 늘린 요청은 400. 이어서 `count: 2` Webset 을 돌리니 Exa 가 54초 동안 5건을 보냈고(`webset.created`, `webset.search.created`, `webset.item.created` ×2, `webset.idle`), 헤더마다 `v1` 이 하나씩 있었으며, 모두 검증을 통과해 첫 시도에 200 을 받았습니다. 전달 시도 목록에 수신처의 응답 본문이 저장되므로 판정을 Exa 에서 다시 읽었습니다. Webset, 웹훅, secret 파일, Vercel 프로젝트는 끝나고 지웠습니다(9초 뒤 404) |
| 07 사흘 도는 모니터 | **2026-12-15 ~ 2026-12-18 실행.** 실습 02 의 질의와 기준으로 `count: 2` Webset 을 만들고(Ceramic.ai, Querit AI, 후보 49개 분석, $0.0367), 실행마다 2개를 더 찾는 검색을 붙이는 모니터를 `cadence: {cron: "0 0 * * *", timezone: Etc/UTC}` 로 달았습니다. spec 은 하루 한 번까지만 도는 일정을 허용합니다. 14:30 UTC 에 만들었고 `nextRunAt` 은 2026-12-16 00:00 UTC 로 cron 그대로였습니다. Contents 실습 08 의 간격 모니터와 다릅니다. 세 번의 실행은 UTC 자정에서 1~3분 반 뒤(00:01:06, 00:03:22, 00:02:18)에 시작해 32~36초 만에 끝났습니다. 실행마다 이전에 없던 회사를 정확히 2개씩 더했습니다: Keenable.ai 와 Mojeek, Parallel Web Systems 와 Tavily, You.com 과 Serpex. 모두 8개, 기준은 모두 `yes`. 실행마다 검색은 첫 검색보다 훨씬 많은 후보를 분석했고(49개에 비해 398, 368, 304개) 비용은 약 두 배였습니다: $0.0936, $0.0774, $0.0720, 이 중 search 가 $0.06, $0.05, $0.045 이고 나머지는 agent compute. 모니터 실행에는 비용 필드가 없어서 실행마다 Webset 에 붙은 검색을 읽고 그 `costDollars` 로 장부에 올렸습니다: 실습 합계 $0.280. 2026-12-18 23:56 UTC, 네 번째 실행 4분 전에 손으로 정지했습니다(예약 정지는 01:30 UTC 에 시작했지만 실행 전에 멈췄습니다). 모니터 삭제는 200, 1초 뒤 Webset 삭제는 404 였습니다. 그 1초 전에는 Webset 이 읽혔습니다. 9초 뒤 둘 다 404 여서 Webset 은 모니터와 함께 지워지는 것으로 보이며, 따로 시험하지는 않았습니다 |

### 대시보드에서

실습을 실행한 계정으로 2026-12-15 에 찍은 [dashboard.exa.ai](https://dashboard.exa.ai) 화면입니다.

- **Create Webset** 은 API 와 같은 요청을 폼으로 받습니다. 엔티티 유형, 결과 수(기본 10, 최대 1,000), 보강, 제외 목록. 실습마다 Webset 을 지웠기 때문에 지난 Webset 목록은 비어 있습니다.
- **이벤트는 Webset 보다 오래 남습니다.** *Websets Settings → Events* 에 실습 06 의 실행이 `webset.search.created` 부터 `webset.deleted` 까지 남아 있고, 이벤트마다 전체 JSON 이 있으며 제목 `notes-on-exa lab 06 webhook signatures` 도 보입니다. 옆에 *Webhooks* 가 있습니다.

<figure class="shot"><img src="{{ '/assets/shots/dashboard-websets.png' | relative_url }}" alt="Websets 놀이터: 질의 입력창과 엔티티 유형, 결과 수(기본 10, 최대 1,000), 보강, 제외 목록이 있는 요청 패널, 예제 Webset"><figcaption>Create Webset: 폼으로 된 요청. 이름, 이메일, 팀 ID, 키, 잔액은 가렸습니다.</figcaption></figure>

<figure class="shot"><img src="{{ '/assets/shots/dashboard-websets-events.png' | relative_url }}" alt="Websets Events 페이지: 2026-12-15 의 webset.search.created 부터 webset.deleted 까지 이벤트 이름과 시각, 제목이 notes-on-exa lab 06 webhook signatures 인 선택한 이벤트의 JSON"><figcaption>삭제한 뒤에도 남아 있는 실습 06 Webset 의 이벤트.</figcaption></figure>

### 비용

이 트랙은 `costDollars` 기준 $0.405 를 썼습니다: 실습 02 가 $0.030(검증·보강된 항목 하나에 약 $0.006), 실습 03 의 제외 검색이 $0.068, 실습 06 의 2개짜리 Webset 이 $0.028, 실습 07 이 $0.280(첫 검색 $0.037, 모니터 실행 3회 $0.243). 실습 06 의 Vercel 함수는 litkhai 팀 플랜에서 약 3분 돌았습니다. 가져온 목록의 보강은 따로 비용을 보고하지 않았습니다. 대시보드는 Websets 를 Exa Agent 항목으로 집계합니다.

### 다루지 않는 것

대시보드의 CRM·이메일 연동. Websets 모니터는 실습 07(3회 실행)에서 다루고, Contents 실습 08 은 검색 모니터를 일주일 돌립니다.

</div>

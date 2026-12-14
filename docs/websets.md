---
layout: default
title: Websets
permalink: /websets/
---

# Websets

<div class="lang" data-lang="en" markdown="1">

## English

<div class="warn" markdown="1">
**Status: planned, not run.** API facts are from the Exa docs, read 2026-12-14.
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
- **Verify webhook signatures.** Webhooks are signed, and reading a webhook back does not return its signing secret, so labs save it from the creation response into `.env` next to the API key ([Verifying signatures](https://exa.ai/docs/websets/api/webhooks/verifying-signatures.md)).

### Labs

| Lab | Covers | Source page |
|---|---|---|
| 01 Preview | Query interpretation, detected entity, generated criteria; no Webset created | [Preview a webset](https://exa.ai/docs/websets/api/websets/preview-a-webset.md) |
| 02 A small Webset | `count: 5`, one criterion, one enrichment; time and cost per item | [Create a webset](https://exa.ai/docs/websets/api/websets/create-a-webset.md) |
| 03 Imports | A CSV of known URLs, enriched and used as an exclusion list | [How to use imports](https://exa.ai/docs/websets/imports-and-search.md) |
| 04 Websets against Agent | The same 5-item list from a Webset and from an Agent run | [Agent Ultra](https://exa.ai/docs/agent/agent-ultra.md) |
| 05 Webhooks | Receiving item events and verifying signatures | [Create a webhook](https://exa.ai/docs/websets/api/webhooks/create-a-webhook.md) |

### Cost

Unknown until lab 02 runs; the track is capped at $2 and stops if lab 02's cost per item says a larger list would not fit.

### Not covered

The dashboard's CRM and email integrations, and monitors running for days.

</div>

<div class="lang" data-lang="ko" markdown="1">

## 한국어

<div class="warn" markdown="1">
**상태: 계획, 미실행.** API 관련 사실은 2026-12-14 에 읽은 Exa 문서에서 왔습니다.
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
- **웹훅 서명 검증.** 웹훅은 서명되고, 웹훅을 다시 조회하면 서명 비밀값은 돌아오지 않습니다. 그래서 실습은 생성 응답에서 받아 API 키 옆 `.env` 에 둡니다([Verifying signatures](https://exa.ai/docs/websets/api/webhooks/verifying-signatures.md)).

### 실습

| 실습 | 다루는 것 | 출처 페이지 |
|---|---|---|
| 01 미리 보기 | 쿼리 해석, 감지한 엔티티, 생성한 기준. Webset 은 만들지 않음 | [Preview a webset](https://exa.ai/docs/websets/api/websets/preview-a-webset.md) |
| 02 작은 Webset | `count: 5`, 기준 하나, 보강 하나. 항목당 시간과 비용 | [Create a webset](https://exa.ai/docs/websets/api/websets/create-a-webset.md) |
| 03 Imports | 알려진 URL CSV 를 보강하고 제외 목록으로 쓰기 | [How to use imports](https://exa.ai/docs/websets/imports-and-search.md) |
| 04 Websets 대 Agent | 같은 5개 목록을 Webset 과 Agent run 으로 | [Agent Ultra](https://exa.ai/docs/agent/agent-ultra.md) |
| 05 웹훅 | 항목 이벤트 받기와 서명 검증 | [Create a webhook](https://exa.ai/docs/websets/api/webhooks/create-a-webhook.md) |

### 비용

실습 02 를 돌리기 전에는 모릅니다. 트랙 상한은 $2 이고, 실습 02 의 항목당 비용으로 보아 더 큰 목록이 들어가지 않으면 거기서 멈춥니다.

### 다루지 않는 것

대시보드의 CRM·이메일 연동, 며칠씩 도는 모니터.

</div>

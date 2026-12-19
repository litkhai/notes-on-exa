---
layout: default
title: Usage notes
permalink: /notes/
---

# Usage notes

<div class="lang" data-lang="en" markdown="1">

## English

<div class="note" markdown="1">
**Status: started 2026-12-19, updated with every run**

- What it was like to use Exa by hand, not only what it returned
- Each entry is dated and links to the page with the measurements
- [Findings]({{ '/findings/' | relative_url }}) lists where Exa differed from its docs; this page is the working side: what slowed us down, what helped, and the habits that came out of it
</div>

### What helped

- **`costDollars` on every response.** Every call's price is in the response, broken down by search and by content type. The ledger is built from it, and it is how every pricing claim on this site was checked. Two kinds of call return none: monitor runs and `/chat/completions`. For those, the price comes from the dashboard's request history.
- **The OpenAPI spec as an inventory.** `exa.ai/docs/exa-spec.json` lists 350 request options with defaults, limits and lifecycle tags (`legacy`, `beta`, `deprecated`, with a replacement). That made it possible to measure every option instead of the ones the guides mention.
- **`/search` error messages.** Most 400s name the field and the limit, for example "expected array to have <=10 items at additionalQueries". One wrong value costs nothing and says what is allowed.
- **Errors that point to the fix.** The 400 for `highlights.verbosity` names the beta header and links its docs. The 400 for an unknown `type` lists the accepted values.
- **The free credit resets.** $10 each month on the Starter plan covered six tracks and four option products, about $4.71 in all, so trying a value costs almost nothing.

### What got in the way

- **Silent acceptance.** On Search, Contents and Answer a misspelled field is ignored with HTTP 200 and no warning (Agent rejects it), and an out-of-range `maxAgeHours` is accepted and billed. A typo looks like an option with no effect.
- **Failures inside HTTP 200.** On `/contents`, a missing page, a malformed URL or an over-eager `excludeSections` fails only in `statuses`. Code that checks the status code alone sees success with fewer results.
- **`/contents` errors without limits.** Its 400s mostly say "Invalid input at urls" and leave out the limit, which `/search` would give.
- **Legacy names that still work.** `fast` and `instant` are accepted and billed, but they do not behave like the type the spec maps them to. You notice only by comparing results.
- **Plan walls.** Snapshot, `snapshotAsOf`, `crawledBeforeDate`, `compliance: hipaa` and `/batches` stop at 403 on the free plan, so their options are listed from the spec only.
- **Options with no visible effect.** `includeSections`, `excludeSections`, `excludeSourceDomain` and several deprecated options changed nothing measurable. Without a control run it is impossible to tell "no effect here" from "ignored".

### Habits that came out of it

- **Send the baseline twice before changing anything.** The company query on `/search` shared only 5 of 10 results with itself, so a difference smaller than that means nothing.
- **Change one option per call, and keep the inputs fixed.**
- **Check `statuses` and `costDollars` on every response, not only the HTTP code.**
- **Try the out-of-range value and an unknown field once.** The response shows whether the API checks.
- **Estimate first, post it on the issue, then run with a cap.** All four option products so far came in at or under their estimates.

### Log

| Date (UTC) | What | Notes |
|---|---|---|
| 2026-12-14 to 18 | The labs: Search, Contents, Agent, Websets, Integrations | 41 of 44 labs ran. Snapshot and Batch were blocked by the plan; one monitor is still running. The surprises are on [Findings]({{ '/findings/' | relative_url }}) |
| 2026-12-19 | Option inventory from the spec | 350 options in 14 endpoints, 39 of them deprecated, read from `exa-spec.json`. Its lifecycle tags gave the Status column for free |
| 2026-12-19 | [Search options]({{ '/options/search/' | relative_url }}), 193 calls, $1.342 | The first pass logged the 400s for `highlights.verbosity` as "beta, rejected". Reading the message showed it named the header; the rerun with it worked. `type: "bogus"` showed that the server knows twelve types |
| 2026-12-19 | [Contents options]({{ '/options/contents/' | relative_url }}), 67 calls, $0.160 | Three fixed pages made noise zero, so any size change was real. Section filters changed nothing, and a second run with `verbosity: full` confirmed it |
| 2026-12-19 | [Answer options]({{ '/options/answer/' | relative_url }}), 39 calls, $0.170 | `exa-research` had no published price, so it ran once first with a $0.05 stop. It cost $0.005, and all four `model` values cited the same 8 URLs at the same price and speed. `text: true` quietly added up to 439k characters of sources. Writing the page turned up two dead links from 2026-12-19's options pages; `check-docs.py` now checks site links |
| 2026-12-19 | [Agent options]({{ '/options/agent/' | relative_url }}), 15 runs, $0.757 | The first start failed before any call: `agent/labs.py` shadowed `options/labs.py` on the import path. `high` was the one large spend, approved on its own, and named four companies that no lower effort level named. Agent is the only product so far that rejects an unknown field; its errors also carry the bound. `budget.maxDurationSeconds` had to be tried at 60 and at 300 to learn both rules |

</div>

<div class="lang" data-lang="ko" markdown="1">

## 한국어

<div class="note" markdown="1">
**상태: 2026-12-19 시작, 실행할 때마다 갱신**

- Exa 를 직접 써 보며 겪은 것. 응답 내용만이 아니라 쓰는 과정
- 항목마다 날짜를 적고 실측이 있는 페이지로 연결합니다
- 문서와 다르게 동작한 것은 [Findings]({{ '/findings/' | relative_url }}) 에 있고, 이 페이지는 작업하는 쪽의 기록입니다: 무엇이 늦췄고 무엇이 도왔고, 그래서 생긴 습관
</div>

### 도움이 된 것

- **모든 응답의 `costDollars`.** 호출마다 가격이 검색과 본문 종류별로 나뉘어 응답에 들어 있습니다. 장부도 이것으로 만들었고, 이 사이트의 가격 주장은 모두 이것으로 확인했습니다. 비용을 돌려주지 않는 호출은 두 종류입니다: 모니터 실행과 `/chat/completions`. 이 둘은 대시보드 요청 기록에서 가격을 가져옵니다.
- **목록으로서의 OpenAPI spec.** `exa.ai/docs/exa-spec.json` 에 요청 옵션 350개가 기본값, 제약, 생애 주기 태그(`legacy`, `beta`, `deprecated`, 대체 옵션)와 함께 있습니다. 덕분에 가이드에 나오는 옵션만이 아니라 전부를 잴 수 있었습니다.
- **`/search` 의 오류 메시지.** 400 은 대부분 필드와 한도를 알려 줍니다. 예를 들어 "expected array to have <=10 items at additionalQueries". 잘못된 값을 한 번 보내 보면 돈도 안 들고 허용 범위를 알 수 있습니다.
- **고치는 법을 알려 주는 오류.** `highlights.verbosity` 의 400 은 beta 헤더 이름과 문서 링크를 줍니다. 모르는 `type` 의 400 은 허용 값을 나열합니다.
- **매달 다시 채워지는 무료 크레딧.** Starter 플랜의 월 $10 으로 여섯 트랙과 옵션 네 제품, 합계 약 $4.71 를 덮었습니다. 값 하나를 시험하는 데 드는 비용은 거의 없습니다.

### 걸림돌이었던 것

- **조용한 수용.** Search, Contents, Answer 에서 오타 난 필드는 HTTP 200 으로 경고 없이 무시되고(Agent 는 거절), 범위 밖의 `maxAgeHours` 는 받아들여져 과금됩니다. 오타가 효과 없는 옵션처럼 보입니다.
- **HTTP 200 안의 실패.** `/contents` 에서 없는 페이지, 잘못된 URL, 과한 `excludeSections` 는 `statuses` 에서만 실패합니다. 상태 코드만 보는 코드는 결과가 적은 성공으로 봅니다.
- **한도를 말하지 않는 `/contents` 오류.** 400 이 대부분 "Invalid input at urls" 뿐이고, `/search` 라면 알려 줄 한도가 빠져 있습니다.
- **아직 작동하는 레거시 이름.** `fast`, `instant` 는 받아들여지고 과금되지만, spec 이 대응시키는 타입처럼 동작하지 않습니다. 결과를 비교해야만 알 수 있습니다.
- **플랜의 벽.** Snapshot, `snapshotAsOf`, `crawledBeforeDate`, `compliance: hipaa`, `/batches` 는 무료 플랜에서 403 이라 옵션을 spec 으로만 적었습니다.
- **효과가 보이지 않는 옵션.** `includeSections`, `excludeSections`, `excludeSourceDomain` 과 여러 폐기 예정 옵션은 잴 수 있는 변화가 없었습니다. 대조 실행 없이는 "여기서는 효과 없음"과 "무시됨"을 구분할 수 없습니다.

### 그래서 생긴 습관

- **무엇이든 바꾸기 전에 기준 요청을 두 번 보내기.** `/search` 의 회사 질의는 자기 자신과 10개 중 5개만 겹쳤으므로, 그보다 작은 차이는 의미가 없습니다.
- **호출마다 옵션 하나만 바꾸고, 입력은 고정하기.**
- **HTTP 코드만이 아니라 모든 응답의 `statuses` 와 `costDollars` 를 확인하기.**
- **범위 밖 값과 모르는 필드를 한 번씩 보내 보기.** API 가 검사하는지 응답이 알려 줍니다.
- **먼저 견적을 내 이슈에 올리고, 상한을 두고 실행하기.** 지금까지 옵션 네 제품 모두 견적 안에 들어왔습니다.

### 기록

| 날짜(UTC) | 한 것 | 메모 |
|---|---|---|
| 2026-12-14 ~ 18 | 실습: Search, Contents, Agent, Websets, Integrations | 실습 44개 중 41개 실행. Snapshot, Batch 는 플랜에 막힘. 모니터 하나는 실행 중. 놀란 점은 [Findings]({{ '/findings/' | relative_url }}) 에 |
| 2026-12-19 | spec 으로 옵션 목록 작성 | 엔드포인트 14개, 옵션 350개, 그중 39개 폐기 예정. `exa-spec.json` 에서 읽음. 생애 주기 태그 덕분에 상태 열을 따로 조사할 필요가 없었음 |
| 2026-12-19 | [Search options]({{ '/options/search/' | relative_url }}), 193회, $1.342 | 첫 실행은 `highlights.verbosity` 의 400 을 "beta, 거절"로만 기록했습니다. 메시지를 읽어 보니 헤더 이름이 있었고, 헤더를 붙여 다시 돌리자 작동했습니다. `type: "bogus"` 로 서버가 타입 열두 가지를 안다는 것을 알았습니다 |
| 2026-12-19 | [Contents options]({{ '/options/contents/' | relative_url }}), 67회, $0.160 | 페이지 세 개를 고정하니 잡음이 0 이라 크기 변화는 모두 진짜였습니다. 섹션 필터는 아무것도 바꾸지 않았고, `verbosity: full` 로 다시 돌려 확인했습니다 |
| 2026-12-19 | [Answer options]({{ '/options/answer/' | relative_url }}), 39회, $0.170 | `exa-research` 는 가격이 공개되지 않아 $0.05 멈춤 조건을 두고 한 번 먼저 돌렸습니다. $0.005 였고, `model` 네 값 모두 같은 가격과 속도로 같은 URL 8개를 인용했습니다. `text: true` 는 출처 본문을 조용히 43만 9천 자까지 붙였습니다. 페이지를 쓰다가 같은 날 옵션 페이지의 죽은 링크 두 개를 찾았고, 이제 `check-docs.py` 가 사이트 링크도 검사합니다 |
| 2026-12-19 | [Agent options]({{ '/options/agent/' | relative_url }}), 15회, $0.757 | 첫 실행은 호출 전에 실패했습니다: import 경로에서 `agent/labs.py` 가 `options/labs.py` 를 가렸습니다. 큰 지출은 따로 승인받은 `high` 하나였고, 더 낮은 effort 에서는 나오지 않은 회사 넷을 꼽았습니다. 모르는 필드를 거절하는 제품은 지금까지 Agent 뿐이고, 오류에 한도도 함께 줍니다. `budget.maxDurationSeconds` 는 60 과 300 을 모두 보내 보고서야 두 규칙을 알았습니다 |

</div>

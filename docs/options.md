---
layout: default
title: Options
permalink: /options/
---

# Options

<div class="lang" data-lang="en" markdown="1">

## English

<div class="warn" markdown="1">
**Status: spec listed 2026-12-19; all six products measured the same day**

- Every request option of the Exa API, read from its OpenAPI spec
- Search measured: 193 calls, $1.342. Contents: 67 calls, $0.160. Answer: 39 calls, $0.170. Agent: 15 runs, $0.757. Websets: 160 calls, $0.890. Monitors: 17 runs, $0.112
- The costs below for the other products are estimates from the pricing page, not measurements
</div>

The track pages show what each product does, with a handful of runs each. These pages go one level down: every option a request can carry, and, once measured, what changing it does to results, latency and cost. Read a product's page before writing the request, the way you would read a library's reference.

### Products

<!-- options:begin summary en -->

| Product | Endpoints | Options | Deprecated | Measured | Issue |
|---|---|---|---|---|---|
| [Search]({{ '/options/search/' | relative_url }}) | 2 | 112 | 27 | 60 | [#30](https://github.com/litkhai/notes-on-exa/issues/30) |
| [Contents]({{ '/options/contents/' | relative_url }}) | 2 | 42 | 5 | 36 | [#31](https://github.com/litkhai/notes-on-exa/issues/31) |
| [Answer]({{ '/options/answer/' | relative_url }}) | 1 | 16 | 0 | 10 | [#32](https://github.com/litkhai/notes-on-exa/issues/32) |
| [Agent]({{ '/options/agent/' | relative_url }}) | 1 | 16 | 0 | 13 | [#33](https://github.com/litkhai/notes-on-exa/issues/33) |
| [Websets]({{ '/options/websets/' | relative_url }}) | 7 | 95 | 0 | 24 | [#34](https://github.com/litkhai/notes-on-exa/issues/34) |
| [Monitors]({{ '/options/monitors/' | relative_url }}) | 1 | 70 | 7 | 21 | [#35](https://github.com/litkhai/notes-on-exa/issues/35) |
| **Total** | **14** | **351** | **39** | **164** | |

<!-- options:end -->

Options are counted as paths: `contents.text.maxCharacters` is one option, `contents.text` another. A field that two variants share is listed once; Websets monitors are under Websets, `/findSimilar` under Search and `/batches` under Contents.

### Reading a page

| Column | Says |
|---|---|
| Option | The path in the request body. `[]` is an item of a list; `[type=url]` is the variant chosen by its `type` |
| Type | From the spec. *boolean or object* means either is accepted: `true`, or an object of settings |
| Default | The spec's default. A dash means the spec gives none, which is not the same as "off": what the server does then is measured |
| Limits | Allowed values, ranges, `required`, whether `null` is allowed, and the spec's own lifecycle: `beta`, `legacy`, `deprecated`, with the option it points to instead |
| Status | `spec` until measured, then a link to the result file |

### How an option is measured

1. **Fixed inputs.** The same three queries for every Search option (a news query, a technical one, a company one); the same URLs for Contents. One query cannot tell an option's effect from that query's quirks.
2. **Baseline noise first.** The unchanged request is sent twice. A change smaller than the difference between those two is written up as no difference.
3. **One change per call.** Recorded: result overlap and rank change against the baseline, content size, client latency, the server's own timing where it gives one, and `costDollars`.
4. **Limits.** The spec's minimum and maximum, one past each, and one invalid value: the status, the error, and whether the ledger shows a charge.
5. **Deprecated and legacy.** One call each, to see whether it is still accepted and what it maps to.
6. **SDK defaults.** Where exa-py, exa-js or the AI SDK send a value you did not set, the page says so; the [Integrations]({{ '/integrations/' | relative_url }}) page has the runs.

### Cost estimate

From the [pricing page](https://exa.ai/docs/admin/pricing.md), read 2026-12-19. Unmeasured: each product's issue gets its own estimate, approved before any call.

| Product | Priced at | Planned | Estimate |
|---|---|---|---|
| Search | $7 per 1k requests (`auto`, `fast`), $4 (`lite`, `instant`), $12–$15 (`deep` types); $1 per 1k pages per content type | 193 calls, run | **$1.342 measured** (estimated $1.40) |
| Contents | $1 per 1k pages, per content type | 67 calls, run | **$0.160 measured** (estimated $0.19–$0.30) |
| Answer | $5 per 1k requests | 39 calls, run | **$0.170 measured** (estimated $0.15–$0.17 plus `exa-research`) |
| Agent | per run by `effort`: $0.012 (`minimal`) to $0.50 (`high`); `xhigh` $1.00 | 15 runs, run | **$0.757 measured** (estimated $0.77 with `high`) |
| Websets | $0.10 per agent compute unit, $0.005 per search | 160 calls, 18 searches, run | **$0.890 measured** (estimated $0.60, cap $1.00) |
| Monitors | $2 per 1k requests | 17 runs, run | **$0.112 measured**, from the dashboard (estimated $0.13) |

All six products are measured, $3.431 in all. The ledger stands at $5.711, so $4.29 of this month's free credit is left; the free balance resets to $10 on the first of each month (pricing page, read 2026-12-19). The ledger also stops calls at `EXA_BUDGET`, $20 by default.

</div>

<div class="lang" data-lang="ko" markdown="1">

## 한국어

<div class="warn" markdown="1">
**상태: 2026-12-19 에 spec 정리, 같은 날 여섯 제품 모두 실측**

- Exa API 의 요청 옵션 전부, OpenAPI spec 기준
- Search 실측: 193회, $1.342. Contents: 67회, $0.160. Answer: 39회, $0.170. Agent: 15회, $0.757. Websets: 160회, $0.890. Monitors: 17회, $0.112
- 아래 나머지 제품 비용은 가격표로 낸 추정치이며 실측이 아닙니다
</div>

트랙 페이지는 제품이 하는 일을 실습 몇 개로 보여 줍니다. 이 페이지들은 한 단계 더 들어갑니다. 요청에 넣을 수 있는 옵션 전부를 적고, 실측하면 그 옵션을 바꿨을 때 결과, 지연 시간, 비용이 어떻게 달라지는지 적습니다. 요청을 쓰기 전에 라이브러리 레퍼런스처럼 읽는 용도입니다.

### 제품

<!-- options:begin summary ko -->

| 제품 | 엔드포인트 | 옵션 | 폐기 예정 | 실측 | 이슈 |
|---|---|---|---|---|---|
| [Search]({{ '/options/search/' | relative_url }}) | 2 | 112 | 27 | 60 | [#30](https://github.com/litkhai/notes-on-exa/issues/30) |
| [Contents]({{ '/options/contents/' | relative_url }}) | 2 | 42 | 5 | 36 | [#31](https://github.com/litkhai/notes-on-exa/issues/31) |
| [Answer]({{ '/options/answer/' | relative_url }}) | 1 | 16 | 0 | 10 | [#32](https://github.com/litkhai/notes-on-exa/issues/32) |
| [Agent]({{ '/options/agent/' | relative_url }}) | 1 | 16 | 0 | 13 | [#33](https://github.com/litkhai/notes-on-exa/issues/33) |
| [Websets]({{ '/options/websets/' | relative_url }}) | 7 | 95 | 0 | 24 | [#34](https://github.com/litkhai/notes-on-exa/issues/34) |
| [Monitors]({{ '/options/monitors/' | relative_url }}) | 1 | 70 | 7 | 21 | [#35](https://github.com/litkhai/notes-on-exa/issues/35) |
| **합계** | **14** | **351** | **39** | **164** | |

<!-- options:end -->

옵션은 경로 단위로 셉니다. `contents.text.maxCharacters` 가 하나, `contents.text` 가 또 하나입니다. 두 변형이 함께 쓰는 필드는 한 번만 적습니다. Websets 모니터는 Websets 에, `/findSimilar` 는 Search 에, `/batches` 는 Contents 에 넣었습니다.

### 페이지 읽는 법

| 열 | 뜻 |
|---|---|
| 옵션 | 요청 본문 안의 경로. `[]` 는 목록의 항목, `[type=url]` 은 `type` 으로 고르는 변형 |
| 타입 | spec 그대로. *boolean 또는 object* 는 둘 다 받는다는 뜻: `true` 또는 설정 객체 |
| 기본값 | spec 의 기본값. 대시는 spec 에 기본값이 없다는 뜻이고 "꺼짐"과 다릅니다. 그때 서버가 어떻게 하는지는 실측으로 확인합니다 |
| 제약 | 허용 값, 범위, `필수`, `null` 허용 여부, spec 이 붙인 단계(`beta`, `레거시`, `폐기 예정`)와 대신 쓰라는 옵션 |
| 상태 | 실측 전에는 `spec`, 실측하면 결과 파일 링크 |

### 옵션을 재는 방법

1. **입력 고정.** Search 옵션은 모두 같은 질의 세 개(뉴스, 기술, 회사)로, Contents 는 같은 URL 로 잽니다. 질의 하나로는 옵션의 효과와 그 질의의 특이함을 구분할 수 없습니다.
2. **기준값의 흔들림부터.** 바꾸지 않은 요청을 두 번 보냅니다. 그 두 번의 차이보다 작은 변화는 "차이 없음"으로 적습니다.
3. **호출마다 하나만 바꿉니다.** 기준 대비 결과 겹침과 순위 변화, 본문 크기, 클라이언트 지연 시간, 서버가 주는 시간이 있으면 그것, `costDollars` 를 기록합니다.
4. **경계.** spec 의 최소·최대값, 그 하나 바깥, 잘못된 값 하나. 상태 코드, 오류, 장부에 과금이 찍혔는지.
5. **폐기 예정과 레거시.** 하나씩 호출해 아직 받는지, 무엇으로 바뀌는지 봅니다.
6. **SDK 기본값.** exa-py, exa-js, AI SDK 가 설정하지 않은 값을 대신 보내면 페이지에 적습니다. 실행 기록은 [Integrations]({{ '/integrations/' | relative_url }}) 페이지에 있습니다.

### 비용 추정

[가격표](https://exa.ai/docs/admin/pricing.md) 기준, 2026-12-19 확인. 실측이 아닙니다. 제품마다 이슈에서 따로 견적을 내고 승인을 받은 뒤 호출합니다.

| 제품 | 가격 | 계획 | 추정 |
|---|---|---|---|
| Search | 요청 1천 건당 $7(`auto`, `fast`), $4(`lite`, `instant`), $12–$15(`deep` 계열). 본문 종류마다 1천 페이지당 $1 | 193회, 실행 | **실측 $1.342**(추정 $1.40) |
| Contents | 본문 종류마다 1천 페이지당 $1 | 67회, 실행 | **실측 $0.160**(추정 $0.19–$0.30) |
| Answer | 요청 1천 건당 $5 | 39회, 실행 | **실측 $0.170**(추정 $0.15–$0.17 + `exa-research`) |
| Agent | `effort` 별 1회: $0.012(`minimal`) ~ $0.50(`high`), `xhigh` $1.00 | 15회, 실행 | **실측 $0.757**(`high` 포함 추정 $0.77) |
| Websets | agent compute unit 당 $0.10, 검색 1회 $0.005 | 160회, 검색 18회, 실행 | **실측 $0.890**(추정 $0.60, 상한 $1.00) |
| Monitors | 요청 1천 건당 $2 | 17회, 실행 | **실측 $0.112**, 대시보드 기준(추정 $0.13) |

여섯 제품을 모두 실측했고 합계 $3.431 입니다. 장부가 $5.711 이므로 이번 달 무료 크레딧은 $4.29 남았고, 무료 잔액은 매월 1일 $10 로 다시 채워집니다(가격표, 2026-12-19 확인). 장부는 `EXA_BUDGET`(기본 $20)에 닿으면 호출을 멈춥니다.

</div>

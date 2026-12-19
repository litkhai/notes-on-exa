---
layout: default
title: Demos
permalink: /demos/
---

# Demos

<div class="lang" data-lang="en" markdown="1">

## English

<div class="note" markdown="1">
**Status: 6 of 6 run (2026-12-19)**

- Each demo is a real task from one industry, built with the Exa products that fit it, run end to end and costed
- Each is estimated on its own issue and runs inside an approved cap
</div>

The [Options]({{ '/options/' | relative_url }}) pages show what each setting does on its own. The demos put the products together on one job and ask the practical questions: which product fits, what it costs per task, and how far you can trust the output.

| Demo | Question | Products | Status |
|---|---|---|---|
| [Research agent]({{ '/demos/research-agent/' | relative_url }}) | Exa Agent, or your own Claude loop over Search and Contents, for a cited due-diligence brief? | Agent, Search, Contents | Run 2026-12-19 ([#43](https://github.com/litkhai/notes-on-exa/issues/43)) |
| [Deal sourcing]({{ '/demos/deal-sourcing/' | relative_url }}) (investment) | Can a Webset source a startup list with funding columns, and how many of its rounds does the news confirm? | Websets, Search, Answer, Agent with Exa Connect, Monitors | Run 2026-12-19 ([#45](https://github.com/litkhai/notes-on-exa/issues/45)) |
| [Advisory triage]({{ '/demos/advisory-triage/' | relative_url }}) (security) | Which recent advisories affect a lockfile's pins: Search with structured summaries, or Exa Agent, scored against GitHub's advisories? | Search, Agent, Monitors | Run 2026-12-19 ([#47](https://github.com/litkhai/notes-on-exa/issues/47)) |
| [Rule tracker]({{ '/demos/rule-tracker/' | relative_url }}) (regulatory) | Which final and proposed rules did four US financial regulators publish, and which comment periods are open: Search with structured summaries, or Exa Agent, scored against the Federal Register? | Search, Agent, Monitors | Run 2026-12-19 ([#51](https://github.com/litkhai/notes-on-exa/issues/51)) |
| [Exec-change leads]({{ '/demos/exec-change-leads/' | relative_url }}) (sales) | Which US-listed software companies changed an executive or board member in the last 30 days: a Webset, Search with structured summaries, or Exa Agent, scored against SEC EDGAR? | Websets, Search, Agent, Monitors | Run 2026-12-19 ([#53](https://github.com/litkhai/notes-on-exa/issues/53)) |
| [Account enrichment]({{ '/demos/account-enrichment/' | relative_url }}) (marketing, sales) | A given list of 20 accounts: what happened to each one's executives, and how much recall do you give up by putting 10 or 20 accounts in one Agent run? | Agent | Run 2026-12-19 ([#57](https://github.com/litkhai/notes-on-exa/issues/57)) |

### Watching a fixed account list: cost by design

A common job sits between the demos: you already have a list, say 2,000 target accounts, and you want recent public signals about each one's executives on a schedule. There are three ways to build it. The table works from list prices (pricing and billing docs, read 2026-12-19) and from the demos' measured per-call costs. Batching was measured on a list of 20 in [Account enrichment]({{ '/demos/account-enrichment/' | relative_url }}); recall for the event-first designs on a given list was not.

| Design | How it works | Per pass, 2,000 accounts | Weekly, a month | Grows with |
|---|---|---|---|---|
| **Account first** | One Exa Agent run per account at `low`, with a schema per row (signals with date and source, plus a `verdict`) | $50 ($0.025 × 2,000) | about $217 | Number of accounts |
| Account first, batched | 10 accounts per run in `input.data` | $5; on 20 accounts, 10 per run found 6 of 10 changes, the same as 1 per run ([Account enrichment]({{ '/demos/account-enrichment/' | relative_url }})) | about $22 | Accounts ÷ batch size |
| **Event first** | A few date-filtered news searches (or Monitors) per signal type, joined to the list on company name and domain | 5 queries a day: about $0.09 a day at the measured $0.017 a search with summaries | about $2.60 | Number of queries |
| **Tiered** | Account first for the top 200 accounts weekly, event first for all 2,000 | — | about $24 | Both |

What the demos measured, and what they didn't:

- **Account first finds more per question.** In [Exec-change leads]({{ '/demos/exec-change-leads/' | relative_url }}), Agent `low` found 17 of 69 companies with a filed change, at precision 0.74. Search with summaries found 12, at 0.38. That demo built a list; it did not watch a given one.
- **Event first is cheap, but it can't say "nothing happened".** It only sees what its queries surface, so an account with no hit gets no answer. Account first can return `none_found` with what it checked.
- **Each monitor run was billed $0.007**, as one `fast` search, not the $0.002 per request on the pricing page (see [Findings]({{ '/findings/' | relative_url }})).

Limits that shape a batch job (billing docs, read 2026-12-19):

- **Concurrency.** At most 50 Agent runs in progress at a time. Starting a 51st returns `429` with `CONCURRENCY_LIMIT_REACHED`.
- **Start rate.** Each `POST /agent/runs` counts as two requests against QPS. On Starter (10 QPS), that is 5 run starts a second.
- **Polling is free of QPS.** `GET` for status, events or run lists counts against neither QPS nor cost.
- **What 2,000 runs would take.** `low` runs took 13–17 s in the demos. With 50 at a time, 2,000 runs would take about 10 minutes. That is a projection; nothing this size has been run.
- **Spending caps.** A team-wide or per-key budget stops calls with `402`: `TEAM_BUDGET_EXCEEDED` or `API_KEY_BUDGET_EXCEEDED`. The Agent spec lists the per-key error, so a separate key with its own budget is one way to cap a batch.

Code lives in [`demos/`](https://github.com/litkhai/notes-on-exa/tree/main/demos), one folder per demo. Exa calls go to the ledger under track `demos`; Claude token costs are kept in each demo's results.

</div>

<div class="lang" data-lang="ko" markdown="1">

## 한국어

<div class="note" markdown="1">
**상태: 6개 모두 실행(2026-12-19)**

- 데모마다 한 산업의 실제 과제를, 맞는 Exa 제품으로 만들어 처음부터 끝까지 돌리고 비용을 계산합니다
- 데모마다 이슈에서 따로 견적을 내고, 승인된 상한 안에서 돌립니다
</div>

[Options]({{ '/options/' | relative_url }}) 페이지는 설정 하나하나가 무엇을 하는지 보여 줍니다. 데모는 제품들을 한 작업에 묶어 실무 질문을 던집니다. 어떤 제품이 맞는지, 과제당 얼마인지, 결과를 얼마나 믿을 수 있는지입니다.

| 데모 | 질문 | 제품 | 상태 |
|---|---|---|---|
| [Research agent]({{ '/demos/research-agent/' | relative_url }}) | 인용이 달린 실사 브리프를 Exa Agent 로 만들까, Search·Contents 위의 Claude 루프로 만들까? | Agent, Search, Contents | 2026-12-19 실행([#43](https://github.com/litkhai/notes-on-exa/issues/43)) |
| [Deal sourcing]({{ '/demos/deal-sourcing/' | relative_url }})(투자) | Webset 으로 투자 정보 열이 달린 스타트업 목록을 만들 수 있나, 그 라운드 중 몇 개를 뉴스가 확인하나? | Websets, Search, Answer, Exa Connect 를 붙인 Agent, Monitors | 2026-12-19 실행([#45](https://github.com/litkhai/notes-on-exa/issues/45)) |
| [Advisory triage]({{ '/demos/advisory-triage/' | relative_url }})(보안) | 최근 권고 중 잠금 파일의 고정 버전에 해당하는 것은? 구조화 요약을 붙인 Search 와 Exa Agent 를 GitHub 권고로 채점 | Search, Agent, Monitors | 2026-12-19 실행([#47](https://github.com/litkhai/notes-on-exa/issues/47)) |
| [Rule tracker]({{ '/demos/rule-tracker/' | relative_url }})(규제) | 미국 금융 규제기관 네 곳이 낸 최종 규칙과 규칙 제안은 무엇이고, 의견 기간이 열린 것은? 구조화 요약을 붙인 Search 와 Exa Agent 를 연방관보로 채점 | Search, Agent, Monitors | 2026-12-19 실행([#51](https://github.com/litkhai/notes-on-exa/issues/51)) |
| [Exec-change leads]({{ '/demos/exec-change-leads/' | relative_url }})(영업) | 최근 30일에 임원이나 이사를 바꾼 미국 상장 소프트웨어 기업은? Webset, 구조화 요약을 붙인 Search, Exa Agent 를 SEC EDGAR 로 채점 | Websets, Search, Agent, Monitors | 2026-12-19 실행([#53](https://github.com/litkhai/notes-on-exa/issues/53)) |
| [Account enrichment]({{ '/demos/account-enrichment/' | relative_url }})(마케팅, 영업) | 주어진 계정 20개: 각 계정 임원에게 무슨 일이 있었나, 그리고 Agent 실행 하나에 10개나 20개를 넣으면 재현율을 얼마나 잃나? | Agent | 2026-12-19 실행([#57](https://github.com/litkhai/notes-on-exa/issues/57)) |

### 정해진 계정 목록 감시: 설계별 비용

데모 사이에 있는 흔한 일입니다. 이미 목록이 있고(예: 대상 계정 2,000개), 각 계정 임원에 대한 최근 공개 신호를 주기적으로 받고 싶습니다. 만드는 방법은 셋입니다. 아래 표는 공시 가격(가격·청구 문서, 2026-12-19 확인)과 데모에서 잰 호출당 비용으로 계산했습니다. 묶음은 계정 20개 목록으로 [계정 보강]({{ '/demos/account-enrichment/' | relative_url }})에서 쟀습니다. 주어진 목록에 대한 이벤트 우선 설계의 재현율은 재지 않았습니다.

| 설계 | 방식 | 한 번, 계정 2,000개 | 매주, 한 달 | 무엇에 비례 |
|---|---|---|---|---|
| **계정 우선** | 계정마다 `low` Exa Agent 실행 하나, 행마다 스키마(날짜·출처가 붙은 신호와 `verdict`) | $50($0.025 × 2,000) | 약 $217 | 계정 수 |
| 계정 우선, 묶음 | `input.data` 로 실행 하나에 계정 10개 | $5. 계정 20개에서 실행당 10개가 변동 10개 중 6개를 찾아 1개씩과 같았음([계정 보강]({{ '/demos/account-enrichment/' | relative_url }})) | 약 $22 | 계정 수 ÷ 묶음 크기 |
| **이벤트 우선** | 신호 종류마다 날짜로 거른 뉴스 검색 몇 개(또는 Monitors)를 돌려 회사 이름과 도메인으로 목록에 맞춤 | 하루 5개 질의: 요약 포함 검색 실측 $0.017 로 하루 약 $0.09 | 약 $2.60 | 질의 수 |
| **계층** | 상위 200개는 매주 계정 우선, 2,000개 전체는 이벤트 우선 | — | 약 $24 | 둘 다 |

데모가 잰 것과 재지 않은 것:

- **계정 우선은 질문당 더 많이 찾습니다.** [임원 변동 리드]({{ '/demos/exec-change-leads/' | relative_url }})에서 Agent `low` 는 공시된 변동이 있는 69개 회사 중 17개를 정밀도 0.74 로 찾았습니다. 요약 포함 Search 는 12개, 0.38 이었습니다. 그 데모는 목록을 만든 것이고, 주어진 목록을 감시한 것은 아닙니다.
- **이벤트 우선은 싸지만 "아무 일도 없었다"고 말하지 못합니다.** 질의가 걸러 낸 것만 보므로 걸리지 않은 계정에는 답이 없습니다. 계정 우선은 무엇을 확인했는지와 함께 `none_found` 를 돌려줄 수 있습니다.
- **모니터 실행은 한 번에 $0.007** 이 `fast` 검색 하나로 청구됐습니다. 가격 페이지의 요청당 $0.002 가 아닙니다([Findings]({{ '/findings/' | relative_url }}) 참고).

배치 작업을 제약하는 한도(청구 문서, 2026-12-19 확인):

- **동시 실행.** 진행 중인 Agent 실행은 최대 50개입니다. 51번째를 시작하면 `429` 와 `CONCURRENCY_LIMIT_REACHED` 가 옵니다.
- **시작 속도.** `POST /agent/runs` 하나는 QPS 요청 두 개로 셉니다. Starter(10 QPS)에서는 초당 5개를 시작할 수 있습니다.
- **폴링은 QPS 를 쓰지 않습니다.** 상태, 이벤트, 실행 목록 `GET` 은 QPS 에도 비용에도 들어가지 않습니다.
- **2,000개 실행에 걸리는 시간.** 데모에서 `low` 실행은 13–17초 걸렸습니다. 50개씩 동시에 돌리면 2,000개에 약 10분입니다. 이는 추정이며, 이 규모로 돌려 본 적은 없습니다.
- **지출 상한.** 팀 예산이나 키별 예산을 넘으면 `402` 와 `TEAM_BUDGET_EXCEEDED` 또는 `API_KEY_BUDGET_EXCEEDED` 로 호출이 멈춥니다. Agent spec 에 키별 오류가 있으니, 예산을 따로 건 키를 쓰는 것도 배치 비용을 막는 방법입니다.

코드는 [`demos/`](https://github.com/litkhai/notes-on-exa/tree/main/demos) 에 데모마다 폴더 하나로 있습니다. Exa 호출은 장부의 `demos` 트랙에, Claude 토큰 비용은 각 데모의 결과에 남습니다.

</div>

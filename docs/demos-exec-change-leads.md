---
layout: default
title: Exec-change leads demo
permalink: /demos/exec-change-leads/
---

# Exec-change leads demo

<div class="lang" data-lang="en" markdown="1">

## English

<div class="warn" markdown="1">
**Status: run 2026-12-19**

- A sales lead list, built three ways and scored against an answer key from SEC EDGAR. No Claude tokens.
- $1.553 of Exa against an estimate of $0.73 ([#53](https://github.com/litkhai/notes-on-exa/issues/53)). The Webset alone cost $1.226 and passed the $1.10 cap. The other steps ran only after a second approval, under a raised cap of $1.60. The Webset and the monitor were deleted afterwards.
- Stored: company names, tickers, a canonical role (CEO, CFO, board …), dates, and only the domain of each source. News URLs often carry the executive's name in the slug, so they are not kept. No people's names, no page text.
- Code: [`demos/exec-change-leads/leads.py`](https://github.com/litkhai/notes-on-exa/blob/main/demos/exec-change-leads/leads.py)
</div>

### Scenario

A sales team sells to US-listed software companies. A new executive is a common buying trigger, so every week the team asks: **which US-listed software companies announced an executive or board change from 2026-11-19 to 2026-12-19?** For each account it wants the company, the ticker, the role that changed and the date.

### Answer key

Built free from SEC EDGAR before any Exa call. A US company must file an 8-K with **Item 5.02** within four business days of an officer or director change.

| | Count |
|---|---|
| 8-Ks mentioning "Item 5.02", all industries, in the window | 980 |
| Of those, Item 5.02 in the item list and SIC 7370–7374 (software and computer services) | **69 companies** (7372: 35, 7370: 11, 7374: 10, 7373: 8, 7371: 5) |

Every account Exa returned that is not in the key was then looked up in EDGAR (company search and the submissions API, both free) and put in one of these groups:

| Group | Meaning |
|---|---|
| Not software | Filed Item 5.02 in the window, but its SIC code is outside 7370–7374. The event is real; the industry filter rejects it |
| Outside the window | Its last Item 5.02 filing is older than 2026-11-19 |
| No Item 5.02 filing | Listed, but no Item 5.02 8-K in its recent filings |
| Not a listed company | Not found in EDGAR as a listed company: mostly private companies |
| Foreign issuer | Files 6-K, 20-F or 40-F, not 8-K. **The key cannot judge it** and it is left out of precision |

The last group is a hole in the key that scoring found: "US-listed" includes foreign private issuers such as Check Point and CyberArk, which report management changes on a 6-K.

### Three ways

| | A: Websets | B: Search with structured summaries | C: Exa Agent |
|---|---|---|---|
| Calls | One Webset, `count: 20`, entity `company`, two criteria (US-listed software company; announced an executive or board change in the window), three enrichments (ticker, role, date) | Five `/search` calls, `category: news`, `startPublishedDate` 2026-11-19, 10 results, `contents.summary.schema` (company, ticker, role, change, date). Phrasings: CEO, CFO, CTO or other officer, board, "8-K Item 5.02" | One `POST /agent/runs` with an `outputSchema` asking for up to 40 accounts, fixed effort |
| Runs | 1 | 2 | `low` twice, `medium` once |
| Cost and time | **$1.226** (search $0.955, agent compute $0.271), 126 s | $0.085 a run, 1.6–3.5 s a call | `low` $0.025, 13–17 s; `medium` $0.100, 123 s |

**Watch.** One search monitor for new executive-change news at software companies, triggered once by hand and deleted. Cost $0.007, read from the dashboard.

### What came back

Precision counts accounts in the key out of the accounts the key can judge (foreign issuers left out).

| Run | Accounts | In the key (of 69) | Not software | Outside window | No filing or not listed | Foreign issuer | Precision | Cost per account in the key |
|---|---|---|---|---|---|---|---|---|
| A Webset | 20 | 9 | 0 | 5 | 2 | 4 | 0.56 | $0.136 |
| B Search, run 1 | 33 | 12 | 7 | 1 | 12 | 1 | 0.38 | $0.007 |
| B Search, run 2 | 34 | 12 | 7 | 1 | 12 | 2 | 0.38 | $0.007 |
| C Agent `low`, run 1 | 19 | 12 | 5 | 0 | 0 | 2 | 0.71 | $0.002 |
| C Agent `low`, run 2 | 24 | **17** | 4 | 2 | 0 | 1 | **0.74** | **$0.0015** |
| C Agent `medium` | 17 | 10 | 4 | 1 | 0 | 2 | 0.67 | $0.010 |

Together the six runs found 22 of the 69. Forty-seven companies in the key were never found.

**The Webset was the most expensive by far.** To return 20 companies it analysed 2,426 candidates. The Deal sourcing Webset analysed 184 for 10 companies, at $0.30. Here the second criterion, a dated event in the last 30 days, has to be checked for nearly every software company. The script was set to cancel the Webset once its cost passed $0.60, but that never fired: the Webset was idle after 126 s, and $1.226 was the figure read once it had finished. Whether `costDollars` grows while a Webset runs was not recorded. Budget for a Webset before it starts; it cannot be stopped on cost once running.

**The Webset's misses were stale events.** Five of its 20 accounts (Oracle, Zscaler, PagerDuty, PubMatic, Guidewire) last filed Item 5.02 between May and September 2026. Every item still passed both criteria.

**Search found many changes at the wrong kind of company.** Twelve accounts a run were private companies, or listed companies with no recent Item 5.02 filing, picked up from news. Seven more had a real Item 5.02 filing in the window but a SIC code outside software (an IT distributor, a warehouse-automation company, a networking-equipment maker). The two runs returned the same 12 accounts in the key; 15 of a run's 50 results came from `sec.gov`.

**The cheap agent was best again.** `low` run 2 found 17 for $0.025, and none of its accounts was a private company or a company with no filing. Its "wrong" accounts are mostly real executive changes at companies whose SIC code is not software. Counting the event rather than the SIC, run 1 had 17 of its 17 judgeable accounts right. `medium` cost four times as much and found fewer.

**The monitor.** Its run returned 2 results (from `sec.gov` and a business-news site), published 2026-12-17 and 18; their titles named two companies in the key, Adobe and HubSpot. The dashboard counted 10 results for its search.

### What it shows

- **A Webset is the wrong tool for a recent event.** It is built to find entities that match criteria, then check each one. When one criterion is "did something in the last 30 days", most candidates fail it, and you pay for every check. A filing feed or a news search finds the event first and is cheaper per account by two orders of magnitude here.
- **Estimate a Webset by candidates, not by items.** The same kind of Webset analysed 184 candidates for 10 items in Deal sourcing and 2,426 for 20 here. Run a small `count` first and read `progress.analyzed` before a larger one.
- **The key decides what "right" means.** The SIC filter rejected real executive changes at companies a sales team would call software (a telehealth platform, a warehouse-automation company). A real lead list needs the team's own definition of the market, not a code list.
- **For listed US companies, EDGAR is free and complete.** Item 5.02 filings answer this exact question for $0. Exa adds what EDGAR does not have: private companies, foreign issuers, and the press release that comes before the filing.

### Cost at scale

Projected from this run; not measured at volume.

| Use | Per run | Per month (weekly) |
|---|---|---|
| A: a 20-item Webset | $1.226 | about $5.30 |
| B: five news searches | $0.085 | about $0.37 |
| C: Agent `low` | $0.025 | about $0.11 |
| Daily monitor | $0.007 | about $0.21 a month |

### Run it

```bash
python3 demos/exec-change-leads/leads.py key
```

```bash
python3 demos/exec-change-leads/leads.py webset
```

```bash
python3 demos/exec-change-leads/leads.py search run1
```

```bash
python3 demos/exec-change-leads/leads.py agent low medium
```

```bash
python3 demos/exec-change-leads/leads.py monitor
```

```bash
python3 demos/exec-change-leads/leads.py score
```

`key` and `score` call only SEC EDGAR and cost nothing. `cleanup` deletes a Webset or monitor that a failed step left behind. Results go to `demos/exec-change-leads/results/`, and Exa calls to the ledger under track `demos`.

</div>

<div class="lang" data-lang="ko" markdown="1">

## 한국어

<div class="warn" markdown="1">
**상태: 2026-12-19 실행**

- 영업 리드 목록을 세 가지 방법으로 만들고 SEC EDGAR 정답표로 채점했습니다. Claude 토큰은 쓰지 않았습니다.
- 견적 $0.73 에 대해 Exa $1.553 ([#53](https://github.com/litkhai/notes-on-exa/issues/53)). Webset 하나가 $1.226 로 상한 $1.10 을 넘었습니다. 나머지 단계는 다시 승인을 받은 뒤 $1.60 으로 올린 상한 안에서 돌렸습니다. Webset 과 모니터는 끝나고 지웠습니다.
- 저장한 것: 회사명, 티커, 표준화한 직책(CEO, CFO, 이사회 …), 날짜, 출처의 도메인. 뉴스 URL 은 슬러그에 임원 이름이 들어가는 경우가 많아 남기지 않았습니다. 사람 이름과 페이지 본문은 저장하지 않습니다.
- 코드: [`demos/exec-change-leads/leads.py`](https://github.com/litkhai/notes-on-exa/blob/main/demos/exec-change-leads/leads.py)
</div>

### 시나리오

미국 상장 소프트웨어 기업에 파는 영업팀이 있습니다. 새 임원은 흔한 구매 신호라서 팀은 매주 묻습니다: **2026-11-19 ~ 2026-12-19 에 임원이나 이사회 교체를 발표한 미국 상장 소프트웨어 기업은?** 계정마다 회사, 티커, 바뀐 직책, 날짜가 필요합니다.

### 정답표

Exa 를 부르기 전에 SEC EDGAR 로 무료로 만들었습니다. 미국 기업은 임원이나 이사가 바뀌면 영업일 4일 안에 **Item 5.02** 가 든 8-K 를 내야 합니다.

| | 수 |
|---|---|
| 기간 안에 "Item 5.02" 가 들어간 8-K, 전 산업 | 980 |
| 그중 항목 목록에 Item 5.02 가 있고 SIC 7370–7374(소프트웨어, 컴퓨터 서비스) | **69개 회사**(7372: 35, 7370: 11, 7374: 10, 7373: 8, 7371: 5) |

Exa 가 돌려준 계정 중 정답표에 없는 것은 EDGAR(회사 검색과 submissions API, 둘 다 무료)에서 다시 찾아 다음 중 하나로 나눴습니다.

| 분류 | 뜻 |
|---|---|
| 소프트웨어 아님 | 기간 안에 Item 5.02 를 냈지만 SIC 코드가 7370–7374 밖. 사건은 사실이고, 산업 필터가 걸러 냄 |
| 기간 밖 | 마지막 Item 5.02 가 2026-11-19 보다 이전 |
| Item 5.02 없음 | 상장사지만 최근 공시에 Item 5.02 8-K 가 없음 |
| 상장사 아님 | EDGAR 에서 상장사로 찾지 못함. 대부분 비상장사 |
| 외국 발행사 | 8-K 가 아니라 6-K, 20-F, 40-F 를 냄. **정답표로 판정할 수 없어** 정밀도에서 뺌 |

마지막 분류는 채점하다 드러난 정답표의 구멍입니다. "미국 상장" 에는 Check Point, CyberArk 같은 외국 발행사도 들어가는데, 이들은 경영진 교체를 6-K 로 알립니다.

### 세 가지 방법

| | A: Websets | B: 구조화 요약을 붙인 Search | C: Exa Agent |
|---|---|---|---|
| 호출 | Webset 하나, `count: 20`, 엔티티 `company`, 기준 2개(미국 상장 소프트웨어 기업, 기간 안에 임원·이사회 교체 발표), 보강 3개(티커, 직책, 날짜) | `/search` 5회, `category: news`, `startPublishedDate` 2026-11-19, 결과 10개, `contents.summary.schema`(회사, 티커, 직책, 변화, 날짜). 표현: CEO, CFO, CTO 등 임원, 이사회, "8-K Item 5.02" | 계정 40개까지 요청하는 `outputSchema` 를 붙인 `POST /agent/runs` 1회, effort 고정 |
| 실행 | 1 | 2 | `low` 두 번, `medium` 한 번 |
| 비용과 시간 | **$1.226**(search $0.955, agent compute $0.271), 126초 | 실행마다 $0.085, 호출당 1.6~3.5초 | `low` $0.025, 13~17초. `medium` $0.100, 123초 |

**감시.** 소프트웨어 기업의 임원 교체 뉴스를 찾는 검색 모니터 하나를 손으로 한 번 돌리고 지웠습니다. 비용 $0.007, 대시보드에서 읽었습니다.

### 결과

정밀도는 정답표가 판정할 수 있는 계정(외국 발행사 제외) 중 정답표에 있는 비율입니다.

| 실행 | 계정 | 정답표에 있음(69개 중) | 소프트웨어 아님 | 기간 밖 | 공시 없음·상장사 아님 | 외국 발행사 | 정밀도 | 정답표 계정당 비용 |
|---|---|---|---|---|---|---|---|---|
| A Webset | 20 | 9 | 0 | 5 | 2 | 4 | 0.56 | $0.136 |
| B Search, 1회 | 33 | 12 | 7 | 1 | 12 | 1 | 0.38 | $0.007 |
| B Search, 2회 | 34 | 12 | 7 | 1 | 12 | 2 | 0.38 | $0.007 |
| C Agent `low`, 1회 | 19 | 12 | 5 | 0 | 0 | 2 | 0.71 | $0.002 |
| C Agent `low`, 2회 | 24 | **17** | 4 | 2 | 0 | 1 | **0.74** | **$0.0015** |
| C Agent `medium` | 17 | 10 | 4 | 1 | 0 | 2 | 0.67 | $0.010 |

여섯 실행을 합쳐 69개 중 22개를 찾았습니다. 정답표의 47개는 한 번도 나오지 않았습니다.

**Webset 이 압도적으로 비쌌습니다.** 20개를 돌려주려고 후보 2,426개를 분석했습니다. Deal sourcing 의 Webset 은 10개를 찾으며 후보 184개를 분석했고 $0.30 이었습니다. 여기서는 두 번째 기준, 즉 최근 30일 안의 사건을 거의 모든 소프트웨어 기업마다 확인해야 합니다. 비용이 $0.60 을 넘으면 Webset 을 취소하도록 해 뒀지만 작동하지 않았습니다. Webset 은 126초 만에 idle 이 됐고, $1.226 은 끝난 뒤에 읽은 값입니다. 실행 중에 `costDollars` 가 늘어나는지는 기록하지 않았습니다. Webset 예산은 시작 전에 정해야 하고, 돌기 시작하면 비용으로 멈출 수 없습니다.

**Webset 의 빗나감은 지난 사건이었습니다.** 20개 중 5개(Oracle, Zscaler, PagerDuty, PubMatic, Guidewire)는 마지막 Item 5.02 가 2026년 5~9월이었습니다. 그래도 모든 항목이 두 기준을 통과했습니다.

**Search 는 엉뚱한 종류의 회사에서 일어난 교체를 많이 찾았습니다.** 실행마다 12개는 뉴스에서 건진 비상장사이거나 최근 Item 5.02 가 없는 상장사였습니다. 7개는 기간 안에 실제 Item 5.02 를 냈지만 SIC 가 소프트웨어가 아니었습니다(IT 유통사, 창고 자동화 기업, 네트워크 장비사). 두 실행은 정답표 계정 12개가 같았고, 실행당 결과 50개 중 15개가 `sec.gov` 에서 왔습니다.

**이번에도 싼 에이전트가 가장 좋았습니다.** `low` 2회는 $0.025 에 17개를 찾았고, 비상장사나 공시 없는 회사는 하나도 없었습니다. "틀린" 계정은 대부분 SIC 가 소프트웨어가 아닌 회사의 실제 임원 교체입니다. SIC 대신 사건을 기준으로 세면 1회는 판정 가능한 17개가 모두 맞았습니다. `medium` 은 네 배 비쌌고 더 적게 찾았습니다.

**모니터.** 실행은 결과 2개(`sec.gov` 와 경제 뉴스 사이트)를 돌려줬고, 게재일은 2026-12-17, 18 이었습니다. 제목에는 정답표의 두 회사, Adobe 와 HubSpot 이 있었습니다. 대시보드는 그 검색의 결과를 10개로 셌습니다.

### 보여 주는 것

- **최근 사건에는 Webset 이 맞지 않습니다.** Webset 은 기준에 맞는 엔티티를 찾고 하나씩 확인하도록 만들어졌습니다. 기준 하나가 "최근 30일 안에 무엇을 했나" 이면 후보 대부분이 떨어지고, 확인마다 돈이 듭니다. 공시 피드나 뉴스 검색은 사건을 먼저 찾으므로, 여기서는 계정당 비용이 두 자릿수 배 쌌습니다.
- **Webset 견적은 항목 수가 아니라 후보 수로 내세요.** Deal sourcing 에서는 10개에 후보 184개, 여기서는 20개에 2,426개를 분석했습니다. 작은 `count` 로 먼저 돌려 `progress.analyzed` 를 읽고 키우세요.
- **무엇이 "맞음" 인지는 정답표가 정합니다.** SIC 필터는 영업팀이라면 소프트웨어라고 부를 회사(원격 진료 플랫폼, 창고 자동화 기업)의 실제 임원 교체를 걸러 냈습니다. 실제 리드 목록에는 코드 목록이 아니라 팀이 정한 시장 정의가 필요합니다.
- **미국 상장사라면 EDGAR 가 무료이고 빠짐없습니다.** Item 5.02 공시가 바로 이 질문에 $0 로 답합니다. Exa 는 EDGAR 에 없는 것을 더합니다: 비상장사, 외국 발행사, 그리고 공시보다 먼저 나오는 보도자료입니다.

### 규모에 따른 비용

이번 실행으로 추정했고, 규모를 키워 재지는 않았습니다.

| 용도 | 실행당 | 월(주 1회) |
|---|---|---|
| A: 20개 Webset | $1.226 | 약 $5.30 |
| B: 뉴스 검색 5회 | $0.085 | 약 $0.37 |
| C: Agent `low` | $0.025 | 약 $0.11 |
| 매일 도는 모니터 | $0.007 | 월 약 $0.21 |

### 실행

```bash
python3 demos/exec-change-leads/leads.py key
```

```bash
python3 demos/exec-change-leads/leads.py webset
```

```bash
python3 demos/exec-change-leads/leads.py search run1
```

```bash
python3 demos/exec-change-leads/leads.py agent low medium
```

```bash
python3 demos/exec-change-leads/leads.py monitor
```

```bash
python3 demos/exec-change-leads/leads.py score
```

`key` 와 `score` 는 SEC EDGAR 만 부르고 비용이 없습니다. `cleanup` 은 실패한 단계가 남긴 Webset 이나 모니터를 지웁니다. 결과는 `demos/exec-change-leads/results/` 에, Exa 호출은 장부의 `demos` 트랙에 남습니다.

</div>

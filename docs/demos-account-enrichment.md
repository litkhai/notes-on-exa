---
layout: default
title: Account enrichment demo
permalink: /demos/account-enrichment/
---

# Account enrichment demo

<div class="lang" data-lang="en" markdown="1">

## English

<div class="warn" markdown="1">
**Status: run 2026-12-19**

- A given list of 20 accounts, enriched with executive-change signals by Exa Agent at `low`. The same 20 accounts went in 20, 10, 5 and 1 to a run. Scored against SEC EDGAR. No Claude tokens.
- $0.675 of Exa against an estimate of about $0.68 and a cap of $0.85 ([#57](https://github.com/litkhai/notes-on-exa/issues/57)). This took the month's ledger past the free $10, which the user approved for this demo.
- One run per batch size. Differences of one or two accounts are within what a second run could change.
- Stored: company names, tickers, a canonical role, dates, and only the domain of each source. No people's names, no page text.
- Code: [`demos/account-enrichment/enrich.py`](https://github.com/litkhai/notes-on-exa/blob/main/demos/account-enrichment/enrich.py)
</div>

### Scenario

[Exec-change leads]({{ '/demos/exec-change-leads/' | relative_url }}) *built* a list: which companies changed an executive? Marketing and sales teams more often already hold the list, a set of target accounts, and want to know what happened at each one. Exa Agent takes such a list as `input.data`. A fixed effort is a flat price per run, so ten accounts in one run cost a tenth as much per account as one account per run. The question is what that costs in recall.

### Answer key

Built free from SEC EDGAR for the window 2026-11-19 to 2026-12-19, the same window as Demo 5 (`enrich.py accounts`):

- **10 accounts with a change.** Taken from Demo 5's key: software companies (SIC 7370–7374) that filed an 8-K with Item 5.02, rechecked against each company's own filing list.
- **10 accounts without one.** Software companies that filed an earnings 8-K (Item 2.02) in the window but no Item 5.02.
- **Order.** The 20 are sorted by name, so every batch mixes both kinds.

A company can announce a change without an Item 5.02 filing, for example a role below executive officer. A "found" on an account without a filing is therefore counted as a false alarm against the key, not proven wrong.

### The run

Each run got the task, the accounts as `input.data` (company and ticker), and a schema asking for one row per account:

- a `verdict`: `found`, `none_found` or `cannot_verify`
- `signals[]`, each with a role title (never a name), `appointed` or `departed`, a date and a source URL

An account counts as found when its verdict is `found` and at least one signal is dated inside the window.

### What came back

| Accounts per run | Runs | Cost | Per account | Searches per account | Found (of 10 with a change) | False alarms (of 10 without) | `cannot_verify` |
|---|---|---|---|---|---|---|---|
| 20 | 1 | $0.025 | $0.00125 | 0.15 | 4 | 0 | 4 |
| 10 | 2 | $0.05 | $0.0025 | 0.3 | 6 | 2 | 0 |
| 5 | 4 | $0.10 | $0.005 | 0.6 | 5 | 1 | 0 |
| 1 | 20 | $0.50 | $0.025 | 3 | 6 | 3 | 0 |

- **A `low` run is a fixed amount of work.** All 27 runs used exactly 3 searches and 0.1 ACU, whatever the number of rows. With 20 accounts that is 0.15 searches each.
- **The batch of 20 gave up on its tail.** Rows 17–20 came back `cannot_verify`, one of them an account with a filed change. The run still ended `schema_satisfied`, with 7 citations in all. Every row came back in every run; none was dropped.
- **Ten per run matched one per run here.** Both found 6 of 10, and ten per run cost a tenth as much per account. Five per run found 5.
- **Some accounts were missed at every size.** Three accounts were never found. A fourth was reported only by the batch of 20, with a date one day before the window, so it did not count.
- **False alarms came from changes outside Item 5.02 filings.** Three accounts without a filing were reported:
  - a board appointment, sourced from the company's investor-relations site
  - an officer appointment, sourced from a professional-networking site
  - a technology-executive departure, sourced from a news site
  None has an Item 5.02 8-K in the window. Whether each happened was not checked, because checking would mean reading pages that name the people.
- **Sources.** Most signals cite sec.gov or the company's own site.
- **Grounding.** Per field in every batched run, per field or per row in single-account runs.

### What it shows

- **Batching is the main cost lever for list enrichment at a fixed effort.** On this list, 10 accounts per run kept the recall of one per run at a tenth of the price, about $0.0025 an account. A full pass over 2,000 accounts would be about $5 instead of $50.
- **Batch size has a ceiling, and it shows as `cannot_verify`, not as an error.** At 20 accounts per run the last rows were left unchecked. Count the `cannot_verify` verdicts, and re-run those rows in a smaller batch.
- **Put "not found" in the schema.** `none_found` and `cannot_verify` separate "checked, nothing" from "not checked". Without the enum, both would look like an empty list.
- **Small samples.** This is 20 accounts and one run per size. Before choosing a batch size for production, run each size at least twice on a few hundred accounts with a key.

### Run it

```bash
python3 demos/account-enrichment/enrich.py accounts
```

```bash
python3 demos/account-enrichment/enrich.py run 10
```

```bash
python3 demos/account-enrichment/enrich.py score
```

`accounts` and `score` call only SEC EDGAR and cost nothing. `run N` takes 20, 10, 5 or 1 and checks the ledger against the cap before every run.

On 2026-12-19 a status `GET` timed out during the first batch-of-10 run, after that run had been created and billed. The script now records each run id before polling, retries a failed `GET`, and on a re-run resumes the recorded run instead of paying again. The re-run of batch 10 resumed that run.

</div>

<div class="lang" data-lang="ko" markdown="1">

## 한국어

<div class="warn" markdown="1">
**상태: 2026-12-19 실행**

- 주어진 계정 20개에 `low` Exa Agent 로 임원 변동 신호를 붙였습니다. 같은 20개를 실행 하나에 20, 10, 5, 1개씩 넣었고, SEC EDGAR 로 채점했습니다. Claude 토큰은 쓰지 않았습니다.
- Exa $0.675. 견적 약 $0.68, 상한 $0.85([#57](https://github.com/litkhai/notes-on-exa/issues/57)). 이 데모로 이번 달 장부가 무료 $10 을 넘었고, 사용자가 이 데모에 대해 승인했습니다.
- 묶음 크기마다 실행은 한 번입니다. 한두 계정의 차이는 다시 돌리면 바뀔 수 있는 범위입니다.
- 저장: 회사명, 티커, 표준화한 직책, 날짜, 출처 도메인. 사람 이름과 본문은 저장하지 않습니다.
- 코드: [`demos/account-enrichment/enrich.py`](https://github.com/litkhai/notes-on-exa/blob/main/demos/account-enrichment/enrich.py)
</div>

### 시나리오

[임원 변동 리드]({{ '/demos/exec-change-leads/' | relative_url }})는 목록을 *만들었습니다*: 어느 회사가 임원을 바꿨나? 마케팅과 영업 팀은 대개 목록(대상 계정)을 이미 갖고 있고, 각 계정에 무슨 일이 있었는지 알고 싶어 합니다. Exa Agent 는 그런 목록을 `input.data` 로 받습니다. 고정 effort 는 실행당 정액이라서, 실행 하나에 계정 10개를 넣으면 계정당 비용이 하나씩 넣을 때의 10분의 1 입니다. 그때 재현율을 얼마나 잃는지가 질문입니다.

### 정답표

데모 5 와 같은 기간 2026-11-19 ~ 2026-12-19 에 대해 SEC EDGAR 로 무료로 만들었습니다(`enrich.py accounts`).

- **변동이 있는 계정 10개.** 데모 5 의 정답표에서 골랐습니다. Item 5.02 8-K 를 낸 소프트웨어 회사(SIC 7370–7374)이고, 각 회사의 공시 목록으로 다시 확인했습니다.
- **변동이 없는 계정 10개.** 기간 안에 실적 8-K(Item 2.02)는 냈지만 Item 5.02 는 내지 않은 소프트웨어 회사입니다.
- **순서.** 20개를 이름순으로 정렬해 묶음마다 두 종류가 섞이게 했습니다.

임원급 아래 직책처럼 Item 5.02 공시 없이 변동을 발표하는 경우도 있습니다. 그래서 공시가 없는 계정의 "found" 는 정답표 기준의 오경보로 세지만, 틀렸다고 증명된 것은 아닙니다.

### 실행

실행마다 과제, `input.data` 로 계정(회사명과 티커), 계정마다 행 하나를 요구하는 스키마를 줬습니다.

- `verdict`: `found`, `none_found`, `cannot_verify` 중 하나
- `signals[]`: 각각 직책명(이름은 쓰지 않음), `appointed` 또는 `departed`, 날짜, 출처 URL

verdict 가 `found` 이고 기간 안 날짜의 신호가 하나 이상이면 찾은 것으로 셉니다.

### 결과

| 실행당 계정 | 실행 | 비용 | 계정당 | 계정당 검색 | 찾음(변동 있는 10개 중) | 오경보(없는 10개 중) | `cannot_verify` |
|---|---|---|---|---|---|---|---|
| 20 | 1 | $0.025 | $0.00125 | 0.15 | 4 | 0 | 4 |
| 10 | 2 | $0.05 | $0.0025 | 0.3 | 6 | 2 | 0 |
| 5 | 4 | $0.10 | $0.005 | 0.6 | 5 | 1 | 0 |
| 1 | 20 | $0.50 | $0.025 | 3 | 6 | 3 | 0 |

- **`low` 실행은 일의 양이 정해져 있습니다.** 27개 실행 모두 행 수와 관계없이 검색 3회, 0.1 ACU 였습니다. 계정 20개면 계정당 검색 0.15회입니다.
- **20개 묶음은 뒤쪽을 포기했습니다.** 17–20번째 행이 `cannot_verify` 로 왔고, 그중 하나는 공시된 변동이 있는 계정이었습니다. 실행은 그래도 `schema_satisfied` 로 끝났고 인용은 모두 7개였습니다. 모든 실행에서 모든 행이 돌아왔고, 빠진 행은 없었습니다.
- **여기서는 10개씩이 1개씩과 같았습니다.** 둘 다 10개 중 6개를 찾았고, 계정당 비용은 10분의 1 이었습니다. 5개씩은 5개를 찾았습니다.
- **어느 크기에서도 놓친 계정이 있습니다.** 세 계정은 한 번도 찾지 못했습니다. 네 번째 계정은 20개 묶음만 보고했는데, 날짜가 기간보다 하루 앞이라 세지 않았습니다.
- **오경보는 Item 5.02 공시 밖의 변동에서 왔습니다.** 공시가 없는 계정 셋이 보고됐습니다.
  - 이사 선임: 회사 IR 사이트 출처
  - 임원 선임: 직업 네트워크 사이트 출처
  - 기술 임원 퇴임: 뉴스 사이트 출처
  모두 기간 안에 Item 5.02 8-K 가 없습니다. 실제로 있었는지는 확인하지 않았습니다. 확인하려면 사람 이름이 나오는 페이지를 읽어야 하기 때문입니다.
- **출처.** 신호 대부분은 sec.gov 나 회사 자체 사이트를 인용했습니다.
- **Grounding.** 묶음 실행은 모두 필드 단위, 계정 하나짜리 실행은 필드 단위나 행 단위였습니다.

### 보여 주는 것

- **고정 effort 로 목록을 보강할 때 비용을 줄이는 주된 방법은 묶음입니다.** 이 목록에서는 실행당 10개가 1개씩과 같은 재현율을 10분의 1 가격(계정당 약 $0.0025)에 냈습니다. 계정 2,000개 한 바퀴는 $50 대신 약 $5 입니다.
- **묶음 크기에는 상한이 있고, 오류가 아니라 `cannot_verify` 로 드러납니다.** 실행당 20개에서는 마지막 행들을 확인하지 않았습니다. `cannot_verify` 를 세고, 그 행들은 더 작은 묶음으로 다시 돌리세요.
- **"못 찾음"을 스키마에 넣으세요.** `none_found` 와 `cannot_verify` 가 "확인했는데 없음"과 "확인 못 함"을 나눕니다. enum 이 없으면 둘 다 빈 목록으로 보였을 것입니다.
- **표본이 작습니다.** 계정 20개, 크기마다 실행 한 번입니다. 운영에서 묶음 크기를 정하기 전에, 정답표가 있는 수백 개 계정으로 크기마다 적어도 두 번씩 돌려 보세요.

### 실행

```bash
python3 demos/account-enrichment/enrich.py accounts
```

```bash
python3 demos/account-enrichment/enrich.py run 10
```

```bash
python3 demos/account-enrichment/enrich.py score
```

`accounts` 와 `score` 는 SEC EDGAR 만 부르므로 무료입니다. `run N` 은 20, 10, 5, 1 중 하나를 받고, 실행마다 전에 장부를 상한과 비교합니다.

2026-12-19 에 10개 묶음의 첫 실행에서, 실행이 만들어지고 과금된 뒤 상태 `GET` 이 시간 초과로 끊겼습니다. 이제 스크립트는 폴링 전에 실행 id 를 기록하고, 실패한 `GET` 은 다시 시도하며, 다시 돌리면 기록된 실행을 이어 받아 또 과금되지 않게 합니다. 10개 묶음을 다시 돌릴 때 그 실행을 이어 받았습니다.

</div>

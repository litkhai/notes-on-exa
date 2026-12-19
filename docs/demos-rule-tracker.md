---
layout: default
title: Rule tracker demo
permalink: /demos/rule-tracker/
---

# Rule tracker demo

<div class="lang" data-lang="en" markdown="1">

## English

<div class="warn" markdown="1">
**Status: run 2026-12-19**

- Three months of rulemaking from four US financial regulators, found two ways and scored against an answer key from the Federal Register API. No Claude tokens.
- $0.421 of Exa against an estimate of $0.43 and a cap of $0.65 ([#51](https://github.com/litkhai/notes-on-exa/issues/51)). The monitor was deleted afterwards.
- Stored: document numbers, dates and URLs. Federal Register URLs are cut to the short form (`federalregister.gov/d/<number>`) because some slugs carry a petitioner's name. No page text.
- Code: [`demos/rule-tracker/track.py`](https://github.com/litkhai/notes-on-exa/blob/main/demos/rule-tracker/track.py)
</div>

### Scenario

A fintech compliance team tracks four US regulators: the SEC, the CFTC, the CFPB and the FTC. Every week it asks: **which final and proposed rules did these agencies publish in the Federal Register from 2026-09-19 to 2026-12-19, when does each take effect, and which comment periods are still open?** Every answer needs the Federal Register document number.

### Answer key

Built free from the Federal Register API (`/api/v1/documents.json`, no key) before any Exa call:

| | Documents |
|---|---|
| Final rules | 16 |
| Proposed rules | 28 |
| **Answer key** | **44** (SEC 19, FTC 11, CFTC 8, CFPB 6; some are joint with other agencies) |
| Comment period still open on 2026-12-19 | 12 |

Two corrections to the key, both found while scoring:

- **Effective dates are scored on final rules only.** The API also fills `effective_on` on 11 of the 28 proposed rules, mostly with the publication date. A proposed rule has no effective date.
- **One final rule's effective date is missing from the API.** For 2026-22741 the API's `effective_on` is empty and its `dates` field gives only the publication date. Every run said 2027-02-04. The document's text says the amendments are "effective February 4, 2027", so the key takes that date.

Code decides "still open" from the comment deadline A extracted; the agent decides for itself in B.

### Two ways

| | A: Search with structured summaries | B: Exa Agent |
|---|---|---|
| Calls | Per agency, one `/search` on `federalregister.gov` and one on the agency's own site: `startPublishedDate` 2026-09-19, 10 results, `contents.summary.schema` returning document number, citation, agency, type, effective date and comment deadline | One `POST /agent/runs` for all four agencies with an `outputSchema`, fixed effort |
| Who decides "still open" | Code, from the extracted deadline | The agent |
| Runs | 2 | `low` twice, `medium` once |
| Cost and time | $0.132 a run (7 calls at $0.017, one at $0.013 that returned 6 results); 1.5–2.4 s a call | `low` $0.025, 26 s each; `medium` $0.100, 115 s |

**Watch.** One search monitor on `federalregister.gov` for new rules from the four agencies, triggered once by hand and deleted. Cost $0.007, read from the dashboard.

### What came back

| Run | Found (of 44) | Final (of 16) | Proposed (of 28) | Open ones (of 12) | Effective date right (final rules) | Deadline right | "Open" verdict right / wrong | Not in the key |
|---|---|---|---|---|---|---|---|---|
| A, run 1 | 32 | 14 | 18 | 9 | 14 of 14 | 32 of 32 | 32 / 0 | 4 |
| A, run 2 | 33 | 15 | 18 | 9 | 14 of 15 | 32 of 33 | 32 / 1 | 4 |
| B `low`, run 1 | **42** | 16 | 26 | **12** | 16 of 16 | 42 of 42 | 42 / 0 | 0 |
| B `low`, run 2 | 36 | 15 | 21 | 11 | 15 of 15 | 36 of 36 | 36 / 0 | 0 |
| B `medium` | **42** | 16 | 26 | **12** | 12 of 16 | 42 of 42 | 42 / 0 | 0 |

**The two documents nobody found are corrections.** Both misses in the best runs are SEC corrections to earlier proposed rules (document numbers starting `C1-`). Leaving those out, `low` run 1 and `medium` found every rule and every open comment period.

**By agency, A hit its result limit.** A found CFTC 8 of 8, CFPB 6 of 6 and FTC 9 of 11, but SEC only 9–10 of 19: the SEC published more than the 10 results one search returns. B had no such limit and found SEC 17 of 19.

**The agencies' own sites added almost nothing.** Half of A's results (36 a run) came from `sec.gov`, `cftc.gov`, `consumerfinance.gov` and `ftc.gov`. Only 2–4 of them carried a document number or citation, and they matched one key document, in run 2. That one match was wrong: an SEC page for a related proposed rule lent its comment deadline to a final rule, which is A's only wrong "open" verdict.

**What A reported that is not in the key.** The same 4 documents in both runs: 3 are Notices, not rules, and 1 is from another agency. The agent reported nothing outside the key.

**The monitor caught the newest.** Its 2 results are SEC proposed rules published 2026-12-17, both in the key with open comment periods. The dashboard counted 10 results for its search, so again the monitor kept fewer than its search returned.

### What it shows

- **Here the cheap agent won.** `low` found 36–42 of 44 for $0.025 with every "open" verdict right, while two searches found 32–33 for $0.132. In the security demo the same `low` agent got a third of its verdicts wrong. The difference: this task needs one official source and date comparisons, not version comparisons across scattered pages.
- **Run the agent more than once.** The two `low` runs found 42 and 36. `medium` matched the better `low` run at four times the price, with worse effective dates.
- **A search returns at most what you ask for.** With 10 results, A missed half of the SEC's 19 documents. Search per agency and per month, or raise `numResults`, when one source publishes a lot.
- **Check the key against the documents.** The API left one final rule's effective date empty, and every run had it right. A key read only from the API would have marked all five runs wrong.
- **For this exact question, the official API is free and complete.** The Federal Register API answered it for $0. Exa earns its cost when the sources have no API: agency press releases, state regulators, foreign gazettes, or comment letters.

### Cost at scale

Projected from this run; not measured at volume.

| Use | Per run | Per month |
|---|---|---|
| Weekly check of 4 agencies, A | $0.132 | about $0.57 |
| Weekly check of 4 agencies, B `low` | $0.025 | about $0.11 |
| Daily monitor for the same agencies | $0.007 | about $0.21 |

### Run it

```bash
python3 demos/rule-tracker/track.py key
```

```bash
python3 demos/rule-tracker/track.py search run1
```

```bash
python3 demos/rule-tracker/track.py agent low medium
```

```bash
python3 demos/rule-tracker/track.py monitor
```

```bash
python3 demos/rule-tracker/track.py score
```

`key` and `score` call only the Federal Register API and cost nothing. Results go to `demos/rule-tracker/results/`, and Exa calls to the ledger under track `demos`.

</div>

<div class="lang" data-lang="ko" markdown="1">

## 한국어

<div class="warn" markdown="1">
**상태: 2026-12-19 실행**

- 미국 금융 규제기관 네 곳의 석 달치 규칙 제정을 두 방법으로 찾고, 연방관보(Federal Register) API 로 만든 정답표로 채점했습니다. Claude 토큰 없음.
- Exa $0.421. 견적 $0.43, 상한 $0.65([#51](https://github.com/litkhai/notes-on-exa/issues/51)). 모니터는 끝나고 지웠습니다.
- 저장: 문서 번호, 날짜, URL. 연방관보 URL 은 청원인 이름이 들어가는 경우가 있어 짧은 형태(`federalregister.gov/d/<번호>`)로 줄였습니다. 페이지 본문은 저장하지 않습니다.
- 코드: [`demos/rule-tracker/track.py`](https://github.com/litkhai/notes-on-exa/blob/main/demos/rule-tracker/track.py)
</div>

### 시나리오

핀테크 컴플라이언스 팀이 미국 규제기관 네 곳, SEC, CFTC, CFPB, FTC 를 추적합니다. 매주 묻는 질문은 이렇습니다. **이 기관들이 2026-09-19 부터 2026-12-19 사이에 연방관보에 낸 최종 규칙과 규칙 제안은 무엇이고, 각각 언제 시행되며, 의견 제출 기간이 아직 열려 있는 것은 무엇인가?** 답마다 연방관보 문서 번호가 있어야 합니다.

### 정답표

Exa 호출 전에 연방관보 API(`/api/v1/documents.json`, 키 없음)로 무료로 만들었습니다.

| | 문서 |
|---|---|
| 최종 규칙 | 16 |
| 규칙 제안 | 28 |
| **정답표** | **44**(SEC 19, FTC 11, CFTC 8, CFPB 6. 일부는 다른 기관과 공동) |
| 2026-12-19 에 의견 기간이 열려 있음 | 12 |

채점하다 찾은 정답표 정정 두 가지:

- **시행일은 최종 규칙만 채점합니다.** API 는 규칙 제안 28개 중 11개에도 `effective_on` 을 채우는데 대개 게재일입니다. 규칙 제안에는 시행일이 없습니다.
- **최종 규칙 하나는 API 에 시행일이 없습니다.** 2026-22741 은 API 의 `effective_on` 이 비어 있고 `dates` 필드에는 게재일만 있습니다. 모든 실행이 2027-02-04 라고 했고, 문서 본문에 개정이 2027년 2월 4일에 시행된다고 적혀 있어 정답표가 그 날짜를 씁니다.

"아직 열림" 판정은 A 에서는 추출한 마감일로 코드가, B 에서는 에이전트가 직접 내립니다.

### 두 방법

| | A: 구조화 요약을 붙인 Search | B: Exa Agent |
|---|---|---|
| 호출 | 기관마다 `federalregister.gov` 와 기관 자체 사이트에 `/search` 하나씩: `startPublishedDate` 2026-09-19, 결과 10개, `contents.summary.schema` 로 문서 번호, 인용, 기관, 유형, 시행일, 의견 마감일을 받음 | 네 기관 전체에 `POST /agent/runs` 하나, `outputSchema`, 고정 effort |
| "열림" 판정 | 추출한 마감일로 코드가 | 에이전트가 |
| 실행 | 2회 | `low` 2회, `medium` 1회 |
| 비용과 시간 | 실행당 $0.132(호출 7개 × $0.017, 결과 6개를 준 호출 1개 $0.013), 호출당 1.5~2.4초 | `low` $0.025, 각 26초; `medium` $0.100, 115초 |

**감시.** 네 기관의 새 규칙을 `federalregister.gov` 에서 찾는 검색 모니터 하나를 손으로 한 번 실행하고 지웠습니다. 비용 $0.007, 대시보드에서 읽음.

### 결과

| 실행 | 찾음(44개 중) | 최종(16개 중) | 제안(28개 중) | 열린 것(12개 중) | 시행일 맞음(최종 규칙) | 마감일 맞음 | "열림" 판정 맞음 / 틀림 | 정답표에 없음 |
|---|---|---|---|---|---|---|---|---|
| A, 1회 | 32 | 14 | 18 | 9 | 14개 중 14 | 32개 중 32 | 32 / 0 | 4 |
| A, 2회 | 33 | 15 | 18 | 9 | 15개 중 14 | 33개 중 32 | 32 / 1 | 4 |
| B `low`, 1회 | **42** | 16 | 26 | **12** | 16개 중 16 | 42개 중 42 | 42 / 0 | 0 |
| B `low`, 2회 | 36 | 15 | 21 | 11 | 15개 중 15 | 36개 중 36 | 36 / 0 | 0 |
| B `medium` | **42** | 16 | 26 | **12** | 16개 중 12 | 42개 중 42 | 42 / 0 | 0 |

**아무도 찾지 못한 두 문서는 정정 공고입니다.** 가장 좋은 실행들이 놓친 두 개는 모두 SEC 의 이전 규칙 제안에 대한 정정(문서 번호가 `C1-` 로 시작)입니다. 이를 빼면 `low` 1회와 `medium` 은 규칙과 열린 의견 기간을 모두 찾았습니다.

**기관별로 보면 A 는 결과 개수 한도에 걸렸습니다.** A 는 CFTC 8개 중 8, CFPB 6개 중 6, FTC 11개 중 9 를 찾았지만 SEC 는 19개 중 9~10개뿐이었습니다. SEC 가 검색 한 번이 돌려주는 10개보다 많이 냈기 때문입니다. B 에는 그런 한도가 없어 SEC 19개 중 17개를 찾았습니다.

**기관 자체 사이트는 거의 보탬이 되지 않았습니다.** A 결과의 절반(실행당 36개)이 `sec.gov`, `cftc.gov`, `consumerfinance.gov`, `ftc.gov` 에서 왔습니다. 그중 문서 번호나 인용이 있는 것은 2~4개였고, 2회차에 정답표 문서 하나와 맞았습니다. 그 하나는 틀렸습니다. 관련 규칙 제안의 SEC 페이지가 최종 규칙에 의견 마감일을 붙였고, 이것이 A 의 유일한 틀린 "열림" 판정입니다.

**A 가 보고했지만 정답표에 없는 것.** 두 번 모두 같은 4개입니다. 3개는 규칙이 아닌 공고(Notice), 1개는 다른 기관 문서입니다. 에이전트는 정답표 밖의 것을 보고하지 않았습니다.

**모니터는 가장 새 문서를 잡았습니다.** 결과 2개는 2026-12-17 에 게재된 SEC 규칙 제안으로, 둘 다 정답표에 있고 의견 기간이 열려 있습니다. 대시보드는 그 검색의 결과를 10개로 셌으니, 이번에도 모니터가 검색 결과보다 적게 남겼습니다.

### 보여 주는 것

- **이번에는 싼 에이전트가 이겼습니다.** `low` 는 $0.025 에 44개 중 36~42개를 찾았고 "열림" 판정이 모두 맞았습니다. 검색 두 번은 $0.132 에 32~33개였습니다. 보안 데모에서는 같은 `low` 에이전트가 판정의 3분의 1을 틀렸습니다. 차이는 과제입니다. 이번 과제는 공식 출처 하나와 날짜 비교로 풀리고, 흩어진 페이지의 버전 비교가 필요하지 않습니다.
- **에이전트는 여러 번 돌리세요.** `low` 두 번이 42개와 36개를 찾았습니다. `medium` 은 네 배 가격에 좋은 쪽 `low` 와 같았고 시행일은 더 틀렸습니다.
- **검색은 요청한 만큼만 돌려줍니다.** 결과 10개로는 SEC 문서 19개 중 절반을 놓쳤습니다. 한 출처가 많이 내면 기관별·월별로 나눠 검색하거나 `numResults` 를 올리세요.
- **정답표도 문서와 대조하세요.** API 는 최종 규칙 하나의 시행일을 비워 뒀고 모든 실행이 맞혔습니다. API 만 믿은 정답표였다면 다섯 실행을 모두 틀렸다고 채점했을 것입니다.
- **이 질문 그대로라면 공식 API 가 무료이고 완전합니다.** 연방관보 API 가 $0 에 답했습니다. Exa 는 API 가 없는 출처에서 값을 합니다. 기관 보도자료, 주(州) 규제기관, 해외 관보, 의견서 같은 것입니다.

### 규모별 비용

이번 실행에서 추정했고, 대량으로 재지는 않았습니다.

| 용도 | 1회 | 월 |
|---|---|---|
| 4개 기관 주간 확인, A | $0.132 | 약 $0.57 |
| 4개 기관 주간 확인, B `low` | $0.025 | 약 $0.11 |
| 같은 기관 매일 모니터 | $0.007 | 약 $0.21 |

### 실행

```bash
python3 demos/rule-tracker/track.py key
```

```bash
python3 demos/rule-tracker/track.py search run1
```

```bash
python3 demos/rule-tracker/track.py agent low medium
```

```bash
python3 demos/rule-tracker/track.py monitor
```

```bash
python3 demos/rule-tracker/track.py score
```

`key` 와 `score` 는 연방관보 API 만 부르며 비용이 없습니다. 결과는 `demos/rule-tracker/results/` 에, Exa 호출은 장부의 `demos` 트랙에 남습니다.

</div>

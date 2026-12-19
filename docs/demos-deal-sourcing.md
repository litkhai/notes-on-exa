---
layout: default
title: Deal sourcing demo
permalink: /demos/deal-sourcing/
---

# Deal sourcing demo

<div class="lang" data-lang="en" markdown="1">

## English

<div class="warn" markdown="1">
**Status: run 2026-12-19**

- One screen, end to end, using five Exa products. No Claude tokens.
- $0.446 of Exa against an estimate of $0.44 and a cap of $0.70 ([#45](https://github.com/litkhai/notes-on-exa/issues/45)). The Webset and both monitors were deleted afterwards.
- This is research for sourcing deals, not investment advice. No company is rated or valued.
- Code: [`demos/deal-sourcing/screen.py`](https://github.com/litkhai/notes-on-exa/blob/main/demos/deal-sourcing/screen.py)
</div>

### Scenario

An early-stage investor wants a list of **startups building LLM inference infrastructure** (serving engines, inference clouds, inference chips) **that raised a seed to Series B round in the last 12 months**, with each claimed round checked before anyone reads further.

### Pipeline

| Step | Product | Call | Cost | Time |
|---|---|---|---|---|
| 1. Size the query | Websets preview | `POST /v0/websets/preview` | free | 4 s |
| 2–3. Source 10 companies, five columns | Websets | One Webset: `count: 10`, two criteria, five enrichments, `recall: true` | $0.300 | 33 s |
| 4. Check each round | Search | `category: news`, highlights, one per company | $0.070 | 0.4 s each |
| 5. Describe each company | Answer | One question per company | $0.050 | — |
| 6. Public backdrop | Agent `minimal` with Exa Connect | Financial Datasets attached | $0.012 | 13 s |
| 7. Watch | Monitors | Search monitor, triggered once by hand, two queries | $0.014 | 7–17 s |
| **Total** | | | **$0.446** | |

The preview turned the query into three criteria: is a startup, builds inference infrastructure, raised in the window. It suggested no enrichments. The Webset used the two criteria written for it.

### What came back

**Sourcing.** The Webset analysed 184 candidates and found 10. All 10 passed both criteria. The `recall: true` sizing estimate did not come back on this search, though it did when measured on [Websets options]({{ '/options/websets/' | relative_url }}).

| Column | Filled | Note |
|---|---|---|
| Round date | 10 of 10 | |
| Stage | 9 of 10 | One `Other`: a $720M round, although the same company passed the seed-to-Series B criterion |
| Amount | 9 of 10 | |
| HQ country | 9 of 10 | |
| Lead firm | 7 of 10 | Two values named a person and were dropped before saving; one was "Unknown" |

**Verification.** One news search per company, checked by code rather than by reading. A round counts as confirmed when the claimed amount is in a result's title or highlights and the result is dated within 45 days of the claimed date.

| Verdict | Companies |
|---|---|
| Confirmed: amount and date match the news | 8 |
| Company in the news, round not matched | 2 |
| Not found | 0 |

The two that did not match:

- **Parasail.** The Webset gave no stage or amount. Its news results were a press release and an article from the claimed date reporting a $32M Series A. The news search filled the gap the Webset left.
- **Hopper.** The Webset gave a $125,000 seed round. The news results were launch posts that mention no amount.

**Descriptions.** All 10 Answer calls returned 8 citations. Nine of the ten cited the company's own site. Answer text is not stored.

**Public backdrop.** Exa Agent reported NVIDIA's Q3 FY2027 revenue as $115.8B, up 103.2%, and AMD's Q3 2026 revenue as $13.4B, up 44.7%. It cited AMD's investor-relations page and a press-release mirror. **Financial Datasets was attached but not called.** `usage` had no `dataSources` entry and the run cost the plain $0.012. In [Agent lab 08]({{ '/agent/' | relative_url }}), a question about one company called it once. Attaching a partner makes it available; it does not make the agent use it.

**Watch.** Two search monitors, each triggered once:

- The first watched for news naming the first five companies. Its run returned 0 results.
- The second used a sector query and returned 2 results.

The dashboard's request history shows both runs as a `fast` search with 10 results at $0.007, so the monitor kept fewer results than its search returned. Why was not determined here.

### What it shows

- **The Webset did most of the work.** It produced the list, both criteria and the five columns in 33 s for $0.30, about $0.03 a company.
- **Check the columns with a second source.** A $0.007 news search per company confirmed 8 of 10 rounds and filled one blank. It also showed which entries need a person to look.
- **Ask for each Connect partner by name, and check `usage.dataSources`** to see whether it was called.
- **Watch what a monitor returns.** A query that names companies can find nothing new on a given day, and the run can return fewer results than the dashboard counts.

### Cost at scale

Projected from this run; not measured at volume.

| Use | Per run | Per month |
|---|---|---|
| One screen of 10 companies (steps 2–5) | $0.42 | — |
| Weekly refresh of the screen | $0.42 | about $1.80 |
| Daily sector monitor | $0.007 | about $0.21 |
| Screen of 100 companies | about $4.20, if the cost per company holds | — |

### Run it

```bash
python3 demos/deal-sourcing/screen.py preview webset verify answer connect monitor monitor-broad
```

```bash
python3 demos/deal-sourcing/screen.py cleanup
```

Results go to `demos/deal-sourcing/results/`, and Exa calls to the ledger under track `demos`. Monitor runs return no cost. Their $0.007 each was read from the dashboard and is kept in `monitor-dashboard.json`.

Stored: company names, URLs, enrichment values and source URLs. Not stored: people's names, page text, criteria reasoning and answer text.

</div>

<div class="lang" data-lang="ko" markdown="1">

## 한국어

<div class="warn" markdown="1">
**상태: 2026-12-19 실행**

- 스크리닝 한 번을 처음부터 끝까지, Exa 제품 다섯 가지로. Claude 토큰은 쓰지 않았습니다.
- Exa $0.446, 견적 $0.44, 상한 $0.70([#45](https://github.com/litkhai/notes-on-exa/issues/45)). Webset 과 모니터 둘은 끝나고 지웠습니다.
- 투자 대상을 찾는 조사이며 투자 조언이 아닙니다. 어떤 회사도 평가하거나 가치를 매기지 않습니다.
- 코드: [`demos/deal-sourcing/screen.py`](https://github.com/litkhai/notes-on-exa/blob/main/demos/deal-sourcing/screen.py)
</div>

### 시나리오

초기 단계 투자자가 **최근 12개월 안에 시드에서 시리즈 B 라운드를 받은, LLM 추론 인프라를 만드는 스타트업**(서빙 엔진, 추론 클라우드, 추론 칩) 목록을 원합니다. 누군가 더 읽기 전에, 주장된 라운드를 회사마다 확인합니다.

### 파이프라인

| 단계 | 제품 | 호출 | 비용 | 시간 |
|---|---|---|---|---|
| 1. 질의 크기 보기 | Websets preview | `POST /v0/websets/preview` | 무료 | 4초 |
| 2~3. 회사 10곳, 열 다섯 개 | Websets | Webset 하나: `count: 10`, 기준 2개, 보강 5개, `recall: true` | $0.300 | 33초 |
| 4. 라운드 확인 | Search | `category: news`, 하이라이트, 회사마다 1회 | $0.070 | 각 0.4초 |
| 5. 회사 설명 | Answer | 회사마다 질문 1개 | $0.050 | — |
| 6. 상장사 배경 | Exa Connect 를 붙인 Agent `minimal` | Financial Datasets 연결 | $0.012 | 13초 |
| 7. 지켜보기 | Monitors | 검색 모니터, 손으로 한 번 실행, 질의 두 개 | $0.014 | 7~17초 |
| **합계** | | | **$0.446** | |

preview 는 질의를 기준 세 개로 바꿨습니다. 스타트업일 것, 추론 인프라를 만들 것, 기간 안에 투자를 받았을 것입니다. 보강은 제안하지 않았습니다. Webset 에는 직접 쓴 기준 두 개를 썼습니다.

### 결과

**발굴.** Webset 은 후보 184개를 분석해 10개를 찾았고, 10개 모두 두 기준을 통과했습니다. `recall: true` 의 규모 추정은 이 검색에서는 오지 않았습니다. [Websets options]({{ '/options/websets/' | relative_url }}) 실측 때는 왔습니다.

| 열 | 채워짐 | 비고 |
|---|---|---|
| 라운드 날짜 | 10/10 | |
| 단계 | 9/10 | 하나는 `Other`: $720M 라운드인데, 같은 회사가 시드~시리즈 B 기준은 통과했습니다 |
| 금액 | 9/10 | |
| 본사 국가 | 9/10 | |
| 리드 투자사 | 7/10 | 두 값은 사람 이름이라 저장 전에 뺐고, 하나는 "Unknown" |

**검증.** 회사마다 뉴스 검색 한 번을 하고, 사람이 읽는 대신 코드로 판정했습니다. 결과의 제목이나 하이라이트에 주장한 금액이 있고, 그 결과의 날짜가 주장한 날짜에서 45일 안이면 확인으로 셉니다.

| 판정 | 회사 수 |
|---|---|
| 확인: 금액과 날짜가 뉴스와 맞음 | 8 |
| 뉴스에 회사는 있으나 라운드는 맞지 않음 | 2 |
| 못 찾음 | 0 |

맞지 않은 둘:

- **Parasail.** Webset 은 단계와 금액을 비워 뒀습니다. 뉴스 결과는 주장한 날짜의 보도자료와 기사였고, $32M 시리즈 A 를 보도했습니다. Webset 이 남긴 빈칸을 뉴스 검색이 채웠습니다.
- **Hopper.** Webset 은 $125,000 시드 라운드라고 했습니다. 뉴스 결과는 금액이 없는 출시 글이었습니다.

**설명.** Answer 10회 모두 인용 8개를 돌려줬고, 10곳 중 9곳은 회사 자체 사이트를 인용했습니다. 답변 본문은 저장하지 않습니다.

**상장사 배경.** Exa Agent 는 NVIDIA 의 Q3 FY2027 매출을 $115.8B(전년 대비 103.2% 증가), AMD 의 Q3 2026 매출을 $13.4B(44.7% 증가)로 보고했습니다. AMD 투자자 관계 페이지와 보도자료 사본을 인용했습니다. **Financial Datasets 는 붙였지만 호출되지 않았습니다.** `usage` 에 `dataSources` 가 없었고 비용은 기본 $0.012 였습니다. [Agent 실습 08]({{ '/agent/' | relative_url }}) 에서는 한 회사에 대한 질문이 한 번 호출했습니다. 파트너를 붙이면 쓸 수 있게 될 뿐, 에이전트가 반드시 쓰는 것은 아닙니다.

**지켜보기.** 검색 모니터 두 개를 한 번씩 실행했습니다.

- 첫 번째는 처음 다섯 회사의 이름이 나오는 뉴스를 지켜봤고, 실행 결과가 0개였습니다.
- 두 번째는 업종 질의로 2개를 돌려줬습니다.

대시보드 요청 기록에는 두 실행 모두 결과 10개의 `fast` 검색, $0.007 로 나옵니다. 모니터가 검색이 돌려준 것보다 적게 남긴 것인데, 이유는 여기서 확인하지 않았습니다.

### 보여 준 것

- **일은 대부분 Webset 이 했습니다.** 목록, 두 기준, 열 다섯 개를 33초에 $0.30, 회사당 약 $0.03 에 만들었습니다.
- **열은 두 번째 출처로 확인하세요.** 회사당 $0.007 의 뉴스 검색이 10곳 중 8곳의 라운드를 확인하고 빈칸 하나를 채웠습니다. 사람이 봐야 할 항목도 드러냈습니다.
- **Connect 파트너는 이름으로 요청하고, `usage.dataSources` 로 호출됐는지 확인하세요.**
- **모니터가 무엇을 돌려주는지 확인하세요.** 회사 이름을 넣은 질의는 어떤 날에는 새로운 것을 찾지 못할 수 있고, 실행 결과는 대시보드 숫자보다 적을 수 있습니다.

### 규모별 비용

이번 실행에서 추정한 값이며, 실제 물량으로 잰 것이 아닙니다.

| 용도 | 실행당 | 월 |
|---|---|---|
| 10곳 스크리닝 1회(2~5단계) | $0.42 | — |
| 스크리닝을 매주 갱신 | $0.42 | 약 $1.80 |
| 매일 업종 모니터 | $0.007 | 약 $0.21 |
| 100곳 스크리닝 | 회사당 비용이 유지되면 약 $4.20 | — |

### 실행

```bash
python3 demos/deal-sourcing/screen.py preview webset verify answer connect monitor monitor-broad
```

```bash
python3 demos/deal-sourcing/screen.py cleanup
```

결과는 `demos/deal-sourcing/results/` 에, Exa 호출은 장부의 `demos` 트랙에 남습니다. 모니터 실행은 비용을 돌려주지 않아, 각 $0.007 을 대시보드에서 읽어 `monitor-dashboard.json` 에 남겼습니다.

저장하는 것: 회사 이름, URL, 보강 값, 출처 URL. 저장하지 않는 것: 사람 이름, 페이지 본문, 판정 이유, 답변 본문.

</div>

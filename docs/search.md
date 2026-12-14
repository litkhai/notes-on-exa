---
layout: default
title: Search
permalink: /search/
---

# Search

<div class="lang" data-lang="en" markdown="1">

## English

<div class="warn" markdown="1">
**Status: planned, not run.** API facts are from the Exa docs, read 2026-12-14. Design notes draw on the [Langfuse search benchmark](https://clickhouse.litkhai.dev/en/articles/langfuse/langfuse-search-engine-bench/) of 2026-12-13.
</div>

`POST /search` takes a natural-language query and returns ranked results, with page content attached when you ask for it under `contents` ([Search API](https://exa.ai/docs/search/quickstart.md)). Every other track builds on it.

<div class="query" markdown="0">
  <div class="query-in">recent techniques for improving retrieval in RAG systems <span class="query-mode">type: auto</span></div>
  <ol>
    <li><span>From Association to Causation: Improving Retrieval Precision of RAG…</span><span>arxiv.org</span></li>
    <li><span>Four retrieval techniques to improve RAG you need to know</span><span>thoughtworks.com</span></li>
  </ol>
  <div class="query-note">Shape of the example response in the Exa docs. searchTime 1324.3 ms, costDollars.total 0.007.</div>
</div>

### Key concepts

| `type` | Use it when | Latency (docs) | Price per 1k requests |
|---|---|---|---|
| `lite` | Cost or latency matters most; cached content only | ~200 ms | $4 |
| `auto` | Default balance of quality and speed | ~1 s | $7 |
| `deep-lite` | Lightweight research and synthesis | ~4 s | $12 |
| `deep` | Multi-step search, stronger synthesis | 4–15 s | $12 |

- **Results.** Up to 10 are in the base price, each one above 10 costs $1 per 1,000. `numResults` goes up to 100, and there is no pagination.
- **Contents.** `highlights` returns excerpts sized to each result's relevance; `text` returns page text, capped with `maxCharacters`; `summary` adds $1 per 1,000 pages.
- **`lite` is stricter.** It never fetches live, drops results with no cached copy when contents are requested, and rejects `outputSchema`, `summary`, `maxAgeHours` and others with `400 INVALID_REQUEST_BODY` rather than ignoring them.
- **Answer.** `POST /answer` runs a search and has an LLM write a direct answer or a cited summary, at $5 per 1,000 requests ([Answer](https://exa.ai/docs/reference/answer.md)).

### Design notes

What the benchmark's Exa arm settles before any lab here runs. Figures marked † come from the run's raw records (720 Exa runs, `results/raw/` in the lab, not published) through [`reference/search-bench/exa_view.py`](https://github.com/litkhai/notes-on-exa/blob/main/reference/search-bench/exa_view.py).

- **Highlights before text.** A highlight came to a median 597 characters per result (p90 2,056)†, about 3,900 per search of 5 results; a snippet engine's description was 134†. Page text capped at 4,000 characters per result came to 16,431 characters per run against 4,119 for highlights†, doubled the model's input tokens (4,870 → 10,911 per question) and added 0.6 s at p50†, with no gain in accuracy. Lab 04 starts from highlights and treats text as the exception.
- **One search is usually enough.** 698 of 720 Exa runs (97%) answered after a single search†; the snippet engine needed a second search more often (89% single)†. Lab 01 records searches per question alongside cost.
- **Where Exa wins.** Against a snippet engine on the same loop, the gap was on long-tail numbers and dates that rarely appear in a snippet. Labs use questions of that kind, not general ones that every engine answers.
- **Where it still misses.** Exa missed 8 of 360 questions†. Half got partial credit for hedging between sources that disagree (a gallery, a guest of honour, a publication year against a sampling year) rather than for missing the fact. Conflicting sources are the case labs 05 (Deep Search) and 07 (Decisions) are given.
- **Korean queries.** All 15 Korean questions were answered correctly in both repetitions, citing Korean sources such as `yna.co.kr`†. Lab 03 includes Korean queries as a set of their own.
- **Fee per search is most of the bill on a cheap model.** On `claude-haiku-5-5` the search fee was 92% of cost per question; on a $1-per-million-token model it was 60%. That makes `lite` against `auto` (lab 02) the comparison with the most money in it.
- **Log what the response already carries.** `requestId`, `costDollars`, `searchTime` and `resolvedSearchType` in the body, `x-exa-queue-ms` in the headers. Summed over 738 searches, `costDollars.total` matched the cost computed independently to the cent, so it is the cost record here.
- **Latency from Seoul.** The HTTP call itself averaged 1,150 ms (p95 1,898 ms) from Seoul. The docs' ~1 s assumes cached content; the labs measure from the same place and say so.
- **`excludeDomains` is not a leak guarantee.** Blocking the answer files' domains still let a mirror through on 2 questions. When a lab uses public benchmark questions, it checks the cited URLs.

### Labs

| Lab | Covers | Source page |
|---|---|---|
| 01 First search | `auto` + `highlights`, reading `costDollars` and timing fields | [Search API](https://exa.ai/docs/search/quickstart.md) |
| 02 Lite against auto | Same queries on both: cost, latency, missing results, rejected parameters | [Lite](https://exa.ai/docs/search/quickstart.md#lite) |
| 03 Writing queries and filters | Natural-language and Korean queries, domains, published dates, user location | [Search reference](https://exa.ai/docs/reference/search.md) |
| 04 Highlights, text, summary | Characters and tokens each returns for the same results | [Highlights](https://exa.ai/docs/search/highlights.md) |
| 05 Deep Search | `deep-lite` and `deep` with `outputSchema`; what synthesis adds in time | [Deep Search](https://exa.ai/docs/search/deep-search.md) |
| 06 Snapshot | Pinning results to a page version at a past datetime | [Exa Snapshot](https://exa.ai/docs/search/snapshot.md) |
| 07 Decisions | Typed answers about the retrieved results | [Exa Decisions](https://exa.ai/docs/search/decisions.md) |
| 08 Answer | `/answer` against search + your own model call | [Answer](https://exa.ai/docs/reference/answer.md) |

### Cost

At list prices, 100 `auto` searches are $0.70, 100 `lite` searches $0.40 and 100 `deep` searches $1.20. The whole track is planned at under $2 of the $10 monthly free credit; each lab records the `costDollars` total it actually used.

### Not covered

Comparing Exa with other engines — that was the benchmark's question, and the labs here take its result as given. Data-specific search (news, papers, companies, code) gets a lab only after the general ones run.

</div>

<div class="lang" data-lang="ko" markdown="1">

## 한국어

<div class="warn" markdown="1">
**상태: 계획, 미실행.** API 관련 사실은 2026-12-14 에 읽은 Exa 문서에서 왔습니다. 설계 포인트는 2026-12-13 의 [Langfuse 검색 벤치마크](https://clickhouse.litkhai.dev/articles/langfuse/langfuse-search-engine-bench/)를 참고했습니다.
</div>

`POST /search` 는 자연어 쿼리를 받아 순위가 매겨진 결과를 돌려주고, `contents` 로 요청하면 페이지 본문도 붙여 줍니다([Search API](https://exa.ai/docs/search/quickstart.md)). 다른 모든 트랙의 바탕입니다.

<div class="query" markdown="0">
  <div class="query-in">recent techniques for improving retrieval in RAG systems <span class="query-mode">type: auto</span></div>
  <ol>
    <li><span>From Association to Causation: Improving Retrieval Precision of RAG…</span><span>arxiv.org</span></li>
    <li><span>Four retrieval techniques to improve RAG you need to know</span><span>thoughtworks.com</span></li>
  </ol>
  <div class="query-note">Exa 문서의 예시 응답 모양. searchTime 1324.3 ms, costDollars.total 0.007.</div>
</div>

### 핵심 개념

| `type` | 이럴 때 | 지연 (문서) | 1,000건당 요금 |
|---|---|---|---|
| `lite` | 비용·지연이 가장 중요할 때, 캐시된 본문만 | ~200 ms | $4 |
| `auto` | 품질과 속도의 기본 균형 | ~1 s | $7 |
| `deep-lite` | 가벼운 조사와 종합 | ~4 s | $12 |
| `deep` | 여러 단계 검색, 더 강한 종합 | 4–15 s | $12 |

- **결과 수.** 기본 요금에 10개까지 포함되고, 넘는 결과는 1,000개당 $1 입니다. `numResults` 는 최대 100, 페이지네이션은 없습니다.
- **본문.** `highlights` 는 결과마다 관련도에 맞춘 크기의 발췌, `text` 는 `maxCharacters` 로 자르는 페이지 본문, `summary` 는 1,000페이지당 $1 이 더 붙습니다.
- **`lite` 는 더 엄격합니다.** 실시간으로 가져오지 않고, 본문을 요청하면 캐시가 없는 결과는 빠지며, `outputSchema`·`summary`·`maxAgeHours` 등은 무시하지 않고 `400 INVALID_REQUEST_BODY` 로 거부합니다.
- **Answer.** `POST /answer` 는 검색을 돌리고 LLM 이 직접 답이나 인용 붙은 요약을 쓰게 합니다. 1,000건당 $5 ([Answer](https://exa.ai/docs/reference/answer.md)).

### 설계 포인트

벤치마크의 Exa 구성에서 이미 정리된 것들입니다. 여기 실습은 여기서 출발합니다. † 표시는 실행 원자료(Exa 실행 720건, 실습의 `results/raw/`, 비공개)를 [`reference/search-bench/exa_view.py`](https://github.com/litkhai/notes-on-exa/blob/main/reference/search-bench/exa_view.py)로 집계한 값입니다.

- **text 보다 highlights 먼저.** 하이라이트는 결과당 중앙값 597자(p90 2,056자)†, 결과 5개 검색 한 번에 약 3,900자였고, 스니펫 엔진의 설명은 134자†였습니다. 결과당 4,000자로 자른 본문은 실행당 16,431자로 하이라이트(4,119자)†의 4배였고, 모델 입력 토큰을 두 배로 늘리고(질문당 4,870 → 10,911) p50 을 0.6초 늘렸지만† 정확도는 오르지 않았습니다. 실습 04 는 highlights 를 기본으로, text 를 예외로 다룹니다.
- **검색은 대개 한 번이면 됩니다.** Exa 실행 720건 중 698건(97%)이 검색 한 번 뒤에 답했고†, 스니펫 엔진은 두 번째 검색이 더 잦았습니다(한 번에 끝난 비율 89%)†. 실습 01 은 비용과 함께 질문당 검색 수를 기록합니다.
- **Exa 가 앞서는 곳.** 같은 루프에서 스니펫 엔진과 비교했을 때 차이는 스니펫에 잘 안 나오는 롱테일 숫자와 날짜에서 났습니다. 실습 질문도 그런 종류로 고르고, 어느 엔진이나 맞히는 일반 질문은 쓰지 않습니다.
- **그래도 틀리는 곳.** Exa 는 360문항 중 8문항을 놓쳤습니다†. 그중 절반은 사실을 못 찾아서가 아니라 서로 다른 출처 사이에서 답을 얼버무려 부분 점수를 받은 경우였습니다(전시 화랑, 주빈, 표본 채취 연도와 논문 연도). 엇갈리는 출처는 실습 05(Deep Search)와 07(Decisions)에 맡기는 사례입니다.
- **한국어 쿼리.** 한국어 질문 15개를 두 회차 모두 맞혔고, `yna.co.kr` 같은 한국어 출처를 인용했습니다†. 실습 03 은 한국어 쿼리를 별도 묶음으로 둡니다.
- **싼 모델에서는 검색 요금이 비용의 대부분.** `claude-haiku-5-5` 에서 검색 요금은 질문당 비용의 92%, 100만 토큰당 $1 모델에서는 60% 였습니다. 그래서 돈이 가장 많이 걸린 비교는 `lite` 대 `auto`(실습 02)입니다.
- **응답에 이미 있는 것을 기록.** 본문의 `requestId`·`costDollars`·`searchTime`·`resolvedSearchType`, 헤더의 `x-exa-queue-ms`. 검색 738건의 `costDollars.total` 합계가 따로 계산한 비용과 센트 단위까지 같았으므로, 여기서도 이 값을 비용 기록으로 씁니다.
- **서울에서의 지연.** HTTP 호출 자체가 서울에서 평균 1,150 ms(p95 1,898 ms)였습니다. 문서의 ~1 s 는 캐시된 본문을 전제로 하므로, 실습은 같은 곳에서 재고 그 사실을 적습니다.
- **`excludeDomains` 가 유출을 막아 주지는 않습니다.** 정답 파일 도메인을 막아도 미러 사이트가 2문항에서 걸러지지 않았습니다. 공개 벤치마크 질문을 쓰는 실습은 인용 URL 을 확인합니다.

### 실습

| 실습 | 다루는 것 | 출처 페이지 |
|---|---|---|
| 01 첫 검색 | `auto` + `highlights`, `costDollars` 와 시간 필드 읽기 | [Search API](https://exa.ai/docs/search/quickstart.md) |
| 02 Lite 대 auto | 같은 쿼리로 비용, 지연, 빠지는 결과, 거부되는 파라미터 | [Lite](https://exa.ai/docs/search/quickstart.md#lite) |
| 03 쿼리 쓰기와 필터 | 자연어·한국어 쿼리, 도메인, 게시일, 사용자 위치 | [Search reference](https://exa.ai/docs/reference/search.md) |
| 04 Highlights, text, summary | 같은 결과에서 각각 돌려주는 글자 수와 토큰 | [Highlights](https://exa.ai/docs/search/highlights.md) |
| 05 Deep Search | `outputSchema` 를 쓴 `deep-lite` 와 `deep`, 종합이 더하는 시간 | [Deep Search](https://exa.ai/docs/search/deep-search.md) |
| 06 Snapshot | 과거 시점의 페이지 버전에 결과 고정 | [Exa Snapshot](https://exa.ai/docs/search/snapshot.md) |
| 07 Decisions | 가져온 결과에 대한 타입 있는 답 | [Exa Decisions](https://exa.ai/docs/search/decisions.md) |
| 08 Answer | `/answer` 대 검색 + 직접 모델 호출 | [Answer](https://exa.ai/docs/reference/answer.md) |

### 비용

정가 기준으로 `auto` 100건은 $0.70, `lite` 100건은 $0.40, `deep` 100건은 $1.20 입니다. 트랙 전체를 월 $10 무료 크레딧 중 $2 아래로 잡았고, 각 실습은 실제로 쓴 `costDollars` 합계를 기록합니다.

### 다루지 않는 것

Exa 와 다른 엔진의 비교. 그것은 벤치마크가 다룬 질문이고, 여기서는 그 결과를 전제로 합니다. 데이터별 검색(뉴스, 논문, 기업, 코드)은 일반 실습을 돌린 다음에 실습을 붙입니다.

</div>

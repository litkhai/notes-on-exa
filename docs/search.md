---
layout: default
title: Search
permalink: /search/
---

# Search

<div class="lang" data-lang="en" markdown="1">

## English

<div class="warn" markdown="1">
**Status: run 2026-12-14 and 15**

- 9 of 10 labs ran against the live API
- Lab 06 (Snapshot) refused by the free plan ([#7](https://github.com/litkhai/notes-on-exa/issues/7))
- API facts from the Exa docs, read 2026-12-14 (data pages 2026-12-15, `deep` latency and Snapshot plans 2026-12-24)
- Design notes draw on the [Langfuse search benchmark]({{ '/benchmark/' | relative_url }}) of 2026-12-13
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
| `deep` | Multi-step search, stronger synthesis | 3–12 s | $12 |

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
| 09 Data-specific search | The docs' example queries for news, code, companies, filings and papers, with and without `category`; the entities that come back | [News](https://exa.ai/docs/search/data/news.md), [Research](https://exa.ai/docs/search/data/research.md) and the other data pages |
| 10 People search | One public figure who has died (Dennis Ritchie, creator of C), with and without `category: people`, by name, and an unsupported filter | [Companies & People](https://exa.ai/docs/search/data/companies-people.md) |

### Results

Run 2026-12-14 from Seoul on the Starter plan, Python standard library over HTTPS (no SDK). Records: [`search/results/`](https://github.com/litkhai/notes-on-exa/tree/main/search/results), script [`search/labs.py`](https://github.com/litkhai/notes-on-exa/tree/main/search/labs.py).

<figure class="shot"><img src="{{ '/assets/shots/run-search.png' | relative_url }}" alt="Terminal capture of the Search lab runs: status, latency and cost of each call"><figcaption>Billed calls of the track as recorded in <code>results/ledger.csv</code>, drawn by <code>scripts/render-shots.py</code>. Polling calls are left out.</figcaption></figure>

| Lab | What came back |
|---|---|
| 01 First search | Three `auto` searches, 5 results with highlights: $0.007 each. `searchTime` 718–1,506 ms, 1,049–1,684 ms at the client. The body had `requestId`, `results`, `costDollars`, `searchTime` and `resolvedSearchType`, which came back empty |
| 02 Lite against auto | Ten queries on each. `lite`: p50 450 ms at the client, `searchTime` p50 145 ms, $0.004. `auto`: p50 951 ms, `searchTime` 731 ms, $0.007. The top 5 URLs overlapped 4.4 of 5 on average. `summary`, `maxAgeHours` and `outputSchema` on `lite` each returned `400 INVALID_REQUEST_BODY` (*Not supported with type "lite"*), not billed |
| 03 Queries and filters | A Korean query on MergeTree returned ClickHouse's own docs and Korean write-ups; a Korean news query returned `yna.co.kr` and a ministry page dated December 2026. `includeDomains` held to `clickhouse.com`; `startPublishedDate: 2026-10-01` returned pages dated 2026-10-07 to 2026-12-10; `category: news` returned five articles of the same day. `userLocation: KR` gave no visibly Korea-specific results for a generic query |
| 04 Highlights, text, summary | Per search of 5 results, mean of 3 queries: highlights 12,920 characters (about 3,200 tokens at 4 per token), full text 133,650, text capped at `maxCharacters: 10000` 40,004, summary 2,827. Summary took 4.2 s against under 0.5 s for the others and cost $0.012 instead of $0.007 |
| 05 Deep Search | One question on three types: `auto` 1.5 s $0.007; `deep-lite` 3.2 s $0.012; `deep` 7.3 s $0.012. Both deep types filled the 5-vendor `outputSchema` with 20 grounding entries, and named different vendors (only Apache Doris is in both lists) |
| 06 Snapshot | `403 SNAPSHOT_NOT_ON_PLAN`: the free plan does not include it. Not billed. Exa made Snapshot generally available on 2026-12-22 for the Developer, Growth and Enterprise plans, with 8 months of history on the first two; the free plan is still refused ([Snapshot docs](https://exa.ai/docs/search/snapshot.md), read 2026-12-24) |
| 07 Decisions | Three companies, $0.007 each, the same as a plain search. Langfuse: `acquired` with probability 1.0; Vercel and Exa: `operating`. "Open source" (`noul`): Langfuse 1.0, Vercel 0.72, Exa 0.215 |
| 08 Answer | Three questions, 1.1–1.4 s, $0.005 each, citing official sources (`postgresql.org`, `valkey.io`, `minimumwage.go.kr`). The Korean question was answered in Korean. Answers are recorded as returned, not checked here |
| 09 Data-specific search | Run 2026-12-15. Six example queries from the docs' data pages, each as written and, where the spec has a category for it, again with `category`. Without a category the queries already reached the right kind of source: Stripe's docs, crates.io and GitHub for code; SEC filing sites for 10-K risk factors; NeurIPS and ACL pages for papers. The category changed little for news (4 of 5 URLs the same) and a lot elsewhere: `financial report` returned only `sec.gov` pages, none of the plain results; `company` returned company homepages with a `company` entity on all 5 (2 without); `publication` returned DOI pages with a `publication` entity on 4 (2 without). A company entity carries headquarters, founding year, workforce, web traffic and financials; a publication entity carries authors, DOI, citation and reference counts. `category: company` with `startPublishedDate` returned `400 INVALID_REQUEST_BODY` (*These categories use dedicated indices that only support semantic search*), not billed, as the spec says. Every search cost $0.007, with or without a category |
| 10 People search | Run 2026-12-15, about one public figure who has died: Dennis Ritchie (1941–2011), creator of C. Without a category, *creator of the C programming language* returned four pages about him (Computer History Museum, the ACM Turing Award, Lemelson-MIT, the NAE) and a Wikipedia page. With `category: people` the same query returned five profiles, each with a `person` entity (name, location, work and education history, research): his Wikipedia page first, then two LinkedIn profiles, a Princeton CS page and an exa.ai page. His name with `category: people` returned his Wikipedia page and a LinkedIn profile of someone else with the same name: a name match is not the person. The site names only results about him; the rest keep their domain. `excludeDomains` with `people` returned `400 INVALID_REQUEST_BODY`, not billed, as the spec says. Each search $0.007 |

- **Highlights were larger than in the benchmark.** With default settings a result's highlights came to about 2,600 characters, against the benchmark's median of 597†. The cause is not established here; lab 04's sizes are the ones to plan context with.
- **A dropped connection is still billed.** Lab 09's first attempt ended in a connection reset before any response came back. Request history showed the request processed (200) and billed $0.007; the ledger records only responses, so that row was added by hand from the dashboard. The same happened to a playground search that showed *Failed to fetch*.
- **Latency from Seoul.** `auto` at p50 951 ms at the client, close to the docs' ~1 s; `lite` at 450 ms, against the docs' ~200 ms, most of the difference being the round trip (its `searchTime` was 145 ms).

### In the dashboard

Screens of [dashboard.exa.ai](https://dashboard.exa.ai) taken 2026-12-15 on the account that ran the labs. The searches here ran in the playground and are billed like API calls ($0.027 for five, in the ledger under `dashboard`).

- **Search playground.** A slider picks the type — Lite ~200 ms, Auto ~1 s, Deep 4–18 s, and Agent at 2–5 min, which hands the query to Exa Agent. The query from the docs example returned 10 results in 0.85 s, each with highlights and, for a paper, an extracted *publication* entity.
- **Outputs** holds the `contents` options: number of results (max 100), highlights with a character cap and a guiding query, structured outputs, Decisions and full page text. *Content freshness* and *Advanced search filters* hold the rest.
- **Code** writes the request as SDK code that matches the settings; with the defaults it is `exa.search(query, num_results=10, type="auto", contents={"highlights": True})`.
- **Answer playground.** The question from Integrations lab 02 came back in 1.5 s with 8192, citing ClickHouse's docs. Toggles for text, streaming, a system prompt and an output schema; a banner points to `/chat/completions` ([Integrations]({{ '/integrations/' | relative_url }}) lab 05).

<figure class="shot"><img src="{{ '/assets/shots/dashboard-search.png' | relative_url }}" alt="Search playground: query about retrieval in RAG systems, type slider at Auto, ten results with highlights and an extracted publication entity, response 0.850 s"><figcaption>Search playground, Auto, 10 results in 0.85 s. Name, email, team ID, key and balance hidden.</figcaption></figure>

<figure class="shot"><img src="{{ '/assets/shots/dashboard-search-outputs.png' | relative_url }}" alt="Search playground with the Outputs panel open: number of results 10 (max 100), highlights on with max characters and guiding query, structured outputs, Decisions, full webpage text"><figcaption>The Outputs panel: what `contents` and `outputSchema` look like as switches.</figcaption></figure>

<figure class="shot"><img src="{{ '/assets/shots/dashboard-search-code.png' | relative_url }}" alt="Search playground Code tab: pip install exa-py and a Python call to exa.search with num_results 10, type auto and highlights"><figcaption>The Code tab, Python with exa-py, for the same settings.</figcaption></figure>

<figure class="shot"><img src="{{ '/assets/shots/dashboard-answer.png' | relative_url }}" alt="Answer playground: question about the default index_granularity in ClickHouse MergeTree, answer 8192 with numbered citations to ClickHouse documentation, response 1.519 s"><figcaption>Answer playground: a cited answer in 1.5 s.</figcaption></figure>

- **Category in the playground.** *Advanced search filters → Result category* offers Company, Publication, News Article, GitHub, Personal Site, People and Financial Report. GitHub is not in the spec's list, which takes other strings as hints. With Publication, lab 09's research query returned papers with authors, date, citations and references shown as a *Publication* entity.
- **Request history** lists lab 09 call by call, the 400 included, and the billed first attempt that never returned.

<figure class="shot"><img src="{{ '/assets/shots/dashboard-search-category.png' | relative_url }}" alt="Search playground, Advanced search filters open, Result category menu listing None, Company, Publication, News Article, GitHub, Personal Site, People, Financial Report"><figcaption>Result category in the playground. GitHub is a playground option the spec does not list.</figcaption></figure>

<figure class="shot"><img src="{{ '/assets/shots/dashboard-search-publication.png' | relative_url }}" alt="Search playground with Result category Publication: query about RAG evaluation benchmarks, ten results, first a 2024 AAAI paper with a Publication entity showing title, published date, language, citations 454, references 43, authors"><figcaption>Lab 09's research query with Publication: the entity under each result.</figcaption></figure>

<figure class="shot"><img src="{{ '/assets/shots/dashboard-requests-lab09.png' | relative_url }}" alt="Request History, last hour: lab 09's searches at $0.0070 each, the company plus startPublishedDate request with status 400 and no cost, and two playground searches"><figcaption>Request history for lab 09. The 400 has no cost.</figcaption></figure>

<figure class="shot"><img src="{{ '/assets/shots/dashboard-requests-people.png' | relative_url }}" alt="Request History, Search tab: two Dennis Ritchie searches (one 400 with no cost, one $0.0070) and two creator of the C programming language searches at $0.0070, above three PostgreSQL documentation searches from Contents lab 07"><figcaption>Lab 10 in request history: the 400 for <code>excludeDomains</code> with <code>people</code> has no cost.</figcaption></figure>

### Cost

The track used $0.458 by summed `costDollars` (66 billed calls, one of them lab 09's first attempt, read from the dashboard). Rejected calls (lab 02's three, lab 06, the 400s of labs 09 and 10) were not billed. At list prices, 100 `auto` searches are $0.70, 100 `lite` searches $0.40 and 100 `deep` searches $1.20.

### Not covered

Comparing Exa with other engines — that was the benchmark's question, and the labs here take its result as given. People search beyond one public figure: its results are mostly profiles of private individuals, which this site does not publish, so lab 10 searched only for Dennis Ritchie.

</div>

<div class="lang" data-lang="ko" markdown="1">

## 한국어

<div class="warn" markdown="1">
**상태: 2026-12-14, 15 실행**

- 실습 10개 중 9개를 실제 API 로 실행
- 실습 06(Snapshot)은 무료 플랜이 거절([#7](https://github.com/litkhai/notes-on-exa/issues/7))
- API 사실은 Exa 문서(2026-12-14 확인, 데이터 페이지는 2026-12-15, `deep` 응답 시간과 Snapshot 플랜은 2026-12-24)에서
- 설계 포인트는 2026-12-13 의 [Langfuse 검색 벤치마크]({{ '/benchmark/' | relative_url }}) 참고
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
| `deep` | 여러 단계 검색, 더 강한 종합 | 3–12 s | $12 |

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
| 09 데이터별 검색 | 뉴스, 코드, 기업, 공시, 논문에 대한 문서 예제 질의를 `category` 없이와 있이. 함께 오는 엔티티 | [News](https://exa.ai/docs/search/data/news.md), [Research](https://exa.ai/docs/search/data/research.md) 등 데이터 페이지 |
| 10 사람 검색 | 고인이 된 공인 한 명(C 를 만든 Dennis Ritchie)에 대해 `category: people` 없이와 있이, 이름 검색, 지원하지 않는 필터 | [Companies & People](https://exa.ai/docs/search/data/companies-people.md) |

### 결과

2026-12-14 서울에서 Starter 플랜으로 실행, Python 표준 라이브러리로 HTTPS 호출(SDK 미사용). 기록: [`search/results/`](https://github.com/litkhai/notes-on-exa/tree/main/search/results), 스크립트 [`search/labs.py`](https://github.com/litkhai/notes-on-exa/tree/main/search/labs.py).

<figure class="shot"><img src="{{ '/assets/shots/run-search.png' | relative_url }}" alt="Search 실습 실행 화면: 호출별 상태, 지연, 비용"><figcaption><code>results/ledger.csv</code> 에 기록된 이 트랙의 과금 호출을 <code>scripts/render-shots.py</code> 로 그린 것. 폴링 호출은 뺐습니다.</figcaption></figure>

| 실습 | 결과 |
|---|---|
| 01 첫 검색 | `auto` 검색 3회, highlights 포함 결과 5개: 회당 $0.007. `searchTime` 718–1,506 ms, 클라이언트 기준 1,049–1,684 ms. 응답 본문에는 `requestId`, `results`, `costDollars`, `searchTime`, `resolvedSearchType` 이 있었고 `resolvedSearchType` 은 비어 있었습니다 |
| 02 Lite 대 auto | 질의 10개씩. `lite`: 클라이언트 p50 450 ms, `searchTime` p50 145 ms, $0.004. `auto`: p50 951 ms, `searchTime` 731 ms, $0.007. 상위 5개 URL 은 평균 5개 중 4.4개가 겹쳤습니다. `lite` 에 `summary`, `maxAgeHours`, `outputSchema` 를 넣으면 각각 `400 INVALID_REQUEST_BODY`(*Not supported with type "lite"*)가 왔고 과금되지 않았습니다 |
| 03 질의와 필터 | MergeTree 한국어 질의는 ClickHouse 공식 문서와 한국어 글을, 한국어 뉴스 질의는 `yna.co.kr` 와 2026년 12월자 정부 부처 페이지를 돌려줬습니다. `includeDomains` 는 `clickhouse.com` 만 지켰고, `startPublishedDate: 2026-10-01` 은 2026-10-07 ~ 2026-12-10 날짜의 페이지를, `category: news` 는 같은 날 기사 다섯 개를 돌려줬습니다. 일반 질의에 `userLocation: KR` 을 줘도 눈에 띄게 한국에 맞춘 결과는 없었습니다 |
| 04 Highlights, text, summary | 결과 5개짜리 검색 한 번당, 질의 3개 평균: highlights 12,920자(토큰당 4자로 약 3,200 토큰), 전체 text 133,650자, `maxCharacters: 10000` 으로 자른 text 40,004자, summary 2,827자. summary 는 4.2초로 나머지(0.5초 미만)보다 오래 걸렸고 $0.007 대신 $0.012 였습니다 |
| 05 Deep Search | 같은 질문을 세 타입으로: `auto` 1.5초 $0.007, `deep-lite` 3.2초 $0.012, `deep` 7.3초 $0.012. 두 deep 타입 모두 5개 벤더 `outputSchema` 를 채우고 grounding 20개를 붙였지만, 고른 벤더가 달랐습니다(두 목록에 모두 있는 것은 Apache Doris 뿐) |
| 06 Snapshot | `403 SNAPSHOT_NOT_ON_PLAN`: 무료 플랜에는 포함되지 않습니다. 과금 없음. Exa 는 2026-12-22 에 Snapshot 을 Developer, Growth, Enterprise 플랜에 정식 공개했고 앞의 두 플랜은 8개월 치를 볼 수 있습니다. 무료 플랜은 여전히 거절됩니다([Snapshot 문서](https://exa.ai/docs/search/snapshot.md), 2026-12-24 확인) |
| 07 Decisions | 회사 3곳, 회당 $0.007 로 일반 검색과 같았습니다. Langfuse 는 확률 1.0 으로 `acquired`, Vercel 과 Exa 는 `operating`. "오픈 소스인가"(`noul`)는 Langfuse 1.0, Vercel 0.72, Exa 0.215 |
| 08 Answer | 질문 3개, 1.1–1.4초, 회당 $0.005, 공식 출처(`postgresql.org`, `valkey.io`, `minimumwage.go.kr`)를 인용했습니다. 한국어 질문에는 한국어로 답했습니다. 답은 받은 그대로 기록했고 여기서 검증하지 않았습니다 |
| 09 데이터별 검색 | 2026-12-15 실행. 문서 데이터 페이지의 예제 질의 6개를 그대로 한 번, spec 에 맞는 category 가 있으면 `category` 를 붙여 한 번 더 돌렸습니다. category 없이도 질의가 이미 맞는 종류의 출처에 닿았습니다. 코드는 Stripe 문서, crates.io, GitHub, 10-K 위험 요인은 SEC 공시 사이트, 논문은 NeurIPS 와 ACL 페이지. 뉴스는 category 를 붙여도 거의 같았고(URL 5개 중 4개 동일), 나머지는 크게 달라졌습니다. `financial report` 는 `sec.gov` 페이지만 돌려줬고 일반 결과와 겹친 것은 없었습니다. `company` 는 회사 홈페이지를 돌려주며 5개 모두에 `company` 엔티티가 붙었고(없을 때 2개), `publication` 은 DOI 페이지를 돌려주며 4개에 `publication` 엔티티가 붙었습니다(없을 때 2개). 회사 엔티티에는 본사, 설립 연도, 인력, 웹 트래픽, 재무가, 논문 엔티티에는 저자, DOI, 인용 수, 참고문헌 수가 들어 있습니다. `category: company` 에 `startPublishedDate` 를 붙이니 spec 대로 `400 INVALID_REQUEST_BODY`(*These categories use dedicated indices that only support semantic search*)였고 과금되지 않았습니다. 검색은 category 유무와 관계없이 모두 $0.007 |
| 10 사람 검색 | 2026-12-15 실행. 고인이 된 공인 한 명, C 를 만든 Dennis Ritchie(1941–2011)에 대해서만 했습니다. category 없이 *creator of the C programming language* 는 그에 대한 페이지 4개(Computer History Museum, ACM 튜링상, Lemelson-MIT, NAE)와 Wikipedia 페이지 1개를 돌려줬습니다. 같은 질의에 `category: people` 를 붙이면 프로필 5개가 왔고, 모두 `person` 엔티티(이름, 위치, 경력, 학력, 연구)가 붙었습니다. 첫째가 그의 Wikipedia 페이지, 이어서 LinkedIn 프로필 2개, Princeton CS 페이지, exa.ai 페이지입니다. 이름으로 `category: people` 검색을 하면 그의 Wikipedia 페이지와 함께 이름만 같은 다른 사람의 LinkedIn 프로필이 나왔습니다. 이름이 같다고 같은 사람은 아닙니다. 사이트에는 그에 대한 결과만 이름을 싣고, 나머지는 도메인만 남깁니다. `people` 에 `excludeDomains` 를 붙이면 spec 대로 `400 INVALID_REQUEST_BODY` 였고 과금되지 않았습니다. 검색은 회당 $0.007 |

- **highlights 가 벤치마크보다 컸습니다.** 기본 설정에서 결과 하나의 highlights 가 약 2,600자로, 벤치마크 중앙값 597자†보다 컸습니다. 원인은 여기서 확인하지 못했고, 컨텍스트 계획에는 실습 04 의 크기를 씁니다.
- **끊긴 연결도 과금됩니다.** 실습 09 의 첫 시도는 응답이 오기 전에 연결이 끊겼습니다. 요청 기록에는 처리됨(200), $0.007 로 남아 있었고, 장부는 응답만 기록하므로 이 행은 대시보드를 보고 직접 넣었습니다. 놀이터에서 *Failed to fetch* 가 뜬 검색도 똑같이 과금됐습니다.
- **서울에서 잰 지연.** `auto` 는 클라이언트 p50 951 ms 로 문서의 ~1초와 비슷했고, `lite` 는 450 ms 로 문서의 ~200 ms 보다 길었는데 차이 대부분은 왕복 시간입니다(`searchTime` 145 ms).

### 대시보드에서

실습을 실행한 계정으로 2026-12-15 에 찍은 [dashboard.exa.ai](https://dashboard.exa.ai) 화면입니다. 여기 검색은 놀이터에서 돌렸고 API 호출과 똑같이 과금됩니다(다섯 번에 $0.027, 장부의 `dashboard` 항목).

- **Search 놀이터.** 슬라이더로 유형을 고릅니다. Lite 약 200 ms, Auto 약 1초, Deep 4–18초, 그리고 2–5분인 Agent 는 질의를 Exa Agent 로 넘깁니다. 문서 예제의 질의로 0.85초에 결과 10개가 왔고, 결과마다 하이라이트가, 논문에는 *publication* 엔티티가 붙었습니다.
- **Outputs** 에 `contents` 옵션이 모여 있습니다. 결과 수(최대 100), 글자 수 상한과 안내 질의가 있는 하이라이트, 구조화 출력, Decisions, 전체 본문. 나머지는 *Content freshness* 와 *Advanced search filters* 에 있습니다.
- **Code** 는 지금 설정과 같은 SDK 코드를 써 줍니다. 기본값이면 `exa.search(query, num_results=10, type="auto", contents={"highlights": True})` 입니다.
- **Answer 놀이터.** Integrations 실습 02 의 질문에 1.5초 만에 8192 라고 답했고, ClickHouse 문서를 인용했습니다. 텍스트, 스트리밍, 시스템 프롬프트, 출력 스키마 토글이 있고, `/chat/completions` 로 쓰는 법을 안내하는 배너가 있습니다([Integrations]({{ '/integrations/' | relative_url }}) 실습 05).

<figure class="shot"><img src="{{ '/assets/shots/dashboard-search.png' | relative_url }}" alt="Search 놀이터: RAG 검색 개선 질의, 유형 슬라이더 Auto, 하이라이트와 publication 엔티티가 붙은 결과 10개, 응답 0.850초"><figcaption>Search 놀이터, Auto, 0.85초에 결과 10개. 이름, 이메일, 팀 ID, 키, 잔액은 가렸습니다.</figcaption></figure>

<figure class="shot"><img src="{{ '/assets/shots/dashboard-search-outputs.png' | relative_url }}" alt="Outputs 패널을 연 Search 놀이터: 결과 수 10(최대 100), 글자 수 상한과 안내 질의가 있는 하이라이트, 구조화 출력, Decisions, 전체 본문"><figcaption>Outputs 패널: `contents` 와 `outputSchema` 가 스위치로 보이는 모습.</figcaption></figure>

<figure class="shot"><img src="{{ '/assets/shots/dashboard-search-code.png' | relative_url }}" alt="Search 놀이터 Code 탭: pip install exa-py 와 num_results 10, type auto, highlights 로 exa.search 를 부르는 Python 코드"><figcaption>같은 설정의 Code 탭(exa-py, Python).</figcaption></figure>

<figure class="shot"><img src="{{ '/assets/shots/dashboard-answer.png' | relative_url }}" alt="Answer 놀이터: ClickHouse MergeTree 기본 index_granularity 질문, ClickHouse 문서를 번호로 인용한 답 8192, 응답 1.519초"><figcaption>Answer 놀이터: 1.5초 만에 온 인용 답변.</figcaption></figure>

- **놀이터의 category.** *Advanced search filters → Result category* 에 Company, Publication, News Article, GitHub, Personal Site, People, Financial Report 가 있습니다. GitHub 은 spec 목록에 없고, spec 은 다른 문자열을 힌트로 받는다고 적고 있습니다. Publication 으로 실습 09 의 논문 질의를 돌리면 저자, 날짜, 인용, 참고문헌이 *Publication* 엔티티로 나옵니다.
- **요청 기록**에 실습 09 의 호출이 400 까지 하나하나 남아 있고, 응답 없이 끝난 첫 시도도 과금된 채 있습니다.

<figure class="shot"><img src="{{ '/assets/shots/dashboard-search-category.png' | relative_url }}" alt="Advanced search filters 를 연 Search 놀이터: Result category 메뉴에 None, Company, Publication, News Article, GitHub, Personal Site, People, Financial Report"><figcaption>놀이터의 Result category. GitHub 은 spec 에 없는 놀이터 옵션입니다.</figcaption></figure>

<figure class="shot"><img src="{{ '/assets/shots/dashboard-search-publication.png' | relative_url }}" alt="Result category 가 Publication 인 Search 놀이터: RAG 평가 벤치마크 질의, 결과 10개, 첫 결과는 2024년 AAAI 논문으로 제목, 발행일, 언어, 인용 454, 참고문헌 43, 저자가 있는 Publication 엔티티"><figcaption>Publication 으로 돌린 실습 09 의 논문 질의: 결과마다 붙는 엔티티.</figcaption></figure>

<figure class="shot"><img src="{{ '/assets/shots/dashboard-requests-lab09.png' | relative_url }}" alt="요청 기록, 최근 1시간: 회당 $0.0070 인 실습 09 의 검색, 비용 없이 상태 400 인 company + startPublishedDate 요청, 놀이터 검색 2회"><figcaption>실습 09 의 요청 기록. 400 은 비용이 없습니다.</figcaption></figure>

<figure class="shot"><img src="{{ '/assets/shots/dashboard-requests-people.png' | relative_url }}" alt="요청 기록 Search 탭: Dennis Ritchie 검색 2회(비용 없는 400 하나, $0.0070 하나), creator of the C programming language 검색 2회 $0.0070, 그 아래 Contents 실습 07 의 PostgreSQL documentation 검색 3회"><figcaption>요청 기록의 실습 10: <code>people</code> 에 <code>excludeDomains</code> 를 붙인 400 은 비용이 없습니다.</figcaption></figure>

### 비용

이 트랙은 `costDollars` 합계로 $0.458 을 썼습니다(과금 호출 66회, 그중 하나는 대시보드에서 읽은 실습 09 의 첫 시도). 거절된 호출(실습 02 의 3회, 실습 06, 실습 09 와 10 의 400)은 과금되지 않았습니다. 정가로 `auto` 100회는 $0.70, `lite` 100회는 $0.40, `deep` 100회는 $1.20 입니다.

### 다루지 않는 것

Exa 와 다른 엔진의 비교. 그것은 벤치마크가 다룬 질문이고, 여기서는 그 결과를 전제로 합니다. 공인 한 명을 넘는 사람 검색. 결과가 대부분 개인의 프로필이라 이 사이트에는 싣지 않으므로, 실습 10 은 Dennis Ritchie 만 검색했습니다.

</div>

---
layout: default
title: Agent
permalink: /agent/
---

# Agent

<div class="lang" data-lang="en" markdown="1">

## English

<div class="warn" markdown="1">
**Status: run 2026-12-14; labs 07–09 on 2026-12-15, lab 10 on 2026-12-24**

- All 10 labs ran against the live API: 01–09 at fixed effort, 10 at `auto` with a $1 cap
- Lab 05 also ran the same task in a Claude loop
- API facts from the Exa docs, read 2026-12-14; Agent Browse read 2026-12-24
</div>

Exa Agent takes over the loop you would otherwise write yourself: many searches, page reads, verification against criteria, and assembling one structured result. It is asynchronous — you create a run and collect it later ([Exa Agent](https://exa.ai/docs/agent/quickstart.md)).

### Key concepts

- **A run.** `POST /agent/runs` with a `query`, an optional `outputSchema` (JSON Schema) and an `effort`. Runs can be fetched, listed, cancelled, stopped while keeping partial results, and their events replayed or streamed as server-sent events ([Agent API](https://exa.ai/docs/reference/agent-api/create-a-run.md)).
- **Output.** A natural-language answer, schema-validated JSON in `output.structured`, field-level grounding and a cost breakdown.
- **Follow-ups.** A run can continue from a previous one ("find 10 more").
- **Exa Connect.** Premium data partners (company databases, traffic estimates, market data and others) queried inside the same run, each billed per call ([Exa Connect](https://exa.ai/docs/agent/connect/overview.md)).
- **Browse.** `browse: true` lets a run open a cloud browser when search and page reads can't answer. It works only at `auto` and `ultra`; at a fixed effort the browser is left out without an error ([Agent Browse](https://exa.ai/docs/agent/browse.md)).

| `effort` | Price per run (docs) |
|---|---|
| `minimal` | $0.012 |
| `low` | $0.025 |
| `medium` | $0.10 |
| `high` | $0.50 |
| `xhigh` | $1.00 |
| `auto` (default) | Metered: $0.10 per ACU, $0.005 per search; capped at $5 a run |
| `ultra` | Metered at the same rates; capped at $20 a run |

### Design notes

- **When the loop is worth handing over.** In the [Langfuse search benchmark]({{ '/benchmark/' | relative_url }}), a short-answer question took about one Exa search and two model turns, at under a cent. A loop that small is cheaper written by hand. Agent earns its price on multi-hop work — find entities, then find facts about each — which is what the labs give it.
- **Fixed effort wherever it will do.** A metered `auto` run can spend up to $5, half the monthly free credit. Labs 01–09 use fixed levels from `minimal` to `high`, where the price is known before the run. Lab 10 needs `auto`, because `browse` works only there and at `ultra`; both its runs carry the lowest cap the API accepts, `budget.maxCostDollars: 1`.
- **Schema small, then grow.** `outputSchema` with `maxItems` keeps a list-building run bounded; the labs start at 5 items.
- **Record the breakdown, not just the total.** The cost breakdown in each run splits ACU, searches and enrichment; that split is what tells you which effort to choose.

### Labs

| Lab | Covers | Source page |
|---|---|---|
| 01 First run | `minimal` effort, an `outputSchema` of 5 items, polling to completion | [Exa Agent](https://exa.ai/docs/agent/quickstart.md) |
| 02 Effort ladder | The same task at `minimal`, `low`, `medium`: fields filled, grounding, time, cost | [Agent best practices](https://exa.ai/docs/agent/best-practices.md) |
| 03 Events | Streaming a run's events; what the agent did, in order | [List run events](https://exa.ai/docs/reference/agent-api/list-run-events.md) |
| 04 Follow-up and stop | Continuing a run; stopping one and keeping partial results | [Stop a run](https://exa.ai/docs/reference/agent-api/stop-a-run.md) |
| 05 Agent against your own loop | One multi-hop task done by Agent and by Search + Claude tool use | [Examples](https://exa.ai/docs/agent/examples.md) |
| 06 Graceful stop at `high` | `/stop` on the effort level that accepts it; what the stopped run keeps and costs | [Stop a run](https://exa.ai/docs/reference/agent-api/stop-a-run.md) |
| 07 Exa Connect with Polymarket | One `minimal` run with `dataSources: [{provider: polymarket}]`, a partner with no call charge: what it used and what it cost | [Polymarket](https://exa.ai/docs/agent/connect/polymarket.md) |
| 08 Exa Connect with Financial Datasets | The same with a partner billed per call ($0.01): one narrow earnings question, and whether the bill follows the call count | [Financial Datasets](https://exa.ai/docs/agent/connect/financialdatasets.md) |
| 09 Two partners in one run | Polymarket and Financial Datasets attached together, each asked for by name: does the run call both, and is the bill split | [Combining providers](https://exa.ai/docs/agent/connect/combining-providers.md) |
| 10 Browse, off and on | The same question about a JavaScript-only search page at `auto`, without and with `browse: true`, checked against the site's own API | [Agent Browse](https://exa.ai/docs/agent/browse.md) |

### Results

Run 2026-12-14 from Seoul on the Starter plan, Python standard library over HTTPS (no SDK); lab 05's Claude calls use the Anthropic Python SDK 2.20.0. Labs 07–09 ran 2026-12-15 the same way. Task for labs 01–02: five companies selling a web search API for AI agents, each with website and headquarters city, under a 5-item `outputSchema`. Records: [`agent/results/`](https://github.com/litkhai/notes-on-exa/tree/main/agent/results), script [`agent/labs.py`](https://github.com/litkhai/notes-on-exa/tree/main/agent/labs.py).

<figure class="shot"><img src="{{ '/assets/shots/run-agent.png' | relative_url }}" alt="Terminal capture of the Agent lab runs"><figcaption>Billed calls of the track as recorded in <code>results/ledger.csv</code>, drawn by <code>scripts/render-shots.py</code>. Polling calls are left out.</figcaption></figure>

| Effort | Wall time | Searches | ACU | Cost | Fields filled | Stop reason |
|---|---|---|---|---|---|---|
| `minimal` | 12.9 s | 3 | 0 | $0.012 | 15 / 15 | `schema_satisfied` |
| `low` | 12.9 s | 3 | 0.1 | $0.025 | 15 / 15 | `schema_satisfied` |
| `medium` | 55.7 s | 12 | 0.4 | $0.100 | 15 / 15 | `schema_satisfied` |

- **01 First run.** `minimal` finished in 8.7 s with every field filled; its $0.012 was all search, `agentCompute` 0. The flat price is already in the create response.
- **02 Effort ladder.** All three named Exa, Tavily and You.com; the rest differed. Linkup's headquarters came back as Paris from `minimal` and New York from `low` and `medium`. Higher effort bought more searches, not more filled fields, on a task this size.
- **03 Events.** The `medium` run's events, read back: 29, in order `created`, `started`, four `tool.code_started` / `code_finished` pairs, five `search_trace`, ten `source.added`, one `source.truncated`, `output_item.added`, `function_call_arguments.done`, `completed`. The spec's enum lists five event types; the API returned eleven.
- **04 Follow-up and stop.** A `low` run with `previousRunId` added founding years for the five companies of the earlier run in 21.4 s for $0.025. `POST /stop` on a `medium` run returned `400`: *Graceful stop is supported only for high, xhigh, and ultra effort runs*; the run finished and was billed $0.10. `POST /cancel` on a `minimal` run returned 200 and the run was still billed $0.012.
- **05 Agent against your own loop.** The lab 02 task given to `claude-opus-5-5` (effort `medium`, Anthropic Python SDK tool runner) with one Exa search tool: 3 model turns, 4 searches, 15.5 s, all 15 fields, for $0.028 of Exa search plus $0.089 of model tokens (18,543 in, 756 out), $0.117 in all. It named Exa, Tavily, Parallel Web Systems, Linkup and Brave. Its search queries already carried the city it expected ("Linkup … headquarters Paris"), so part of the answer came from the model's own knowledge, checked by search rather than found by it. Agent `minimal` did the same task for $0.012 in 12.9 s; `medium` for $0.10 in 55.7 s.
- **06 Graceful stop at `high`.** A `high` run stopped at about 20 s: `/stop` returned 200, and the run ended `completed` with `stopReason: stopped` at 28.9 s. By then it had made 60 searches and 2 ACU and had filled all 15 fields with 15 grounding entries. It was billed the full $0.50.
- **07 Exa Connect with Polymarket.** Run 2026-12-15 with the Polymarket page's own example: the market-implied odds of a Fed rate cut at the next FOMC meeting and how they moved over a month, under its three-field schema. The `minimal` run finished in 34.1 s with `schema_satisfied`. It answered with Polymarket's January 26–27, 2027 market, a 1.4% chance of a cut, and how the 25-basis-point leg had fallen over the month; all three grounding entries cite that one `polymarket.com` market page. `usage` counted 3 searches and `dataSources: {polymarket: 8}`, and `costDollars` broke out `dataSources: {polymarket: 0}`: the run cost $0.012, the plain `minimal` price, as the pricing table says. Its event list held only `created`, `started` and `completed`, so which partner tools ran is not visible there, only the count in `usage`. Answers are recorded as returned, not checked here.
- **08 Exa Connect with Financial Datasets.** Run 2026-12-15 with a narrower question than the provider page's example, to keep the call count small: NVIDIA's revenue and diluted EPS in its most recent quarter, and whether each beat the estimate, under a seven-field schema. The `minimal` run finished in 13.3 s with `schema_satisfied`: FY2027 Q3, revenue $115.8 billion, EPS 2.70, both beats; its seven grounding entries cite `sec.gov`. `usage` counted 3 searches and `dataSources: {financial_datasets: 1}`; the finished run's `costDollars` was $0.022, the $0.012 `minimal` price plus `dataSources: {financial_datasets: 0.01}`, one call at the listed price. **The create response said $0.012**: the flat price is there at creation, the partner charge only on the finished run. The lab runner charges the ledger from the create response, so it missed the $0.010; the row was added by hand, and `connect_run` now charges the difference itself. As in lab 07, the event list held only `created`, `started` and `completed`. Answers are recorded as returned, not checked here.
- **09 Two partners in one run.** Run 2026-12-15. The *Combining providers* page says attaching a partner makes it available, not called, and to ask for each partner's data by name; the query did, in two parts (the Fed-cut odds from Polymarket, JPMorgan Chase's latest quarterly revenue and EPS from Financial Datasets), with the schema split the same way. The `minimal` run finished in 25.7 s with `schema_satisfied` and called both: `usage.dataSources` was `{polymarket: 4, financial_datasets: 1}`, and its two grounding entries cite `polymarket.com` and `sec.gov`. `costDollars` split the bill per partner, `{polymarket: 0, financial_datasets: 0.01}`, $0.022 in all; the create response again said $0.012, and `connect_run` added the $0.010 to the ledger itself. Answers are recorded as returned, not checked here.
- **10 Browse, off and on.** Run 2026-12-24. The question: on crates.io, search for "web scraping", sort by Recent Downloads, and give name, newest version, recent and all-time downloads of the first five crates. That results page holds no text until its JavaScript runs, so it looked like work for a browser. Both runs went at `auto` with a $1 cap, side by side, and were checked field by field against crates.io's public API, read before and after (the same both times).

| `browse` | Correct fields | Run time | First tool | ACU | Browse | Total |
|---|---|---|---|---|---|---|
| off | 20 / 20 | 11.1 s | `contents` | 0.163 | — | $0.0163 |
| on | 20 / 20 | 17.0 s | `browse` | 0.166 | $0.0009 | $0.0175 |

  - **The browser was not needed here.** Without it, the run asked `contents` for two addresses at once: the search page and `crates.io/api/v1/crates?…`, the site's JSON API, which the question never mentions. Its citations name both, so they don't show which one gave the numbers.
  - **With `browse` allowed, the run went straight to the browser.** It made no search and no `contents` call; the next event came 12.7 s later. It cites only the search page a person would open.
  - **`auto` can cost less than `low`.** Each run made no billed search and stayed under `low`'s flat $0.025. The create response shows a cost of $0 for `auto`; the bill is only on the finished run.
  - **What this does not show.** One question, one run each way, on a site with a public API and a search that fits in a URL. It says nothing about sites where neither holds, which is what the docs offer Browse for.

<figure class="shot"><img src="{{ '/assets/shots/detail-agent-browse.png' | relative_url }}" alt="The two lab 10 runs step by step: browse off reads the crates.io API and search page with contents, browse on opens the browser; both 20 of 20 fields, $0.0163 and $0.0175"><figcaption>Steps of both runs from their stored events, seconds since creation, drawn by <code>scripts/render-detail-shots.py</code> from <code>agent/results/10-browse.json</code>.</figcaption></figure>

- **Budget fields.** `budget.maxCostDollars` must be at least 1, no lower than any fixed-effort price, and `maxDurationSeconds` is accepted only with `ultra`. Labs 01–09 send neither; lab 10 sends the $1 cap.

### In the dashboard

Screens of [dashboard.exa.ai](https://dashboard.exa.ai) taken 2026-12-15 on the account that ran the labs.

- **Runs made through the API show up in the playground.** *Past runs* lists every lab run with its prompt, time, sources and duration, and opens each one as a table with *Run details*: lab 06's `high` run shows 2 ACU ($0.20) and 60 search calls ($0.30), the $0.50 the API returned. The dashboard times that run at 25.0 s; the lab measured 28.9 s from creation to the final read.
- **The playground's effort starts at *Auto*.** That is the metered mode capped at $5 a run; pick a fixed effort before pressing *Run* when the credit matters. *Ask a follow-up* continues a run, like lab 04's `previousRunId`.

<figure class="shot"><img src="{{ '/assets/shots/dashboard-agent.png' | relative_url }}" alt="Agent playground: past runs list of the lab prompts, the selected run's output table of five companies with website and headquarters city, run details with ID, 2 ACU for $0.20 and 60 search calls for $0.30"><figcaption>Agent playground with lab 06's <code>high</code> run open: output table and cost split. Name, email, team ID, key and balance hidden.</figcaption></figure>

- **Request history has an Agent tab.** Lab 07's run is listed there with its query, run ID, status and 33.44 s; its detail shows the Polymarket answer and structured output, but neither the data source nor the cost.

<figure class="shot"><img src="{{ '/assets/shots/dashboard-agent-connect.png' | relative_url }}" alt="Request history, Agent tab: lab 07's run first in the list, its detail panel with run ID, request ID, completed in 33.44 s, the Fed rate cut query and an output citing Polymarket"><figcaption>Request history, Agent tab, with lab 07's run open. Name, email and team ID hidden.</figcaption></figure>

- **Browse has a switch and a cost line.** The playground now has a *Browse* toggle, off by default. Lab 10's run with `browse: true` shows it as its own line under *Usage & cost*: $0.0009 of $0.0175, as the API returned (taken 2026-12-24).

<figure class="shot"><img src="{{ '/assets/shots/dashboard-agent-browse.webp' | relative_url }}" alt="Agent playground: Browse toggle, past runs with both lab 10 runs at 17 s and 11 s, run details with 0.166 ACU for $0.0166, no search calls, Browse $0.0009, total $0.0175 and crates.io as the only source"><figcaption>Agent playground with lab 10's <code>browse: true</code> run open. The toggle on the left is for the next run, not the one shown. Name, email and balance cropped out.</figcaption></figure>

### Reading a run's result

`GET /agent/runs/{id}` is free, so a finished run can be read again at any time. [`scripts/agent_report.py`](https://github.com/litkhai/notes-on-exa/blob/main/scripts/agent_report.py) does that and prints shapes only: stop reason, cost, how many leaves of `output.structured` are null or carry no citation, how fine the grounding is, confidence counts and source domains. On 2026-12-19 it re-read the 13 Agent runs stored by four demos ([`agent/results/reading-results.json`](https://github.com/litkhai/notes-on-exa/blob/main/agent/results/reading-results.json); no answer text):

| What to check | Spec (2026-12-19) | Seen in 13 runs |
|---|---|---|
| `status` with `stopReason` | Every reason except `error` and `cancelled` means the run *completed and returned what it found* | 7 `schema_satisfied`, **6 `iteration_limit_reached`**, all with `status: completed`. All three rule-tracker runs and both advisory `low` runs stopped at the step limit. `completed` alone does not say the task was finished |
| `grounding[].field` | *Field-level citations emitted by the run* | A path into the output with a `structured.` prefix. Granularity varied: **per row** in 8 runs (`structured.accounts[0]`), per field in 2 (`structured.engines[0].license`), and **one entry for the whole list** in 3, so 232–352 leaves shared one set of 28–70 citations and no row could be tied to its source |
| `grounding[].confidence` | `low`, `medium`, `high` or null, *model-reported* | 211 of 216 entries `high`; five `medium`, all in one run; never `low` or null |
| Nulls in `structured` | *Fields unsupported by evidence may be `null`* | None in 2,181 leaves |
| `usage` and `costDollars` | An `auto` or `ultra` run past `budget.maxCostDollars` is billed the budget, with usage scaled down so quantities can be fractional | Fixed-effort runs billed their flat price ($0.012, $0.025, $0.10) |

What follows for a client:

- **Treat a limit stop as partial.** Check `stopReason`, not only `status`. Raise effort, or split the task, when it ends at `iteration_limit_reached`.
- **Ask for the grain you need.** When each row needs its own source, put a `source_url` field in each row of the schema; the demos that did so got one per row. Don't rely on `grounding` alone.
- **Don't gate on `confidence`.** It was nearly always `high`. Check rows against a key, or spot-check the cited pages.
- **Make "not found" an answer.** No field came back null. When you need "no evidence", give it a value in the schema, such as a `verdict` enum with `none_found`, rather than counting on nulls.

The reporter was checked on a hand-made run with a null, an empty citation list and a `budget_reached` stop. It reported all three.

### Cost

The track used $0.904 of Exa credit by summed `costDollars`: $0.50 for lab 06's `high` run, $0.028 for lab 05's searches, $0.056 for the three Connect runs (labs 07–09), $0.034 for lab 10's two `auto` runs and $0.286 for the rest, including one $0.012 run cancelled while probing the request schema. A fixed-effort run costs its flat price whatever it does, plus any Connect partner charges: minimal $0.012, low $0.025, medium $0.10. Agent Ultra and paid Exa Connect partners are not run on free credit. Lab 05's Claude tokens ($0.089) are billed by Anthropic and kept in its result file.

### Not covered

Agent Ultra, read and described, not run, until there is a budget beyond the free credit. Of the Exa Connect partners Polymarket (labs 07, 09) and Financial Datasets (labs 08, 09) ran; the others are not run, though some fit inside the free credit: the overview's pricing table (read 2026-12-15) lists Polymarket and Macrobond as free per call, Jinko at $0.005, Financial Datasets at $0.01, Affiliate.com and Particle at $0.015 a call, Fiber.ai at $0.02 and Similarweb at $0.30 a credit, and Baselayer by operation ($0.10 to $4.00), each on top of the Agent run's own price.

</div>

<div class="lang" data-lang="ko" markdown="1">

## 한국어

<div class="warn" markdown="1">
**상태: 2026-12-14 실행, 실습 07–09 는 2026-12-15, 실습 10 은 2026-12-24**

- 실습 10개 모두 실제 API 에 실행: 01–09 는 고정 effort, 10 은 상한 $1 을 건 `auto`
- 실습 05 는 같은 과제를 Claude 루프로도 실행
- API 사실은 Exa 문서(2026-12-14 확인, Agent Browse 는 2026-12-24 확인)에서
</div>

Exa Agent 는 직접 짜야 할 루프를 대신 맡습니다. 여러 번의 검색, 페이지 읽기, 기준에 맞는지 확인, 하나의 구조화된 결과로 조립하기. 비동기라서 run 을 만들고 나중에 받아 옵니다([Exa Agent](https://exa.ai/docs/agent/quickstart.md)).

### 핵심 개념

- **Run.** `POST /agent/runs` 에 `query`, 선택적인 `outputSchema`(JSON Schema), `effort` 를 보냅니다. run 은 조회, 목록, 취소, 부분 결과를 남긴 채 중지가 되고, 이벤트를 다시 보거나 server-sent events 로 받을 수 있습니다([Agent API](https://exa.ai/docs/reference/agent-api/create-a-run.md)).
- **출력.** 자연어 답, `output.structured` 의 스키마 검증된 JSON, 필드별 근거, 비용 내역.
- **후속 요청.** 이전 run 에서 이어서 요청할 수 있습니다("10개 더 찾아 줘").
- **Exa Connect.** 같은 run 안에서 조회하는 유료 데이터 파트너(기업 DB, 트래픽 추정, 시장 데이터 등). 호출마다 따로 과금됩니다([Exa Connect](https://exa.ai/docs/agent/connect/overview.md)).
- **Browse.** `browse: true` 를 주면 검색과 페이지 읽기로 답할 수 없을 때 run 이 클라우드 브라우저를 열 수 있습니다. `auto` 와 `ultra` 에서만 동작하고, 고정 effort 에서는 오류 없이 브라우저가 빠집니다([Agent Browse](https://exa.ai/docs/agent/browse.md)).

| `effort` | run 당 요금 (문서) |
|---|---|
| `minimal` | $0.012 |
| `low` | $0.025 |
| `medium` | $0.10 |
| `high` | $0.50 |
| `xhigh` | $1.00 |
| `auto` (기본) | 사용량 과금: ACU 당 $0.10, 검색당 $0.005, run 당 상한 $5 |
| `ultra` | 같은 요율의 사용량 과금, run 당 상한 $20 |

### 설계 포인트

- **루프를 넘길 가치가 있을 때.** [Langfuse 검색 벤치마크]({{ '/benchmark/' | relative_url }})에서 짧은 답 질문 하나는 Exa 검색 약 한 번과 모델 턴 두 번, 1센트 미만이었습니다. 그만큼 작은 루프는 직접 짜는 편이 쌉니다. Agent 가 값을 하는 곳은 여러 단계 작업(엔티티를 찾고, 각각에 대한 사실을 찾기)이고, 실습도 그런 일을 맡깁니다.
- **되도록 고정 effort.** 사용량 과금 `auto` run 하나가 $5, 월 무료 크레딧의 절반까지 쓸 수 있습니다. 실습 01–09 는 실행 전에 값을 아는 `minimal` 부터 `high` 까지의 고정 effort 를 씁니다. `browse` 는 `auto` 와 `ultra` 에서만 동작하므로 실습 10 은 `auto` 로 돌리고, 두 실행 모두 API 가 받는 가장 낮은 상한 `budget.maxCostDollars: 1` 을 걸었습니다.
- **스키마는 작게 시작.** `maxItems` 를 둔 `outputSchema` 가 목록 만들기 run 의 크기를 묶어 둡니다. 실습은 5개에서 시작합니다.
- **합계가 아니라 내역을 기록.** run 마다 오는 비용 내역은 ACU, 검색, 보강을 나눠 보여 주고, 어느 effort 를 고를지는 그 내역이 알려 줍니다.

### 실습

| 실습 | 다루는 것 | 출처 페이지 |
|---|---|---|
| 01 첫 run | `minimal` effort, 5개짜리 `outputSchema`, 완료까지 폴링 | [Exa Agent](https://exa.ai/docs/agent/quickstart.md) |
| 02 effort 사다리 | 같은 작업을 `minimal`·`low`·`medium` 으로: 채운 필드, 근거, 시간, 비용 | [Agent best practices](https://exa.ai/docs/agent/best-practices.md) |
| 03 이벤트 | run 이벤트 스트리밍, 에이전트가 한 일을 순서대로 | [List run events](https://exa.ai/docs/reference/agent-api/list-run-events.md) |
| 04 후속 요청과 중지 | run 이어 가기, 중지하고 부분 결과 남기기 | [Stop a run](https://exa.ai/docs/reference/agent-api/stop-a-run.md) |
| 05 Agent 대 직접 짠 루프 | 같은 여러 단계 작업을 Agent 와 Search + Claude tool use 로 | [Examples](https://exa.ai/docs/agent/examples.md) |
| 06 `high` 에서 graceful stop | 받아 주는 effort 에서 `/stop`. 멈춘 실행이 남기는 것과 비용 | [Stop a run](https://exa.ai/docs/reference/agent-api/stop-a-run.md) |
| 07 Polymarket 을 붙인 Exa Connect | 호출 요금이 없는 파트너를 `dataSources: [{provider: polymarket}]` 로 붙인 `minimal` 실행 1회: 무엇을 썼고 얼마였는지 | [Polymarket](https://exa.ai/docs/agent/connect/polymarket.md) |
| 08 Financial Datasets 를 붙인 Exa Connect | 호출당 과금($0.01)되는 파트너로 같은 실험: 좁은 실적 질문 하나, 청구가 호출 횟수를 따르는지 | [Financial Datasets](https://exa.ai/docs/agent/connect/financialdatasets.md) |
| 09 한 실행에 파트너 둘 | Polymarket 과 Financial Datasets 를 함께 붙이고 각각 이름으로 요청: 둘 다 부르는지, 청구가 나뉘는지 | [Combining providers](https://exa.ai/docs/agent/connect/combining-providers.md) |
| 10 Browse 없이, 켜고 | JavaScript 로만 그려지는 검색 페이지에 대한 같은 질문을 `auto` 로, `browse: true` 없이 그리고 켜고. 그 사이트의 API 로 채점 | [Agent Browse](https://exa.ai/docs/agent/browse.md) |

### 결과

2026-12-14 서울에서 Starter 플랜으로 실행, Python 표준 라이브러리로 HTTPS 호출(SDK 미사용). 실습 05 의 Claude 호출만 Anthropic Python SDK 2.20.0 을 씁니다. 실습 07–09 는 2026-12-15 에 같은 방식으로 실행했습니다. 실습 01–02 의 과제: AI 에이전트용 웹 검색 API 를 파는 회사 다섯 곳과 각 회사의 웹사이트, 본사 도시를 5개짜리 `outputSchema` 로. 기록: [`agent/results/`](https://github.com/litkhai/notes-on-exa/tree/main/agent/results), 스크립트 [`agent/labs.py`](https://github.com/litkhai/notes-on-exa/tree/main/agent/labs.py).

<figure class="shot"><img src="{{ '/assets/shots/run-agent.png' | relative_url }}" alt="Agent 실습 실행 화면"><figcaption><code>results/ledger.csv</code> 에 기록된 이 트랙의 과금 호출을 <code>scripts/render-shots.py</code> 로 그린 것. 폴링 호출은 뺐습니다.</figcaption></figure>

| Effort | 걸린 시간 | 검색 | ACU | 비용 | 채운 필드 | 멈춘 이유 |
|---|---|---|---|---|---|---|
| `minimal` | 12.9초 | 3 | 0 | $0.012 | 15 / 15 | `schema_satisfied` |
| `low` | 12.9초 | 3 | 0.1 | $0.025 | 15 / 15 | `schema_satisfied` |
| `medium` | 55.7초 | 12 | 0.4 | $0.100 | 15 / 15 | `schema_satisfied` |

- **01 첫 실행.** `minimal` 은 8.7초에 모든 필드를 채웠고, $0.012 는 전부 검색 비용이었습니다(`agentCompute` 0). 정액 가격은 생성 응답에 이미 들어 있습니다.
- **02 effort 사다리.** 세 실행 모두 Exa, Tavily, You.com 을 골랐고 나머지는 달랐습니다. Linkup 본사는 `minimal` 이 Paris, `low` 와 `medium` 이 New York 으로 답했습니다. 이 정도 크기의 과제에서는 effort 를 올려도 채운 필드가 아니라 검색 횟수만 늘었습니다.
- **03 이벤트.** `medium` 실행의 이벤트를 다시 읽으니 29개였습니다. 순서대로 `created`, `started`, `tool.code_started` / `code_finished` 4쌍, `search_trace` 5개, `source.added` 10개, `source.truncated` 1개, `output_item.added`, `function_call_arguments.done`, `completed`. 스펙의 enum 에는 이벤트 타입이 5개인데 API 는 11가지를 돌려줬습니다.
- **04 후속 질문과 중지.** `previousRunId` 를 준 `low` 실행은 이전 실행의 다섯 회사에 설립 연도를 21.4초, $0.025 에 붙였습니다. `medium` 실행에 `POST /stop` 을 보내면 `400`: *Graceful stop is supported only for high, xhigh, and ultra effort runs* 였고, 실행은 끝까지 돌아 $0.10 이 청구됐습니다. `minimal` 실행에 `POST /cancel` 은 200 이었지만 $0.012 는 그대로 청구됐습니다.
- **05 Agent 대 직접 짠 루프.** 실습 02 과제를 Exa 검색 도구 하나를 준 `claude-opus-5-5`(effort `medium`, Anthropic Python SDK tool runner)에게: 모델 턴 3회, 검색 4회, 15.5초, 15개 필드 모두, Exa 검색 $0.028 + 모델 토큰 $0.089(입력 18,543, 출력 756), 합계 $0.117. Exa, Tavily, Parallel Web Systems, Linkup, Brave 를 꼽았습니다. 검색어에 이미 예상 도시가 들어 있었기 때문에("Linkup … headquarters Paris") 답의 일부는 검색으로 찾았다기보다 모델이 알던 것을 검색으로 확인한 것입니다. Agent 는 같은 과제를 `minimal` 로 12.9초에 $0.012, `medium` 으로 55.7초에 $0.10 에 했습니다.
- **06 `high` 에서 graceful stop.** `high` 실행을 약 20초에 멈췄습니다. `/stop` 은 200 이었고, 실행은 28.9초에 `stopReason: stopped` 로 `completed` 됐습니다. 그때까지 검색 60회, 2 ACU 를 썼고 15개 필드를 grounding 15개와 함께 모두 채웠습니다. 청구는 $0.50 전액이었습니다.
- **07 Polymarket 을 붙인 Exa Connect.** 2026-12-15 에 Polymarket 페이지의 예제 그대로 실행했습니다. 다음 FOMC 회의의 금리 인하에 대한 시장 내재 확률과 한 달간의 변화를, 예제의 세 필드 스키마로 물었습니다. `minimal` 실행은 34.1초에 `schema_satisfied` 로 끝났습니다. Polymarket 의 2027년 1월 26–27일 회의 시장을 골라 인하 확률 1.4% 와, 25bp 인하 쪽 확률이 한 달 동안 떨어진 흐름을 답했고, grounding 3개 모두 그 `polymarket.com` 시장 페이지 하나를 인용합니다. `usage` 에는 검색 3회와 `dataSources: {polymarket: 8}` 이, `costDollars` 에는 `dataSources: {polymarket: 0}` 이 따로 나왔습니다. 가격표대로 일반 `minimal` 가격인 $0.012 였습니다. 이벤트 목록에는 `created`, `started`, `completed` 만 있어서 어떤 파트너 도구가 돌았는지는 거기서 보이지 않고, `usage` 의 횟수만 알 수 있습니다. 답은 돌려받은 그대로 기록했고 여기서 검증하지 않았습니다.
- **08 Financial Datasets 를 붙인 Exa Connect.** 2026-12-15 에 호출 횟수를 줄이려고 파트너 페이지의 예제보다 좁은 질문으로 실행했습니다. NVIDIA 의 최근 분기 매출과 희석 EPS, 각각 예상치를 넘었는지를 일곱 필드 스키마로 물었습니다. `minimal` 실행은 13.3초에 `schema_satisfied` 로 끝났습니다. FY2027 Q3, 매출 $115.8B, EPS 2.70, 둘 다 예상 상회로 답했고, grounding 7개는 `sec.gov` 를 인용합니다. `usage` 에는 검색 3회와 `dataSources: {financial_datasets: 1}` 이 나왔고, 끝난 실행의 `costDollars` 는 $0.022 였습니다. `minimal` 가격 $0.012 에 `dataSources: {financial_datasets: 0.01}` 이 더해진 것으로, 가격표대로 1회 호출 요금입니다. **생성 응답은 $0.012 였습니다.** 정액은 생성할 때 이미 나오지만 파트너 요금은 끝난 실행에만 나옵니다. 실습 러너는 생성 응답으로 장부를 적기 때문에 $0.010 을 놓쳤고, 그 줄은 손으로 넣었으며, 이제 `connect_run` 이 차액을 직접 올립니다. 실습 07 처럼 이벤트 목록에는 `created`, `started`, `completed` 만 있었습니다. 답은 돌려받은 그대로 기록했고 여기서 검증하지 않았습니다.
- **09 한 실행에 파트너 둘.** 2026-12-15 실행. *Combining providers* 페이지는 파트너를 붙이면 쓸 수 있게 될 뿐 반드시 부르지는 않으니 파트너별 데이터를 이름으로 요청하라고 합니다. 질의도 그렇게 두 부분으로 나눴고(Polymarket 의 금리 인하 확률, Financial Datasets 의 JPMorgan Chase 최근 분기 매출과 EPS), 스키마도 같이 나눴습니다. `minimal` 실행은 25.7초에 `schema_satisfied` 로 끝났고 둘 다 불렀습니다. `usage.dataSources` 는 `{polymarket: 4, financial_datasets: 1}` 이고, grounding 2개는 `polymarket.com` 과 `sec.gov` 를 인용합니다. `costDollars` 는 파트너별로 `{polymarket: 0, financial_datasets: 0.01}` 로 나뉘어 합계 $0.022 였습니다. 생성 응답은 이번에도 $0.012 였고, `connect_run` 이 $0.010 을 장부에 직접 올렸습니다. 답은 돌려받은 그대로 기록했고 여기서 검증하지 않았습니다.
- **10 Browse 없이, 켜고.** 2026-12-24 실행. 질문: crates.io 에서 "web scraping" 을 검색해 Recent Downloads 로 정렬하고, 처음 다섯 크레이트의 이름, 최신 버전, 최근 다운로드 수, 전체 다운로드 수를 답하기. 이 결과 페이지는 JavaScript 가 돌기 전에는 글자가 하나도 없어서 브라우저가 필요해 보였습니다. 두 실행 모두 상한 $1 의 `auto` 로 나란히 돌리고, 실행 전후에 읽은 crates.io 공개 API(두 번 다 같은 값)와 필드별로 비교했습니다.

| `browse` | 맞은 필드 | 실행 시간 | 첫 도구 | ACU | Browse | 합계 |
|---|---|---|---|---|---|---|
| 없음 | 20 / 20 | 11.1초 | `contents` | 0.163 | — | $0.0163 |
| 켬 | 20 / 20 | 17.0초 | `browse` | 0.166 | $0.0009 | $0.0175 |

  - **여기서는 브라우저가 필요 없었습니다.** `browse` 없는 실행은 `contents` 로 주소 두 개를 한꺼번에 읽었습니다. 검색 페이지와, 질문에 나오지 않은 이 사이트의 JSON API `crates.io/api/v1/crates?…` 입니다. 인용에는 둘 다 있어서 숫자가 어느 쪽에서 왔는지는 알 수 없습니다.
  - **`browse` 를 허용하니 곧바로 브라우저로 갔습니다.** 검색도 `contents` 호출도 없었고, 다음 이벤트는 12.7초 뒤에 나왔습니다. 인용은 사람이 열 검색 페이지 하나뿐입니다.
  - **`auto` 가 `low` 보다 쌀 수 있습니다.** 두 실행 모두 과금된 검색이 없었고 `low` 의 정액 $0.025 보다 적게 나왔습니다. `auto` 의 생성 응답에는 비용이 $0 으로 나오고, 청구액은 끝난 실행에만 있습니다.
  - **이 실습이 보여 주지 않는 것.** 질문 하나를 한 번씩, 공개 API 가 있고 검색이 URL 하나에 담기는 사이트에서 돌린 결과입니다. 문서가 Browse 를 권하는, 그렇지 않은 사이트에 대해서는 알려 주지 않습니다.

<figure class="shot"><img src="{{ '/assets/shots/detail-agent-browse.png' | relative_url }}" alt="실습 10 의 두 실행을 단계별로: browse 없는 실행은 contents 로 crates.io API 와 검색 페이지를 읽고, 켠 실행은 브라우저를 엶. 둘 다 20개 필드 모두 맞음, $0.0163 과 $0.0175"><figcaption>저장된 이벤트에서 뽑은 두 실행의 단계(생성 뒤 경과 초). <code>agent/results/10-browse.json</code> 을 <code>scripts/render-detail-shots.py</code> 로 그린 것.</figcaption></figure>

- **예산 필드.** `budget.maxCostDollars` 는 최소 1 이라 어떤 고정 effort 가격보다도 낮지 않고, `maxDurationSeconds` 는 `ultra` 에서만 받습니다. 실습 01–09 는 둘 다 보내지 않고, 실습 10 은 상한 $1 을 보냅니다.

### 대시보드에서

실습을 실행한 계정으로 2026-12-15 에 찍은 [dashboard.exa.ai](https://dashboard.exa.ai) 화면입니다.

- **API 로 만든 실행이 놀이터에 보입니다.** *Past runs* 에 실습 실행이 모두 프롬프트, 시각, 출처 수, 소요 시간과 함께 있고, 하나를 열면 표와 *Run details* 가 나옵니다. 실습 06 의 `high` 실행은 2 ACU($0.20)와 검색 60회($0.30)로, API 가 돌려준 $0.50 과 같습니다. 대시보드는 이 실행을 25.0초로 적고, 실습은 생성부터 마지막 조회까지 28.9초로 쟀습니다.
- **놀이터의 effort 는 *Auto* 로 시작합니다.** run 당 $5 상한의 사용량 과금 모드이므로, 크레딧이 중요하면 *Run* 전에 고정 effort 를 고르세요. *Ask a follow-up* 은 실습 04 의 `previousRunId` 처럼 실행을 이어 갑니다.

<figure class="shot"><img src="{{ '/assets/shots/dashboard-agent.png' | relative_url }}" alt="Agent 놀이터: 실습 프롬프트가 있는 past runs 목록, 선택한 실행의 결과 표(회사 5곳, 웹사이트, 본사 도시), 실행 ID 와 2 ACU $0.20, 검색 60회 $0.30 이 있는 run details"><figcaption>실습 06 의 <code>high</code> 실행을 연 Agent 놀이터: 결과 표와 비용 내역. 이름, 이메일, 팀 ID, 키, 잔액은 가렸습니다.</figcaption></figure>

- **요청 기록에 Agent 탭이 있습니다.** 실습 07 의 실행이 질의, 실행 ID, 상태, 33.44초와 함께 나옵니다. 상세에는 Polymarket 을 인용한 답과 구조화 출력이 있지만 데이터 소스도 비용도 없습니다.

<figure class="shot"><img src="{{ '/assets/shots/dashboard-agent-connect.png' | relative_url }}" alt="요청 기록 Agent 탭: 목록 맨 위의 실습 07 실행과 상세 패널(실행 ID, 요청 ID, 33.44초에 완료, 금리 인하 질의, Polymarket 을 인용한 출력)"><figcaption>실습 07 실행을 연 요청 기록 Agent 탭. 이름, 이메일, 팀 ID 는 가렸습니다.</figcaption></figure>

- **Browse 스위치와 비용 줄이 있습니다.** 놀이터에 *Browse* 스위치가 생겼고 기본은 꺼짐입니다. `browse: true` 로 돌린 실습 10 의 실행은 *Usage & cost* 에 Browse 가 따로 한 줄로 나옵니다: $0.0175 중 $0.0009 로, API 가 돌려준 값과 같습니다(2026-12-24 촬영).

<figure class="shot"><img src="{{ '/assets/shots/dashboard-agent-browse.webp' | relative_url }}" alt="Agent 놀이터: Browse 스위치, 17초와 11초로 끝난 실습 10 의 두 실행이 있는 past runs, 0.166 ACU $0.0166, 검색 0회, Browse $0.0009, 합계 $0.0175, 출처 crates.io 하나가 있는 run details"><figcaption>실습 10 의 <code>browse: true</code> 실행을 연 Agent 놀이터. 왼쪽 스위치는 보이는 실행이 아니라 다음 실행의 설정입니다. 이름, 이메일, 잔액은 잘라냈습니다.</figcaption></figure>

### 실행 결과 읽기

`GET /agent/runs/{id}` 는 무료라서 끝난 실행을 언제든 다시 읽을 수 있습니다. [`scripts/agent_report.py`](https://github.com/litkhai/notes-on-exa/blob/main/scripts/agent_report.py) 가 그렇게 읽고 모양만 출력합니다: 멈춘 이유, 비용, `output.structured` 의 잎 중 null 이거나 인용이 없는 것의 수, grounding 의 세밀도, confidence 개수, 출처 도메인. 2026-12-19 에 데모 네 개가 저장한 Agent 실행 13개를 다시 읽었습니다([`agent/results/reading-results.json`](https://github.com/litkhai/notes-on-exa/blob/main/agent/results/reading-results.json). 답 본문 없음):

| 확인할 것 | 스펙(2026-12-19) | 13개 실행에서 본 것 |
|---|---|---|
| `status` 와 `stopReason` | `error`, `cancelled` 외의 이유는 모두 *완료했고 찾은 것을 돌려줌* | `schema_satisfied` 7개, **`iteration_limit_reached` 6개**, 모두 `status: completed`. 규제 추적 실행 셋 모두와 보안 권고 `low` 실행 둘이 단계 한도에서 멈췄습니다. `completed` 만으로는 일을 끝냈는지 알 수 없습니다 |
| `grounding[].field` | *실행이 내놓은 필드 단위 인용* | 출력 안의 경로이며 `structured.` 가 앞에 붙습니다. 세밀도는 달랐습니다: **행 단위** 8개(`structured.accounts[0]`), 필드 단위 2개(`structured.engines[0].license`), **목록 전체에 항목 하나** 3개. 마지막 경우는 잎 232–352개가 인용 28–70개 한 묶음을 같이 써서 어느 행이 어느 출처에서 왔는지 알 수 없었습니다 |
| `grounding[].confidence` | `low`, `medium`, `high` 또는 null, *모델이 보고* | 216개 중 211개가 `high`. `medium` 다섯 개는 모두 한 실행. `low` 나 null 은 없음 |
| `structured` 의 null | *근거 없는 필드는 `null` 일 수 있음* | 잎 2,181개 중 하나도 없음 |
| `usage` 와 `costDollars` | `auto`·`ultra` 실행이 `budget.maxCostDollars` 를 넘으면 예산만큼 청구되고 사용량은 비례해 줄어 소수가 될 수 있음 | 고정 effort 실행은 정액($0.012, $0.025, $0.10)으로 청구 |

클라이언트가 할 일:

- **한도에서 멈춘 것은 일부로 보세요.** `status` 만이 아니라 `stopReason` 을 확인하세요. `iteration_limit_reached` 로 끝나면 effort 를 올리거나 일을 나누세요.
- **필요한 단위를 스키마로 요구하세요.** 행마다 출처가 필요하면 스키마의 각 행에 `source_url` 필드를 두세요. 그렇게 한 데모는 행마다 하나씩 받았습니다. `grounding` 에만 기대지 마세요.
- **`confidence` 로 거르지 마세요.** 거의 항상 `high` 였습니다. 정답표와 맞춰 보거나, 인용된 페이지를 표본으로 확인하세요.
- **"못 찾음"도 답이 되게 하세요.** null 로 온 필드는 없었습니다. "근거 없음"이 필요하면 null 에 기대지 말고 스키마에 값을 두세요. 예를 들어 `none_found` 를 가진 `verdict` enum.

리포터는 null, 빈 인용 목록, `budget_reached` 멈춤을 넣은 손으로 만든 실행으로 확인했고, 셋 다 잡아냈습니다.

### 비용

이 트랙은 `costDollars` 합계로 Exa 크레딧 $0.904 를 썼습니다: 실습 06 의 `high` 실행 $0.50, 실습 05 의 검색 $0.028, Connect 실행 3회(실습 07–09) $0.056, 실습 10 의 `auto` 실행 2회 $0.034, 나머지 $0.286(요청 스키마를 확인하다 취소한 $0.012 실행 포함). 고정 effort 실행은 무엇을 하든 정액이고, Connect 파트너 요금만 더해집니다: minimal $0.012, low $0.025, medium $0.10. Agent Ultra 와 유료 Exa Connect 파트너는 무료 크레딧으로 실행하지 않습니다. 실습 05 의 Claude 토큰 비용($0.089)은 Anthropic 이 청구하며 결과 파일에 남깁니다.

### 다루지 않는 것

Agent Ultra. 무료 크레딧을 넘는 예산이 생길 때까지 읽고 설명만 하고 실행하지 않습니다. Exa Connect 파트너는 Polymarket(실습 07, 09)과 Financial Datasets(실습 08, 09)만 실행했고, 나머지는 실행하지 않았지만 일부는 무료 크레딧 안에 듭니다. 개요 페이지의 가격표(2026-12-15 확인)는 Polymarket 과 Macrobond 를 호출당 무료, Jinko 를 $0.005, Financial Datasets 를 $0.01, Affiliate.com 과 Particle 을 호출당 $0.015, Fiber.ai 를 크레딧당 $0.02, Similarweb 을 크레딧당 $0.30, Baselayer 를 작업별($0.10 ~ $4.00)로 적고 있고, 모두 Agent 실행 자체의 가격에 더해집니다.

</div>

---
layout: default
title: Agent
permalink: /agent/
---

# Agent

<div class="lang" data-lang="en" markdown="1">

## English

<div class="warn" markdown="1">
**Status: planned, not run.** API facts are from the Exa docs, read 2026-12-14.
</div>

Exa Agent takes over the loop you would otherwise write yourself: many searches, page reads, verification against criteria, and assembling one structured result. It is asynchronous — you create a run and collect it later ([Exa Agent](https://exa.ai/docs/agent/quickstart.md)).

### Key concepts

- **A run.** `POST /agent/runs` with a `query`, an optional `outputSchema` (JSON Schema) and an `effort`. Runs can be fetched, listed, cancelled, stopped while keeping partial results, and their events replayed or streamed as server-sent events ([Agent API](https://exa.ai/docs/reference/agent-api/create-a-run.md)).
- **Output.** A natural-language answer, schema-validated JSON in `output.structured`, field-level grounding and a cost breakdown.
- **Follow-ups.** A run can continue from a previous one ("find 10 more").
- **Exa Connect.** Premium data partners (company databases, traffic estimates, market data and others) queried inside the same run, each billed per call ([Exa Connect](https://exa.ai/docs/agent/connect/overview.md)).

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

- **When the loop is worth handing over.** In the [Langfuse search benchmark](https://clickhouse.litkhai.dev/en/articles/langfuse/langfuse-search-engine-bench/), a short-answer question took about one Exa search and two model turns, at under a cent. A loop that small is cheaper written by hand. Agent earns its price on multi-hop work — find entities, then find facts about each — which is what the labs give it.
- **Fixed effort for every lab.** A metered `auto` run can spend up to $5, half the monthly free credit. Labs use `minimal` and `low`, where the price is known before the run; one lab compares a fixed effort with `auto` on the same query, with a lower cap set if the API allows one.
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

### Cost

At fixed effort: lab 01 about $0.05, lab 02 about $0.50 with repeats, labs 03–05 under $1 together. The track is planned at under $3. Agent Ultra and Exa Connect are not run on free credit.

### Not covered

Agent Ultra and Exa Connect partners — read and described, not run, until there is a budget beyond the free credit.

</div>

<div class="lang" data-lang="ko" markdown="1">

## 한국어

<div class="warn" markdown="1">
**상태: 계획, 미실행.** API 관련 사실은 2026-12-14 에 읽은 Exa 문서에서 왔습니다.
</div>

Exa Agent 는 직접 짜야 할 루프를 대신 맡습니다. 여러 번의 검색, 페이지 읽기, 기준에 맞는지 확인, 하나의 구조화된 결과로 조립하기. 비동기라서 run 을 만들고 나중에 받아 옵니다([Exa Agent](https://exa.ai/docs/agent/quickstart.md)).

### 핵심 개념

- **Run.** `POST /agent/runs` 에 `query`, 선택적인 `outputSchema`(JSON Schema), `effort` 를 보냅니다. run 은 조회, 목록, 취소, 부분 결과를 남긴 채 중지가 되고, 이벤트를 다시 보거나 server-sent events 로 받을 수 있습니다([Agent API](https://exa.ai/docs/reference/agent-api/create-a-run.md)).
- **출력.** 자연어 답, `output.structured` 의 스키마 검증된 JSON, 필드별 근거, 비용 내역.
- **후속 요청.** 이전 run 에서 이어서 요청할 수 있습니다("10개 더 찾아 줘").
- **Exa Connect.** 같은 run 안에서 조회하는 유료 데이터 파트너(기업 DB, 트래픽 추정, 시장 데이터 등). 호출마다 따로 과금됩니다([Exa Connect](https://exa.ai/docs/agent/connect/overview.md)).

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

- **루프를 넘길 가치가 있을 때.** [Langfuse 검색 벤치마크](https://clickhouse.litkhai.dev/articles/langfuse/langfuse-search-engine-bench/)에서 짧은 답 질문 하나는 Exa 검색 약 한 번과 모델 턴 두 번, 1센트 미만이었습니다. 그만큼 작은 루프는 직접 짜는 편이 쌉니다. Agent 가 값을 하는 곳은 여러 단계 작업(엔티티를 찾고, 각각에 대한 사실을 찾기)이고, 실습도 그런 일을 맡깁니다.
- **모든 실습은 고정 effort.** 사용량 과금 `auto` run 하나가 $5, 월 무료 크레딧의 절반까지 쓸 수 있습니다. 실습은 실행 전에 값을 아는 `minimal` 과 `low` 를 쓰고, 고정 effort 와 `auto` 를 같은 쿼리로 비교하는 실습 하나만 API 가 허용하면 더 낮은 상한을 걸고 돌립니다.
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

### 비용

고정 effort 기준으로 실습 01 은 약 $0.05, 반복을 포함한 실습 02 는 약 $0.50, 실습 03–05 는 합쳐서 $1 미만입니다. 트랙 전체를 $3 아래로 잡았습니다. Agent Ultra 와 Exa Connect 는 무료 크레딧으로 돌리지 않습니다.

### 다루지 않는 것

Agent Ultra 와 Exa Connect 파트너. 무료 크레딧을 넘는 예산이 생길 때까지 읽고 설명만 하고 실행하지 않습니다.

</div>

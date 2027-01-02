---
layout: default
title: Agent runs in Langfuse and ClickStack
permalink: /integrations/langfuse-clickstack/
---

# Agent runs in Langfuse and ClickStack

<div class="lang" data-lang="en" markdown="1">

## English

<div class="warn" markdown="1">
**Status: run 2026-12-20; steps added 2027-01-02**

- Exa Agent results from this repository, loaded into a self-hosted Langfuse and ClickStack that share one ClickHouse. Four new runs went through the whole path: Exa, a result file, the loader, Langfuse and ClickStack ([#67](https://github.com/litkhai/notes-on-exa/issues/67)).
- $0.074 of Exa for the four runs (estimate $0.074, cap $0.10, approved past the free $10). Loading the stored results and the account's run history cost nothing.
- Checked afterwards by SQL on the stack: both tools hold 40 traces, 144 run spans and (Langfuse) 99 scores. Both screens were then checked by the session that runs the stack: Langfuse's cost and trace views and HyperDX's trace search and SQL table show the same runs and costs.
- Langfuse's cost dashboards count 74 generations at $3.0744, the key's own Agent total.
- All the code is in the repository: [`agent/obs_demo.py`](https://github.com/litkhai/notes-on-exa/blob/main/agent/obs_demo.py) for the runs and the history export, and [`integrations/observability/`](https://github.com/litkhai/notes-on-exa/tree/main/integrations/observability) for the stack and the importer. The running stack is private; its host and access setup are left out.
- Screens of both tools are in the last two sections: [AI Observability (Langfuse)](#ai-observability-langfuse) and [Observability (HyperDX)](#observability-hyperdx).
</div>

### The chain, as code

Every step on this page is a file in the repository. Nothing in them names a real host, account or key.

| Step | Runs on | Command | File |
|---|---|---|---|
| 1. Run | Laptop | `python3 agent/obs_demo.py run` | [`agent/obs_demo.py`](https://github.com/litkhai/notes-on-exa/blob/main/agent/obs_demo.py): four fixed-effort runs, $0.074 |
| 2. Save | Laptop | (same command) | `agent/results/obs-demo.json`: status, stop reason, cost, usage, grounding counts |
| 3. Export history | Laptop | `python3 agent/obs_demo.py history` | `agent/results/account-history.json`: every Agent run on the key, from the free `GET /agent/runs`, numbers only |
| 4. Stand up the stack | Stack host | `bin/gen-secrets.sh`, then `bin/dc up -d` | [`compose.yaml`](https://github.com/litkhai/notes-on-exa/blob/main/integrations/observability/compose.yaml), [`clickhouse/init/01-users.sh`](https://github.com/litkhai/notes-on-exa/blob/main/integrations/observability/clickhouse/init/01-users.sh), [`bin/gen-secrets.sh`](https://github.com/litkhai/notes-on-exa/blob/main/integrations/observability/bin/gen-secrets.sh) |
| 5. Import | Laptop, through an SSH tunnel | `integrations/observability/bin/exa-obs-push --dry-run`, then without `--dry-run` | [`bin/exa-obs-push`](https://github.com/litkhai/notes-on-exa/blob/main/integrations/observability/bin/exa-obs-push), [`bin/ingest_agent_runs.py`](https://github.com/litkhai/notes-on-exa/blob/main/integrations/observability/bin/ingest_agent_runs.py) |
| 6. View | Browser, through the tunnel | Langfuse on port 13000, HyperDX on 13080; optionally `bin/hdx-dashboard.py` for the dashboard | [`hyperdx/exa-agent-dashboard.json`](https://github.com/litkhai/notes-on-exa/blob/main/integrations/observability/hyperdx/exa-agent-dashboard.json) |

The importer reads every `*/results/*.json` that has `ran_utc` and `track`, so the lab results already in the repository go in with the new ones. The folder's [README](https://github.com/litkhai/notes-on-exa/tree/main/integrations/observability) has the run order and the importer's rules.

### Input from runs that keep their request

Langfuse showed "Input: empty object" for runs whose result record dropped the request. Two new runs on 2026-12-20 keep it ([`agent/input_test.py`](https://github.com/litkhai/notes-on-exa/blob/main/agent/input_test.py), $0.05, [#74](https://github.com/litkhai/notes-on-exa/issues/74)). Both asked the same general question: C-level or VP-level executive changes at public companies in the last 90 days, with a found / none_found / cannot_verify verdict. They differ only in batch size.

| Run | Effort | Input rows | Cost | Stop reason | Server time | Citations | Grounding |
|---|---|---|---|---|---|---|---|
| exec-signals-1 | `low` | 1 | $0.025 | `schema_satisfied` | 9.8 s | 2 | per field |
| exec-signals-3 | `low` | 3 | $0.025 | `schema_satisfied` | 13.6 s | 13 | per field |

- Both runs have `grounded_high_ratio` 1.0.
- The price is fixed per run, so cost per account fell from $0.025 to $0.0083 at three rows.
- The result file keeps `query`, `effort`, `outputSchema` and `input_rows` (the count, not the rows), and summary numbers; no answers.
- In Langfuse the `agent/input-test` trace shows each run's Input as `label`, `effort`, `query`, `input_rows` and `schema_fields`. The importer goes one level into arrays of objects, so fields read as `accounts[].verdict` and `accounts[].signals[].type`. The session that runs the stack checked this in Chrome.
- After loading, Langfuse counts 76 generations at $3.1244.

### Automatic push after each lab run

A push replays every result file, and IDs come from file paths, so pushing again only updates. Automation therefore needs only to start a push and to recover when one fails:

- **After each save.** [`Lab.save()`](https://github.com/litkhai/notes-on-exa/blob/main/scripts/exa_lab.py) starts an optional post-save hook, set as `EXA_OBS_HOOK` in the local `.env`, for example `exa-obs-push --auto`. It runs in the background and the lab does not wait, so a slow or unreachable stack never blocks or fails an Exa run.
- **Searches too, if you turn it on.** With `EXA_OBS_CALLS` set to a private directory, `/search`, `/contents`, `/answer` and `/findSimilar` calls made through the lab runner are logged there and pushed the same way, as service `exa-search-calls`. Calls made elsewhere with the same key are not. [Details](https://github.com/litkhai/notes-on-exa/blob/main/integrations/observability/README.md#search-calls-opt-in-off-by-default).
- **Agent runs from elsewhere, too.** A timer on the stack host reads the free `GET /agent/runs` every minute and loads runs made in the playground, with `curl` or from an SDK. Searches made in the browser can't be loaded: Exa has no list or export for them. [Details](https://github.com/litkhai/notes-on-exa/blob/main/integrations/observability/README.md#agent-runs-made-elsewhere-opt-in).
- **One at a time.** `exa-obs-push --auto` runs one push at a time and logs it. A save that arrives during a push leaves a mark, and the running push goes once more.
- **If a push fails.** A pending mark stays and a desktop notification appears. `exa-obs-push --if-pending` pushes only when that mark exists, by hand or from a schedule. The next successful push also clears it.
- **Out of the repository.** Where the stack runs, how it is reached and where its keys live are environment-specific and kept out of the repository.

Tested on 2026-12-20 with a save that made no paid Exa call (the history export): the hook started, the push loaded 41 traces, 148 spans and 105 scores, and the log ended in `ok` with no pending mark.

### Full output (opt-in)

This repository keeps only summaries, but a stack that only you can read can show more. That is one reason to self-host it. With full output on, each run in Langfuse shows its summary next to the full request and answer:

- **Fetched free, kept private.** [`fetch_outputs.py`](https://github.com/litkhai/notes-on-exa/blob/main/integrations/observability/bin/fetch_outputs.py) reads each run's full response from Exa's free `GET /agent/runs/{id}` into a private local store. That store is never committed. Runs marked `query_withheld` are skipped. Past runs need no re-run.
- **Shown next to the summary.** The run's Input becomes the summary plus `request`. Its Output becomes `summary` (status, cost, citations, nulls, grounding confidence, verdict counts) plus `structured`, `answer_text` and `grounding`.
- **Off by default.** Answers can hold real people's names, so this stays off in the repository's code and is turned on per machine (`EXA_OBS_FULL_OUTPUT=1`).
- **Not `text`.** Langfuse renders an output whose top-level key is `text` as a chat bubble and hides the other keys. The answer goes in as `answer_text` instead.

On the stack it was tried on, 113 of 148 run spans show the full output and 118 the full request. The cost totals did not change: 76 generations, $3.1244.

### Why no gateway here

In production, model calls often go through a gateway such as LiteLLM. One place holds the provider keys, applies per-team budgets and rate limits, switches models or falls back, and logs every call with its cost, often straight into Langfuse. Here a gateway would add a proxy and solve nothing:

- **One caller, a handful of runs.** A few lab scripts start Exa Agent runs now and then. There are no shared keys or team budgets to enforce, and the lab ledger already caps spend in code (`EXA_BUDGET`).
- **Not chat calls.** These are Exa Agent API runs, not LLM chat completions, which is what such gateways mainly target.
- **The saved result already has what observability needs:** the request, `createdAt` and `completedAt`, cost, usage, `stopReason` and grounding.

So save the result, let the post-save hook push it (`exa-obs-push --auto`), and let a batch catch up failures (`--if-pending`). That takes over the gateway's logging job, and only that.

A gateway, or instrumenting the call site directly, becomes the right call when:

- an app makes live calls for real users;
- several services or people share keys, so budgets, limits and auditing must be enforced in one place;
- cost spikes or error rates need live monitoring and alerts.

Even then a gateway is not the only way. The same OTel attributes and Langfuse fields used here can come from a span wrapped around the call.

### Why two tools

Exa Agent runs on Exa's servers. What the caller can see per run is its status and `stopReason`, its cost, its usage, the grounding of the answer (confidence and citations per field), and [the list of steps](#steps-inside-a-run). There are no system metrics. Two views were wanted:

- **Runs as traces, with scores.** Which job, which effort, how well grounded. Langfuse's traces and scores fit this shape.
- **Arbitrary SQL.** Cost by effort, the spread of stop reasons, score against cost. ClickStack's SQL charts (HyperDX) do this.

Both store their data in ClickHouse, so one ClickHouse holds two databases, `langfuse` and `otel`. The same run lands in both.

| Component | Version (read 2026-12-20) | Role |
|---|---|---|
| ClickHouse | 26.10.3.7, the version ClickStack 2.49.0 ships | One server, two databases |
| Langfuse web and worker | 4.101.0 | Traces, observations, scores |
| Postgres, Redis, MinIO | 17.11, 7.2.16, MinIO | Langfuse's metadata, queue and event store |
| ClickStack: HyperDX UI and API | 2.49.0, with MongoDB 5.0.32 | SQL charts, trace search |
| ClickStack OTel collector | 2.49.0 | OTLP into the `otel` database |

Everything runs from one Docker Compose file, [`compose.yaml`](https://github.com/litkhai/notes-on-exa/blob/main/integrations/observability/compose.yaml), and listens on loopback only. One ClickHouse user per tenant: `langfuse`, `otel_ingest`, and a read-only `hyperdx_reader` for SQL charts. Results are loaded from a laptop through an SSH tunnel; the ingest keys are read on the server at load time and never stored on the laptop.

### Trace design: one job is a trace, one run is a span

| Langfuse | OTel span | What it holds |
|---|---|---|
| Trace | The job (root span) | One result file is one job |
| Observation | `exa.agent.run` (child span) | One Agent run: start and end, status, stop reason, cost, usage |
| Score | — | Whatever can be computed for that run |

The four scores come from Exa's own grounding:

| Score | How it is computed |
|---|---|
| `grounded_high_ratio` | Grounding entries with `confidence: high`, over all entries |
| `null_fields` | Leaves of the structured output that are null |
| `uncited_fields` | Grounding entries with no citation |
| `found_ratio` | Rows whose `verdict` is not `none_found`, over all rows |

**No result bodies go in.** Rows can hold real company and people's names, so traces carry numbers, statuses and the public lab prompts only. Once the text is in an observability tool, its retention and access come with it.

Trace and span IDs are hashes of the result file's path relative to the repository root, so loading the same file again updates it instead of adding a copy.

### Steps inside a run

Added 2027-01-02. Exa keeps an event list for each run, `GET /agent/runs/{id}/events`, and reading it is free. The timer on the stack host ([`collect_agent_runs.py`](https://github.com/litkhai/notes-on-exa/blob/main/integrations/observability/bin/collect_agent_runs.py)) turns it into spans under `exa.agent.run`:

| Span | What it holds |
|---|---|
| `exa.agent.steps` | Number of steps, distinct pages returned |
| `exa.agent.search`, `exa.agent.contents`, `exa.agent.browse` | Start and end, pages returned; in Langfuse also Exa's short description, page titles and URLs |
| `exa.agent.code` | Code the Agent ran: start and end, status |

All 87 runs on the account still had their events, back to 2026-12-14. For the lab runs, with at least seven runs per effort:

| Effort | Runs | Median time | Median steps | Median pages returned | Runs that used code |
|---|---|---|---|---|---|
| `minimal` | 24 | 3.9 s | 1 | 10 | 0 |
| `low` | 42 | 14.6 s | 4 | 25.5 | 0 |
| `medium` | 7 | 52.7 s | 10 | 39 | 7 |

The labs asked different questions at each effort, so this describes these runs. It is not a benchmark.

- **Most of the time is between steps.** Searches, page reads and code took 4% to 7% of the run time in these three groups, by event times. The rest is probably the model working, but the events don't say so.
- **Queries stay hidden.** Exa sends `{"redacted":true}` as the arguments. Some steps have a short description, such as "Searching for recent data and engineering developments".
- **Also missing:** the model's reasoning, which model ran, and how results were ranked.
- **Steps are not the bill.** The number of search steps equalled `usage.searches` in 17 of 78 lab runs. Use `usage` and `costDollars` for cost.

### Replaying stored results

The result files already in this repository, loaded again with no Exa calls:

| What | Count |
|---|---|
| Traces (result files) | 38 |
| Spans (Agent runs) | 66 |
| Scores | 86: `found_ratio` 27, `grounded_high_ratio` 13, `null_fields` 33, `uncited_fields` 13 |
| `langfuse.events_full` | 104 rows (38 root + 66 runs) |
| `otel.otel_traces` | 104 rows |
| Disk | `langfuse` 244 KiB, `otel` 57 KiB |

By effort, from a HyperDX SQL chart on 2026-12-20:

| Effort | Runs | Cost (USD) | Mean `found_ratio` | Mean `grounded_high_ratio` |
|---|---|---|---|---|
| None recorded (Websets, search steps) | 48 | 2.11 | 0.424 | — |
| `medium` | 5 | 0.50 | — | 1.00 |
| `auto` | 2 | 0.46 | — | — |
| `low` | 8 | 0.20 | — | 0.97 |
| `minimal` | 3 | 0.04 | — | 1.00 |

**Only 13 of the 66 runs still had per-field confidence.** Most stored results were summaries written for the lab pages, and the confidence counts had to be joined back by run ID from a later re-read ([Reading a run's result]({{ '/agent/' | relative_url }}#reading-a-runs-result)). To add observability later, keep each run's full response from the start.

### New runs, end to end

Four runs on 2026-12-20, public questions, fixed effort (`python3 agent/obs_demo.py run`):

| Run | Effort | Asked | Cost | Wall (s) | Null | Confidence | Other |
|---|---|---|---|---|---|---|---|
| fact | `minimal` | Formats and URLs of Exa's OpenAPI spec | $0.012 | 4.2 | 0 | high 2 | YAML and JSON, both URLs right |
| nullable | `minimal` | SQLite's first release year, license, full-time staff (null if unstated) | $0.012 | 8.5 | 1 | high 2 | Staff left null, as asked |
| rows | `low` | Latest stable release of PostgreSQL, Redis, curl (`input.data`) | $0.025 | 4.2 | 0 | high 3 | `found_ratio` 1.0 |
| grounded | `low` | W3C Recommendations published in November 2026 | $0.025 | 4.2 | 0 | high 1 | One title |

All four ended `completed` with `schema_satisfied`; $0.074 in all. The result file, `agent/results/obs-demo.json`, keeps status, stop reason, cost, usage, grounding counts and the structured answers, which are public facts.

Loaded with `exa-obs-push`, a dry run first:

```text
traces=40 spans=144 scores=99
runs with each score: {"found_ratio": 28, "grounded_high_ratio": 17, "null_fields": 37, "uncited_fields": 17}
langfuse otel: 200
langfuse scores accepted: 99
clickstack otlp: 200
```

The two new files are two traces. The 78 new spans are the four runs plus the account history below. The 13 new scores are three per new run (`grounded_high_ratio`, `null_fields`, `uncited_fields`) and one `found_ratio` for the rows run.

Read back by SQL on the stack (Langfuse: `events_full` and `scores` with `FINAL`; ClickStack: `otel_traces`):

| | Langfuse | ClickStack |
|---|---|---|
| Traces | 40 | 40 |
| `exa.agent.run` spans | 144 | 144 |
| All rows (root and run) | 184 | 184 |
| Scores | 99 | — |

The `agent/obs-demo` trace holds the four runs at $0.074, with `grounded_high_ratio` 1.0 on all four, `null_fields` averaging 0.25 (the nullable run's one null), `uncited_fields` 0, and `found_ratio` 1.0 on the rows run: the table above, unchanged.

### The account's run history

The dashboard's Usage page offers CSV downloads of volume, rate limits and errors, all aggregates. Request History lists each request but has no export. The free `GET /agent/runs` does list every Agent run on the key, with effort, status, stop reason, cost, usage and timestamps (`python3 agent/obs_demo.py history`). Those numbers make `agent/results/account-history.json`. It keeps no outputs. The list also returns each run's full request, but a run's query and schema are kept only when the query appears in a file this repository tracks (64 of 76 runs); the other 12 are marked `query_withheld`, since they were not made from this repository's code. Input rows and system prompts are never kept, only a row count ([#71](https://github.com/litkhai/notes-on-exa/issues/71)). It was re-exported after the Input test below, so it now holds 76 runs at $3.1244. The figures on this page come from the first export of 74 runs unless they say otherwise:

| | |
|---|---|
| Runs | 74, 2026-12-14 to 2026-12-20 |
| Cost | $3.0744 |
| Effort | `low` 40, `minimal` 24, `medium` 7, `high` 2, `auto` 1 |
| Stop reason | `schema_satisfied` 66, `iteration_limit_reached` 6, `cancelled` 1, `stopped` 1 |

**61 of the 74 run IDs also appear in a lab file**, so a cost summed across traces counts them twice. Deduplicated by run ID, the key's Agent history is 74 runs and $3.0744, the history file's own total; 9 more lab spans are summary-only records with no run ID and can't be matched. The ClickStack query that deduplicates:

```sql
SELECT uniqExact(SpanAttributes['exa.run_id']) AS runs, round(sum(c), 4) AS usd FROM (
  SELECT SpanAttributes, toFloat64OrZero(SpanAttributes['exa.cost_total']) AS c,
         row_number() OVER (PARTITION BY SpanAttributes['exa.run_id']
                            ORDER BY SpanAttributes['exa.job'] = 'agent/account-history') AS rn
  FROM otel.otel_traces WHERE SpanName = 'exa.agent.run' AND SpanAttributes['exa.run_id'] != '') WHERE rn = 1;
```

**Timing.** The loader first placed every span in a file at that file's `ran_utc` for `wall_s` seconds, so all 74 history spans started at the same moment. It now uses a run's `createdAt` and `completedAt` when the record has them, starts the job at its earliest run, and notes the rule in each span's metadata; the history spans now run from 2026-12-14 14:07 to 2026-12-20 06:08 UTC.

**A replay catch in Langfuse v4.** `start_time` is part of the sorting key of `events_full` and `events_core` (ReplacingMergeTree), so when a span's start time changed, loading it again added a second row instead of replacing the first, even with `FINAL`: 218 run rows instead of 144. The 75 stale rows were deleted. Re-loading stays idempotent only while span times stay the same; changing the timing rule means deleting the old rows.

### AI Observability (Langfuse)

Langfuse is the LLM-application view: each run is a generation with its input, output, cost by effort and scores. The screens below were taken on 2026-12-20 after the last push, account name hidden.

<figure class="shot"><img src="{{ '/assets/shots/obs-lf-home.webp' | relative_url }}" alt="Langfuse Home, environments replay and default, past 30 days: 189 observations, 41 traces, observations by level and the top trace names"><figcaption>Langfuse Home over the last 30 days: every observation and trace from the result files.</figcaption></figure>

<figure class="shot"><img src="{{ '/assets/shots/obs-lf-cost-dashboard.webp' | relative_url }}" alt="Langfuse Cost Dashboard: 41 traces, 189 observations, cost by model name with exa-agent/low, high, medium, minimal and auto, and $3.1244 total in the replay environment"><figcaption>The built-in Cost Dashboard. $3.1244 is the key's whole Agent spend, counted once per run ID.</figcaption></figure>

<figure class="shot"><img src="{{ '/assets/shots/obs-lf-cost-by-model.webp' | relative_url }}" alt="Langfuse Home, Cost and usage: cost by model and tokens by model over time, split by exa-agent effort"><figcaption>Cost by model over time. The model name is <code>exa-agent/&lt;effort&gt;</code>, so this is cost by effort.</figcaption></figure>

<figure class="shot"><img src="{{ '/assets/shots/obs-lf-tracing.webp' | relative_url }}" alt="Langfuse Tracing table: start time, type, name, trace name and input for the newest runs, with a filter panel listing every job"><figcaption>Tracing: one row per job and per run. The Input column is the run's label, effort and query.</figcaption></figure>

<figure class="shot"><img src="{{ '/assets/shots/obs-lf-run-input.webp' | relative_url }}" alt="One obs-demo run open: trace tree with four runs and their costs, the selected low run with status schema_satisfied, its input with label, effort, query, input_rows and schema_fields, and the kept request"><figcaption>The obs-demo trace with the rows run open: four runs, $0.074 in all, and the request the run was sent with.</figcaption></figure>

<figure class="shot"><img src="{{ '/assets/shots/obs-lf-run-output.webp' | relative_url }}" alt="The same run's output: summary with status, stopReason, cost, rows, citations, grounding confidence and verdicts, the structured projects and the answer text"><figcaption>The same run's output: the result-file summary, the structured answer and the grounding entries.</figcaption></figure>

<figure class="shot"><img src="{{ '/assets/shots/obs-lf-timeline.webp' | relative_url }}" alt="Trace timeline: the job span of 8.5 s and four run bars of 8.5 s and 4.2 s with their costs"><figcaption>The timeline view of the same trace.</figcaption></figure>

<figure class="shot"><img src="{{ '/assets/shots/obs-lf-scores-run.webp' | relative_url }}" alt="The run's Scores tab: found_ratio 1.00, uncited_fields 0.00, grounded_high_ratio 1.00, null_fields 0.00, each replayed from agent/results/obs-demo.json"><figcaption>The four scores on that run, stamped at the run's end time.</figcaption></figure>

<figure class="shot"><img src="{{ '/assets/shots/obs-lf-scores.webp' | relative_url }}" alt="Langfuse Scores table: grounded_high_ratio, null_fields, uncited_fields and found_ratio rows from input-test.json and obs-demo.json, with a count histogram"><figcaption>All scores, 14 to 20 December.</figcaption></figure>

<figure class="shot"><img src="{{ '/assets/shots/obs-lf-users.webp' | relative_url }}" alt="Langfuse Users: demos 18 traces, options 12, agent 10, integrations 1, all in the replay environment"><figcaption>Users: the user ID is the lab area, so cost and traces group by area.</figcaption></figure>

#### Sending to Langfuse v4: OTLP, not the legacy ingestion API

Langfuse v4 writes in `events_only` mode by default, and there the legacy `POST /api/public/ingestion` returned 400. The loader uses the OTLP endpoint instead:

```text
POST /api/public/otel/v1/traces
Authorization: Basic base64(public_key:secret_key)
x-langfuse-ingestion-version: 4
```

- Langfuse reads the `langfuse.trace.*` and `langfuse.observation.*` span attributes: trace name, tags, input, output, metadata. Every span carries the trace name, run spans included (see the Trace names fix below).
- The span's `startTimeUnixNano` and `endTimeUnixNano` become the run's times, so a replayed run keeps its own time.
- Scores go separately to `POST /api/public/scores`, with the `observationId` of the run's span.

The same spans, without the Langfuse-only attributes, go to the ClickStack collector over OTLP. The importer, [`ingest_agent_runs.py`](https://github.com/litkhai/notes-on-exa/blob/main/integrations/observability/bin/ingest_agent_runs.py), is one Python file using only the standard library. ClickStack's `otel_traces` is a plain MergeTree, so the push wrapper deletes the rows of the traces it is about to re-send first.

#### Cost in Langfuse: runs as generations

The first load showed no cost on Langfuse's dashboards. Langfuse's OpenTelemetry page (read 2026-12-20) lists `cost`, `usage` and `model` as generation-only: cost is counted from `langfuse.observation.cost_details` (or `gen_ai.usage.cost`) on `generation` and `embedding` observations. The importer had sent plain spans with cost in metadata. Each run now goes to Langfuse as a generation with:

- `langfuse.observation.type`: `generation`
- `langfuse.observation.cost_details`: Exa's `costDollars` as it is (`total`, `agentCompute`, `search`), in USD
- `langfuse.observation.usage_details`: Exa's `usage` (`searches`, `agentComputeUnits`)
- `langfuse.observation.model.name`: `exa-agent/<effort>`, so the model breakdown is a breakdown by effort

A run that sits in both a lab file and the history must be counted once, so only the copy in the earliest file carries cost; its effort is filled in from the history copy when missing. The 9 summary records with no run ID stay plain spans with cost in metadata only. Read back from `langfuse.events_full` with `FINAL`:

| Model | Runs | Cost (USD) |
|---|---|---|
| `exa-agent/low` | 40 | 1.00 |
| `exa-agent/high` | 2 | 1.00 |
| `exa-agent/medium` | 7 | 0.70 |
| `exa-agent/minimal` | 24 | 0.308 |
| `exa-agent/auto` | 1 | 0.0664 |
| **Total** | **74** | **3.0744** |

74 generations at $3.0744, the key's own total from `GET /agent/runs`, plus 70 plain spans at $0 and no duplicate rows. The effort mix matches the history file. ClickStack is unchanged: there, cost stays in `exa.cost_total` and the deduplicating query above does the counting.

**Seen in the Langfuse UI** (2026-12-20, by the session that runs the stack): the dashboard's Cost by model splits into `exa-agent/low`, `high`, `medium`, `minimal` and `auto`, and the `agent/obs-demo` trace shows $0.074, with $0.012 or $0.025 on each run. Two more fixes came out of looking at the screens:

- **"Unknown" in the Trace names chart.** Langfuse v4 keeps `trace_name` on every observation row, and the run spans carried no trace name, so 40 traces showed as "Unknown". Run spans now carry `langfuse.trace.name` too, and the chart lists every job.
- **The Observations count grew with each push.** Every push writes each observation again (ReplacingMergeTree), and until ClickHouse merges the parts the dashboard counts raw rows: 477 instead of 184. `exa-obs-push` now waits about 20 s for the worker, runs `OPTIMIZE TABLE ... FINAL` on `langfuse.events_core` and `events_full`, and prints `langfuse observation rows after merge: 184` (`EXA_OBS_SKIP_OPTIMIZE=1` skips it). The dashboard then shows 184 observations and 40 traces.

The importer also stopped printing Langfuse's queue response, which echoed the public key and job IDs; it prints the status only.

#### Langfuse's Home charts, fixed

Going through every chart on Langfuse's Home page turned up three more fixes in the importer:

- **Scores sat on one day.** With no `timestamp`, Langfuse stamps a score when it is pushed. Scores now carry the run's end time. An existing score keeps its first timestamp on upsert, so the replayed scores were deleted and pushed again; they now span 14 to 20 December.
- **"Cost by user" and "Traces by user" showed only "Unknown".** Root and run spans now carry `langfuse.user.id` = the lab area (`agent`, `demos`, `options`, `integrations`), so these charts group by area.
- **Run input.** Run spans send `langfuse.observation.input`: label, effort, query and the output schema's field names, never the answer. 141 of 144 runs now have one. The `obs-demo` runs first showed only label and effort, because their result file had not kept the query. `python3 agent/obs_demo.py resave` added the query, schema and input row count from the script's own specs, with no Exa call, and new runs keep them from the start ([#71](https://github.com/litkhai/notes-on-exa/issues/71)).

#### Screens that look wrong but are expected

- "Boolean scores over time" is empty because all four scores are numeric.
- WARNING-level observations are the runs whose status is not `completed`.
- "Cost by type" lists `total` beside `search` and `agentCompute`, because `costDollars` has a `total` key. Total cost is still $3.0744.
- Langfuse Home's "Trace names" shows 1 for every name. Each result file is one trace named after its file, so every name is unique; the chart assumes a live app where the same request name repeats. Grouping by experiment family would fold 41 traces into 29 names, but file names keep each experiment easy to find in the trace list.

### Observability (HyperDX)

HyperDX (ClickStack) is the general observability view over the same ClickHouse: run spans with every attribute, searchable by SQL or Lucene, and dashboards in raw SQL. The screens below were taken on 2026-12-20 over 13 to 20 December, account name hidden.

<figure class="shot"><img src="{{ '/assets/shots/obs-hdx-dashboard-top.webp' | relative_url }}" alt="HyperDX dashboard Exa Agent runs, 13 to 20 December: agent cost $3.1244, 76 runs, $0.0411 per run, schema_satisfied 89.5%, p50 wall 15.2 s, 406 searches; cost by effort over time, stopReason pie, runs by stopReason, cost split by effort"><figcaption>The sample dashboard, top: six numbers, two stacked charts, the stopReason pie and the cost split.</figcaption></figure>

<figure class="shot"><img src="{{ '/assets/shots/obs-hdx-dashboard-effort.webp' | relative_url }}" alt="HyperDX dashboard, middle: wall time by effort, searches and citations per run, grounding level pie, and the by-effort table with runs, cost, p50 wall, searches and the four scores"><figcaption>Middle: time, searches and grounding by effort, and the by-effort table with the Langfuse scores joined in.</figcaption></figure>

<figure class="shot"><img src="{{ '/assets/shots/obs-hdx-dashboard-tables.webp' | relative_url }}" alt="HyperDX dashboard, bottom: top jobs by cost, slowest runs, and recent runs with effort, stop reason, cost, wall time, searches, citations and scores"><figcaption>Bottom: top jobs by cost, the slowest runs, and the most recent runs.</figcaption></figure>

<figure class="shot"><img src="{{ '/assets/shots/obs-hdx-search.webp' | relative_url }}" alt="HyperDX Search on Traces, SpanName exa.agent.run, 13 to 20 December: 148 results, throughput, error rate and duration charts, and the span list"><figcaption>Search, filtered to <code>SpanName:"exa.agent.run"</code>: 148 run spans with throughput, error rate and duration.</figcaption></figure>

<figure class="shot"><img src="{{ '/assets/shots/obs-hdx-trace.webp' | relative_url }}" alt="HyperDX trace view of agent/obs-demo: five spans, total 8.5 s, waterfall of the job and four exa.agent.run spans, and the selected span's top-level attributes"><figcaption>One trace: the <code>agent/obs-demo</code> job and its four runs as a waterfall.</figcaption></figure>

<figure class="shot"><img src="{{ '/assets/shots/obs-hdx-span-attrs.webp' | relative_url }}" alt="The selected span's attributes: exa.cost_counted true, cost_search 0.012, effort minimal, grounding entries, job agent/obs-demo, run_id, scores, status completed, stopReason schema_satisfied, timing rule"><figcaption>The same span's attributes: cost, effort, grounding, run ID, scores, status and the timing rule, all as <code>exa.*</code> keys.</figcaption></figure>

#### Seen in HyperDX

Checked on 2026-12-20 by the session that runs the stack, after the first signup:

- The connection to the shared ClickHouse and the "Traces" source came from `DEFAULT_CONNECTIONS` and `DEFAULT_SOURCES` in `compose.yaml`, with no manual setup.
- Search → Traces, filtered to service `exa-agent-runs`, lists the job and `exa.agent.run` spans, `agent/obs-demo` among them with 4200 ms and 8500 ms runs.
- Because the reader user can also read the `langfuse` database, HyperDX can query Langfuse's own table. In Chart explorer → SQL → Table, as `hyperdx_reader`, this query returns the same five rows as Langfuse's Cost by model (74 runs, $3.0744):

```sql
SELECT provided_model_name AS model, count() AS runs, round(sum(total_cost), 4) AS usd
FROM langfuse.events_full FINAL
WHERE type = 'GENERATION'
GROUP BY model ORDER BY usd DESC
```

Pick Table before running a plain aggregate: switching an existing time-series chart from Builder to SQL fails with "Substitution `intervalSeconds` is not set". HyperDX also warns that the query has no time filter, so the chart's range is ignored; add the `$__timeFilter` macro to apply it.

#### A sample HyperDX dashboard, as code

[`hyperdx/exa-agent-dashboard.json`](https://github.com/litkhai/notes-on-exa/blob/main/integrations/observability/hyperdx/exa-agent-dashboard.json) is a sample dashboard, "Exa Agent runs", with 17 raw-SQL tiles. [`hyperdx/gen_dashboard.py`](https://github.com/litkhai/notes-on-exa/blob/main/integrations/observability/hyperdx/gen_dashboard.py) generates it: edit the tiles there and regenerate. The tiles read runs from `otel.otel_traces`, keeping spans with `exa.cost_counted = 'true'` so each run ID counts once, and scores from `langfuse.scores`.

[`bin/hdx-dashboard.py`](https://github.com/litkhai/notes-on-exa/blob/main/integrations/observability/bin/hdx-dashboard.py) applies it through the ClickStack API v2. It finds the ClickHouse connection by name, calls `/dashboards/validate`, then updates a dashboard with the same name or creates one, so it can be re-run.

```bash
python3 integrations/observability/hyperdx/gen_dashboard.py integrations/observability/hyperdx/exa-agent-dashboard.json
python3 integrations/observability/bin/hdx-dashboard.py
```

It needs a HyperDX Personal API Access Key or an org key, typed at a prompt that does not echo. A 401 means the Ingestion key or an empty paste.

The session that runs the stack applied it and checked all 17 tiles in Chrome on 2026-12-20, over 14 to 21 December:

| Kind | Tiles and what they showed |
|---|---|
| Numbers | Cost $3.0744 · 74 runs · $0.0415 per run · `schema_satisfied` 89.2% · p50 wall 16.8 s · 400 searches |
| Over time | Cost by effort (stacked) · runs by `stopReason` (stacked) |
| Pies | `stopReason`: `schema_satisfied` 66, `iteration_limit_reached` 6, `stopped` 1, `cancelled` 1 · grounding level: per field 27, per row 11, whole list 6, not recorded 30 |
| Bars | Search vs agent-compute cost by effort · wall time p50 and p90 by effort · searches and citations per run by effort |
| Tables | By effort with the four scores · top jobs by cost · slowest runs · the last 50 runs |

The by-effort table:

| Effort | Runs | Cost | p50 wall | Searches per run | `grounded_high_ratio` | `found_ratio` |
|---|---|---|---|---|---|---|
| `low` | 40 | $1.00 | 16.9 s | 3 | 0.977 | 0.445 |
| `high` | 2 | $1.00 | 27.5 s | 60 | — | — |
| `medium` | 7 | $0.70 | 55.7 s | 12 | 1.0 | — |
| `minimal` | 24 | $0.308 | 4.7 s | 3 | 1.0 | — |

The two slowest runs are `medium` runs that ended `iteration_limit_reached`, at 122.6 s and 114.6 s.

Two things the tiles needed:

- **A plain number column.** Number and chart tiles need a non-Nullable float or integer value column. Langfuse's `total_cost` is `Decimal(18,12)` and fails with "No value columns found in result column metadata" until it is cast with `toFloat64`. Nullable values are wrapped in `ifNull`.
- **The dashboard's own parameters.** `{startDateMilliseconds:Int64}`, `{endDateMilliseconds:Int64}` and `{intervalSeconds:Int64}` make the tiles follow the dashboard's time range and granularity.

#### Screens that look wrong but are expected

- HyperDX Search shows a Duration P99 of about 110 hours. A job's root span runs from its first run to its last, and for `account-history` that is 14 to 20 December. Filter on `SpanName:exa.agent.run` for per-run durations; the dashboard already counts runs only.
- HyperDX's Service map and Client sessions are empty. The service map draws links between client and server spans across services, and here there is one service, `exa-agent-runs`, with internal spans. Client sessions is for browser session replay.

After the last push (2026-12-20, after the Input test): Langfuse holds 189 rows, 41 traces, 76 generations at $3.1244 and 105 scores; ClickStack holds 189 spans. Both screens above show those totals.

</div>

<div class="lang" data-lang="ko" markdown="1">

## 한국어

<div class="warn" markdown="1">
**상태: 2026-12-20 실행, 단계는 2027-01-02 추가**

- 이 저장소의 Exa Agent 결과를, ClickHouse 하나를 함께 쓰는 셀프호스팅 Langfuse 와 ClickStack 에 넣었습니다. 새 실행 4개는 전 과정을 거쳤습니다: Exa, 결과 파일, 로더, Langfuse, ClickStack([#67](https://github.com/litkhai/notes-on-exa/issues/67)).
- 새 실행 4개에 Exa $0.074(견적 $0.074, 상한 $0.10, 무료 $10 초과분으로 승인). 저장된 결과와 계정 실행 이력을 넣는 데는 비용이 없었습니다.
- 넣은 뒤 스택에서 SQL 로 확인: 두 도구 모두 trace 40, 실행 span 144, (Langfuse) 점수 99. 그 뒤 스택을 운영하는 세션이 두 화면을 확인했습니다. Langfuse 의 비용·trace 화면과 HyperDX 의 trace 검색·SQL 표에 같은 실행과 비용이 보입니다.
- Langfuse 비용 대시보드에 generation 74개, $3.0744 가 잡힙니다. 이 키의 Agent 합계와 같습니다.
- 코드는 모두 저장소에 있습니다. 실행과 이력 내보내기는 [`agent/obs_demo.py`](https://github.com/litkhai/notes-on-exa/blob/main/agent/obs_demo.py), 스택과 importer 는 [`integrations/observability/`](https://github.com/litkhai/notes-on-exa/tree/main/integrations/observability) 입니다. 돌고 있는 스택은 비공개이고, 호스트와 접근 설정은 뺐습니다.
- 두 도구의 화면은 마지막 두 섹션에 있습니다: [AI Observability (Langfuse)](#ai-observability-langfuse-1), [Observability (HyperDX)](#observability-hyperdx-1).
</div>

### 코드로 된 전 과정

이 페이지의 단계는 모두 저장소의 파일입니다. 실제 호스트, 계정, 키는 하나도 들어 있지 않습니다.

| 단계 | 실행 위치 | 명령 | 파일 |
|---|---|---|---|
| 1. 실행 | 노트북 | `python3 agent/obs_demo.py run` | [`agent/obs_demo.py`](https://github.com/litkhai/notes-on-exa/blob/main/agent/obs_demo.py): 고정 effort 4회, $0.074 |
| 2. 저장 | 노트북 | (같은 명령) | `agent/results/obs-demo.json`: 상태, 멈춘 이유, 비용, 사용량, grounding 수 |
| 3. 이력 내보내기 | 노트북 | `python3 agent/obs_demo.py history` | `agent/results/account-history.json`: 무료 `GET /agent/runs` 로 받은 이 키의 모든 Agent 실행, 숫자만 |
| 4. 스택 띄우기 | 스택 호스트 | `bin/gen-secrets.sh` 후 `bin/dc up -d` | [`compose.yaml`](https://github.com/litkhai/notes-on-exa/blob/main/integrations/observability/compose.yaml), [`clickhouse/init/01-users.sh`](https://github.com/litkhai/notes-on-exa/blob/main/integrations/observability/clickhouse/init/01-users.sh), [`bin/gen-secrets.sh`](https://github.com/litkhai/notes-on-exa/blob/main/integrations/observability/bin/gen-secrets.sh) |
| 5. 넣기 | 노트북, SSH 터널 | `integrations/observability/bin/exa-obs-push --dry-run` 후 `--dry-run` 없이 | [`bin/exa-obs-push`](https://github.com/litkhai/notes-on-exa/blob/main/integrations/observability/bin/exa-obs-push), [`bin/ingest_agent_runs.py`](https://github.com/litkhai/notes-on-exa/blob/main/integrations/observability/bin/ingest_agent_runs.py) |
| 6. 보기 | 브라우저, 터널 | Langfuse 13000 포트, HyperDX 13080 포트, 선택으로 대시보드는 `bin/hdx-dashboard.py` | [`hyperdx/exa-agent-dashboard.json`](https://github.com/litkhai/notes-on-exa/blob/main/integrations/observability/hyperdx/exa-agent-dashboard.json) |

importer 는 `ran_utc` 와 `track` 이 있는 `*/results/*.json` 을 모두 읽으므로, 저장소에 이미 있는 실습 결과도 새 결과와 함께 들어갑니다. 실행 순서와 importer 규칙은 폴더의 [README](https://github.com/litkhai/notes-on-exa/tree/main/integrations/observability) 에 있습니다.

### 요청을 남긴 실행의 Input

결과 기록에 요청이 없는 실행은 Langfuse 에서 "Input: empty object" 로 보였습니다. 2026-12-20 의 새 실행 2개는 요청을 남깁니다([`agent/input_test.py`](https://github.com/litkhai/notes-on-exa/blob/main/agent/input_test.py), $0.05, [#74](https://github.com/litkhai/notes-on-exa/issues/74)). 둘 다 같은 일반적인 질문입니다. 상장사의 최근 90일 C 레벨·VP 레벨 임원 변동을 found / none_found / cannot_verify 판정과 함께 찾습니다. 다른 것은 배치 크기뿐입니다.

| 실행 | effort | input 행 | 비용 | 멈춘 이유 | 서버 시간 | citation | grounding |
|---|---|---|---|---|---|---|---|
| exec-signals-1 | `low` | 1 | $0.025 | `schema_satisfied` | 9.8초 | 2 | 필드별 |
| exec-signals-3 | `low` | 3 | $0.025 | `schema_satisfied` | 13.6초 | 13 | 필드별 |

- 두 실행 모두 `grounded_high_ratio` 1.0 입니다.
- 값이 실행당 고정이라, 행 셋이면 계정당 비용이 $0.025 에서 $0.0083 으로 내려갑니다.
- 결과 파일에는 `query`, `effort`, `outputSchema`, `input_rows`(행이 아니라 개수)와 요약 숫자만 남겼습니다. 답은 남기지 않았습니다.
- Langfuse 의 `agent/input-test` trace 에서 실행 Input 이 `label`, `effort`, `query`, `input_rows`, `schema_fields` 로 보입니다. importer 가 객체 배열 안으로 한 단계 들어가서 `accounts[].verdict`, `accounts[].signals[].type` 처럼 보입니다. 스택을 운영하는 세션이 Chrome 에서 확인했습니다.
- 넣은 뒤 Langfuse 에는 generation 76개, $3.1244 가 잡힙니다.

### 실습 실행 뒤 자동으로 넣기

push 는 결과 파일을 모두 다시 보내고 ID 가 파일 경로에서 나오므로, 다시 넣어도 갱신만 됩니다. 그래서 자동화에 필요한 것은 push 를 시작하는 일과 실패했을 때 메우는 일뿐입니다.

- **저장할 때마다.** [`Lab.save()`](https://github.com/litkhai/notes-on-exa/blob/main/scripts/exa_lab.py) 가 선택적인 저장 뒤 훅을 시작합니다. 로컬 `.env` 의 `EXA_OBS_HOOK` 으로 정하고, 예를 들면 `exa-obs-push --auto` 입니다. 백그라운드에서 돌고 실습은 기다리지 않으므로, 스택이 느리거나 닿지 않아도 Exa 실행이 막히거나 실패하지 않습니다.
- **켜면 검색도.** `EXA_OBS_CALLS` 에 비공개 디렉터리를 주면, 실습 실행기로 부른 `/search`, `/contents`, `/answer`, `/findSimilar` 호출을 그곳에 남기고 같은 방식으로 보냅니다. 서비스 이름은 `exa-search-calls` 입니다. 같은 키라도 다른 곳에서 부른 호출은 남지 않습니다. [자세히](https://github.com/litkhai/notes-on-exa/blob/main/integrations/observability/README.md#검색-호출선택-기본-꺼짐).
- **다른 곳에서 돌린 Agent 실행도.** 스택 호스트의 타이머가 1분마다 무료 `GET /agent/runs` 를 읽어 플레이그라운드, `curl`, SDK 로 돌린 실행을 넣습니다. 브라우저에서 한 검색은 Exa 에 목록 API 나 내보내기가 없어 넣을 수 없습니다. [자세히](https://github.com/litkhai/notes-on-exa/blob/main/integrations/observability/README.md#다른-곳에서-돌린-agent-실행선택).
- **한 번에 하나.** `exa-obs-push --auto` 는 push 를 한 번에 하나만 돌리고 기록을 남깁니다. push 중에 온 저장은 표시만 남기고, 돌고 있는 push 가 한 번 더 돕니다.
- **push 가 실패하면.** pending 표시가 남고 데스크톱 알림이 뜹니다. `exa-obs-push --if-pending` 은 그 표시가 있을 때만 push 하며, 손으로 돌리거나 스케줄에 넣습니다. 다음 push 가 성공해도 표시가 지워집니다.
- **저장소 밖에 두는 것.** 스택이 도는 곳, 닿는 방법, 키를 두는 곳은 환경마다 달라서 저장소에 넣지 않습니다.

2026-12-20 에 유료 Exa 호출이 없는 저장(이력 내보내기)으로 확인했습니다. 훅이 시작됐고, push 가 trace 41개, span 148개, 점수 105개를 넣었으며, 기록은 `ok` 로 끝나고 pending 표시는 남지 않았습니다.

### 전체 output(선택)

이 저장소에는 요약만 남기지만, 나만 읽는 스택에서는 더 보여 줄 수 있습니다. 셀프호스팅하는 이유 가운데 하나입니다. 전체 output 을 켜면 Langfuse 의 실행마다 요약 옆에 요청과 답 전체가 보입니다.

- **무료로 받아 비공개로 둠.** [`fetch_outputs.py`](https://github.com/litkhai/notes-on-exa/blob/main/integrations/observability/bin/fetch_outputs.py) 가 Exa 의 무료 `GET /agent/runs/{id}` 에서 실행 응답 전체를 로컬 비공개 저장소로 받습니다. 그 저장소는 커밋하지 않습니다. `query_withheld` 로 표시된 실행은 건너뜁니다. 지난 실행도 다시 돌릴 필요가 없습니다.
- **요약 옆에 보여 줌.** 실행 Input 은 요약에 `request` 를 더한 것이 됩니다. Output 은 `summary`(상태, 비용, citation, null, grounding confidence, verdict 수)에 `structured`, `answer_text`, `grounding` 을 더한 것이 됩니다.
- **기본은 꺼짐.** 답에 실제 사람 이름이 들어갈 수 있어서, 저장소 코드에서는 꺼 두고 기계마다 켭니다(`EXA_OBS_FULL_OUTPUT=1`).
- **`text` 는 쓰지 않음.** Langfuse 는 최상위 키가 `text` 인 output 을 채팅 말풍선으로 그리고 다른 키를 숨깁니다. 그래서 답은 `answer_text` 로 넣습니다.

시험한 스택에서는 실행 span 148개 중 113개에 전체 output, 118개에 전체 요청이 보입니다. 비용 합계는 그대로 generation 76개, $3.1244 입니다.

### 여기에 게이트웨이가 없는 이유

운영 환경에서는 모델 호출이 LiteLLM 같은 게이트웨이를 거치는 경우가 많습니다. 한곳에서 공급자 키를 들고, 팀별 예산과 속도 제한을 걸고, 모델을 바꾸거나 대체 모델로 넘기고, 모든 호출을 비용과 함께 기록합니다. 기록은 바로 Langfuse 로 보내는 경우가 많습니다. 여기서는 게이트웨이가 프록시만 하나 더할 뿐 해결하는 것이 없습니다.

- **호출하는 쪽 하나, 실행 몇 번.** 실습 스크립트 몇 개가 가끔 Exa Agent 실행을 시작합니다. 나눠 쓰는 키나 팀 예산이 없고, 지출 상한은 실습 장부가 이미 코드로 겁니다(`EXA_BUDGET`).
- **채팅 호출이 아님.** 이것은 Exa Agent API 실행이지 LLM 채팅 호출이 아닌데, 그런 게이트웨이는 주로 채팅 호출을 겨냥합니다.
- **관측에 필요한 것은 저장된 결과에 이미 있음:** 요청, `createdAt` 과 `completedAt`, 비용, 사용량, `stopReason`, grounding.

그래서 결과를 저장하고, 저장 뒤 훅이 넣고(`exa-obs-push --auto`), 실패는 배치가 메웁니다(`--if-pending`). 이것이 게이트웨이의 기록 역할을, 딱 그것만 대신합니다.

게이트웨이나 호출 지점 직접 계측이 맞는 때:

- 실제 사용자가 쓰는 앱이 실시간으로 호출할 때
- 여러 서비스나 사람이 키를 나눠 써서 예산, 제한, 감사를 한곳에서 강제해야 할 때
- 비용 급증이나 오류율을 실시간으로 보고 알림을 받아야 할 때

그때도 게이트웨이만 답은 아닙니다. 여기서 쓴 OTel 속성과 Langfuse 필드를 호출을 감싼 span 에서 그대로 보낼 수 있습니다.

### 왜 두 도구인가

Exa Agent 는 Exa 서버에서 돕니다. 호출하는 쪽에서 실행마다 볼 수 있는 것은 상태와 `stopReason`, 비용, 사용량, 답의 grounding(필드별 confidence 와 citation), 그리고 단계 목록(아래 "실행 안의 단계")입니다. 시스템 메트릭은 없습니다. 필요한 화면은 둘이었습니다.

- **실행을 trace 로, 점수와 함께.** 어떤 작업을 어떤 effort 로, 얼마나 근거 있게 채웠는가. Langfuse 의 trace 와 score 가 이 모양에 맞습니다.
- **임의의 SQL.** effort 별 비용, 멈춘 이유 분포, 점수와 비용의 관계. ClickStack 의 SQL 차트(HyperDX)가 이 일을 합니다.

둘 다 ClickHouse 에 저장하므로 ClickHouse 하나에 DB 두 개 `langfuse`, `otel` 을 두었습니다. 같은 실행이 양쪽에 들어갑니다.

| 구성 요소 | 버전(2026-12-20 확인) | 역할 |
|---|---|---|
| ClickHouse | 26.10.3.7, ClickStack 2.49.0 이 묶는 버전 | 서버 하나, DB 둘 |
| Langfuse web, worker | 4.101.0 | trace, observation, score |
| Postgres, Redis, MinIO | 17.11, 7.2.16, MinIO | Langfuse 메타데이터, 큐, 이벤트 저장소 |
| ClickStack: HyperDX UI, API | 2.49.0, MongoDB 5.0.32 | SQL 차트, trace 검색 |
| ClickStack OTel collector | 2.49.0 | OTLP 를 `otel` DB 로 |

모두 Docker Compose 파일 하나 [`compose.yaml`](https://github.com/litkhai/notes-on-exa/blob/main/integrations/observability/compose.yaml) 로 띄우고 루프백에서만 받습니다. ClickHouse 사용자는 용도마다 하나씩, `langfuse`, `otel_ingest`, SQL 차트용 읽기 전용 `hyperdx_reader` 입니다. 결과는 노트북에서 SSH 터널로 넣고, 수집 키는 넣을 때마다 서버에서 읽어 노트북에는 저장하지 않습니다.

### trace 설계: 작업 1개 = trace, 실행 1개 = span

| Langfuse | OTel span | 담는 것 |
|---|---|---|
| trace | 작업(루트 span) | 결과 파일 하나가 작업 하나 |
| observation | `exa.agent.run`(자식 span) | Agent 실행 하나: 시작과 끝, 상태, 멈춘 이유, 비용, 사용량 |
| score | — | 그 실행에서 계산할 수 있는 것 |

점수 네 개는 Exa 자체의 grounding 에서 나옵니다.

| 점수 | 계산 |
|---|---|
| `grounded_high_ratio` | `confidence: high` 인 grounding 항목 / 전체 항목 |
| `null_fields` | 구조화 출력에서 null 인 값 수 |
| `uncited_fields` | citation 이 없는 grounding 항목 수 |
| `found_ratio` | `verdict` 가 `none_found` 가 아닌 행 / 전체 행 |

**결과 본문은 넣지 않았습니다.** 행에 실제 회사 이름과 사람 이름이 들어갈 수 있어서, trace 에는 숫자, 상태, 공개된 실습 질문만 넣었습니다. 본문이 관측 도구에 들어가면 그 보관 기간과 접근 권한 문제가 함께 따라옵니다.

trace 와 span ID 는 저장소 루트 기준 결과 파일 경로의 해시입니다. 같은 파일을 다시 넣으면 복사본이 생기지 않고 갱신됩니다.

### 실행 안의 단계

2027-01-02 에 추가했습니다. Exa 는 실행마다 이벤트 목록(`GET /agent/runs/{id}/events`)을 남기고, 읽는 것은 무료입니다. 스택 호스트의 타이머([`collect_agent_runs.py`](https://github.com/litkhai/notes-on-exa/blob/main/integrations/observability/bin/collect_agent_runs.py))가 이것을 `exa.agent.run` 아래의 span 으로 만듭니다.

| span | 담는 것 |
|---|---|
| `exa.agent.steps` | 단계 수, 나온 페이지 수(중복 제외) |
| `exa.agent.search`, `exa.agent.contents`, `exa.agent.browse` | 시작과 끝, 나온 페이지 수. Langfuse 에는 Exa 의 짧은 설명, 페이지 제목과 주소도 |
| `exa.agent.code` | Agent 가 실행한 코드: 시작과 끝, 상태 |

계정의 실행 87개 모두, 2026-12-14 것까지 이벤트가 남아 있었습니다. 실습 실행 가운데 effort 별로 7개 이상인 것만 보면:

| effort | 실행 | 시간(중앙값) | 단계(중앙값) | 나온 페이지(중앙값) | 코드를 쓴 실행 |
|---|---|---|---|---|---|
| `minimal` | 24 | 3.9초 | 1 | 10 | 0 |
| `low` | 42 | 14.6초 | 4 | 25.5 | 0 |
| `medium` | 7 | 52.7초 | 10 | 39 | 7 |

effort 마다 질문이 달랐으므로, 이 실행들에 대한 설명일 뿐 벤치마크가 아닙니다.

- **시간은 대부분 단계 사이에 있습니다.** 이벤트 시각으로 보면 세 그룹에서 검색, 페이지 읽기, 코드는 실행 시간의 4~7% 였습니다. 나머지는 모델이 일하는 시간일 가능성이 크지만, 이벤트에 그렇게 나오지는 않습니다.
- **검색어는 보이지 않습니다.** Exa 가 인자를 `{"redacted":true}` 로 보냅니다. 일부 단계에는 "최근 데이터와 엔지니어링 소식 검색" 같은 짧은 설명(원문은 영어)이 있습니다.
- **이것도 없습니다:** 모델의 추론 내용, 어떤 모델인지, 결과 순위를 매긴 방식.
- **단계 수로 비용을 계산하지 마세요.** 검색 단계 수가 `usage.searches` 와 같은 것은 실습 실행 78개 중 17개였습니다. 비용은 `usage` 와 `costDollars` 로 보세요.

### 저장된 결과 다시 넣기

이 저장소에 이미 있는 결과 파일을 Exa 호출 없이 다시 넣었습니다.

| 항목 | 수 |
|---|---|
| trace(결과 파일) | 38 |
| span(Agent 실행) | 66 |
| 점수 | 86: `found_ratio` 27, `grounded_high_ratio` 13, `null_fields` 33, `uncited_fields` 13 |
| `langfuse.events_full` | 104행(루트 38 + 실행 66) |
| `otel.otel_traces` | 104행 |
| 디스크 | `langfuse` 244 KiB, `otel` 57 KiB |

effort 별(HyperDX SQL 차트, 2026-12-20):

| effort | 실행 | 비용(USD) | `found_ratio` 평균 | `grounded_high_ratio` 평균 |
|---|---|---|---|---|
| 기록 없음(Websets, 검색 단계) | 48 | 2.11 | 0.424 | — |
| `medium` | 5 | 0.50 | — | 1.00 |
| `auto` | 2 | 0.46 | — | — |
| `low` | 8 | 0.20 | — | 0.97 |
| `minimal` | 3 | 0.04 | — | 1.00 |

**실행 66개 중 필드별 confidence 가 남아 있던 것은 13개뿐이었습니다.** 저장된 결과 대부분이 실습 페이지용 요약이라, confidence 는 나중에 다시 읽은 파일에서 실행 ID 로 붙여야 했습니다([실행 결과 읽기]({{ '/agent/' | relative_url }}#reading-a-runs-result)). 관측을 나중에 붙이려면 처음부터 실행 응답 전체를 남겨 두어야 합니다.

### 새 실행으로 끝까지

2026-12-20 에 공개 질문, 고정 effort 로 4회(`python3 agent/obs_demo.py run`):

| 실행 | effort | 질문 | 비용 | 시간(초) | null | confidence | 기타 |
|---|---|---|---|---|---|---|---|
| fact | `minimal` | Exa OpenAPI 스펙의 형식과 URL | $0.012 | 4.2 | 0 | high 2 | YAML, JSON, URL 둘 다 맞음 |
| nullable | `minimal` | SQLite 첫 출시 연도, 라이선스, 정규 직원 수(없으면 null) | $0.012 | 8.5 | 1 | high 2 | 직원 수는 요청대로 null |
| rows | `low` | PostgreSQL, Redis, curl 의 최신 안정판(`input.data`) | $0.025 | 4.2 | 0 | high 3 | `found_ratio` 1.0 |
| grounded | `low` | 2026년 11월 발행된 W3C Recommendation | $0.025 | 4.2 | 0 | high 1 | 제목 하나 |

넷 다 `completed`, `schema_satisfied` 로 끝났고 합계 $0.074 입니다. 결과 파일 `agent/results/obs-demo.json` 에는 상태, 멈춘 이유, 비용, 사용량, grounding 수, 그리고 공개 사실인 구조화 답을 남겼습니다.

`exa-obs-push` 로, 먼저 dry run 을 하고 넣었습니다.

```text
traces=40 spans=144 scores=99
runs with each score: {"found_ratio": 28, "grounded_high_ratio": 17, "null_fields": 37, "uncited_fields": 17}
langfuse otel: 200
langfuse scores accepted: 99
clickstack otlp: 200
```

새 파일 두 개가 trace 두 개입니다. 새 span 78개는 새 실행 4개와 아래 계정 이력입니다. 새 점수 13개는 새 실행마다 세 개(`grounded_high_ratio`, `null_fields`, `uncited_fields`)와 rows 실행의 `found_ratio` 하나입니다.

스택에서 SQL 로 다시 읽은 결과(Langfuse: `events_full`, `scores` 를 `FINAL` 로, ClickStack: `otel_traces`):

| | Langfuse | ClickStack |
|---|---|---|
| trace | 40 | 40 |
| `exa.agent.run` span | 144 | 144 |
| 전체 행(루트와 실행) | 184 | 184 |
| 점수 | 99 | — |

`agent/obs-demo` trace 에는 실행 4개, $0.074 가 들어 있고, `grounded_high_ratio` 넷 다 1.0, `null_fields` 평균 0.25(nullable 실행의 null 하나), `uncited_fields` 0, rows 실행의 `found_ratio` 1.0 입니다. 위 표와 같습니다.

### 계정의 실행 이력

대시보드 Usage 페이지는 요청량, 속도 제한, 오류를 CSV 로 내려받게 해 주지만 모두 집계입니다. Request History 는 요청을 하나씩 보여 주지만 내보내기가 없습니다. 대신 무료인 `GET /agent/runs` 가 이 키의 모든 Agent 실행을 effort, 상태, 멈춘 이유, 비용, 사용량, 시각과 함께 돌려줍니다(`python3 agent/obs_demo.py history`). 그 숫자를 `agent/results/account-history.json` 에 남겼고, 출력은 남기지 않았습니다. 목록은 실행마다 요청 전체도 돌려주지만, 질문과 스키마는 질문이 이 저장소가 추적하는 파일에 있을 때만 남겼습니다(76개 중 64개). 나머지 12개는 이 저장소 코드로 만든 실행이 아니라서 `query_withheld` 로 표시했습니다. input 행과 system prompt 는 남기지 않고 행 수만 남깁니다([#71](https://github.com/litkhai/notes-on-exa/issues/71)). 아래 Input 테스트 뒤에 다시 내보내서 지금은 76개, $3.1244 입니다. 이 페이지의 수치는 따로 적지 않으면 첫 내보내기(74개) 기준입니다.

| | |
|---|---|
| 실행 | 74개, 2026-12-14 ~ 2026-12-20 |
| 비용 | $3.0744 |
| effort | `low` 40, `minimal` 24, `medium` 7, `high` 2, `auto` 1 |
| 멈춘 이유 | `schema_satisfied` 66, `iteration_limit_reached` 6, `cancelled` 1, `stopped` 1 |

**실행 ID 74개 중 61개는 실습 파일에도 있습니다.** 그래서 trace 를 가로질러 비용을 합하면 두 번 셉니다. 실행 ID 로 중복을 없애면 이 키의 Agent 이력은 74개, $3.0744 로 이력 파일 합계와 같습니다. 실습 span 9개는 실행 ID 가 없는 요약 기록이라 맞출 수 없습니다. 중복을 없애는 ClickStack 쿼리:

```sql
SELECT uniqExact(SpanAttributes['exa.run_id']) AS runs, round(sum(c), 4) AS usd FROM (
  SELECT SpanAttributes, toFloat64OrZero(SpanAttributes['exa.cost_total']) AS c,
         row_number() OVER (PARTITION BY SpanAttributes['exa.run_id']
                            ORDER BY SpanAttributes['exa.job'] = 'agent/account-history') AS rn
  FROM otel.otel_traces WHERE SpanName = 'exa.agent.run' AND SpanAttributes['exa.run_id'] != '') WHERE rn = 1;
```

**시각.** 로더는 처음에 파일 안의 모든 span 을 그 파일의 `ran_utc` 부터 `wall_s` 초 동안으로 놓아서, 이력 span 74개가 같은 순간에 시작했습니다. 지금은 기록에 `createdAt`, `completedAt` 이 있으면 그것을 쓰고, 작업은 가장 이른 실행에서 시작하며, 어떤 규칙을 썼는지 span 메타데이터에 남깁니다. 이력 span 은 이제 2026-12-14 14:07 부터 2026-12-20 06:08 UTC 까지 흩어져 있습니다.

**Langfuse v4 에서 다시 넣을 때 걸리는 점.** `events_full`, `events_core`(ReplacingMergeTree)의 정렬 키에 `start_time` 이 들어 있어서, span 의 시작 시각이 바뀌면 다시 넣을 때 기존 행을 바꾸지 않고 행이 하나 더 생겼습니다. `FINAL` 을 써도 마찬가지라 실행 행이 144개가 아니라 218개였습니다. 오래된 75행은 지웠습니다. 다시 넣기가 멱등인 것은 span 시각이 그대로일 때뿐이고, 시각 규칙을 바꾸면 예전 행을 지워야 합니다.

### AI Observability (Langfuse)

Langfuse 는 LLM 애플리케이션 관점입니다. 실행마다 input, output, effort 별 비용, 점수가 붙은 generation 하나입니다. 아래 화면은 마지막 push 뒤 2026-12-20 에 찍었고, 계정 이름은 가렸습니다.

<figure class="shot"><img src="{{ '/assets/shots/obs-lf-home.webp' | relative_url }}" alt="Langfuse Home, 환경 replay 와 default, 최근 30일: observation 189개, trace 41개, 수준별 observation, 상위 trace 이름"><figcaption>최근 30일의 Langfuse Home. 결과 파일의 모든 observation 과 trace 입니다.</figcaption></figure>

<figure class="shot"><img src="{{ '/assets/shots/obs-lf-cost-dashboard.webp' | relative_url }}" alt="Langfuse Cost Dashboard: trace 41개, observation 189개, exa-agent/low, high, medium, minimal, auto 별 비용, replay 환경 합계 $3.1244"><figcaption>기본 Cost Dashboard. $3.1244 는 실행 ID 마다 한 번씩 센 키의 Agent 사용액 전체입니다.</figcaption></figure>

<figure class="shot"><img src="{{ '/assets/shots/obs-lf-cost-by-model.webp' | relative_url }}" alt="Langfuse Home 의 Cost and usage: exa-agent effort 별로 나눈 모델별 비용, 토큰 추이"><figcaption>모델별 비용 추이. 모델 이름이 <code>exa-agent/&lt;effort&gt;</code> 라서 effort 별 비용입니다.</figcaption></figure>

<figure class="shot"><img src="{{ '/assets/shots/obs-lf-tracing.webp' | relative_url }}" alt="Langfuse Tracing 표: 최근 실행의 시작 시각, 유형, 이름, trace 이름, input 과 모든 작업이 나오는 필터 패널"><figcaption>Tracing: 작업과 실행마다 한 행. Input 열은 실행의 label, effort, query 입니다.</figcaption></figure>

<figure class="shot"><img src="{{ '/assets/shots/obs-lf-run-input.webp' | relative_url }}" alt="obs-demo 실행 하나를 연 화면: 실행 넷과 비용이 있는 trace 트리, 상태 schema_satisfied 인 low 실행, label, effort, query, input_rows, schema_fields 가 든 input 과 남긴 요청"><figcaption>rows 실행을 연 obs-demo trace. 실행 넷, 모두 $0.074, 실행에 보낸 요청이 보입니다.</figcaption></figure>

<figure class="shot"><img src="{{ '/assets/shots/obs-lf-run-output.webp' | relative_url }}" alt="같은 실행의 output: 상태, stopReason, 비용, 행, citation, grounding confidence, verdict 요약, 구조화된 projects, 답 텍스트"><figcaption>같은 실행의 output. 결과 파일의 요약, 구조화된 답, grounding 항목입니다.</figcaption></figure>

<figure class="shot"><img src="{{ '/assets/shots/obs-lf-timeline.webp' | relative_url }}" alt="trace 타임라인: 8.5초 작업 span 과 비용이 붙은 8.5초, 4.2초 실행 막대 넷"><figcaption>같은 trace 의 타임라인 보기.</figcaption></figure>

<figure class="shot"><img src="{{ '/assets/shots/obs-lf-scores-run.webp' | relative_url }}" alt="실행의 Scores 탭: found_ratio 1.00, uncited_fields 0.00, grounded_high_ratio 1.00, null_fields 0.00, 모두 agent/results/obs-demo.json 에서 재생"><figcaption>그 실행의 점수 넷. 실행 종료 시각으로 찍혀 있습니다.</figcaption></figure>

<figure class="shot"><img src="{{ '/assets/shots/obs-lf-scores.webp' | relative_url }}" alt="Langfuse Scores 표: input-test.json, obs-demo.json 에서 온 grounded_high_ratio, null_fields, uncited_fields, found_ratio 행과 건수 히스토그램"><figcaption>12월 14~20일의 모든 점수.</figcaption></figure>

<figure class="shot"><img src="{{ '/assets/shots/obs-lf-users.webp' | relative_url }}" alt="Langfuse Users: demos trace 18개, options 12개, agent 10개, integrations 1개, 모두 replay 환경"><figcaption>Users: 사용자 ID 가 실습 영역이라 비용과 trace 가 영역별로 묶입니다.</figcaption></figure>

#### Langfuse v4 로 보내기: 레거시 수집 API 대신 OTLP

Langfuse v4 는 기본으로 `events_only` 모드로 쓰고, 이 모드에서 레거시 `POST /api/public/ingestion` 은 400 을 돌려줬습니다. 로더는 OTLP 엔드포인트를 씁니다.

```text
POST /api/public/otel/v1/traces
Authorization: Basic base64(public_key:secret_key)
x-langfuse-ingestion-version: 4
```

- Langfuse 는 span 속성 `langfuse.trace.*`, `langfuse.observation.*` 를 읽습니다: trace 이름, 태그, input, output, metadata. 실행 span 을 포함해 모든 span 에 trace 이름을 붙입니다(아래 Trace names 수정 참고).
- span 의 `startTimeUnixNano`, `endTimeUnixNano` 가 실행 시각이 되므로, 다시 넣은 실행도 원래 시각을 유지합니다.
- 점수는 따로 `POST /api/public/scores` 로, 실행 span 의 `observationId` 를 붙여 보냅니다.

같은 span 을 Langfuse 전용 속성만 빼고 ClickStack collector 에도 OTLP 로 보냅니다. importer [`ingest_agent_runs.py`](https://github.com/litkhai/notes-on-exa/blob/main/integrations/observability/bin/ingest_agent_runs.py) 는 표준 라이브러리만 쓰는 Python 파일 하나입니다. ClickStack 의 `otel_traces` 는 일반 MergeTree 라서, push 래퍼가 다시 보낼 trace 의 행을 먼저 지웁니다.

#### Langfuse 의 비용: 실행을 generation 으로

처음 넣었을 때 Langfuse 대시보드에는 비용이 잡히지 않았습니다. Langfuse 의 OpenTelemetry 문서(2026-12-20 확인)는 `cost`, `usage`, `model` 을 generation 전용으로 적고 있습니다. 비용은 `generation`, `embedding` observation 의 `langfuse.observation.cost_details`(또는 `gen_ai.usage.cost`)에서만 셉니다. importer 는 비용을 메타데이터에만 넣은 일반 span 으로 보내고 있었습니다. 이제 실행은 Langfuse 에 generation 으로 가며 다음을 붙입니다.

- `langfuse.observation.type`: `generation`
- `langfuse.observation.cost_details`: Exa 의 `costDollars` 그대로(`total`, `agentCompute`, `search`), USD
- `langfuse.observation.usage_details`: Exa 의 `usage`(`searches`, `agentComputeUnits`)
- `langfuse.observation.model.name`: `exa-agent/<effort>`. 모델별 분류가 곧 effort 별 분류가 됩니다

실습 파일과 이력에 함께 있는 실행은 한 번만 세야 하므로, 가장 이른 파일의 사본만 비용을 가집니다. effort 가 없으면 이력 사본에서 채웁니다. 실행 ID 가 없는 요약 기록 9개는 비용을 메타데이터에만 둔 일반 span 으로 남습니다. `langfuse.events_full` 을 `FINAL` 로 다시 읽은 결과:

| 모델 | 실행 | 비용(USD) |
|---|---|---|
| `exa-agent/low` | 40 | 1.00 |
| `exa-agent/high` | 2 | 1.00 |
| `exa-agent/medium` | 7 | 0.70 |
| `exa-agent/minimal` | 24 | 0.308 |
| `exa-agent/auto` | 1 | 0.0664 |
| **합계** | **74** | **3.0744** |

generation 74개, $3.0744 로 `GET /agent/runs` 의 키 합계와 같고, 그 밖에 $0 인 일반 span 70개가 있으며 중복 행은 없습니다. effort 구성도 이력 파일과 같습니다. ClickStack 은 그대로입니다. 거기서는 비용이 `exa.cost_total` 에 남고, 위의 중복 제거 쿼리로 셉니다.

**Langfuse 화면에서 확인한 것**(2026-12-20, 스택을 운영하는 세션이 확인): 대시보드의 Cost by model 이 `exa-agent/low`, `high`, `medium`, `minimal`, `auto` 로 나뉘고, `agent/obs-demo` trace 에 $0.074, 실행마다 $0.012 또는 $0.025 가 보입니다. 화면을 보면서 두 가지를 더 고쳤습니다.

- **Trace names 차트의 "Unknown".** Langfuse v4 는 observation 행마다 `trace_name` 을 두는데, 실행 span 에 trace 이름이 없어서 trace 40개가 "Unknown" 으로 보였습니다. 이제 실행 span 에도 `langfuse.trace.name` 을 붙여 차트에 모든 작업 이름이 나옵니다.
- **push 할 때마다 늘어나는 Observations 수.** push 할 때마다 observation 을 다시 쓰고(ReplacingMergeTree), ClickHouse 가 part 를 합치기 전까지 대시보드는 원시 행을 셉니다. 184 대신 477 이 보였습니다. 이제 `exa-obs-push` 가 worker 를 20초쯤 기다린 뒤 `langfuse.events_core`, `events_full` 에 `OPTIMIZE TABLE ... FINAL` 을 돌리고 `langfuse observation rows after merge: 184` 를 출력합니다(`EXA_OBS_SKIP_OPTIMIZE=1` 이면 건너뜀). 그 뒤 대시보드는 observation 184개, trace 40개를 보여 줍니다.

importer 는 공개 키와 작업 ID 가 섞여 있던 Langfuse 큐 응답을 더 이상 출력하지 않고, 상태만 출력합니다.

#### Langfuse Home 차트 고치기

Langfuse Home 의 차트를 하나씩 보면서 importer 를 세 군데 더 고쳤습니다.

- **점수가 하루에 몰림.** `timestamp` 가 없으면 Langfuse 는 넣은 시각으로 점수를 찍습니다. 이제 점수에 실행 종료 시각을 붙입니다. 기존 점수는 upsert 해도 처음 시각을 유지하므로, 재생 점수를 지우고 다시 넣었습니다. 이제 12월 14~20일에 걸쳐 있습니다.
- **"Cost by user", "Traces by user" 가 "Unknown" 뿐.** 루트와 실행 span 에 `langfuse.user.id` = 실습 영역(`agent`, `demos`, `options`, `integrations`)을 붙여, 이 차트들이 영역별로 나뉩니다.
- **실행 input.** 실행 span 이 `langfuse.observation.input` 으로 label, effort, query, 출력 스키마 필드 이름을 보냅니다. 답은 넣지 않습니다. 실행 144개 중 141개에 input 이 생겼습니다. `obs-demo` 실행은 처음에 결과 파일에 질문이 없어서 label 과 effort 만 보였습니다. `python3 agent/obs_demo.py resave` 가 Exa 호출 없이 스크립트의 질문 정의에서 질문, 스키마, input 행 수를 채웠고, 새 실행은 처음부터 남깁니다([#71](https://github.com/litkhai/notes-on-exa/issues/71)).

#### 틀려 보이지만 정상인 화면

- "Boolean scores over time" 은 점수 넷이 모두 숫자형이라 비어 있습니다.
- WARNING 수준 observation 은 상태가 `completed` 가 아닌 실행입니다.
- "Cost by type" 에 `search`, `agentCompute` 옆에 `total` 이 나오는 것은 `costDollars` 에 `total` 키가 있어서입니다. 총비용은 그대로 $3.0744 입니다.
- Langfuse Home 의 "Trace names" 는 모든 이름이 1 입니다. 결과 파일 하나가 파일 이름을 딴 trace 하나라 이름이 모두 다르기 때문입니다. 이 차트는 같은 요청 이름이 반복되는 운영 앱을 전제합니다. 실험 계열로 묶으면 trace 41개가 이름 29개로 줄지만, 파일 이름을 그대로 두어야 trace 목록에서 실험을 찾기 쉽습니다.

### Observability (HyperDX)

HyperDX(ClickStack)는 같은 ClickHouse 위의 일반 관측 관점입니다. 실행 span 의 모든 속성을 SQL 이나 Lucene 으로 찾고, 대시보드는 raw SQL 로 만듭니다. 아래 화면은 2026-12-20 에 12월 13~20일 범위로 찍었고, 계정 이름은 가렸습니다.

<figure class="shot"><img src="{{ '/assets/shots/obs-hdx-dashboard-top.webp' | relative_url }}" alt="HyperDX 대시보드 Exa Agent runs, 12월 13~20일: Agent 비용 $3.1244, 실행 76, 실행당 $0.0411, schema_satisfied 89.5%, 시간 중앙값 15.2초, 검색 406회, effort 별 비용 추이, stopReason 파이, stopReason 별 실행, effort 별 비용 구성"><figcaption>샘플 대시보드 위쪽: 숫자 여섯, 누적 차트 둘, stopReason 파이, 비용 구성.</figcaption></figure>

<figure class="shot"><img src="{{ '/assets/shots/obs-hdx-dashboard-effort.webp' | relative_url }}" alt="HyperDX 대시보드 가운데: effort 별 시간, 실행당 검색과 citation, grounding 수준 파이, 실행, 비용, 시간 중앙값, 검색, 점수 넷이 든 effort 별 표"><figcaption>가운데: effort 별 시간, 검색, grounding 과 Langfuse 점수를 붙인 effort 별 표.</figcaption></figure>

<figure class="shot"><img src="{{ '/assets/shots/obs-hdx-dashboard-tables.webp' | relative_url }}" alt="HyperDX 대시보드 아래쪽: 비용 상위 작업, 가장 느린 실행, effort, 종료 이유, 비용, 시간, 검색, citation, 점수가 든 최근 실행"><figcaption>아래쪽: 비용 상위 작업, 가장 느린 실행, 최근 실행.</figcaption></figure>

<figure class="shot"><img src="{{ '/assets/shots/obs-hdx-search.webp' | relative_url }}" alt="HyperDX Search, Traces, SpanName exa.agent.run, 12월 13~20일: 결과 148개, 처리량, 오류율, 시간 차트와 span 목록"><figcaption><code>SpanName:"exa.agent.run"</code> 으로 거른 Search: 실행 span 148개와 처리량, 오류율, 시간.</figcaption></figure>

<figure class="shot"><img src="{{ '/assets/shots/obs-hdx-trace.webp' | relative_url }}" alt="agent/obs-demo 의 HyperDX trace 화면: span 다섯, 총 8.5초, 작업과 exa.agent.run span 넷의 폭포 차트, 고른 span 의 최상위 속성"><figcaption>trace 하나: <code>agent/obs-demo</code> 작업과 실행 넷의 폭포 차트.</figcaption></figure>

<figure class="shot"><img src="{{ '/assets/shots/obs-hdx-span-attrs.webp' | relative_url }}" alt="고른 span 의 속성: exa.cost_counted true, cost_search 0.012, effort minimal, grounding 항목, job agent/obs-demo, run_id, 점수, status completed, stopReason schema_satisfied, timing 규칙"><figcaption>같은 span 의 속성: 비용, effort, grounding, 실행 ID, 점수, 상태, timing 규칙이 모두 <code>exa.*</code> 키로 있습니다.</figcaption></figure>

#### HyperDX 에서 확인한 것

스택을 운영하는 세션이 첫 가입 뒤 2026-12-20 에 확인했습니다.

- 공유 ClickHouse 연결과 "Traces" 소스는 `compose.yaml` 의 `DEFAULT_CONNECTIONS`, `DEFAULT_SOURCES` 로 자동으로 만들어졌고, 손으로 설정할 것은 없었습니다.
- Search → Traces 에서 서비스 `exa-agent-runs` 로 거르면 작업 span 과 `exa.agent.run` span 이 나오고, 그중 `agent/obs-demo` 의 실행이 4200 ms, 8500 ms 로 보입니다.
- 읽기 사용자가 `langfuse` DB 도 읽을 수 있어서, HyperDX 에서 Langfuse 의 테이블을 바로 조회할 수 있습니다. Chart explorer → SQL → Table 에서 `hyperdx_reader` 로 아래 쿼리를 돌리면 Langfuse 의 Cost by model 과 같은 다섯 행(실행 74개, $3.0744)이 나옵니다.

```sql
SELECT provided_model_name AS model, count() AS runs, round(sum(total_cost), 4) AS usd
FROM langfuse.events_full FINAL
WHERE type = 'GENERATION'
GROUP BY model ORDER BY usd DESC
```

단순 집계를 돌릴 때는 먼저 Table 을 고르세요. 기존 시계열 차트를 Builder 에서 SQL 로 바꾸면 "Substitution `intervalSeconds` is not set" 으로 실패합니다. 시간 필터가 없는 쿼리라 차트의 기간이 무시된다는 경고도 뜨는데, 기간을 적용하려면 `$__timeFilter` 매크로를 넣으면 됩니다.

#### 코드로 된 샘플 HyperDX 대시보드

[`hyperdx/exa-agent-dashboard.json`](https://github.com/litkhai/notes-on-exa/blob/main/integrations/observability/hyperdx/exa-agent-dashboard.json) 은 raw SQL 타일 17개로 된 샘플 대시보드 "Exa Agent runs" 입니다. [`hyperdx/gen_dashboard.py`](https://github.com/litkhai/notes-on-exa/blob/main/integrations/observability/hyperdx/gen_dashboard.py) 가 이 파일을 만들므로, 타일은 생성기에서 고치고 다시 만듭니다. 타일은 실행을 `otel.otel_traces` 에서 읽되 `exa.cost_counted = 'true'` 인 span 만 써서 실행 ID 를 한 번씩만 세고, 점수는 `langfuse.scores` 에서 읽습니다.

[`bin/hdx-dashboard.py`](https://github.com/litkhai/notes-on-exa/blob/main/integrations/observability/bin/hdx-dashboard.py) 가 ClickStack API v2 로 적용합니다. ClickHouse 연결을 이름으로 찾고 `/dashboards/validate` 를 부른 뒤, 같은 이름의 대시보드가 있으면 갱신하고 없으면 만들어서 다시 돌려도 됩니다.

```bash
python3 integrations/observability/hyperdx/gen_dashboard.py integrations/observability/hyperdx/exa-agent-dashboard.json
python3 integrations/observability/bin/hdx-dashboard.py
```

HyperDX Personal API Access Key 나 조직 키가 필요하고, 입력은 화면에 보이지 않습니다. 401 이 나오면 Ingestion 키를 넣었거나 붙여넣기가 빈 것입니다.

스택을 운영하는 세션이 2026-12-20 에 적용하고, 12월 14~21일 범위로 타일 17개를 모두 Chrome 에서 확인했습니다.

| 종류 | 타일과 결과 |
|---|---|
| 숫자 | 비용 $3.0744 · 실행 74 · 실행당 $0.0415 · `schema_satisfied` 89.2% · 시간 중앙값 16.8초 · 검색 400회 |
| 추이 | effort 별 비용(누적) · `stopReason` 별 실행(누적) |
| 파이 | `stopReason`: `schema_satisfied` 66, `iteration_limit_reached` 6, `stopped` 1, `cancelled` 1 · grounding 수준: 필드별 27, 행별 11, 목록 전체 6, 기록 없음 30 |
| 막대 | effort 별 검색 대 agent compute 비용 · effort 별 시간 p50, p90 · effort 별 실행당 검색 수와 citation 수 |
| 표 | 점수 넷을 붙인 effort 별 표 · 비용 상위 작업 · 가장 느린 실행 · 최근 실행 50개 |

effort 별 표:

| effort | 실행 | 비용 | 시간 중앙값 | 실행당 검색 | `grounded_high_ratio` | `found_ratio` |
|---|---|---|---|---|---|---|
| `low` | 40 | $1.00 | 16.9초 | 3 | 0.977 | 0.445 |
| `high` | 2 | $1.00 | 27.5초 | 60 | — | — |
| `medium` | 7 | $0.70 | 55.7초 | 12 | 1.0 | — |
| `minimal` | 24 | $0.308 | 4.7초 | 3 | 1.0 | — |

가장 느린 두 실행은 `iteration_limit_reached` 로 끝난 `medium` 실행으로, 122.6초와 114.6초입니다.

타일을 만들 때 필요했던 두 가지:

- **단순한 숫자 열.** 숫자, 차트 타일은 Nullable 이 아닌 float 나 정수 값 열이 있어야 합니다. Langfuse 의 `total_cost` 는 `Decimal(18,12)` 라서 `toFloat64` 로 바꾸기 전까지 "No value columns found in result column metadata" 로 실패합니다. Nullable 값은 `ifNull` 로 감쌉니다.
- **대시보드 자체의 매개변수.** `{startDateMilliseconds:Int64}`, `{endDateMilliseconds:Int64}`, `{intervalSeconds:Int64}` 를 써야 타일이 대시보드의 기간과 간격을 따릅니다.

#### 틀려 보이지만 정상인 화면

- HyperDX Search 의 Duration P99 가 약 110시간입니다. 작업의 루트 span 은 첫 실행부터 마지막 실행까지이고, `account-history` 는 12월 14일부터 20일까지입니다. 실행별 시간을 보려면 `SpanName:exa.agent.run` 으로 거르세요. 대시보드는 이미 실행만 셉니다.
- HyperDX 의 Service map 과 Client sessions 는 비어 있습니다. Service map 은 여러 서비스 사이의 client, server span 연결을 그리는데, 여기는 내부 span 만 있는 서비스 `exa-agent-runs` 하나입니다. Client sessions 는 브라우저 세션 재생용입니다.

마지막 push 뒤(2026-12-20, Input 테스트 뒤) Langfuse 에는 행 189개, trace 41개, generation 76개($3.1244), 점수 105개, ClickStack 에는 span 189개가 있습니다. 위의 두 화면도 이 합계를 보여 줍니다.

</div>

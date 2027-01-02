# Exa Agent runs in Langfuse and ClickStack

## English

Code for [Agent runs in Langfuse and ClickStack](https://exa.litkhai.dev/integrations/langfuse-clickstack/). No file here names a real host, account or key: the stack host comes from environment variables, and secrets are generated on that host.

Verified on 2026-12-20 against Langfuse 4.101.0, ClickStack 2.49.0 and ClickHouse 26.10.3.7: 40 jobs, 144 runs and 99 scores. Langfuse shows 74 generations carrying $3.0744.

| File | Runs on | What it does |
|---|---|---|
| `compose.yaml` | Stack host | ClickHouse (databases `langfuse` and `otel`), Langfuse web and worker with Postgres, Redis and MinIO, HyperDX with MongoDB, and the ClickStack OTel collector. Every port listens on 127.0.0.1 |
| `clickhouse/init/01-users.sh` | ClickHouse, first start | Creates both databases and three users: `langfuse`, `otel_ingest` and `hyperdx_reader` (readonly=2) |
| `bin/gen-secrets.sh` | Stack host, once | Writes `secrets/stack.env` (mode 600, gitignored). Needs `LF_USER_EMAIL` |
| `bin/dc` | Stack host | `docker compose --env-file secrets/stack.env "$@"` |
| `bin/ingest_agent_runs.py` | Stack host; the push wrapper fetches it | Turns `*/results/*.json` into traces, run spans and scores. Sends them to Langfuse (OTLP and the scores API) and to the collector |
| `bin/ingest_search_calls.py` | Stack host; the push wrapper fetches it | Sends the private log of `/search`, `/contents`, `/answer` and `/findSimilar` calls as traces, service `exa-search-calls` |
| `bin/collect_agent_runs.py`, `systemd/` | Stack host, every minute | Opt-in: loads Agent runs made outside the labs, from the free `GET /agent/runs`, and the steps inside every run |
| `hyperdx/gen_dashboard.py` | Anywhere | Generates the dashboard JSON. Edit tiles here, then run `python3 hyperdx/gen_dashboard.py hyperdx/exa-agent-dashboard.json` |
| `hyperdx/exa-agent-dashboard.json` | HyperDX | Sample dashboard "Exa Agent runs": 17 raw-SQL tiles. Runs come from `otel.otel_traces` where `exa.cost_counted = 'true'` (one row per run ID); scores come from `langfuse.scores` |
| `bin/hdx-dashboard.py` | Stack host, or the laptop through the tunnel | Validates, then creates or updates that dashboard through the ClickStack API v2 (`/api/api/v2` on the app port). Needs a HyperDX Personal API Access Key or an org key, read from `HDX_API_KEY` or asked for without echo; the Ingestion API key returns 401 |
| `bin/fetch_outputs.py` | Your laptop | Opt-in: keeps each run's full response (free `GET /agent/runs/{id}`) in a private local store for the importer. Off by default |
| `bin/exa-obs-push` | Your laptop | Opens an SSH tunnel to the host's ports and reads the keys from the host for one run. Deletes the ClickStack rows of the traces it is about to re-send, then runs the importer |

The Exa side lives in [`agent/obs_demo.py`](../../agent/obs_demo.py):

- `run` makes four fixed-effort runs, about $0.074.
- `history` saves every Agent run on the key from the free `GET /agent/runs`, numbers only.

### Order

```bash
# Exa: make runs and export the key's run history (from the repo root)
python3 agent/obs_demo.py run
python3 agent/obs_demo.py history

# Stack host: copy this folder there, then
LF_USER_EMAIL=you@example.com bin/gen-secrets.sh
bin/dc up -d

# Laptop, from the repo root
export EXA_OBS_HOST=<ssh host> EXA_OBS_DIR=<this folder on that host>
integrations/observability/bin/exa-obs-push --dry-run
integrations/observability/bin/exa-obs-push

# Optional: the HyperDX dashboard (HyperDX port reachable on 13080)
python3 integrations/observability/hyperdx/gen_dashboard.py integrations/observability/hyperdx/exa-agent-dashboard.json
python3 integrations/observability/bin/hdx-dashboard.py --validate-only
python3 integrations/observability/bin/hdx-dashboard.py
```

### Automatic push after each lab run

A push replays every result file, and IDs come from file paths, so pushing is idempotent. Automation therefore only has to start a push and tolerate failure.

- **Hook:** when `EXA_OBS_HOOK` is set in the local, untracked `.env` (for example `EXA_OBS_HOOK=<path>/exa-obs-push --auto`), `Lab.save()` in `scripts/exa_lab.py` starts that command after it writes a result file. It runs detached and the lab does not wait, so a slow or unreachable stack never blocks or fails an Exa run.
- **`exa-obs-push --auto`:** runs one push at a time (a lock directory) and logs to `~/.cache/exa-obs/push.log`. On failure it leaves a pending mark in `~/.cache/exa-obs/` and shows a desktop notification. A request that arrives while a push runs only leaves the mark; the running push sees it and goes again.
- **Batch fallback:** `exa-obs-push --if-pending` pushes only when the mark exists. Run it by hand or from a schedule of your choice (cron, launchd). The next successful push after a lab save also clears the mark.
- **Kept out of the repository:** where the stack lives, how the tunnel opens and where the ingest keys are read from are environment-specific. Set them through `EXA_OBS_HOST`, `EXA_OBS_DIR` and your SSH config.

### Search calls (opt-in, off by default)

The result files keep Agent runs but not the request of a plain search, so `ingest_agent_runs.py` never sent searches. A separate private log covers them.

- **Turn it on:** set `EXA_OBS_CALLS` in `.env` to a directory outside the repository, for example `~/.cache/exa-obs/calls`, which is also where `exa-obs-push` looks by default. `Lab.call()` refuses a path inside the repository.
- **What is logged:** each `/search`, `/contents`, `/answer` and `/findSimilar` call, with its request, status, start time, latency, cost, and the title, URL, date and a 400-character excerpt of each result. Agent, Websets and Monitor calls are left out, so no Agent run is counted twice.
- **What is sent:** one trace per lab process and one `exa.<endpoint>` generation per call, with model `exa-search/<type>` and measured times. A failed call is an ERROR.
- **When:** after `Lab.save()`, or when the process ends if something is still unsent.
- **Work that should stay out of the public ledger:** `python3 scripts/exa_call.py JOB /search '{"query": "..."}'`, or `Lab("research", "JOB", private=True)`. Its ledger and result file go to `EXA_OBS_CALLS`. `EXA_BUDGET` caps the public and private ledgers together.
- **Not covered:** calls that do not go through `scripts/exa_lab.py`, such as a plain `curl`, an SDK script or an MCP client using the same API key.

Run on 2026-12-25 with one `lite` search ($0.004): one trace and one call arrived in both tools, and a second push added no rows.

### Agent runs made elsewhere (opt-in)

Runs started in the playground, with `curl` or from an SDK leave no result file here. Exa lists them, so a timer on the stack host can load them.

- **What it does:** `bin/collect_agent_runs.py` reads the newest 20 runs from the free `GET /agent/runs`, drops those ClickStack already holds, and sends the rest through the importer. Each run is one trace, `account/agent-run`.
- **Every minute:** it sends nothing unless there is a finished run it has not seen. A failed tick is made up by the next one. Runs older than 30 days are left alone.
- **No double counting:** when a lab later pushes the same run, the copy loaded here is deleted from both tools.
- **Steps:** every loaded run, a lab's too, gets the searches, page reads and code runs from `GET /agent/runs/{id}/events` as child spans. Older runs are filled in at 25 per tick. Page titles and URLs go to Langfuse only.
- **Nothing kept on disk:** a run passes through a temporary directory that is deleted at the end. Full requests and answers are sent to Langfuse, so use it only with a stack you alone can read.
- **Not covered:** searches made in the browser. Request History shows them, but Exa offers no list or export.

```bash
# Laptop: copy the Exa key to the stack host without showing it
grep '^EXA_API_KEY=' .env | ssh "$EXA_OBS_HOST" "umask 077; cat > '$EXA_OBS_DIR/secrets/exa.env'"

# Stack host, in this folder
bin/collect_agent_runs.py --dry-run
mkdir -p ~/.config/systemd/user
for f in service timer; do sed "s#STACK_DIR#$PWD#g" systemd/exa-obs-collect.$f > ~/.config/systemd/user/exa-obs-collect.$f; done
systemctl --user daemon-reload && systemctl --user enable --now exa-obs-collect.timer
loginctl enable-linger   # keep it running after you log out
```

Run on 2027-01-02: five such runs are in both tools. One of them was then deleted from ClickStack, and the timer loaded it again 26 seconds later, with no duplicate rows. Deleting a duplicate after a lab push was tested only against fake services.

### Full output (opt-in, off by default)

Result files in this repository keep summary numbers only. A stack that only you can read can also show each run's full request and answer:

- `bin/fetch_outputs.py RESULTS_ROOT [OUTDIR]` saves each run's full response, fetched with the free `GET /agent/runs/{id}`, to a private local store (`~/.cache/exa-obs/outputs/<run_id>.json`, mode 600, never committed). It skips runs that the history export marks `query_withheld`.
- With `EXA_OBS_FULL_OUTPUT=1`, `exa-obs-push` runs the fetch before the import and sets `EXA_OBS_OUTPUTS`. The importer then sends:
  - Input: the summary plus `request`.
  - Output: `summary` (status, cost, citations, leaves, nulls, grounding confidence, uncited entries, verdict counts), `structured`, `answer_text` and `grounding`.
- It is off by default, because answers can hold real people's names.
- Langfuse renders an output with a top-level `text` key as a chat bubble and hides the other keys, so the answer text is sent as `answer_text`.

### What the importer decides

- **Traces and spans:** one result file is one trace (a job), and each run record is one child span, `exa.agent.run`.
- **Span times:** a span takes the run's `createdAt` and `completedAt` when the record has them. Otherwise it takes the file's `ran_utc` plus `wall_s`. A job starts at its earliest run.
- **Trace name on every run:** each run span also carries `langfuse.trace.name`. Langfuse v4 keeps `trace_name` on each observation row, so without it the run rows show as "Unknown" in the Trace names chart.
- **Cost:** each run goes to Langfuse as a generation, because Langfuse counts cost only on generation and embedding observations. The generation carries:
  - `langfuse.observation.cost_details`: USD, from `costDollars`
  - `usage_details`: from `usage`
  - model: `exa-agent/<effort>`
- **Duplicate runs:** a `run_id` can appear in a lab file and in the history. Only the copy from the earliest file carries cost. Records without `run_id` keep their cost in metadata but are not counted, so the counted cost equals the key's ledger.
- **Input:** when a run record keeps its request, the run's Langfuse input is its `label`, `effort`, `query` (first 500 characters) and the field names of its output schema; never the answer. A job with no job-level query takes the list of its runs' inputs.
- **Scores:** `grounded_high_ratio`, `null_fields`, `uncited_fields` and `found_ratio`. Only numbers and status are sent, never result rows.
- **IDs:** trace and span IDs are hashes of paths relative to the root, so re-running updates rather than duplicates. Always pass the same root.

### HyperDX raw-SQL tiles

- A number or chart tile needs a non-Nullable float or integer value column. A `Decimal` (Langfuse's `total_cost` is `Decimal(18,12)`) fails with "No value columns found in result column metadata": cast with `toFloat64`, and wrap Nullable values in `ifNull`.
- A 401 from `hdx-dashboard.py` means the wrong key type (the Ingestion key) or an empty paste: the prompt does not echo.
- Use `{startDateMilliseconds:Int64}`, `{endDateMilliseconds:Int64}` and `{intervalSeconds:Int64}` so tiles follow the dashboard's time range and granularity.
- `hdx-dashboard.py` finds the connection by name, calls `/dashboards/validate`, then updates a dashboard with the same name (PUT) or creates one (POST), so it can be re-run.

### Langfuse display fixes

- **Score time:** scores carry `timestamp` = the run's end time. Without it Langfuse stamps them at push time and every score chart sits on one day. An existing score keeps its first timestamp on upsert, so restamping means deleting the replayed scores first (`DELETE FROM langfuse.scores WHERE comment LIKE 'replayed from %'`) and pushing again.
- **User:** `langfuse.user.id` is the lab area (`agent`, `demos`, `options`, `integrations`) on root and run spans, so the Home "Cost by user" and "Traces by user" charts group by area instead of "Unknown".
- **Input effort:** a run's input falls back to the effort the importer computed when the record has none.
- **Not bugs:** "Boolean scores over time" is empty because all four scores are numeric. WARNING-level observations are the runs whose status is not `completed`. "Cost by type" lists `total` beside `search` and `agentCompute` because `costDollars` has a `total` key; total cost is still $3.0744.

### Replay catches

- **ClickStack duplicates:** `otel.otel_traces` is a plain MergeTree, so a re-send doubles the rows. The push wrapper deletes those traces' rows first.
- **Langfuse leftovers:** Langfuse v4's `events_full` and `events_core` include `start_time` in the sorting key. If a span's start time changes between pushes, the old row stays. After changing a timing rule, delete the rows at the old start time.
- **Observation counts after a push:** every push writes each Langfuse observation again (ReplacingMergeTree). Until the parts merge, dashboard counts that read raw rows over-count; 477 showed instead of 184. The push wrapper waits for the worker (`EXA_OBS_SETTLE_S`, default 20 s), then runs `OPTIMIZE TABLE ... FINAL` on `langfuse.events_core` and `events_full` and prints the row count. `EXA_OBS_SKIP_OPTIMIZE=1` turns this off.
- **Legacy ingestion:** in `events_only` mode, Langfuse v4 returns 400 on the legacy `/api/public/ingestion`. Use `/api/public/otel/v1/traces` with `x-langfuse-ingestion-version: 4`.

## 한국어

[Agent runs in Langfuse and ClickStack](https://exa.litkhai.dev/integrations/langfuse-clickstack/) 의 코드입니다. 여기에는 실제 호스트, 계정, 키가 하나도 없습니다. 스택 호스트는 환경 변수로 받고, 비밀값은 그 호스트에서 만듭니다.

2026-12-20 에 Langfuse 4.101.0, ClickStack 2.49.0, ClickHouse 26.10.3.7 로 확인했습니다. 작업 40개, 실행 144개, 점수 99개가 들어갔고, Langfuse 에서는 generation 74개에 $3.0744 가 잡힙니다.

| 파일 | 실행 위치 | 하는 일 |
|---|---|---|
| `compose.yaml` | 스택 호스트 | ClickHouse(DB `langfuse`, `otel`), Langfuse web, worker 와 Postgres, Redis, MinIO, HyperDX 와 MongoDB, ClickStack OTel collector. 모든 포트는 127.0.0.1 에서만 받음 |
| `clickhouse/init/01-users.sh` | ClickHouse 첫 시작 | DB 두 개와 사용자 셋 `langfuse`, `otel_ingest`, `hyperdx_reader`(readonly=2) 를 만듦 |
| `bin/gen-secrets.sh` | 스택 호스트, 한 번 | `secrets/stack.env`(권한 600, gitignore) 작성. `LF_USER_EMAIL` 필요 |
| `bin/dc` | 스택 호스트 | `docker compose --env-file secrets/stack.env "$@"` |
| `bin/ingest_agent_runs.py` | 스택 호스트, push 래퍼가 가져감 | `*/results/*.json` 을 trace, 실행 span, 점수로 바꿔 Langfuse(OTLP 와 scores API)와 collector 로 보냄 |
| `bin/ingest_search_calls.py` | 스택 호스트, push 래퍼가 가져감 | `/search`, `/contents`, `/answer`, `/findSimilar` 호출의 비공개 로그를 trace 로 보냄. 서비스 이름은 `exa-search-calls` |
| `bin/collect_agent_runs.py`, `systemd/` | 스택 호스트, 1분마다 | 선택: 실습 밖에서 돌린 Agent 실행을 무료 `GET /agent/runs` 로 찾아 넣고, 모든 실행에 그 안의 단계를 붙임 |
| `hyperdx/gen_dashboard.py` | 어디서나 | 대시보드 JSON 생성기. 타일은 여기서 고치고 `python3 hyperdx/gen_dashboard.py hyperdx/exa-agent-dashboard.json` 으로 다시 만듦 |
| `hyperdx/exa-agent-dashboard.json` | HyperDX | 샘플 대시보드 "Exa Agent runs": raw SQL 타일 17개. 실행은 `otel.otel_traces` 에서 `exa.cost_counted = 'true'` 인 것(실행 ID 당 한 행), 점수는 `langfuse.scores` 에서 |
| `bin/hdx-dashboard.py` | 스택 호스트, 또는 터널을 연 노트북 | ClickStack API v2(앱 포트의 `/api/api/v2`)로 검증한 뒤 대시보드를 만들거나 갱신. HyperDX Personal API Access Key 나 조직 키가 필요하고, `HDX_API_KEY` 에서 읽거나 화면에 보이지 않게 입력받음. Ingestion API 키는 401 |
| `bin/fetch_outputs.py` | 노트북 | 선택: 실행 응답 전체(무료 `GET /agent/runs/{id}`)를 importer 용 로컬 비공개 저장소에 둠. 기본 꺼짐 |
| `bin/exa-obs-push` | 노트북 | 호스트 포트로 SSH 터널을 열고, 키를 한 번 쓸 만큼만 호스트에서 읽음. 다시 보낼 trace 의 ClickStack 행을 먼저 지운 뒤 importer 를 실행 |

Exa 쪽 코드는 [`agent/obs_demo.py`](../../agent/obs_demo.py) 입니다.

- `run` 은 고정 effort 로 4회 실행합니다. 약 $0.074 입니다.
- `history` 는 무료인 `GET /agent/runs` 로 이 키의 모든 Agent 실행을 숫자만 저장합니다.

### 순서

```bash
# Exa: 실행하고 키의 실행 이력 내보내기(저장소 루트에서)
python3 agent/obs_demo.py run
python3 agent/obs_demo.py history

# 스택 호스트: 이 폴더를 복사한 뒤
LF_USER_EMAIL=you@example.com bin/gen-secrets.sh
bin/dc up -d

# 노트북, 저장소 루트에서
export EXA_OBS_HOST=<ssh 호스트> EXA_OBS_DIR=<그 호스트의 이 폴더>
integrations/observability/bin/exa-obs-push --dry-run
integrations/observability/bin/exa-obs-push

# 선택: HyperDX 대시보드(HyperDX 13080 포트에 닿을 때)
python3 integrations/observability/hyperdx/gen_dashboard.py integrations/observability/hyperdx/exa-agent-dashboard.json
python3 integrations/observability/bin/hdx-dashboard.py --validate-only
python3 integrations/observability/bin/hdx-dashboard.py
```

### 실습 실행 뒤 자동으로 넣기

push 는 결과 파일을 모두 다시 보내고 ID 가 파일 경로에서 나오므로 멱등입니다. 그래서 자동화는 push 를 시작하고 실패를 견디기만 하면 됩니다.

- **훅:** 로컬의 추적하지 않는 `.env` 에 `EXA_OBS_HOOK` 이 있으면(예: `EXA_OBS_HOOK=<경로>/exa-obs-push --auto`), `scripts/exa_lab.py` 의 `Lab.save()` 가 결과 파일을 쓴 뒤 그 명령을 시작합니다. 분리해서 실행하고 기다리지 않으므로, 스택이 느리거나 닿지 않아도 Exa 실행이 막히거나 실패하지 않습니다.
- **`exa-obs-push --auto`:** push 를 한 번에 하나만 돌리고(lock 디렉터리) `~/.cache/exa-obs/push.log` 에 기록합니다. 실패하면 `~/.cache/exa-obs/` 에 pending 표시를 남기고 데스크톱 알림을 띄웁니다. push 가 도는 중에 온 요청은 표시만 남기고, 돌고 있는 push 가 그것을 보고 한 번 더 돕니다.
- **배치로 보충:** `exa-obs-push --if-pending` 은 표시가 있을 때만 push 합니다. 손으로 돌리거나 원하는 스케줄(cron, launchd)에 넣습니다. 실습 저장 뒤 다음 push 가 성공해도 표시가 지워집니다.
- **저장소에 넣지 않는 것:** 스택 위치, 터널을 여는 방법, 수집 키를 읽는 곳은 환경마다 다릅니다. `EXA_OBS_HOST`, `EXA_OBS_DIR` 과 SSH 설정으로 정합니다.

### 검색 호출(선택, 기본 꺼짐)

결과 파일에는 Agent 실행은 남지만 일반 검색의 요청은 남지 않아서, `ingest_agent_runs.py` 는 검색을 보내지 않았습니다. 검색은 별도의 비공개 로그로 보냅니다.

- **켜기:** `.env` 의 `EXA_OBS_CALLS` 에 저장소 밖의 디렉터리를 적습니다. 예를 들면 `~/.cache/exa-obs/calls` 이고, `exa-obs-push` 도 기본으로 이곳을 봅니다. 저장소 안의 경로는 `Lab.call()` 이 거부합니다.
- **남기는 것:** `/search`, `/contents`, `/answer`, `/findSimilar` 호출마다 요청, 상태, 시작 시각, 응답 시간, 비용과 결과별 제목, URL, 날짜, 발췌 400자. Agent, Websets, Monitor 호출은 빼므로 Agent 실행이 두 번 세어지지 않습니다.
- **보내는 것:** 실습 프로세스 하나가 trace 하나이고, 호출 하나가 `exa.<엔드포인트>` generation 하나입니다. 모델은 `exa-search/<type>` 이고 시각은 잰 값입니다. 실패한 호출은 ERROR 입니다.
- **보내는 때:** `Lab.save()` 뒤, 또는 보내지 않은 것이 남은 채 프로세스가 끝날 때.
- **공개 장부에 넣지 않을 작업:** `python3 scripts/exa_call.py JOB /search '{"query": "..."}'` 또는 `Lab("research", "JOB", private=True)`. 장부와 결과 파일이 `EXA_OBS_CALLS` 로 갑니다. `EXA_BUDGET` 은 공개 장부와 비공개 장부를 합쳐서 제한합니다.
- **기록되지 않는 것:** `scripts/exa_lab.py` 를 거치지 않는 호출. 같은 API 키를 쓰는 `curl`, SDK 스크립트, MCP 클라이언트가 그렇습니다.

2026-12-25 에 `lite` 검색 한 번($0.004)으로 확인했습니다. 두 도구에 trace 하나와 호출 하나가 들어갔고, 다시 push 해도 행이 늘지 않았습니다.

### 다른 곳에서 돌린 Agent 실행(선택)

플레이그라운드, `curl`, SDK 로 시작한 실행은 여기에 결과 파일을 남기지 않습니다. 하지만 Exa 가 목록을 주므로 스택 호스트의 타이머로 넣을 수 있습니다.

- **하는 일:** `bin/collect_agent_runs.py` 가 무료인 `GET /agent/runs` 로 최근 20건을 읽고, ClickStack 에 이미 있는 것을 뺀 나머지를 importer 로 보냅니다. 실행 하나가 `account/agent-run` trace 하나입니다.
- **1분마다:** 처음 보는 끝난 실행이 있을 때만 보냅니다. 한 번 실패해도 다음 차례에 보충합니다. 30일이 지난 실행은 건드리지 않습니다.
- **이중 계산 없음:** 나중에 실습이 같은 실행을 보내면, 여기서 넣은 쪽을 두 도구에서 지웁니다.
- **단계:** 실습이 보낸 것을 포함해 들어간 실행마다, `GET /agent/runs/{id}/events` 의 검색, 페이지 읽기, 코드 실행을 자식 span 으로 붙입니다. 예전 실행은 한 번에 25개씩 채웁니다. 페이지 제목과 주소는 Langfuse 로만 갑니다.
- **디스크에 남기지 않음:** 실행은 임시 디렉터리를 거치고, 끝나면 지워집니다. 요청과 답 전체가 Langfuse 로 가므로 나만 읽을 수 있는 스택에서만 쓰세요.
- **가져올 수 없는 것:** 브라우저에서 한 검색. Request History 에는 보이지만 Exa 가 목록 API 나 내보내기를 주지 않습니다.

```bash
# 노트북: Exa 키를 화면에 보이지 않게 스택 호스트로 복사
grep '^EXA_API_KEY=' .env | ssh "$EXA_OBS_HOST" "umask 077; cat > '$EXA_OBS_DIR/secrets/exa.env'"

# 스택 호스트, 이 폴더에서
bin/collect_agent_runs.py --dry-run
mkdir -p ~/.config/systemd/user
for f in service timer; do sed "s#STACK_DIR#$PWD#g" systemd/exa-obs-collect.$f > ~/.config/systemd/user/exa-obs-collect.$f; done
systemctl --user daemon-reload && systemctl --user enable --now exa-obs-collect.timer
loginctl enable-linger   # 로그아웃해도 계속 돌게
```

2027-01-02 에 확인했습니다. 이런 실행 5개가 두 도구에 들어가 있습니다. 그중 하나를 ClickStack 에서 지우자 26초 뒤 타이머가 다시 넣었고, 중복된 행은 없었습니다. 실습이 보낸 뒤 중복을 지우는 동작은 가짜 서비스로만 확인했습니다.

### 전체 output(선택, 기본 꺼짐)

이 저장소의 결과 파일에는 요약 숫자만 남깁니다. 나만 읽을 수 있는 스택이라면 실행마다 요청과 답 전체도 보여 줄 수 있습니다.

- `bin/fetch_outputs.py RESULTS_ROOT [OUTDIR]` 는 무료인 `GET /agent/runs/{id}` 로 받은 실행 응답 전체를 로컬 비공개 저장소(`~/.cache/exa-obs/outputs/<run_id>.json`, 권한 600, 커밋하지 않음)에 둡니다. 이력 내보내기가 `query_withheld` 로 표시한 실행은 건너뜁니다.
- `EXA_OBS_FULL_OUTPUT=1` 이면 `exa-obs-push` 가 넣기 전에 이것을 돌리고 `EXA_OBS_OUTPUTS` 를 정합니다. 그러면 importer 가 다음을 보냅니다.
  - Input: 요약과 `request`
  - Output: `summary`(상태, 비용, citation, 값 수, null 수, grounding confidence, citation 없는 항목, verdict 수), `structured`, `answer_text`, `grounding`
- 답에 실제 사람 이름이 들어갈 수 있어서 기본은 꺼져 있습니다.
- Langfuse 는 최상위에 `text` 키가 있는 output 을 채팅 말풍선으로 그리고 다른 키를 숨기므로, 답 텍스트는 `answer_text` 로 보냅니다.

### importer 가 정하는 것

- **trace 와 span:** 결과 파일 하나가 trace(작업) 하나이고, 실행 기록 하나가 자식 span `exa.agent.run` 하나입니다.
- **span 시각:** 기록에 `createdAt`, `completedAt` 이 있으면 그것을 씁니다. 없으면 파일의 `ran_utc` 에 `wall_s` 를 더합니다. 작업은 가장 이른 실행에서 시작합니다.
- **모든 실행에 trace 이름:** 실행 span 에도 `langfuse.trace.name` 을 붙입니다. Langfuse v4 는 observation 행마다 `trace_name` 을 두기 때문에, 없으면 Trace names 차트에서 실행 행이 "Unknown" 으로 보입니다.
- **비용:** 실행은 Langfuse 에 generation 으로 갑니다. Langfuse 는 generation 과 embedding 에서만 비용을 셉니다. generation 에는 다음이 붙습니다.
  - `langfuse.observation.cost_details`: USD, `costDollars` 에서
  - `usage_details`: `usage` 에서
  - 모델: `exa-agent/<effort>`
- **중복 실행:** 같은 `run_id` 가 실습 파일과 이력에 함께 있을 수 있습니다. 가장 이른 파일의 사본만 비용을 가집니다. `run_id` 가 없는 기록은 비용을 메타데이터에만 두고 세지 않으므로, 세어진 비용이 키의 장부와 같아집니다.
- **input:** 실행 기록에 요청이 남아 있으면, Langfuse 의 실행 input 은 `label`, `effort`, `query`(앞 500자), 출력 스키마의 필드 이름입니다. 답은 넣지 않습니다. 작업 단위 질문이 없는 작업은 실행 input 목록을 씁니다.
- **점수:** `grounded_high_ratio`, `null_fields`, `uncited_fields`, `found_ratio`. 숫자와 상태만 보내고, 결과 행은 보내지 않습니다.
- **ID:** trace 와 span ID 는 루트 기준 상대 경로의 해시라서, 다시 실행하면 중복되지 않고 갱신됩니다. 루트는 늘 같은 것을 넘기세요.

### HyperDX raw SQL 타일

- 숫자, 차트 타일은 Nullable 이 아닌 float 나 정수 값 열이 있어야 합니다. `Decimal`(Langfuse 의 `total_cost` 는 `Decimal(18,12)`)은 "No value columns found in result column metadata" 로 실패하므로 `toFloat64` 로 바꾸고, Nullable 값은 `ifNull` 로 감쌉니다.
- `hdx-dashboard.py` 의 401 은 키 종류가 틀렸거나(Ingestion 키) 붙여넣기가 비었다는 뜻입니다. 입력이 화면에 보이지 않습니다.
- `{startDateMilliseconds:Int64}`, `{endDateMilliseconds:Int64}`, `{intervalSeconds:Int64}` 를 써야 타일이 대시보드의 기간과 간격을 따릅니다.
- `hdx-dashboard.py` 는 연결을 이름으로 찾고 `/dashboards/validate` 를 부른 뒤, 같은 이름의 대시보드가 있으면 갱신(PUT), 없으면 생성(POST)하므로 다시 돌려도 됩니다.

### Langfuse 표시 수정

- **점수 시각:** 점수에 `timestamp` = 실행 종료 시각을 붙입니다. 없으면 Langfuse 가 넣은 시각으로 찍어 모든 점수 차트가 하루에 몰립니다. 기존 점수는 upsert 해도 처음 시각을 유지하므로, 다시 찍으려면 재생 점수를 먼저 지우고(`DELETE FROM langfuse.scores WHERE comment LIKE 'replayed from %'`) 다시 넣습니다.
- **사용자:** 루트와 실행 span 에 `langfuse.user.id` = 실습 영역(`agent`, `demos`, `options`, `integrations`)을 붙여, Home 의 "Cost by user", "Traces by user" 차트가 "Unknown" 대신 영역별로 나뉩니다.
- **input 의 effort:** 기록에 effort 가 없으면 importer 가 계산한 effort 를 씁니다.
- **버그가 아닌 것:** "Boolean scores over time" 은 점수 넷이 모두 숫자형이라 비어 있습니다. WARNING 수준 observation 은 상태가 `completed` 가 아닌 실행입니다. "Cost by type" 에 `search`, `agentCompute` 옆에 `total` 이 나오는 것은 `costDollars` 에 `total` 키가 있어서이고, 총비용은 그대로 $3.0744 입니다.

### 다시 넣을 때 걸리는 점

- **ClickStack 중복:** `otel.otel_traces` 는 일반 MergeTree 라서 다시 보내면 행이 두 배가 됩니다. push 래퍼가 그 trace 의 행을 먼저 지웁니다.
- **Langfuse 잔여 행:** Langfuse v4 의 `events_full`, `events_core` 는 정렬 키에 `start_time` 이 있습니다. push 사이에 span 시작 시각이 바뀌면 예전 행이 남으므로, 시각 규칙을 바꾼 뒤에는 예전 시각의 행을 지워야 합니다.
- **push 뒤 observation 수:** push 할 때마다 Langfuse observation 을 다시 씁니다(ReplacingMergeTree). part 가 합쳐지기 전까지 원시 행을 세는 대시보드 수가 부풀어, 184 대신 477 이 보였습니다. push 래퍼는 worker 를 기다린 뒤(`EXA_OBS_SETTLE_S`, 기본 20초) `langfuse.events_core`, `events_full` 에 `OPTIMIZE TABLE ... FINAL` 을 돌리고 행 수를 출력합니다. `EXA_OBS_SKIP_OPTIMIZE=1` 이면 하지 않습니다.
- **레거시 수집 API:** Langfuse v4 의 `events_only` 모드에서 레거시 `/api/public/ingestion` 은 400 을 돌려줍니다. `x-langfuse-ingestion-version: 4` 헤더와 함께 `/api/public/otel/v1/traces` 를 쓰세요.

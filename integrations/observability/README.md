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
```

### What the importer decides

- **Traces and spans:** one result file is one trace (a job), and each run record is one child span, `exa.agent.run`.
- **Span times:** a span takes the run's `createdAt` and `completedAt` when the record has them. Otherwise it takes the file's `ran_utc` plus `wall_s`. A job starts at its earliest run.
- **Trace name on every run:** each run span also carries `langfuse.trace.name`. Langfuse v4 keeps `trace_name` on each observation row, so without it the run rows show as "Unknown" in the Trace names chart.
- **Cost:** each run goes to Langfuse as a generation, because Langfuse counts cost only on generation and embedding observations. The generation carries:
  - `langfuse.observation.cost_details`: USD, from `costDollars`
  - `usage_details`: from `usage`
  - model: `exa-agent/<effort>`
- **Duplicate runs:** a `run_id` can appear in a lab file and in the history. Only the copy from the earliest file carries cost. Records without `run_id` keep their cost in metadata but are not counted, so the counted cost equals the key's ledger.
- **Scores:** `grounded_high_ratio`, `null_fields`, `uncited_fields` and `found_ratio`. Only numbers and status are sent, never result rows.
- **IDs:** trace and span IDs are hashes of paths relative to the root, so re-running updates rather than duplicates. Always pass the same root.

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
```

### importer 가 정하는 것

- **trace 와 span:** 결과 파일 하나가 trace(작업) 하나이고, 실행 기록 하나가 자식 span `exa.agent.run` 하나입니다.
- **span 시각:** 기록에 `createdAt`, `completedAt` 이 있으면 그것을 씁니다. 없으면 파일의 `ran_utc` 에 `wall_s` 를 더합니다. 작업은 가장 이른 실행에서 시작합니다.
- **모든 실행에 trace 이름:** 실행 span 에도 `langfuse.trace.name` 을 붙입니다. Langfuse v4 는 observation 행마다 `trace_name` 을 두기 때문에, 없으면 Trace names 차트에서 실행 행이 "Unknown" 으로 보입니다.
- **비용:** 실행은 Langfuse 에 generation 으로 갑니다. Langfuse 는 generation 과 embedding 에서만 비용을 셉니다. generation 에는 다음이 붙습니다.
  - `langfuse.observation.cost_details`: USD, `costDollars` 에서
  - `usage_details`: `usage` 에서
  - 모델: `exa-agent/<effort>`
- **중복 실행:** 같은 `run_id` 가 실습 파일과 이력에 함께 있을 수 있습니다. 가장 이른 파일의 사본만 비용을 가집니다. `run_id` 가 없는 기록은 비용을 메타데이터에만 두고 세지 않으므로, 세어진 비용이 키의 장부와 같아집니다.
- **점수:** `grounded_high_ratio`, `null_fields`, `uncited_fields`, `found_ratio`. 숫자와 상태만 보내고, 결과 행은 보내지 않습니다.
- **ID:** trace 와 span ID 는 루트 기준 상대 경로의 해시라서, 다시 실행하면 중복되지 않고 갱신됩니다. 루트는 늘 같은 것을 넘기세요.

### 다시 넣을 때 걸리는 점

- **ClickStack 중복:** `otel.otel_traces` 는 일반 MergeTree 라서 다시 보내면 행이 두 배가 됩니다. push 래퍼가 그 trace 의 행을 먼저 지웁니다.
- **Langfuse 잔여 행:** Langfuse v4 의 `events_full`, `events_core` 는 정렬 키에 `start_time` 이 있습니다. push 사이에 span 시작 시각이 바뀌면 예전 행이 남으므로, 시각 규칙을 바꾼 뒤에는 예전 시각의 행을 지워야 합니다.
- **push 뒤 observation 수:** push 할 때마다 Langfuse observation 을 다시 씁니다(ReplacingMergeTree). part 가 합쳐지기 전까지 원시 행을 세는 대시보드 수가 부풀어, 184 대신 477 이 보였습니다. push 래퍼는 worker 를 기다린 뒤(`EXA_OBS_SETTLE_S`, 기본 20초) `langfuse.events_core`, `events_full` 에 `OPTIMIZE TABLE ... FINAL` 을 돌리고 행 수를 출력합니다. `EXA_OBS_SKIP_OPTIMIZE=1` 이면 하지 않습니다.
- **레거시 수집 API:** Langfuse v4 의 `events_only` 모드에서 레거시 `/api/public/ingestion` 은 400 을 돌려줍니다. `x-langfuse-ingestion-version: 4` 헤더와 함께 `/api/public/otel/v1/traces` 를 쓰세요.

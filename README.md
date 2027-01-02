# Notes on Exa

Hands-on labs for [Exa](https://exa.ai), the web search API for AI agents — Search, Contents, Agent, Websets, and integrations. Site: [exa.litkhai.dev](https://exa.litkhai.dev).

## English

Unofficial; not affiliated with Exa. 56 of 58 labs **ran** end to end between 2026-12-14 and 2026-12-24, for $11.159 of Exa credit, Options, six demos and a re-check on 2027-01-02 included ($1.117 past the free $10 of December, approved for the account enrichment demo, Integrations 10, the Langfuse and ClickStack runs, the Slack channel test, Integrations 11–16, Contents 08's daily runs and the runs of 2026-12-24); what ran and what did not is in [`STATUS.md`](./STATUS.md). A weekly `drift` workflow watches prices, docs and SDK defaults.

### Tracks

| Directory | Site page | Covers |
|---|---|---|
| [`setup/`](./setup) | [Setup](https://exa.litkhai.dev/setup/) | API key, SDKs, a $0.004 key check, MCP |
| — | [Data and privacy](https://exa.litkhai.dev/data-privacy/) | DPA, regions, retention, training on customer data, HIPAA, as Exa states them |
| — | [How Exa works](https://exa.litkhai.dev/how-exa-works/) | Index, embeddings, vector database and data pipeline, from Exa's own posts |
| [`search/`](./search) | [Search](https://exa.litkhai.dev/search/) | Search types, contents, filters, Deep Search, Snapshot, Decisions, Answer, data-specific search |
| [`contents/`](./contents) | [Contents](https://exa.litkhai.dev/contents/) | Contents for known URLs, Monitors with webhooks, Batch |
| [`agent/`](./agent) | [Agent](https://exa.litkhai.dev/agent/) | Async research runs at fixed effort |
| [`websets/`](./websets) | [Websets](https://exa.litkhai.dev/websets/) | Entity lists with criteria, enrichments, imports, webhooks and their signatures |
| [`integrations/`](./integrations) | [Integrations](https://exa.litkhai.dev/integrations/) | Exa MCP, Claude tool use, Langfuse tracing, AI SDK, OpenAI SDK, exa-js |
| [`options/`](./options) | [Options](https://exa.litkhai.dev/options/) | Every request option from the OpenAPI spec, one page per product; measured one option at a time (all six products measured) |
| [`demos/`](./demos) | [Demos](https://exa.litkhai.dev/demos/) | Industry tasks built with Exa, run end to end and costed (6 of 6 run: research agent, deal sourcing, advisory triage, rule tracker, exec-change leads, account enrichment) |

### How This Repository Works

- **Verified by running it.** API facts carry the date the Exa docs were read; measured figures carry the date, place and SDK version of the run. Planned labs say so.
- **The benchmark is written up here; its raw data is not published.** The labs build on the [Langfuse search benchmark](https://exa.litkhai.dev/benchmark/) of 2026-12-13, whose write-up is on the site's Benchmark page. Figures derived from its unpublished raw records are marked † on the site, and [`reference/search-bench/`](./reference/search-bench) holds the script that derived them — not the data.
- **Free credit first.** Each lab states its planned cost; the whole set is planned inside the Starter plan's $10 a month.
- **English and Korean.** Every README and site page has `## English` and `## 한국어`. Interface text stays English.
- **Flat top level.** One directory per track, side by side.

### The Documentation Site

[`docs/`](./docs) is a Jekyll site with a hand-written layout, shared with [runpod-hols](https://github.com/litkhai/runpod-hols). Vercel builds it with project root directory `docs/` (settings in [`docs/vercel.json`](./docs/vercel.json)) and serves it at `exa.litkhai.dev`.

```bash
python3 scripts/check-docs.py -v     # bilingual parity, fences, tables, nav, links, secrets
docker run --rm -v "$PWD/docs":/site -w /site -p 4000:4000 ruby:3.3 \
  bash -c "gem install jekyll -N && jekyll serve --host 0.0.0.0"
```

## 한국어

AI 에이전트용 웹 검색 API [Exa](https://exa.ai)의 실습 모음입니다. Search, Contents, Agent, Websets, 그리고 통합. 사이트: [exa.litkhai.dev](https://exa.litkhai.dev).

비공식이며 Exa 와 관계없습니다. 실습 58개 중 56개를 2026-12-14 ~ 2026-12-24 에 처음부터 끝까지 **실행**했고 Exa 크레딧은 Options 와 데모 여섯, 2027-01-02 재확인을 포함해 $11.159 썼습니다($1.117 은 12월의 무료 $10 을 넘었고, account enrichment 데모, Integrations 10, Langfuse 와 ClickStack 실행, Slack 채널 시험, Integrations 11–16, Contents 08 의 일일 실행, 2026-12-24 의 실행에 대해 승인받음). 실행한 것과 못 한 것은 [`STATUS.md`](./STATUS.md) 에 있습니다. 주간 `drift` 워크플로가 가격, 문서, SDK 기본값의 변화를 확인합니다.

### 트랙

| 디렉터리 | 사이트 페이지 | 다루는 것 |
|---|---|---|
| [`setup/`](./setup) | [Setup](https://exa.litkhai.dev/setup/) | API 키, SDK, $0.004 키 확인, MCP |
| — | [Data and privacy](https://exa.litkhai.dev/data-privacy/) | DPA, 리전, 보존, 고객 데이터 학습, HIPAA. Exa 가 밝힌 그대로 |
| — | [How Exa works](https://exa.litkhai.dev/how-exa-works/) | 인덱스, 임베딩, 벡터 데이터베이스, 데이터 파이프라인. Exa 가 쓴 글 기준 |
| [`search/`](./search) | [Search](https://exa.litkhai.dev/search/) | 검색 타입, 본문, 필터, Deep Search, Snapshot, Decisions, Answer |
| [`contents/`](./contents) | [Contents](https://exa.litkhai.dev/contents/) | 알려진 URL 의 본문, 웹훅까지 받는 Monitors, Batch |
| [`agent/`](./agent) | [Agent](https://exa.litkhai.dev/agent/) | 고정 effort 의 비동기 조사 run |
| [`websets/`](./websets) | [Websets](https://exa.litkhai.dev/websets/) | 기준·보강·imports·웹훅과 그 서명을 가진 엔티티 목록 |
| [`integrations/`](./integrations) | [Integrations](https://exa.litkhai.dev/integrations/) | Exa MCP, Claude tool use, Langfuse 트레이싱, AI SDK, OpenAI SDK, exa-js |
| [`options/`](./options) | [Options](https://exa.litkhai.dev/options/) | OpenAPI spec 의 요청 옵션 전부, 제품마다 한 페이지. 옵션 하나씩 실측(여섯 제품 모두 실측) |
| [`demos/`](./demos) | [Demos](https://exa.litkhai.dev/demos/) | Exa 로 만든 산업 과제, 처음부터 끝까지 실행하고 비용 계산(6개 모두 실행: research agent, deal sourcing, advisory triage, rule tracker, exec-change leads, account enrichment) |

### 저장소 운영 방식

- **실행해서 확인.** API 사실은 Exa 문서를 읽은 날짜를, 측정 수치는 실행 날짜·장소·SDK 버전을 붙입니다. 계획 단계의 실습은 그렇다고 밝힙니다.
- **벤치마크 정리는 여기 있고, 원자료는 공개하지 않습니다.** 실습은 2026-12-13 의 [Langfuse 검색 벤치마크](https://exa.litkhai.dev/benchmark/)를 바탕으로 하며, 그 정리는 사이트의 Benchmark 페이지에 있습니다. 공개되지 않은 원자료에서 뽑은 수치는 사이트에 † 로 표시하고, [`reference/search-bench/`](./reference/search-bench)에는 데이터가 아니라 그 수치를 뽑은 스크립트를 둡니다.
- **무료 크레딧 우선.** 실습마다 계획 비용을 밝히고, 전체를 Starter 플랜의 월 $10 안에서 잡습니다.
- **영어와 한국어.** 모든 README 와 사이트 페이지에 `## English` 와 `## 한국어` 가 있습니다. UI 텍스트는 영어로 둡니다.
- **평평한 최상위.** 트랙마다 디렉터리 하나씩 나란히.

### 문서 사이트

[`docs/`](./docs)는 [runpod-hols](https://github.com/litkhai/runpod-hols)와 같은 직접 쓴 레이아웃의 Jekyll 사이트입니다. Vercel 이 프로젝트 루트 `docs/` 로 빌드하고(설정은 [`docs/vercel.json`](./docs/vercel.json)) `exa.litkhai.dev` 로 서비스합니다.

```bash
python3 scripts/check-docs.py -v     # 이중 언어 짝, 코드 펜스, 표, 내비, 링크, 비밀값
docker run --rm -v "$PWD/docs":/site -w /site -p 4000:4000 ruby:3.3 \
  bash -c "gem install jekyll -N && jekyll serve --host 0.0.0.0"
```

# STATUS

Snapshot as of 2026-12-19. Open work lives in [issues](https://github.com/litkhai/notes-on-exa/issues).

## English

| Track | Labs | Run (2026-12-14 to -18) | Not run, and why | Spent |
|---|---|---|---|---|
| Setup | 1 key check | 1 | — | $0.004 |
| Search | 10 | 01–05, 07–10 | 06 Snapshot: `SNAPSHOT_NOT_ON_PLAN` on the free plan ([#7](https://github.com/litkhai/notes-on-exa/issues/7)) | $0.458 |
| Contents | 9 | 01–04, 06, 07, 09 | 05 Batch: `FEATURE_DISABLED` for this team ([#8](https://github.com/litkhai/notes-on-exa/issues/8)); 08 (daily monitor) running until 2026-12-22, write-up after ([#21](https://github.com/litkhai/notes-on-exa/issues/21)) | $0.252 |
| Agent | 9 | 01–09 | — (plus 6 runs for the Langfuse and ClickStack page, #67 and #74) | $0.994 |
| Websets | 7 | 01–07 | — (06's receiver removed after the run; 07's monitor and Webset deleted after three runs) | $0.405 |
| Integrations | 10 | 01–10 | — (04's Vercel deployment removed after the run; 09 run by hand in Slack) | $1.492 |

Total $10.844 of Exa credit, $0.844 of it past the free $10 and approved for #57, #61, #67, #74 and #80 (including $0.027 for playground runs made while capturing the dashboard), plus $1.202 of Claude tokens billed by Anthropic: $0.248 for Integrations 02 and 04 and Agent 05, $0.954 for the research agent demo. The dashboard's $0.71, read before the Setup key check, matches the ledger's $0.712 for the same calls (the one OpenAI-compatible call returns no cost, so its $0.005 comes from the dashboard). Every run is in `results/ledger.csv` and `<track>/results/`. Repository [litkhai/notes-on-exa](https://github.com/litkhai/notes-on-exa); site live at [exa.litkhai.dev](https://exa.litkhai.dev) (Vercel, CNAME at Cloudflare, DNS only).

Options: the 350 request options in the OpenAPI spec (read 2026-12-19) are listed on [exa.litkhai.dev/options/](https://exa.litkhai.dev/options/). Search (193 calls, $1.342), Contents (67 calls, $0.160) Answer (39 calls, $0.170), Agent (15 runs, $0.757), Websets (160 calls, $0.890) and Monitors (17 runs, $0.112) were all measured 2026-12-19. What the option runs found that the docs did not say is on [Findings](https://exa.litkhai.dev/findings/); what using the API was like is logged on [Usage notes](https://exa.litkhai.dev/notes/), updated with every run.

Demos: 6 of 6 run. [Research agent](https://exa.litkhai.dev/demos/research-agent/) (2026-12-19, [#43](https://github.com/litkhai/notes-on-exa/issues/43)): Exa Agent, 4 runs, $0.149; a Claude loop over `/search` and `/contents`, 3 runs, $0.080 of Exa and $0.954 of Claude tokens; citation check $0.028. [Deal sourcing](https://exa.litkhai.dev/demos/deal-sourcing/) (2026-12-19, [#45](https://github.com/litkhai/notes-on-exa/issues/45)): Websets, Search, Answer, Agent with Exa Connect and Monitors, $0.446. [Advisory triage](https://exa.litkhai.dev/demos/advisory-triage/) (2026-12-19, [#47](https://github.com/litkhai/notes-on-exa/issues/47)): Search with structured summaries, Agent and Monitors, scored against a 48-advisory key from GitHub, $0.429. [Rule tracker](https://exa.litkhai.dev/demos/rule-tracker/) (2026-12-19, [#51](https://github.com/litkhai/notes-on-exa/issues/51)): Search with structured summaries, Agent and Monitors, scored against a 44-document key from the Federal Register API, $0.421. [Exec-change leads](https://exa.litkhai.dev/demos/exec-change-leads/) (2026-12-19, [#53](https://github.com/litkhai/notes-on-exa/issues/53)): Websets, Search with structured summaries, Agent and Monitors, scored against a 69-company key from SEC EDGAR, $1.553 against an estimate of $0.73 (the Webset alone was $1.226; the rest ran after a second approval). [Account enrichment](https://exa.litkhai.dev/demos/account-enrichment/) (2026-12-19, [#57](https://github.com/litkhai/notes-on-exa/issues/57)): 20 given accounts through Agent `low` at 20, 10, 5 and 1 per run, scored against SEC EDGAR, $0.675 against an estimate of $0.68.

Monitor runs (Contents 04 and 06, four in all, and lab 08's first) return no cost; the dashboard's request history shows each billed as a $0.007 `fast` search, $0.035 in all, and the total includes them. Websets 07's monitor runs are charged from the `costDollars` of the search each run appends to the Webset. Keeping results current: the weekly `drift` workflow (`scripts/drift.py`, first scheduled run 2026-12-21, [#22](https://github.com/litkhai/notes-on-exa/issues/22)) opens a `re-verify` issue when the pricing page, the docs page list, a pinned package or an SDK default changes, and every lab is re-run each quarter ([#10](https://github.com/litkhai/notes-on-exa/issues/10)).

## 한국어

| 트랙 | 실습 | 실행 (2026-12-14 ~ -18) | 미실행과 이유 | 지출 |
|---|---|---|---|---|
| Setup | 키 확인 1 | 1 | — | $0.004 |
| Search | 10 | 01–05, 07–10 | 06 Snapshot: 무료 플랜에서 `SNAPSHOT_NOT_ON_PLAN` ([#7](https://github.com/litkhai/notes-on-exa/issues/7)) | $0.458 |
| Contents | 9 | 01–04, 06, 07, 09 | 05 Batch: 이 팀에 `FEATURE_DISABLED` ([#8](https://github.com/litkhai/notes-on-exa/issues/8)). 08(일일 모니터)은 2026-12-22 까지 실행 중, 이후 정리([#21](https://github.com/litkhai/notes-on-exa/issues/21)) | $0.252 |
| Agent | 9 | 01–09 | — (Langfuse 와 ClickStack 페이지용 실행 6개 별도, #67, #74) | $0.994 |
| Websets | 7 | 01–07 | — (06 의 수신처는 실행 뒤 삭제, 07 의 모니터와 Webset 은 세 번 실행 뒤 삭제) | $0.405 |
| Integrations | 10 | 01–10 | — (04 의 Vercel 배포는 실행 뒤 삭제, 09 는 Slack 에서 손으로 실행) | $1.492 |

Exa 크레딧 합계 $10.844 를 썼고(대시보드를 캡처하며 놀이터에서 돌린 $0.027 포함, 그중 $0.844 는 무료 $10 을 넘었고 #57, #61, #67, #74, #80 에 대해 승인), Claude 토큰 $1.202 는 Anthropic 이 따로 청구합니다. Integrations 02, 04 와 Agent 05 가 $0.248, research agent 데모가 $0.954 입니다. Setup 키 확인 전에 읽은 대시보드의 $0.71 은 같은 호출에 대한 장부 $0.712 와 맞습니다(OpenAI 호환 호출 1회는 비용을 돌려주지 않아 $0.005 를 대시보드에서 가져왔습니다). 모든 실행은 `results/ledger.csv` 와 `<track>/results/` 에 있습니다. 저장소 [litkhai/notes-on-exa](https://github.com/litkhai/notes-on-exa), 사이트 [exa.litkhai.dev](https://exa.litkhai.dev)(Vercel, Cloudflare CNAME, DNS only).

Options: OpenAPI spec(2026-12-19 확인)의 요청 옵션 350개를 [exa.litkhai.dev/options/](https://exa.litkhai.dev/options/) 에 정리했습니다. Search(193회, $1.342), Contents(67회, $0.160), Answer(39회, $0.170), Agent(15회, $0.757), Websets(160회, $0.890), Monitors(17회, $0.112) 모두 2026-12-19 에 실측했습니다. 옵션 실측에서 찾은, 문서에 없던 동작은 [Findings](https://exa.litkhai.dev/findings/) 에, API 를 써 본 경험은 [Usage notes](https://exa.litkhai.dev/notes/) 에 실행할 때마다 적습니다.

Demos: 6개 모두 실행. [Research agent](https://exa.litkhai.dev/demos/research-agent/)(2026-12-19, [#43](https://github.com/litkhai/notes-on-exa/issues/43)): Exa Agent 4회 $0.149, `/search`·`/contents` 위의 Claude 루프 3회 Exa $0.080 와 Claude 토큰 $0.954, 인용 확인 $0.028. [Deal sourcing](https://exa.litkhai.dev/demos/deal-sourcing/)(2026-12-19, [#45](https://github.com/litkhai/notes-on-exa/issues/45)): Websets, Search, Answer, Exa Connect 를 붙인 Agent, Monitors, $0.446. [Advisory triage](https://exa.litkhai.dev/demos/advisory-triage/)(2026-12-19, [#47](https://github.com/litkhai/notes-on-exa/issues/47)): 구조화 요약을 붙인 Search, Agent, Monitors 를 GitHub 권고 48개 정답표로 채점, $0.429. [Rule tracker](https://exa.litkhai.dev/demos/rule-tracker/)(2026-12-19, [#51](https://github.com/litkhai/notes-on-exa/issues/51)): 구조화 요약을 붙인 Search, Agent, Monitors 를 연방관보 API 문서 44개 정답표로 채점, $0.421. [Exec-change leads](https://exa.litkhai.dev/demos/exec-change-leads/)(2026-12-19, [#53](https://github.com/litkhai/notes-on-exa/issues/53)): Websets, 구조화 요약을 붙인 Search, Agent, Monitors 를 SEC EDGAR 회사 69개 정답표로 채점, 견적 $0.73 에 $1.553(Webset 만 $1.226, 나머지는 다시 승인받아 실행). [Account enrichment](https://exa.litkhai.dev/demos/account-enrichment/)(2026-12-19, [#57](https://github.com/litkhai/notes-on-exa/issues/57)): 주어진 계정 20개를 Agent `low` 에 실행당 20, 10, 5, 1개씩 넣어 SEC EDGAR 로 채점, 견적 $0.68 에 $0.675.

모니터 실행(Contents 04, 06 의 4회와 실습 08 의 첫 실행)은 비용을 돌려주지 않지만, 대시보드 요청 기록에 각각 $0.007 짜리 `fast` 검색으로 과금돼 있어 모두 $0.035 이고 합계에 넣었습니다. Websets 07 의 모니터 실행은 실행마다 Webset 에 붙는 검색의 `costDollars` 로 올렸습니다. 결과를 최신으로 유지하는 방법: 주간 `drift` 워크플로(`scripts/drift.py`, 첫 정기 실행 2026-12-21, [#22](https://github.com/litkhai/notes-on-exa/issues/22))가 가격표, 문서 목록, 고정한 패키지, SDK 기본값이 바뀌면 `re-verify` 이슈를 열고, 분기마다 모든 실습을 다시 돌립니다([#10](https://github.com/litkhai/notes-on-exa/issues/10)).

# STATUS

Snapshot as of 2026-12-14. Open work lives in [issues](https://github.com/litkhai/notes-on-exa/issues).

## English

| Track | Labs | Run 2026-12-14 | Not run, and why | Spent |
|---|---|---|---|---|
| Setup | 1 key check | 1 | — | $0.004 |
| Search | 8 | 01–05, 07, 08 | 06 Snapshot: `SNAPSHOT_NOT_ON_PLAN` on the free plan | $0.360 |
| Contents | 5 | 01–04 | 05 Batch: `FEATURE_DISABLED` for this team | $0.031 |
| Agent | 6 | 01–04, 06 | 05 written; the Anthropic key in `.env` was rejected (401) | $0.786 |
| Websets | 5 | 01–05 | — (webhook signatures not verified: no receiver) | $0.098 |
| Integrations | 5 | 01, 05 | 02 written, Anthropic key rejected; 03 needs a Langfuse project; 04 a key on Vercel | $0.005 |

Total $1.284 of the free credit. The dashboard's $0.71, read before the Setup key check, matches the ledger's $0.712 for the same calls (the one OpenAI-compatible call returns no cost, so its $0.005 comes from the dashboard). Every run is in `results/ledger.csv` and `<track>/results/`. Repository [litkhai/notes-on-exa](https://github.com/litkhai/notes-on-exa); site live at [exa.litkhai.dev](https://exa.litkhai.dev) (Vercel, CNAME at Cloudflare, DNS only).

## 한국어

| 트랙 | 실습 | 2026-12-14 실행 | 미실행과 이유 | 지출 |
|---|---|---|---|---|
| Setup | 키 확인 1 | 1 | — | $0.004 |
| Search | 8 | 01–05, 07, 08 | 06 Snapshot: 무료 플랜에서 `SNAPSHOT_NOT_ON_PLAN` | $0.360 |
| Contents | 5 | 01–04 | 05 Batch: 이 팀에 `FEATURE_DISABLED` | $0.031 |
| Agent | 6 | 01–04, 06 | 05 는 코드 있음. `.env` 의 Anthropic 키가 거부됨(401) | $0.786 |
| Websets | 5 | 01–05 | — (수신처가 없어 웹훅 서명은 검증 안 함) | $0.098 |
| Integrations | 5 | 01, 05 | 02 는 코드 있음, Anthropic 키 거부됨. 03 은 Langfuse 프로젝트, 04 는 Vercel 의 키 필요 | $0.005 |

무료 크레딧 중 합계 $1.284 를 썼습니다. Setup 키 확인 전에 읽은 대시보드의 $0.71 은 같은 호출에 대한 장부 $0.712 와 맞습니다(OpenAI 호환 호출 1회는 비용을 돌려주지 않아 $0.005 를 대시보드에서 가져왔습니다). 모든 실행은 `results/ledger.csv` 와 `<track>/results/` 에 있습니다. 저장소 [litkhai/notes-on-exa](https://github.com/litkhai/notes-on-exa), 사이트 [exa.litkhai.dev](https://exa.litkhai.dev)(Vercel, Cloudflare CNAME, DNS only).

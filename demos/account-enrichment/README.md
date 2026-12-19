# Account enrichment demo

## English

A given list of 20 software companies, enriched with executive-change signals by Exa Agent at `low`, with the accounts passed as `input.data` 20, 10, 5 and 1 to a run. Scored against SEC EDGAR (an 8-K with Item 5.02 from 2026-11-19 to 2026-12-19). Run 2026-12-19 for $0.675 ([#57](https://github.com/litkhai/notes-on-exa/issues/57)).

- **A `low` run did 3 searches whatever its size**, so 20 accounts got 0.15 searches each.
- **Found of 10 with a change:** 4 at 20 per run (the last 4 rows `cannot_verify`), 6 at 10, 5 at 5, 6 at 1.
- **False alarms of 10 without a filing:** 0, 2, 1, 3.
- **One run per size**, so differences of one or two accounts are within noise.

The write-up: [exa.litkhai.dev/demos/account-enrichment/](https://exa.litkhai.dev/demos/account-enrichment/).

- `enrich.py <step>`: `accounts` (free, the list and its key), `run N` (paid, N = 20, 10, 5 or 1), `score` (free). Standard library only; reuses Demo 5's EDGAR helpers and `scripts/agent_report.py`.
- `results/`:
  - `accounts.json` holds the list and its key.
  - `batch-NN.json` holds one file per batch size: per run the id, stop reason, cost, usage and grounding level, plus the rows.
  - `score.json` holds the scores.
  - Stored: company names, tickers, canonical roles, dates and source domains. No people's names, no page text.
- **Cap:** $0.85, summed from the ledger's `demos` rows for this demo and checked before every run. Run ids are recorded before polling in `results/.created.json` (gitignored), so a failed poll resumes instead of paying again.

## 한국어

주어진 소프트웨어 회사 20개에 `low` Exa Agent 로 임원 변동 신호를 붙였습니다. 계정은 `input.data` 로 실행 하나에 20, 10, 5, 1개씩 넣었습니다. SEC EDGAR(2026-11-19 ~ 2026-12-19 의 Item 5.02 8-K)로 채점했습니다. 2026-12-19 에 $0.675 로 실행했습니다([#57](https://github.com/litkhai/notes-on-exa/issues/57)).

- **`low` 실행은 크기와 관계없이 검색 3회**였습니다. 계정 20개면 계정당 0.15회입니다.
- **변동 있는 10개 중 찾음:** 실행당 20개에서 4(마지막 4행은 `cannot_verify`), 10개에서 6, 5개에서 5, 1개에서 6.
- **공시 없는 10개 중 오경보:** 0, 2, 1, 3.
- **크기마다 실행 한 번**이라 한두 계정 차이는 잡음 범위입니다.

정리: [exa.litkhai.dev/demos/account-enrichment/](https://exa.litkhai.dev/demos/account-enrichment/).

- `enrich.py <단계>`: `accounts`(무료, 목록과 정답표), `run N`(유료, N = 20, 10, 5, 1), `score`(무료). 표준 라이브러리만 쓰고, 데모 5 의 EDGAR 도우미와 `scripts/agent_report.py` 를 재사용합니다.
- `results/`:
  - `accounts.json`: 목록과 정답표
  - `batch-NN.json`: 묶음 크기마다 하나. 실행별 id, 멈춘 이유, 비용, 사용량, grounding 단위와 행
  - `score.json`: 점수
  - 저장하는 것은 회사명, 티커, 표준화한 직책, 날짜, 출처 도메인입니다. 사람 이름과 본문은 저장하지 않습니다.
- **상한:** $0.85. 이 데모의 장부 `demos` 행 합계로 실행마다 전에 확인합니다. 실행 id 는 폴링 전에 `results/.created.json`(gitignore)에 기록해, 폴링이 실패해도 다시 과금하지 않고 이어 받습니다.

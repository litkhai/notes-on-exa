# Websets

## English

Preview, a small Webset with an enrichment, Websets against Agent. Status: **run 2026-12-14**: labs 01, 02, 04 ran; 03 (imports) and 05 (webhooks) not run. Track cost $0.030.

Results, the lab list and design notes are on the site page: [exa.litkhai.dev/websets/](https://exa.litkhai.dev/websets/). Run: `python3 websets/labs.py 01 02` (or `all`) from the repository root. Python standard library only; `EXA_API_KEY` is read from `.env`. Each lab writes `websets/results/<lab>.json` (URLs, titles, sizes, timings, `costDollars`; no page text) and a row per call to `results/ledger.csv`, which stops further calls at `EXA_BUDGET` (default $8).

## 한국어

미리보기, 보강 항목이 있는 작은 Webset, Websets 대 Agent. 상태: **2026-12-14 실행**: 실습 01, 02, 04 실행. 03(imports)과 05(웹훅)는 미실행. 트랙 비용 $0.030.

결과, 실습 목록, 설계 포인트는 사이트 페이지에 있습니다: [exa.litkhai.dev/websets/](https://exa.litkhai.dev/websets/). 실행: 저장소 루트에서 `python3 websets/labs.py 01 02`(또는 `all`). Python 표준 라이브러리만 쓰고 `EXA_API_KEY` 는 `.env` 에서 읽습니다. 실습마다 `websets/results/<lab>.json`(URL, 제목, 크기, 시간, `costDollars`. 페이지 본문은 저장하지 않음)을 쓰고, 호출마다 `results/ledger.csv` 에 한 줄을 남기며, 합계가 `EXA_BUDGET`(기본 $8)에 닿으면 더 호출하지 않습니다.

# Contents

## English

Page contents for known URLs, freshness, per-URL failure, Monitors, Batch. Status: **run 2026-12-14**: labs 01–04 ran; 05 (Batch) is not enabled for this team. Track cost $0.031.

Results, the lab list and design notes are on the site page: [exa.litkhai.dev/contents/](https://exa.litkhai.dev/contents/). Run: `python3 contents/labs.py 01 02 03 04 05` (or `all`) from the repository root. Python standard library only; `EXA_API_KEY` is read from `.env`. Each lab writes `contents/results/<lab>.json` (URLs, titles, sizes, timings, `costDollars`; no page text) and a row per call to `results/ledger.csv`, which stops further calls at `EXA_BUDGET` (default $8).

## 한국어

알고 있는 URL 의 본문, 신선도, URL 별 실패, Monitors, Batch. 상태: **2026-12-14 실행**: 실습 01–04 실행. 05(Batch)는 이 팀에 열려 있지 않음. 트랙 비용 $0.031.

결과, 실습 목록, 설계 포인트는 사이트 페이지에 있습니다: [exa.litkhai.dev/contents/](https://exa.litkhai.dev/contents/). 실행: 저장소 루트에서 `python3 contents/labs.py 01 02 03 04 05`(또는 `all`). Python 표준 라이브러리만 쓰고 `EXA_API_KEY` 는 `.env` 에서 읽습니다. 실습마다 `contents/results/<lab>.json`(URL, 제목, 크기, 시간, `costDollars`. 페이지 본문은 저장하지 않음)을 쓰고, 호출마다 `results/ledger.csv` 에 한 줄을 남기며, 합계가 `EXA_BUDGET`(기본 $8)에 닿으면 더 호출하지 않습니다.

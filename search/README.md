# Search

## English

Search types, contents, filters, Deep Search, Snapshot, Decisions, Answer, data-specific search, people search. Status: **run 2026-12-14 and 2026-12-15**: labs 01–05 and 07–10 ran (09 and 10 on 2026-12-15); 06 (Snapshot) was refused by the free plan. Track cost $0.458.

Results, the lab list and design notes are on the site page: [exa.litkhai.dev/search/](https://exa.litkhai.dev/search/). Run: `python3 search/labs.py 01 02 03 04 05 06 07 08 09 10` (or `all`) from the repository root. Python standard library only; `EXA_API_KEY` is read from `.env`. Each lab writes `search/results/<lab>.json` (URLs, titles, sizes, timings, `costDollars`; no page text) and a row per call to `results/ledger.csv`, which stops further calls at `EXA_BUDGET` (default $20).

## 한국어

검색 타입, 본문, 필터, Deep Search, Snapshot, Decisions, Answer, 데이터별 검색, 사람 검색. 상태: **2026-12-14, 2026-12-15 실행**: 실습 01–05, 07–10 실행(09, 10 은 2026-12-15). 06(Snapshot)은 무료 플랜이 거절. 트랙 비용 $0.458.

결과, 실습 목록, 설계 포인트는 사이트 페이지에 있습니다: [exa.litkhai.dev/search/](https://exa.litkhai.dev/search/). 실행: 저장소 루트에서 `python3 search/labs.py 01 02 03 04 05 06 07 08 09 10`(또는 `all`). Python 표준 라이브러리만 쓰고 `EXA_API_KEY` 는 `.env` 에서 읽습니다. 실습마다 `search/results/<lab>.json`(URL, 제목, 크기, 시간, `costDollars`. 페이지 본문은 저장하지 않음)을 쓰고, 호출마다 `results/ledger.csv` 에 한 줄을 남기며, 합계가 `EXA_BUDGET`(기본 $20)에 닿으면 더 호출하지 않습니다.

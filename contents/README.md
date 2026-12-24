# Contents

## English

Page contents for known URLs, freshness, per-URL failure, Monitors, Batch, subpages, a monitor left running for a week. Status: **run 2026-12-14 to 2026-12-24**: labs 01–04 and 06–10 ran; 10 is a URL monitor on three pages, run three times on 2026-12-24 and deleted (`10 start | check | stop`); 08 is a daily monitor, nine runs from 2026-12-15 to 2026-12-22, then deleted (`python3 contents/labs.py 08 start | collect | stop`) (06 delivers monitor runs to `websets/webhook-receiver/`, deployed for the run and removed); 05 (Batch) is not enabled for this team (#8). Track cost $0.317: $0.217 by `costDollars` ($0.085 of it lab 07, run twice, and $0.101 lab 09), plus thirteen monitor runs at $0.007 each and lab 10's nine page reads at $0.001, read from the dashboard's request history because the runs return no cost.

Results, the lab list and design notes are on the site page: [exa.litkhai.dev/contents/](https://exa.litkhai.dev/contents/). Run: `python3 contents/labs.py 01 02 03 04 05 07` (06 needs `LAB06_URL`, `LAB06_STATE` and `LAB06_PROJECT`; see its docstring) from the repository root. Python standard library only; `EXA_API_KEY` is read from `.env`. Each lab writes `contents/results/<lab>.json` (URLs, titles, sizes, timings, `costDollars`; no page text) and a row per call to `results/ledger.csv`, which stops further calls at `EXA_BUDGET` (default $20).

## 한국어

알고 있는 URL 의 본문, 신선도, URL 별 실패, Monitors, Batch, 하위 페이지, 일주일 두는 모니터. 상태: **2026-12-14 ~ 2026-12-24 실행**: 실습 01–04, 06–10 실행. 10 은 페이지 세 개를 보는 URL 모니터로 2026-12-24 에 3회 돌리고 삭제(`10 start | check | stop`). 08 은 일일 모니터로 2026-12-15 ~ 2026-12-22 에 9회 돌고 삭제(`python3 contents/labs.py 08 start | collect | stop`)(06 은 모니터 실행을 `websets/webhook-receiver/` 로 전달, 실행 동안만 배포 후 삭제). 05(Batch)는 이 팀에 열려 있지 않음(#8). 트랙 비용 $0.317: `costDollars` 기준 $0.217(그중 $0.085 는 두 번 돌린 실습 07, $0.101 은 실습 09)에 모니터 실행 13회 × $0.007 과 실습 10 의 페이지 읽기 9건 × $0.001 을 더했습니다. 모니터 실행은 비용을 돌려주지 않아 대시보드 요청 기록에서 읽었습니다.

결과, 실습 목록, 설계 포인트는 사이트 페이지에 있습니다: [exa.litkhai.dev/contents/](https://exa.litkhai.dev/contents/). 실행: 저장소 루트에서 `python3 contents/labs.py 01 02 03 04 05 07`(06 은 `LAB06_URL`, `LAB06_STATE`, `LAB06_PROJECT` 필요, docstring 참고). Python 표준 라이브러리만 쓰고 `EXA_API_KEY` 는 `.env` 에서 읽습니다. 실습마다 `contents/results/<lab>.json`(URL, 제목, 크기, 시간, `costDollars`. 페이지 본문은 저장하지 않음)을 쓰고, 호출마다 `results/ledger.csv` 에 한 줄을 남기며, 합계가 `EXA_BUDGET`(기본 $20)에 닿으면 더 호출하지 않습니다.

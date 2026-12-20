# Websets

## English

Preview, a small Webset with an enrichment, imports, Websets against Agent, webhooks and their signatures, a monitor for three days. Status: **run 2026-12-14 to 2026-12-18**: labs 01–07 ran; 07 (a daily Websets monitor) ran three times, 2026-12-16 to 18 (`python3 websets/labs.py 07 start | collect | stop`) (05 runs 03 under a webhook; 06 verifies signatures on a receiver in `webhook-receiver/`, deployed for the run and removed). Track cost $0.405.

Results, the lab list and design notes are on the site page: [exa.litkhai.dev/websets/](https://exa.litkhai.dev/websets/). Run: `python3 websets/labs.py 01 02 03 05` (06 needs `LAB06_URL` and `LAB06_STATE`; see its docstring) from the repository root. Python standard library only; `EXA_API_KEY` is read from `.env`. Each lab writes `websets/results/<lab>.json` (URLs, titles, sizes, timings, `costDollars`; no page text) and a row per call to `results/ledger.csv`, which stops further calls at `EXA_BUDGET` (default $20).

## 한국어

미리보기, 보강 항목이 있는 작은 Webset, imports, Websets 대 Agent, 웹훅, 사흘 도는 모니터. 상태: **2026-12-14 ~ 2026-12-18 실행**: 실습 01–07 실행. 07(Websets 일일 모니터)은 2026-12-16 ~ 18 에 세 번 실행(`python3 websets/labs.py 07 start | collect | stop`)(05 가 웹훅을 건 채 03 을 돌림, 06 은 `webhook-receiver/` 의 수신처를 실행 동안만 배포해 서명 검증). 트랙 비용 $0.405.

결과, 실습 목록, 설계 포인트는 사이트 페이지에 있습니다: [exa.litkhai.dev/websets/](https://exa.litkhai.dev/websets/). 실행: 저장소 루트에서 `python3 websets/labs.py 01 02 03 05`(06 은 `LAB06_URL`, `LAB06_STATE` 필요, docstring 참고). Python 표준 라이브러리만 쓰고 `EXA_API_KEY` 는 `.env` 에서 읽습니다. 실습마다 `websets/results/<lab>.json`(URL, 제목, 크기, 시간, `costDollars`. 페이지 본문은 저장하지 않음)을 쓰고, 호출마다 `results/ledger.csv` 에 한 줄을 남기며, 합계가 `EXA_BUDGET`(기본 $20)에 닿으면 더 호출하지 않습니다.

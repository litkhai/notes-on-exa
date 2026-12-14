# Agent

## English

Exa Agent at fixed effort: first run, effort ladder, events, follow-up and stop, graceful stop at `high`, against your own Claude loop (lab 05: `pip install anthropic`). Status: **run 2026-12-14**: labs 01–04 and 06 ran; 05 is written and waits on a working Anthropic key. Track cost $0.786.

Results, the lab list and design notes are on the site page: [exa.litkhai.dev/agent/](https://exa.litkhai.dev/agent/). Run: `python3 agent/labs.py 01 02 03 04 06` (or `all`) from the repository root. Python standard library only; `EXA_API_KEY` is read from `.env`. Each lab writes `agent/results/<lab>.json` (URLs, titles, sizes, timings, `costDollars`; no page text) and a row per call to `results/ledger.csv`, which stops further calls at `EXA_BUDGET` (default $8).

## 한국어

고정 effort 의 Exa Agent: 첫 실행, effort 사다리, 이벤트, 후속 질문과 중지, `high` 에서 graceful stop, Claude 자체 루프와 비교(실습 05: `pip install anthropic`). 상태: **2026-12-14 실행**: 실습 01–04, 06 실행. 05 는 코드가 있고 동작하는 Anthropic 키를 기다림. 트랙 비용 $0.786.

결과, 실습 목록, 설계 포인트는 사이트 페이지에 있습니다: [exa.litkhai.dev/agent/](https://exa.litkhai.dev/agent/). 실행: 저장소 루트에서 `python3 agent/labs.py 01 02 03 04 06`(또는 `all`). Python 표준 라이브러리만 쓰고 `EXA_API_KEY` 는 `.env` 에서 읽습니다. 실습마다 `agent/results/<lab>.json`(URL, 제목, 크기, 시간, `costDollars`. 페이지 본문은 저장하지 않음)을 쓰고, 호출마다 `results/ledger.csv` 에 한 줄을 남기며, 합계가 `EXA_BUDGET`(기본 $8)에 닿으면 더 호출하지 않습니다.

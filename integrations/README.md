# Integrations

## English

Exa MCP without a key, Claude tool use, Langfuse tracing, AI SDK, OpenAI SDK compatibility. Status: **run 2026-12-14**: labs 01 and 05 ran; 02–04 need a model key, a Langfuse project or a key on Vercel. Track cost $0.005.

Results, the lab list and design notes are on the site page: [exa.litkhai.dev/integrations/](https://exa.litkhai.dev/integrations/). Run: `python3 integrations/labs.py 01 02 05` (or `all`) from the repository root. Python standard library only; `EXA_API_KEY` is read from `.env`. Each lab writes `integrations/results/<lab>.json` (URLs, titles, sizes, timings, `costDollars`; no page text) and a row per call to `results/ledger.csv`, which stops further calls at `EXA_BUDGET` (default $8).

## 한국어

키 없는 Exa MCP, Claude 도구 사용, Langfuse 추적, AI SDK, OpenAI SDK 호환. 상태: **2026-12-14 실행**: 실습 01, 05 실행. 02–04 는 모델 키, Langfuse 프로젝트, Vercel 의 키가 필요. 트랙 비용 $0.005.

결과, 실습 목록, 설계 포인트는 사이트 페이지에 있습니다: [exa.litkhai.dev/integrations/](https://exa.litkhai.dev/integrations/). 실행: 저장소 루트에서 `python3 integrations/labs.py 01 02 05`(또는 `all`). Python 표준 라이브러리만 쓰고 `EXA_API_KEY` 는 `.env` 에서 읽습니다. 실습마다 `integrations/results/<lab>.json`(URL, 제목, 크기, 시간, `costDollars`. 페이지 본문은 저장하지 않음)을 쓰고, 호출마다 `results/ledger.csv` 에 한 줄을 남기며, 합계가 `EXA_BUDGET`(기본 $8)에 닿으면 더 호출하지 않습니다.

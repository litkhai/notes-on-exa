# Agent

## English

Exa Agent at fixed effort: first run, effort ladder, events, follow-up and stop, graceful stop at `high`, against your own Claude loop (lab 05: `pip install anthropic`), Exa Connect with Polymarket and Financial Datasets alone and together (labs 07–09), and the same question without and with `browse` at `auto`, capped at $1 a run (lab 10). Status: **run 2026-12-14, labs 07–09 on 2026-12-15, lab 10 on 2026-12-24**: all ten labs ran. Track cost $0.904 of Exa credit (lab 05's Claude tokens, $0.089, are billed by Anthropic).

Results, the lab list and design notes are on the site page: [exa.litkhai.dev/agent/](https://exa.litkhai.dev/agent/). To read a finished run's stop reason, cost and grounding without spending, use `python3 scripts/agent_report.py <run id>` (`GET /agent/runs/{id}` is free); `--stored --save` re-reads the demos' runs into `agent/results/reading-results.json`. Run: `python3 agent/labs.py all` from the repository root. Python standard library only, except lab 05, which needs `pip install anthropic` and `ANTHROPIC_API_KEY`; keys are read from `.env`. Each lab writes `agent/results/<lab>.json` (URLs, titles, sizes, timings, `costDollars`; no page text) and a row per call to `results/ledger.csv`, which stops further calls at `EXA_BUDGET` (default $20).

`agent/obs_demo.py` makes the four runs and the run-history file for [Agent runs in Langfuse and ClickStack](https://exa.litkhai.dev/integrations/langfuse-clickstack/) (`run`, about $0.074; `history`, free). `agent/input_test.py` made two more runs ($0.05) whose records keep their request, so Langfuse shows it as Input.

## 한국어

고정 effort 의 Exa Agent: 첫 실행, effort 사다리, 이벤트, 후속 질문과 중지, `high` 에서 graceful stop, Claude 자체 루프와 비교(실습 05: `pip install anthropic`), Polymarket, Financial Datasets 를 붙인 Exa Connect, 따로 또 함께(실습 07–09), 같은 질문을 `auto` 로 `browse` 없이, 켜고(실습 10, 실행마다 상한 $1). 상태: **2026-12-14 실행, 실습 07–09 는 2026-12-15, 실습 10 은 2026-12-24**: 열 실습 모두 실행. 트랙 비용 Exa 크레딧 $0.904(실습 05 의 Claude 토큰 $0.089 는 Anthropic 청구).

결과, 실습 목록, 설계 포인트는 사이트 페이지에 있습니다: [exa.litkhai.dev/agent/](https://exa.litkhai.dev/agent/). 끝난 실행의 멈춘 이유, 비용, grounding 을 비용 없이 읽으려면 `python3 scripts/agent_report.py <실행 id>`(`GET /agent/runs/{id}` 는 무료). `--stored --save` 는 데모의 실행을 다시 읽어 `agent/results/reading-results.json` 에 씁니다. 실행: 저장소 루트에서 `python3 agent/labs.py all`. Python 표준 라이브러리만 쓰고(실습 05 만 `pip install anthropic` 과 `ANTHROPIC_API_KEY` 필요), 키는 `.env` 에서 읽습니다. 실습마다 `agent/results/<lab>.json`(URL, 제목, 크기, 시간, `costDollars`. 페이지 본문은 저장하지 않음)을 쓰고, 호출마다 `results/ledger.csv` 에 한 줄을 남기며, 합계가 `EXA_BUDGET`(기본 $20)에 닿으면 더 호출하지 않습니다.

`agent/obs_demo.py` 는 [Agent runs in Langfuse and ClickStack](https://exa.litkhai.dev/integrations/langfuse-clickstack/) 의 실행 4개와 실행 이력 파일을 만듭니다(`run` 약 $0.074, `history` 무료). `agent/input_test.py` 는 요청을 기록에 남긴 실행 2개($0.05)를 만들어, Langfuse 에서 Input 으로 보이게 합니다.

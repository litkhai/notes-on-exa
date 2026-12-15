# Integrations

## English

Exa MCP without a key, Claude tool use, Langfuse tracing, AI SDK, OpenAI SDK compatibility, exa-js and exa-py against plain HTTP, LangChain and LlamaIndex. Status: **run 2026-12-14**: all eight labs ran (03, 04 and 06–08 on 2026-12-15; 04's Vercel deployment removed afterwards). Track cost $0.264 of Exa credit (Claude tokens for 02 and 04, $0.159, are billed by Anthropic).

Results, the lab list and design notes are on the site page: [exa.litkhai.dev/integrations/](https://exa.litkhai.dev/integrations/). Run: `python3 integrations/labs.py 01 02 05` (03 needs a running Langfuse; 04 needs `integrations/vercel-ai-sdk/` deployed, `LAB04_URL` and `LAB04_TOKEN`; 06 needs `npm install` in `integrations/exa-js/`; 07 needs a venv in `integrations/exa-py/`: `python3 -m venv .venv && .venv/bin/pip install -r requirements.txt`; 08 needs `.venv-langchain` and `.venv-llamaindex` in `integrations/frameworks/`, each from its `requirements-*.txt`) from the repository root. Python standard library only, except lab 02, which needs `pip install anthropic` and `ANTHROPIC_API_KEY`, and lab 07, which runs exa-py in its own venv; keys are read from `.env`. Each lab writes `integrations/results/<lab>.json` (URLs, titles, sizes, timings, `costDollars`; no page text) and a row per call to `results/ledger.csv`, which stops further calls at `EXA_BUDGET` (default $8).

## 한국어

키 없는 Exa MCP, Claude 도구 사용, Langfuse 추적, AI SDK, OpenAI SDK 호환, 일반 HTTP 대비 exa-js 와 exa-py, LangChain 과 LlamaIndex. 상태: **2026-12-14 실행**: 여덟 실습 모두 실행(03, 04, 06–08 은 2026-12-15, 04 의 Vercel 배포는 실행 뒤 삭제). 트랙 비용 Exa 크레딧 $0.264(02, 04 의 Claude 토큰 $0.159 는 Anthropic 청구).

결과, 실습 목록, 설계 포인트는 사이트 페이지에 있습니다: [exa.litkhai.dev/integrations/](https://exa.litkhai.dev/integrations/). 실행: 저장소 루트에서 `python3 integrations/labs.py 01 02 05`(03 은 실행 중인 Langfuse, 04 는 배포된 `integrations/vercel-ai-sdk/` 와 `LAB04_URL`, `LAB04_TOKEN`, 06 은 `integrations/exa-js/` 에서 `npm install`, 07 은 `integrations/exa-py/` 에 venv 가 필요: `python3 -m venv .venv && .venv/bin/pip install -r requirements.txt`, 08 은 `integrations/frameworks/` 에 `requirements-*.txt` 로 만든 `.venv-langchain`, `.venv-llamaindex` 가 필요). Python 표준 라이브러리만 쓰고(실습 02 는 `pip install anthropic` 과 `ANTHROPIC_API_KEY` 가 필요하고, 실습 07 은 자체 venv 에서 exa-py 를 돌림), 키는 `.env` 에서 읽습니다. 실습마다 `integrations/results/<lab>.json`(URL, 제목, 크기, 시간, `costDollars`. 페이지 본문은 저장하지 않음)을 쓰고, 호출마다 `results/ledger.csv` 에 한 줄을 남기며, 합계가 `EXA_BUDGET`(기본 $8)에 닿으면 더 호출하지 않습니다.

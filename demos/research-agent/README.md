# Research agent demo

## English

One technical due-diligence brief (vLLM, SGLang and llama.cpp: latest release, license, maintainer, hardware, a recent change, each with a source URL), built two ways and checked. Status: **run 2026-12-19** ([#43](https://github.com/litkhai/notes-on-exa/issues/43)). A, Exa Agent: 4 runs, $0.149. B, a `claude-opus-5-5` loop over Exa `/search` and `/contents`: 3 runs, $0.080 of Exa plus $0.954 of Claude tokens. Every run filled all 27 fields. A at `minimal` gave the same core facts for $0.012 in 9 s. The citation check found 21 of 21 release values and 21 of 21 license values on their cited pages.

The write-up, tables and cost at 100 briefs a day: [exa.litkhai.dev/demos/research-agent/](https://exa.litkhai.dev/demos/research-agent/).

- `brief.py agent <effort>…`: A, one run per effort (`minimal`, `low` or `medium` only). Standard library.
- `brief.py loop full|highlights`: B with both tools, or with search only. Needs `anthropic` (a venv in `.venv/`, gitignored) and `ANTHROPIC_API_KEY` in the repository's `.env`.
- `brief.py check`: fetches each cited URL once and records only whether the cited value is on the page.
- `results/`: one JSON per run, with the brief, the URLs, tool calls, token usage and cost. Page text is not stored. Two maintainer fields that named a person were edited out after the run.

Caps: Exa $0.60, summed from the ledger's `demos` rows for this demo; Claude $1.00, summed from `results/loop-*.json`. Both are checked before every call.

## 한국어

기술 실사 브리프 하나(vLLM, SGLang, llama.cpp 의 최신 릴리스, 라이선스, 관리 주체, 하드웨어, 최근 변경, 각각 출처 URL 포함)를 두 방식으로 만들고 확인합니다. 상태: **2026-12-19 실행**([#43](https://github.com/litkhai/notes-on-exa/issues/43)). A, Exa Agent: 4회, $0.149. B, Exa `/search`·`/contents` 위의 `claude-opus-5-5` 루프: 3회, Exa $0.080 와 Claude 토큰 $0.954. 모든 실행이 27개 항목을 다 채웠습니다. A `minimal` 은 같은 핵심 사실을 $0.012, 9초에 냈습니다. 인용 확인에서 릴리스 값 21개 중 21개, 라이선스 값 21개 중 21개가 인용한 페이지에 있었습니다.

정리, 표, 하루 100건 기준 비용: [exa.litkhai.dev/demos/research-agent/](https://exa.litkhai.dev/demos/research-agent/).

- `brief.py agent <effort>…`: A, effort 마다 한 번(`minimal`, `low`, `medium` 만). 표준 라이브러리.
- `brief.py loop full|highlights`: 도구 둘 또는 검색만 쓰는 B. `anthropic`(`.venv/` 의 venv, gitignore)과 저장소 `.env` 의 `ANTHROPIC_API_KEY` 가 필요합니다.
- `brief.py check`: 인용한 URL 을 한 번씩 가져와, 인용한 값이 페이지에 있는지만 기록합니다.
- `results/`: 실행마다 JSON 하나. 브리프, URL, 도구 호출, 토큰 사용량, 비용. 페이지 본문은 저장하지 않습니다. 사람 이름이 들어간 관리 주체 항목 둘은 실행 뒤에 지웠습니다.

상한: Exa $0.60(이 데모의 장부 `demos` 행 합계), Claude $1.00(`results/loop-*.json` 합계). 두 상한 모두 호출 전마다 확인합니다.

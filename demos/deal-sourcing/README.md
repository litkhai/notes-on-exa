# Deal sourcing demo

## English

A list of startups building LLM inference infrastructure that raised a seed to Series B round in the last 12 months, sourced, enriched, checked and watched with five Exa products. Research for sourcing, not investment advice. Status: **run 2026-12-19** ([#45](https://github.com/litkhai/notes-on-exa/issues/45)), $0.446 of Exa, no Claude tokens.

- **Webset:** 10 companies from 184 candidates, all passing both criteria, with five columns filled 7–10 of 10, in 33 s for $0.300.
- **Checks:** a news search per company confirmed 8 of 10 claimed rounds ($0.070), and Answer described each company ($0.050).
- **Agent with Financial Datasets attached:** the run did not call the partner ($0.012).
- **Monitors:** two search monitors each ran once ($0.014, read from the dashboard).

The write-up: [exa.litkhai.dev/demos/deal-sourcing/](https://exa.litkhai.dev/demos/deal-sourcing/).

- `screen.py <step>…`: `preview`, `webset`, `verify`, `answer`, `connect`, `monitor`, `monitor-broad`, `cleanup`. Standard library only.
- `results/`: one JSON per step. Company names, URLs, enrichment values and source URLs are stored. People's names, page text, criteria reasoning and answer text are not. `.created.json` holds ids awaiting deletion and is gitignored.
- **Cap:** $0.70, summed from the ledger's `demos` rows for this demo and checked before every paid step. Every Webset and monitor is deleted at the end of its step.

## 한국어

최근 12개월 안에 시드~시리즈 B 라운드를 받은 LLM 추론 인프라 스타트업 목록을 Exa 제품 다섯 가지로 찾고, 보강하고, 확인하고, 지켜봅니다. 투자 대상을 찾는 조사이며 투자 조언이 아닙니다. 상태: **2026-12-19 실행**([#45](https://github.com/litkhai/notes-on-exa/issues/45)), Exa $0.446, Claude 토큰 없음.

- **Webset:** 후보 184개에서 10곳을 찾았고, 모두 두 기준을 통과했으며, 열 다섯 개가 10곳 중 7~10곳씩 채워졌습니다. 33초, $0.300.
- **확인:** 회사마다 뉴스 검색으로 주장한 라운드 10개 중 8개를 확인했고($0.070), Answer 로 회사마다 설명을 받았습니다($0.050).
- **Financial Datasets 를 붙인 Agent:** 실행은 그 파트너를 호출하지 않았습니다($0.012).
- **Monitors:** 검색 모니터 두 개를 한 번씩 실행했습니다($0.014, 대시보드에서 읽음).

정리: [exa.litkhai.dev/demos/deal-sourcing/](https://exa.litkhai.dev/demos/deal-sourcing/).

- `screen.py <단계>…`: `preview`, `webset`, `verify`, `answer`, `connect`, `monitor`, `monitor-broad`, `cleanup`. 표준 라이브러리만.
- `results/`: 단계마다 JSON 하나. 회사 이름, URL, 보강 값, 출처 URL 은 저장하고, 사람 이름, 페이지 본문, 판정 이유, 답변 본문은 저장하지 않습니다. `.created.json` 은 지울 id 목록이며 gitignore 됩니다.
- **상한:** $0.70. 이 데모의 장부 `demos` 행 합계로, 유료 단계 전마다 확인합니다. Webset 과 모니터는 각 단계가 끝날 때 지웁니다.

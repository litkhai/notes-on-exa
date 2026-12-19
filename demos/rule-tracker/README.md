# Rule tracker demo

## English

Three months (2026-09-19 to 2026-12-19) of final and proposed rules from four US financial regulators (SEC, CFTC, CFPB, FTC), with effective dates and open comment periods. Two ways, Search with structured summaries and Exa Agent, are scored against an answer key built free from the Federal Register API. Status: **run 2026-12-19** ([#51](https://github.com/litkhai/notes-on-exa/issues/51)), $0.421 of Exa, no Claude tokens.

- **Answer key:** 44 documents (16 final, 28 proposed), 12 comment periods open. One effective date the API left empty was taken from the document's text.
- **Search with summaries:** 32–33 found per run, $0.132 each. It hit the 10-result limit on the SEC (9–10 of 19). The agencies' own sites added one match, and that one was wrong.
- **Agent:** `low` found 42 and 36 for $0.025 each, with every "open" verdict right; `medium` found 42 for $0.100. The two documents nobody found are corrections.
- **Monitor:** one run, $0.007 (from the dashboard), returned two SEC proposed rules from two days before.

The write-up: [exa.litkhai.dev/demos/rule-tracker/](https://exa.litkhai.dev/demos/rule-tracker/).

- `track.py <step>`: `key`, `search [tag]`, `agent low|medium…`, `monitor`, `score`. Standard library only.
- `results/`: `key.json` (the answer key), one JSON per run, `score.json`. Document numbers, dates and URLs are stored; Federal Register URLs are cut to `federalregister.gov/d/<number>` because some slugs carry a petitioner's name. No page text.
- **Cap:** $0.65, summed from the ledger's `demos` rows for this demo and checked before every paid call. The monitor is deleted at the end of its step.

## 한국어

미국 금융 규제기관 네 곳(SEC, CFTC, CFPB, FTC)이 2026-09-19 ~ 2026-12-19 에 낸 최종 규칙과 규칙 제안을 시행일, 열린 의견 기간과 함께 찾습니다. 구조화 요약을 붙인 Search 와 Exa Agent 두 방법을 연방관보 API 로 무료로 만든 정답표로 채점합니다. 상태: **2026-12-19 실행**([#51](https://github.com/litkhai/notes-on-exa/issues/51)), Exa $0.421, Claude 토큰 없음.

- **정답표:** 문서 44개(최종 16, 제안 28), 열린 의견 기간 12개. API 가 비워 둔 시행일 하나는 문서 본문에서 가져왔습니다.
- **요약을 붙인 Search:** 실행마다 32~33개, 각 $0.132. SEC 에서 결과 10개 한도에 걸렸습니다(19개 중 9~10). 기관 자체 사이트는 한 건 맞췄는데 그 한 건이 틀렸습니다.
- **Agent:** `low` 는 각 $0.025 에 42개와 36개를 찾았고 "열림" 판정이 모두 맞았습니다. `medium` 은 $0.100 에 42개. 아무도 찾지 못한 두 문서는 정정 공고입니다.
- **모니터:** 한 번 실행, $0.007(대시보드), 이틀 전 SEC 규칙 제안 두 개를 돌려줬습니다.

정리: [exa.litkhai.dev/demos/rule-tracker/](https://exa.litkhai.dev/demos/rule-tracker/).

- `track.py <단계>`: `key`, `search [태그]`, `agent low|medium…`, `monitor`, `score`. 표준 라이브러리만 씁니다.
- `results/`: `key.json`(정답표), 실행마다 JSON 하나, `score.json`. 문서 번호, 날짜, URL 을 저장합니다. 연방관보 URL 은 청원인 이름이 들어가는 경우가 있어 `federalregister.gov/d/<번호>` 로 줄입니다. 페이지 본문은 저장하지 않습니다.
- **상한:** $0.65. 이 데모의 장부 `demos` 행 합계로, 유료 호출 전마다 확인합니다. 모니터는 단계가 끝날 때 지웁니다.

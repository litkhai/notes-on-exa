# Exec-change leads demo

## English

A sales lead list: US-listed software companies that announced an executive or board change from 2026-11-19 to 2026-12-19. Three ways, a Webset, Search with structured summaries and Exa Agent, are scored against an answer key built free from SEC EDGAR (8-K Item 5.02). Status: **run 2026-12-19** ([#53](https://github.com/litkhai/notes-on-exa/issues/53)), $1.553 of Exa against an estimate of $0.73, no Claude tokens.

- **Answer key:** 69 companies with SIC 7370–7374 and an Item 5.02 8-K in the window. Foreign issuers file 6-K, not 8-K, so the key cannot judge them; they are left out of precision.
- **Webset:** $1.226 for 20 accounts (2,426 candidates analysed), past the $1.10 cap on its own; 9 in the key, precision 0.56. The rest of the demo ran after a second approval, under a cap of $1.60.
- **Search with summaries:** 12 in the key per run, precision 0.38, $0.085 a run. Many hits were private companies.
- **Agent:** `low` found 12 and 17 for $0.025 each (precision 0.71 and 0.74); `medium` found 10 for $0.100.
- **Monitor:** one run, $0.007 (from the dashboard), two results naming Adobe and HubSpot.

The write-up: [exa.litkhai.dev/demos/exec-change-leads/](https://exa.litkhai.dev/demos/exec-change-leads/).

- `leads.py <step>`: `key`, `webset`, `search [tag]`, `agent low|medium…`, `monitor`, `score`, `cleanup`. Standard library only.
- `results/`: `key.json` (the answer key), one JSON per run, `score.json`. Company names, tickers, a canonical role, dates and source domains are stored. News URLs are not, because their slugs often carry the executive's name. No people's names, no page text.
- **Cap:** summed from the ledger's `demos` rows for this demo and checked before every paid call. The Webset's own cancel at $0.60 did not fire: its cost was read only after it finished. The Webset and the monitor are deleted at the end of their steps; ids awaiting deletion are kept in `results/.created.json` (gitignored).

## 한국어

영업 리드 목록: 2026-11-19 ~ 2026-12-19 에 임원이나 이사회 교체를 발표한 미국 상장 소프트웨어 기업. Webset, 구조화 요약을 붙인 Search, Exa Agent 세 방법을 SEC EDGAR(8-K Item 5.02)로 무료로 만든 정답표로 채점합니다. 상태: **2026-12-19 실행**([#53](https://github.com/litkhai/notes-on-exa/issues/53)), 견적 $0.73 에 Exa $1.553, Claude 토큰 없음.

- **정답표:** SIC 7370–7374 이고 기간 안에 Item 5.02 8-K 를 낸 회사 69개. 외국 발행사는 8-K 가 아니라 6-K 를 내므로 정답표로 판정할 수 없어 정밀도에서 뺍니다.
- **Webset:** 계정 20개에 $1.226(후보 2,426개 분석)로, 혼자서 상한 $1.10 을 넘었습니다. 정답표에 있는 것 9개, 정밀도 0.56. 나머지는 다시 승인을 받아 상한 $1.60 안에서 돌렸습니다.
- **요약을 붙인 Search:** 실행마다 정답표 12개, 정밀도 0.38, 실행당 $0.085. 비상장사가 많이 나왔습니다.
- **Agent:** `low` 는 각 $0.025 에 12개와 17개(정밀도 0.71, 0.74), `medium` 은 $0.100 에 10개.
- **모니터:** 한 번 실행, $0.007(대시보드), 결과 2개에 Adobe 와 HubSpot 이 나왔습니다.

정리: [exa.litkhai.dev/demos/exec-change-leads/](https://exa.litkhai.dev/demos/exec-change-leads/).

- `leads.py <단계>`: `key`, `webset`, `search [태그]`, `agent low|medium…`, `monitor`, `score`, `cleanup`. 표준 라이브러리만 씁니다.
- `results/`: `key.json`(정답표), 실행마다 JSON 하나, `score.json`. 회사명, 티커, 표준화한 직책, 날짜, 출처 도메인을 저장합니다. 뉴스 URL 은 슬러그에 임원 이름이 들어가는 경우가 많아 저장하지 않습니다. 사람 이름과 페이지 본문은 저장하지 않습니다.
- **상한:** 이 데모의 장부 `demos` 행 합계로, 유료 호출 전마다 확인합니다. Webset 자체의 $0.60 취소는 작동하지 않았습니다. 비용을 끝난 뒤에야 읽었기 때문입니다. Webset 과 모니터는 단계가 끝날 때 지우고, 지울 id 는 `results/.created.json`(gitignore)에 둡니다.

# Advisory triage demo

## English

A made-up Python lockfile (vllm, litellm, transformers, gradio) checked against the high and critical security advisories published from 2026-06-19 to 2026-12-19. Two ways, Search with structured summaries and Exa Agent, are scored against an answer key built free from GitHub. Defensive work. Status: **run 2026-12-19** ([#47](https://github.com/litkhai/notes-on-exa/issues/47)), $0.429 of Exa, no Claude tokens.

- **Answer key:** 48 advisories, 32 of them affecting the pins. 28 are only in the projects' own repository advisories, not yet in the GitHub Advisory Database.
- **Search with summaries:** 17–18 found per run, $0.136 each; the code-made "affected" verdicts had no errors.
- **Agent:** `low` found 22–25 for $0.025 but got 11–13 verdicts wrong, consistent with comparing versions as text. `medium` found 14 for $0.100 with no wrong verdicts.
- **Monitor:** one run, $0.007 (from the dashboard), returned the four advisories published the day before.

The write-up: [exa.litkhai.dev/demos/advisory-triage/](https://exa.litkhai.dev/demos/advisory-triage/).

- `triage.py <step>`: `key`, `search [tag]`, `agent low|medium…`, `monitor`, `score`. Standard library and `gh`.
- `results/`: `key.json` (the answer key), one JSON per run, `score.json`. Advisory ids, versions and URLs are stored. Page text and exploit details are not.
- **Cap:** $0.65, summed from the ledger's `demos` rows for this demo and checked before every paid call. The monitor is deleted at the end of its step.

## 한국어

지어낸 Python 잠금 파일(vllm, litellm, transformers, gradio)을 2026-06-19 ~ 2026-12-19 에 공개된 high·critical 보안 권고와 대조합니다. 구조화 요약을 붙인 Search 와 Exa Agent 두 방법을 GitHub 에서 무료로 만든 정답표로 채점합니다. 방어 목적입니다. 상태: **2026-12-19 실행**([#47](https://github.com/litkhai/notes-on-exa/issues/47)), Exa $0.429, Claude 토큰 없음.

- **정답표:** 권고 48개, 그중 32개가 고정 버전에 해당. 28개는 프로젝트 저장소 권고에만 있고 아직 GitHub Advisory Database 에 없습니다.
- **요약을 붙인 Search:** 실행마다 17~18개, 각 $0.136. 코드가 내린 "해당" 판정은 틀린 것이 없었습니다.
- **Agent:** `low` 는 $0.025 에 22~25개를 찾았지만 판정 11~13개가 틀렸습니다. 버전을 글자로 비교한 것과 맞습니다. `medium` 은 $0.100 에 14개, 틀린 판정 없음.
- **모니터:** 한 번 실행, $0.007(대시보드), 전날 공개된 권고 네 개를 돌려줬습니다.

정리: [exa.litkhai.dev/demos/advisory-triage/](https://exa.litkhai.dev/demos/advisory-triage/).

- `triage.py <단계>`: `key`, `search [태그]`, `agent low|medium…`, `monitor`, `score`. 표준 라이브러리와 `gh`.
- `results/`: `key.json`(정답표), 실행마다 JSON 하나, `score.json`. 권고 id, 버전, URL 은 저장하고 페이지 본문과 공격 세부는 저장하지 않습니다.
- **상한:** $0.65. 이 데모의 장부 `demos` 행 합계로, 유료 호출 전마다 확인합니다. 모니터는 단계가 끝날 때 지웁니다.

---
layout: default
title: Demos
permalink: /demos/
---

# Demos

<div class="lang" data-lang="en" markdown="1">

## English

<div class="note" markdown="1">
**Status: 5 of 5 run (2026-12-19)**

- Each demo is a real task from one industry, built with the Exa products that fit it, run end to end and costed
- Each is estimated on its own issue and runs inside an approved cap
</div>

The [Options]({{ '/options/' | relative_url }}) pages show what each setting does on its own. The demos put the products together on one job and ask the practical questions: which product fits, what it costs per task, and how far you can trust the output.

| Demo | Question | Products | Status |
|---|---|---|---|
| [Research agent]({{ '/demos/research-agent/' | relative_url }}) | Exa Agent, or your own Claude loop over Search and Contents, for a cited due-diligence brief? | Agent, Search, Contents | Run 2026-12-19 ([#43](https://github.com/litkhai/notes-on-exa/issues/43)) |
| [Deal sourcing]({{ '/demos/deal-sourcing/' | relative_url }}) (investment) | Can a Webset source a startup list with funding columns, and how many of its rounds does the news confirm? | Websets, Search, Answer, Agent with Exa Connect, Monitors | Run 2026-12-19 ([#45](https://github.com/litkhai/notes-on-exa/issues/45)) |
| [Advisory triage]({{ '/demos/advisory-triage/' | relative_url }}) (security) | Which recent advisories affect a lockfile's pins: Search with structured summaries, or Exa Agent, scored against GitHub's advisories? | Search, Agent, Monitors | Run 2026-12-19 ([#47](https://github.com/litkhai/notes-on-exa/issues/47)) |
| [Rule tracker]({{ '/demos/rule-tracker/' | relative_url }}) (regulatory) | Which final and proposed rules did four US financial regulators publish, and which comment periods are open: Search with structured summaries, or Exa Agent, scored against the Federal Register? | Search, Agent, Monitors | Run 2026-12-19 ([#51](https://github.com/litkhai/notes-on-exa/issues/51)) |
| [Exec-change leads]({{ '/demos/exec-change-leads/' | relative_url }}) (sales) | Which US-listed software companies changed an executive or board member in the last 30 days: a Webset, Search with structured summaries, or Exa Agent, scored against SEC EDGAR? | Websets, Search, Agent, Monitors | Run 2026-12-19 ([#53](https://github.com/litkhai/notes-on-exa/issues/53)) |

Code lives in [`demos/`](https://github.com/litkhai/notes-on-exa/tree/main/demos), one folder per demo. Exa calls go to the ledger under track `demos`; Claude token costs are kept in each demo's results.

</div>

<div class="lang" data-lang="ko" markdown="1">

## 한국어

<div class="note" markdown="1">
**상태: 5개 모두 실행(2026-12-19)**

- 데모마다 한 산업의 실제 과제를, 맞는 Exa 제품으로 만들어 처음부터 끝까지 돌리고 비용을 계산합니다
- 데모마다 이슈에서 따로 견적을 내고, 승인된 상한 안에서 돌립니다
</div>

[Options]({{ '/options/' | relative_url }}) 페이지는 설정 하나하나가 무엇을 하는지 보여 줍니다. 데모는 제품들을 한 작업에 묶어 실무 질문을 던집니다. 어떤 제품이 맞는지, 과제당 얼마인지, 결과를 얼마나 믿을 수 있는지입니다.

| 데모 | 질문 | 제품 | 상태 |
|---|---|---|---|
| [Research agent]({{ '/demos/research-agent/' | relative_url }}) | 인용이 달린 실사 브리프를 Exa Agent 로 만들까, Search·Contents 위의 Claude 루프로 만들까? | Agent, Search, Contents | 2026-12-19 실행([#43](https://github.com/litkhai/notes-on-exa/issues/43)) |
| [Deal sourcing]({{ '/demos/deal-sourcing/' | relative_url }})(투자) | Webset 으로 투자 정보 열이 달린 스타트업 목록을 만들 수 있나, 그 라운드 중 몇 개를 뉴스가 확인하나? | Websets, Search, Answer, Exa Connect 를 붙인 Agent, Monitors | 2026-12-19 실행([#45](https://github.com/litkhai/notes-on-exa/issues/45)) |
| [Advisory triage]({{ '/demos/advisory-triage/' | relative_url }})(보안) | 최근 권고 중 잠금 파일의 고정 버전에 해당하는 것은? 구조화 요약을 붙인 Search 와 Exa Agent 를 GitHub 권고로 채점 | Search, Agent, Monitors | 2026-12-19 실행([#47](https://github.com/litkhai/notes-on-exa/issues/47)) |
| [Rule tracker]({{ '/demos/rule-tracker/' | relative_url }})(규제) | 미국 금융 규제기관 네 곳이 낸 최종 규칙과 규칙 제안은 무엇이고, 의견 기간이 열린 것은? 구조화 요약을 붙인 Search 와 Exa Agent 를 연방관보로 채점 | Search, Agent, Monitors | 2026-12-19 실행([#51](https://github.com/litkhai/notes-on-exa/issues/51)) |
| [Exec-change leads]({{ '/demos/exec-change-leads/' | relative_url }})(영업) | 최근 30일에 임원이나 이사를 바꾼 미국 상장 소프트웨어 기업은? Webset, 구조화 요약을 붙인 Search, Exa Agent 를 SEC EDGAR 로 채점 | Websets, Search, Agent, Monitors | 2026-12-19 실행([#53](https://github.com/litkhai/notes-on-exa/issues/53)) |

코드는 [`demos/`](https://github.com/litkhai/notes-on-exa/tree/main/demos) 에 데모마다 폴더 하나로 있습니다. Exa 호출은 장부의 `demos` 트랙에, Claude 토큰 비용은 각 데모의 결과에 남습니다.

</div>

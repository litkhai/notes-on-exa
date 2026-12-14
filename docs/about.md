---
layout: default
title: About
permalink: /about/
---

# About

<div class="lang" data-lang="en" markdown="1">

## English

Unofficial notes and hands-on labs for Exa, written by one person. Not affiliated with Exa.

### How the labs are kept honest

- **A claim says where it came from.** Docs facts carry the date the page was read; measured figures carry the date, place and SDK version of the run.
- **Planned is not run.** Every page opens with its status. A lab becomes *run* only after it was executed end to end, with output pasted.
- **Cost is shown before and after.** Each lab states its planned cost at list prices and, once run, the `costDollars` it actually used.
- **Results have a shelf life.** A weekly check compares the pricing page, the docs page list, pinned packages and SDK defaults with what the labs ran against and opens a `re-verify` issue on any change; every lab is re-run each quarter.
- **Keys never enter the repository.** `EXA_API_KEY` lives in a gitignored `.env`; gitleaks runs before every commit and on every pull request.

<figure class="shot"><img src="{{ '/assets/shots/detail-drift.png' | relative_url }}" alt="scripts/drift.py output with a baseline edited by hand: pricing row, docs page, npm version and SDK default each reported, exit 1; then the real baseline, no drift, exit 0"><figcaption>The drift check, with a fault injected into its baseline to show it fires, then against the real one. <code>.github/workflows/drift.yml</code> runs it weekly.</figcaption></figure>

### The site

| Choice | Why |
|---|---|
| Jekyll with a hand-written layout, shared with runpod-hols | No upstream theme to break; one language toggle for both languages |
| Palette read from the Exa docs' CSS | `#1018EB`, `#98B6FC`, `#0C0C10` — not invented colours |
| Serif headings in system fonts | Echoes exa.ai's headlines without loading a web font |
| A plain blue square, not Exa's logo | The site is unofficial |

### Related

- [runpod-hols](https://runpod.litkhai.dev) and [notes-on-redis](https://redis.litkhai.dev), built the same way.
- [Search benchmark]({{ '/benchmark/' | relative_url }}), the Langfuse measurement these labs build on, written up on this site; its code is in [langfuse-hols](https://github.com/litkhai/langfuse-hols/tree/main/labs/v4/search-bench).

</div>

<div class="lang" data-lang="ko" markdown="1">

## 한국어

한 사람이 쓰는 Exa 비공식 노트와 실습입니다. Exa 와 관계없습니다.

### 실습을 정직하게 유지하는 방법

- **주장은 출처를 밝힙니다.** 문서에서 온 사실은 읽은 날짜를, 측정한 수치는 실행 날짜·장소·SDK 버전을 붙입니다.
- **계획은 실행이 아닙니다.** 모든 페이지는 상태로 시작합니다. 처음부터 끝까지 실행하고 출력을 붙인 뒤에야 *실행됨* 이 됩니다.
- **비용은 전후로 보여 줍니다.** 실습마다 정가 기준 계획 비용을, 실행 후에는 실제로 쓴 `costDollars` 를 적습니다.
- **결과에는 유효 기간이 있습니다.** 매주 가격표, 문서 목록, 고정한 패키지, SDK 기본값을 실습 당시와 비교해 바뀌면 `re-verify` 이슈를 열고, 분기마다 모든 실습을 다시 돌립니다.
- **키는 저장소에 들어가지 않습니다.** `EXA_API_KEY` 는 gitignore 된 `.env` 에 두고, 커밋마다 그리고 PR 마다 gitleaks 가 돕니다.

<figure class="shot"><img src="{{ '/assets/shots/detail-drift.png' | relative_url }}" alt="기준 파일을 일부러 고친 scripts/drift.py 출력: 가격표 행, 문서 페이지, npm 버전, SDK 기본값 변화가 각각 보고되고 exit 1, 이어서 실제 기준 파일로는 변화 없음 exit 0"><figcaption>기준 파일에 일부러 결함을 넣어 검사가 걸리는지 확인한 뒤, 실제 기준 파일로 돌린 드리프트 검사. <code>.github/workflows/drift.yml</code> 이 매주 실행합니다.</figcaption></figure>

### 사이트

| 선택 | 이유 |
|---|---|
| runpod-hols 와 같은 직접 쓴 레이아웃의 Jekyll | 깨질 외부 테마가 없고, 두 언어를 하나의 토글로 |
| Exa 문서 CSS 에서 읽은 색 | `#1018EB`, `#98B6FC`, `#0C0C10`. 지어낸 색이 아니다 |
| 시스템 폰트의 세리프 제목 | 웹 폰트 없이 exa.ai 제목의 느낌을 따른다 |
| Exa 로고가 아닌 단순한 파란 사각형 | 비공식 사이트이므로 |

### 관련

- 같은 방식으로 만든 [runpod-hols](https://runpod.litkhai.dev)와 [notes-on-redis](https://redis.litkhai.dev).
- 이 실습의 바탕이 된 Langfuse 측정을 이 사이트에 정리한 [검색 벤치마크]({{ '/benchmark/' | relative_url }}). 코드는 [langfuse-hols](https://github.com/litkhai/langfuse-hols/tree/main/labs/v4/search-bench)에 있습니다.

</div>

---
layout: default
title: "15 n8n"
permalink: /integrations/n8n/
---

# 15 n8n

<div class="lang" data-lang="en" markdown="1">

## English

<div class="warn" markdown="1">
**Status: Run 2026-12-20**

- Part of the [Integrations]({{ '/integrations/' | relative_url }}) track.
- Exa doc: [n8n](https://exa.ai/docs/integrations/n8n.md)
- Code: [`integrations/n8n/`](https://github.com/litkhai/notes-on-exa/tree/main/integrations/n8n/)
- Result file: [`integrations/results/15-n8n.json`](https://github.com/litkhai/notes-on-exa/blob/main/integrations/results/15-n8n.json)
</div>

### What was run

n8n self-hosted in Docker with the community node `n8n-nodes-exa-official`, driven from the CLI only: no editor UI and no n8n account. `integrations/n8n/run.sh` installs the node with npm into the data folder, imports an Exa credential and the workflow, and runs it with `n8n execute`. The workflow ([`workflow.json`](https://github.com/litkhai/notes-on-exa/blob/main/integrations/n8n/workflow.json)) is a manual trigger feeding two Exa Search nodes, three results each: one with output format *Results Only*, one with *Text*.

### Results

Run 2026-12-20, n8n 3.6.8 (`docker.n8n.io/n8nio/n8n:latest`, Node v26.15.1), `n8n-nodes-exa-official` 0.5.2 (node type `exa`, version 2.1). Two searches, $0.014.

- **Results Only**: one n8n item per result, with title, URL, date and highlights (highlights are on by default in node version 2.1). `costDollars` and `requestId` are dropped, so the cost came from request history.
- **Text**: sends `outputSchema: {type: text}` and returns one item, an answer with `grounding` (two citations, confidence high). It dated 25.7 to 2025-08-07, the release blog's date, not July 24, 2025, the changelog date the framework labs found.
- **What got in the way.** Importing the credential fails with *No active encryption key found* until the server has started once. `n8n execute` cannot run beside a running server (task broker port 5679 in use). npm on this image holds back install scripts; the node loaded without them. The credential's test sends a real `/search` (`type: instant`, one result), so testing a credential spends.

### Screens

<figure class="shot"><img src="{{ '/assets/shots/detail-n8n.png' | relative_url }}" alt="n8n: terminal rendering of the result file, each node's status, time and output"><figcaption>Drawn by <code>scripts/render-detail-shots.py</code> from <code>integrations/results/15-n8n.json</code>; numbers unchanged.</figcaption></figure>

<figure class="shot"><img src="{{ '/assets/shots/dashboard-requests-lab11-15.webp' | relative_url }}" alt="Request History, Search tab: two n8n rows of the ClickHouse UPDATE question at $0.0070 with 3 results and source API plus N8N, then lab 14's two searches with source API only, lab 13's search with API plus EXA-PY-SDK, lab 12's with API plus AG2, and lab 13's three earlier searches with API plus EXA-PY-SDK"><figcaption>Labs 11 to 15 in request history: n8n and AG2 have their own tag, Pydantic AI and CrewAI show up as exa-py, a hand-written tool shows only API.</figcaption></figure>

- **n8n has its own tag.** Both searches show `N8N` next to `API`.

The editor UI is not shown: it needs an n8n owner account, which was not created.

[← All integration labs]({{ '/integrations/' | relative_url }})

</div>

<div class="lang" data-lang="ko" markdown="1">

## 한국어

<div class="warn" markdown="1">
**상태: 실행 2026-12-20**

- [Integrations]({{ '/integrations/' | relative_url }}) 트랙의 한 실습입니다.
- Exa 문서: [n8n](https://exa.ai/docs/integrations/n8n.md)
- 코드: [`integrations/n8n/`](https://github.com/litkhai/notes-on-exa/tree/main/integrations/n8n/)
- 결과 파일: [`integrations/results/15-n8n.json`](https://github.com/litkhai/notes-on-exa/blob/main/integrations/results/15-n8n.json)
</div>

### 무엇을 돌렸나

Docker 에 직접 띄운 n8n 에 커뮤니티 노드 `n8n-nodes-exa-official` 을 설치하고 CLI 로만 실행했습니다. 편집기 UI 도, n8n 계정도 쓰지 않았습니다. `integrations/n8n/run.sh` 가 데이터 폴더에 npm 으로 노드를 설치하고, Exa 자격 증명과 워크플로를 가져와 `n8n execute` 로 실행합니다. 워크플로([`workflow.json`](https://github.com/litkhai/notes-on-exa/blob/main/integrations/n8n/workflow.json))는 수동 트리거 하나에 Exa Search 노드 두 개를 이은 것으로, 각각 결과 3개, 출력 형식은 *Results Only* 와 *Text* 입니다.

### 결과

2026-12-20 실행, n8n 3.6.8(`docker.n8n.io/n8nio/n8n:latest`, Node v26.15.1), `n8n-nodes-exa-official` 0.5.2(노드 타입 `exa`, 버전 2.1). 검색 2회, $0.014.

- **Results Only**: 결과마다 n8n 아이템 하나, 제목, URL, 날짜, 하이라이트(노드 버전 2.1 은 하이라이트가 기본값). `costDollars` 와 `requestId` 는 빠지므로 비용은 요청 기록에서 가져왔습니다.
- **Text**: `outputSchema: {type: text}` 를 보내고 아이템 하나, `grounding`(인용 2개, 신뢰도 high)이 붙은 답을 돌려줍니다. 25.7 의 날짜를 프레임워크 실습들이 찾은 변경 기록 날짜 2025-07-24 가 아니라 릴리스 블로그 날짜 2025-08-07 로 답했습니다.
- **걸린 것들.** 서버를 한 번 띄우기 전에는 자격 증명 가져오기가 *No active encryption key found* 로 실패합니다. 서버가 떠 있으면 `n8n execute` 가 돌지 않습니다(태스크 브로커 포트 5679 사용 중). 이 이미지의 npm 은 설치 스크립트를 보류하지만 노드는 그대로 로드됐습니다. 자격 증명 테스트는 실제 `/search`(`type: instant`, 결과 1개)를 보내므로 테스트에도 비용이 듭니다.

### 화면

<figure class="shot"><img src="{{ '/assets/shots/detail-n8n.png' | relative_url }}" alt="n8n: 결과 파일을 그린 터미널 화면, 노드마다 상태, 시간, 출력"><figcaption><code>scripts/render-detail-shots.py</code> 가 <code>integrations/results/15-n8n.json</code> 에서 그린 화면. 숫자는 그대로입니다.</figcaption></figure>

<figure class="shot"><img src="{{ '/assets/shots/dashboard-requests-lab11-15.webp' | relative_url }}" alt="요청 기록 Search 탭: ClickHouse UPDATE 질문의 n8n 2행($0.0070, 결과 3, 출처 API·N8N), 이어서 출처가 API 뿐인 실습 14 의 검색 2회, API·EXA-PY-SDK 인 실습 13 검색, API·AG2 인 실습 12 검색, API·EXA-PY-SDK 인 실습 13 의 앞선 검색 3회"><figcaption>요청 기록의 실습 11 ~ 15: n8n 과 AG2 는 자기 태그가 있고, Pydantic AI 와 CrewAI 는 exa-py 로, 직접 쓴 도구는 API 로만 보입니다.</figcaption></figure>

- **n8n 은 자기 태그가 있습니다.** 두 검색 모두 `API` 옆에 `N8N` 이 붙습니다.

편집기 UI 화면은 없습니다. n8n 소유자 계정이 필요한데 만들지 않았습니다.

[← 연동 실습 전체]({{ '/integrations/' | relative_url }})

</div>

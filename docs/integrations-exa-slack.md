---
layout: default
title: "09 Exa in Slack"
permalink: /integrations/exa-slack/
---

# 09 Exa in Slack

<div class="lang" data-lang="en" markdown="1">

## English

<div class="warn" markdown="1">
**Status: Run 2026-12-19 (DM, [#55](https://github.com/litkhai/notes-on-exa/issues/55)) and 2026-12-20 (channel, [#80](https://github.com/litkhai/notes-on-exa/issues/80))**

- Part of the [Integrations]({{ '/integrations/' | relative_url }}) track.
- Exa doc: [Exa in Slack](https://exa.ai/docs/integrations/exa-slack.md), read 2026-12-19
- Code: none. Run by hand in Slack; each run's cost read with the free `GET /agent/runs/{id}`.
- Result file: [`integrations/results/09-exa-in-slack.json`](https://github.com/litkhai/notes-on-exa/blob/main/integrations/results/09-exa-in-slack.json)
</div>

### What it is

A Slack app installed from Dashboard → Exa in Slack through Slack's OAuth, with no key. Mention @Exa in a channel or DM it and it answers in a thread. **Each request is one Exa Agent run billed to the team.**

| Key concept | What was seen |
|---|---|
| Install | Dashboard → Exa in Slack → Install, then Slack's OAuth screen. The dashboard lists the installation: workspace, date, who installed it |
| Scopes | 15 bot token scopes, among them `channels:history`, `groups:history` and `users:read.email`. Exa receives only channels it is invited to and its own DMs |
| Where it answers | In a thread under the question, starting with *I'm researching this now.*, then a one-line answer, a table and cited sources |
| What a run is sent | The question rewritten into a longer query, with a fixed system prompt on formatting, citations and answer language (2,234 characters in the channel runs) |
| Cost | Not shown in the dashboard's Agent tab, which lists the run with the rewritten query and duration. `GET /agent/runs/{id}` with the team's key returns it; `GET /agent/runs` did not list Slack runs |

### What was run

| When | Where | Question | Run settings | Cost |
|---|---|---|---|---|
| 12-19 22:09 | DM, asked by hand | *What are the latest developments in AI search?* | `effort: "auto"`, `maxCostDollars: 5`; 23 searches, 87 s | $0.291 |
| 12-19 22:14 | DM, Q1 | *What changed in the Exa API docs this month? Cite the pages.* | `effort: "auto"`, `maxCostDollars: 5`; 10 searches, 58 s | $0.167 |
| 12-19 | DM, Q2: reply in Q1's thread, no mention | *Which of those changes affect the /search endpoint?* | **No new run** | $0 |
| 12-19 22:19 | DM, Q3 | *Using Fiber.ai, list five public AI infrastructure companies and their headquarters.* | Not rewritten; `effort: "low"`, no budget, `dataSources: [{provider: "fiber"}]`; 37 s | $0.645 ($0.62 Fiber) |
| 12-20 16:54 | Channel, @Exa | *Which ClickHouse release added lightweight UPDATE statements, and when was it released? Cite the source.* | Rewritten (126 characters); `effort: "low"`, no budget; 3 searches, 2.9 s | $0.025 |
| 12-20 16:56 | Channel: reply in that thread, no mention | *Does that release also cover lightweight DELETE, or did that come earlier?* | **A new run**, rewritten with the thread's context (279 characters); `effort: "low"`; 3 searches, 3.4 s | $0.025 |
| 12-20 16:57 | Channel, @Exa | *List three open-source vector databases with their latest stable release and its date. Cite sources.* | Rewritten (269 characters); `effort: "low"`; 3 searches, 3.2 s | $0.025 |

Six runs, $1.178. The channel was a private test channel with only the author and the Exa agent.

### Results

- **DM runs went at `effort: "auto"` with a $5 budget; channel runs a day later went at `effort: "low"` with no budget**, $0.025 each, 3 searches. The request keys of the channel runs were `query`, `systemPrompt` and `effort` only. Whether the difference comes from DM versus channel or from a change to the app between the two days was not tested.
- **A thread reply with no mention made a new run in the channel but not in the DM.** In the DM the follow-up was answered and the balance fell by exactly Q1 plus Q3; in the channel the follow-up appears on the Agent tab as its own run, its query rewritten to name ClickHouse 25.7.
- **Naming an Exa Connect provider changes the run.** Q3 went unrewritten with `dataSources: [{provider: "fiber"}]`, and seven Fiber calls cost $0.62 of its $0.645.
- Answers were checked for shape only. None of the versions or dates in them were checked against their sources.

### Screens

<figure class="shot"><img src="{{ '/assets/shots/dashboard-exa-in-slack.png' | relative_url }}" alt="Dashboard, Exa in Slack: an Add Exa Agent to Slack card with an Install button, an Installations table with one row installed December 19 2026 at 22:07, and three cards: Ask Exa anywhere, Exa Connect providers, Structured lists and tables"><figcaption>Dashboard → Exa in Slack after the install. Workspace, name, email and balance hidden.</figcaption></figure>

<figure class="shot"><img src="{{ '/assets/shots/slack-about.webp' | relative_url }}" alt="The Exa app's About tab in Slack: what Exa is for, Run Exa Agent by mentioning @Exa with your query, mention @Exa, categories Productivity and Analytics"><figcaption>The app's About tab (Slack's own labels are in Korean).</figcaption></figure>

<figure class="shot"><img src="{{ '/assets/shots/slack-scopes.webp' | relative_url }}" alt="The About tab's security section: the app has 15 bot token scopes, app_mentions:read, channels:join, chat:write, chat:write.customize, files:write, im:write, assistant:write, channels:history, channels:read, files:read, groups:history, groups:read, im:history, users:read, users:read.email"><figcaption>The 15 bot token scopes.</figcaption></figure>

<figure class="shot"><img src="{{ '/assets/shots/slack-dm-list.webp' | relative_url }}" alt="The DM with Exa: three questions, each with a thread of replies; the second thread has four replies including the follow-up"><figcaption>The DM on 12-19: the question asked by hand, Q1 (its thread holds Q2) and Q3. Name and avatar hidden.</figcaption></figure>

<figure class="shot"><img src="{{ '/assets/shots/slack-dm-thread.png' | relative_url }}" alt="Slack DM with Exa: two questions in the channel, and Q1's thread on the right with Exa's one-line answer about the December changelog entries and the start of a table of documentation changes"><figcaption>DM Q1: a one-line answer, then tables with links. Workspace, names and avatars hidden.</figcaption></figure>

<figure class="shot"><img src="{{ '/assets/shots/slack-dm-fiber.png' | relative_url }}" alt="Slack DM with Exa: Q3 naming Fiber.ai and its thread on the right with a Companies and headquarters table listing Oracle in Austin, Texas and NVIDIA, Intel and AMD in Santa Clara, California"><figcaption>DM Q3: the Fiber.ai question. Seven Fiber calls cost $0.62 of its $0.645.</figcaption></figure>

<figure class="shot"><img src="{{ '/assets/shots/slack-channel-q1.webp' | relative_url }}" alt="A private channel with Exa: the @Exa ClickHouse question, and its thread with Exa's answer, release 25.7 released 2025-07-24, a one-row table and cited ClickHouse sources"><figcaption>Channel Q1 on 12-20, answered in about 3 seconds for $0.025. Name and avatar hidden.</figcaption></figure>

<figure class="shot"><img src="{{ '/assets/shots/slack-channel-followup.webp' | relative_url }}" alt="The same thread: a follow-up with no mention asking whether that release covers lightweight DELETE, and Exa's answer that lightweight DELETE came in 22.8 on 2022-08-18 with a release history table"><figcaption>The follow-up with no mention: in a channel it made a new run.</figcaption></figure>

<figure class="shot"><img src="{{ '/assets/shots/dashboard-agent-slack-followup.webp' | relative_url }}" alt="Request history, Agent tab: the follow-up run's detail with its rewritten query naming ClickHouse 25.7 and its output; the list shows the two channel runs above earlier runs"><figcaption>The follow-up on the dashboard's Agent tab: the rewritten query and output, but no cost.</figcaption></figure>

<figure class="shot"><img src="{{ '/assets/shots/slack-channel-q2.webp' | relative_url }}" alt="Channel Q2: the vector database question and its thread with a three-row table of Qdrant, Milvus and Weaviate with versions and release dates"><figcaption>Channel Q2: a list question, the same $0.025.</figcaption></figure>

### Not covered

`!ultra` (Agent Ultra) and `!max`, file attachments, and a public channel with other members.

[← All integration labs]({{ '/integrations/' | relative_url }})

</div>

<div class="lang" data-lang="ko" markdown="1">

## 한국어

<div class="warn" markdown="1">
**상태: 실행 2026-12-19(DM, [#55](https://github.com/litkhai/notes-on-exa/issues/55)), 2026-12-20(채널, [#80](https://github.com/litkhai/notes-on-exa/issues/80))**

- [Integrations]({{ '/integrations/' | relative_url }}) 트랙의 한 실습입니다.
- Exa 문서: [Exa in Slack](https://exa.ai/docs/integrations/exa-slack.md), 2026-12-19 확인
- 코드: 없음. Slack 에서 손으로 실행했고, 실행마다 비용은 무료 `GET /agent/runs/{id}` 로 읽었습니다.
- 결과 파일: [`integrations/results/09-exa-in-slack.json`](https://github.com/litkhai/notes-on-exa/blob/main/integrations/results/09-exa-in-slack.json)
</div>

### 무엇인가

대시보드 → Exa in Slack 에서 Slack OAuth 로 설치하는 Slack 앱으로, 키가 필요 없습니다. 채널에서 @Exa 를 멘션하거나 DM 을 보내면 스레드로 답합니다. **요청 하나가 팀에 청구되는 Exa Agent 실행 하나입니다.**

| 핵심 개념 | 확인한 것 |
|---|---|
| 설치 | 대시보드 → Exa in Slack → Install, 그다음 Slack OAuth 화면. 대시보드에 설치(워크스페이스, 날짜, 설치한 사람)가 나옵니다 |
| 권한 | 봇 토큰 권한 15개, 그중에 `channels:history`, `groups:history`, `users:read.email`. Exa 는 초대받은 채널과 자기 DM 만 받습니다 |
| 답하는 곳 | 질문 아래 스레드. *I'm researching this now.* 로 시작해 한 줄 답, 표, 인용 출처 |
| 실행에 보내지는 것 | 더 길게 다시 쓴 질의와, 형식·인용·답 언어를 정한 고정 시스템 프롬프트(채널 실행에서 2,234자) |
| 비용 | 대시보드 Agent 탭은 실행을 다시 쓴 질의, 시간과 함께 보여 주지만 비용은 없습니다. 팀 키로 `GET /agent/runs/{id}` 를 부르면 나오고, `GET /agent/runs` 목록에는 Slack 실행이 나오지 않았습니다 |

### 무엇을 돌렸나

| 언제 | 어디서 | 질문 | 실행 설정 | 비용 |
|---|---|---|---|---|
| 12-19 22:09 | DM, 손으로 보냄 | *What are the latest developments in AI search?* | `effort: "auto"`, `maxCostDollars: 5`. 검색 23회, 87초 | $0.291 |
| 12-19 22:14 | DM, Q1 | *What changed in the Exa API docs this month? Cite the pages.* | `effort: "auto"`, `maxCostDollars: 5`. 검색 10회, 58초 | $0.167 |
| 12-19 | DM, Q2: 멘션 없이 Q1 스레드에 단 답글 | *Which of those changes affect the /search endpoint?* | **새 실행 없음** | $0 |
| 12-19 22:19 | DM, Q3 | *Using Fiber.ai, list five public AI infrastructure companies and their headquarters.* | 다시 쓰지 않음. `effort: "low"`, 예산 없음, `dataSources: [{provider: "fiber"}]`. 37초 | $0.645(Fiber $0.62) |
| 12-20 16:54 | 채널, @Exa | *Which ClickHouse release added lightweight UPDATE statements, and when was it released? Cite the source.* | 다시 씀(126자). `effort: "low"`, 예산 없음. 검색 3회, 2.9초 | $0.025 |
| 12-20 16:56 | 채널: 멘션 없이 그 스레드에 단 답글 | *Does that release also cover lightweight DELETE, or did that come earlier?* | **새 실행**, 스레드 맥락을 넣어 다시 씀(279자). `effort: "low"`. 검색 3회, 3.4초 | $0.025 |
| 12-20 16:57 | 채널, @Exa | *List three open-source vector databases with their latest stable release and its date. Cite sources.* | 다시 씀(269자). `effort: "low"`. 검색 3회, 3.2초 | $0.025 |

실행 6번, $1.178. 채널은 작성자와 Exa 에이전트만 있는 비공개 테스트 채널이었습니다.

### 결과

- **DM 실행은 `effort: "auto"` 에 예산 $5, 하루 뒤 채널 실행은 `effort: "low"` 에 예산 없이** 각각 $0.025, 검색 3회였습니다. 채널 실행의 요청 키는 `query`, `systemPrompt`, `effort` 뿐이었습니다. 이 차이가 DM 과 채널의 차이인지 이틀 사이 앱이 바뀐 것인지는 시험하지 않았습니다.
- **멘션 없는 스레드 답글은 채널에서는 새 실행을 만들었고 DM 에서는 만들지 않았습니다.** DM 에서는 후속 질문에 답했고 잔액은 정확히 Q1 과 Q3 만큼 줄었습니다. 채널에서는 후속 질문이 Agent 탭에 따로 실행으로 나오고, 질의는 ClickHouse 25.7 을 넣어 다시 쓰였습니다.
- **Exa Connect 제공자를 지정하면 실행이 바뀝니다.** Q3 은 다시 쓰이지 않고 `dataSources: [{provider: "fiber"}]` 로 갔고, Fiber 호출 7회가 $0.645 중 $0.62 였습니다.
- 답은 형태만 봤습니다. 답에 나온 버전과 날짜는 출처와 대조하지 않았습니다.

### 화면

<figure class="shot"><img src="{{ '/assets/shots/dashboard-exa-in-slack.png' | relative_url }}" alt="대시보드 Exa in Slack: Install 버튼이 있는 Add Exa Agent to Slack 카드, 2026년 12월 19일 22:07 에 설치된 한 행이 있는 Installations 표, 그리고 Ask Exa anywhere, Exa Connect providers, Structured lists and tables 카드"><figcaption>설치 뒤의 대시보드 → Exa in Slack. 워크스페이스, 이름, 이메일, 잔액은 가렸습니다.</figcaption></figure>

<figure class="shot"><img src="{{ '/assets/shots/slack-about.webp' | relative_url }}" alt="Slack 의 Exa 앱 정보 탭: Exa 의 용도, @Exa 와 질의로 Exa Agent 실행, 멘션 @Exa, 카테고리 Productivity 와 Analytics"><figcaption>앱의 정보 탭.</figcaption></figure>

<figure class="shot"><img src="{{ '/assets/shots/slack-scopes.webp' | relative_url }}" alt="정보 탭의 보안 섹션: 앱에 봇 토큰 권한 15개, app_mentions:read, channels:join, chat:write, chat:write.customize, files:write, im:write, assistant:write, channels:history, channels:read, files:read, groups:history, groups:read, im:history, users:read, users:read.email"><figcaption>봇 토큰 권한 15개.</figcaption></figure>

<figure class="shot"><img src="{{ '/assets/shots/slack-dm-list.webp' | relative_url }}" alt="Exa 와의 DM: 질문 세 개와 각각의 답글 스레드, 두 번째 스레드에는 후속 질문을 포함해 답글 네 개"><figcaption>12-19 의 DM: 손으로 보낸 질문, Q1(스레드에 Q2), Q3. 이름과 아바타는 가렸습니다.</figcaption></figure>

<figure class="shot"><img src="{{ '/assets/shots/slack-dm-thread.png' | relative_url }}" alt="Exa 와의 Slack DM: 질문 두 개와 오른쪽의 Q1 스레드, 12월 변경 기록에 대한 Exa 의 한 줄 답과 문서 변경 표의 시작"><figcaption>DM Q1: 한 줄 답 뒤에 링크가 달린 표. 워크스페이스, 이름, 아바타는 가렸습니다.</figcaption></figure>

<figure class="shot"><img src="{{ '/assets/shots/slack-dm-fiber.png' | relative_url }}" alt="Exa 와의 Slack DM: Fiber.ai 를 지정한 Q3 과 오른쪽 스레드의 Companies and headquarters 표, Oracle 은 Austin, Texas, NVIDIA, Intel, AMD 는 Santa Clara, California"><figcaption>DM Q3: Fiber.ai 질문. $0.645 중 $0.62 가 Fiber 호출 7회였습니다.</figcaption></figure>

<figure class="shot"><img src="{{ '/assets/shots/slack-channel-q1.webp' | relative_url }}" alt="Exa 가 있는 비공개 채널: @Exa ClickHouse 질문과 스레드의 답, 릴리스 25.7, 2025-07-24 출시, 한 행짜리 표와 ClickHouse 출처"><figcaption>12-20 채널 Q1. 약 3초에 $0.025. 이름과 아바타는 가렸습니다.</figcaption></figure>

<figure class="shot"><img src="{{ '/assets/shots/slack-channel-followup.webp' | relative_url }}" alt="같은 스레드: 그 릴리스가 lightweight DELETE 도 다루는지 묻는 멘션 없는 후속 질문과, lightweight DELETE 는 22.8(2022-08-18)에 나왔다는 Exa 의 답과 릴리스 이력 표"><figcaption>멘션 없는 후속 질문. 채널에서는 새 실행이 됐습니다.</figcaption></figure>

<figure class="shot"><img src="{{ '/assets/shots/dashboard-agent-slack-followup.webp' | relative_url }}" alt="요청 기록 Agent 탭: ClickHouse 25.7 을 넣어 다시 쓴 질의와 출력이 있는 후속 실행의 상세, 목록에는 채널 실행 두 개가 이전 실행들 위에 있음"><figcaption>대시보드 Agent 탭의 후속 실행: 다시 쓴 질의와 출력은 있지만 비용은 없습니다.</figcaption></figure>

<figure class="shot"><img src="{{ '/assets/shots/slack-channel-q2.webp' | relative_url }}" alt="채널 Q2: 벡터 데이터베이스 질문과 스레드의 Qdrant, Milvus, Weaviate 버전과 출시일 표"><figcaption>채널 Q2: 목록 질문, 역시 $0.025.</figcaption></figure>

### 다루지 않은 것

`!ultra`(Agent Ultra)와 `!max`, 파일 첨부, 다른 사람이 있는 공개 채널.

[← 연동 실습 전체]({{ '/integrations/' | relative_url }})

</div>

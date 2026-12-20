---
layout: default
title: "03 Tracing with Langfuse"
permalink: /integrations/langfuse-tracing/
---

# 03 Tracing with Langfuse

<div class="lang" data-lang="en" markdown="1">

## English

<div class="warn" markdown="1">
**Status: Run 2026-12-15**

- Part of the [Integrations]({{ '/integrations/' | relative_url }}) track.
- Exa doc: [Search reference](https://exa.ai/docs/reference/search.md)
- Code: [`integrations/labs.py`](https://github.com/litkhai/notes-on-exa/blob/main/integrations/labs.py)
- Result file: [`integrations/results/03-langfuse-tracing.json`](https://github.com/litkhai/notes-on-exa/blob/main/integrations/results/03-langfuse-tracing.json)
</div>

### What was run

Search fees as generations, reconciled with `costDollars`

### Results

Run 2026-12-15 on the local Langfuse v4.56.0 stack from langfuse-hols (OSS, `events_only`), Python SDK 4.17.0. Five Exa searches, each traced as a `search` tool with a `search-fee` generation under it whose model `exa-search-auto` is priced at $0.007 per request. Read back through the public API: Langfuse priced the five fees at $0.035, the same as the $0.035 Exa returned in `costDollars`. A control `tool` observation sent with `cost_details {total: 0.123}` was stored with no cost. On this deployment `GET /api/public/observations` and `/traces` return 404 (*not available … in Langfuse v4 events_only mode*); `GET /api/public/v2/observations` works but returns cost only when asked for the field groups (`fields=core,basic,usage,model,metadata`)

### Screens

<figure class="shot"><img src="{{ '/assets/shots/detail-langfuse.png' | relative_url }}" alt="Tracing with Langfuse: terminal rendering of the result file"><figcaption>Drawn by <code>scripts/render-detail-shots.py</code> from <code>integrations/results/03-langfuse-tracing.json</code>; numbers unchanged.</figcaption></figure>

<figure class="shot"><img src="{{ '/assets/shots/langfuse-lab03-fee.png' | relative_url }}" alt="Local Langfuse trace for lab 03: under exa-lab03, a search tool with a search-fee generation priced $0.007 with model exa-search-auto and usage requests 1, and a tool-cost-control observation with no cost. The organization name is hidden"><figcaption>Lab 03 in the local Langfuse: the fee on the generation is priced, the cost sent on <code>tool-cost-control</code> is not. Organization name hidden.</figcaption></figure>

[← All integration labs]({{ '/integrations/' | relative_url }})

</div>

<div class="lang" data-lang="ko" markdown="1">

## 한국어

<div class="warn" markdown="1">
**상태: 실행 2026-12-14**

- [Integrations]({{ '/integrations/' | relative_url }}) 트랙의 한 실습입니다.
- Exa 문서: [Search reference](https://exa.ai/docs/reference/search.md)
- 코드: [`integrations/labs.py`](https://github.com/litkhai/notes-on-exa/blob/main/integrations/labs.py)
- 결과 파일: [`integrations/results/03-langfuse-tracing.json`](https://github.com/litkhai/notes-on-exa/blob/main/integrations/results/03-langfuse-tracing.json)
</div>

### 무엇을 돌렸나

generation 으로 실은 검색 요금, `costDollars` 와 대조

### 결과

2026-12-15, langfuse-hols 의 로컬 Langfuse v4.56.0 스택(OSS, `events_only`), Python SDK 4.17.0 에서 실행. Exa 검색 5회를 각각 `search` tool 로 기록하고, 그 아래에 요청당 $0.007 로 가격을 매긴 모델 `exa-search-auto` 의 `search-fee` generation 을 달았습니다. 공개 API 로 다시 읽으니 Langfuse 가 계산한 요금 5건은 $0.035 로, Exa 가 `costDollars` 로 돌려준 $0.035 와 같았습니다. 대조군으로 `cost_details {total: 0.123}` 을 실은 `tool` observation 은 비용 없이 저장됐습니다. 이 배포에서 `GET /api/public/observations` 와 `/traces` 는 404(*Langfuse v4 events_only 모드에서는 쓸 수 없음*)였고, `GET /api/public/v2/observations` 는 동작하지만 필드 묶음(`fields=core,basic,usage,model,metadata`)을 지정해야 비용이 나옵니다

### 화면

<figure class="shot"><img src="{{ '/assets/shots/detail-langfuse.png' | relative_url }}" alt="Langfuse 트레이싱: 결과 파일을 그린 터미널 화면"><figcaption><code>scripts/render-detail-shots.py</code> 가 <code>integrations/results/03-langfuse-tracing.json</code> 에서 그린 화면. 숫자는 그대로입니다.</figcaption></figure>

<figure class="shot"><img src="{{ '/assets/shots/langfuse-lab03-fee.png' | relative_url }}" alt="실습 03 의 로컬 Langfuse trace: exa-lab03 아래 search tool 과 그 아래 모델 exa-search-auto, usage requests 1, $0.007 로 계산된 search-fee generation, 비용이 없는 tool-cost-control observation. 조직 이름은 가렸다"><figcaption>로컬 Langfuse 의 실습 03: generation 에 실은 요금은 계산되고, <code>tool-cost-control</code> 에 보낸 비용은 계산되지 않습니다. 조직 이름은 가렸습니다.</figcaption></figure>

[← 연동 실습 전체]({{ '/integrations/' | relative_url }})

</div>

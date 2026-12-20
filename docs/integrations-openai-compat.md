---
layout: default
title: "05 OpenAI SDK compatibility"
permalink: /integrations/openai-compat/
---

# 05 OpenAI SDK compatibility

<div class="lang" data-lang="en" markdown="1">

## English

<div class="warn" markdown="1">
**Status: Run 2026-12-14**

- Part of the [Integrations]({{ '/integrations/' | relative_url }}) track.
- Exa doc: [OpenAI SDK compatibility](https://exa.ai/docs/integrations/openai-sdk.md)
- Code: [`integrations/labs.py`](https://github.com/litkhai/notes-on-exa/blob/main/integrations/labs.py)
- Result file: [`integrations/results/05-openai-compat.json`](https://github.com/litkhai/notes-on-exa/blob/main/integrations/results/05-openai-compat.json)
</div>

### What it is

| Way in | What it is | Key needed |
|---|---|---|
| OpenAI SDK compatibility | Exa endpoints as a drop-in for chat completions and responses | Yes |

### What was run

The OpenAI client pointed at Exa; what maps and what does not

### Results

`POST /chat/completions` with `model: exa`: 200 in 1.5 s, OpenAI-shaped (`choices`, `usage` with zero tokens), 8 citations, no `costDollars`. The dashboard counted it as one Answer ($0.005). `model: exa-research` returned `410 RESEARCH_RETIRED`

### Screens

<figure class="shot"><img src="{{ '/assets/shots/detail-openai.png' | relative_url }}" alt="OpenAI SDK compatibility: terminal rendering of the result file"><figcaption>Drawn by <code>scripts/render-detail-shots.py</code> from <code>integrations/results/05-openai-compat.json</code>; numbers unchanged.</figcaption></figure>

[← All integration labs]({{ '/integrations/' | relative_url }})

</div>

<div class="lang" data-lang="ko" markdown="1">

## 한국어

<div class="warn" markdown="1">
**상태: 실행 2026-12-14**

- [Integrations]({{ '/integrations/' | relative_url }}) 트랙의 한 실습입니다.
- Exa 문서: [OpenAI SDK compatibility](https://exa.ai/docs/integrations/openai-sdk.md)
- 코드: [`integrations/labs.py`](https://github.com/litkhai/notes-on-exa/blob/main/integrations/labs.py)
- 결과 파일: [`integrations/results/05-openai-compat.json`](https://github.com/litkhai/notes-on-exa/blob/main/integrations/results/05-openai-compat.json)
</div>

### 무엇인가

| 방식 | 무엇인가 | 키 |
|---|---|---|
| OpenAI SDK 호환 | chat completions·responses 를 대체하는 Exa 엔드포인트 | 예 |

### 무엇을 돌렸나

Exa 를 가리키는 OpenAI 클라이언트, 무엇이 맞고 무엇이 안 맞는지

### 결과

`model: exa` 로 `POST /chat/completions`: 1.5초에 200, OpenAI 모양(`choices`, 토큰이 0 인 `usage`), 인용 8개, `costDollars` 없음. 대시보드는 Answer 1회($0.005)로 집계했습니다. `model: exa-research` 는 `410 RESEARCH_RETIRED`

### 화면

<figure class="shot"><img src="{{ '/assets/shots/detail-openai.png' | relative_url }}" alt="OpenAI SDK 호환: 결과 파일을 그린 터미널 화면"><figcaption><code>scripts/render-detail-shots.py</code> 가 <code>integrations/results/05-openai-compat.json</code> 에서 그린 화면. 숫자는 그대로입니다.</figcaption></figure>

[← 연동 실습 전체]({{ '/integrations/' | relative_url }})

</div>

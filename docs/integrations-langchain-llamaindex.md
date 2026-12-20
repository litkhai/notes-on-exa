---
layout: default
title: "08 LangChain and LlamaIndex"
permalink: /integrations/langchain-llamaindex/
---

# 08 LangChain and LlamaIndex

<div class="lang" data-lang="en" markdown="1">

## English

<div class="warn" markdown="1">
**Status: Run 2026-12-15**

- Part of the [Integrations]({{ '/integrations/' | relative_url }}) track.
- Exa doc: [LangChain](https://exa.ai/docs/integrations/langchain.md), [LlamaIndex](https://exa.ai/docs/integrations/llamaindex.md)
- Code: [`integrations/frameworks/`](https://github.com/litkhai/notes-on-exa/tree/main/integrations/frameworks/)
- Result file: [`integrations/results/08-frameworks.json`](https://github.com/litkhai/notes-on-exa/blob/main/integrations/results/08-frameworks.json)
</div>

### What was run

Each framework's Exa retriever, called without an LLM: the request it sends and what comes back

### Results

Run 2026-12-15 ([`integrations/frameworks/`](https://github.com/litkhai/notes-on-exa/tree/main/integrations/frameworks)), one search each, three results, no LLM, each repeated with `urllib`. Both wrap exa-py and send one HTTP call. **LangChain** (`langchain-exa` 1.2.0, `langchain-core` 1.9.5, exa-py 2.30.0): `ExaSearchRetriever(k=3, highlights=True)`, the docs' example, also asked for full text with no cap (`contents: {text: true, highlights: true}`), so each document carried 6,633 to 29,568 characters; exa-py raised a `DeprecationWarning` for the `search_and_contents()` it uses. **LlamaIndex** (`llama-index-tools-exa` 0.7.0, `llama-index-core` 0.14.26): it pins `exa-py<2`, so pip installed exa-py 1.16.2, a major version behind lab 07; it sends User-Agent `llama-index`, asks for highlights only, and returns documents with the highlight text and no metadata, not even the URL. Both cost $0.007, the same as the plain repeat, which returned the same three URLs

### Screens

<figure class="shot"><img src="{{ '/assets/shots/detail-frameworks.png' | relative_url }}" alt="LangChain and LlamaIndex: terminal rendering of the result file"><figcaption>Drawn by <code>scripts/render-detail-shots.py</code> from <code>integrations/results/08-frameworks.json</code>; numbers unchanged.</figcaption></figure>

- **LlamaIndex has a tag, LangChain does not.** Lab 08's LlamaIndex call shows `LLAMAINDEX-INTEGRATION`; the LangChain call shows only `EXA-PY-SDK`, the same as a direct exa-py call, so request history cannot tell LangChain traffic apart.

<figure class="shot"><img src="{{ '/assets/shots/dashboard-requests-frameworks.png' | relative_url }}" alt="Request History, Search tab: four rows of the ClickHouse lightweight deletes query at $0.0070 with 3 results, sources API, API plus LLAMAINDEX-INTEGRATION, API, and API plus EXA-PY-SDK, below them lab 08's monitor run as a fast search"><figcaption>Lab 08: LlamaIndex has its own tag; LangChain shows up as exa-py.</figcaption></figure>

[← All integration labs]({{ '/integrations/' | relative_url }})

</div>

<div class="lang" data-lang="ko" markdown="1">

## 한국어

<div class="warn" markdown="1">
**상태: 실행 2026-12-15**

- [Integrations]({{ '/integrations/' | relative_url }}) 트랙의 한 실습입니다.
- Exa 문서: [LangChain](https://exa.ai/docs/integrations/langchain.md), [LlamaIndex](https://exa.ai/docs/integrations/llamaindex.md)
- 코드: [`integrations/frameworks/`](https://github.com/litkhai/notes-on-exa/tree/main/integrations/frameworks/)
- 결과 파일: [`integrations/results/08-frameworks.json`](https://github.com/litkhai/notes-on-exa/blob/main/integrations/results/08-frameworks.json)
</div>

### 무엇을 돌렸나

각 프레임워크의 Exa 검색기를 LLM 없이 호출: 보내는 요청과 돌아오는 것

### 결과

2026-12-15 실행([`integrations/frameworks/`](https://github.com/litkhai/notes-on-exa/tree/main/integrations/frameworks)). 각각 검색 1회, 결과 3개, LLM 없이, `urllib` 로 다시 보내 비교했습니다. 둘 다 exa-py 를 감싸고 HTTP 호출은 1회입니다. **LangChain**(`langchain-exa` 1.2.0, `langchain-core` 1.9.5, exa-py 2.30.0): 문서 예제 그대로인 `ExaSearchRetriever(k=3, highlights=True)` 가 상한 없는 전체 본문까지 요청해(`contents: {text: true, highlights: true}`) 문서마다 6,633 ~ 29,568자가 왔고, 내부에서 쓰는 `search_and_contents()` 에 exa-py 가 `DeprecationWarning` 을 냈습니다. **LlamaIndex**(`llama-index-tools-exa` 0.7.0, `llama-index-core` 0.14.26): `exa-py<2` 로 고정되어 있어 pip 가 exa-py 1.16.2 를 설치했습니다. 실습 07 보다 메이저 버전 하나 뒤입니다. User-Agent 는 `llama-index` 이고, 하이라이트만 요청하며, 하이라이트 본문만 있고 URL 조차 없는 메타데이터 없는 문서를 돌려줍니다. 둘 다 $0.007 로 일반 요청과 같았고, 일반 요청도 같은 URL 3개를 돌려줬습니다

### 화면

<figure class="shot"><img src="{{ '/assets/shots/detail-frameworks.png' | relative_url }}" alt="LangChain 과 LlamaIndex: 결과 파일을 그린 터미널 화면"><figcaption><code>scripts/render-detail-shots.py</code> 가 <code>integrations/results/08-frameworks.json</code> 에서 그린 화면. 숫자는 그대로입니다.</figcaption></figure>

- **LlamaIndex 는 태그가 있고 LangChain 은 없습니다.** 실습 08 의 LlamaIndex 호출에는 `LLAMAINDEX-INTEGRATION` 이 붙고, LangChain 호출에는 직접 exa-py 를 쓸 때와 같은 `EXA-PY-SDK` 만 붙습니다. 요청 기록으로는 LangChain 트래픽을 구분할 수 없습니다.

<figure class="shot"><img src="{{ '/assets/shots/dashboard-requests-frameworks.png' | relative_url }}" alt="요청 기록 Search 탭: ClickHouse lightweight deletes 질의 4행, 모두 $0.0070, 결과 3, 출처는 API, API·LLAMAINDEX-INTEGRATION, API, API·EXA-PY-SDK, 그 아래 fast 검색으로 기록된 실습 08 모니터 실행"><figcaption>실습 08: LlamaIndex 는 자기 태그가 있고, LangChain 은 exa-py 로 보입니다.</figcaption></figure>

[← 연동 실습 전체]({{ '/integrations/' | relative_url }})

</div>

---
layout: default
title: How Exa works
permalink: /how-exa-works/
---

# How Exa works

<div class="lang" data-lang="en" markdown="1">

## English

<div class="note" markdown="1">
**Status: read 2027-01-02**

- What Exa has published about its own index, retrieval, vector database and data pipeline, each with a link and the date of the post
- This is what Exa states. Nothing here was measured on this site except the one table that says so
- The posts run from 2023 to 2026, and Exa does not say which parts of the older ones still run as described
</div>

### The path of a search

| Stage | What Exa has published | Source |
|---|---|---|
| Crawl and index | Its own crawler and an independent index: over 2 trillion URLs tracked, 100 billion pages served | [Exa 3.0](https://exa.ai/blog/exa-3), 2026-10-19 |
| Structured data | Exa Library: over 13.9 billion entities, among them filings, company financials and economic time series | [Exa 3.1](https://exa.ai/blog/exa-3-1), 2026-12-10 |
| Embeddings | The first model was trained to read the text around a link and predict the link that follows. Later posts say only that specialised transformer models turn each document into one or more embeddings | [Post-ChatGPT search](https://exa.ai/blog/building-search-for-the-post-chatgpt-world), 2023-08-08; [Next-gen search](https://exa.ai/blog/how-to-build-nextgen-search), 2025-03-11 |
| Keyword search | A BM25 index sits beside the embeddings; its memory use was cut by more than 50% | [BM25](https://exa.ai/blog/bm25-optimization), 2025-05-05 |
| Orchestration | Each search runs as a graph of 20+ node types (classification, localisation, retrieval, ranking) whose independent steps run at the same time | [Canon](https://exa.ai/blog/composing-a-search-engine), 2026-04-17 |
| Highlights | A separate model on GPUs picks the excerpts | [Highlights server](https://exa.ai/blog/scaling-our-highlights-server), 2024-02-21 |

### The vector database

From [Building a web-scale vector database](https://exa.ai/blog/building-web-scale-vector-db), 2024-12-17. The goal: search billions of 4,096-number vectors in under 100 ms, with filters.

| Step | What it does | Gain Exa states |
|---|---|---|
| 1. Shorten | Keeps the first 256 of 4,096 dimensions. The model is trained so that a prefix is a usable embedding (Matryoshka) | 20 times less memory |
| 2. One bit per number | Each 16-bit number becomes +1 or −1 | 16 times less memory |
| 3. Uneven comparison | The query keeps full numbers; only documents are one-bit. Dot products come from a table of the 16 possible values for every 4 dimensions | a quarter of the computations |
| 4. CPU registers | The table sits in registers, not in RAM | not given |
| 5. Clusters | 100,000 groups of similar documents; only the nearest ones are searched | about 1,000 times the throughput |
| Last | Extra results are fetched and reranked with the uncompressed vectors, to recover what steps 1–5 lose | not given |

Filters (date, domain, category) use inverted indexes beside the clusters. Exa gives that, and easier sharding, as its reasons for not using a graph index such as HNSW.

One figure does not follow from the text: 4,096 to 256 is a factor of 16, not 20, and the post does not explain the difference.

### Keeping the index current

From [exa-d](https://exa.ai/blog/exa-d), 2026-01-13. Each page produces dozens of derived items: text, metadata, embeddings. `exa-d` declares them as columns that depend on each other and stores them in Lance on S3.

- One column can be rewritten for one group of rows without rewriting the rest, so a new model means filling one column.
- The work to do is the difference between the complete table and what is stored.
- It runs on Ray, with workers that keep the model loaded on the GPU.

### Exa's latency figures against ours

Exa 3.1 was announced on 2026-12-10 and [Search lab 02]({{ '/search/' | relative_url }}) ran between 2026-12-14 and 18, after it. Exa's post does not say where it measured, and ours is ten queries per type: a comparison, not a check.

| Type | Exa 3.1, p50 | Ours, `searchTime` p50 | Ours, at the client, p50 |
|---|---|---|---|
| `lite` | 134 ms | 145 ms | 450 ms |
| `auto` | 843 ms | 731 ms | 951 ms |

The server times are close to Exa's. A client here waited about 300 ms longer on `lite` and 220 ms on `auto`, so on `lite` most of the wait was outside the search.

### What these posts explain in the labs

These links are our reading, not Exa's statements.

- **Filters are exact.** `includeDomains` returned 10 of 10 results from the domain in [Search options]({{ '/options/search/' | relative_url }}). Filtering through an inverted index would do that.
- **Write the query as a description.** A model trained on the words around links suits a sentence that describes the page better than a list of keywords. Exa's own [migration guide](https://exa.ai/docs/search/migrate-to-exa.md) says to write one query that describes the pages you want.

### Not in these posts

- How a changed page is detected, and how long a new page takes to become searchable
- The embedding model's size and its current training method
- Which of the 2024 vector database figures still hold at 100 billion pages

</div>

<div class="lang" data-lang="ko" markdown="1">

## 한국어

<div class="note" markdown="1">
**상태: 2027-01-02 확인**

- Exa 가 자기 인덱스, 검색 방식, 벡터 데이터베이스, 데이터 파이프라인에 대해 공개한 내용. 항목마다 링크와 글 날짜가 있습니다
- Exa 가 밝힌 내용입니다. 따로 표시한 표 하나를 빼면 이 사이트에서 잰 것이 아닙니다
- 글은 2023년부터 2026년까지 걸쳐 있고, 오래된 글의 내용이 지금도 그대로인지는 Exa 가 밝히지 않았습니다
</div>

### 검색 한 번이 지나는 길

| 단계 | Exa 가 공개한 내용 | 출처 |
|---|---|---|
| 수집과 인덱스 | 자체 크롤러와 독립 인덱스. 추적하는 URL 2조 개 이상, 제공하는 페이지 1,000억 개 | [Exa 3.0](https://exa.ai/blog/exa-3), 2026-10-19 |
| 구조화된 데이터 | Exa Library: 139억 개가 넘는 개체. 공시, 기업 재무, 경제 시계열 등 | [Exa 3.1](https://exa.ai/blog/exa-3-1), 2026-12-10 |
| 임베딩 | 첫 모델은 링크 주변의 글을 읽고 뒤에 올 링크를 예측하도록 학습. 이후 글은 전용 트랜스포머 모델이 문서마다 임베딩을 하나 이상 만든다고만 설명 | [Post-ChatGPT search](https://exa.ai/blog/building-search-for-the-post-chatgpt-world), 2023-08-08; [Next-gen search](https://exa.ai/blog/how-to-build-nextgen-search), 2025-03-11 |
| 키워드 검색 | 임베딩과 함께 BM25 인덱스를 사용. 메모리를 50% 넘게 줄임 | [BM25](https://exa.ai/blog/bm25-optimization), 2025-05-05 |
| 실행 순서 관리 | 검색 하나가 20종이 넘는 노드의 그래프로 실행됨(분류, 현지화, 검색, 순위). 서로 기다릴 필요가 없는 단계는 동시에 실행 | [Canon](https://exa.ai/blog/composing-a-search-engine), 2026-04-17 |
| 하이라이트 | GPU 에서 도는 별도 모델이 발췌문을 고름 | [Highlights server](https://exa.ai/blog/scaling-our-highlights-server), 2024-02-21 |

### 벡터 데이터베이스

[Building a web-scale vector database](https://exa.ai/blog/building-web-scale-vector-db), 2024-12-17. 목표는 숫자 4,096개짜리 벡터 수십억 개를 필터까지 걸어 100 ms 안에 찾는 것입니다.

| 단계 | 하는 일 | Exa 가 밝힌 효과 |
|---|---|---|
| 1. 줄이기 | 4,096차원 중 앞의 256개만 사용. 앞부분만으로도 쓸 수 있게 학습한 모델(Matryoshka) | 메모리 20배 절감 |
| 2. 숫자당 1비트 | 16비트 숫자를 +1 또는 −1 로 바꿈 | 메모리 16배 절감 |
| 3. 비대칭 비교 | 질문은 원래 숫자를 유지하고 문서만 1비트. 내적은 4차원마다 가능한 16개 값을 미리 계산한 표에서 읽음 | 계산량이 4분의 1 |
| 4. CPU 레지스터 | 그 표를 RAM 이 아니라 레지스터에 둠 | 수치 없음 |
| 5. 묶음 | 비슷한 문서끼리 100,000개로 묶고 가까운 묶음만 검색 | 처리량 약 1,000배 |
| 마지막 | 결과를 넉넉히 가져와 압축하지 않은 벡터로 다시 순위를 매김. 1–5단계에서 잃은 정확도를 되찾기 위한 것 | 수치 없음 |

날짜, 도메인, 카테고리 필터는 묶음과 함께 역인덱스를 씁니다. Exa 는 이 점과 나누어 저장하기 쉽다는 점을 HNSW 같은 그래프 인덱스를 쓰지 않는 이유로 듭니다.

숫자 하나는 본문과 맞지 않습니다. 4,096에서 256은 20배가 아니라 16배이고, 글에는 차이에 대한 설명이 없습니다.

### 인덱스를 최신으로 유지하기

[exa-d](https://exa.ai/blog/exa-d), 2026-01-13. 페이지 하나에서 텍스트, 메타데이터, 임베딩 등 수십 가지 결과물이 나옵니다. `exa-d` 는 이것을 서로 의존하는 열로 선언하고 S3 의 Lance 에 저장합니다.

- 행 묶음 하나에서 열 하나만 다시 쓸 수 있습니다. 모델이 바뀌면 열 하나를 채우면 됩니다.
- 할 일은 완성된 표와 지금 저장된 것의 차이로 정합니다.
- Ray 에서 돌고, 작업자는 모델을 GPU 에 올려 둔 채로 일합니다.

### Exa 의 지연 시간과 우리 실측

Exa 3.1 발표는 2026-12-10, [Search 실습 02]({{ '/search/' | relative_url }})는 2026-12-14 에서 18 사이로 발표 뒤입니다. Exa 의 글에는 어디서 쟀는지가 없고, 우리 것은 타입마다 질문 10개입니다. 검증이 아니라 비교로 보세요.

| 타입 | Exa 3.1, p50 | 우리 `searchTime` p50 | 우리 클라이언트 p50 |
|---|---|---|---|
| `lite` | 134 ms | 145 ms | 450 ms |
| `auto` | 843 ms | 731 ms | 951 ms |

서버 시간은 Exa 의 수치와 비슷합니다. 여기 클라이언트는 `lite` 에서 약 300 ms, `auto` 에서 약 220 ms 를 더 기다렸습니다. `lite` 는 기다린 시간의 대부분이 검색 밖에 있었습니다.

### 실습 결과와 이어지는 부분

아래 연결은 Exa 의 설명이 아니라 우리의 해석입니다.

- **필터는 정확합니다.** [Search options]({{ '/options/search/' | relative_url }})에서 `includeDomains` 는 결과 10개 모두 그 도메인이었습니다. 역인덱스로 거르면 이렇게 됩니다.
- **질문은 설명하듯 쓰세요.** 링크 주변의 글로 학습한 모델에는 키워드 나열보다 원하는 페이지를 설명하는 문장이 맞습니다. Exa 의 [이전 가이드](https://exa.ai/docs/search/migrate-to-exa.md)도 원하는 페이지를 설명하는 질문 하나를 쓰라고 합니다.

### 이 글들에 없는 것

- 바뀐 페이지를 어떻게 알아내는지, 새 페이지가 검색되기까지 얼마나 걸리는지
- 임베딩 모델의 크기와 지금의 학습 방법
- 2024년 벡터 데이터베이스 수치 중 1,000억 페이지에서도 그대로인 것이 무엇인지

</div>

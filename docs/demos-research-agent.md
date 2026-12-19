---
layout: default
title: Research agent demo
permalink: /demos/research-agent/
---

# Research agent demo

<div class="lang" data-lang="en" markdown="1">

## English

<div class="warn" markdown="1">
**Status: run 2026-12-19**

- One task, built two ways: Exa Agent (A) and a Claude loop over Exa Search and Contents (B)
- A: 4 runs, $0.149 of Exa. B: 3 runs, $0.080 of Exa and $0.954 of Claude tokens. Citation check: $0.028 of Exa
- Caps approved on [#43](https://github.com/litkhai/notes-on-exa/issues/43): Exa $0.60, Claude $1.00. Spent $0.257 and $0.954
- Code: [`demos/research-agent/brief.py`](https://github.com/litkhai/notes-on-exa/blob/main/demos/research-agent/brief.py)
</div>

### Scenario

A platform team is choosing an LLM inference engine and wants a short technical due-diligence brief on **vLLM, SGLang and llama.cpp**. The brief has nine fields per engine:

- latest stable release and its date, with the URL of the page that shows them
- license, with the URL of the page that shows it
- maintainer
- supported hardware
- one notable change from the last six months

The answer goes stale within weeks, so it has to come from the web on the day. The two URL fields mean every key claim can be checked.

### Two ways to build it

| | A: Exa Agent | B: your own loop |
|---|---|---|
| Who runs the loop | Exa: one `POST /agent/runs` with the task, an `outputSchema` and a fixed `effort`, then poll | You: `claude-opus-5-5` (effort `medium`) decides which tools to call; your code runs them |
| Tools | Exa's own search, reading and verification | Two tools you define: `exa_search` (`/search` with highlights) and `exa_contents` (`/contents`, 4,000 characters a page) |
| Output | `output.structured`, validated against the schema, plus `grounding` | Final JSON reply, constrained by `output_config.format` with the same schema |
| Bill | Exa only | Exa for the tool calls, Anthropic for the tokens |

B also uses `strict: true` on both tools and the server-side refusal fallback (`fallbacks: "default"`). Each run stops at 12 model turns or at either cap.

### Results

Every run filled all 27 fields (9 fields × 3 engines).

| Run | Wall time | Exa | Claude | Total | Work done |
|---|---|---|---|---|---|
| A `minimal` (×2) | 9 s | $0.012 | — | **$0.012** | 3 grounding items |
| A `low` | 13 s | $0.025 | — | $0.025 | 24 grounding items |
| A `medium` | 51 s | $0.100 | — | $0.100 | 24 grounding items |
| B, search and contents (×2) | 23–28 s | $0.012 | $0.236–$0.305 | $0.248–$0.317 | 4–5 turns, 0 searches, 12 pages read |
| B, search only | 36 s | $0.056 | $0.413 | $0.469 | 4 turns, 8 searches |

Claude cost is priced from each response's `usage` at $4 per million input and $20 per million output tokens. Input tokens: 46,851–87,762 a run. Most of it is the tool results resent on every turn; none of it was cached.

**What the runs agreed on.** All seven briefs gave:

- vLLM v0.35.0 (2026-12-08), Apache 2.0
- llama.cpp v1.2.0 (2026-12-16), MIT
- SGLang Apache 2.0

Six of seven gave SGLang v1.0.0 (2026-12-04). A `low` alone gave SGLang 1.0.1 dated 2026-12-19, citing PyPI. The check below found 1.0.1 on that page, so "latest" depended on which page a run read: the PyPI listing or GitHub releases.

**What differed.** The engine-level facts were the same across runs. The fields that needed reading differed most:

- *Hardware:* 5–10 entries per engine in every run; B's entries were longer and named chip models.
- *Maintainer:* from one line to a sentence quoting the README.

B with both tools never searched. It fetched GitHub releases and license URLs it already knew, so Exa cost it $0.012 a run. Without `/contents`, B searched 8 times and cited the same pages.

### Citation check

`brief.py check` fetched each cited URL once with `/contents` (14 URLs, all read). It then tested whether the cited version string and license family appear on the cited page. **21 of 21 release values and 21 of 21 license values were on their pages.** The first pass missed two: the briefs cited `…/llama.cpp/` and Exa returned `…/llama.cpp`, so the check now compares URLs without the trailing slash. This checks two fields, not all nine: hardware, maintainer and the notable change were not verified.

### Which to use

- **A at `minimal`** gave the same core facts as every other run, for $0.012 and 9 s. For a fixed-schema brief on well-known projects, it is the cheapest correct option measured here.
- **A at `low`** read more pages (24 grounding items) and was the only run to find the PyPI release from the same day. Freshness came from reading more.
- **B** costs 20–40× as much as A `minimal`. Almost all of that is Claude tokens. In return you choose the model, the prompt, the tools and when to stop. B is worth it when the loop must do something Exa Agent does not: call your own APIs, check against internal data, or ask a person first.

### At 100 briefs a day

Projected from the runs above. These are not measured at volume.

| Run | Per brief | 100 a day | 30 days |
|---|---|---|---|
| A `minimal` | $0.012 | $1.20 | $36 |
| A `low` | $0.025 | $2.50 | $75 |
| A `medium` | $0.100 | $10.00 | $300 |
| B, search and contents (mean of 2) | $0.282 | $28.20 | $846 |
| B, search only | $0.469 | $46.90 | $1,407 |

For B, prompt caching would bring the input cost down, because every turn resends the same tools and earlier tool results. This was not measured here (hypothesis).

### Run it

```bash
python3 demos/research-agent/brief.py agent minimal
```

```bash
demos/research-agent/.venv/bin/python demos/research-agent/brief.py loop full
```

```bash
python3 demos/research-agent/brief.py check
```

B needs `ANTHROPIC_API_KEY` in `.env` and the `anthropic` package (2.23.0 here, in a venv in `demos/research-agent/.venv`). Results go to `demos/research-agent/results/`. Exa calls also go to the ledger, track `demos`. Briefs and URLs are stored; page text is not. Two maintainer fields that named a person were edited out after the run.

</div>

<div class="lang" data-lang="ko" markdown="1">

## 한국어

<div class="warn" markdown="1">
**상태: 2026-12-19 실행**

- 같은 과제를 두 방식으로: Exa Agent(A), Exa Search·Contents 를 도구로 쓰는 Claude 루프(B)
- A: 4회, Exa $0.149. B: 3회, Exa $0.080 와 Claude 토큰 $0.954. 인용 확인: Exa $0.028
- [#43](https://github.com/litkhai/notes-on-exa/issues/43) 에서 승인한 상한: Exa $0.60, Claude $1.00. 쓴 금액 $0.257, $0.954
- 코드: [`demos/research-agent/brief.py`](https://github.com/litkhai/notes-on-exa/blob/main/demos/research-agent/brief.py)
</div>

### 시나리오

LLM 추론 엔진을 고르는 플랫폼 팀이 **vLLM, SGLang, llama.cpp** 에 대한 짧은 기술 실사 브리프를 원합니다. 엔진마다 아홉 항목입니다.

- 최신 안정 릴리스와 날짜, 그리고 그것을 보여 주는 페이지 URL
- 라이선스와 그것을 보여 주는 페이지 URL
- 관리 주체
- 지원 하드웨어
- 최근 6개월 안의 눈에 띄는 변경 하나

답이 몇 주 만에 낡으므로 당일 웹에서 가져와야 합니다. URL 항목 둘 덕분에 핵심 주장을 모두 확인할 수 있습니다.

### 두 가지 구현

| | A: Exa Agent | B: 직접 만든 루프 |
|---|---|---|
| 루프를 돌리는 쪽 | Exa: 과제, `outputSchema`, 고정 `effort` 로 `POST /agent/runs` 한 번, 그다음 폴링 | 직접: `claude-opus-5-5`(effort `medium`)가 부를 도구를 고르고 코드가 실행 |
| 도구 | Exa 자체의 검색, 읽기, 검증 | 직접 정의한 도구 둘: `exa_search`(하이라이트 포함 `/search`), `exa_contents`(`/contents`, 페이지당 4,000자) |
| 출력 | 스키마로 검증된 `output.structured` 와 `grounding` | 같은 스키마의 `output_config.format` 으로 제한한 마지막 JSON 응답 |
| 청구 | Exa 만 | 도구 호출은 Exa, 토큰은 Anthropic |

B 는 두 도구에 `strict: true`, 서버 쪽 거절 대체(`fallbacks: "default"`)도 씁니다. 실행마다 모델 턴 12회 또는 두 상한 중 하나에서 멈춥니다.

### 결과

모든 실행이 27개 항목(9개 × 엔진 3개)을 모두 채웠습니다.

| 실행 | 소요 시간 | Exa | Claude | 합계 | 한 일 |
|---|---|---|---|---|---|
| A `minimal`(×2) | 9초 | $0.012 | — | **$0.012** | grounding 3개 |
| A `low` | 13초 | $0.025 | — | $0.025 | grounding 24개 |
| A `medium` | 51초 | $0.100 | — | $0.100 | grounding 24개 |
| B, 검색과 본문(×2) | 23~28초 | $0.012 | $0.236~$0.305 | $0.248~$0.317 | 4~5턴, 검색 0회, 페이지 12개 읽음 |
| B, 검색만 | 36초 | $0.056 | $0.413 | $0.469 | 4턴, 검색 8회 |

Claude 비용은 응답마다의 `usage` 에 입력 100만 토큰당 $4, 출력 $20 을 곱해 계산했습니다. 입력 토큰은 실행당 46,851~87,762 이고, 대부분은 매 턴 다시 보내는 도구 결과입니다. 캐시된 것은 없습니다.

**실행끼리 일치한 것.** 브리프 일곱 개 모두:

- vLLM v0.35.0(2026-12-08), Apache 2.0
- llama.cpp v1.2.0(2026-12-16), MIT
- SGLang 은 Apache 2.0

일곱 중 여섯은 SGLang v1.0.0(2026-12-04)을 냈습니다. A `low` 만 SGLang 1.0.1, 날짜 2026-12-19 를 PyPI 를 인용해 냈습니다. 아래 확인에서 그 페이지에 1.0.1 이 있었으니, "최신"은 실행이 어느 페이지를 읽었느냐에 달려 있었습니다. PyPI 목록이냐 GitHub 릴리스냐입니다.

**달랐던 것.** 엔진 단위의 사실은 같았고, 읽어야 하는 항목에서 가장 많이 달랐습니다.

- *하드웨어:* 모든 실행에서 엔진당 5~10개. B 는 항목이 더 길었고 칩 모델명까지 적었습니다.
- *관리 주체:* 한 줄부터 README 를 인용한 문장까지.

도구 둘을 다 가진 B 는 검색을 한 번도 하지 않았습니다. 이미 아는 GitHub 릴리스와 라이선스 URL 을 바로 가져왔고, 그래서 Exa 비용이 실행당 $0.012 였습니다. `/contents` 가 없으면 B 는 8번 검색했고 같은 페이지를 인용했습니다.

### 인용 확인

`brief.py check` 는 인용된 URL 을 `/contents` 로 한 번씩 가져왔습니다(URL 14개, 모두 읽음). 그다음 인용한 버전 문자열과 라이선스 계열이 그 페이지에 있는지 확인했습니다. **릴리스 값 21개 중 21개, 라이선스 값 21개 중 21개가 페이지에 있었습니다.** 첫 확인은 둘을 놓쳤습니다. 브리프는 `…/llama.cpp/` 를 인용했는데 Exa 는 `…/llama.cpp` 로 돌려줬기 때문입니다. 이제 끝의 `/` 를 떼고 비교합니다. 아홉 항목 중 두 항목만 확인한 것이며, 하드웨어, 관리 주체, 눈에 띄는 변경은 확인하지 않았습니다.

### 무엇을 쓸까

- **A `minimal`** 은 다른 모든 실행과 같은 핵심 사실을 $0.012, 9초에 냈습니다. 잘 알려진 프로젝트에 대한 고정 스키마 브리프라면 여기서 잰 것 중 가장 싼 정답입니다.
- **A `low`** 는 더 많이 읽었고(grounding 24개), 같은 날 PyPI 릴리스를 찾은 유일한 실행이었습니다. 신선도는 더 많이 읽는 데서 나왔습니다.
- **B** 는 A `minimal` 의 20~40배이고, 거의 전부가 Claude 토큰입니다. 대신 모델, 프롬프트, 도구, 멈출 시점을 직접 고릅니다. 루프가 Exa Agent 가 하지 않는 일을 해야 할 때 가치가 있습니다. 자체 API 호출, 내부 데이터와 대조, 사람에게 먼저 묻기 같은 일입니다.

### 하루 100건이면

위 실행에서 추정한 값이며, 실제 물량으로 잰 것이 아닙니다.

| 실행 | 건당 | 하루 100건 | 30일 |
|---|---|---|---|
| A `minimal` | $0.012 | $1.20 | $36 |
| A `low` | $0.025 | $2.50 | $75 |
| A `medium` | $0.100 | $10.00 | $300 |
| B, 검색과 본문(2회 평균) | $0.282 | $28.20 | $846 |
| B, 검색만 | $0.469 | $46.90 | $1,407 |

B 는 매 턴 같은 도구와 앞선 도구 결과를 다시 보내므로 프롬프트 캐싱으로 입력 비용이 줄 것입니다. 여기서는 재지 않았습니다(가설).

### 실행

```bash
python3 demos/research-agent/brief.py agent minimal
```

```bash
demos/research-agent/.venv/bin/python demos/research-agent/brief.py loop full
```

```bash
python3 demos/research-agent/brief.py check
```

B 는 `.env` 의 `ANTHROPIC_API_KEY` 와 `anthropic` 패키지(여기서는 2.23.0, `demos/research-agent/.venv` 의 venv)가 필요합니다. 결과는 `demos/research-agent/results/` 에, Exa 호출은 장부의 `demos` 트랙에도 남습니다. 브리프와 URL 은 저장하지만 페이지 본문은 저장하지 않습니다. 사람 이름이 들어간 관리 주체 항목 둘은 실행 뒤에 지웠습니다.

</div>

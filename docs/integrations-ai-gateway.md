---
layout: default
title: "21 Vercel AI Gateway"
permalink: /integrations/ai-gateway/
---

# 21 Vercel AI Gateway

<div class="lang" data-lang="en" markdown="1">

## English

<div class="warn" markdown="1">
**Status: Run 2026-12-20**

- Part of the [Integrations]({{ '/integrations/' | relative_url }}) track.
- Exa doc: [Vercel AI Gateway](https://exa.ai/docs/integrations/vercel/ai-gateway.md)
- Code: [`integrations/ai-gateway/`](https://github.com/litkhai/notes-on-exa/tree/main/integrations/ai-gateway/)
- Result file: [`integrations/results/21-ai-gateway.json`](https://github.com/litkhai/notes-on-exa/blob/main/integrations/results/21-ai-gateway.json)
</div>

### What was run

`gateway.tools.exaSearch()` from the AI SDK, the page's example, given to a model through Vercel AI Gateway on this site's Vercel team: once with no options and once with `type: auto`, `numResults: 3` and highlights, the same question as labs 11–15. [`lab.mjs`](https://github.com/litkhai/notes-on-exa/blob/main/integrations/ai-gateway/lab.mjs) wraps `fetch` to record every call to the gateway, reads the team's gateway credits before and after, and reads each generation's cost back with `gateway.getGenerationInfo`. No Exa key is involved: the gateway calls Exa and bills the team. No AI Gateway API key was created either; the run used the short-lived `VERCEL_OIDC_TOKEN` that `vercel env pull` gives for this site's project.

### Results

Run 2026-12-20, `ai` 7.1.15, `@ai-sdk/gateway` 4.0.176, Node v26.

- **The free tier has no Claude.** The team had $5.00 of gateway credit, unused. Claude Opus 5.5 and Claude Haiku 5.5 both returned 403 *Free tier users do not have access to this model* (nothing charged). Vercel's free-tier list holds a few small models, so the lab used `mistral/mistral-5-nano` ($0.105 / $0.30 per million tokens).
- **The gateway runs the tool loop.** Each `generateText` call came back as one step with the search already done: two provider attempts (tool-loop legs 0 and 1) inside one generation, and the tool marked `providerExecuted`.
- **Your options override the model's.** With no options, the model asked for 8 results with 4,000 characters of text each, and got them (28,616 characters). With `numResults: 3` and highlights set in code, the model still asked for 10 results and 6,000 characters of text; 3 results came back with highlights only (4,287 characters).
- **Exa's own fields come through.** Each tool result carries Exa's `requestId` and `costDollars` ($0.007, `search.neural`); `resolvedSearchType` came back empty.
- **Billed at Exa's price.** Each generation cost Mistral's tokens plus exactly $0.007: $0.008215 and $0.007477. The team's `totalUsed` rose by their sum, $0.015692. Its `balance` fell by only $0.007477. `getGenerationInfo` failed right after the run and worked a minute later; its `billableWebSearchCalls` is 0 for these searches.
- **Not on the Exa account.** Neither request ID appears in our Exa request history, which lists lab 15's searches from earlier the same day, and the Exa balance did not move. Exa spend on our ledger: $0.
- **Answer**: 25.7, July 24, 2025 in both runs, citing the GitHub changelog in one and ClickHouse's 2025 changelog page in the other.

Re-run 2027-01-02 on `ai` 7.1.23 and `@ai-sdk/gateway` 4.0.183, same model and question ([result](https://github.com/litkhai/notes-on-exa/blob/main/integrations/results/21-ai-gateway-recheck.json)). It still works and gives the same answer, but it cost more:

| | 2026-12-20 | 2027-01-02 |
|---|---|---|
| Searches, no options | 1 | 2 |
| Searches, options set | 1 | 3 |
| Gateway credit used | $0.016 | $0.038 |

- **The model decides how many searches you pay for.** Each call again came back as one step, so the lab's `stopWhen: stepCountIs(3)` did not see the searches inside it. With one run per version, we can't say whether the new version or chance caused the extra searches.
- **`numResults: 3` held for every search.** It limits the results of each search, not the number of searches.
- **`getGenerationInfo` returned 404 right after the run,** as in December. We did not try again later; the costs above come from the response and match the change in `totalUsed`.

### Screens

<figure class="shot"><img src="{{ '/assets/shots/detail-ai-gateway.png' | relative_url }}" alt="Vercel AI Gateway: terminal rendering of the result file, the 403s for Claude on the free tier, then both runs with what the model asked, what Exa ran, and each generation's cost"><figcaption>Drawn by <code>scripts/render-detail-shots.py</code> from <code>integrations/results/21-ai-gateway.json</code>; numbers unchanged.</figcaption></figure>

- **The dashboard counts the search but does not price it apart.** The log entry shows *Gateway tool calls 1* and a single *Inference* cost of $0.0082, the $0.007 search included. The four 403s are logged at $0, routed to Google Vertex AI for the Claude models.

<figure class="shot"><img src="{{ '/assets/shots/ai-gateway-logs.webp' | relative_url }}" alt="AI Gateway Logs: two mistral/mistral-5-nano requests with status 200 at 0.0075 and 0.0082 dollars, four anthropic claude-haiku and claude-opus requests with status 403 routed to Google Vertex AI at 0 dollars, and the detail panel of the 10.3K-input request showing 10,315 input, 324 reasoning and 116 output tokens, Gateway tool calls 1, and Inference 0.0082 dollars"><figcaption>AI Gateway Logs, lab 21: one Exa search counted as a gateway tool call, its price inside <em>Inference</em>.</figcaption></figure>

<figure class="shot"><img src="{{ '/assets/shots/ai-gateway-overview.webp' | relative_url }}" alt="AI Gateway Usage overview for the last 12 hours: 4.99 dollars of free AI credit left, spend by model 0.02 dollars, 6 requests by model and 15K tokens"><figcaption>AI Gateway overview after lab 21: $4.99 of the free credit left, six requests (two billed).</figcaption></figure>

[← All integration labs]({{ '/integrations/' | relative_url }})

</div>

<div class="lang" data-lang="ko" markdown="1">

## 한국어

<div class="warn" markdown="1">
**상태: 실행 2026-12-20**

- [Integrations]({{ '/integrations/' | relative_url }}) 트랙의 한 실습입니다.
- Exa 문서: [Vercel AI Gateway](https://exa.ai/docs/integrations/vercel/ai-gateway.md)
- 코드: [`integrations/ai-gateway/`](https://github.com/litkhai/notes-on-exa/tree/main/integrations/ai-gateway/)
- 결과 파일: [`integrations/results/21-ai-gateway.json`](https://github.com/litkhai/notes-on-exa/blob/main/integrations/results/21-ai-gateway.json)
</div>

### 무엇을 돌렸나

페이지 예제 그대로 AI SDK 의 `gateway.tools.exaSearch()` 를 이 사이트의 Vercel 팀에서 Vercel AI Gateway 를 거쳐 모델에 줬습니다. 옵션 없이 한 번, `type: auto`, `numResults: 3`, 하이라이트로 한 번, 질문은 실습 11–15 와 같습니다. [`lab.mjs`](https://github.com/litkhai/notes-on-exa/blob/main/integrations/ai-gateway/lab.mjs) 가 `fetch` 를 감싸 게이트웨이로 간 모든 호출을 기록하고, 실행 전후 팀의 게이트웨이 크레딧을 읽고, `gateway.getGenerationInfo` 로 생성마다 비용을 다시 읽습니다. Exa 키는 쓰지 않습니다. 게이트웨이가 Exa 를 부르고 팀에 청구합니다. AI Gateway API 키도 만들지 않았습니다. 이 사이트 프로젝트에서 `vercel env pull` 로 받은 단기 `VERCEL_OIDC_TOKEN` 으로 돌렸습니다.

### 결과

2026-12-20 실행, `ai` 7.1.15, `@ai-sdk/gateway` 4.0.176, Node v26.

- **무료 등급에는 Claude 가 없습니다.** 팀에는 쓰지 않은 게이트웨이 크레딧 $5.00 이 있었습니다. Claude Opus 5.5 와 Claude Haiku 5.5 는 둘 다 403 *Free tier users do not have access to this model* 을 돌려줬습니다(청구 없음). Vercel 의 무료 등급 목록은 작은 모델 몇 개뿐이라 `mistral/mistral-5-nano`(백만 토큰당 $0.105 / $0.30)를 썼습니다.
- **도구 루프는 게이트웨이가 돌립니다.** `generateText` 호출마다 검색이 이미 끝난 단계 하나로 돌아왔습니다. 생성 하나 안에 제공자 시도 두 번(도구 루프 단계 0, 1)이 있고, 도구는 `providerExecuted` 로 표시됩니다.
- **코드의 옵션이 모델의 요청을 이깁니다.** 옵션 없이는 모델이 결과 8개, 각 본문 4,000자를 요청했고 그대로 받았습니다(28,616자). 코드에서 `numResults: 3` 과 하이라이트를 정하자 모델은 여전히 결과 10개, 본문 6,000자를 요청했지만, 결과 3개와 하이라이트만(4,287자) 돌아왔습니다.
- **Exa 의 필드가 그대로 옵니다.** 도구 결과마다 Exa 의 `requestId` 와 `costDollars`($0.007, `search.neural`)가 있고, `resolvedSearchType` 은 비어 있었습니다.
- **Exa 가격 그대로 청구.** 생성마다 Mistral 토큰 비용에 정확히 $0.007 이 더해졌습니다: $0.008215, $0.007477. 팀의 `totalUsed` 는 그 합 $0.015692 만큼 올랐고, `balance` 는 $0.007477 만 줄었습니다. `getGenerationInfo` 는 실행 직후에는 실패하고 1분 뒤에는 됐으며, 이 검색들에 대한 `billableWebSearchCalls` 는 0 입니다.
- **Exa 계정에는 없습니다.** 두 요청 ID 모두 우리 Exa 요청 기록에 없습니다. 같은 날 앞서 돌린 실습 15 의 검색은 보이고, Exa 잔액도 그대로였습니다. 우리 장부의 Exa 비용: $0.
- **답**: 두 실행 모두 25.7, 2025-07-24. 하나는 GitHub 변경 기록, 하나는 ClickHouse 의 2025 변경 기록 페이지를 인용했습니다.

2027-01-02 에 `ai` 7.1.23, `@ai-sdk/gateway` 4.0.183 에서 같은 모델과 질문으로 다시 돌렸습니다([결과](https://github.com/litkhai/notes-on-exa/blob/main/integrations/results/21-ai-gateway-recheck.json)). 그대로 동작했고 답도 같았지만 비용은 더 들었습니다.

| | 2026-12-20 | 2027-01-02 |
|---|---|---|
| 검색 수, 옵션 없음 | 1 | 2 |
| 검색 수, 옵션 지정 | 1 | 3 |
| 쓴 게이트웨이 크레딧 | $0.016 | $0.038 |

- **검색을 몇 번 할지는 모델이 정하고, 그만큼 비용이 듭니다.** 이번에도 호출마다 한 단계로 돌아와서, 실습의 `stopWhen: stepCountIs(3)` 은 그 안의 검색을 세지 못했습니다. 버전마다 한 번씩만 돌렸으므로, 검색이 늘어난 것이 새 버전 때문인지 우연인지는 알 수 없습니다.
- **`numResults: 3` 은 모든 검색에 적용됐습니다.** 검색마다 결과 수를 제한할 뿐, 검색 횟수를 제한하지는 않습니다.
- **`getGenerationInfo` 는 실행 직후 404 였습니다.** 12월에도 실행 직후에는 실패했습니다. 이번에는 나중에 다시 시도하지 않았습니다. 위 비용은 응답에서 읽은 값이고 `totalUsed` 의 변화와 맞습니다.

### 화면

<figure class="shot"><img src="{{ '/assets/shots/detail-ai-gateway.png' | relative_url }}" alt="Vercel AI Gateway: 결과 파일을 그린 터미널 화면. 무료 등급의 Claude 403, 이어서 두 실행의 모델 요청, Exa 실행, 생성별 비용"><figcaption><code>scripts/render-detail-shots.py</code> 가 <code>integrations/results/21-ai-gateway.json</code> 에서 그린 화면. 숫자는 그대로입니다.</figcaption></figure>

- **대시보드는 검색을 세지만 따로 가격을 매기지는 않습니다.** 로그 항목에는 *Gateway tool calls 1* 과 $0.007 검색이 포함된 *Inference* 비용 $0.0082 하나만 나옵니다. 403 네 건은 $0 으로 기록되고, Claude 모델은 Google Vertex AI 로 라우팅됐습니다.

<figure class="shot"><img src="{{ '/assets/shots/ai-gateway-logs.webp' | relative_url }}" alt="AI Gateway Logs: 상태 200 인 mistral/mistral-5-nano 요청 2건($0.0075, $0.0082), Google Vertex AI 로 라우팅된 anthropic claude-haiku, claude-opus 403 요청 4건($0), 그리고 입력 10.3K 요청의 상세 패널: 입력 10,315, 추론 324, 출력 116 토큰, Gateway tool calls 1, Inference $0.0082"><figcaption>실습 21 의 AI Gateway Logs: Exa 검색 1회가 게이트웨이 도구 호출로 세어지고, 가격은 <em>Inference</em> 안에 들어갑니다.</figcaption></figure>

<figure class="shot"><img src="{{ '/assets/shots/ai-gateway-overview.webp' | relative_url }}" alt="AI Gateway 최근 12시간 사용량 개요: 무료 AI 크레딧 $4.99 남음, 모델별 지출 $0.02, 모델별 요청 6건, 토큰 15K"><figcaption>실습 21 뒤 AI Gateway 개요: 무료 크레딧 $4.99 남음, 요청 6건(청구 2건).</figcaption></figure>

[← 연동 실습 전체]({{ '/integrations/' | relative_url }})

</div>

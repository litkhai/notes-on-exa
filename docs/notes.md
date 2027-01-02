---
layout: default
title: Usage notes
permalink: /notes/
---

# Usage notes

<div class="lang" data-lang="en" markdown="1">

## English

<div class="note" markdown="1">
**Status: started 2026-12-19, updated with every run**

- What it was like to use Exa by hand, not only what it returned
- Each entry is dated and links to the page with the measurements
- [Findings]({{ '/findings/' | relative_url }}) lists where Exa differed from its docs; this page is the working side: what slowed us down, what helped, and the habits that came out of it
</div>

### What helped

- **`costDollars` on every response.** Every call's price is in the response, broken down by search and by content type. The ledger is built from it, and it is how every pricing claim on this site was checked. Two kinds of call return none: monitor runs and `/chat/completions`. For those, the price comes from the dashboard's request history.
- **The OpenAPI spec as an inventory.** `exa.ai/docs/exa-spec.json` lists 351 request options with defaults, limits and lifecycle tags (`legacy`, `beta`, `deprecated`, with a replacement). That made it possible to measure every option instead of the ones the guides mention.
- **`/search` error messages.** Most 400s name the field and the limit, for example "expected array to have <=10 items at additionalQueries". One wrong value costs nothing and says what is allowed.
- **Errors that point to the fix.** The 400 for `highlights.verbosity` names the beta header and links its docs. The 400 for an unknown `type` lists the accepted values.
- **The free credit resets.** $10 each month on the Starter plan covered six tracks and all six option products, about $5.71 in all, so trying a value costs almost nothing.

### What got in the way

- **Silent acceptance.** On Search, Contents, Answer and Monitors a misspelled field is ignored with no warning (Agent and Websets reject it), and an out-of-range `maxAgeHours` is accepted and billed. A typo looks like an option with no effect.
- **Failures inside HTTP 200.** On `/contents`, a missing page, a malformed URL or an over-eager `excludeSections` fails only in `statuses`. Code that checks the status code alone sees success with fewer results.
- **`/contents` errors without limits.** Its 400s mostly say "Invalid input at urls" and leave out the limit, which `/search` would give.
- **Legacy names that still work.** `fast` and `instant` are accepted and billed, but they do not behave like the type the spec maps them to. You notice only by comparing results.
- **Plan walls.** Snapshot, `snapshotAsOf`, `crawledBeforeDate`, `compliance: hipaa` and `/batches` stop at 403 on the free plan, so their options are listed from the spec only.
- **Options with no visible effect.** `includeSections`, `excludeSections`, `excludeSourceDomain` and several deprecated options changed nothing measurable. Without a control run it is impossible to tell "no effect here" from "ignored".

### Habits that came out of it

- **Send the baseline twice before changing anything.** The company query on `/search` shared only 5 of 10 results with itself, so a difference smaller than that means nothing.
- **Change one option per call, and keep the inputs fixed.**
- **Check `statuses` and `costDollars` on every response, not only the HTTP code.**
- **Try the out-of-range value and an unknown field once.** The response shows whether the API checks.
- **Estimate first, post it on the issue, then run with a cap.** Five of the six option products came in at or under their estimates (Monitors $0.112 against $0.13). Websets ran $0.89 against $0.60, still under its $1.00 cap, because a few searches analysed hundreds of candidates. In the sales demo one Webset ran $1.226 against $0.40 and passed the demo's cap on its own: a Webset's cost depends on how many candidates it analyses, and it can't be stopped on cost while it runs.

### Checking a list an Agent built

From eight Agent runs on 2026-12-26 that collected public blog posts, talks and job postings, one row per source. They ran through the signed-in Exa MCP server in Claude, outside this repository: there is no result file here, and the counts come from my own notes. The reported cost was $0.2751.

- **Open the source before using a row.** I opened eight. One row claimed something its page never mentioned, one had a closing date in place of the publish date, and one was a vendor's case study, which the prompt had ruled out. Another was accurate, but the post had chosen a competing product, and the row did not make that clear.
- **Say what to do with a missing date.** Four rows carried the day of the run as their publish date. In the last run I added "only a date shown on the page, never today's date, else leave it empty", and unknown dates came back empty. That run also covered other topics, so this is not a controlled test.
- **Exclude by URL when you can.** All 24 excluded URLs stayed out. Of 38 excluded organisation names, one came back under another English spelling.
- **Mark which rows were checked.** The final table had 76 rows, eight of them from a plain search. I read 15 at the source. The other 61 are the Agent's summary, and the list should say so.
- **Price the searches elsewhere.** Over MCP, `agent_run` reported its cost, but the search and fetch tools returned none. These calls also bypass this repository's ledger and call log.

### Log

| Date (UTC) | What | Notes |
|---|---|---|
| 2026-12-14 to 18 | The labs: Search, Contents, Agent, Websets, Integrations | 41 of 44 labs ran. Snapshot and Batch were blocked by the plan; one monitor ran on until 2026-12-22. The surprises are on [Findings]({{ '/findings/' | relative_url }}) |
| 2026-12-19 | Option inventory from the spec | 350 options in 14 endpoints, 39 of them deprecated, read from `exa-spec.json`. Its lifecycle tags gave the Status column for free |
| 2026-12-19 | [Search options]({{ '/options/search/' | relative_url }}), 193 calls, $1.342 | The first pass logged the 400s for `highlights.verbosity` as "beta, rejected". Reading the message showed it named the header; the rerun with it worked. `type: "bogus"` showed that the server knows twelve types |
| 2026-12-19 | [Contents options]({{ '/options/contents/' | relative_url }}), 67 calls, $0.160 | Three fixed pages made noise zero, so any size change was real. Section filters changed nothing, and a second run with `verbosity: full` confirmed it |
| 2026-12-19 | [Answer options]({{ '/options/answer/' | relative_url }}), 39 calls, $0.170 | `exa-research` had no published price, so it ran once first with a $0.05 stop. It cost $0.005, and all four `model` values cited the same 8 URLs at the same price and speed. `text: true` quietly added up to 439k characters of sources. Writing the page turned up two dead links from 2026-12-19's options pages; `check-docs.py` now checks site links |
| 2026-12-19 | [Agent options]({{ '/options/agent/' | relative_url }}), 15 runs, $0.757 | The first start failed before any call: `agent/labs.py` shadowed `options/labs.py` on the import path. `high` was the one large spend, approved on its own, and named four companies that no lower effort level named. Agent is the only product so far that rejects an unknown field; its errors also carry the bound. `budget.maxDurationSeconds` had to be tried at 60 and at 300 to learn both rules |
| 2026-12-19 | [Websets options]({{ '/options/websets/' | relative_url }}), 160 calls, $0.890 | Over its $0.60 estimate, under the $1.00 cap: an `article` search that found nothing and the `append` and `exclude` searches each analysed hundreds of candidates. The first free run created a webhook with an `http` URL that was meant to fail, and the script did not delete it; it was found by listing webhooks and deleted, and the script now deletes anything an expected-400 request creates. Person searches returned real people's names, which are not stored |
| 2026-12-19 | [Monitors options]({{ '/options/monitors/' | relative_url }}), 17 runs | Runs carry no `costDollars`, so the cost came from the dashboard. Like Search, Contents and Answer, Monitors accepts an unknown field, and its errors do not name the field. The option names had to be mapped to the spec's `[type=search].` paths before the tables showed them as measured |
| 2026-12-19 | [Research agent demo]({{ '/demos/research-agent/' | relative_url }}), Exa $0.257, Claude $0.954 | The Anthropic key took three tries: the first two were rejected with 401 before any spend, and the free `GET /v1/models` call confirmed the third. Exa Agent at `minimal` matched every other run for $0.012. The Claude loop, given `/contents`, never searched: it fetched GitHub URLs it already knew. The citation check first reported two misses that were only a trailing slash. Two briefs named a maintainer by person name; those fields were edited out |
| 2026-12-19 | [Deal sourcing demo]({{ '/demos/deal-sourcing/' | relative_url }}), $0.446 | Came in at the estimate ($0.44); the Webset alone was $0.30. The lead-investor column was asked for a firm but named a person twice, so the script drops values that do not read as a firm. Exa Agent left the attached Financial Datasets uncalled; only `usage` shows it. The first monitor run returned no results while the dashboard counted 10 for its search; the second run also recorded the keys of its output. The dashboard's address is `/request-history`, not `/requests` |
| 2026-12-19 | [Advisory triage demo]({{ '/demos/advisory-triage/' | relative_url }}), $0.429 | Came in at the estimate ($0.44). The answer key was built twice: the first search returned vllm advisories missing from the GitHub Advisory Database, all present in the project's repository advisories, and adding those took the key from 20 to 48. Patched versions arrived as `>= 0.31.0` and are now reduced to the version. The `low` agent's wrong verdicts fit comparing litellm versions as text |
| 2026-12-19 | [Rule tracker demo]({{ '/demos/rule-tracker/' | relative_url }}), $0.421 | Came in at the estimate ($0.43). The key needed two corrections found while scoring: the Federal Register API puts an `effective_on` on proposed rules (mostly the publication date), and it left one final rule's effective date empty when every run, and the document's text, said 2027-02-04. The first scoring left "open" undecided when a document had no deadline; no deadline now means not open. The monitor's URLs come in the `/api/v1/documents/` form, which the first matcher missed |
| 2026-12-19 | [Exec-change leads demo]({{ '/demos/exec-change-leads/' | relative_url }}), $1.553 | Twice the estimate ($0.73). The Webset alone cost $1.226: it analysed 2,426 candidates for 20 items, because a dated event in the last 30 days had to be checked company by company. Its cancel at $0.60 never fired, because the cost was read only after it went idle, and the ledger's $8.00 stop then halted the script before its delete; the Webset was deleted by hand. The rest ran after a second approval. Scoring found a hole in the SEC key: foreign issuers report on a 6-K, not an 8-K, so they are left out of precision |
| 2026-12-19 | [Integrations 09, Exa in Slack]({{ '/integrations/' | relative_url }}), $1.103 | Far over the $0.40 cap of [#55](https://github.com/litkhai/notes-on-exa/issues/55). A Slack DM runs Exa Agent at `effort: "auto"` with a $5 budget, not at a fixed effort, so one question cost $0.167 and another $0.291. Naming Fiber.ai switched the run to `low` but added $0.62 of provider fees for one five-row table. The dashboard lists Slack runs without a cost; the run id from the page and `GET /agent/runs/{id}` gave it. Captures from a work Slack needed the sidebar cropped, not only names hidden, because channel names showed there |
| 2026-12-19 | [Reading an Agent result]({{ '/agent/' | relative_url }}) and [account-list costs]({{ '/demos/' | relative_url }}), $0 | Re-reading 13 stored runs with the free `GET /agent/runs/{id}` turned up more than the demos had: 6 of 13 `completed` runs had stopped at the step limit, grounding came per row, per field or once for a whole list, and `confidence` was almost always `high`. The first version of the reporter counted every leaf as uncited, because `grounding[].field` carries a `structured.` prefix; a run with all leaves "uncited" was the hint, and a hand-made faulty run then confirmed the fix |
| 2026-12-19 | [Account enrichment demo]({{ '/demos/account-enrichment/' | relative_url }}), $0.675 | On the estimate. The surprise was that a `low` run did exactly 3 searches whatever its batch size, so a batch of 20 left its last four rows `cannot_verify` while still ending `schema_satisfied`. A status `GET` timed out after a run had been billed; the run was found again with the free `GET /agent/runs` list, and the script now records run ids before polling so a re-run resumes instead of paying twice |
| 2026-12-20 | [Integrations 10, OpenAPI-built clients]({{ '/integrations/' | relative_url }}), $0.05 | On the estimate. Neither importer's Search example worked as generated: both filled an optional Enterprise-only field. The first fault injection passed when it should have failed: the injected `required` key was overwritten by the schema's own later `required`. A type change did fire in both runners. Postman's desktop app needs sign-in for collections, so the lab used Postman's own converter and `newman`, which need no account |
| 2026-12-20 | [Data and privacy]({{ '/data-privacy/' | relative_url }}), free | Read the security, ZDR, EU residency, HIPAA and content policy docs, the pricing FAQ, the privacy policy and the terms. The answer to *do you train on my data* sits in three places that must be read together: the privacy policy (yes), the terms (a licence to improve the services) and the pricing FAQ (not with ZDR). The terms PDF still says *available at [LINK]* for the DPA. A free GET to the EU endpoint showed the region refusal and that the processing-region header comes back on the default endpoint too |
| 2026-12-20 | [Agent runs in Langfuse and ClickStack]({{ '/integrations/langfuse-clickstack/' | relative_url }}), $0.074 | On the estimate. The dashboard can't export request history (Usage has aggregate CSVs only), but the free `GET /agent/runs` returns every Agent run with cost and usage, which served as the export: 74 runs, $3.07. Loading results after the fact showed how much the lab summaries had dropped: only 13 of 66 stored runs still had per-field confidence |
| 2026-12-20 | [Agent run Input in Langfuse]({{ '/integrations/langfuse-clickstack/' | relative_url }}#input-from-runs-that-keep-their-request), $0.05 | On the estimate. Two `low` runs, 1 and 3 accounts, same price: cost per account fell from $0.025 to $0.0083. A record that keeps its query, schema and input row count shows them as Langfuse Input |
| 2026-12-20 | [Integrations 09, Exa in Slack, channel]({{ '/integrations/exa-slack/' | relative_url }}), $0.075 | Under the $0.60 estimate of [#80](https://github.com/litkhai/notes-on-exa/issues/80): every channel run went at `effort: "low"` with no budget, $0.025 each, where the DM runs a day earlier went at `auto` with a $5 budget. A thread reply with no mention made a new run here, where in the DM it had not. The dashboard still showed no cost for Slack runs; the free `GET /agent/runs/{id}` did |
| 2026-12-24 | [Contents 10]({{ '/contents/' | relative_url }}), [Integrations 06]({{ '/integrations/exa-js/' | relative_url }}), highlight options, $0.079 | From the weekly drift check. A URL monitor is easy to set up, and its summary of a change reads well, but a second run seconds later compares a page with the same copy; only `fetchedAt` shows it. exa-js 2.31.0 sent the same bodies as 2.30.0. The changelog's *no longer need* means the highlight options can be dropped, not that they work without the header. The estimate promised a $0.30 cap for Agent runs that the API does not take (minimum $1), so Agent Browse was not run |
| 2026-12-24 | [Agent 10, Browse]({{ '/agent/' | relative_url }}), $0.034 | Far under the estimate of $0.12–$1.30, which came from the Slack runs, on broader questions. I picked a page that is empty without JavaScript to make the browser matter, and the run without it still got all 20 fields: it read the site's public API as well as the page. The lab does not show where Browse is needed. Polling every 8 s hid the difference in time (18.2 s against 17.6 s); the runs' own events gave 11.1 s and 17.0 s |
| 2026-12-24 | [Integrations 17]({{ '/integrations/openclaw/' | relative_url }}), [18]({{ '/integrations/hermes-agent/' | relative_url }}), [19]({{ '/integrations/fx/' | relative_url }}), $0.040 | Exa came in under the estimate ($0.07) and Claude inside it ($0.670 of $0.25–$1.00). I had planned to check spending in the dashboard after each run; a proxy that holds the keys turned out simpler and could enforce the cap. It also showed what the tools' answers did not: Hermes gave a correct answer without ever using Exa. My proxy refused POSTs to unknown hosts, which cut some of that run's searches short. |
| 2027-01-01 | [Admin API]({{ '/setup/' | relative_url }}), $0 | The ledger and Exa's count differ by 0.5%. Split by product, two larger differences were cancelling out. From the total alone I would not have noticed that the ledger prices monitor runs at $0.007. |
| 2027-01-02 | [How Exa works]({{ '/how-exa-works/' | relative_url }}), $0 | Read Exa's engineering posts. They explain the filters and the query style well, and say nothing on how long a new page takes to become searchable. Exa's 3.1 latency (134 ms on `lite`) is close to the 145 ms the labs saw |

</div>

<div class="lang" data-lang="ko" markdown="1">

## 한국어

<div class="note" markdown="1">
**상태: 2026-12-19 시작, 실행할 때마다 갱신**

- Exa 를 직접 써 보며 겪은 것. 응답 내용만이 아니라 쓰는 과정
- 항목마다 날짜를 적고 실측이 있는 페이지로 연결합니다
- 문서와 다르게 동작한 것은 [Findings]({{ '/findings/' | relative_url }}) 에 있고, 이 페이지는 작업하는 쪽의 기록입니다: 무엇이 늦췄고 무엇이 도왔고, 그래서 생긴 습관
</div>

### 도움이 된 것

- **모든 응답의 `costDollars`.** 호출마다 가격이 검색과 본문 종류별로 나뉘어 응답에 들어 있습니다. 장부도 이것으로 만들었고, 이 사이트의 가격 주장은 모두 이것으로 확인했습니다. 비용을 돌려주지 않는 호출은 두 종류입니다: 모니터 실행과 `/chat/completions`. 이 둘은 대시보드 요청 기록에서 가격을 가져옵니다.
- **목록으로서의 OpenAPI spec.** `exa.ai/docs/exa-spec.json` 에 요청 옵션 351개가 기본값, 제약, 생애 주기 태그(`legacy`, `beta`, `deprecated`, 대체 옵션)와 함께 있습니다. 덕분에 가이드에 나오는 옵션만이 아니라 전부를 잴 수 있었습니다.
- **`/search` 의 오류 메시지.** 400 은 대부분 필드와 한도를 알려 줍니다. 예를 들어 "expected array to have <=10 items at additionalQueries". 잘못된 값을 한 번 보내 보면 돈도 안 들고 허용 범위를 알 수 있습니다.
- **고치는 법을 알려 주는 오류.** `highlights.verbosity` 의 400 은 beta 헤더 이름과 문서 링크를 줍니다. 모르는 `type` 의 400 은 허용 값을 나열합니다.
- **매달 다시 채워지는 무료 크레딧.** Starter 플랜의 월 $10 으로 여섯 트랙과 옵션 여섯 제품, 합계 약 $5.71 를 덮었습니다. 값 하나를 시험하는 데 드는 비용은 거의 없습니다.

### 걸림돌이었던 것

- **조용한 수용.** Search, Contents, Answer, Monitors 에서 오타 난 필드는 경고 없이 무시되고(Agent, Websets 는 거절), 범위 밖의 `maxAgeHours` 는 받아들여져 과금됩니다. 오타가 효과 없는 옵션처럼 보입니다.
- **HTTP 200 안의 실패.** `/contents` 에서 없는 페이지, 잘못된 URL, 과한 `excludeSections` 는 `statuses` 에서만 실패합니다. 상태 코드만 보는 코드는 결과가 적은 성공으로 봅니다.
- **한도를 말하지 않는 `/contents` 오류.** 400 이 대부분 "Invalid input at urls" 뿐이고, `/search` 라면 알려 줄 한도가 빠져 있습니다.
- **아직 작동하는 레거시 이름.** `fast`, `instant` 는 받아들여지고 과금되지만, spec 이 대응시키는 타입처럼 동작하지 않습니다. 결과를 비교해야만 알 수 있습니다.
- **플랜의 벽.** Snapshot, `snapshotAsOf`, `crawledBeforeDate`, `compliance: hipaa`, `/batches` 는 무료 플랜에서 403 이라 옵션을 spec 으로만 적었습니다.
- **효과가 보이지 않는 옵션.** `includeSections`, `excludeSections`, `excludeSourceDomain` 과 여러 폐기 예정 옵션은 잴 수 있는 변화가 없었습니다. 대조 실행 없이는 "여기서는 효과 없음"과 "무시됨"을 구분할 수 없습니다.

### 그래서 생긴 습관

- **무엇이든 바꾸기 전에 기준 요청을 두 번 보내기.** `/search` 의 회사 질의는 자기 자신과 10개 중 5개만 겹쳤으므로, 그보다 작은 차이는 의미가 없습니다.
- **호출마다 옵션 하나만 바꾸고, 입력은 고정하기.**
- **HTTP 코드만이 아니라 모든 응답의 `statuses` 와 `costDollars` 를 확인하기.**
- **범위 밖 값과 모르는 필드를 한 번씩 보내 보기.** API 가 검사하는지 응답이 알려 줍니다.
- **먼저 견적을 내 이슈에 올리고, 상한을 두고 실행하기.** 옵션 여섯 제품 중 다섯은 견적 안에 들어왔습니다(Monitors 는 견적 $0.13 에 $0.112). Websets 는 몇몇 검색이 후보를 수백 개씩 분석해 견적 $0.60 을 넘은 $0.89 였지만, 상한 $1.00 안이었습니다. 영업 데모에서는 Webset 하나가 견적 $0.40 에 $1.226 로 혼자서 데모 상한을 넘었습니다. Webset 비용은 분석하는 후보 수에 달렸고, 돌고 있는 동안에는 비용으로 멈출 수 없습니다.

### Agent 가 만든 목록 확인하기

2026-12-26 에 공개 블로그 글, 발표, 채용 공고를 출처당 한 행으로 모은 Agent 실행 8회에서 배운 것입니다. 이 저장소가 아니라 Claude 에서 로그인한 Exa MCP 서버로 실행했습니다. 그래서 여기에는 결과 파일이 없고, 수치는 제 메모에서 가져왔습니다. 보고된 비용은 $0.2751 입니다.

- **행을 쓰기 전에 원문을 엽니다.** 8개를 열었습니다. 하나는 원문에 없는 내용을 적었고, 하나는 게시일 자리에 마감일이 있었고, 하나는 질문에서 빼라고 한 벤더의 고객 사례였습니다. 또 하나는 내용은 맞았지만 경쟁 제품을 고른 글이었고, 행만 봐서는 알기 어려웠습니다.
- **날짜가 없을 때 어떻게 할지 적습니다.** 4개 행의 게시일이 실행한 날짜였습니다. 마지막 실행에 "페이지에 보이는 날짜만, 오늘 날짜 금지, 없으면 비우기"를 넣자 모르는 날짜는 빈 값으로 왔습니다. 그 실행은 주제도 달랐으므로 통제된 비교는 아닙니다.
- **되도록 URL 로 제외합니다.** 제외한 URL 24개는 모두 빠졌습니다. 이름으로 제외한 조직 38곳 중 하나는 다른 영문 표기로 돌아왔습니다.
- **확인한 행을 표시합니다.** 최종 표는 76행이고 그중 8행은 일반 검색에서 왔습니다. 원문을 읽은 것은 15행입니다. 나머지 61행은 Agent 의 요약이고, 목록에도 그렇게 적어야 합니다.
- **검색 비용은 따로 확인합니다.** MCP 에서 `agent_run` 은 비용을 알려 주지만 검색과 페이지 읽기 도구는 알려 주지 않았습니다. 이 호출들은 이 저장소의 장부와 호출 로그에도 남지 않습니다.

### 기록

| 날짜(UTC) | 한 것 | 메모 |
|---|---|---|
| 2026-12-14 ~ 18 | 실습: Search, Contents, Agent, Websets, Integrations | 실습 44개 중 41개 실행. Snapshot, Batch 는 플랜에 막힘. 모니터 하나는 2026-12-22 까지 돌았음. 놀란 점은 [Findings]({{ '/findings/' | relative_url }}) 에 |
| 2026-12-19 | spec 으로 옵션 목록 작성 | 엔드포인트 14개, 옵션 350개, 그중 39개 폐기 예정. `exa-spec.json` 에서 읽음. 생애 주기 태그 덕분에 상태 열을 따로 조사할 필요가 없었음 |
| 2026-12-19 | [Search options]({{ '/options/search/' | relative_url }}), 193회, $1.342 | 첫 실행은 `highlights.verbosity` 의 400 을 "beta, 거절"로만 기록했습니다. 메시지를 읽어 보니 헤더 이름이 있었고, 헤더를 붙여 다시 돌리자 작동했습니다. `type: "bogus"` 로 서버가 타입 열두 가지를 안다는 것을 알았습니다 |
| 2026-12-19 | [Contents options]({{ '/options/contents/' | relative_url }}), 67회, $0.160 | 페이지 세 개를 고정하니 잡음이 0 이라 크기 변화는 모두 진짜였습니다. 섹션 필터는 아무것도 바꾸지 않았고, `verbosity: full` 로 다시 돌려 확인했습니다 |
| 2026-12-19 | [Answer options]({{ '/options/answer/' | relative_url }}), 39회, $0.170 | `exa-research` 는 가격이 공개되지 않아 $0.05 멈춤 조건을 두고 한 번 먼저 돌렸습니다. $0.005 였고, `model` 네 값 모두 같은 가격과 속도로 같은 URL 8개를 인용했습니다. `text: true` 는 출처 본문을 조용히 43만 9천 자까지 붙였습니다. 페이지를 쓰다가 같은 날 옵션 페이지의 죽은 링크 두 개를 찾았고, 이제 `check-docs.py` 가 사이트 링크도 검사합니다 |
| 2026-12-19 | [Agent options]({{ '/options/agent/' | relative_url }}), 15회, $0.757 | 첫 실행은 호출 전에 실패했습니다: import 경로에서 `agent/labs.py` 가 `options/labs.py` 를 가렸습니다. 큰 지출은 따로 승인받은 `high` 하나였고, 더 낮은 effort 에서는 나오지 않은 회사 넷을 꼽았습니다. 모르는 필드를 거절하는 제품은 지금까지 Agent 뿐이고, 오류에 한도도 함께 줍니다. `budget.maxDurationSeconds` 는 60 과 300 을 모두 보내 보고서야 두 규칙을 알았습니다 |
| 2026-12-19 | [Websets options]({{ '/options/websets/' | relative_url }}), 160회, $0.890 | 견적 $0.60 을 넘었지만 상한 $1.00 안: 아무것도 못 찾은 `article` 검색과 `append`, `exclude` 검색이 각각 후보 수백 개를 분석했습니다. 무료 그룹의 첫 실행에서 실패할 줄 알았던 `http` URL 웹훅이 만들어졌는데 스크립트가 지우지 않았습니다. 웹훅 목록에서 찾아 지웠고, 이제 400 을 예상한 요청이 무언가를 만들면 스크립트가 바로 지웁니다. 사람 검색은 실제 사람 이름을 돌려줬고, 저장하지 않았습니다 |
| 2026-12-19 | [Monitors options]({{ '/options/monitors/' | relative_url }}), 17회 | 실행에 `costDollars` 가 없어 비용은 대시보드에서 읽었습니다. Monitors 도 Search, Contents, Answer 처럼 모르는 필드를 받아들이고, 오류도 필드를 알려 주지 않습니다. 표에 실측으로 보이려면 옵션 이름을 spec 의 `[type=search].` 경로로 맞춰야 했습니다 |
| 2026-12-19 | [Research agent 데모]({{ '/demos/research-agent/' | relative_url }}), Exa $0.257, Claude $0.954 | Anthropic 키는 세 번 만에 됐습니다. 앞의 두 키는 지출 전에 401 로 거절됐고, 세 번째는 무료 `GET /v1/models` 호출로 확인했습니다. `minimal` 의 Exa Agent 가 $0.012 로 다른 모든 실행과 같은 답을 냈습니다. `/contents` 를 가진 Claude 루프는 검색을 한 번도 하지 않고 이미 아는 GitHub URL 을 바로 가져왔습니다. 인용 확인은 처음에 두 건을 놓쳤다고 했는데, 끝의 `/` 차이였습니다. 브리프 두 개가 관리 주체를 사람 이름으로 적어 그 항목을 지웠습니다 |
| 2026-12-19 | [Deal sourcing 데모]({{ '/demos/deal-sourcing/' | relative_url }}), $0.446 | 견적($0.44)대로였고, Webset 만 $0.30 이었습니다. 리드 투자사 열은 회사를 요청했는데도 두 번 사람 이름을 냈고, 그래서 스크립트가 회사로 읽히지 않는 값을 뺍니다. Exa Agent 는 붙인 Financial Datasets 를 호출하지 않았고, 그 사실은 `usage` 에만 보입니다. 첫 모니터 실행은 결과가 없었는데 대시보드는 그 검색의 결과를 10개로 셌습니다. 두 번째 실행에서는 출력의 키를 읽어 남겼습니다. 대시보드 주소는 `/requests` 가 아니라 `/request-history` 입니다 |
| 2026-12-19 | [Advisory triage 데모]({{ '/demos/advisory-triage/' | relative_url }}), $0.429 | 견적($0.44)대로였습니다. 정답표를 두 번 만들었습니다. 첫 검색이 GitHub Advisory Database 에 없는 vllm 권고를 돌려줬는데, 모두 프로젝트 저장소 권고에 있었습니다. 저장소 권고를 더하자 정답표가 20개에서 48개가 됐습니다. 요약의 수정 버전이 `>= 0.31.0` 처럼 와서 버전만 떼어 내게 고쳤습니다. 에이전트 `low` 의 틀린 판정은 litellm 버전을 글자로 비교한 것과 맞았습니다 |
| 2026-12-19 | [Rule tracker 데모]({{ '/demos/rule-tracker/' | relative_url }}), $0.421 | 견적($0.43)대로였습니다. 채점하다 정답표를 두 번 고쳤습니다. 연방관보 API 는 규칙 제안에도 `effective_on` 을 넣고(대개 게재일), 최종 규칙 하나의 시행일은 비워 뒀는데 모든 실행과 문서 본문이 2027-02-04 라고 했습니다. 첫 채점은 마감일이 없는 문서의 "열림" 판정을 비워 뒀고, 이제는 마감일이 없으면 닫힌 것으로 봅니다. 모니터 URL 은 `/api/v1/documents/` 형태로 와서 처음 매처가 놓쳤습니다 |
| 2026-12-19 | [Exec-change leads 데모]({{ '/demos/exec-change-leads/' | relative_url }}), $1.553 | 견적($0.73)의 두 배. Webset 하나가 $1.226 이었습니다. 최근 30일 안의 사건을 회사마다 확인해야 해서 20개를 찾는 데 후보 2,426개를 분석했습니다. $0.60 에서 취소하는 장치는 비용을 idle 뒤에야 읽어 작동하지 않았고, 이어서 장부의 $8.00 정지가 삭제 전에 스크립트를 멈춰 Webset 은 손으로 지웠습니다. 나머지는 다시 승인을 받아 돌렸습니다. 채점하다 SEC 정답표의 구멍을 찾았습니다. 외국 발행사는 8-K 가 아니라 6-K 로 알리므로 정밀도에서 뺍니다 |
| 2026-12-19 | [Integrations 09, Exa in Slack]({{ '/integrations/' | relative_url }}), $1.103 | [#55](https://github.com/litkhai/notes-on-exa/issues/55) 의 상한 $0.40 을 크게 넘었습니다. Slack DM 은 고정 effort 가 아니라 예산 $5 의 `effort: "auto"` 로 Exa Agent 를 돌려서, 질문 하나가 $0.167, 다른 하나가 $0.291 이었습니다. Fiber.ai 를 지정하니 `low` 로 바뀌었지만 다섯 줄짜리 표 하나에 제공자 요금 $0.62 가 붙었습니다. 대시보드는 Slack 실행을 비용 없이 보여 주고, 페이지의 실행 id 로 `GET /agent/runs/{id}` 를 부르면 나옵니다. 업무용 Slack 캡처는 이름을 가리는 것만으로 부족했고, 사이드바에 채널 이름이 보여 잘라 냈습니다 |
| 2026-12-19 | [Agent 결과 읽기]({{ '/agent/' | relative_url }})와 [계정 목록 비용]({{ '/demos/' | relative_url }}), $0 | 저장된 실행 13개를 무료 `GET /agent/runs/{id}` 로 다시 읽으니 데모 때보다 많이 보였습니다. `completed` 13개 중 6개가 단계 한도에서 멈췄고, grounding 은 행 단위, 필드 단위, 목록 전체 한 번으로 제각각이었고, `confidence` 는 거의 항상 `high` 였습니다. 리포터 첫 버전은 모든 잎을 인용 없음으로 셌습니다. `grounding[].field` 앞에 `structured.` 가 붙기 때문입니다. 잎이 전부 "인용 없음"인 것이 단서였고, 손으로 만든 잘못된 실행으로 고친 것을 확인했습니다 |
| 2026-12-19 | [Account enrichment 데모]({{ '/demos/account-enrichment/' | relative_url }}), $0.675 | 견적대로. 놀란 점은 `low` 실행이 묶음 크기와 관계없이 정확히 검색 3회였다는 것입니다. 그래서 20개 묶음은 마지막 네 행을 `cannot_verify` 로 남기고도 `schema_satisfied` 로 끝났습니다. 과금된 실행의 상태 `GET` 이 시간 초과로 끊겼는데, 무료 `GET /agent/runs` 목록으로 실행을 다시 찾았고, 이제 스크립트는 폴링 전에 실행 id 를 기록해 다시 돌릴 때 두 번 과금되지 않고 이어 받습니다 |
| 2026-12-20 | [Integrations 10, OpenAPI 로 만든 클라이언트]({{ '/integrations/' | relative_url }}), $0.05 | 견적대로. 두 가져오기 모두 만든 그대로의 Search 예제가 동작하지 않았습니다. 둘 다 Enterprise 전용 선택 필드를 채웠기 때문입니다. 첫 결함 주입은 실패해야 하는데 통과했습니다. 넣은 `required` 키가 스키마 뒤쪽의 원래 `required` 에 덮였기 때문입니다. 타입을 바꾼 결함은 두 실행기 모두에서 잡혔습니다. Postman 데스크톱 앱은 컬렉션에 로그인이 필요해서, 계정이 필요 없는 Postman 자체 변환기와 `newman` 을 썼습니다 |
| 2026-12-20 | [Data and privacy]({{ '/data-privacy/' | relative_url }}), 무료 | 보안, ZDR, EU 레지던시, HIPAA, Content policy 문서와 가격 FAQ, 개인정보처리방침, 이용약관을 읽었습니다. *내 데이터로 학습하나* 에 대한 답은 세 곳을 함께 읽어야 나옵니다: 개인정보처리방침(함), 이용약관(서비스 개선 라이선스), 가격 FAQ(ZDR 이면 안 함). 이용약관 PDF 는 DPA 를 아직 *available at [LINK]* 로 적어 둡니다. EU 엔드포인트에 보낸 무료 GET 으로 리전 거부와, 처리 리전 헤더가 기본 엔드포인트에서도 온다는 것을 확인했습니다 |
| 2026-12-20 | [Agent runs in Langfuse and ClickStack]({{ '/integrations/langfuse-clickstack/' | relative_url }}), $0.074 | 견적대로. 대시보드는 요청 이력을 내보낼 수 없지만(Usage 는 집계 CSV 만), 무료인 `GET /agent/runs` 가 모든 Agent 실행을 비용, 사용량과 함께 돌려줘서 그것을 내보내기로 썼습니다: 74개, $3.07. 결과를 나중에 넣어 보니 실습 요약이 얼마나 많이 버렸는지 드러났습니다: 저장된 실행 66개 중 필드별 confidence 가 남은 것은 13개 |
| 2026-12-20 | [Langfuse 의 Agent 실행 Input]({{ '/integrations/langfuse-clickstack/' | relative_url }}#input-from-runs-that-keep-their-request), $0.05 | 견적대로. `low` 실행 2개, 계정 1개와 3개, 같은 값: 계정당 비용이 $0.025 에서 $0.0083 으로. 질문, 스키마, input 행 수를 남긴 기록은 Langfuse Input 으로 보입니다 |
| 2026-12-20 | [Integrations 09, Exa in Slack, 채널]({{ '/integrations/exa-slack/' | relative_url }}), $0.075 | [#80](https://github.com/litkhai/notes-on-exa/issues/80) 의 추정 $0.60 보다 적었습니다. 채널 실행은 모두 `effort: "low"`, 예산 없이 각 $0.025 였고, 하루 전 DM 실행은 `auto` 에 예산 $5 였습니다. 멘션 없는 스레드 답글이 여기서는 새 실행을 만들었고 DM 에서는 만들지 않았습니다. 대시보드에는 여전히 Slack 실행 비용이 없었고, 무료 `GET /agent/runs/{id}` 에는 있었습니다 |
| 2026-12-24 | [Contents 10]({{ '/contents/' | relative_url }}), [Integrations 06]({{ '/integrations/exa-js/' | relative_url }}), 하이라이트 옵션, $0.079 | 주간 drift 검사에서 나온 일. URL 모니터는 만들기 쉽고 변경 요약도 잘 읽히지만, 몇 초 뒤 다시 돌리면 같은 사본과 비교하며 `fetchedAt` 을 봐야만 알 수 있습니다. exa-js 2.31.0 은 2.30.0 과 같은 본문을 보냈습니다. changelog 의 *더는 필요 없다* 는 하이라이트 옵션을 빼도 된다는 뜻이고, 헤더 없이 된다는 뜻이 아닙니다. 견적에 적은 Agent 실행당 $0.30 상한은 API 가 받지 않아(최소 $1) Agent Browse 는 돌리지 않았습니다 |
| 2026-12-24 | [Agent 10, Browse]({{ '/agent/' | relative_url }}), $0.034 | 견적 $0.12–$1.30 보다 훨씬 적었습니다. 견적은 더 넓은 질문을 던진 Slack 실행에서 가져온 값이었습니다. 브라우저 차이가 드러나도록 JavaScript 없이는 빈 페이지를 골랐는데, 브라우저 없는 실행도 20개 필드를 모두 맞혔습니다. 페이지와 함께 사이트의 공개 API 를 읽었기 때문입니다. 그래서 Browse 가 언제 필요한지는 이 실습으로 알 수 없습니다. 8초 간격 폴링은 시간 차이를 가렸고(18.2초와 17.6초), 실행 자체의 이벤트로는 11.1초와 17.0초였습니다 |
| 2026-12-24 | [Integrations 17]({{ '/integrations/openclaw/' | relative_url }}), [18]({{ '/integrations/hermes-agent/' | relative_url }}), [19]({{ '/integrations/fx/' | relative_url }}), $0.040 | Exa 는 견적($0.07)보다 적게, Claude 는 견적 안에서($0.25–$1.00 중 $0.670) 끝났습니다. 원래는 실행할 때마다 대시보드에서 비용을 확인할 생각이었는데, 키를 갖고 있는 프록시가 더 간단했고 상한도 강제할 수 있었습니다. 도구의 답만으로는 알 수 없는 것도 보였습니다. Hermes 는 Exa 를 한 번도 쓰지 않고 맞는 답을 냈습니다. 제 프록시가 모르는 호스트로 가는 POST 를 막아 그 실행의 검색 일부가 끊겼습니다. |
| 2027-01-01 | [Admin API]({{ '/setup/' | relative_url }}), $0 | 장부와 Exa 집계의 차이는 0.5% 였습니다. 제품별로 나누니 더 큰 차이 두 개가 서로 상쇄되고 있었습니다. 합계만 봤다면 모니터를 1회 $0.007 로 적어 온 것을 몰랐을 것입니다. |
| 2027-01-02 | [How Exa works]({{ '/how-exa-works/' | relative_url }}), $0 | Exa 의 기술 글을 읽음. 필터와 질문 방식은 잘 설명되지만 새 페이지가 검색되기까지 걸리는 시간은 나오지 않음. Exa 3.1 의 지연 시간(`lite` 134 ms)은 실습의 145 ms 와 비슷함 |

</div>

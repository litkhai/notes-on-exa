---
layout: default
title: Search benchmark
permalink: /benchmark/
---

# Search benchmark: Exa, Brave and Claude web search, measured in Langfuse

<div class="lang" data-lang="en" markdown="1">

## English

<div class="note" markdown="1">
**Status: run 2026-12-13, written up here 2026-12-14.** The measurement was run once, with the [lab code](https://github.com/litkhai/langfuse-hols/tree/main/labs/v4/search-bench) in langfuse-hols; nothing on this page was re-run for this site. The text is the run's write-up by the same author. Figures marked † were derived again from the run's raw records with [`reference/search-bench/exa_view.py`](https://github.com/litkhai/notes-on-exa/blob/main/reference/search-bench/exa_view.py); the raw records hold third-party page excerpts and are not published. In the Langfuse screens the organization name is hidden. Exa's docs have since moved from `docs.exa.ai` to `exa.ai/docs`.
</div>

Giving an agent search means two decisions. The first is **how to connect it**. You can turn on the web search tool your model provider runs on its servers, or you can plug a search API such as Exa or Brave in as a tool of your own. The second is **which engine to use**. That choice changes more than accuracy. It changes the fee per search, the tokens the results add to the model's input, and the time spent calling the model again after a search. A pricing page cannot tell you how much each of those moves, so the only way to know is to give each option the same job and measure.

This article records that measurement, done twice inside Langfuse. The model, the prompt and the questions stayed fixed and only the search changed. Latency, tokens, search fees and correctness were all kept as Langfuse traces and scores. The first run compared Exa with Claude's built-in web search on 60 questions. Reading the results again showed weaknesses in the design. So the second run added Brave and the newer version of Claude web search, added 300 questions from an external benchmark, and ran 2,880 times.

Lab setup (2026-12-13): Langfuse v4.56.0 (`events_only` mode, OSS), Langfuse Python SDK 4.17.0, `anthropic` 1.12.1, local Docker Compose. Runs went from a laptop in Seoul; the grading model is `claude-sonnet-4-6`. The answering model is `claude-haiku-4-5` in the first run and `claude-haiku-5-5` in the second. The code is in [langfuse-hols `labs/v4/search-bench`](https://github.com/litkhai/langfuse-hols/tree/main/labs/v4/search-bench). The full report with every table is the lab's `REPORT.md`; 38 Langfuse screens and 9 vendor dashboard screens are in `captures/v2/README.md`.

### What was confirmed

1. **No engine led on all three.** In the second run Brave (B1) was the cheapest ($0.0060 per question) and the fastest (p50 3.2 s), and Exa (A1) was the most accurate (0.978).
2. **Changing only the engine trades accuracy against cost.** On the same loop Exa was more accurate than Brave (+0.042, p = 0.0015). Brave cost 0.79× Exa per correct answer and was 0.23 s faster. The questions Brave missed were long-tail numbers and dates that rarely show up in snippets.
3. **No accuracy difference between Exa and Claude web search (`web_search_20250305`) was detected in either run.** Exa cost less in both (0.56× per correct answer in the first run, 0.64× in the second).
4. **The newer version was not better.** On this workload with `claude-haiku-5-5`, `web_search_20260318` (dynamic filtering) had −0.122 accuracy, +1.16 s latency and 1.41× cost per correct answer. 26% of its runs filtered results with code, and 34% had a search call rejected for an empty query.
5. **Model price changes what cost is made of.** On a model at $1 per million input tokens (first run), search fees were 44–60% of cost. At $0.10 (second run) they were 81–93%. On a cheap model, the fee per 1,000 searches and the number of searches per question set the cost.
6. **Langfuse `tool` observations drop cost.** Search fees are only calculated when carried on a small `generation` with a custom model definition. Carried that way, the values matched the cost Exa returned with each response to the cent, and matched the request count on the Brave dashboard.
7. **The first run's "same accuracy" was the wrong wording.** Only 3 vs 1 questions split between the two arms, so a difference of that size could never have been detected.

### 1. Two ways to connect search, three kinds of cost

There are two main ways to connect search.

- **Client tool.** You give the model a `search(query)` tool. When the model calls it, the application calls a search API and returns the results. The model has to be called once more with those results to produce an answer. You choose the engine and the result format (excerpts only, or page text).
- **Server tool.** You turn on the model provider's web search tool. The search runs on the provider's servers, inside a single model call. The provider chooses the engine and the result format.

Either way, cost comes in three parts: the fee per search, the tokens the results add to the model's input, and, for a client tool, the extra model call after the search. Latency splits the same way: the time of the search API itself, the number of model calls, and the extra model time when the results are long. The comparisons in this article are set up to pull those parts apart in Langfuse.

### 2. Measuring search cost in Langfuse

Langfuse calculates LLM token cost from its model price list. Search fees are another matter. To find where a fee has to go for Langfuse to calculate it, the same usage was sent three ways and read back from the events table Langfuse stores them in.

| Observation sent | What was sent | What was stored |
|---|---|---|
| `tool` + `cost_details {total: 0.123}` | Cost set directly | `usage_details {}`, `cost_details {}`: dropped |
| `tool` + model `exa-search-auto` + usage `{requests: 1, pages: 5}` | Model and usage | Both dropped |
| `generation` + the same model and usage | Model and usage | Calculated: `{requests: 0.007, pages: 0.005, total: 0.012}` |

In Langfuse 4.56.0, usage and cost on a `tool` observation were not stored. So each search gets a small **generation** called `search-fee`, and its model is registered as a custom model definition priced per request. The definitions are created through the public API `POST /api/public/models`, with the unit `requests`. Prices per 1,000 searches are Exa `auto` $7, Brave $5 and Anthropic web search $10.

<figure class="shot"><img src="{{ '/assets/bench/02-fee-models.webp' | relative_url }}" width="1440" height="900" alt="Langfuse Project Settings, Model Definitions. Three user-defined models marked User are at the top: anthropic-web-search at requests $0.01, brave-web-search at requests $0.005, exa-search-auto at requests $0.007. Langfuse's built-in babbage-002 and chat-bison follow below" loading="lazy" decoding="async"></figure>

In an A1 trace from the first run, a `search-fee` generation sits under the `search` tool, and Langfuse calculates its cost as $0.007.

<figure class="shot"><img src="{{ '/assets/bench/03-a1-search-fee.webp' | relative_url }}" width="1440" height="900" alt="Tree view of an A1 trace. Under search-bench are llm-turn-1 0.85 s $0.000963, search 0.31 s with search-fee $0.007 beneath it, and llm-turn-2 1.16 s $0.002074. The selected search-fee generation on the right has model exa-search-auto, cost $0.007, and usage requests 1, pages 5 in its output" loading="lazy" decoding="async"></figure>

A server tool has no separate search API to call. The response's `usage.server_tool_use.web_search_requests` gives the number of billed searches, and that number goes in as `requests` on the `anthropic-web-search` model. With this in place, the Cost Dashboard and the Experiments screens show search fees next to token cost without any extra query.

The comparison itself used Langfuse datasets and experiments. The questions went in as dataset items, and each search setup (arm) × repetition became one experiment run. In `events_only` mode, creating dataset run items through the public API leaves the Experiments screen empty, because in that mode the screen is built from experiment attributes carried on observations. Sending those attributes on the observations, as the SDK's `run_experiment()` does, made the runs appear. `run_experiment()` itself was not used because it runs one experiment at a time, and this measurement had to interleave arms question by question.

### 3. The first run and its limits

The first run asked 60 questions (F long-tail facts, M two-step, R 2026 facts, K Korean, 15 each) through four setups, three times each: 720 runs. The answering model was `claude-haiku-4-5`.

| Arm | Accuracy (95% CI) | Latency p50 | Cost per question | Of which search fees | Cost per correct answer | Input tokens per question |
|---|---|---|---|---|---|---|
| A0 no search | 0.397 (0.329–0.470) | 1.1 s | $0.00050 | $0 | $0.00126 | 71 |
| A1 Exa highlights | 0.981 (0.948–0.993) | 3.3 s | $0.01521 | $0.00918 | $0.01551 | 4,870 |
| A2 Exa text 4,000 chars | 0.972 (0.937–0.988) | 3.9 s | $0.02122 | $0.00906 | $0.02183 | 10,911 |
| C1 Claude web search | 0.953 (0.911–0.975) | 3.2 s | $0.02661 | $0.01161 | $0.02793 | 13,891 |

<figure class="shot"><img src="{{ '/assets/bench/09-cost-accuracy.webp' | relative_url }}" width="960" height="660" alt="First run, cost per question against accuracy. The x axis is dollars per 1,000 questions, the y axis mean judge_correct. A0 no search sits at about $0.5 and 0.40, A1 Exa highlights at about $15 and 0.98, A2 Exa text at about $21 and 0.97, C1 Claude web search at about $27 and 0.95" loading="lazy" decoding="async"></figure>

A1 cost 44% less per correct answer than C1 (ratio 0.56, 95% CI 0.50–0.62) and was 0.26 s slower per question (p = 0.021). The cost gap came from input tokens: Claude web search puts result pages into the input, 13,891 tokens per question. The latency gap came from the loop: a client tool has to call the model again after the search (2.11 turns per question). Exa page text (A2) only doubled the input tokens without raising accuracy. With no search, no 2026 fact (R) was answered correctly.

Reading it again, the design had five weaknesses.

| Weakness | Why it matters |
|---|---|
| The baseline C1 changed the engine and the integration at once | You cannot tell whether a cost or latency gap came from the engine or from client tool vs server tool |
| The 60 questions were written by a Claude agent using Claude web search | They lean toward what that search finds well, and accuracy sits at a 0.95–0.98 ceiling |
| Only 3 vs 1 questions split between A1 and C1 | "No significant difference" was written as "the same", but a difference of that size could not be detected |
| C1 was `web_search_20250305` | The newer version says it filters results with code to cut input tokens |
| The model was priced at $1 / $5 per million tokens | The cost conclusion could depend on the token price |

### 4. The second run: what changed

The second run fixed those five one by one.

| Arm | Engine | Integration | What the model sees |
|---|---|---|---|
| **A1** | Exa `/search`, `type: auto`, highlights | Client tool | Excerpts per result (median 4,423 chars per search) |
| **B1** | Brave Web Search API | Same client tool and loop as A1 | Title, description, extra snippets (median 1,105 chars) |
| **C1** | Anthropic `web_search_20250305` | Server tool | Result pages the provider inserts |
| **C2** | Anthropic `web_search_20260318` | Server tool that can filter results with code | Same as C1, or the results after filtering |

- **A1 vs B1 differs only in the engine, C1 vs C2 only in the tool version.** Client tool (A1, B1) vs server tool (C1) also differs in the engine. Still, seeing whether two client arms with different engines split from C1 the same way gives a sense of what the integration changes.
- Every arm runs on `claude-haiku-5-5` ($0.10 input, $0.50 output per million tokens). Dynamic filtering only runs on 4.6 and later models, so the first run's `claude-haiku-4-5` could not be used. `max_tokens` is 4096, at most 3 searches per question, 5 results per search.
- The questions are the first run's 60 plus **300 SimpleQA questions**, 360 in all. SimpleQA is a set of 4,326 short-answer fact questions in OpenAI's simple-evals (MIT licence); 300 were drawn with seed 140. Topics are spread across science and technology, politics, art, music, geography, sports and more.
- To keep the answer files out of search results, `huggingface.co`, `kaggle.com` and `openaipublic.blob.core.windows.net` were blocked in every arm: Exa through `excludeDomains`, Brave by fetching 10 results and keeping 5 after filtering, and Claude web search through `blocked_domains`.
- 360 questions × 4 arms × 2 repetitions = **2,880 traces**, run 4 at a time on 2026-12-13, 12:31–13:26 UTC, with arm order shuffled per question. **No run failed.**
- Per question, an arm counted as correct when the mean of its two gradings was above 0.5.

### 5. Results

| Arm | Accuracy (95% CI) | Cost per question | Cost per correct answer | Latency p50 / p95 | Input tokens per question | Searches per question |
|---|---|---|---|---|---|---|
| **A1** Exa | **0.978** (0.964–0.986) | $0.00777 | $0.00795 | 3.4 s / 5.4 s | 3,882 | 1.02 |
| **B1** Brave | 0.948 (0.929–0.962) | **$0.00600** | **$0.00633** | **3.2 s** / 7.0 s | 2,063 | 1.12 |
| **C1** web search 20250305 | 0.973 (0.958–0.982) | $0.01203 | $0.01236 | 3.6 s / 5.7 s | 15,669 | 1.01 |
| **C2** web search 20260318 | 0.901 (0.877–0.920) | $0.01571 | $0.01744 | 4.9 s / 9.1 s | 25,234 | 1.28 |

<figure class="shot"><img src="{{ '/assets/bench/16-v2-cost-accuracy.webp' | relative_url }}" width="960" height="660" alt="Second run, cost per question against accuracy. The x axis is dollars per 1,000 questions, the y axis mean judge_correct. B1 brave-snippet sits at about $6 and 0.948, A1 exa-highlights at about $7.8 and 0.978, C1 claude-web at about $12 and 0.973, C2 claude-web-dynamic at about $15.7 and 0.901" loading="lazy" decoding="async"></figure>

The paired comparisons, question by question: McNemar's test on per-question verdicts for accuracy, Wilcoxon on per-question means for latency and cost, and a bootstrap 95% CI for the cost-per-correct ratio.

| Comparison | What changed | Accuracy difference (split questions) | Latency difference | Cost-per-correct ratio |
|---|---|---|---|---|
| A1 vs B1 | Engine | +0.042 (18 vs 3), p = 0.0015 | +0.23 s | 1.26 (1.20–1.31) |
| A1 vs C1 | Engine and integration | +0.006 (6 vs 4), p = 0.75 | −0.16 s | 0.64 (0.63–0.66) |
| B1 vs C1 | Integration (engines differ too) | −0.036 (4 vs 17), p = 0.007 | −0.38 s | 0.51 (0.49–0.54) |
| C2 vs C1 | Tool version | −0.122 (4 vs 48), p = 1.3e-10 | +1.16 s | 1.41 (1.35–1.47) |

Every latency and cost difference had p < 0.001. Split by question type, the first run's 60 questions alone put A1, B1 and C1 within 0.958–0.979, with no difference detected. What separated them was the 300 SimpleQA questions (A1 0.978, B1 0.943, C1 0.976, C2 0.894).

Langfuse's experiment comparison screen takes A1 repetition 1 as the baseline and lines up B1, C1 and C2 question by question. The summary at the top shows score means and how many questions got better (↗) or worse (↘) than the baseline.

<figure class="shot"><img src="{{ '/assets/bench/10-v2-experiment-compare.webp' | relative_url }}" width="1600" height="600" alt="Langfuse experiment comparison. The baseline is sb-v2-A1-r1, compared with sb-v2-B1-r1, sb-v2-C1-r1 and sb-v2-C2-r1. The summary for the 20 questions on this page shows judge_correct A1 0.95, B1 0.95, C1 0.93 (-0.02), C2 0.90 (-0.05), and grounded A1 1.00, B1 1.00, C1 0.55 (-0.45), C2 0.25 (-0.75). Below are per-question scores for the height of Hallgrímskirkja and the number of stations on Copenhagen's M3 line" loading="lazy" decoding="async"></figure>

### 6. Changing only the engine: Exa vs Brave

A1 and B1 share the tool definition, the loop, the prompt and the number of results; only the engine differs. Traces for the same SimpleQA question have the same shape too: an LLM turn, a search, a search fee, another LLM turn.

<figure class="shot"><img src="{{ '/assets/bench/11-v2-a1-timeline.webp' | relative_url }}" width="1440" height="900" alt="Timeline of an A1 Exa trace for SimpleQA question S-003. Under the 4.05 s $0.007488 total bar come the first LLM turn 1.08 s $0.000128, the Exa search 1.61 s $0.007, the search fee 0 ms $0.007, and the second LLM turn 1.30 s $0.00036. Badges at the top read citation_valid 0.33, correct 1.00, arm:A1, bucket:S" loading="lazy" decoding="async"></figure>

<figure class="shot"><img src="{{ '/assets/bench/12-v2-b1-timeline.webp' | relative_url }}" width="1440" height="900" alt="Timeline of a B1 Brave trace for the same question S-003. Under the 3.03 s $0.005317 total bar come the first LLM turn 1.09 s $0.00012, the Brave search 968 ms $0.005, the search fee 0 ms $0.005, and the second LLM turn 945 ms $0.000198. The metadata on the right shows model claude-haiku-5-5, engine brave-snippet, arm B1, llm_turns 2, searches 1" loading="lazy" decoding="async"></figure>

- **Cost.** In both arms, 92–93% of cost is search fees. Brave is $5 per 1,000 against Exa's $7, so it was the cheapest arm even though it searched 10% more (1.12 vs 1.02 per question).
- **Latency.** Measured from Seoul, the search APIs themselves averaged 1,150 ms for Exa and 935 ms for Brave. That 0.2 s is almost exactly the latency gap between the two arms.
- **Accuracy.** Exa highlights return over 4,000 characters of page excerpts per search; Brave returns a page description and short snippets. By SimpleQA answer type, the largest gap was on number questions (40): A1 0.981, B1 0.863. B1 searched again more often than A1 (72 vs 18 runs) and still missed 13 questions that every other arm got right.

### 7. Client tool vs server tool

B1 and C1 differ in both integration and engine. So the question here is which way the two client arms (A1, B1) split from C1. In C1 the search finishes on the provider's servers within one LLM call, and the Timeline for the same question is a single bar.

<figure class="shot"><img src="{{ '/assets/bench/13-v2-c1-timeline.webp' | relative_url }}" width="1440" height="900" alt="Timeline of a C1 trace for question S-003. Under the 3.40 s $0.011475 total bar, a single LLM turn bar of 3.35 s $0.001475 fills nearly all of it, with a 1 ms search record and a 0 ms $0.01 search fee at the end. 13k tokens shows at the top" loading="lazy" decoding="async"></figure>

A client tool adds a model call (about 2 turns per question), but on `claude-haiku-5-5` the second call is short, and both A1 and B1 were faster than C1 (by 0.16 s and 0.38 s). The server tool paid more on two fronts: a search fee of $10 per 1,000, and result pages in the input, 15,669 input tokens per question (B1: 2,063). C1 was more accurate than B1 (+0.036, p = 0.007). With Exa as the engine, A1 showed no detectable accuracy difference from C1 at 0.64× the cost per correct answer.

### 8. A newer version of the same tool: dynamic filtering

`web_search_20260318` lets the model filter search results with code before they enter the context. The docs say this trims results that are not needed. In the C2 trace below, the model searched twice within one LLM call, both times from code execution (root metadata `search_callers`).

<figure class="shot"><img src="{{ '/assets/bench/14-v2-c2-trace.webp' | relative_url }}" width="1440" height="900" alt="Tree view of a C2 trace for question S-003. Under search-bench 6.22 s are llm-turn-1 6.20 s $0.002372, two search entries and search-fee $0.02. The header shows 6.22s, $0.022, 22k tokens; the metadata on the right shows engine claude-web-dynamic, tool_version web_search_20260318, searches 2, code_execution_runs 2, search_callers direct 0, code_execution 2" loading="lazy" decoding="async"></figure>

Across the 720 C2 runs:

| Item | C2 | C1 |
|---|---|---|
| Runs with a search called from code execution | 184 (26%) | 0 |
| Runs with a failed search call | 245 (34%) | 0 |
| Input tokens per question | 25,234 | 15,669 |
| Billed searches per question | 1.28 | 1.01 |
| Runs over 30 s | 14 | 0 |
| Questions graded the same in both repetitions | 82.8% | 94.4% |

All 360 failed calls looked the same. The model called search directly with an empty query (`""`), and the API rejected it with `invalid_tool_input`. The model then usually searched again and answered.

<figure class="shot"><img src="{{ '/assets/bench/15-v2-c2-error.webp' | relative_url }}" width="1440" height="900" alt="Tree view of a C2 trace with one failed search, question F-08. Under search-bench 5.90 s are llm-turn-1 5.88 s $0.002407, a search with a red Error marker, search-fee $0.01 and a second search. The answer says Kneiff is 560 m above sea level, and search_callers in the metadata is direct 1, code_execution 1" loading="lazy" decoding="async"></figure>

Rejected calls were not billed. Of C2's 1,297 search calls recorded in Langfuse, the API billed 926, and the search-fee generations counted only those. Even so, C2 searched more than C1, its input tokens did not go down, and runs that filtered with code took longer (p50 7.08 s, against 4.50 s for runs with direct searches only). This comes from one model and one workload of short-answer questions. Research-style questions with many results, or a larger model, could turn out differently.

### 9. Model price changes what cost is made of

The second run's cost by part, with token cost at the `claude-haiku-5-5` price from Langfuse's built-in model definitions. Output includes thinking tokens.

| Arm | Input tokens | Output tokens | Search fees | Total | Search fee share |
|---|---|---|---|---|---|
| A1 | $0.00039 | $0.00021 | $0.00718 | $0.00777 | 92% |
| B1 | $0.00021 | $0.00021 | $0.00558 | $0.00600 | 93% |
| C1 | $0.00157 | $0.00032 | $0.01014 | $0.01203 | 84% |
| C2 | $0.00252 | $0.00040 | $0.01279 | $0.01571 | 81% |

<figure class="shot"><img src="{{ '/assets/bench/17-v2-cost-parts.webp' | relative_url }}" width="1050" height="600" alt="Second run, cost per question by part, in dollars per 1,000 questions. A1 is about $7.8, B1 about $6, C1 about $12 and C2 about $15.7. Most of each bar is search fees, with input and output tokens as a thin band at the bottom; the input-token band is thicker for C1 and C2 than for A1 and B1" loading="lazy" decoding="async"></figure>

Side by side with the first run, the difference is clear. A1's search fee share rose from 60% to 92%, and C1's from 44% to 84%. On an expensive-token model, the tokens search puts into the context set the cost, and a shorter result format is the way to cut it. On a cheap-token model, the fee per search is most of the cost, so compare the fee per 1,000 searches and the searches per question. The Exa vs Claude web search ratio per correct answer went from 0.56 to 0.64: the same direction, a smaller gap.

### 10. Can the numbers be trusted

**Checked against vendor records.** Exa returns its own cost (`costDollars.total`) with each response. Kept in the search tool observation's metadata and summed over the second run, A1's 738 searches come to $5.166, the same as the $5.166 Langfuse calculated. Exa's Request History shows $0.0070, `auto` and 5 results on each request.

<figure class="shot"><img src="{{ '/assets/bench/18-exa-request-history.webp' | relative_url }}" width="1398" height="732" alt="Exa dashboard, Request History, with the account name hidden. On the Search tab, 24 hours range, requests from around 2026-12-13 22:26 KST are listed; each row shows the query, Request ID, Source API, API key default, Status 200, Duration 730 ms to 1.07 s, Cost $0.0070, Search type auto, Results 5" loading="lazy" decoding="async"></figure>

Exa's monthly usage screen was only partly updated when captured (Exa notes that usage can take a few hours to appear), so the check used the per-request screen and the `costDollars` in the responses. The Brave dashboard showed 808 requests and $4.04 for the month; Langfuse calculated 807 Brave searches and $4.035. The one extra was a key check before the run, which has no trace.

<figure class="shot"><img src="{{ '/assets/bench/19-brave-dashboard.webp' | relative_url }}" width="1398" height="732" alt="Brave Search API dashboard Home, with the account display hidden. At a glance shows Requests this month 808, Cost this month $4.04, Out of pocket $0.00, and the Usage analytics filters (Group by Plan, This month, Successful Requests) are below" loading="lazy" decoding="async"></figure>

**Benchmark leaks.** The domains holding the answer files were blocked, and no run cited them. Mirror sites were not blocked, though: for 2 SimpleQA questions, Exa returned a `benchmarks.wiki` page that copies SimpleQA questions. Recalculating without those two questions changed none of the conclusions.

**Grading.** `claude-sonnet-4-6` graded `judge_correct` from the question, the reference answer and the answer only, without knowing the arm. Grading traces were kept separately as `search-bench-judge` so they do not mix into arm cost (second-run grading cost $5.07). The grounding score `grounded` was A1 0.947, B1 0.914, C1 0.575, C2 0.386. For C1 and C2 the client cannot see the server-side result pages, so grading used only the cited fragments, and this gap was not read as a difference in grounding quality.

**Repeats.** Questions graded the same in both repetitions: A1 96.9%, B1 96.4%, C1 94.4%, C2 82.8%.

### The Exa arm in detail

From the raw records of the second run's 720 A1 runs, set beside B1's 720†:

| Item | A1 Exa highlights | B1 Brave snippets |
|---|---|---|
| Characters per result, median (p90) | 597 (2,056)† | 134 (175)† |
| Characters per run, median | 3,897† | 675† |
| Runs answered after one search | 698 of 720 (97%)† | 643 of 720 (89%)† |
| Distinct domains among results | 1,257† | 1,089† |
| Share of citations to `en.wikipedia.org` | 21.3%† | 29.4%† |
| Questions missed (mean grade ≤ 0.5) | 8 of 360† | 23 of 360† |

Both arms got every 2026-fact question (R) right. All 15 Korean questions were right in both repetitions for Exa, citing Korean sources such as `yna.co.kr`†. In the first run, page text capped at 4,000 characters per result (A2) came to a median 16,431 characters per run against 4,119 for highlights (A1)†, with no gain in accuracy. The [Search]({{ '/search/' | relative_url }}) and [Contents]({{ '/contents/' | relative_url }}) tracks start from these figures.

### 11. What to look at when choosing

Only what these two runs confirmed:

- **Decide the integration first.** A client tool adds a model call but lets you choose the engine and the result format. A server tool saves that call, puts result pages into the input and charges $10 per 1,000 searches.
- **Let the model's token price decide what to cut.** With expensive tokens the result format (excerpts or page text) sets the cost; with cheap tokens the fee per search and the number of searches do.
- **Exa when accuracy matters most, Brave when cost and speed do.** The gap came from long-tail numbers and dates. A workload with few such questions may see a smaller gap.
- **Measure a new tool version before turning it on.** On this workload `web_search_20260318` was worse than `web_search_20250305` on all three.
- **Measure on your own workload.** The first run's 60 questions alone showed no accuracy difference between engines; the number and kind of questions change the conclusion. With search fees on generations and arms as Langfuse experiments, the same comparison can be run again as is.

### 12. Not checked

- **Other models.** Only `claude-haiku-4-5` and `claude-haiku-5-5` were used. Larger models may search a different number of times and use dynamic filtering differently.
- **Other engines and modes.** Google and Bing APIs, Exa `deep` or `/answer`, Brave's page fetching and `web_search_20260209` were not run.
- **Human grading.** No sample was graded by people, and there is one grading model.
- **One day, one place.** Measured on 2026-12-13 from Seoul. Absolute latency depends on the distance to each API.
- **Invoice reconciliation.** Exa and Brave ran within free credits, so there were no invoices. The check used each vendor's per-request cost and dashboard.

### Run it yourself

You need the shared stack, Python 3.10 or later, and `ANTHROPIC_API_KEY`, `EXA_API_KEY` and `BRAVE_SEARCH_API_KEY` in `_base/.env`. The second run cost about $35 including grading.

```bash
cd labs/v4/search-bench
./01-up.sh                                   # stack, packages, key check
set -a; . ./v2.env; set +a                   # claude-haiku-5-5, dataset search-bench-v2, blocked domains
python 02-models.py                          # search fee model definitions (Exa, Brave, Anthropic)
python 03b-dataset-v2.py                     # first-run 60 questions + 300 SimpleQA
python 05-run.py --run-id v2 --arms A1,B1,C1,C2 --reps 2 --concurrency 4 --seed 140   # 2,880 traces, about 55 min
python 06-evaluate.py --run-id v2 --concurrency 8          # scores into Langfuse, about 20 min
python 09-stats.py --run-id v2 --exa A1 --baselines B1,C1,C2 --majority mean
python 11-report.py --run-id v2              # cost parts, latency, accuracy by topic, C2 behaviour
python 99-cleanup.py                         # delete traces and fee models
```

Every table comes from the events and scores Langfuse stores, so each number can be followed back to an observation in the Langfuse UI.

### Sources

- [Exa pricing](https://exa.ai/pricing) and [Exa search API](https://exa.ai/docs/reference/search.md), checked 2026-12-13
- [Brave Search API plans](https://api-dashboard.search.brave.com/app/plans), checked 2026-12-13
- [Web search tool](https://platform.claude.com/docs/en/agents-and-tools/tool-use/web-search-tool) (Claude docs), checked 2026-12-13
- [SimpleQA, openai/simple-evals](https://github.com/openai/simple-evals), checked 2026-12-13
- [Token and cost tracking](https://langfuse.com/docs/observability/features/token-and-cost-tracking) (Langfuse docs), checked 2026-12-13


</div>

<div class="lang" data-lang="ko" markdown="1">

## 한국어

<div class="note" markdown="1">
**상태: 2026-12-13 실행, 2026-12-14 이 사이트에 정리.** 측정은 langfuse-hols 의 [실습 코드](https://github.com/litkhai/langfuse-hols/tree/main/labs/v4/search-bench)로 한 번 돌렸고, 이 사이트를 위해 다시 돌린 것은 없습니다. 본문은 같은 작성자가 쓴 실행 기록입니다. † 표시 수치는 실행 원자료에서 [`reference/search-bench/exa_view.py`](https://github.com/litkhai/notes-on-exa/blob/main/reference/search-bench/exa_view.py)로 다시 뽑았습니다. 원자료에는 제3자 페이지 발췌가 들어 있어 공개하지 않습니다. Langfuse 화면의 조직 이름은 가렸습니다. Exa 문서는 그 뒤 `docs.exa.ai` 에서 `exa.ai/docs` 로 옮겨졌습니다.
</div>

에이전트에 검색을 붙일 때 정할 것은 두 가지입니다. 하나는 **어떻게 붙일지**입니다. 모델 제공사가 서버에서 돌려 주는 웹 검색 도구를 켤 수도 있고, Exa나 Brave 같은 검색 API를 도구로 직접 붙일 수도 있습니다. 다른 하나는 **어느 엔진을 쓸지**입니다. 이 선택은 정확도만 바꾸지 않습니다. 검색 한 번의 요금, 검색 결과가 모델 입력에 더하는 토큰, 검색 뒤에 모델을 한 번 더 부르는 시간이 함께 바뀝니다. 광고 문구로는 셋 중 무엇이 얼마나 바뀌는지 알 수 없어서, 같은 일을 시켜 보고 재는 수밖에 없습니다.

이 글은 그 측정을 Langfuse 안에서 두 번 한 기록입니다. 모델, 프롬프트, 질문을 고정하고 검색만 바꿔 돌렸고, 지연, 토큰, 검색 요금, 정답 여부를 모두 Langfuse의 trace와 점수로 남겼습니다. 1차 측정은 Exa와 Claude 내장 웹 검색을 질문 60개로 비교했습니다. 결과를 다시 읽어 보니 설계에 약점이 있었습니다. 그래서 2차 측정에서는 Brave와 Claude 웹 검색의 새 버전을 더하고, 외부 벤치마크 문항 300개를 넣어 2,880번 돌렸습니다.

실습 환경(2026-12-13): Langfuse v4.56.0(`events_only` 모드, OSS), Langfuse Python SDK 4.17.0, `anthropic` 1.12.1, 로컬 Docker Compose. 서울의 노트북에서 돌렸고, 채점 모델은 `claude-sonnet-4-6`입니다. 답하는 모델은 1차가 `claude-haiku-4-5`, 2차가 `claude-haiku-5-5`입니다. 실습 코드는 [langfuse-hols `labs/v4/search-bench`](https://github.com/litkhai/langfuse-hols/tree/main/labs/v4/search-bench)에 있습니다. 표를 모두 담은 보고서는 실습의 `REPORT.md`, Langfuse 화면 38장과 업체 대시보드 9장은 `captures/v2/README.md`에 있습니다.

### 확인한 것 한눈에

1. **한 엔진이 세 가지 모두에서 앞서지는 않았습니다.** 2차 측정에서 Brave(B1)가 가장 싸고(문항당 $0.0060) 빨랐고(p50 3.2초), Exa(A1)가 가장 정확했습니다(0.978).
2. **엔진만 바꾸면 정확도와 비용이 맞바뀝니다.** 같은 루프에서 Exa는 Brave보다 정확했고(+0.042, p = 0.0015), Brave는 정답당 비용이 Exa의 0.79배였고 0.23초 빨랐습니다. Brave가 놓친 문항은 스니펫에 잘 안 나오는 롱테일 숫자와 날짜였습니다.
3. **Exa와 Claude 웹 검색(`web_search_20250305`)의 정확도 차이는 두 번 모두 검출하지 못했습니다.** 비용은 두 번 모두 Exa가 낮았습니다(정답당 1차 0.56배, 2차 0.64배).
4. **새 버전이 더 낫지는 않았습니다.** `web_search_20260318`(dynamic filtering)은 이 워크로드와 `claude-haiku-5-5`에서 정확도 −0.122, 지연 +1.16초, 정답당 비용 1.41배였습니다. 코드로 결과를 거른 실행은 26 %였고, 34 %에는 빈 질의로 거절된 검색 호출이 있었습니다.
5. **모델 가격이 비용 구성을 바꿉니다.** 입력 100만 토큰당 $1인 모델(1차)에서는 검색 요금이 비용의 44–60 %였고, $0.10인 모델(2차)에서는 81–93 %였습니다. 싼 모델에서는 1,000회당 검색 요금과 문항당 검색 횟수가 비용을 정합니다.
6. **Langfuse의 `tool` observation은 비용을 버립니다.** 검색 요금은 사용자 모델 정의를 붙인 작은 `generation`에 실어야 계산됩니다. 이렇게 실은 값은 Exa가 응답마다 알려 준 비용과 센트 단위까지 같았고, Brave 대시보드의 요청 수와도 맞았습니다.
7. **1차 측정의 "정확도가 같았다"는 표현은 틀렸습니다.** 결과가 갈린 문항이 3 대 1뿐이라, 그 크기의 차이는 애초에 검출할 수 없는 설계였습니다.

### 1. 검색을 붙이는 두 방식과 세 가지 비용

검색을 붙이는 방식은 크게 둘입니다.

- **클라이언트 도구.** 모델에게 `search(query)` 도구를 주고, 모델이 그 도구를 부르면 애플리케이션이 검색 API를 호출해 결과를 돌려줍니다. 결과를 받은 모델을 한 번 더 불러야 답이 나옵니다. 엔진과 결과 형식(발췌만, 본문까지)을 고를 수 있습니다.
- **서버 도구.** 모델 제공사의 웹 검색 도구를 켭니다. 검색은 제공사 서버에서 모델 호출 한 번 안에 끝납니다. 엔진과 결과 형식은 제공사가 정합니다.

어느 쪽이든 비용은 세 갈래로 나옵니다. 검색 한 번의 요금, 검색 결과가 모델 입력에 더하는 토큰, 그리고 클라이언트 도구라면 검색 뒤의 추가 모델 호출입니다. 지연도 비슷하게 나뉩니다. 검색 API 자체의 시간, 모델 호출 횟수, 결과가 길어져서 늘어나는 모델 처리 시간입니다. 이 글의 비교는 이 갈래들이 각각 얼마였는지를 Langfuse에서 떼어 보는 데 맞춰져 있습니다.

### 2. Langfuse에서 검색 비용을 재는 방법

LLM 토큰 비용은 Langfuse가 모델 가격표로 알아서 계산합니다. 검색 요금은 그렇지 않습니다. 요금을 어디에 실어야 Langfuse가 계산하는지, 같은 사용량을 세 가지 방식으로 보내고 Langfuse가 저장한 이벤트 테이블에서 다시 읽어 확인했습니다.

| 보낸 observation | 보낸 값 | 저장된 값 |
|---|---|---|
| `tool` + `cost_details {total: 0.123}` | 비용을 직접 넣음 | `usage_details {}`, `cost_details {}`. 버려짐 |
| `tool` + 모델 `exa-search-auto` + usage `{requests: 1, pages: 5}` | 모델과 사용량 | 둘 다 버려짐 |
| `generation` + 같은 모델과 사용량 | 모델과 사용량 | 계산됨: `{requests: 0.007, pages: 0.005, total: 0.012}` |

Langfuse 4.56.0에서는 `tool` observation에 넣은 사용량과 비용이 저장되지 않았습니다. 그래서 검색 한 번마다 `search-fee`라는 작은 **generation**을 하나 만들고, 그 모델을 요청당 가격을 매긴 사용자 모델 정의로 등록했습니다. 모델 정의는 공개 API `POST /api/public/models`로 만들고, 단위는 `requests`입니다. 가격은 1,000회당 Exa `auto` $7, Brave $5, Anthropic 웹 검색 $10입니다.

<figure class="shot"><img src="{{ '/assets/bench/02-fee-models.webp' | relative_url }}" width="1440" height="900" alt="Langfuse Project Settings의 Model Definitions 화면. User로 표시된 사용자 모델 세 개가 맨 위에 있다. anthropic-web-search는 requests $0.01, brave-web-search는 requests $0.005, exa-search-auto는 requests $0.007이고, 그 아래로 Langfuse 기본 모델 babbage-002와 chat-bison이 보인다" loading="lazy" decoding="async"></figure>

1차 측정의 A1 trace에서 보면 `search` 도구 아래에 `search-fee` generation이 붙고, Langfuse가 그 비용을 $0.007로 계산합니다.

<figure class="shot"><img src="{{ '/assets/bench/03-a1-search-fee.webp' | relative_url }}" width="1440" height="900" alt="A1 trace의 Tree 화면. search-bench 아래 llm-turn-1 0.85초 $0.000963, search 0.31초, 그 아래 search-fee $0.007, llm-turn-2 1.16초 $0.002074가 있다. 오른쪽에서 고른 search-fee generation은 모델 exa-search-auto, 비용 $0.007이고 Output의 usage는 requests 1, pages 5다" loading="lazy" decoding="async"></figure>

서버 도구는 따로 부를 검색 API가 없습니다. 응답의 `usage.server_tool_use.web_search_requests`에 과금된 검색 횟수가 오므로, 그 수를 `anthropic-web-search` 모델의 `requests`로 넣었습니다. 이렇게 하면 Cost Dashboard와 Experiments 화면이 별도 쿼리 없이 토큰 비용 옆에 검색 요금을 같이 보여 줍니다.

비교 자체는 Langfuse의 데이터셋과 실험으로 했습니다. 질문을 데이터셋 item으로 넣고, 검색 방식(arm) × 반복마다 실험 실행을 하나씩 만들었습니다. `events_only` 모드에서는 공개 API로 dataset run item을 만드는 것만으로는 Experiments 화면이 비어 있습니다. 이 모드의 화면은 observation에 실린 실험 속성으로 만들어지기 때문입니다. SDK의 `run_experiment()`가 하는 것처럼 실험 속성을 observation에 실어 보내자 화면에 나타났습니다. `run_experiment()`를 그대로 쓰지 않은 것은, 그 함수가 실험을 하나씩 돌리는데 이 측정은 arm을 문항마다 섞어 돌려야 했기 때문입니다.

### 3. 1차 측정과 그 한계

1차 측정은 질문 60개(F 롱테일 사실, M 두 단계, R 2026년 사실, K 한국어, 각 15개)를 네 방식으로 세 번씩, 모두 720번 돌렸습니다. 답하는 모델은 `claude-haiku-4-5`였습니다.

| Arm | 정확도(95 % 신뢰구간) | 지연 p50 | 문항당 비용 | 그중 검색 요금 | 정답당 비용 | 문항당 입력 토큰 |
|---|---|---|---|---|---|---|
| A0 검색 없음 | 0.397 (0.329–0.470) | 1.1초 | $0.00050 | $0 | $0.00126 | 71 |
| A1 Exa highlights | 0.981 (0.948–0.993) | 3.3초 | $0.01521 | $0.00918 | $0.01551 | 4,870 |
| A2 Exa 본문 4,000자 | 0.972 (0.937–0.988) | 3.9초 | $0.02122 | $0.00906 | $0.02183 | 10,911 |
| C1 Claude 웹 검색 | 0.953 (0.911–0.975) | 3.2초 | $0.02661 | $0.01161 | $0.02793 | 13,891 |

<figure class="shot"><img src="{{ '/assets/bench/09-cost-accuracy.webp' | relative_url }}" width="960" height="660" alt="1차 측정의 문항당 비용과 정답률 산점도. 가로축은 1,000문항당 달러, 세로축은 judge_correct 평균이다. A0 검색 없음은 약 0.5달러에 0.40, A1 Exa highlights는 약 15달러에 0.98, A2 Exa 본문은 약 21달러에 0.97, C1 Claude 웹 검색은 약 27달러에 0.95에 있다" loading="lazy" decoding="async"></figure>

A1은 C1보다 정답당 비용이 44 % 낮았고(비율 0.56, 95 % 신뢰구간 0.50–0.62), 문항당 0.26초 느렸습니다(p = 0.021). 비용 차이는 입력 토큰에서 났습니다. Claude 웹 검색은 결과 페이지를 입력으로 넣어서 문항당 입력이 13,891토큰이었습니다. 지연 차이는 루프에서 났습니다. 클라이언트 도구는 검색 뒤 모델을 한 번 더 불러야 합니다(문항당 2.11턴). Exa 본문(A2)은 입력 토큰만 두 배로 늘렸고 정확도는 오르지 않았습니다. 2026년 사실(R)은 검색 없이 하나도 못 맞혔습니다.

다시 읽어 보니 이 설계에는 약점이 다섯 있었습니다.

| 약점 | 왜 문제인가 |
|---|---|
| 기준선 C1이 엔진과 통합 방식을 한꺼번에 바꿨습니다 | 비용·지연 차이가 엔진에서 왔는지, 클라이언트 도구 대 서버 도구에서 왔는지 가를 수 없습니다 |
| 질문 60개를 Claude 웹 검색을 쓰는 Claude 에이전트가 만들었습니다 | 그 검색이 잘 찾는 질문으로 치우치고, 정확도가 0.95–0.98의 천장에 붙습니다 |
| A1과 C1의 결과가 갈린 문항이 3 대 1이었습니다 | "유의한 차이 없음"을 "같다"로 썼지만, 그 크기의 차이는 검출할 수 없었습니다 |
| C1이 `web_search_20250305`였습니다 | 새 버전은 결과를 코드로 걸러 입력 토큰을 줄인다고 설명합니다 |
| 토큰 가격이 100만 개당 $1 / $5인 모델이었습니다 | 비용 결론이 토큰 가격에 달려 있을 수 있습니다 |

### 4. 2차 측정: 무엇을 바꿨나

2차 측정은 이 다섯 가지를 하나씩 고쳤습니다.

| Arm | 엔진 | 통합 방식 | 모델이 보는 것 |
|---|---|---|---|
| **A1** | Exa `/search`, `type: auto`, highlights | 클라이언트 도구 | 결과별 발췌(검색당 중앙값 4,423자) |
| **B1** | Brave Web Search API | A1과 같은 클라이언트 도구와 루프 | 제목, 설명, 추가 스니펫(중앙값 1,105자) |
| **C1** | Anthropic `web_search_20250305` | 서버 도구 | 제공사가 넣는 결과 페이지 |
| **C2** | Anthropic `web_search_20260318` | 서버 도구, 결과를 코드로 거를 수 있음 | C1과 같거나, 거른 뒤의 결과 |

- **A1 대 B1은 엔진만, C1 대 C2는 도구 버전만** 다릅니다. 클라이언트 도구(A1, B1)와 서버 도구(C1)는 엔진도 함께 다릅니다. 그래도 엔진이 다른 두 클라이언트 arm이 C1과 같은 방향으로 갈리는지 보면, 통합 방식이 무엇을 바꾸는지 가늠할 수 있습니다.
- 모든 arm이 `claude-haiku-5-5`(입력 $0.10, 출력 $0.50 / 100만 토큰)입니다. dynamic filtering은 4.6 이상 모델에서만 돌기 때문에 1차의 `claude-haiku-4-5`를 쓸 수 없었습니다. `max_tokens`는 4096, 검색은 문항당 최대 3회, 검색당 결과 5개입니다.
- 질문은 1차의 60개에 **SimpleQA 300문항**을 더한 360개입니다. SimpleQA는 OpenAI의 simple-evals에 들어 있는 단답형 사실 질문 4,326개 모음(MIT 라이선스)이고, 시드 140으로 300개를 뽑았습니다. 과학·기술, 정치, 미술, 음악, 지리, 스포츠 등 주제가 고르게 섞여 있습니다.
- 정답 파일을 검색으로 찾아 읽지 못하게 `huggingface.co`, `kaggle.com`, `openaipublic.blob.core.windows.net`을 모든 arm에서 막았습니다. Exa는 `excludeDomains`, Brave는 10건을 받아 거른 뒤 5건, Claude 웹 검색은 `blocked_domains`로 막았습니다.
- 360문항 × 4 arm × 2회 = **trace 2,880개**를 2026-12-13 12:31–13:26 UTC에 동시 4개로 돌렸고, 문항마다 arm 순서를 섞었습니다. **실패한 실행은 0개**였습니다.
- 문항 단위로는 두 번의 채점 평균이 0.5를 넘으면 맞은 것으로 셌습니다.

### 5. 결과

| Arm | 정확도(95 % 신뢰구간) | 문항당 비용 | 정답당 비용 | 지연 p50 / p95 | 문항당 입력 토큰 | 문항당 검색 |
|---|---|---|---|---|---|---|
| **A1** Exa | **0.978** (0.964–0.986) | $0.00777 | $0.00795 | 3.4초 / 5.4초 | 3,882 | 1.02 |
| **B1** Brave | 0.948 (0.929–0.962) | **$0.00600** | **$0.00633** | **3.2초** / 7.0초 | 2,063 | 1.12 |
| **C1** 웹 검색 20250305 | 0.973 (0.958–0.982) | $0.01203 | $0.01236 | 3.6초 / 5.7초 | 15,669 | 1.01 |
| **C2** 웹 검색 20260318 | 0.901 (0.877–0.920) | $0.01571 | $0.01744 | 4.9초 / 9.1초 | 25,234 | 1.28 |

<figure class="shot"><img src="{{ '/assets/bench/16-v2-cost-accuracy.webp' | relative_url }}" width="960" height="660" alt="2차 측정의 문항당 비용과 정확도 산점도. 가로축은 1,000문항당 달러, 세로축은 judge_correct 평균이다. B1 brave-snippet은 약 6달러에 0.948, A1 exa-highlights는 약 7.8달러에 0.978, C1 claude-web은 약 12달러에 0.973, C2 claude-web-dynamic은 약 15.7달러에 0.901에 있다" loading="lazy" decoding="async"></figure>

문항별로 짝지은 비교입니다. 정확도는 문항 단위 판정에 McNemar 검정, 지연과 비용은 문항별 평균에 Wilcoxon 검정, 정답당 비용 비율은 부트스트랩 95 % 신뢰구간입니다.

| 비교 | 바뀐 것 | 정확도 차이(갈린 문항) | 지연 차이 | 정답당 비용 비율 |
|---|---|---|---|---|
| A1 대 B1 | 엔진 | +0.042 (18 대 3), p = 0.0015 | +0.23초 | 1.26 (1.20–1.31) |
| A1 대 C1 | 엔진과 통합 방식 | +0.006 (6 대 4), p = 0.75 | −0.16초 | 0.64 (0.63–0.66) |
| B1 대 C1 | 통합 방식(엔진도 다름) | −0.036 (4 대 17), p = 0.007 | −0.38초 | 0.51 (0.49–0.54) |
| C2 대 C1 | 도구 버전 | −0.122 (4 대 48), p = 1.3e-10 | +1.16초 | 1.41 (1.35–1.47) |

지연과 비용 차이는 모두 p < 0.001이었습니다. 문항 종류별로 나눠 보면 1차의 60문항만으로는 A1, B1, C1의 정확도가 0.958–0.979로 붙어 있어 차이가 검출되지 않았습니다. 이 셋을 갈라 놓은 것은 SimpleQA 300문항이었습니다(A1 0.978, B1 0.943, C1 0.976, C2 0.894).

Langfuse의 실험 비교 화면에서는 A1 1회차를 기준으로 B1, C1, C2를 붙여 문항별로 볼 수 있습니다. 맨 위 요약에 점수 평균과 기준보다 좋아진 문항(↗), 나빠진 문항(↘) 수가 나옵니다.

<figure class="shot"><img src="{{ '/assets/bench/10-v2-experiment-compare.webp' | relative_url }}" width="1600" height="600" alt="Langfuse 실험 비교 화면. Baseline은 sb-v2-A1-r1이고 sb-v2-B1-r1, sb-v2-C1-r1, sb-v2-C2-r1이 비교 대상이다. 이 페이지 20문항 요약에서 judge_correct는 A1 0.95, B1 0.95, C1 0.93(-0.02), C2 0.90(-0.05)이고, grounded는 A1 1.00, B1 1.00, C1 0.55(-0.45), C2 0.25(-0.75)다. 아래에는 할그림스키르캬 높이, 코펜하겐 M3 노선 역 수 질문의 문항별 점수가 있다" loading="lazy" decoding="async"></figure>

### 6. 엔진만 바꾸면: Exa 대 Brave

A1과 B1은 도구 정의, 루프, 프롬프트, 결과 수가 같고 엔진만 다릅니다. 같은 SimpleQA 문항의 trace를 보면 모양도 같습니다. LLM 턴, 검색, 검색 요금, LLM 턴이 차례로 이어집니다.

<figure class="shot"><img src="{{ '/assets/bench/11-v2-a1-timeline.webp' | relative_url }}" width="1440" height="900" alt="A1 Exa trace의 Timeline 화면, SimpleQA 문항 S-003. 전체 4.05초 $0.007488 막대 아래로 첫 LLM 턴 1.08초 $0.000128, Exa 검색 1.61초 $0.007, 검색 요금 0ms $0.007, 두 번째 LLM 턴 1.30초 $0.00036이 차례로 이어진다. 상단 배지는 citation_valid 0.33, correct 1.00, arm:A1, bucket:S다" loading="lazy" decoding="async"></figure>

<figure class="shot"><img src="{{ '/assets/bench/12-v2-b1-timeline.webp' | relative_url }}" width="1440" height="900" alt="B1 Brave trace의 Timeline 화면, 같은 문항 S-003. 전체 3.03초 $0.005317 막대 아래로 첫 LLM 턴 1.09초 $0.00012, Brave 검색 968ms $0.005, 검색 요금 0ms $0.005, 두 번째 LLM 턴 945ms $0.000198이 이어진다. 오른쪽 메타데이터에 model claude-haiku-5-5, engine brave-snippet, arm B1, llm_turns 2, searches 1이 있다" loading="lazy" decoding="async"></figure>

- **비용.** 두 arm 모두 비용의 92–93 %가 검색 요금입니다. Brave가 1,000회당 $5로 Exa($7)보다 싸서, 검색을 10 % 더 했는데도(문항당 1.12회 대 1.02회) 가장 싼 arm이었습니다.
- **지연.** 서울에서 잰 검색 API 자체의 시간은 Exa 평균 1,150 ms, Brave 935 ms였습니다. 이 0.2초가 두 arm의 지연 차이와 거의 같습니다.
- **정확도.** Exa highlights는 검색 한 번에 4,000자 넘게 본문 발췌를 주고, Brave는 페이지 설명과 짧은 스니펫을 줍니다. SimpleQA의 답 유형별로 보면 숫자 문항(40개)에서 A1 0.981, B1 0.863으로 차이가 가장 컸습니다. B1은 다시 검색한 실행이 A1보다 많았는데도(72 대 18) 다른 arm이 모두 맞힌 13문항을 놓쳤습니다.

### 7. 클라이언트 도구 대 서버 도구

B1과 C1은 통합 방식과 엔진이 함께 다릅니다. 그래서 여기서는 두 클라이언트 arm(A1, B1)이 C1과 어느 쪽으로 갈리는지를 봅니다. C1은 검색이 제공사 서버에서 LLM 호출 한 번 안에 끝납니다. 같은 문항의 Timeline은 막대 하나입니다.

<figure class="shot"><img src="{{ '/assets/bench/13-v2-c1-timeline.webp' | relative_url }}" width="1440" height="900" alt="C1 trace의 Timeline 화면, 문항 S-003. 전체 3.40초 $0.011475 막대 아래로 LLM 턴 3.35초 $0.001475 막대 하나가 거의 전체를 차지하고, 끝에 검색 기록 1ms와 검색 요금 0ms $0.01이 짧게 붙는다. 상단에 13k tokens가 보인다" loading="lazy" decoding="async"></figure>

클라이언트 도구는 모델 호출이 한 번 늘지만(문항당 약 2턴), `claude-haiku-5-5`에서는 그 두 번째 호출이 짧아서 A1과 B1 모두 C1보다 빨랐습니다(각각 0.16초, 0.38초). 비용은 서버 도구 쪽이 두 갈래에서 더 냈습니다. 검색 요금이 1,000회당 $10이고, 결과 페이지가 입력에 들어가 문항당 입력 토큰이 15,669개였습니다(B1 2,063개). 정확도는 C1이 높았습니다(+0.036, p = 0.007). 엔진을 Exa로 바꾼 A1은 C1과 정확도 차이가 검출되지 않으면서 정답당 비용이 0.64배였습니다.

### 8. 같은 도구의 새 버전: dynamic filtering

`web_search_20260318`은 검색 결과가 컨텍스트에 들어가기 전에 모델이 코드로 결과를 거를 수 있게 합니다. 문서는 이렇게 해서 필요 없는 결과를 덜어 낸다고 설명합니다. 아래 C2 trace에서는 LLM 호출 하나 안에서 검색을 두 번 했고, 둘 다 코드 실행에서 불렀습니다(root 메타데이터 `search_callers`).

<figure class="shot"><img src="{{ '/assets/bench/14-v2-c2-trace.webp' | relative_url }}" width="1440" height="900" alt="C2 trace의 Tree 화면, 문항 S-003. search-bench 6.22초 아래 llm-turn-1 6.20초 $0.002372, search 두 개, search-fee $0.02가 있다. 상단에 6.22s, $0.022, 22k tokens가 보이고, 오른쪽 메타데이터에 engine claude-web-dynamic, tool_version web_search_20260318, searches 2, code_execution_runs 2, search_callers direct 0, code_execution 2가 있다" loading="lazy" decoding="async"></figure>

720번의 C2 실행을 모아 보면 이렇습니다.

| 항목 | C2 | C1 |
|---|---|---|
| 코드 실행에서 부른 검색이 있었던 실행 | 184 (26 %) | 0 |
| 실패한 검색 호출이 있었던 실행 | 245 (34 %) | 0 |
| 문항당 입력 토큰 | 25,234 | 15,669 |
| 문항당 과금된 검색 | 1.28 | 1.01 |
| 30초를 넘긴 실행 | 14 | 0 |
| 두 회차 판정이 같았던 문항 | 82.8 % | 94.4 % |

실패한 호출 360번은 모두 같은 모양이었습니다. 모델이 빈 질의(`""`)로 검색을 직접 부르고, API가 `invalid_tool_input`으로 거절합니다. 그 뒤 모델은 대개 다시 검색해서 답을 냈습니다.

<figure class="shot"><img src="{{ '/assets/bench/15-v2-c2-error.webp' | relative_url }}" width="1440" height="900" alt="검색 하나가 실패한 C2 trace의 Tree 화면, 문항 F-08. search-bench 5.90초 아래 llm-turn-1 5.88초 $0.002407, 빨간 Error 표시가 붙은 search, search-fee $0.01, 두 번째 search가 있다. 답은 Kneiff가 해발 560 m라는 내용이고, 메타데이터의 search_callers는 direct 1, code_execution 1이다" loading="lazy" decoding="async"></figure>

거절된 호출은 과금되지 않았습니다. Langfuse에 남은 C2의 검색 호출 1,297번 중 API가 과금한 것은 926번이었고, search-fee generation도 그만큼만 계산했습니다. 그래도 C2는 C1보다 검색을 더 많이 했고, 입력 토큰이 줄지 않았고, 코드로 거른 실행일수록 더 오래 걸렸습니다(p50 7.08초 대 직접 검색만 한 실행 4.50초). 이 결과는 모델 하나, 단답형 질문 하나의 워크로드에서 나왔습니다. 결과가 많은 리서치형 질문이나 더 큰 모델에서는 다르게 나올 수 있습니다.

### 9. 모델 가격이 비용 구성을 바꾼다

2차 측정의 비용을 갈래별로 나누면 이렇습니다. 토큰 비용은 Langfuse 기본 모델 정의의 `claude-haiku-5-5` 가격으로 계산했고, 출력에는 thinking 토큰이 들어 있습니다.

| Arm | 입력 토큰 | 출력 토큰 | 검색 요금 | 합계 | 검색 요금 비중 |
|---|---|---|---|---|---|
| A1 | $0.00039 | $0.00021 | $0.00718 | $0.00777 | 92 % |
| B1 | $0.00021 | $0.00021 | $0.00558 | $0.00600 | 93 % |
| C1 | $0.00157 | $0.00032 | $0.01014 | $0.01203 | 84 % |
| C2 | $0.00252 | $0.00040 | $0.01279 | $0.01571 | 81 % |

<figure class="shot"><img src="{{ '/assets/bench/17-v2-cost-parts.webp' | relative_url }}" width="1050" height="600" alt="2차 측정의 문항당 비용 구성 막대그래프, 단위는 1,000문항당 달러. A1은 약 7.8달러, B1은 약 6달러, C1은 약 12달러, C2는 약 15.7달러이고, 네 막대 모두 대부분이 검색 요금이며 입력·출력 토큰은 아래쪽에 얇게 깔려 있다. C1과 C2는 입력 토큰 부분이 A1, B1보다 두껍다" loading="lazy" decoding="async"></figure>

1차 측정과 나란히 놓으면 차이가 분명합니다. A1의 검색 요금 비중은 60 %에서 92 %로, C1은 44 %에서 84 %로 올랐습니다. 토큰이 비싼 모델에서는 검색이 컨텍스트에 넣는 토큰이 비용을 정하고, 짧은 결과 형식이 비용을 줄이는 수단이 됩니다. 토큰이 싼 모델에서는 검색 1회 요금이 비용의 대부분이어서 1,000회당 요금과 문항당 검색 횟수를 비교하면 됩니다. 정답당 비용으로 본 Exa 대 Claude 웹 검색 비율은 0.56에서 0.64로, 방향은 같았지만 차이는 줄었습니다.

### 10. 숫자를 믿을 수 있나

**업체 기록과 대조.** Exa는 응답마다 자기 비용(`costDollars.total`)을 돌려줍니다. 이 값을 검색 도구 observation의 메타데이터에 남기고 2차 측정 전체를 더하면 A1 검색 738번에 $5.166이고, Langfuse가 계산한 $5.166과 같습니다. Exa 콘솔의 Request History에도 요청마다 $0.0070, `auto`, 결과 5개가 찍혀 있습니다.

<figure class="shot"><img src="{{ '/assets/bench/18-exa-request-history.webp' | relative_url }}" width="1398" height="732" alt="Exa 대시보드의 Request History 화면, 계정 이름은 가려져 있다. Search 탭, 24 hours 기간에 2026-12-13 22:26 KST 전후의 요청이 줄지어 있고, 각 줄에 질의, Request ID, Source API, API key default, Status 200, Duration 730ms–1.07s, Cost $0.0070, Search type auto, Results 5가 있다" loading="lazy" decoding="async"></figure>

Exa 콘솔의 월 사용량 화면은 캡처 시점에 일부만 반영돼 있었습니다(Exa는 반영에 몇 시간 걸릴 수 있다고 안내합니다). 대조는 요청별 화면과 응답의 `costDollars`로 했습니다. Brave 대시보드는 이번 달 808건, $4.04였고, Langfuse가 계산한 Brave 검색은 807건, $4.035였습니다. 남는 1건은 실행 전에 키를 확인한 호출이라 trace가 없습니다.

<figure class="shot"><img src="{{ '/assets/bench/19-brave-dashboard.webp' | relative_url }}" width="1398" height="732" alt="Brave Search API 대시보드 Home 화면, 계정 표시는 가려져 있다. At a glance에 Requests this month 808, Cost this month $4.04, Out of pocket $0.00이 있고, 아래에 Usage analytics 필터(Group by Plan, This month, Successful Requests)가 보인다" loading="lazy" decoding="async"></figure>

**벤치마크 유출.** 정답 파일이 있는 도메인을 막았고, 그 도메인을 인용한 실행은 없었습니다. 다만 미러 사이트는 막지 못했습니다. SimpleQA 2문항에서 Exa가 SimpleQA 문제를 옮겨 둔 `benchmarks.wiki` 페이지를 돌려줬습니다. 두 문항을 빼고 다시 계산해도 결론은 하나도 바뀌지 않았습니다.

**채점.** `judge_correct`는 `claude-sonnet-4-6`이 질문, 정답, 답만 보고 매겼고, 어느 arm인지는 알려 주지 않았습니다. 채점 trace는 `search-bench-judge`라는 이름으로 따로 남겨 arm 비용에 섞이지 않게 했습니다(2차 채점 비용 $5.07). 근거 점수 `grounded`는 A1 0.947, B1 0.914, C1 0.575, C2 0.386이었는데, C1과 C2는 서버 쪽 결과 페이지를 클라이언트가 볼 수 없어서 인용된 조각만으로 판정했습니다. 그래서 이 차이는 근거 품질 차이로 읽지 않았습니다.

**반복.** 두 회차의 판정이 같았던 문항은 A1 96.9 %, B1 96.4 %, C1 94.4 %, C2 82.8 %였습니다.

### Exa 구성 자세히

2차 측정 A1 실행 720건의 원자료를 B1 720건과 나란히 놓으면†:

| 항목 | A1 Exa highlights | B1 Brave 스니펫 |
|---|---|---|
| 결과당 글자 수, 중앙값(p90) | 597 (2,056)† | 134 (175)† |
| 실행당 글자 수, 중앙값 | 3,897† | 675† |
| 검색 한 번 뒤에 답한 실행 | 720건 중 698건(97%)† | 720건 중 643건(89%)† |
| 결과에 나온 서로 다른 도메인 | 1,257† | 1,089† |
| `en.wikipedia.org` 인용 비율 | 21.3%† | 29.4%† |
| 놓친 문항(채점 평균 0.5 이하) | 360문항 중 8† | 360문항 중 23† |

두 구성 모두 2026년 사실 문항(R)은 전부 맞혔습니다. 한국어 문항 15개는 Exa 가 두 회차 모두 맞혔고 `yna.co.kr` 같은 한국어 출처를 인용했습니다†. 1차 측정에서 결과당 4,000자로 자른 본문(A2)은 실행당 중앙값 16,431자로 highlights(A1)의 4,119자보다 길었지만† 정확도는 오르지 않았습니다. [Search]({{ '/search/' | relative_url }})와 [Contents]({{ '/contents/' | relative_url }}) 트랙은 이 수치에서 출발합니다.

### 11. 고를 때 볼 것

이번 두 번의 측정에서 확인한 것만 정리합니다.

- **통합 방식을 먼저 정합니다.** 클라이언트 도구는 모델 호출이 한 번 늘지만 엔진과 결과 형식을 고를 수 있습니다. 서버 도구는 호출을 아끼는 대신 결과 페이지를 입력에 넣고 1,000회당 $10을 받습니다.
- **모델의 토큰 가격을 보고 무엇을 줄일지 정합니다.** 토큰이 비싸면 결과 형식(발췌인지 본문인지)이, 토큰이 싸면 검색 1회 요금과 검색 횟수가 비용을 정합니다.
- **정확도가 가장 중요하면 Exa, 비용과 속도가 중요하면 Brave였습니다.** 차이는 롱테일 숫자와 날짜에서 났습니다. 이런 질문이 적은 워크로드라면 차이도 작을 수 있습니다.
- **새 도구 버전은 켜기 전에 잽니다.** 이번 워크로드에서 `web_search_20260318`은 `web_search_20250305`보다 세 가지 모두 나빴습니다.
- **자기 워크로드로 잽니다.** 1차의 질문 60개만으로는 엔진 사이의 정확도 차이가 보이지 않았습니다. 질문 수와 종류가 결론을 바꿉니다. 검색 요금을 generation에 싣고 arm을 Langfuse 실험으로 돌리면 같은 비교를 그대로 다시 할 수 있습니다.

### 12. 확인하지 않은 것

- **다른 모델.** `claude-haiku-4-5`와 `claude-haiku-5-5`만 썼습니다. 더 큰 모델은 검색 횟수와 dynamic filtering 사용이 다를 수 있습니다.
- **다른 엔진과 모드.** Google·Bing API, Exa `deep`이나 `/answer`, Brave의 페이지 가져오기, `web_search_20260209`는 돌리지 않았습니다.
- **사람의 채점.** 사람이 본 표본은 없고, 채점 모델은 하나입니다.
- **하루, 한 장소.** 2026-12-13, 서울에서 쟀습니다. 절대 지연은 각 API까지의 거리에 따라 달라집니다.
- **청구서 대조.** Exa와 Brave는 무료 크레딧 안에서 돌아서 청구서는 없었습니다. 대조는 업체의 요청별 비용과 대시보드로 했습니다.

### 직접 돌려 보기

공유 스택, Python 3.10 이상, `_base/.env`의 `ANTHROPIC_API_KEY`, `EXA_API_KEY`, `BRAVE_SEARCH_API_KEY`가 필요합니다. 2차 측정은 채점까지 약 $35가 들었습니다.

```bash
cd labs/v4/search-bench
./01-up.sh                                   # 스택과 패키지, 키 확인
set -a; . ./v2.env; set +a                   # claude-haiku-5-5, 데이터셋 search-bench-v2, 차단 도메인
python 02-models.py                          # 검색 요금 모델 정의(Exa, Brave, Anthropic)
python 03b-dataset-v2.py                     # 1차 60문항 + SimpleQA 300문항
python 05-run.py --run-id v2 --arms A1,B1,C1,C2 --reps 2 --concurrency 4 --seed 140   # trace 2,880개, 약 55분
python 06-evaluate.py --run-id v2 --concurrency 8          # 점수를 Langfuse에, 약 20분
python 09-stats.py --run-id v2 --exa A1 --baselines B1,C1,C2 --majority mean
python 11-report.py --run-id v2              # 비용 구성, 지연, 주제별 정확도, C2 동작
python 99-cleanup.py                         # trace와 요금 모델 삭제
```

모든 표는 Langfuse가 저장한 이벤트와 점수에서 뽑았습니다. 그래서 숫자 하나하나를 Langfuse 화면의 observation까지 따라가 볼 수 있습니다.

### 출처

- [Exa 가격](https://exa.ai/pricing), [Exa search API](https://exa.ai/docs/reference/search.md), 2026-12-13 확인
- [Brave Search API 요금제](https://api-dashboard.search.brave.com/app/plans), 2026-12-13 확인
- [Web search tool](https://platform.claude.com/docs/en/agents-and-tools/tool-use/web-search-tool)(Claude 문서), 2026-12-13 확인
- [SimpleQA, openai/simple-evals](https://github.com/openai/simple-evals), 2026-12-13 확인
- [Token and cost tracking](https://langfuse.com/docs/observability/features/token-and-cost-tracking)(Langfuse 문서), 2026-12-13 확인


</div>

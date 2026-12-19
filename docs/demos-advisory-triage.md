---
layout: default
title: Advisory triage demo
permalink: /demos/advisory-triage/
---

# Advisory triage demo

<div class="lang" data-lang="en" markdown="1">

## English

<div class="warn" markdown="1">
**Status: run 2026-12-19**

- One lockfile checked against six months of security advisories, two ways, and scored against an answer key. No Claude tokens.
- $0.429 of Exa against an estimate of $0.44 and a cap of $0.65 ([#47](https://github.com/litkhai/notes-on-exa/issues/47)). The monitor was deleted afterwards.
- Defensive work: it finds published advisories for a dependency list. Advisory ids, versions and URLs are stored; page text and exploit details are not.
- Code: [`demos/advisory-triage/triage.py`](https://github.com/litkhai/notes-on-exa/blob/main/demos/advisory-triage/triage.py)
</div>

### Scenario

A platform team's Python lockfile pins four packages of an LLM serving stack: `vllm==0.30.0`, `litellm==1.92.0`, `transformers==5.12.0` and `gradio==6.20.0`. The pins are made up, some old and some current. The team asks: **which high or critical advisories published from 2026-06-19 to 2026-12-19 affect these pins, and which version fixes each one?** Every answer needs the advisory URL.

### Answer key

Built free with `gh api`, before any Exa call, from two GitHub sources:

| Source | Advisories |
|---|---|
| The GitHub Advisory Database (`/advisories?ecosystem=pip&affects=<package>`) only | 12 |
| The projects' own published repository advisories (`/repos/<repo>/security-advisories`) only | 28 |
| Both | 8 |
| **Answer key** | **48** (vllm 24, litellm 21, transformers 2, gradio 1); **32 affect the pins** |

The estimate counted 20 from the global database alone. The first search run returned vllm advisories that the database said did not exist. Each was in the vllm repository, published 2026-12-08 or later and not yet in the global database. So the key took in repository advisories too. A key from one source would have scored real advisories as false.

Code decides whether an advisory affects a pin, by comparing the pin with each vulnerable range.

### Two ways

| | A: Search with structured summaries | B: Exa Agent |
|---|---|---|
| Calls | Per package, one `/search` on `github.com` and one on `nvd.nist.gov`: `startPublishedDate` 2026-06-19, 10 results, `contents.summary.schema` returning GHSA id, CVE, package, severity, affected versions and patched version | One `POST /agent/runs` for the whole lockfile with an `outputSchema`, fixed effort |
| Who decides "affected" | Code, from the patched version the summary gave | The agent |
| Runs | 2 | `low` twice, `medium` once |
| Cost and time | $0.136 a run (8 calls at $0.017); 1.7–2.0 s a call | `low` $0.025, 18 s and 26 s; `medium` $0.100, 97 s |

**Watch.** One search monitor on `github.com` and `nvd.nist.gov` for new advisories on the four packages, triggered once by hand and deleted. Cost $0.007, read from the dashboard.

### What came back

| Run | Found (of 48) | Of the 32 that affect the pins | Patched version right | "Affected" verdict right / wrong / none |
|---|---|---|---|---|
| A, run 1 | 17 | 11 | 16 | 15 / 0 / 2 |
| A, run 2 | 18 | 12 | 17 | 16 / 0 / 2 |
| B `low`, run 1 | 22 | 19 | 19 | 11 / **11** / 0 |
| B `low`, run 2 | 25 | 22 | 24 | 12 / **13** / 0 |
| B `medium` | 14 | 6 | 14 | 14 / 0 / 0 |

**By package.** transformers 2 of 2 and gradio 1 of 1 in every run. vllm 4–7 of 24. litellm 5–15 of 21.

**All runs together found 38 of the 48.** A found 19 across its two runs and B found 33 across its three; 5 came only from A. Recall by where the advisory lives:

| Run | Global database only (12) | Repository only (28) | Both (8) |
|---|---|---|---|
| A, each run | 4 | 8–9 | 5 |
| B `low` | 3 | 13–16 | 6 |
| B `medium` | 6 | 3 | 5 |

**The `low` agent got the version comparison wrong.** Every wrong verdict but one was litellm. The agent called `1.92.0` not affected by advisories whose ranges are `< 1.103.10` or `< 1.108.33`. That fits comparing the versions as text, where "1.92" sorts after "1.103". The `medium` run had no wrong verdicts. In A the comparison is code, and it made none; its two missing verdicts are advisories whose summary gave no patched version.

**What A reported that is not in the key.** Run 1's summaries called 26 advisories high or critical; 16 are in the key. Of the other 10:

| Reason | Run 1 | Run 2 |
|---|---|---|
| Another package (diffusers, lmdeploy) | 3 | 5 |
| Published before the window; the NVD page's date is later than the advisory's | 4 | 3 |
| Id not in the global database: repository-only, withdrawn, or not real | 3 | 3 |

B reported 2–4 ids that are not in the key.

**The monitor caught the newest.** Of its 5 results, 4 are litellm advisories published 2026-12-18, the day before the run. The dashboard counted 10 results for its search, so again the monitor kept fewer results than its search returned.

### What it shows

- **Build the answer key from every source the vendor publishes.** The global database lagged the projects' own advisories by days to weeks. The newest and most numerous advisories were repository-only.
- **Let code compare versions.** One agent setting got 11–13 verdicts wrong on a version-sort error, while the code comparison in A made none. Ask the model for the patched version and let code decide.
- **Neither way is complete.** The best single run found 25 of 48, and all five runs together found 38. For coverage, run the cheap search per package on a schedule rather than one deep call. The `medium` agent cost four times `low` and found fewer.
- **Search's summary schema is a cheap extractor.** A run cost $0.136 for 80 pages with structured fields, and the patched version it gave was right for 16–17 of the 17–18 key advisories it found.
- **A monitor suits "what is new since yesterday".** One $0.007 run found yesterday's four critical and high litellm advisories.

### Cost at scale

Projected from this run; not measured at volume.

| Use | Per run | Per month |
|---|---|---|
| One lockfile of 4 packages, A | $0.136 | — |
| Daily A check of the same lockfile | $0.136 | about $4.10 |
| Daily monitor for the same packages | $0.007 | about $0.21 |
| 100 lockfiles, 20 packages each, A weekly | about $0.68 each | about $290 |

A shared list of packages costs less than one per lockfile: the search runs once per package, not once per lockfile.

### Run it

```bash
python3 demos/advisory-triage/triage.py key
```

```bash
python3 demos/advisory-triage/triage.py search run1
```

```bash
python3 demos/advisory-triage/triage.py agent low medium
```

```bash
python3 demos/advisory-triage/triage.py monitor
```

```bash
python3 demos/advisory-triage/triage.py score
```

`key` and `score` call only `gh api` and cost nothing. Results go to `demos/advisory-triage/results/`, and Exa calls to the ledger under track `demos`.

</div>

<div class="lang" data-lang="ko" markdown="1">

## 한국어

<div class="warn" markdown="1">
**상태: 2026-12-19 실행**

- 잠금 파일 하나를 지난 6개월의 보안 권고와 두 방법으로 대조하고 정답표로 채점했습니다. Claude 토큰 없음.
- Exa $0.429. 견적 $0.44, 상한 $0.65([#47](https://github.com/litkhai/notes-on-exa/issues/47)). 모니터는 끝나고 지웠습니다.
- 방어 목적입니다. 의존성 목록에 해당하는 공개 권고를 찾습니다. 권고 id, 버전, URL 은 저장하고 페이지 본문과 공격 세부는 저장하지 않습니다.
- 코드: [`demos/advisory-triage/triage.py`](https://github.com/litkhai/notes-on-exa/blob/main/demos/advisory-triage/triage.py)
</div>

### 시나리오

플랫폼 팀의 Python 잠금 파일이 LLM 서빙 스택 패키지 네 개를 고정합니다. `vllm==0.30.0`, `litellm==1.92.0`, `transformers==5.12.0`, `gradio==6.20.0` 입니다. 지어낸 버전이며 오래된 것도 최신인 것도 있습니다. 팀의 질문은 이렇습니다. **2026-06-19 부터 2026-12-19 사이에 공개된 high·critical 권고 중 이 버전에 해당하는 것은 무엇이고, 각각 어느 버전에서 고쳐졌나?** 답마다 권고 URL 이 있어야 합니다.

### 정답표

Exa 호출 전에 `gh api` 로 무료로 만들었고, GitHub 의 두 출처를 합쳤습니다.

| 출처 | 권고 |
|---|---|
| GitHub Advisory Database(`/advisories?ecosystem=pip&affects=<패키지>`)에만 | 12 |
| 각 프로젝트 저장소의 공개 권고(`/repos/<repo>/security-advisories`)에만 | 28 |
| 둘 다 | 8 |
| **정답표** | **48**(vllm 24, litellm 21, transformers 2, gradio 1), **그중 32개가 고정 버전에 해당** |

견적 때는 전역 DB 만으로 20개였습니다. 첫 검색 실행이 DB 에 없다는 vllm 권고를 돌려줬는데, 모두 vllm 저장소에 2026-12-08 이후 공개되었고 아직 전역 DB 에 들어가지 않은 것이었습니다. 그래서 정답표에 저장소 권고를 더했습니다. 출처 하나로 만든 정답표였다면 실제 권고를 오답으로 채점했을 것입니다.

권고가 고정 버전에 해당하는지는 코드가 고정 버전과 취약 범위를 비교해 정합니다.

### 두 방법

| | A: 구조화 요약을 붙인 Search | B: Exa Agent |
|---|---|---|
| 호출 | 패키지마다 `github.com` 과 `nvd.nist.gov` 에 `/search` 하나씩: `startPublishedDate` 2026-06-19, 결과 10개, `contents.summary.schema` 로 GHSA id, CVE, 패키지, 심각도, 영향 버전, 수정 버전을 받음 | 잠금 파일 전체에 `POST /agent/runs` 하나, `outputSchema`, 고정 effort |
| "해당" 판정 | 요약이 준 수정 버전으로 코드가 | 에이전트가 |
| 실행 | 2회 | `low` 2회, `medium` 1회 |
| 비용과 시간 | 실행당 $0.136(호출 8개 × $0.017), 호출당 1.7~2.0초 | `low` $0.025, 18초와 26초; `medium` $0.100, 97초 |

**감시.** 네 패키지의 새 권고를 `github.com`, `nvd.nist.gov` 에서 찾는 검색 모니터 하나를 손으로 한 번 실행하고 지웠습니다. 비용 $0.007, 대시보드에서 읽음.

### 결과

| 실행 | 찾음(48개 중) | 고정 버전에 해당하는 32개 중 | 수정 버전 맞음 | "해당" 판정 맞음 / 틀림 / 없음 |
|---|---|---|---|---|
| A, 1회 | 17 | 11 | 16 | 15 / 0 / 2 |
| A, 2회 | 18 | 12 | 17 | 16 / 0 / 2 |
| B `low`, 1회 | 22 | 19 | 19 | 11 / **11** / 0 |
| B `low`, 2회 | 25 | 22 | 24 | 12 / **13** / 0 |
| B `medium` | 14 | 6 | 14 | 14 / 0 / 0 |

**패키지별.** transformers 2개 중 2개, gradio 1개 중 1개는 모든 실행에서 찾았습니다. vllm 은 24개 중 4~7개, litellm 은 21개 중 5~15개.

**모든 실행을 합치면 48개 중 38개.** A 는 두 번 합쳐 19개, B 는 세 번 합쳐 33개를 찾았고, 5개는 A 에서만 나왔습니다. 권고가 있는 곳별 재현율:

| 실행 | 전역 DB 에만(12) | 저장소에만(28) | 둘 다(8) |
|---|---|---|---|
| A, 각 실행 | 4 | 8~9 | 5 |
| B `low` | 3 | 13~16 | 6 |
| B `medium` | 6 | 3 | 5 |

**`low` 에이전트는 버전 비교를 틀렸습니다.** 틀린 판정은 하나만 빼고 모두 litellm 이었습니다. 에이전트는 `1.92.0` 이 `< 1.103.10`, `< 1.108.33` 범위의 권고에 해당하지 않는다고 했습니다. 버전을 글자로 비교해 "1.92" 가 "1.103" 뒤에 오는 경우와 맞습니다. `medium` 실행은 틀린 판정이 없었습니다. A 에서는 비교를 코드가 했고 틀린 것이 없었습니다. 판정이 없는 2개는 요약이 수정 버전을 주지 않은 권고입니다.

**A 가 보고했지만 정답표에 없는 것.** 1회차 요약은 26개를 high·critical 이라 했고 그중 16개가 정답표에 있습니다. 나머지 10개:

| 이유 | 1회 | 2회 |
|---|---|---|
| 다른 패키지(diffusers, lmdeploy) | 3 | 5 |
| 기간 전에 공개됨. NVD 페이지 날짜가 권고 날짜보다 늦음 | 4 | 3 |
| 전역 DB 에 없는 id: 저장소 전용, 철회, 또는 실재하지 않음 | 3 | 3 |

B 는 정답표에 없는 id 를 2~4개 보고했습니다.

**모니터는 가장 새 권고를 잡았습니다.** 결과 5개 중 4개가 실행 전날인 2026-12-18 에 공개된 litellm 권고입니다. 대시보드는 그 검색의 결과를 10개로 셌으니, 이번에도 모니터가 검색 결과보다 적게 남겼습니다.

### 보여 주는 것

- **정답표는 공급처가 공개하는 출처 전부로 만드세요.** 전역 DB 는 프로젝트 자체 권고보다 며칠에서 몇 주 늦었습니다. 가장 새롭고 가장 많은 권고가 저장소에만 있었습니다.
- **버전 비교는 코드에 맡기세요.** 에이전트 설정 하나가 버전 정렬 오류로 판정 11~13개를 틀렸고, A 의 코드 비교는 하나도 틀리지 않았습니다. 모델에게는 수정 버전을 받고 판정은 코드가 하세요.
- **어느 방법도 완전하지 않습니다.** 가장 좋은 한 번이 48개 중 25개, 다섯 번을 합쳐 38개였습니다. 범위를 넓히려면 깊은 호출 한 번보다 패키지별 싼 검색을 주기적으로 돌리세요. `medium` 에이전트는 `low` 의 네 배 비용에 더 적게 찾았습니다.
- **Search 의 요약 schema 는 싼 추출기입니다.** 한 번에 $0.136 으로 80페이지의 구조화 필드를 받았고, 찾은 정답표 권고 17~18개 중 16~17개의 수정 버전이 맞았습니다.
- **모니터는 "어제 이후 새로 나온 것"에 맞습니다.** $0.007 한 번으로 어제 나온 litellm critical·high 권고 네 개를 찾았습니다.

### 규모별 비용

이번 실행에서 추정했고, 대량으로 재지는 않았습니다.

| 용도 | 1회 | 월 |
|---|---|---|
| 패키지 4개짜리 잠금 파일 하나, A | $0.136 | — |
| 같은 잠금 파일 매일 A 확인 | $0.136 | 약 $4.10 |
| 같은 패키지 매일 모니터 | $0.007 | 약 $0.21 |
| 잠금 파일 100개, 각 패키지 20개, 매주 A | 각 약 $0.68 | 약 $290 |

패키지 목록을 공유하면 잠금 파일마다 돌리는 것보다 쌉니다. 검색은 잠금 파일이 아니라 패키지마다 한 번입니다.

### 실행

```bash
python3 demos/advisory-triage/triage.py key
```

```bash
python3 demos/advisory-triage/triage.py search run1
```

```bash
python3 demos/advisory-triage/triage.py agent low medium
```

```bash
python3 demos/advisory-triage/triage.py monitor
```

```bash
python3 demos/advisory-triage/triage.py score
```

`key` 와 `score` 는 `gh api` 만 부르며 비용이 없습니다. 결과는 `demos/advisory-triage/results/` 에, Exa 호출은 장부의 `demos` 트랙에 남습니다.

</div>

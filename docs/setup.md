---
layout: default
title: Setup
permalink: /setup/
---

# Setup

<div class="lang" data-lang="en" markdown="1">

## English

<div class="warn" markdown="1">
**Status: run 2026-12-14; Admin API run 2027-01-01**

- Key check run from Seoul; output pasted below, trimmed
- Commands from the Exa docs, read 2026-12-14
</div>

### Get a key

Keys are created in the [Exa dashboard](https://dashboard.exa.ai/api-keys). Both SDKs read `EXA_API_KEY` from the environment, so the labs keep it in a `.env` at the repository root, mode 600 and gitignored:

```bash
cp .env.example .env && chmod 600 .env
# then put the key after EXA_API_KEY= in .env
```

The API is served at `https://api.exa.ai` and accepts `Authorization: Bearer $EXA_API_KEY` or `x-api-key: $EXA_API_KEY` ([llms.txt](https://exa.ai/docs/llms.txt)).

### Install an SDK

| Language | Package | Install |
|---|---|---|
| Python | `exa-py` | `pip install exa-py` or `uv add exa-py` |
| TypeScript | `exa-js` | `npm install exa-js` |

The labs in this repository mostly use neither: each track's `labs.py` calls the HTTP API with the Python standard library (`python3 search/labs.py 01`), so the request bodies on the pages are exactly what was sent. The exception is Integrations 06, which runs exa-js against plain HTTP to show what the SDK adds (with no options, `search()` asks for 10,000 characters of text per result). An SDK is the better choice for your own code.

### Check the key

The smallest request that proves the key works is one `lite` search with no contents. At the documented rate that is $4 per 1,000 requests, so a check costs $0.004 ([Pricing](https://exa.ai/docs/admin/pricing.md)).

```bash
curl -s -X POST "https://api.exa.ai/search" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $EXA_API_KEY" \
  -d '{"query": "Exa search API", "type": "lite", "numResults": 1}'
```

Output, 2026-12-14 (result text and request ID trimmed):

```json
{
  "requestId": "bd7bea8b…",
  "resolvedSearchType": "",
  "searchTime": 93,
  "costDollars": { "total": 0.004, "search": { "neural": 0.004 } },
  "results": [
    { "title": "Exa Search API - Exa", "url": "https://exa.ai/docs/search/quickstart" }
  ]
}
```

The response carries `costDollars`, which the labs record next to every claim about cost. The check cost exactly the listed $0.004, and `searchTime` was 93 ms.

### Free credits

The pricing page says the Starter plan gives $10 in credits at sign-up, reset to $10 on the first of each month, with no payment method required. Every lab in this repository is sized to fit inside that unless its page says otherwise. On 2026-12-14 the Billing page showed the plan as *Free $10 credits per month*, while this account's balance started at $20.00 (it read $19.29 after $0.71 of use).

### In the dashboard

Screens of [dashboard.exa.ai](https://dashboard.exa.ai) taken 2026-12-15 on the account that ran the labs. Name, email, team ID, key and balance hidden.

- **Home** shows the key, masked, with a copy button, and links to each playground. Every playground has a *Code* tab that writes the request as `exa-py`, `exa-js` or cURL.
- **API Keys** lists each key with its own QPS and when it was last used; *Search Rate Limit* for the team is 10 QPS on the free plan.
- **Billing** shows the plan (*Free tier, Free $10 credits per month*), the remaining balance and the rate card. No payment method is needed. 50 QPS takes the Growth plan or $1,000 of credits within 30 days.
- **Usage** splits requests and spend by endpoint, key and member, in Pacific time, a few hours late. Websets spend appears under Exa Agent, and there is no Monitors entry.
- **Rate limits**, on the same page: Search and Answer 10 QPS, Agent 50 concurrent runs, Contents 110 QPS, Snapshot 25 QPS, each with the peak the account reached.

<figure class="shot"><img src="{{ '/assets/shots/dashboard-home.png' | relative_url }}" alt="Exa dashboard Home: query box, quick-start chips, masked API key card, Search, Agent and Contents cards"><figcaption>Home. The key is masked by the dashboard and its prefix hidden here.</figcaption></figure>

<figure class="shot"><img src="{{ '/assets/shots/dashboard-api-keys.png' | relative_url }}" alt="API Keys page: current team, hidden team ID, search rate limit 10 QPS, one key named default with 10 QPS, last used 9h ago, created Dec 14, 2026"><figcaption>API Keys: one key, 10 QPS. Name, email, team ID, key and balance hidden.</figcaption></figure>

<figure class="shot"><img src="{{ '/assets/shots/dashboard-billing.png' | relative_url }}" alt="Billing page: hidden remaining balance, no payment method, Free tier with free $10 credits per month, rate card for Lite search, Content and Answer"><figcaption>Billing: the free tier and its rate card. Balance hidden.</figcaption></figure>

<figure class="shot"><img src="{{ '/assets/shots/dashboard-usage-spend.png' | relative_url }}" alt="Usage page, Spend view, 2026-11-15 to 2026-12-14 Pacific: total spend by endpoint for Exa Agent, Search, Answer and Contents"><figcaption>Usage → Spend for the lab days. Exa Agent includes Websets; monitor runs are counted under Search.</figcaption></figure>

<figure class="shot"><img src="{{ '/assets/shots/dashboard-rate-limits.png' | relative_url }}" alt="Usage page: rate limits table with Search and Answer 10 QPS, Agent 50 concurrent runs, Contents 110 QPS, Snapshot 25 QPS and the peak reached; success and errors chart"><figcaption>Rate limits and errors. The peaks are the labs' own.</figcaption></figure>

### Connect an agent

The hosted MCP server is `https://mcp.exa.ai/mcp`; search and fetch work without a key at a free rate limit, Exa Agent needs a sign-in or a key ([Exa MCP](https://exa.ai/docs/get-started/exa-mcp.md)). For Claude Code the docs give:

```bash
claude plugin install exa@claude-plugins-official
```

The [Integrations]({{ '/integrations/' | relative_url }}) track covers this in depth.

### Check spend with the Admin API

Exa released the [Admin API](https://exa.ai/docs/reference/admin/usage-and-costs.md) on 2026-12-30, in beta. It reads daily request counts and costs in dollars. We used it to check this repository's ledger against what Exa counted.

It needs an admin key, which only the team's Owners and Managers can create, from the *Admin keys* tab of the [API keys page](https://dashboard.exa.ai/api-keys). Costs need two permissions, *Usage: Read* and *Billing: Read*. A regular key gets `403 PERMISSION_DENIED`. With `EXA_ADMIN_API_KEY` in `.env`:

```bash
python3 setup/admin_usage.py 2026-12-14 2026-12-24   # Pacific calendar days, inclusive
```

| 2026-12-14 to 24 | Exa counted | Our ledger | Difference |
|---|---|---|---|
| Agent, with Websets and Slack | $7.159 | $7.042 | +$0.117 |
| Search, with Deep Search and `/findSimilar` | $3.182 | $3.316 | -$0.134 |
| Contents | $0.437 | $0.434 | +$0.003 |
| Answer | $0.285 | $0.275 | +$0.010 |
| Ledger rows that cover several products | — | $0.050 | -$0.050 |
| **Total** | **$11.063** | **$11.117** | **-$0.054 (0.5%)** |

- **The total agrees more closely than its parts.** Agent is higher at Exa and Search is lower, and the two partly cancel. We did not trace the Agent difference.
- **Websets and Slack appear under `agent`.** The docs list `websets` as a product of its own. This team had no such row. Instead, $4.014 came back as `agent` with `actor: null`, close to the $4.00 our ledger holds for Websets and Slack.
- **A monitor run counts as $0.002.** That is the rate on the pricing page. Request history showed $0.007 for each, and our ledger uses that figure. On four days a single scheduled monitor run was the only search, and all four came back as $0.002. The ledger holds 31 such runs, which may explain most of the Search difference.
- **Days shift.** Exa groups by Pacific day, and some Websets costs fell on a different day than in our ledger. Compare totals over a week or more, not single days.
- **The cost report is slow.** It took 8 to 11 seconds here. The docs also allow a `202`, which means "call again"; we did not see one.

These are live prices, and the docs say they can differ from the invoice. We did not compare them with one. The calls added no cost to the ledger. The script only reads, and it saves no key IDs, user IDs or balance. By default it prints only; `--save` also writes the result file and the ledger. Code: [`setup/admin_usage.py`](https://github.com/litkhai/notes-on-exa/blob/main/setup/admin_usage.py). Result: [`setup/results/admin-usage.json`](https://github.com/litkhai/notes-on-exa/blob/main/setup/results/admin-usage.json).

### Key changes in January and February 2027

Exa announced these dates in its [migration guide](https://exa.ai/docs/reference/admin/migrate-from-team-management.md) (read 2027-01-02, not tested):

- **From 2027-01-15 00:00 UTC, a key's secret is shown once,** when you create or rotate the key. The dashboard also stops showing the secrets of existing keys, so save any you need before then.
- **From 2027-02-01 00:00 UTC, the Team Management API and service keys stop working.** Code that calls `admin-api.exa.ai` has to move to the Admin API. Existing regular API keys keep working.

Nothing in this repository calls the old API.

### Before sending real data

Without Zero Data Retention, Exa's privacy policy lets it use query data to train models, and requests are processed in the US. [Data and privacy]({{ '/data-privacy/' | relative_url }}) collects what Exa states about the DPA, regions, retention, HIPAA and certifications, with sources.

</div>

<div class="lang" data-lang="ko" markdown="1">

## 한국어

<div class="warn" markdown="1">
**상태: 2026-12-14 실행, Admin API 는 2027-01-01 실행**

- 키 확인을 서울에서 실행, 출력은 필요한 필드만 아래에
- 명령은 Exa 문서(2026-12-14 확인)에서
</div>

### 키 발급

키는 [Exa 대시보드](https://dashboard.exa.ai/api-keys)에서 만듭니다. 두 SDK 모두 환경 변수 `EXA_API_KEY` 를 읽으므로, 실습은 저장소 루트의 `.env` 에 키를 둡니다. 권한 600, gitignore 대상입니다:

```bash
cp .env.example .env && chmod 600 .env
# 그다음 .env 의 EXA_API_KEY= 뒤에 키를 넣는다
```

API 주소는 `https://api.exa.ai` 이고 `Authorization: Bearer $EXA_API_KEY` 또는 `x-api-key: $EXA_API_KEY` 를 받습니다([llms.txt](https://exa.ai/docs/llms.txt)).

### SDK 설치

| 언어 | 패키지 | 설치 |
|---|---|---|
| Python | `exa-py` | `pip install exa-py` 또는 `uv add exa-py` |
| TypeScript | `exa-js` | `npm install exa-js` |

이 저장소의 실습은 대부분 둘 다 쓰지 않습니다. 트랙마다 `labs.py` 가 Python 표준 라이브러리로 HTTP API 를 직접 호출하므로(`python3 search/labs.py 01`), 페이지에 적힌 요청 본문이 실제로 보낸 그대로입니다. 예외는 Integrations 06 으로, exa-js 를 일반 HTTP 와 비교해 SDK 가 덧붙이는 것을 보여 줍니다(옵션 없는 `search()` 는 결과마다 본문 10,000자를 요청합니다). 직접 짜는 코드에는 SDK 가 낫습니다.

### 키 확인

키가 동작하는지 보여 주는 가장 작은 요청은 본문 없이 `lite` 검색 한 번입니다. 문서상 요금은 1,000건당 $4 이므로 확인 한 번에 $0.004 입니다([Pricing](https://exa.ai/docs/admin/pricing.md)).

```bash
curl -s -X POST "https://api.exa.ai/search" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $EXA_API_KEY" \
  -d '{"query": "Exa search API", "type": "lite", "numResults": 1}'
```

2026-12-14 출력(결과 본문과 요청 ID 는 줄임):

```json
{
  "requestId": "bd7bea8b…",
  "resolvedSearchType": "",
  "searchTime": 93,
  "costDollars": { "total": 0.004, "search": { "neural": 0.004 } },
  "results": [
    { "title": "Exa Search API - Exa", "url": "https://exa.ai/docs/search/quickstart" }
  ]
}
```

응답에 `costDollars` 가 들어 있고, 실습은 비용에 관한 모든 주장 옆에 이 값을 기록합니다. 확인 비용은 정가 그대로 $0.004, `searchTime` 은 93 ms 였습니다.

### 무료 크레딧

요금 페이지에 따르면 Starter 플랜은 가입 시 $10 크레딧을 주고 매월 1일에 $10 으로 다시 채우며, 결제 수단이 필요 없습니다. 이 저장소의 실습은 페이지에 따로 적지 않는 한 그 안에서 끝나도록 잡습니다. 2026-12-14 Billing 페이지는 플랜을 *Free $10 credits per month* 로 표시했지만, 이 계정의 잔액은 $20.00 에서 시작했습니다($0.71 을 쓴 뒤 $19.29).

### 대시보드에서

실습을 실행한 계정으로 2026-12-15 에 찍은 [dashboard.exa.ai](https://dashboard.exa.ai) 화면입니다. 이름, 이메일, 팀 ID, 키, 잔액은 가렸습니다.

- **Home** 에는 가려진 키와 복사 버튼, 각 놀이터(playground)로 가는 링크가 있습니다. 놀이터마다 있는 *Code* 탭은 지금 설정한 요청을 `exa-py`, `exa-js`, cURL 코드로 써 줍니다.
- **API Keys** 는 키마다 QPS 와 마지막 사용 시각을 보여 줍니다. 무료 플랜의 팀 *Search Rate Limit* 은 10 QPS 입니다.
- **Billing** 에는 플랜(*Free tier, Free $10 credits per month*), 남은 잔액, 요금표가 있습니다. 결제 수단은 없어도 됩니다. 50 QPS 는 Growth 플랜이나 30일 안에 $1,000 충전으로 열립니다.
- **Usage** 는 요청과 지출을 엔드포인트, 키, 멤버별로 나눕니다. 시간은 태평양 시간이고 몇 시간 늦게 반영됩니다. Websets 지출은 Exa Agent 에 들어가고, Monitors 항목은 없습니다.
- 같은 페이지의 **요청 한도**: Search·Answer 10 QPS, Agent 동시 실행 50, Contents 110 QPS, Snapshot 25 QPS, 그리고 이 계정이 찍은 최고치.

<figure class="shot"><img src="{{ '/assets/shots/dashboard-home.png' | relative_url }}" alt="Exa 대시보드 Home: 질의 입력창, 빠른 시작 버튼, 가려진 API 키 카드, Search·Agent·Contents 카드"><figcaption>Home. 키는 대시보드가 가리고, 앞자리는 여기서 가렸습니다.</figcaption></figure>

<figure class="shot"><img src="{{ '/assets/shots/dashboard-api-keys.png' | relative_url }}" alt="API Keys 페이지: 현재 팀, 가린 팀 ID, 검색 한도 10 QPS, default 키 하나(10 QPS, 9시간 전 사용, 2026-12-14 생성)"><figcaption>API Keys: 키 하나, 10 QPS. 이름, 이메일, 팀 ID, 키, 잔액은 가렸습니다.</figcaption></figure>

<figure class="shot"><img src="{{ '/assets/shots/dashboard-billing.png' | relative_url }}" alt="Billing 페이지: 가린 잔액, 결제 수단 없음, 월 $10 무료 크레딧의 Free tier, Lite 검색·Content·Answer 요금표"><figcaption>Billing: 무료 플랜과 요금표. 잔액은 가렸습니다.</figcaption></figure>

<figure class="shot"><img src="{{ '/assets/shots/dashboard-usage-spend.png' | relative_url }}" alt="Usage 페이지 Spend 보기, 태평양 시간 2026-11-15 ~ 2026-12-14: Exa Agent, Search, Answer, Contents 별 지출"><figcaption>실습한 날의 Usage → Spend. Exa Agent 에는 Websets 가 포함되고, 모니터 실행은 Search 로 집계됩니다.</figcaption></figure>

<figure class="shot"><img src="{{ '/assets/shots/dashboard-rate-limits.png' | relative_url }}" alt="Usage 페이지: Search·Answer 10 QPS, Agent 동시 실행 50, Contents 110 QPS, Snapshot 25 QPS 와 최고치가 있는 요청 한도 표, 성공·오류 차트"><figcaption>요청 한도와 오류. 최고치는 이 실습들이 찍은 값입니다.</figcaption></figure>

### 에이전트 연결

호스팅 MCP 서버는 `https://mcp.exa.ai/mcp` 입니다. 검색과 가져오기는 키 없이 무료 속도 제한으로 되고, Exa Agent 는 로그인이나 키가 필요합니다([Exa MCP](https://exa.ai/docs/get-started/exa-mcp.md)). Claude Code 용으로 문서가 안내하는 명령:

```bash
claude plugin install exa@claude-plugins-official
```

자세한 내용은 [Integrations]({{ '/integrations/' | relative_url }}) 트랙에서 다룹니다.

### Admin API 로 지출 확인하기

Exa 가 2026-12-30 에 [Admin API](https://exa.ai/docs/reference/admin/usage-and-costs.md) 를 beta 로 공개했습니다. 날짜별 요청 수와 비용(달러)을 읽을 수 있습니다. 이 저장소의 장부가 Exa 의 집계와 맞는지 이것으로 확인했습니다.

admin 키가 필요합니다. 팀의 Owner 와 Manager 만 [API keys 페이지](https://dashboard.exa.ai/api-keys)의 *Admin keys* 탭에서 만들 수 있습니다. 비용을 읽으려면 *Usage: Read* 와 *Billing: Read* 권한이 둘 다 있어야 합니다. 일반 키로는 `403 PERMISSION_DENIED` 가 옵니다. `.env` 에 `EXA_ADMIN_API_KEY` 를 넣고 실행합니다.

```bash
python3 setup/admin_usage.py 2026-12-14 2026-12-24   # 태평양 시간 날짜, 양 끝 포함
```

| 2026-12-14 ~ 24 | Exa 집계 | 우리 장부 | 차이 |
|---|---|---|---|
| Agent (Websets, Slack 포함) | $7.159 | $7.042 | +$0.117 |
| Search (Deep Search, `/findSimilar` 포함) | $3.182 | $3.316 | -$0.134 |
| Contents | $0.437 | $0.434 | +$0.003 |
| Answer | $0.285 | $0.275 | +$0.010 |
| 여러 제품이 섞인 장부 행 | — | $0.050 | -$0.050 |
| **합계** | **$11.063** | **$11.117** | **-$0.054 (0.5%)** |

- **합계는 제품별 값보다 더 잘 맞습니다.** Agent 는 Exa 쪽이 크고 Search 는 작아서 서로 일부 상쇄됩니다. Agent 차이의 원인은 찾지 않았습니다.
- **Websets 와 Slack 은 `agent` 로 나옵니다.** 문서에는 `websets` 가 별도 제품으로 있지만 이 팀의 결과에는 그 행이 없었습니다. 대신 `actor: null` 인 `agent` 비용이 $4.014 였고, 우리 장부의 Websets 와 Slack 합계 $4.00 과 비슷합니다.
- **모니터 실행은 1회 $0.002 로 집계됩니다.** 가격표의 요금과 같습니다. 요청 기록에는 1회 $0.007 로 나왔고, 우리 장부는 그 값을 씁니다. 예약된 모니터 실행 1회가 유일한 검색이었던 날이 나흘 있었는데, 모두 $0.002 였습니다. 장부에 이런 실행이 31회 있어 Search 차이의 대부분을 설명할 수 있습니다.
- **날짜가 어긋납니다.** Exa 는 태평양 시간으로 날짜를 나누고, 일부 Websets 비용은 우리 장부와 다른 날에 잡혔습니다. 하루가 아니라 일주일 이상의 합계로 비교하세요.
- **비용 조회는 느립니다.** 여기서는 8~11초 걸렸습니다. 문서에 따르면 "다시 호출하라"는 뜻의 `202` 가 올 수도 있지만, 여기서는 나오지 않았습니다.

이 값은 실시간 가격이고, 문서는 청구서와 다를 수 있다고 적고 있습니다. 청구서와는 비교하지 않았습니다. 이 호출들로 장부에 더해진 비용은 없습니다. 스크립트는 조회만 하며 키 ID, 사용자 ID, 잔액을 저장하지 않습니다. 기본은 화면 출력만 하고, `--save` 를 붙이면 결과 파일과 장부에도 씁니다. 코드: [`setup/admin_usage.py`](https://github.com/litkhai/notes-on-exa/blob/main/setup/admin_usage.py). 결과: [`setup/results/admin-usage.json`](https://github.com/litkhai/notes-on-exa/blob/main/setup/results/admin-usage.json).

### 2027년 1월과 2월의 키 변경

Exa 가 [이전 안내](https://exa.ai/docs/reference/admin/migrate-from-team-management.md)에서 밝힌 일정입니다(2027-01-02 확인, 직접 시험하지는 않음).

- **2027-01-15 00:00 UTC 부터 키 값은 한 번만 보입니다.** 키를 만들거나 교체할 때뿐입니다. 대시보드는 기존 키의 값도 더 이상 보여 주지 않으므로, 필요한 값은 그 전에 저장해 두세요.
- **2027-02-01 00:00 UTC 부터 Team Management API 와 service key 가 동작하지 않습니다.** `admin-api.exa.ai` 를 부르는 코드는 Admin API 로 옮겨야 합니다. 기존 일반 API 키는 계속 동작합니다.

이 저장소에는 옛 API 를 부르는 코드가 없습니다.

### 실제 데이터를 보내기 전에

Zero Data Retention 이 없으면 Exa 개인정보처리방침상 쿼리 데이터가 모델 학습에 쓰일 수 있고, 요청은 미국에서 처리됩니다. [Data and privacy]({{ '/data-privacy/' | relative_url }}) 에 DPA, 리전, 보존, HIPAA, 인증에 대해 Exa 가 밝힌 내용을 출처와 함께 모았습니다.

</div>

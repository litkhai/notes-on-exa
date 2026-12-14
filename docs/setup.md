---
layout: default
title: Setup
permalink: /setup/
---

# Setup

<div class="lang" data-lang="en" markdown="1">

## English

<div class="warn" markdown="1">
**Status: run 2026-12-14.** The key check below ran as written, from Seoul; the output is pasted under it, trimmed to the fields that matter. Commands are from the Exa docs (read 2026-12-14).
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

### Connect an agent

The hosted MCP server is `https://mcp.exa.ai/mcp`; search and fetch work without a key at a free rate limit, Exa Agent needs a sign-in or a key ([Exa MCP](https://exa.ai/docs/get-started/exa-mcp.md)). For Claude Code the docs give:

```bash
claude plugin install exa@claude-plugins-official
```

The [Integrations]({{ '/integrations/' | relative_url }}) track covers this in depth.

</div>

<div class="lang" data-lang="ko" markdown="1">

## 한국어

<div class="warn" markdown="1">
**상태: 2026-12-14 실행.** 아래 키 확인 명령을 서울에서 적힌 그대로 실행했고, 출력은 필요한 필드만 남겨 아래에 붙였습니다. 명령은 Exa 문서(2026-12-14 확인)에서 옮겼습니다.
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

### 에이전트 연결

호스팅 MCP 서버는 `https://mcp.exa.ai/mcp` 입니다. 검색과 가져오기는 키 없이 무료 속도 제한으로 되고, Exa Agent 는 로그인이나 키가 필요합니다([Exa MCP](https://exa.ai/docs/get-started/exa-mcp.md)). Claude Code 용으로 문서가 안내하는 명령:

```bash
claude plugin install exa@claude-plugins-official
```

자세한 내용은 [Integrations]({{ '/integrations/' | relative_url }}) 트랙에서 다룹니다.

</div>

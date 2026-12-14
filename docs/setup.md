---
layout: default
title: Setup
permalink: /setup/
---

# Setup

<div class="lang" data-lang="en" markdown="1">

## English

<div class="warn" markdown="1">
**Status: planned, not run.** Commands below are quoted from the Exa docs (read 2026-12-14). They move to *run* once executed here, with output pasted.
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

Each lab directory gets its own `.venv`; labs run with `<lab>/.venv/bin/python`.

### Check the key

The smallest request that proves the key works is one `lite` search with no contents. At the documented rate that is $4 per 1,000 requests, so a check costs $0.004 ([Pricing](https://exa.ai/docs/admin/pricing.md)).

```bash
curl -s -X POST "https://api.exa.ai/search" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $EXA_API_KEY" \
  -d '{"query": "Exa search API", "type": "lite", "numResults": 1}'
```

The response carries `costDollars`, which the labs record next to every claim about cost.

### Free credits

The pricing page says the Starter plan gives $10 in credits at sign-up, reset to $10 on the first of each month, with no payment method required. Every lab in this repository is sized to fit inside that unless its page says otherwise.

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
**상태: 계획, 미실행.** 아래 명령은 Exa 문서(2026-12-14 확인)에서 옮겼습니다. 여기서 실행하고 출력을 붙인 뒤에 *실행됨* 으로 바뀝니다.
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

실습 디렉터리마다 자체 `.venv` 를 두고 `<lab>/.venv/bin/python` 으로 실행합니다.

### 키 확인

키가 동작하는지 보여 주는 가장 작은 요청은 본문 없이 `lite` 검색 한 번입니다. 문서상 요금은 1,000건당 $4 이므로 확인 한 번에 $0.004 입니다([Pricing](https://exa.ai/docs/admin/pricing.md)).

```bash
curl -s -X POST "https://api.exa.ai/search" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $EXA_API_KEY" \
  -d '{"query": "Exa search API", "type": "lite", "numResults": 1}'
```

응답에 `costDollars` 가 들어 있고, 실습은 비용에 관한 모든 주장 옆에 이 값을 기록합니다.

### 무료 크레딧

요금 페이지에 따르면 Starter 플랜은 가입 시 $10 크레딧을 주고 매월 1일에 $10 으로 다시 채우며, 결제 수단이 필요 없습니다. 이 저장소의 실습은 페이지에 따로 적지 않는 한 그 안에서 끝나도록 잡습니다.

### 에이전트 연결

호스팅 MCP 서버는 `https://mcp.exa.ai/mcp` 입니다. 검색과 가져오기는 키 없이 무료 속도 제한으로 되고, Exa Agent 는 로그인이나 키가 필요합니다([Exa MCP](https://exa.ai/docs/get-started/exa-mcp.md)). Claude Code 용으로 문서가 안내하는 명령:

```bash
claude plugin install exa@claude-plugins-official
```

자세한 내용은 [Integrations]({{ '/integrations/' | relative_url }}) 트랙에서 다룹니다.

</div>

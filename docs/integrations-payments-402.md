---
layout: default
title: "16 Paying per request: the 402 challenge"
permalink: /integrations/payments-402/
---

# 16 Paying per request: the 402 challenge

<div class="lang" data-lang="en" markdown="1">

## English

<div class="warn" markdown="1">
**Status: Run 2026-12-20**

- Part of the [Integrations]({{ '/integrations/' | relative_url }}) track.
- Exa doc: [x402](https://exa.ai/docs/integrations/payments/x402/quickstart.md), [MPP](https://exa.ai/docs/integrations/payments/mpp/quickstart.md), [World AgentKit](https://exa.ai/docs/integrations/payments/x402/agentkit.md)
- Code: [`integrations/labs.py`](https://github.com/litkhai/notes-on-exa/blob/main/integrations/labs.py)
- Result file: [`integrations/results/16-payments-402.json`](https://github.com/litkhai/notes-on-exa/blob/main/integrations/results/16-payments-402.json)
</div>

### What was run

A `POST /search` and a `POST /contents` with no API key and no payment header, to record the payment challenge Exa returns. Nothing was paid: a paid request needs a funded wallet, which is for the user to set up.

### Results

Run 2026-12-20, $0. Both requests returned **402** with tag `X402_PAYMENT_REQUIRED` and an error that names the two ways in: send an API key, or pay with the x402 or MPP challenge in the response.

- **x402.** The `payment-required` header is base64 JSON, x402 version 2, with seven `exact` offers: USDC on Base (three: `legacy` 60 s, `base-usdc-circle` 3,600 s, `base-usdc-gateway` 604,900 s), Solana (60 s), World Chain (gateway) and Arc (gateway and circle). The amount is 7000 for `/search` and 1000 for `/contents`, USDC with 6 decimals: $0.007 and $0.001, the same as the key price.
- **MPP.** `WWW-Authenticate: Payment ... method="tempo", intent="charge"`, whose request decodes to the amount, a currency contract, chain ID 4217, `feePayer: true` and `supportedModes: pull`.
- **Extensions.** `bazaar` describes the endpoint for discovery, with an example body and a JSON schema (`numResults` 1–10, `type` auto, lite, deep-lite or deep). `agentkit` asks the agent to prove it is backed by a human with a World ID signature on World Chain, in a `free-trial` mode of 100 uses.

### Screens

<figure class="shot"><img src="{{ '/assets/shots/detail-payments-402.png' | relative_url }}" alt="402 challenge: terminal rendering of the result file, the seven x402 offers and the MPP header for /search and /contents"><figcaption>Drawn by <code>scripts/render-detail-shots.py</code> from <code>integrations/results/16-payments-402.json</code>; numbers unchanged.</figcaption></figure>

[← All integration labs]({{ '/integrations/' | relative_url }})

</div>

<div class="lang" data-lang="ko" markdown="1">

## 한국어

<div class="warn" markdown="1">
**상태: 실행 2026-12-20**

- [Integrations]({{ '/integrations/' | relative_url }}) 트랙의 한 실습입니다.
- Exa 문서: [x402](https://exa.ai/docs/integrations/payments/x402/quickstart.md), [MPP](https://exa.ai/docs/integrations/payments/mpp/quickstart.md), [World AgentKit](https://exa.ai/docs/integrations/payments/x402/agentkit.md)
- 코드: [`integrations/labs.py`](https://github.com/litkhai/notes-on-exa/blob/main/integrations/labs.py)
- 결과 파일: [`integrations/results/16-payments-402.json`](https://github.com/litkhai/notes-on-exa/blob/main/integrations/results/16-payments-402.json)
</div>

### 무엇을 돌렸나

API 키도 결제 헤더도 없이 `POST /search` 와 `POST /contents` 를 보내 Exa 가 돌려주는 결제 요구를 기록했습니다. 결제는 하지 않았습니다. 유료 요청에는 자금이 든 지갑이 필요하고, 그건 사용자가 할 일입니다.

### 결과

2026-12-20 실행, $0. 두 요청 모두 **402**, 태그 `X402_PAYMENT_REQUIRED`, 그리고 두 방법을 알려주는 오류를 돌려줬습니다. API 키를 보내거나, 응답에 담긴 x402 또는 MPP 결제 요구로 결제하라는 것입니다.

- **x402.** `payment-required` 헤더는 base64 JSON, x402 버전 2 이고, `exact` 제안이 7개입니다. Base 의 USDC 3개(`legacy` 60초, `base-usdc-circle` 3,600초, `base-usdc-gateway` 604,900초), Solana(60초), World Chain(게이트웨이), Arc(게이트웨이와 circle). 금액은 `/search` 7000, `/contents` 1000 으로, 소수점 6자리 USDC 라 $0.007 와 $0.001, 키로 낼 때와 같습니다.
- **MPP.** `WWW-Authenticate: Payment ... method="tempo", intent="charge"`. 요청을 풀면 금액, 통화 컨트랙트, 체인 ID 4217, `feePayer: true`, `supportedModes: pull` 입니다.
- **확장.** `bazaar` 는 검색 노출용으로 엔드포인트를 설명하며 예시 본문과 JSON 스키마(`numResults` 1–10, `type` 은 auto, lite, deep-lite, deep)를 담습니다. `agentkit` 은 에이전트 뒤에 사람이 있음을 World Chain 의 World ID 서명으로 증명하라고 요구하며, 100회 `free-trial` 모드입니다.

### 화면

<figure class="shot"><img src="{{ '/assets/shots/detail-payments-402.png' | relative_url }}" alt="402 응답: 결과 파일을 그린 터미널 화면, /search 와 /contents 각각의 x402 제안 7개와 MPP 헤더"><figcaption><code>scripts/render-detail-shots.py</code> 가 <code>integrations/results/16-payments-402.json</code> 에서 그린 화면. 숫자는 그대로입니다.</figcaption></figure>

[← 연동 실습 전체]({{ '/integrations/' | relative_url }})

</div>

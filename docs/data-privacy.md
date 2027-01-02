---
layout: default
title: Data and privacy
permalink: /data-privacy/
---

# Data and privacy

<div class="lang" data-lang="en" markdown="1">

## English

<div class="warn" markdown="1">
**Status: read 2026-12-20; rows on hosting, sign-in and cloud marketplaces added 2027-01-02**

- What Exa publishes about the DPA, regions, retention, training on customer data, HIPAA and certifications. All read from Exa's own public pages on 2026-12-20, with a link on each row. Where the pages don't say, the row says *not stated*.
- Two free requests checked the region rules with this site's US Starter team; no other API calls ([#63](https://github.com/litkhai/notes-on-exa/issues/63)).
- This is what Exa states, not legal advice and not a judgement on whether it meets any regulation. The contracts (MSA, DPA, ZDR Addendum) and the SOC 2 report sit behind the Trust Center or a paid plan and were not read.
</div>

### The questions a security review asks

| Question | What Exa states | Source |
|---|---|---|
| Is there a DPA? | Yes. The Growth plan includes Exa's standard MSA, Data Processing Addendum, ZDR Addendum and Terms of Service, emailed after payment; Enterprise can have a custom MSA and DPA. The DPA is also listed in the Trust Center | [FAQs](https://exa.ai/docs/admin/faqs.md), [Pricing FAQ](https://exa.ai/pricing) |
| Which plans? | Starter: not stated. Growth: standard DPA. Enterprise: custom | [FAQs](https://exa.ai/docs/admin/faqs.md) |
| Sub-processors | Cloud infrastructure, and model providers for features such as Answer and summaries. The current list *may be requested* in the Trust Center, not published | [Pricing FAQ](https://exa.ai/pricing) |
| Is customer data used for training? | **Without ZDR, yes**: the privacy policy (updated 2026-06-29) says query data is used to improve products *including by training and fine-tuning models*, and the terms grant Exa a licence to use inputs and outputs *to provide, develop and improve* its services. **With ZDR, no**: the pricing FAQ says *Exa does not use your data for training* | [Privacy policy](https://exa.ai/privacy-policy), [Terms (PDF)](https://exa.ai/assets/Exa_Labs_Terms_of_Service.pdf), [Pricing FAQ](https://exa.ai/pricing) |
| What is retained? | Without ZDR: not stated (no period given). With ZDR: only the metadata needed to run and bill the service, plus standard connection information for security and abuse prevention | [Pricing FAQ](https://exa.ai/pricing) |
| Zero Data Retention | Growth and Enterprise, enabled per team. Search, Contents, Agent and Answer: available. Websets: not supported. On ZDR Agent runs `previousRunId` is unavailable and `dataSources` take only ZDR-eligible partners | [Zero Data Retention](https://exa.ai/docs/admin/security/zero-data-retention.md) |
| Where are requests processed? | By default in the US (this team's responses carried `x-exa-processing-region: us`). EU Data Residency sends requests to `https://api.eu.exa.ai`; queries, results, page contents and run data are processed and stored in the EU. Account and identity metadata and aggregated metrics may stay outside the EU | [EU Data Residency](https://exa.ai/docs/admin/security/eu-data-residency.md) |
| What does the EU endpoint cover? | Search (`auto` and `lite`), Contents, Agent and Decisions. EU teams run with ZDR. Not on EU: Exa Connect `dataSources`, `previousRunId`, contact enrichment (`email`/`phone` formats), the Responses API; Websets and Answer are not listed | [EU Data Residency](https://exa.ai/docs/admin/security/eu-data-residency.md) |
| Can a team move to the EU? | No. Sales creates a separate EU team; a team's region is fixed at creation and keys from other teams don't work there | [EU Data Residency](https://exa.ai/docs/admin/security/eu-data-residency.md) |
| Other regions (Korea, Japan …) | Not stated. Only `api.eu.exa.ai` exists: of `api.{us,kr,ko,jp,ja,ap,apac,asia,sg,au,in,uk,ca,de}.exa.ai`, none resolves in DNS, while the EU host does (checked 2026-12-20). The docs' index and search name no other regional host | [EU Data Residency](https://exa.ai/docs/admin/security/eu-data-residency.md) |
| HIPAA | Enterprise only, after Exa enables it, with a BAA through sales. Per request: `"compliance": "hipaa"` on `/search` and `/contents` only. Cached retrieval only: `lite` (or legacy `fast`/`instant`), text or highlights, no summary, no live fetch. Includes ZDR for those requests | [HIPAA](https://exa.ai/docs/admin/security/hipaa.md) |
| Certifications | SOC 2 Type II; the reports are in the Trust Center. No others stated (ISO 27001, GDPR certification: not stated) | [Security overview](https://exa.ai/docs/admin/security/overview.md), [Trust Center](https://trust.exa.ai) |
| Can it run in our own cloud? | Not stated. No mention of VPC, PrivateLink, on-premises or self-hosted deployment in Exa's full docs, pricing page or enterprise page (searched 2027-01-02). What they describe is a hosted API | [Full docs](https://exa.ai/docs/llms-full.txt), [Enterprise](https://exa.ai/enterprise) |
| Dashboard and MCP sign-in | SSO and SCIM for the dashboard: Enterprise. Enterprise Managed Auth lets members reach the Exa MCP server without an Exa sign-in or a shared key, through Okta Cross App Access or an assertion from ChatGPT or Claude (read 2027-01-02) | [Pricing](https://exa.ai/pricing), [Managed Auth](https://exa.ai/docs/admin/mcp-enterprise-managed-auth.md) |
| Can it be bought through a cloud provider? | AWS Marketplace lists the Exa Search API, paid in Exa credits (1 credit = $1) under a contract. On Google Cloud, Exa Agent is in the Gemini Enterprise Agent Marketplace, and Grounding with Exa was in private preview when announced on 2026-04-28. Requests still go to Exa's hosted API: buying this way is billing, not hosting (our reading; read 2027-01-02) | [AWS Marketplace](https://aws.amazon.com/marketplace/pp/prodview-qwnuhblljqu72), [Google partnership](https://exa.ai/blog/exa-google-cloud) |
| Personal data in queries | The privacy policy asks customers not to put personal information in queries and says Exa does not actively monitor query data for it. When a product sends requests for its own users, send an opaque, hashed `userIdentifier`, never an email or name | [Privacy policy](https://exa.ai/privacy-policy), [Content policy](https://exa.ai/docs/reference/content-policy.md) |
| Exa Connect partners | ZDR-eligible: Fiber.ai, Baselayer, Macrobond, Jinko. Not eligible: Similarweb, Polymarket, Affiliate.com, Particle, Financial Datasets. What a partner receives, and under whose terms: not stated | [Exa Connect](https://exa.ai/docs/agent/connect/overview.md) |
| Blocked countries | API access is blocked from sanctioned regions, including Crimea, Cuba, Iran, North Korea, Russia, Syria, Ukraine and Venezuela, sometimes by a Cloudflare page instead of Exa's JSON error | [Security overview](https://exa.ai/docs/admin/security/overview.md) |

### What was checked by request

Two `GET /agent/runs?limit=1` calls with this site's key (a US Starter team), 2026-12-20. Listing runs is free.

| Endpoint | Status | Headers | Body |
|---|---|---|---|
| `api.exa.ai` | 200 | `x-exa-processing-region: us`, `x-exa-region: us-west-2` | The run list |
| `api.eu.exa.ai` | 403 | `x-exa-processing-region: eu`, `x-exa-region: eu-north-1` | `REGION_UNAVAILABLE`: *This team's data is held in the United States region. Use https://api.exa.ai.* |

The EU endpoint refused a US team's key as the docs describe. `x-exa-processing-region` comes back on the default endpoint too, not only on the EU one, so it can be logged for every request. [Integrations 10]({{ '/integrations/' | relative_url }}) saw the HIPAA field's other side: on this Starter team, `"compliance": "hipaa"` returned `403 FEATURE_DISABLED`.

### Gaps in what Exa publishes

- The terms PDF links the DPA as *available at [LINK]* (page 4): a placeholder, not a link. Its text carries no date; the file's metadata says it was created on 2025-03-05.
- The pricing FAQ's *What does Exa retain, and for how long?* answers only for ZDR teams, and the privacy policy (17 sections) has none on retention.
- So no retention period is stated for teams without ZDR.
- The sub-processor list is on request, not public.
- Which region serves Websets and Answer for EU customers is not stated.

### What this site's demos keep

[Exec-change leads]({{ '/demos/exec-change-leads/' | relative_url }}) and [Account enrichment]({{ '/demos/account-enrichment/' | relative_url }}) look for changes among company executives. Their results keep company names, tickers, a canonical role, dates and only the domain of each source. No people's names, no page text, and no news URLs, whose slugs often carry the executive's name. The queries still go to Exa, so on a team without ZDR the privacy policy above applies to them.

</div>

<div class="lang" data-lang="ko" markdown="1">

## 한국어

<div class="warn" markdown="1">
**상태: 2026-12-20 확인. 실행 위치, 로그인, 클라우드 마켓플레이스 행은 2027-01-02 추가**

- DPA, 리전, 보존, 고객 데이터 학습, HIPAA, 인증에 대해 Exa 가 공개한 내용. 모두 2026-12-20 에 Exa 공개 페이지에서 읽었고 행마다 링크가 있습니다. 페이지에 없는 내용은 *명시 없음* 으로 적었습니다.
- 이 사이트의 미국 Starter 팀으로 무료 요청 두 번을 보내 리전 규칙을 확인했습니다. 그 밖의 API 호출은 없습니다([#63](https://github.com/litkhai/notes-on-exa/issues/63)).
- Exa 가 밝힌 내용을 옮긴 것이며, 법률 조언도 아니고 어떤 규제를 충족하는지에 대한 판단도 아닙니다. 계약서(MSA, DPA, ZDR Addendum)와 SOC 2 보고서는 Trust Center 나 유료 플랜 뒤에 있어 읽지 않았습니다.
</div>

### 보안 검토에서 묻는 질문

| 질문 | Exa 가 밝힌 내용 | 출처 |
|---|---|---|
| DPA 가 있나 | 있음. Growth 플랜은 Exa 표준 MSA, Data Processing Addendum, ZDR Addendum, 이용약관을 포함하고 결제 뒤 이메일로 보냄. Enterprise 는 맞춤 MSA 와 DPA 가능. Trust Center 에도 DPA 가 있음 | [FAQs](https://exa.ai/docs/admin/faqs.md), [가격 FAQ](https://exa.ai/pricing) |
| 어느 플랜 | Starter: 명시 없음. Growth: 표준 DPA. Enterprise: 맞춤 | [FAQs](https://exa.ai/docs/admin/faqs.md) |
| 하위 처리자 | 클라우드 인프라, 그리고 Answer 와 요약 같은 기능의 모델 제공자. 현재 목록은 Trust Center 에서 *요청할 수 있음*, 공개되지 않음 | [가격 FAQ](https://exa.ai/pricing) |
| 고객 데이터로 학습하나 | **ZDR 없이는 함**: 개인정보처리방침(2026-06-29 개정)은 쿼리 데이터를 *모델 학습과 미세조정을 포함해* 제품 개선에 쓴다고 하고, 이용약관은 입력과 출력을 *서비스 제공, 개발, 개선*에 쓸 라이선스를 Exa 에 줌. **ZDR 이면 안 함**: 가격 FAQ 는 *Exa does not use your data for training* 이라고 함 | [개인정보처리방침](https://exa.ai/privacy-policy), [이용약관(PDF)](https://exa.ai/assets/Exa_Labs_Terms_of_Service.pdf), [가격 FAQ](https://exa.ai/pricing) |
| 무엇을 보존하나 | ZDR 없이: 명시 없음(기간 없음). ZDR: 서비스 운영과 과금에 필요한 메타데이터, 그리고 보안과 남용 방지를 위한 표준 접속 정보만 | [가격 FAQ](https://exa.ai/pricing) |
| Zero Data Retention | Growth 와 Enterprise, 팀 단위로 켬. Search, Contents, Agent, Answer: 가능. Websets: 미지원. ZDR Agent 실행에서는 `previousRunId` 를 못 쓰고 `dataSources` 는 ZDR 대상 파트너만 | [Zero Data Retention](https://exa.ai/docs/admin/security/zero-data-retention.md) |
| 요청은 어디서 처리되나 | 기본은 미국(이 팀의 응답에 `x-exa-processing-region: us`). EU Data Residency 는 요청을 `https://api.eu.exa.ai` 로 보내고, 쿼리, 결과, 페이지 내용, 실행 데이터를 EU 에서 처리하고 저장함. 계정과 신원 메타데이터, 집계 지표는 EU 밖에 남을 수 있음 | [EU Data Residency](https://exa.ai/docs/admin/security/eu-data-residency.md) |
| EU 엔드포인트가 다루는 것 | Search(`auto`, `lite`), Contents, Agent, Decisions. EU 팀은 ZDR 로 동작. EU 에서 안 되는 것: Exa Connect `dataSources`, `previousRunId`, 연락처 보강(`email`/`phone` 형식), Responses API. Websets 와 Answer 는 목록에 없음 | [EU Data Residency](https://exa.ai/docs/admin/security/eu-data-residency.md) |
| 팀을 EU 로 옮길 수 있나 | 없음. 영업팀이 별도 EU 팀을 만들고, 팀의 리전은 만들 때 정해져 바뀌지 않으며 다른 팀의 키는 거기서 동작하지 않음 | [EU Data Residency](https://exa.ai/docs/admin/security/eu-data-residency.md) |
| 다른 리전(한국, 일본 …) | 명시 없음. `api.eu.exa.ai` 만 있음: `api.{us,kr,ko,jp,ja,ap,apac,asia,sg,au,in,uk,ca,de}.exa.ai` 는 하나도 DNS 에서 조회되지 않고, EU 호스트는 조회됨(2026-12-20 확인). 문서 색인과 검색에도 다른 리전 호스트는 없음 | [EU Data Residency](https://exa.ai/docs/admin/security/eu-data-residency.md) |
| HIPAA | Enterprise 전용, Exa 가 켜 준 뒤, BAA 는 영업팀을 통해. 요청마다 `"compliance": "hipaa"`, `/search` 와 `/contents` 에서만. 캐시 조회만: `lite`(또는 레거시 `fast`/`instant`), text 나 highlights, 요약 없음, 실시간 가져오기 없음. 그 요청에는 ZDR 포함 | [HIPAA](https://exa.ai/docs/admin/security/hipaa.md) |
| 인증 | SOC 2 Type II, 보고서는 Trust Center 에. 다른 인증은 명시 없음(ISO 27001, GDPR 인증: 명시 없음) | [보안 개요](https://exa.ai/docs/admin/security/overview.md), [Trust Center](https://trust.exa.ai) |
| 우리 클라우드 안에서 돌릴 수 있나 | 명시 없음. Exa 문서 전체, 가격 페이지, Enterprise 페이지 어디에도 VPC, PrivateLink, 온프레미스, 자체 설치에 대한 언급이 없음(2027-01-02 검색). 설명하는 것은 Exa 가 운영하는 API | [문서 전체](https://exa.ai/docs/llms-full.txt), [Enterprise](https://exa.ai/enterprise) |
| 대시보드와 MCP 로그인 | 대시보드 SSO 와 SCIM 은 Enterprise. Enterprise Managed Auth 를 쓰면 구성원이 Exa 로그인이나 공유 키 없이 Exa MCP 서버에 연결. Okta Cross App Access 또는 ChatGPT, Claude 가 발급한 신원 확인을 사용(2027-01-02 확인) | [가격](https://exa.ai/pricing), [Managed Auth](https://exa.ai/docs/admin/mcp-enterprise-managed-auth.md) |
| 클라우드 업체를 통해 살 수 있나 | AWS Marketplace 에 Exa Search API 가 있음. 계약을 맺고 Exa 크레딧(1크레딧 = $1)으로 결제. Google Cloud 에서는 Exa Agent 가 Gemini Enterprise 의 Agent Marketplace 에 있고, Grounding with Exa 는 2026-04-28 발표 때 비공개 프리뷰. 요청은 여전히 Exa 의 API 로 가므로, 결제 방식이 바뀌는 것이지 실행 위치가 바뀌는 것은 아님(우리 해석, 2027-01-02 확인) | [AWS Marketplace](https://aws.amazon.com/marketplace/pp/prodview-qwnuhblljqu72), [Google 파트너십](https://exa.ai/blog/exa-google-cloud) |
| 쿼리 안의 개인정보 | 개인정보처리방침은 쿼리에 개인정보를 넣지 말라고 하고, Exa 가 쿼리 데이터를 적극적으로 살피지 않는다고 함. 제품이 자기 사용자 대신 요청을 보낼 때는 이메일이나 이름이 아닌, 해시한 불투명 `userIdentifier` 를 보낼 것 | [개인정보처리방침](https://exa.ai/privacy-policy), [Content policy](https://exa.ai/docs/reference/content-policy.md) |
| Exa Connect 파트너 | ZDR 대상: Fiber.ai, Baselayer, Macrobond, Jinko. 대상 아님: Similarweb, Polymarket, Affiliate.com, Particle, Financial Datasets. 파트너가 무엇을 받고 누구의 약관을 따르는지: 명시 없음 | [Exa Connect](https://exa.ai/docs/agent/connect/overview.md) |
| 차단 국가 | 제재 지역에서의 API 접근을 막음. 크림, 쿠바, 이란, 북한, 러시아, 시리아, 우크라이나, 베네수엘라 포함. Exa 의 JSON 오류 대신 Cloudflare 페이지가 올 수 있음 | [보안 개요](https://exa.ai/docs/admin/security/overview.md) |

### 요청으로 확인한 것

이 사이트의 키(미국 Starter 팀)로 `GET /agent/runs?limit=1` 두 번, 2026-12-20. 실행 목록 조회는 무료입니다.

| 엔드포인트 | 상태 | 헤더 | 본문 |
|---|---|---|---|
| `api.exa.ai` | 200 | `x-exa-processing-region: us`, `x-exa-region: us-west-2` | 실행 목록 |
| `api.eu.exa.ai` | 403 | `x-exa-processing-region: eu`, `x-exa-region: eu-north-1` | `REGION_UNAVAILABLE`: *This team's data is held in the United States region. Use https://api.exa.ai.* |

EU 엔드포인트는 문서대로 미국 팀의 키를 거부했습니다. `x-exa-processing-region` 은 EU 엔드포인트뿐 아니라 기본 엔드포인트에서도 오므로, 모든 요청에 대해 기록할 수 있습니다. [Integrations 10]({{ '/integrations/' | relative_url }}) 에서는 HIPAA 필드의 반대쪽을 봤습니다. 이 Starter 팀에서 `"compliance": "hipaa"` 는 `403 FEATURE_DISABLED` 였습니다.

### Exa 공개 자료의 빈틈

- 이용약관 PDF 는 DPA 를 *available at [LINK]*(4쪽)로 적어 둡니다. 링크가 아니라 자리표시자입니다. 본문에 날짜가 없고, 파일 메타데이터상 생성일은 2025-03-05 입니다.
- 가격 FAQ 의 *What does Exa retain, and for how long?* 은 ZDR 팀만 답하고, 개인정보처리방침(섹션 17개)에는 보존 섹션이 없습니다.
- 그래서 ZDR 이 없는 팀의 보존 기간은 적혀 있지 않습니다.
- 하위 처리자 목록은 요청해야 받을 수 있고 공개되지 않습니다.
- EU 고객의 Websets 와 Answer 를 어느 리전이 처리하는지는 적혀 있지 않습니다.

### 이 사이트의 데모가 남기는 것

[Exec-change leads]({{ '/demos/exec-change-leads/' | relative_url }}) 와 [Account enrichment]({{ '/demos/account-enrichment/' | relative_url }}) 는 회사 임원의 변동을 찾습니다. 결과에는 회사 이름, 티커, 표준 직책, 날짜, 출처의 도메인만 남깁니다. 사람 이름, 페이지 본문, 뉴스 URL(주소에 임원 이름이 들어가는 경우가 많음)은 남기지 않습니다. 쿼리 자체는 Exa 로 가므로, ZDR 이 없는 팀이면 위의 개인정보처리방침이 그 쿼리에 적용됩니다.

</div>

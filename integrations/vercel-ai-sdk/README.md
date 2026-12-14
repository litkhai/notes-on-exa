# Integrations 04: AI SDK on Vercel

## English

A Vercel function, `api/search.mjs`, that answers `GET /api/search?q=…` with `claude-opus-5-5` and Exa's `webSearch()` tool from `@exalabs/ai-sdk`. It answers only with the header `x-lab-token` equal to `LAB_TOKEN`. Results and how it ran: [exa.litkhai.dev/integrations/](https://exa.litkhai.dev/integrations/).

The deployment holds a live Exa key and Anthropic key, so it is meant to exist only while the lab runs:

```bash
npm install && node local.mjs "your question"     # local check, reads ../../.env
vercel deploy --prod -e EXA_API_KEY=… -e ANTHROPIC_API_KEY=… -e LAB_TOKEN=…   # from a copy of this folder
LAB04_URL=https://<project>.vercel.app LAB04_TOKEN=… python3 integrations/labs.py 04
vercel project rm <project> --confirm-name <project>
```

## 한국어

`GET /api/search?q=…` 에 `claude-opus-5-5` 와 `@exalabs/ai-sdk` 의 Exa `webSearch()` 도구로 답하는 Vercel 함수 `api/search.mjs` 입니다. `x-lab-token` 헤더가 `LAB_TOKEN` 과 같을 때만 답합니다. 결과와 실행 방식: [exa.litkhai.dev/integrations/](https://exa.litkhai.dev/integrations/).

배포에 실제 Exa 키와 Anthropic 키가 들어가므로, 실습을 돌리는 동안만 두고 바로 지웁니다:

```bash
npm install && node local.mjs "질문"     # 로컬 확인, ../../.env 를 읽음
vercel deploy --prod -e EXA_API_KEY=… -e ANTHROPIC_API_KEY=… -e LAB_TOKEN=…   # 이 폴더의 사본에서
LAB04_URL=https://<project>.vercel.app LAB04_TOKEN=… python3 integrations/labs.py 04
vercel project rm <project> --confirm-name <project>
```

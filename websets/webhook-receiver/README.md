# Websets 06: webhook receiver

## English

A Vercel function, `api/hook.mjs`, that checks the `Exa-Signature` header on a webhook delivery: HMAC SHA256 over `t.` plus the raw body, keyed with the webhook's secret, as [Verifying signatures](https://exa.ai/docs/websets/api/webhooks/verifying-signatures.md) describes (read 2026-12-15). It answers 200 or 400 with its verdict as JSON, and Exa stores that response in the webhook's attempts. `WEBHOOK_SECRET` may hold several secrets separated by commas, one per webhook or monitor, and each delivery is also logged as one `exa-delivery {…}` line, because Monitors keep no attempt history (Contents 06 reads it with `vercel logs`). Results: [exa.litkhai.dev/websets/](https://exa.litkhai.dev/websets/).

The secret only exists in the webhook's creation response, so the order is: create the webhook (`websets/labs.py 06`, first run), deploy this folder with `WEBHOOK_SECRET` from the state file, run `06` again, then delete the project with `vercel project rm <project> --confirm-name <project>`.

## 한국어

웹훅 전달의 `Exa-Signature` 헤더를 검사하는 Vercel 함수 `api/hook.mjs` 입니다. [Verifying signatures](https://exa.ai/docs/websets/api/webhooks/verifying-signatures.md)(2026-12-15 확인)대로 `t.` 와 원본 본문을 웹훅 secret 으로 HMAC SHA256 합니다. 판정을 JSON 으로 담아 200 이나 400 으로 답하고, Exa 는 그 응답을 웹훅의 전달 시도 기록에 저장합니다. `WEBHOOK_SECRET` 에는 웹훅이나 모니터마다 하나씩 쉼표로 여러 secret 을 둘 수 있고, Monitors 는 전달 기록을 남기지 않으므로 전달마다 `exa-delivery {…}` 한 줄을 로그로 남깁니다(Contents 06 이 `vercel logs` 로 읽음). 결과: [exa.litkhai.dev/websets/](https://exa.litkhai.dev/websets/).

secret 은 웹훅 생성 응답에만 나오므로 순서는 이렇습니다: 웹훅 만들기(`websets/labs.py 06` 첫 실행), state 파일의 `WEBHOOK_SECRET` 으로 이 폴더 배포, `06` 다시 실행, `vercel project rm <project> --confirm-name <project>` 로 프로젝트 삭제.

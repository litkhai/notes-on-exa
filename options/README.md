# Options

## English

Every request option of the Exa API, one page per product, each measured by changing that option alone. Status: **spec listed 2026-12-24; all six products measured 2026-12-19, highlight options re-checked 2026-12-24** (Search 199 calls, $1.356; Contents 67 calls, $0.160; Answer 39 calls, $0.170; Agent 15 runs, $0.757; Websets 160 calls, $0.890; Monitors 17 runs, $0.112). Run: `python3 options/labs.py search baseline`, then the other groups (see its docstring); `python3 options/contents_labs.py` for Contents, `python3 options/answer_labs.py baseline` then its groups for Answer, `python3 options/agent_labs.py baseline` then its groups for Agent, `python3 options/websets_labs.py baseline` and `python3 options/monitors_labs.py baseline` then their groups and `cleanup` for Websets and Monitors.

The pages, how to read them and the method are on the site: [exa.litkhai.dev/options/](https://exa.litkhai.dev/options/).

- `inventory.py` reads the OpenAPI spec (`https://exa.ai/docs/exa-spec.json`) and writes `inventory.json`: every request-body option per endpoint, with type, default, allowed values, limits, whether it is required, and the spec's lifecycle (`beta`, `legacy`, `deprecated`). Descriptions are not copied. `--check` compares the live spec with the saved list; `scripts/drift.py` runs it weekly.
- `render.py` writes the tables of `inventory.json` into `docs/options*.md`, between `<!-- options:begin … -->` markers; the rest of each page is written by hand. `--check` fails when a page and the inventory differ; `scripts/check-docs.py` runs it.
- `results/<product>-<option>.json` will hold the measurements. A result lists what it measured under `"measured"` as `{"endpoint": "/search", "option": "type"}`, and the page's status turns into a link.

Run from the repository root, standard library only, no API key: `python3 options/inventory.py` then `python3 options/render.py`.

## 한국어

Exa API 의 요청 옵션 전부를 제품마다 한 페이지로 정리하고, 옵션 하나씩만 바꿔 실측합니다. 상태: **2026-12-24 에 spec 정리, 여섯 제품 모두 2026-12-19 에 실측, 하이라이트 옵션은 2026-12-24 재확인**(Search 199회 $1.356, Contents 67회 $0.160, Answer 39회 $0.170, Agent 15회 $0.757, Websets 160회 $0.890, Monitors 17회 $0.112). 실행: `python3 options/labs.py search baseline` 다음 나머지 그룹(docstring 참고), Contents 는 `python3 options/contents_labs.py`, Answer 는 `python3 options/answer_labs.py baseline` 다음 그룹들, Agent 는 `python3 options/agent_labs.py baseline` 다음 그룹들, Websets 와 Monitors 는 `python3 options/websets_labs.py baseline`, `python3 options/monitors_labs.py baseline` 다음 그룹들과 `cleanup`.

페이지, 읽는 법, 측정 방법은 사이트에 있습니다: [exa.litkhai.dev/options/](https://exa.litkhai.dev/options/).

- `inventory.py` 는 OpenAPI spec(`https://exa.ai/docs/exa-spec.json`)을 읽어 `inventory.json` 을 씁니다. 엔드포인트마다 요청 본문의 옵션 전부와 타입, 기본값, 허용 값, 범위, 필수 여부, spec 이 붙인 단계(`beta`, `legacy`, `deprecated`). 설명 문구는 옮기지 않습니다. `--check` 는 지금 spec 과 저장된 목록을 비교하며, `scripts/drift.py` 가 매주 돌립니다.
- `render.py` 는 `inventory.json` 의 표를 `docs/options*.md` 의 `<!-- options:begin … -->` 표지 사이에 씁니다. 나머지는 손으로 씁니다. `--check` 는 페이지와 목록이 다르면 실패하며, `scripts/check-docs.py` 가 돌립니다.
- `results/<product>-<option>.json` 에 실측 결과가 들어갑니다. 결과 파일이 `"measured"` 아래 `{"endpoint": "/search", "option": "type"}` 처럼 잰 옵션을 적으면 페이지의 상태가 링크로 바뀝니다.

저장소 루트에서 실행, 표준 라이브러리만, API 키 불필요: `python3 options/inventory.py` 다음 `python3 options/render.py`.

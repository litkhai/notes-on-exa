# search-bench reference

## English

[`exa_view.py`](./exa_view.py) derives the Exa-specific figures marked † on the site from the raw records of the Langfuse search benchmark run on 2026-12-13 ([article](https://clickhouse.litkhai.dev/en/articles/langfuse/langfuse-search-engine-bench/), [lab](https://github.com/litkhai/langfuse-hols/tree/main/labs/v4/search-bench)).

The raw records (`results/raw/*.jsonl` in the lab) are gitignored there and are not redistributed here: they hold page excerpts copied from third-party sites. With a copy of them:

```bash
python3 -I reference/search-bench/exa_view.py <path to results/raw>
```

## 한국어

[`exa_view.py`](./exa_view.py)는 2026-12-13 Langfuse 검색 벤치마크 실행 원자료에서 사이트에 † 로 표시한 Exa 관련 수치를 뽑습니다([글](https://clickhouse.litkhai.dev/articles/langfuse/langfuse-search-engine-bench/), [실습](https://github.com/litkhai/langfuse-hols/tree/main/labs/v4/search-bench)).

원자료(실습의 `results/raw/*.jsonl`)는 그 저장소에서 gitignore 대상이고 여기서도 재배포하지 않습니다. 제3자 사이트에서 옮긴 페이지 발췌가 들어 있기 때문입니다. 사본이 있다면:

```bash
python3 -I reference/search-bench/exa_view.py <results/raw 경로>
```

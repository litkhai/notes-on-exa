"""Claude with Exa as a client tool: the loop used by Integrations 02 and Agent 05.

Claude runs through the Anthropic Python SDK's tool runner (pip install anthropic);
the tool itself calls Exa through exa_lab, so every search is costed in results/ledger.csv.
Model prices are from the claude-api skill's model table (cached 2026-11-03), used to turn
the response's usage into dollars; they are not read from the API.

Exa 를 클라이언트 도구로 쓰는 Claude 루프(Integrations 02, Agent 05 공용). Claude 는 Anthropic
Python SDK 의 tool runner, 도구는 exa_lab 으로 Exa 를 불러 검색마다 장부에 남긴다.
모델 가격은 claude-api 스킬의 모델 표(2026-11-03 캐시)에서 옮긴 값이다.
"""
from __future__ import annotations

import json
import time

import anthropic
from anthropic import beta_tool

from exa_lab import Lab, shape

MODEL = "claude-opus-5-5"
PRICE_PER_MTOK = {"claude-opus-5-5": (4.00, 20.00)}  # input, output


def run(lab: Lab, question: str, system: str | None = None, effort: str = "medium",
        num_results: int = 5) -> dict:
    searches: list[dict] = []

    @beta_tool
    def web_search(query: str) -> str:
        """Search the web with Exa and return the top results with highlights.

        Args:
            query: A natural-language description of the page or fact to find.
        """
        s, r, ms = lab.call("POST", "/search", {"query": query, "type": "auto", "numResults": num_results,
                                                "contents": {"highlights": True}},
                            label=f"tool web_search: {query[:28]}")
        res = (r or {}).get("results") or []
        searches.append({"query": query, "status": s, "client_ms": round(ms),
                         "cost": ((r or {}).get("costDollars") or {}).get("total"),
                         "results": [x["url"] for x in shape(res)]})
        return json.dumps([{"title": x.get("title"), "url": x.get("url"), "publishedDate": x.get("publishedDate"),
                            "highlights": x.get("highlights")} for x in res], ensure_ascii=False)

    client = anthropic.Anthropic()
    kwargs = dict(model=MODEL, max_tokens=16000, tools=[web_search],
                  messages=[{"role": "user", "content": question}],
                  output_config={"effort": effort},
                  # Server-side fallback on refusal, as the SDK guidance recommends for this model.
                  betas=["server-side-fallback-2026-07-01"], fallbacks="default")
    if system:
        kwargs["system"] = system
    t0 = time.time()
    runner = client.beta.messages.tool_runner(**kwargs)
    turns, in_tok, out_tok, last = 0, 0, 0, None
    for message in runner:
        turns += 1
        in_tok += message.usage.input_tokens or 0
        out_tok += message.usage.output_tokens or 0
        last = message
    wall = time.time() - t0
    text = "".join(b.text for b in (last.content if last else []) if getattr(b, "type", "") == "text")
    pin, pout = PRICE_PER_MTOK[MODEL]
    model_cost = in_tok / 1e6 * pin + out_tok / 1e6 * pout
    exa_cost = sum(s["cost"] or 0 for s in searches)
    return {"model": MODEL, "effort": effort, "model_served": getattr(last, "model", None),
            "stop_reason": getattr(last, "stop_reason", None), "turns": turns, "searches": len(searches),
            "search_log": searches, "input_tokens": in_tok, "output_tokens": out_tok,
            "model_cost": round(model_cost, 5), "exa_cost": round(exa_cost, 5),
            "total_cost": round(model_cost + exa_cost, 5), "wall_s": round(wall, 1), "answer": text}

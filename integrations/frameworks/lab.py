"""Integrations 08: LangChain and LlamaIndex Exa wrappers against plain HTTP. Run under one of the
two venvs here: `.venv-langchain/bin/python lab.py langchain` or `.venv-llamaindex/bin/python lab.py
llamaindex`. A spy on requests.post records the body exa-py sent for the wrapper; the same body is
sent again with urllib and the two compared. No LLM is called. Prints one JSON document.
Run through `python3 integrations/labs.py 08`, which loads EXA_API_KEY and keeps the ledger.

Integrations 08: LangChain, LlamaIndex 의 Exa 래퍼 대 일반 HTTP. 여기 venv 둘 중 하나로 돌린다.
requests.post 스파이가 래퍼를 위해 exa-py 가 보낸 본문을 남기고, 같은 본문을 urllib 로 다시 보내
비교한다. LLM 은 부르지 않는다.
"""
import importlib.metadata as md
import json
import os
import sys
import time
import urllib.request
import warnings

import requests

KEY = os.environ["EXA_API_KEY"]
which = sys.argv[1]
sent = []
_post = requests.post


def spy(url, *a, **kw):
    h = {k.lower(): v for k, v in (kw.get("headers") or {}).items()}
    body = kw.get("data") if kw.get("data") is not None else kw.get("json")
    if isinstance(body, (str, bytes)):
        body = json.loads(body)
    sent.append({"url": url, "body": body, "userAgent": h.get("user-agent")})
    return _post(url, *a, **kw)


requests.post = spy
Q = "How does ClickHouse implement lightweight deletes?"
caught = []
with warnings.catch_warnings(record=True) as w:
    warnings.simplefilter("always")
    t0 = time.time()
    if which == "langchain":
        from langchain_exa import ExaSearchRetriever
        docs = ExaSearchRetriever(api_key=KEY, k=3, highlights=True).invoke(Q)
        urls = [d.metadata.get("url") for d in docs]
        shape = {"documents": len(docs), "page_content_chars": [len(d.page_content or "") for d in docs],
                 "metadata_keys": sorted(docs[0].metadata) if docs else []}
        pkgs = ["langchain-exa", "langchain-core", "exa-py"]
        call = "ExaSearchRetriever(k=3, highlights=True).invoke(query)"
    else:
        from llama_index.tools.exa import ExaToolSpec
        docs = ExaToolSpec(api_key=KEY).search_and_retrieve_highlights(Q, num_results=3)
        urls = [(d.metadata or {}).get("url") for d in docs]
        shape = {"documents": len(docs), "text_chars": [len(d.text or "") for d in docs],
                 "metadata_keys": sorted(docs[0].metadata or {}) if docs else []}
        pkgs = ["llama-index-tools-exa", "llama-index-core", "exa-py"]
        call = "ExaToolSpec().search_and_retrieve_highlights(query, num_results=3)"
    ms = round((time.time() - t0) * 1000)
    caught = sorted({f"{x.category.__name__}: {str(x.message)[:160]}" for x in w})

req = sent[0]
t1 = time.time()
r = urllib.request.Request("https://api.exa.ai/search", data=json.dumps(req["body"]).encode(), method="POST",
                           headers={"content-type": "application/json", "x-api-key": KEY})
with urllib.request.urlopen(r, timeout=300) as resp:
    plain = json.loads(resp.read())
pms = round((time.time() - t1) * 1000)
purls = [x.get("url") for x in plain.get("results") or []]
print(json.dumps({"framework": which, "versions": {p: md.version(p) for p in pkgs}, "call": call,
                  "httpCalls": len(sent), "sdkBody": req["body"], "userAgent": req["userAgent"],
                  "wrapper": {"ms": ms, "urls": urls, **shape},
                  "plain": {"ms": pms, "urls": purls, "cost": (plain.get("costDollars") or {}).get("total"),
                            "warnings": plain.get("warnings"), "resolvedSearchType": plain.get("resolvedSearchType")},
                  "sameUrls": urls == purls, "pythonWarnings": caught}))

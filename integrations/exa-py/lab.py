"""Integrations 07: exa-py against plain HTTP. Every SDK call goes through a spy on requests.post
that records the body the SDK actually sent; the same body is then sent with urllib, and the two
responses are compared (URLs, costDollars, characters). Prints one JSON document to stdout.
Run through `python3 integrations/labs.py 07`, which loads EXA_API_KEY and keeps the ledger.

Integrations 07: exa-py 대 일반 HTTP. SDK 호출은 requests.post 스파이를 거쳐 실제로 보낸 본문을
남기고, 같은 본문을 urllib 로 다시 보내 두 응답(URL, costDollars, 글자 수)을 비교한다.
"""
import importlib.metadata as md
import json
import os
import platform
import time
import urllib.request

import requests
from exa_py import Exa

KEY = os.environ["EXA_API_KEY"]
sent = []
_post = requests.post


def spy(url, *a, **kw):
    h = {k.lower(): v for k, v in (kw.get("headers") or {}).items()}
    body = kw.get("data")
    sent.append({"url": url, "body": json.loads(body) if body else None,
                 "headerNames": sorted(h), "userAgent": h.get("user-agent")})
    return _post(url, *a, **kw)


requests.post = spy
exa = Exa(KEY)


def raw(path, body):
    t0 = time.time()
    req = urllib.request.Request("https://api.exa.ai" + path, data=json.dumps(body).encode(), method="POST",
                                 headers={"content-type": "application/json", "x-api-key": KEY})
    with urllib.request.urlopen(req, timeout=300) as r:
        return {"ms": round((time.time() - t0) * 1000), "status": r.status, "json": json.loads(r.read())}


def chars(rs):
    return sum(len(x.get("text") or "") + len("".join(x.get("highlights") or [])) + len(x.get("summary") or "")
               for x in rs or [])


def summ(j):
    return {"cost": (j.get("costDollars") or {}).get("total"), "results": len(j.get("results") or []),
            "urls": [x.get("url") for x in j.get("results") or []], "chars": chars(j.get("results")),
            "answerChars": len(j["answer"]) if isinstance(j.get("answer"), str) else None,
            "citations": len(j.get("citations") or [])}


def as_dict(r):
    """The SDK returns objects; read back the camelCase JSON it parsed from."""
    d = {"results": [], "costDollars": None}
    for x in getattr(r, "results", None) or []:
        d["results"].append({"url": x.url, "text": getattr(x, "text", None),
                             "highlights": getattr(x, "highlights", None), "summary": getattr(x, "summary", None)})
    cd = getattr(r, "cost_dollars", None)
    if cd is not None:
        d["costDollars"] = {"total": getattr(cd, "total", None)}
    if hasattr(r, "answer"):
        d["answer"] = r.answer
        d["citations"] = list(getattr(r, "citations", None) or [])
    return d


Q = "How does ClickHouse implement lightweight deletes?"
CASES = [
    ("search, SDK defaults", lambda: exa.search(Q), "/search"),
    ("search, contents: False", lambda: exa.search(Q, contents=False), "/search"),
    ("search, 5 results + highlights", lambda: exa.search(Q, num_results=5, contents={"highlights": True}), "/search"),
    ("get_contents, text", lambda: exa.get_contents(["https://exa.ai/docs/search/highlights",
                                                     "https://en.wikipedia.org/wiki/Search_engine"], text=True), "/contents"),
    ("answer", lambda: exa.answer("Which Redis version introduced vector sets?"), "/answer"),
]
out = {"exaPy": md.version("exa-py"), "python": platform.python_version(), "cases": []}
for name, call, path in CASES:
    n0 = len(sent)
    t0 = time.time()
    r = call()
    ms = round((time.time() - t0) * 1000)
    req = sent[n0]
    plain = raw(path, req["body"])
    a, b = summ(as_dict(r)), summ(plain["json"])
    out["cases"].append({"name": name, "path": path, "sdkBody": req["body"], "sdkHeaders": req["headerNames"],
                         "userAgent": req["userAgent"], "sdkCalls": len(sent) - n0,
                         "sdk": {"ms": ms, **a}, "plain": {"ms": plain["ms"], "status": plain["status"], **b},
                         "sameUrls": a["urls"] == b["urls"], "sameUrlSet": sorted(a["urls"]) == sorted(b["urls"]),
                         "sdkType": type(r).__name__, "plainKeys": sorted(plain["json"])})
print(json.dumps(out))

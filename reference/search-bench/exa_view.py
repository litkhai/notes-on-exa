"""Exa-arm view of the search-bench raw files. Usage: python3 -I exa_view.py <raw dir>"""
import json, sys, collections, statistics as st
from urllib.parse import urlparse
d = sys.argv[1]
load = lambda f: [json.loads(l) for l in open(f"{d}/{f}")]
def pct(xs, p):
    xs = sorted(xs); return xs[min(len(xs)-1, int(round(p/100*(len(xs)-1))))]
runs, scores = load("v2.jsonl"), load("v2.scores.jsonl")
sc = {s["trace_id"]: s for s in scores}
for arm in ["A1", "B1"]:
    R = [r for r in runs if r["arm"] == arm]
    ev_n = [len(r["evidence"]) for r in R]
    ev_c = [len(e["content"]) for r in R for e in r["evidence"]]
    tot = [sum(len(e["content"]) for e in r["evidence"]) for r in R]
    e2e = [r["e2e_ms"] for r in R]
    print(f"== {arm} runs {len(R)}")
    print(" evidence items/run median", st.median(ev_n), " chars/item median", st.median(ev_c), "p90", pct(ev_c, 90), " chars/run median", st.median(tot))
    print(" e2e p50 %.0f p95 %.0f ms" % (pct(e2e, 50), pct(e2e, 95)))
    print(" searches", dict(collections.Counter(r["searches"] for r in R)), " errors", sum(1 for r in R if r["errors"]))
    by = collections.defaultdict(list)
    for r in R: by[r["bucket"]].append(sc[r["trace_id"]]["judge_correct"])
    print(" accuracy by bucket", {k: round(st.mean(v), 3) for k, v in sorted(by.items())}, {k: len(v)//2 for k,v in sorted(by.items())})
    cv = [sc[r["trace_id"]].get("citation_valid") for r in R if sc[r["trace_id"]].get("citation_valid") is not None]
    print(" citation_valid mean %.3f" % st.mean(cv))
    dom = collections.Counter(urlparse(u).netloc.removeprefix("www.") for r in R for u in r["sources"])
    tot_src = sum(dom.values())
    print(" cited domains", tot_src, [(k, v, round(v/tot_src*100, 1)) for k, v in dom.most_common(8)])
    evdom = collections.Counter(urlparse(e["url"]).netloc.removeprefix("www.") for r in R for e in r["evidence"])
    print(" distinct evidence domains", len(evdom))
    q = collections.defaultdict(list)
    for r in R: q[r["qid"]].append(sc[r["trace_id"]]["judge_correct"])
    miss = sorted(k for k, v in q.items() if st.mean(v) <= 0.5)
    print(" questions missed", len(miss), miss[:20])
# v1: A1 highlights vs A2 text
b = load("bench.jsonl")
for arm in ["A1", "A2"]:
    R = [r for r in b if r["arm"] == arm]
    print(f"== v1 {arm} chars/run median", st.median(sum(len(e["content"]) for e in r["evidence"]) for r in R),
          "e2e p50 %.0f" % pct([r["e2e_ms"] for r in R], 50))

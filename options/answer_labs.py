"""Measure /answer options one at a time (#32).

    python3 options/answer_labs.py baseline      # run first: the reference and its noise
    python3 options/answer_labs.py model text stream system schema location ident limits
    python3 options/answer_labs.py research      # one exa-research call; its price is not published

Every call uses one of three fixed questions (QUESTIONS) and changes one option of the
baseline (model exa). Each group writes options/results/answer-<group>.json with the answer's
length, the cited URLs, their overlap with the baseline's citations, latency and costDollars.
The answer text is never stored. Calls stop when this issue's spend reaches CAP.

고정 질문 세 개로 기준 요청에서 옵션 하나만 바꾼다. 답의 길이와 인용 URL 만 저장하고 답
본문은 저장하지 않는다. 이 이슈(#32)의 지출이 CAP 에 닿으면 멈춘다.
"""
from __future__ import annotations

import json
import os
import re
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from labs import DEL, RESULTS, issue_spent, merge  # noqa: E402
from labs import API, Lab, now  # noqa: E402

CAP = 0.40  # dollars for the Answer options issue (#32), approved 2026-12-19
RESEARCH_MAX = 0.05  # one exa-research call; not repeated if it costs more
QUESTIONS = {
    "fact": "What is the latest stable version of PostgreSQL?",
    "recent": "What did the EU AI Act require of general-purpose AI model providers in 2026?",
    "compare": "How do Exa, Tavily and Brave Search APIs differ for AI agents?",
}
BASE = {"model": "exa"}
HANGUL = re.compile(r"[\uac00-\ud7a3]")


def summarize(resp) -> dict:
    """Sizes and cited URLs, never the answer text. 크기와 인용 URL 만."""
    if not isinstance(resp, dict):
        return {}
    a = resp.get("answer")
    s = a if isinstance(a, str) else json.dumps(a, ensure_ascii=False) if a is not None else ""
    cites = resp.get("citations") or []
    out = {"answer_type": type(a).__name__, "answer_chars": len(s),
           "hangul_share": round(len(HANGUL.findall(s)) / len(s), 2) if s else 0,
           "citations": len(cites), "cited_urls": [c.get("url") for c in cites],
           "citation_text_chars": sum(len(c.get("text") or "") for c in cites),
           "citation_keys": sorted({k for c in cites for k in c}),
           "response_keys": sorted(resp)}
    if isinstance(a, dict):
        out["answer_keys"] = sorted(a)
    return out


def overlap(base: dict | None, cur: dict) -> dict:
    if not base or not cur.get("cited_urls"):
        return {}
    a, b = set(base.get("cited_urls") or []), set(cur["cited_urls"])
    return {"shared_citations": len(a & b), "base_citations": len(a)}


def load_baseline() -> dict:
    f = RESULTS / "answer-baseline.json"
    if not f.exists():
        return {}
    return {r["query"]: r for r in json.loads(f.read_text())["notes"]["rows"] if r.get("value") == "run 1"}


class Group:
    def __init__(self, name: str):
        self.lab = Lab("options", f"answer-{name}")
        self.rows: list[dict] = []
        self.measured: set[tuple[str, str]] = set()
        self.base = load_baseline()

    def check_cap(self):
        if issue_spent("answer") >= CAP:
            self.save()
            sys.exit(f"cap reached: ${issue_spent('answer'):.4f} >= ${CAP:.2f} for #32")

    def run(self, option: str, value, patch: dict, q: str, *, body: dict | None = None,
            expect_error: bool = False, note: str = "") -> dict:
        self.check_cap()
        if body is None:
            body = merge({"query": QUESTIONS[q], **BASE}, patch)
        label = f"{option}={json.dumps(value, ensure_ascii=False)[:40]} [{q}]"
        s, r, ms = self.lab.call("POST", "/answer", body, label=label, expect_error=expect_error)
        row = {"option": option, "value": value, "query": q, "status": s, "client_ms": round(ms),
               "cost": self.lab.calls[-1]["cost"],
               "costDollars": r.get("costDollars") if isinstance(r, dict) else None}
        if s < 400:
            cur = summarize(r)
            row.update(cur, **overlap(self.base.get(q), cur))
        elif isinstance(r, dict):
            row["error"] = {k: str(r.get(k))[:300] for k in ("error", "tag", "message", "code") if k in r}
        if note:
            row["note"] = note
        self.rows.append(row)
        self.measured.add(("/answer", option))
        time.sleep(0.25)
        return row

    def stream(self, q: str):
        """SSE: time to first event, events, total; cost read from the stream. 스트림에서 비용을 읽는다."""
        self.check_cap()
        body = {"query": QUESTIONS[q], **BASE, "stream": True}
        req = urllib.request.Request(API + "/answer", data=json.dumps(body).encode(), method="POST",
                                     headers={"Content-Type": "application/json", "User-Agent": "notes-on-exa-labs",
                                              "x-api-key": os.environ["EXA_API_KEY"]})
        t0, first, events, cost, ctype, status, kinds, chars, cites = time.perf_counter(), None, 0, 0.0, "", 0, set(), 0, 0
        try:
            with urllib.request.urlopen(req, timeout=300) as r:
                status, ctype = r.status, r.headers.get("Content-Type", "")
                for line in r:
                    line = line.decode("utf-8", "replace").strip()
                    if not line.startswith("data:"):
                        continue
                    if first is None:
                        first = (time.perf_counter() - t0) * 1000
                    events += 1
                    try:
                        d = json.loads(line[5:].strip())
                    except json.JSONDecodeError:
                        continue
                    if not isinstance(d, dict):
                        continue
                    kinds |= set(d)
                    for ch in d.get("choices") or []:
                        chars += len(((ch.get("delta") or {}).get("content")) or "")
                    if isinstance(d.get("answer"), str):
                        chars += len(d["answer"])
                    cites += len(d.get("citations") or [])
                    c = d.get("costDollars")
                    if isinstance(c, dict) and isinstance(c.get("total"), (int, float)):
                        cost = float(c["total"])
        except urllib.error.HTTPError as e:
            status = e.code
        ms = (time.perf_counter() - t0) * 1000
        self.lab.charge(cost, f"stream=true [{q}] (cost read from the event stream)")
        self.rows.append({"option": "stream", "value": True, "query": q, "status": status, "content_type": ctype,
                          "events": events, "event_keys": sorted(kinds), "streamed_chars": chars,
                          "streamed_citations": cites, "first_event_ms": round(first) if first else None,
                          "client_ms": round(ms), "cost": cost})
        self.measured.add(("/answer", "stream"))
        print(f"  stream=true [{q}] {status} {ctype} events={events} first={first and round(first)} ms "
              f"total={ms:.0f} ms ${cost:.4f}", file=sys.stderr)

    def save(self):
        self.lab.notes.update(questions=QUESTIONS, base=BASE, rows=self.rows,
                              measured=[{"endpoint": e, "option": o} for e, o in sorted(self.measured)])
        self.lab.out = RESULTS / f"{self.lab.name}.json"
        self.lab.save()


def each(g, option, value, patch, **kw):
    for q in QUESTIONS:
        g.run(option, value, patch, q, **kw)


def g_baseline():
    g = Group("baseline")
    for q in QUESTIONS:
        for i in (1, 2):
            g.run("model", f"run {i}", {}, q)
    g.save()


def g_model():
    g = Group("model")
    for m in ("exa-fast", "exa-pro"):
        each(g, "model", m, {"model": m})
    g.save()


def g_research():
    g = Group("research")
    row = g.run("model", "exa-research", {"model": "exa-research"}, "recent")
    if (row.get("cost") or 0) > RESEARCH_MAX:
        print(f"  exa-research cost ${row['cost']:.4f} > ${RESEARCH_MAX}: not repeated", file=sys.stderr)
    else:
        for q in ("fact", "compare"):
            g.run("model", "exa-research", {"model": "exa-research"}, q)
    g.save()


def g_text():
    g = Group("text")
    each(g, "text", True, {"text": True})
    g.save()


def g_stream():
    g = Group("stream")
    for q in QUESTIONS:
        g.stream(q)
    g.save()


def g_system():
    g = Group("system")
    each(g, "systemPrompt", "answer in Korean, two sentences",
         {"systemPrompt": "Answer in Korean, in at most two sentences."})
    g.save()


def g_schema():
    g = Group("schema")
    schema = {"type": "object", "properties": {"answer": {"type": "string"},
              "confidence": {"type": "string", "enum": ["low", "medium", "high"]},
              "as_of": {"type": "string", "description": "the date the answer holds for"}},
              "required": ["answer", "confidence"]}
    each(g, "outputSchema", "object, 3 fields", {"outputSchema": schema})
    g.run("outputSchema.additionalProperties", True, {"outputSchema": {**schema, "additionalProperties": True}}, "fact")
    g.save()


def g_location():
    g = Group("location")
    g.run("userLocation", "KR (string)", {"userLocation": "KR"}, "fact")
    g.run("userLocation", "object, Seoul",
          {"userLocation": {"country": "KR", "latitude": 37.57, "longitude": 126.98}}, "fact")
    g.save()


def g_ident():
    g = Group("ident")
    g.run("userIdentifier", "options-lab-user-1", {"userIdentifier": "options-lab-user-1"}, "fact")
    g.save()


def g_limits():
    g = Group("limits")
    bad = [
        ("query", "\"\"", {"query": ""}),
        ("model", "bogus", {"model": "bogus"}),
        ("userLocation.latitude", 91, {"userLocation": {"country": "KR", "latitude": 91, "longitude": 0}}),
        ("userIdentifier", "65 chars", {"userIdentifier": "a" * 65}),
        ("outputSchema", "a string", {"outputSchema": "text"}),
        ("(unknown)", "foo", {"foo": 1}),
        ("model", "no model field", {"model": DEL}),
    ]
    for opt, v, patch in bad:
        g.run(opt, v, patch, "fact", expect_error=True)
    g.save()


GROUPS = {"baseline": g_baseline, "model": g_model, "research": g_research, "text": g_text,
          "stream": g_stream, "system": g_system, "schema": g_schema, "location": g_location,
          "ident": g_ident, "limits": g_limits}


def main() -> int:
    names = sys.argv[1:]
    if not names or any(n not in GROUPS for n in names):
        print(__doc__)
        return 2
    if "baseline" not in names and not load_baseline():
        sys.exit("run `baseline` first")
    for n in names:
        print(f"== answer {n}  (issue spend so far ${issue_spent('answer'):.4f} of ${CAP:.2f})", file=sys.stderr)
        GROUPS[n]()
    print(f"issue spend ${issue_spent('answer'):.4f}  at {now()}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())

"""Measure /contents options one at a time (#31).

    python3 options/contents_labs.py baseline      # run first: the reference and its noise
    python3 options/contents_labs.py ids text highlights both summary extras fresh subpages access deprecated limits batches

Every call asks for the same three public pages (URLS) and changes one option of the
baseline (BASE). Each group writes options/results/contents-<group>.json with sizes, per-URL
statuses, latency and costDollars. Page text is never stored. Calls stop when this issue's
spend reaches CAP.

같은 공개 페이지 세 개를 매번 요청하고 기준 요청에서 옵션 하나만 바꾼다. 본문은 저장하지
않는다. 이 이슈(#31)의 지출이 CAP 에 닿으면 멈춘다.
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from labs import DEL, RESULTS, issue_spent, merge, summarize  # noqa: E402
from labs import Lab, now  # noqa: E402

CAP = 0.50  # dollars for the Contents options issue (#31), approved 2026-12-19
URLS = {
    "tech": "https://www.postgresql.org/docs/current/runtime-config-resource.html",
    "topic": "https://en.wikipedia.org/wiki/Artificial_Intelligence_Act",
    "company": "https://exa.ai",
}
BASE = {"urls": list(URLS.values()), "text": True}
BETA = {"Exa-Beta": "dynamic-highlights-2026-08-28"}


def per_url(resp) -> dict:
    """Per-page sizes and statuses, keyed by the short name. 페이지별 크기와 상태."""
    if not isinstance(resp, dict):
        return {}
    names = {v: k for k, v in URLS.items()}
    out = {}
    for r in resp.get("results") or []:
        k = names.get(r.get("url")) or names.get(r.get("id")) or r.get("url")
        out[k] = {"text": len(r.get("text") or ""),
                  "highlights": len(r.get("highlights") or []),
                  "highlight_chars": sum(len(h) for h in (r.get("highlights") or [])),
                  "summary": len(r.get("summary") or "") if isinstance(r.get("summary"), str) else len(json.dumps(r.get("summary") or "")),
                  "subpages": len(r.get("subpages") or [])}
    return out


def statuses(resp) -> list:
    if not isinstance(resp, dict):
        return []
    return [{"id": s.get("id"), "status": s.get("status"),
             "error": json.dumps(s.get("error"))[:200] if s.get("error") else None}
            for s in resp.get("statuses") or []]


class Group:
    def __init__(self, name: str):
        self.lab = Lab("options", f"contents-{name}")
        self.rows: list[dict] = []
        self.measured: set[tuple[str, str]] = set()

    def run(self, option: str, value, patch: dict | None = None, *, body: dict | None = None,
            endpoint: str = "/contents", expect_error: bool = False, headers: dict | None = None,
            note: str = "") -> dict:
        if issue_spent("contents") >= CAP:
            self.save()
            sys.exit(f"cap reached: ${issue_spent('contents'):.4f} >= ${CAP:.2f} for #31")
        if body is None:
            body = merge(BASE, patch or {})
        label = f"{option}={json.dumps(value, ensure_ascii=False)[:40]}"
        s, r, ms = self.lab.call("POST", endpoint, body, label=label, expect_error=expect_error, headers=headers)
        row = {"option": option, "value": value, "endpoint": endpoint, "status": s, "client_ms": round(ms),
               "cost": self.lab.calls[-1]["cost"],
               "costDollars": r.get("costDollars") if isinstance(r, dict) else None}
        if s < 400:
            sm = summarize(r)
            sm.pop("dates", None)
            row.update(sm, per_url=per_url(r), statuses=statuses(r))
        elif isinstance(r, dict):
            row["error"] = {k: str(r.get(k))[:300] for k in ("error", "tag", "message", "code") if k in r}
        if note:
            row["note"] = note
        self.rows.append(row)
        self.measured.add((endpoint, option))
        time.sleep(0.25)
        return row

    def save(self):
        self.lab.notes.update(urls=URLS, base=BASE, rows=self.rows,
                              measured=[{"endpoint": e, "option": o} for e, o in sorted(self.measured)])
        self.lab.out = RESULTS / f"{self.lab.name}.json"
        self.lab.save()


def H(opts):  # highlights in place of text / text 대신 highlights
    return {"text": DEL, "highlights": opts}


def g_baseline():
    g = Group("baseline")
    for i in (1, 2):
        g.run("text", f"run {i}", {})
    g.save()


def g_ids():
    g = Group("ids")
    s, r, _ = g.lab.call("POST", "/search", {"query": "PostgreSQL 18 asynchronous I/O", "type": "lite", "numResults": 2},
                         label="lite search for ids")
    ids = [x["id"] for x in (r or {}).get("results", [])][:2]
    g.run("ids", "2 ids from a lite search", body={"ids": ids, "text": True}, note=f"ids: {ids}")
    g.run("ids + urls", "both", body={"ids": ids, "urls": BASE["urls"], "text": True}, expect_error=True)
    g.save()


def g_text():
    g = Group("text")
    for v in (500, 5000):
        g.run("text.maxCharacters", v, {"text": {"maxCharacters": v}})
    g.run("text.includeHtmlTags", True, {"text": {"includeHtmlTags": True}})
    for v in ("full", "citation"):
        g.run("text.linkStyle", v, {"text": {"linkStyle": v}})
    for v in ("compact", "standard", "full"):
        g.run("text.verbosity", v, {"text": {"verbosity": v}})
    for v in (["body"], ["header"]):
        g.run("text.includeSections", v, {"text": {"includeSections": v}})
    for v in (["navigation", "footer"], ["body"]):
        g.run("text.excludeSections", v, {"text": {"excludeSections": v}})
    g.save()


def g_highlights():
    g = Group("highlights")
    g.run("highlights", True, H(True))
    g.run("highlights.query", "asynchronous I/O settings", H({"query": "asynchronous I/O settings"}))
    for v in (200, 2000):
        g.run("highlights.maxCharacters", v, H({"maxCharacters": v}))
    g.run("highlights.verbosity", "low (no beta header)", H({"verbosity": "low"}), expect_error=True)
    for v in ("low", "medium", "high"):
        g.run("highlights.verbosity", v, H({"verbosity": v}), headers=BETA)
    g.run("highlights.dynamic", True, H({"dynamic": True}), headers=BETA)
    g.save()


def g_both():
    g = Group("both")
    g.run("text + highlights", "both", {"highlights": True}, note="is each content type billed?")
    g.save()


def g_summary():
    g = Group("summary")
    g.run("summary", {}, {"text": DEL, "summary": {}})
    g.run("summary.query", "what does this page cover", {"text": DEL, "summary": {"query": "what does this page cover"}})
    schema = {"type": "object", "properties": {"topic": {"type": "string"}, "audience": {"type": "string"}},
              "required": ["topic"]}
    g.run("summary.schema", "object", {"text": DEL, "summary": {"schema": schema}})
    g.save()


def g_extras():
    g = Group("extras")
    for k in ("links", "imageLinks", "richImageLinks"):
        g.run(f"extras.{k}", 5, {"extras": {k: 5}})
    g.save()


def g_fresh():
    g = Group("fresh")
    for v in (-1, 0, 24):
        g.run("maxAgeHours", v, {"maxAgeHours": v})
    g.run("livecrawlTimeout", 1000, {"maxAgeHours": 0, "livecrawlTimeout": 1000}, note="with maxAgeHours 0")
    g.save()


def g_subpages():
    g = Group("subpages")
    g.run("subpages", 2, {"subpages": 2})
    g.run("subpageTarget", "docs", {"subpages": 2, "subpageTarget": "docs"})
    g.save()


def g_access():
    g = Group("access")
    g.run("snapshotAsOf", "2026-09-01", {"snapshotAsOf": "2026-09-01"}, expect_error=True)
    g.run("compliance", "hipaa", {"compliance": "hipaa"}, expect_error=True)
    g.run("userIdentifier", "options-lab-user-1", {"userIdentifier": "options-lab-user-1"})
    g.save()


def g_deprecated():
    g = Group("deprecated")
    g.run("highlights.numSentences", 2, H({"numSentences": 2}))
    g.run("highlights.highlightsPerUrl", 2, H({"highlightsPerUrl": 2}))
    g.run("extras.richLinks", 3, {"extras": {"richLinks": 3}})
    g.run("extras.codeBlocks", 3, {"extras": {"codeBlocks": 3}})
    g.run("context", True, {"context": True})
    g.run("context.maxCharacters", 2000, {"context": {"maxCharacters": 2000}})
    g.run("livecrawl", "always", {"livecrawl": "always"})
    g.run("crawledBeforeDate", "2026-01-01", {"crawledBeforeDate": "2026-01-01T00:00:00Z"}, expect_error=True)
    g.save()


def g_limits():
    g = Group("limits")
    bad = [
        ("urls", "[]", {"urls": []}),
        ("urls", "101 urls", {"urls": [f"https://example.com/options-lab/{i}" for i in range(101)]}),
        ("text.maxCharacters", 0, {"text": {"maxCharacters": 0}}),
        ("text.maxCharacters", 5000001, {"text": {"maxCharacters": 5000001}}),
        ("extras.links", 1001, {"extras": {"links": 1001}}),
        ("livecrawlTimeout", 90001, {"livecrawlTimeout": 90001}),
        ("maxAgeHours", -2, {"maxAgeHours": -2}),
        ("maxAgeHours", 721, {"maxAgeHours": 721}),
        ("(unknown)", "foo", {"foo": 1}),
        ("urls", "not a url", {"urls": ["not a url"]}),
        ("urls", "404 page", {"urls": ["https://exa.ai/options-lab-does-not-exist"]}),
        ("userIdentifier", "with @", {"userIdentifier": "a@b"}),
        ("(no content type)", "urls only", {"text": DEL}),
    ]
    for opt, v, patch in bad:
        g.run(opt, v, patch, expect_error=True)
    g.save()


def g_batches():
    g = Group("batches")
    body = {"requests": [{"customId": "options-lab-1", "method": "POST", "url": "/search",
                          "body": {"query": "PostgreSQL 18 asynchronous I/O", "type": "lite", "numResults": 1}}]}
    g.run("requests", "one /search", body=body, endpoint="/batches", expect_error=True)
    g.save()


def g_sections():
    """Sections had no effect at the default verbosity: try them with verbosity full.
    기본 verbosity 에서 sections 는 효과가 없었다. verbosity full 과 함께 본다."""
    g = Group("sections")
    g.run("text.includeSections", ["header"], {"text": {"verbosity": "full", "includeSections": ["header"]}},
          note="with verbosity full")
    g.run("text.excludeSections", ["navigation", "footer"],
          {"text": {"verbosity": "full", "excludeSections": ["navigation", "footer"]}}, note="with verbosity full")
    g.run("text.excludeSections", ["body"], {"text": {"verbosity": "full", "excludeSections": ["body"]}},
          note="with verbosity full", expect_error=True)
    g.save()


GROUPS = {"sections": g_sections, "baseline": g_baseline, "ids": g_ids, "text": g_text, "highlights": g_highlights, "both": g_both,
          "summary": g_summary, "extras": g_extras, "fresh": g_fresh, "subpages": g_subpages,
          "access": g_access, "deprecated": g_deprecated, "limits": g_limits, "batches": g_batches}


def main() -> int:
    names = sys.argv[1:] or list(GROUPS)
    for n in names:
        if n not in GROUPS:
            print(__doc__)
            return 2
        print(f"== contents {n}  (issue spend so far ${issue_spent('contents'):.4f} of ${CAP:.2f})", file=sys.stderr)
        GROUPS[n]()
    print(f"issue spend ${issue_spent('contents'):.4f}  at {now()}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())

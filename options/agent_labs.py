"""Measure /agent/runs options one at a time (#33).

    python3 options/agent_labs.py baseline      # run first: the reference and its noise
    python3 options/agent_labs.py effort system noschema data exclusion followup metadata sources budget ident limits
    python3 options/agent_labs.py high          # one high run on the same task, $0.50 (approved)

Every run uses the task and schema of Agent lab 02 (agent/labs.py) at effort minimal, except
the effort group. Each group writes options/results/agent-<group>.json with the companies
named, fields filled, stop reason, duration, events, usage and costDollars. Fixed effort only:
auto and ultra are never sent. Runs stop when this issue's spend reaches CAP.

Agent 실습 02 의 과제와 스키마를 minimal 로 쓰고 옵션 하나만 바꾼다. 고정 effort 만 쓰며
auto, ultra 는 보내지 않는다. 이 이슈(#33)의 지출이 CAP 에 닿으면 멈춘다.
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from labs import RESULTS, issue_spent  # noqa: E402
from labs import Lab, now  # noqa: E402
import importlib.util  # noqa: E402

_spec = importlib.util.spec_from_file_location("agent_labs_src", HERE.parent / "agent" / "labs.py")
_agent = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_agent)
TASK, SCHEMA = _agent.TASK, _agent.SCHEMA

CAP = 0.90  # dollars for the Agent options issue (#33), approved 2026-12-19 with one high run
BASE = {"query": TASK, "effort": "minimal", "outputSchema": SCHEMA}
FIXED = {"minimal", "low", "medium", "high"}  # the only efforts this script sends


def names(r) -> list:
    out = (r or {}).get("output") or {}
    st = out.get("structured")
    comps = st.get("companies") if isinstance(st, dict) else None
    return [c.get("name") for c in comps or [] if isinstance(c, dict)]


def summarize(r, wall: float) -> dict:
    out = (r or {}).get("output") or {}
    st = out.get("structured")
    comps = st.get("companies") if isinstance(st, dict) else None
    filled = sum(1 for c in comps or [] for k in ("name", "website", "headquarters_city") if isinstance(c, dict) and c.get(k))
    return {"run_status": (r or {}).get("status"), "stopReason": (r or {}).get("stopReason"), "wall_s": round(wall, 1),
            "companies": [{k: c.get(k) for k in ("name", "headquarters_city")} for c in comps or [] if isinstance(c, dict)],
            "fields_filled": filled, "fields_possible": 3 * len(comps or []),
            "structured_type": type(st).__name__, "structured_keys": sorted(st) if isinstance(st, dict) else None,
            "text_chars": len(out.get("text") or ""), "grounding_items": len(out.get("grounding") or []),
            "usage": (r or {}).get("usage"), "costDollars": (r or {}).get("costDollars"),
            "metadata": (r or {}).get("metadata"), "run_keys": sorted(r or {}), "error": (r or {}).get("error")}


def load_baseline() -> dict:
    f = RESULTS / "agent-baseline.json"
    if not f.exists():
        return {}
    rows = json.loads(f.read_text())["notes"]["rows"]
    return next((r for r in rows if r.get("value") == "run 1"), {})


class Group:
    def __init__(self, name: str):
        self.lab = Lab("options", f"agent-{name}")
        self.rows: list[dict] = []
        self.measured: set[tuple[str, str]] = set()
        self.base = load_baseline()

    def run(self, option: str, value, patch: dict | None = None, *, body: dict | None = None,
            expect_error: bool = False, note: str = "") -> dict:
        if issue_spent("agent") >= CAP:
            self.save()
            sys.exit(f"cap reached: ${issue_spent('agent'):.4f} >= ${CAP:.2f} for #33")
        if body is None:
            body = {**BASE, **(patch or {})}
        assert body.get("effort", "minimal") in FIXED or expect_error, f"refusing effort {body.get('effort')}"
        label = f"{option}={json.dumps(value, ensure_ascii=False)[:40]}"
        t0 = time.time()
        s, r, ms = self.lab.call("POST", "/agent/runs", body, label=f"{label} create", expect_error=expect_error)
        row = {"option": option, "value": value, "status": s, "create_ms": round(ms),
               "create_cost": (r or {}).get("costDollars") if isinstance(r, dict) else None}
        rid = (r or {}).get("id") if isinstance(r, dict) else None
        if s >= 400 or not rid:
            row["error"] = {k: str(r.get(k))[:300] for k in ("error", "tag", "message", "code") if isinstance(r, dict) and k in r}
        else:
            for _ in range(225):
                if (r or {}).get("status") in ("completed", "failed", "cancelled"):
                    break
                time.sleep(4)
                _, r, _ = self.lab.call("GET", f"/agent/runs/{rid}", label=f"{label} poll")
            wall = time.time() - t0
            created = float(((row["create_cost"] or {}).get("total")) or 0)
            final = float((((r or {}).get("costDollars") or {}).get("total")) or 0)
            if final > created:
                self.lab.charge(round(final - created, 6), f"{label} (final costDollars minus create)")
            _, ev, _ = self.lab.call("GET", f"/agent/runs/{rid}/events?limit=100", label=f"{label} events")
            data = (ev or {}).get("data") or []
            base_names = set(names_of(self.base))
            cur = summarize(r, wall)
            row.update(cur, run_id=rid, events=len(data), event_types=sorted({e.get("event") for e in data}),
                       shared_names=len(base_names & {c["name"] for c in cur["companies"]}) if base_names else None)
        row["cost"] = round(sum(c["cost"] for c in self.lab.calls if c["label"].startswith(label)), 6)
        if note:
            row["note"] = note
        self.rows.append(row)
        self.measured.add(("/agent/runs", option))
        return row

    def save(self):
        self.lab.notes.update(task=TASK, schema=SCHEMA, base={k: v for k, v in BASE.items() if k != "outputSchema"},
                              rows=self.rows,
                              measured=[{"endpoint": e, "option": o} for e, o in sorted(self.measured)])
        self.lab.out = RESULTS / f"{self.lab.name}.json"
        self.lab.save()


def names_of(row: dict) -> list:
    return [c.get("name") for c in (row or {}).get("companies") or []]


def g_baseline():
    g = Group("baseline")
    for i in (1, 2):
        g.run("effort", f"run {i}", {})
    g.save()


def g_effort():
    g = Group("effort")
    for e in ("low", "medium"):
        g.run("effort", e, {"effort": e})
    g.save()


def g_high():
    g = Group("high")
    g.run("effort", "high", {"effort": "high"})
    g.save()


def g_system():
    g = Group("system")
    g.run("systemPrompt", "official sources only",
          {"systemPrompt": "Use only each company's own website as a source. Prefer companies based outside the US."})
    g.save()


def g_noschema():
    g = Group("noschema")
    g.run("outputSchema", "left out", body={"query": TASK, "effort": "minimal"})
    g.save()


def g_data():
    g = Group("data")
    g.run("input.data", "3 seed companies",
          {"input": {"data": [{"name": "Exa"}, {"name": "Tavily"}, {"name": "Linkup"}]}})
    g.save()


def g_exclusion():
    g = Group("exclusion")
    g.run("input.exclusion", "Exa, Tavily", {"input": {"exclusion": [{"name": "Exa"}, {"name": "Tavily"}]}})
    g.save()


def g_followup():
    g = Group("followup")
    rid = g.base.get("run_id")
    g.run("previousRunId", "the baseline run",
          body={"query": "Add the year each of these companies was founded.", "effort": "minimal",
                "previousRunId": rid})
    g.save()


def g_metadata():
    g = Group("metadata")
    g.run("metadata", {"lab": "options", "issue": "33"}, {"metadata": {"lab": "options", "issue": "33"}})
    g.save()


def g_sources():
    g = Group("sources")
    g.run("dataSources", "polymarket", {"dataSources": [{"provider": "polymarket"}]},
          note="a provider with no partner charge in Agent 07")
    g.save()


def g_budget():
    g = Group("budget")
    g.run("budget.maxCostDollars", 0.5, {"budget": {"maxCostDollars": 0.5}}, expect_error=True)
    g.run("budget.maxDurationSeconds", 60, {"budget": {"maxDurationSeconds": 60}}, expect_error=True)
    g.run("budget.maxCostDollars", 1, {"budget": {"maxCostDollars": 1}}, note="with minimal")
    g.save()


def g_duration():
    """The 400 for 60 s named a minimum of 300: is 300 accepted at minimal?
    60초의 400 이 최소 300 을 알려 줬다. minimal 에서 300 은 받는가?"""
    g = Group("duration")
    g.run("budget.maxDurationSeconds", 300, {"budget": {"maxDurationSeconds": 300}}, expect_error=True,
          note="the Agent page said ultra only (2026-12-14)")
    g.save()


def g_ident():
    g = Group("ident")
    g.run("userIdentifier", "options-lab-user-1", {"userIdentifier": "options-lab-user-1"})
    g.save()


def g_limits():
    g = Group("limits")
    bad = [
        ("query", "\"\"", {"query": ""}),
        ("effort", "bogus", {"effort": "bogus"}),
        ("dataSources", "6 providers", {"dataSources": [{"provider": "polymarket"}] * 6}),
        ("dataSources[].provider", "bogus", {"dataSources": [{"provider": "bogus-provider"}]}),
        ("userIdentifier", "with @", {"userIdentifier": "a@b"}),
        ("previousRunId", "unknown id", {"previousRunId": "agent_run_00000000000000000000000000000000"}),
        ("(unknown)", "foo", {"foo": 1}),
    ]
    for opt, v, patch in bad:
        g.run(opt, v, patch, expect_error=True)
    g.save()


GROUPS = {"baseline": g_baseline, "effort": g_effort, "high": g_high, "system": g_system,
          "noschema": g_noschema, "data": g_data, "exclusion": g_exclusion, "followup": g_followup,
          "metadata": g_metadata, "sources": g_sources, "budget": g_budget, "duration": g_duration, "ident": g_ident,
          "limits": g_limits}


def main() -> int:
    ns = sys.argv[1:]
    if not ns or any(n not in GROUPS for n in ns):
        print(__doc__)
        return 2
    if "baseline" not in ns and not load_baseline():
        sys.exit("run `baseline` first")
    for n in ns:
        print(f"== agent {n}  (issue spend so far ${issue_spent('agent'):.4f} of ${CAP:.2f})", file=sys.stderr)
        GROUPS[n]()
    print(f"issue spend ${issue_spent('agent'):.4f}  at {now()}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())

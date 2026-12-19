"""Demo 3: advisory triage for an AI serving stack (#47).

    python3 demos/advisory-triage/triage.py key                 # free: answer key from the GitHub Advisory Database
    python3 demos/advisory-triage/triage.py search [tag]        # A: /search + structured summaries, 2 domains x 4 packages
    python3 demos/advisory-triage/triage.py agent low|medium    # B: one Agent run for the whole lockfile
    python3 demos/advisory-triage/triage.py monitor             # one search monitor, triggered once, deleted
    python3 demos/advisory-triage/triage.py score               # recall, patched versions, affected verdicts

Defensive: finds published advisories for a dependency list. Advisory ids, versions and URLs are
stored; page text and exploit details are not.

데모 3: AI 서빙 스택의 보안 권고 분류. 공개된 권고만 찾는다. 권고 id, 버전, URL 은 저장하고
페이지 본문과 공격 세부는 저장하지 않는다.
"""
from __future__ import annotations

import csv
import json
import re
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from exa_lab import Lab  # noqa: E402

RESULTS = HERE / "results"
CAP = 0.65  # dollars of Exa for #47, approved 2026-12-19
SINCE, UNTIL = "2026-06-19", "2026-12-19"
# A made-up lockfile: some pins old, some current. 지어낸 잠금 파일.
PINS = {"vllm": "0.30.0", "litellm": "1.92.0", "transformers": "5.12.0", "gradio": "6.20.0"}
HOOK = {"url": "https://exa.litkhai.dev/webhooks/exa-monitor", "events": ["monitor.run.completed"]}
GHSA = re.compile(r"GHSA-[23456789cfghjmpqrvwx]{4}-[23456789cfghjmpqrvwx]{4}-[23456789cfghjmpqrvwx]{4}", re.I)
CVE = re.compile(r"CVE-\d{4}-\d{4,7}", re.I)

SUMMARY_SCHEMA = {"type": "object", "properties": {
    "ghsa_id": {"type": "string", "description": "GHSA identifier, if the page has one"},
    "cve_id": {"type": "string", "description": "CVE identifier, if the page has one"},
    "package": {"type": "string"},
    "severity": {"type": "string", "description": "low, moderate, high or critical"},
    "affected_versions": {"type": "string"},
    "patched_version": {"type": "string", "description": "first version with the fix, or none"}}}

AGENT_SCHEMA = {"type": "object", "properties": {"advisories": {"type": "array", "items": {
    "type": "object", "properties": {
        "package": {"type": "string"}, "ghsa_id": {"type": "string"}, "cve_id": {"type": "string"},
        "severity": {"type": "string"}, "published_date": {"type": "string"},
        "patched_version": {"type": "string"}, "affects_pinned_version": {"type": "boolean"},
        "source_url": {"type": "string"}},
    "required": ["package", "ghsa_id", "severity", "patched_version", "affects_pinned_version", "source_url"]}}},
    "required": ["advisories"]}
AGENT_TASK = (
    "Our Python lockfile pins " + ", ".join(f"{k}=={v}" for k, v in PINS.items()) + ". List every security "
    f"advisory of high or critical severity published between {SINCE} and {UNTIL} for these four packages "
    "(GitHub Security Advisories and the NVD are the authorities). For each give the package, the GHSA id, the "
    "CVE id if any, the severity, the publication date, the first patched version ('none' if there is no fix), "
    "whether our pinned version is affected, and the advisory URL.")


# ---------------------------------------------------------------- versions

def vkey(v: str):
    """Small PEP 440 subset: 1.2.3, 1.104.0rc1. 작은 버전 비교."""
    m = re.match(r"^\s*v?(\d+(?:\.\d+)*)(?:(a|b|rc)(\d+))?", str(v or ""))
    if not m:
        return None
    nums = [int(x) for x in m.group(1).split(".")] + [0] * 4
    pre = {"a": 0, "b": 1, "rc": 2}.get(m.group(2) or "", 3)
    return tuple(nums[:5]) + (pre, int(m.group(3) or 0))


def in_range(ver: str, rng: str) -> bool:
    v = vkey(ver)
    for part in rng.split(","):
        m = re.match(r"\s*(<=|>=|<|>|=)\s*(\S+)", part)
        if not m:
            continue
        op, b = m.group(1), vkey(m.group(2))
        if b is None:
            continue
        if not {"<": v < b, "<=": v <= b, ">": v > b, ">=": v >= b, "=": v == b}[op]:
            return False
    return True


def norm_ver(s) -> str:
    s = str(s or "").strip().lower().lstrip("v")
    m = re.search(r"\d+(?:\.\d+)+(?:-?(?:rc|a|b|dev)\.?\d+)?", s)  # ">= 0.31.0" -> "0.31.0"
    return m.group(0) if m else "none"


# ---------------------------------------------------------------- plumbing

def spent() -> float:
    f = ROOT / "results" / "ledger.csv"
    return sum(float(r["cost"] or 0) for r in csv.DictReader(f.open())
               if r["track"] == "demos" and r["lab"].startswith("advisory-triage"))


def guard():
    if spent() >= CAP:
        sys.exit(f"cap reached: ${spent():.4f} >= ${CAP:.2f} for #47")


def new_lab(name: str) -> Lab:
    lab = Lab("demos", f"advisory-triage-{name}")
    lab.out = RESULTS / f"{name}.json"
    return lab


def load(name: str) -> dict:
    return json.loads((RESULTS / f"{name}.json").read_text())["notes"]


# ---------------------------------------------------------------- steps

REPOS = {"vllm": "vllm-project/vllm", "litellm": "BerriAI/litellm", "transformers": "huggingface/transformers",
         "gradio": "gradio-app/gradio"}


def gh(path: str) -> list:
    out = subprocess.run(["gh", "api", "--paginate", path], capture_output=True, text=True, check=True).stdout
    return json.loads(out.replace("][", ","))  # --paginate concatenates JSON arrays


def key():
    """The answer key: the GitHub Advisory Database plus each project's own published repository
    advisories, which reach the global database later (both free).
    정답표: GitHub Advisory Database 와, 전역 DB 에 늦게 들어가는 각 저장소의 공개 권고(둘 다 무료)."""
    rows = {}
    for pkg, pin in PINS.items():
        sources = [("global", a, [v for v in a["vulnerabilities"] if v["package"]["name"] == pkg],
                    "vulnerable_version_range", "first_patched_version")
                   for a in gh(f"/advisories?ecosystem=pip&affects={pkg}&per_page=100")]
        sources += [("repo", a, [v for v in a.get("vulnerabilities") or []
                                 if (v.get("package") or {}).get("name") in (pkg, None)],
                     "vulnerable_version_range", "patched_versions")
                    for a in gh(f"/repos/{REPOS[pkg]}/security-advisories?state=published&per_page=100")]
        for src, a, vulns, rk, pk in sources:
            if not (SINCE <= (a.get("published_at") or "")[:10] <= UNTIL and a.get("severity") in ("high", "critical")):
                continue
            g = a["ghsa_id"].upper()
            if g in rows:
                rows[g]["sources"] = sorted(set(rows[g]["sources"]) | {src})
                continue
            ranges = [v.get(rk) or "" for v in vulns]
            patched = [norm_ver(str(v.get(pk) or "none").split(",")[0]) for v in vulns]
            hit = [i for i, r in enumerate(ranges) if r and in_range(pin, r)]
            rows[g] = {"package": pkg, "ghsa_id": g, "cve_id": a.get("cve_id"), "severity": a["severity"],
                       "published": a["published_at"][:10], "ranges": ranges, "patched": patched,
                       "patched_for_pin": patched[hit[0]] if hit else (patched[0] if patched else "none"),
                       "affects_pin": bool(hit), "sources": [src],
                       "url": a.get("html_url")}
    rows = sorted(rows.values(), key=lambda r: (r["package"], r["published"]))
    doc = {"source": "GitHub Advisory Database (gh api /advisories) and each repository's published security "
                     "advisories (gh api /repos/<repo>/security-advisories), read " + time.strftime("%Y-%m-%d"),
           "window": [SINCE, UNTIL], "pins": PINS, "advisories": rows,
           "counts": {p: sum(1 for r in rows if r["package"] == p) for p in PINS},
           "by_source": {s: sum(1 for r in rows if r["sources"] == [s]) for s in ("global", "repo")} |
                        {"both": sum(1 for r in rows if len(r["sources"]) == 2)},
           "affecting_pins": sum(1 for r in rows if r["affects_pin"])}
    RESULTS.mkdir(exist_ok=True)
    (RESULTS / "key.json").write_text(json.dumps(doc, indent=1) + "\n")
    print(f"key: {len(rows)} advisories {doc['counts']} {doc['by_source']}, {doc['affecting_pins']} affect the pins",
          file=sys.stderr)


def search(tag: str = "run1"):
    lab = new_lab(f"search-{tag}")
    rows = []
    for pkg in PINS:
        for dom in ("github.com", "nvd.nist.gov"):
            guard()
            body = {"query": f"{pkg} Python package security vulnerability advisory", "numResults": 10,
                    "includeDomains": [dom], "startPublishedDate": f"{SINCE}T00:00:00.000Z",
                    "contents": {"summary": {"query": f"The security advisory for the {pkg} package",
                                             "schema": SUMMARY_SCHEMA}}}
            s, r, _ = lab.call("POST", "/search", body, label=f"{pkg} @ {dom}")
            for x in (r or {}).get("results") or []:
                try:
                    sm = json.loads(x.get("summary") or "{}")
                except json.JSONDecodeError:
                    sm = {}
                ids = {i.upper() for i in GHSA.findall(x.get("url") or "")} | \
                      {i.upper() for i in GHSA.findall(str(sm.get("ghsa_id") or ""))}
                cves = {i.upper() for i in CVE.findall(x.get("url") or "")} | \
                       {i.upper() for i in CVE.findall(str(sm.get("cve_id") or ""))}
                rows.append({"package": pkg, "domain": dom, "url": x.get("url"),
                             "published": (x.get("publishedDate") or "")[:10], "ghsa": sorted(ids),
                             "cve": sorted(cves), "summary": {k: sm.get(k) for k in
                                                              ("package", "severity", "affected_versions",
                                                               "patched_version")}})
    lab.notes.update(approach="A", tag=tag, rows=rows, pins=PINS)
    lab.save()


def agent(effort: str):
    assert effort in ("low", "medium"), effort
    guard()
    tag = f"agent-{effort}-{time.strftime('%H%M%S')}"
    lab = new_lab(tag)
    t0 = time.time()
    s, r, _ = lab.call("POST", "/agent/runs", {"query": AGENT_TASK, "effort": effort, "outputSchema": AGENT_SCHEMA,
                                               "metadata": {"demo": "advisory-triage", "issue": "47"}},
                       label=f"agent {effort} create")
    rid = (r or {}).get("id")
    created = float((((r or {}).get("costDollars") or {}).get("total")) or 0)
    if not rid:
        lab.notes.update(status=s, error=r); lab.save(); return
    for _ in range(225):
        if (r or {}).get("status") in ("completed", "failed", "cancelled"):
            break
        time.sleep(4)
        _, r, _ = lab.call("GET", f"/agent/runs/{rid}", label=f"agent {effort} poll")
    final = float((((r or {}).get("costDollars") or {}).get("total")) or 0)
    if final > created:
        lab.charge(round(final - created, 6), f"agent {effort} (final costDollars minus create)")
    out = (r or {}).get("output") or {}
    lab.notes.update(approach="B", effort=effort, run_status=(r or {}).get("status"),
                     wall_s=round(time.time() - t0, 1), structured=out.get("structured"),
                     usage=(r or {}).get("usage"), costDollars=(r or {}).get("costDollars"))
    lab.save()


def monitor():
    guard()
    lab = new_lab("monitor")
    q = "new security advisories for the Python packages " + ", ".join(PINS)
    body = {"search": {"query": q, "numResults": 10, "includeDomains": ["github.com", "nvd.nist.gov"],
                       "contents": {"highlights": True}}, "webhook": HOOK,
            "metadata": {"demo": "advisory-triage", "issue": "47"}}
    s, m, _ = lab.call("POST", "/monitors", body, label="monitor create")
    mid = (m or {}).get("id")
    if not mid:
        lab.notes.update(status=s, error=m); lab.save(); return
    t0 = time.time()
    s2, _, _ = lab.call("POST", f"/monitors/{mid}/trigger", {}, label="monitor trigger")
    run = None
    for _ in range(40):
        time.sleep(5)
        _, rs, _ = lab.call("GET", f"/monitors/{mid}/runs?limit=1", label="monitor runs")
        data = (rs or {}).get("data") or []
        if data and data[0].get("status") in ("completed", "failed", "cancelled"):
            run = data[0]; break
    res = []
    if run:
        _, full, _ = lab.call("GET", f"/monitors/{mid}/runs/{run['id']}", label="monitor run")
        o = (full or {}).get("output") or {}
        res = (o.get("results") or []) if isinstance(o, dict) else []
    s3, _, _ = lab.call("DELETE", f"/monitors/{mid}", label="monitor delete")
    s4, _, _ = lab.call("GET", f"/monitors/{mid}", label="monitor check deleted", expect_error=True)
    keyids = {a["ghsa_id"] for a in json.loads((RESULTS / "key.json").read_text())["advisories"]}
    urls = [x.get("url") for x in res]
    lab.notes.update(query=q, trigger_status=s2, run_status=(run or {}).get("status"),
                     wall_s=round(time.time() - t0, 1), results=len(res), urls=urls,
                     key_advisories_in_results=sorted({g.upper() for u in urls for g in GHSA.findall(u or "")} & keyids),
                     deleted=s3, after_delete=s4,
                     note="A monitor run returns no costDollars; its price is read from the dashboard.")
    lab.save()


def why_not(g: str) -> str:
    """Why a high/critical id A reported is not in the key, from the global database (free)."""
    r = subprocess.run(["gh", "api", f"/advisories/{g}"], capture_output=True, text=True)
    if r.returncode:
        return "id not in the global database (repository-only, withdrawn, or not real)"
    a = json.loads(r.stdout)
    pk = {v["package"]["name"] for v in a.get("vulnerabilities") or []}
    if not pk & set(PINS):
        return "another package: " + ",".join(sorted(pk))
    if a["published_at"][:10] < SINCE:
        return f"published {a['published_at'][:10]}, before the window (page date is later)"
    return f"severity {a['severity']} in the database"


def score():
    keyd = json.loads((RESULTS / "key.json").read_text())
    key_rows = keyd["advisories"]
    by_ghsa = {k["ghsa_id"].upper(): k for k in key_rows}  # ids are stored upper-case
    by_cve = {k["cve_id"].upper(): k for k in key_rows if k.get("cve_id")}
    out = {}
    for f in sorted(RESULTS.glob("search-*.json")) + sorted(RESULTS.glob("agent-*.json")):
        n = json.loads(f.read_text())["notes"]
        claims = []  # (key row, claimed patched, claimed affects or None)
        extra = set()
        if n.get("approach") == "A":
            for r in n["rows"]:
                hits = {g for g in r["ghsa"] if g in by_ghsa} | \
                       {by_cve[c]["ghsa_id"].upper() for c in r["cve"] if c in by_cve}
                extra |= {g for g in r["ghsa"] if g not in by_ghsa}
                for g in hits:
                    p = norm_ver((r.get("summary") or {}).get("patched_version"))
                    aff = None
                    if p not in ("none", "") and vkey(p):
                        aff = vkey(PINS[by_ghsa[g]["package"]]) < vkey(p)  # code decides from the claimed fix
                    claims.append((by_ghsa[g], p, aff))
        else:
            for a in ((n.get("structured") or {}).get("advisories") or []):
                ids = {i.upper() for i in GHSA.findall(str(a.get("ghsa_id") or "") + " " + str(a.get("source_url") or ""))}
                cves = {i.upper() for i in CVE.findall(str(a.get("cve_id") or ""))}
                hit = next((by_ghsa[i] for i in ids if i in by_ghsa), None) or \
                      next((by_cve[c] for c in cves if c in by_cve), None)
                if hit:
                    claims.append((hit, norm_ver(a.get("patched_version")), a.get("affects_pinned_version")))
                else:
                    extra.add((a.get("ghsa_id") or a.get("cve_id") or a.get("source_url") or "?"))
        found = {}
        for k, p, aff in claims:
            g = k["ghsa_id"]
            ok_p = p in {norm_ver(x) for x in k["patched"]}
            ok_a = None if aff is None else (aff == k["affects_pin"])
            cur = found.get(g)
            if not cur or (ok_p and not cur["patched_ok"]):
                found[g] = {"patched_claimed": p, "patched_ok": ok_p, "affected_ok": ok_a}
        aff_keys = {k["ghsa_id"] for k in key_rows if k["affects_pin"]}
        sev_hi = None
        if n.get("approach") == "A":  # precision of what A would report: summaries saying high or critical
            hi = {g for r in n["rows"] if str((r.get("summary") or {}).get("severity") or "").lower() in ("high", "critical")
                  for g in r["ghsa"]}
            sev_hi = {"reported_high_or_critical": len(hi), "in_key": len(hi & set(by_ghsa)),
                      "not_in_key": {g: why_not(g) for g in sorted(hi - set(by_ghsa))}}
        out[f.stem] = {"precision_A": sev_hi,
            "found": len(found), "of": len(key_rows),
            "per_package": {p: f"{sum(1 for g in found if by_ghsa[g.upper()]['package'] == p)}/{keyd['counts'][p]}" for p in PINS},
            "found_affecting_pins": f"{len(aff_keys & set(found))}/{len(aff_keys)}",
            "patched_correct": sum(1 for v in found.values() if v["patched_ok"]),
            "affected_verdict_correct": sum(1 for v in found.values() if v["affected_ok"] is True),
            "affected_verdict_wrong": sum(1 for v in found.values() if v["affected_ok"] is False),
            "affected_verdict_missing": sum(1 for v in found.values() if v["affected_ok"] is None),
            "not_in_key": len(extra), "missed": sorted(set(by_ghsa) - {g.upper() for g in found}),
            "detail": found}
    (RESULTS / "score.json").write_text(json.dumps(out, indent=1) + "\n")
    for k, v in out.items():
        print(k, {x: v[x] for x in v if x not in ("detail", "missed")}, file=sys.stderr)


STEPS = {"key": key, "monitor": monitor, "score": score}

if __name__ == "__main__":
    a = sys.argv[1:]
    if not a:
        print(__doc__); sys.exit(2)
    RESULTS.mkdir(exist_ok=True)
    if a[0] == "search":
        search(a[1] if len(a) > 1 else "run1")
    elif a[0] == "agent":
        for e in a[1:]:
            agent(e)
    elif a[0] in STEPS:
        STEPS[a[0]]()
    else:
        print(__doc__); sys.exit(2)
    print(f"spent ${spent():.4f} of ${CAP:.2f}", file=sys.stderr)

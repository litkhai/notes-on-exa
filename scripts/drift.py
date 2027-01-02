"""Drift check: has anything the labs' results depend on changed since they were run?

Compares five public sources, with no API key and no spend; the first four against
scripts/drift-baseline.json:
  pricing   every table row on the Exa pricing page (exa.ai/docs/admin/pricing.md)
  docs      the page list in exa.ai/docs/llms.txt (pages added or removed)
  packages  the latest npm release of each package the labs pin
            (ai and @ai-sdk/anthropic only when the major version changes)
  defaults  what the latest exa-js and @exalabs/ai-sdk send when not told otherwise,
            read from their published code (the labs' pages quote these)
  options   every request option in the OpenAPI spec, against options/inventory.json
            (after re-measuring, run options/inventory.py and options/render.py; --update
            does not touch it)

Usage: python3 scripts/drift.py [--report FILE] [--update]
Exit 0 when nothing changed, 1 when something did (the report says what), 2 on a fetch error.
--update rewrites the baseline after the affected labs were re-run.

드리프트 검사: 실습 결과가 기대는 공개 자료(가격표, 문서 목록, npm 최신 버전, SDK 기본값)가
실행 이후 바뀌었는지 기준 파일과 비교한다. API 키도 비용도 들지 않는다. 바뀌면 종료 코드 1.
"""
from __future__ import annotations

import io
import json
import re
import sys
import tarfile
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BASELINE = ROOT / "scripts" / "drift-baseline.json"
UA = {"User-Agent": "notes-on-exa-drift-check"}
PACKAGES = ["exa-js", "@exalabs/ai-sdk", "ai", "@ai-sdk/anthropic"]
# Not Exa's packages, and they release patches every few days: report these only when the major version changes.
# Exa 패키지가 아니고 며칠마다 패치가 나오므로, 앞자리(major) 버전이 바뀔 때만 알린다.
MAJOR_ONLY = {"ai", "@ai-sdk/anthropic"}
# What each package sends by default, as (label, regex over its dist file, group).
# 패키지가 기본으로 보내는 값: (이름, dist 파일에 대한 정규식, 그룹).
DEFAULTS = {
    "exa-js": ("package/dist/index.mjs", [
        ("search contents.text maxCharacters", r"DEFAULT_MAX_CHARACTERS\s*=\s*([0-9e.]+)"),
    ]),
    "@exalabs/ai-sdk": ("package/dist/index.js", [
        ("webSearch numResults", r"numResults:\s*searchOptions\.numResults\s*\|\|\s*(\d+)"),
        ("webSearch type", r"type:\s*searchOptions\.type\s*\|\|\s*\"(\w+)\""),
        ("webSearch text maxCharacters", r"requestBody\.contents\.text\s*=\s*\{\s*maxCharacters:\s*([0-9e.]+)"),
        ("webSearch livecrawl", r"contents\.livecrawl\s*\|\|\s*\"(\w+)\""),
    ]),
}


def get(url: str) -> bytes:
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
        return r.read()


def pricing() -> list[str]:
    md = get("https://exa.ai/docs/admin/pricing.md").decode()
    rows = []
    for line in md.splitlines():
        s = line.strip()
        if s.startswith("|") and not re.match(r"^\|[\s\-|]+\|$", s):
            rows.append(re.sub(r"\s+", " ", s.replace("\\$", "$")))
    return rows


def docs() -> list[str]:
    txt = get("https://exa.ai/docs/llms.txt").decode()
    return sorted(set(re.findall(r"\]\((https://exa\.ai/docs/[^)\s]+)\)", txt)))


def npm(name: str) -> dict:
    return json.loads(get("https://registry.npmjs.org/" + name.replace("/", "%2F") + "/latest"))


def defaults(name: str, meta: dict) -> dict:
    path, rules = DEFAULTS[name]
    tgz = tarfile.open(fileobj=io.BytesIO(get(meta["dist"]["tarball"])), mode="r:gz")
    code = tgz.extractfile(path).read().decode()
    out = {}
    for label, rx in rules:
        m = re.search(rx, code)
        out[label] = m.group(1) if m else None
    return out


def snapshot() -> dict:
    snap = {"pricing": pricing(), "docs": docs(), "packages": {}, "defaults": {}}
    for name in PACKAGES:
        meta = npm(name)
        snap["packages"][name] = meta["version"]
        if name in DEFAULTS:
            snap["defaults"][name] = {"version": meta["version"], **defaults(name, meta)}
    return snap


def compare(old: dict, new: dict) -> list[str]:
    lines = []
    gone = [r for r in old["pricing"] if r not in new["pricing"]]
    added = [r for r in new["pricing"] if r not in old["pricing"]]
    if gone or added:
        lines.append("### Pricing page")
        lines += [f"- removed: `{r}`" for r in gone] + [f"- added: `{r}`" for r in added]
    gone = sorted(set(old["docs"]) - set(new["docs"]))
    added = sorted(set(new["docs"]) - set(old["docs"]))
    if gone or added:
        lines.append(f"### Docs pages ({len(added)} added, {len(gone)} removed)")
        lines += [f"- removed: {u}" for u in gone[:40]] + [f"- added: {u}" for u in added[:40]]
    for name, v in new["packages"].items():
        was = old["packages"].get(name)
        if was and name in MAJOR_ONLY and was.split(".")[0] == v.split(".")[0]:
            continue
        if was != v:
            lines.append(f"### npm `{name}`: {was} → {v}")
    for name, d in new["defaults"].items():
        o = old["defaults"].get(name, {})
        diff = [k for k in d if k != "version" and o.get(k) != d[k]]
        if diff:
            lines.append(f"### Defaults in `{name}` {d['version']}")
            lines += [f"- {k}: {o.get(k)} → {d[k]}" for k in diff]
    return lines


def options_drift() -> list[str]:
    """Options added, removed or changed in the live spec since options/inventory.json.
    지금 spec 에서 옵션이 추가·삭제·변경됐는지. 바뀌면 옵션 페이지를 다시 만들고 다시 잰다."""
    sys.path.insert(0, str(ROOT / "options"))
    import inventory  # noqa: E402  (options/inventory.py)
    saved = json.loads(inventory.OUT.read_text())
    live = inventory.build(json.loads(get(inventory.SPEC_URL)))
    old = {(e["path"], o["path"]): o for e in saved["endpoints"] for o in e["options"]}
    new = {(e["path"], o["path"]): o for e in live["endpoints"] for o in e["options"]}
    out = [f"options: added   {k[0]} {k[1]}" for k in sorted(new.keys() - old.keys())]
    out += [f"options: removed {k[0]} {k[1]}" for k in sorted(old.keys() - new.keys())]
    out += [f"options: changed {k[0]} {k[1]}" for k in sorted(new.keys() & old.keys()) if new[k] != old[k]]
    return out


def main() -> int:
    args = sys.argv[1:]
    try:
        new = snapshot()
    except Exception as e:  # network, registry or docs host down: not a drift
        print(f"fetch failed: {e}", file=sys.stderr)
        return 2
    if "--update" in args or not BASELINE.exists():
        BASELINE.write_text(json.dumps(new, indent=2, ensure_ascii=False) + "\n")
        print(f"baseline written: {len(new['pricing'])} pricing rows, {len(new['docs'])} docs pages, "
              f"{len(new['packages'])} packages")
        return 0
    lines = compare(json.loads(BASELINE.read_text()), new)
    try:
        lines += options_drift()
    except Exception as e:  # spec host down: not a drift
        print(f"fetch failed: {e}", file=sys.stderr)
        return 2
    report = "\n".join(lines) if lines else "No drift."
    if "--report" in args:
        Path(args[args.index("--report") + 1]).write_text(report + "\n")
    print(report)
    return 1 if lines else 0


if __name__ == "__main__":
    sys.exit(main())

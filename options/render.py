"""Write the spec tables of options/inventory.json into the site's options pages.

Each page holds the generated part between markers, once per language:
    <!-- options:begin search en -->  ...  <!-- options:end -->
Everything outside the markers is written by hand. An option's Status reads "measured"
with a link once a file in options/results/ lists it under "measured" as
{"endpoint": "/search", "option": "type"}.

Usage: python3 options/render.py [--check]
  --check  change nothing; exit 1 when a page differs from what would be written
           (scripts/check-docs.py runs this)

options/inventory.json 의 spec 표를 사이트의 옵션 페이지에 쓴다. 표지 사이만 생성하고
나머지는 손으로 쓴다. --check 는 쓰지 않고 차이만 확인한다.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
INV = ROOT / "options" / "inventory.json"
RESULTS = ROOT / "options" / "results"
DOCS = ROOT / "docs"
PRODUCTS = ["search", "contents", "answer", "agent", "websets", "monitors"]
ISSUES = {"search": 30, "contents": 31, "answer": 32, "agent": 33, "websets": 34, "monitors": 35}
NAMES = {"search": "Search", "contents": "Contents", "answer": "Answer", "agent": "Agent",
         "websets": "Websets", "monitors": "Monitors"}
MARK = re.compile(r"(<!-- options:begin (\w+) (en|ko) -->\n)(.*?)(<!-- options:end -->)", re.S)
HEAD = {
    "en": ("Option", "Type", "Default", "Limits", "Status"),
    "ko": ("옵션", "타입", "기본값", "제약", "상태"),
}
WORDS = {
    "en": {"required": "required", "deprecated": "deprecated", "nullable": "null allowed",
           "spec": "spec", "measured": "measured", "items": "items", "one_of": "one of",
           "open": "or another string", "count": "{} options", "read": "Spec read",
           "chars": "chars", "n_items": "items", "legacy": "legacy", "or": " or "},
    "ko": {"required": "필수", "deprecated": "폐기 예정", "nullable": "null 허용",
           "spec": "spec", "measured": "실측", "items": "항목", "one_of": "중 하나",
           "open": "또는 다른 문자열", "count": "옵션 {}개", "read": "spec 확인",
           "chars": "자", "n_items": "개", "legacy": "레거시", "or": " 또는 "},
}


def cell(s: str) -> str:
    return s.replace("|", "\\|")


def measured() -> dict:
    out = {}
    for f in sorted(RESULTS.glob("*.json")) if RESULTS.exists() else []:
        if f.name.startswith("."):  # ids awaiting deletion, not results / 삭제 대기 id, 결과 아님
            continue
        data = json.loads(f.read_text())
        for m in data.get("measured") or data.get("notes", {}).get("measured", []):
            out[(m["endpoint"], m["option"])] = f.name
    return out


def limits(o: dict, w: dict, lang: str) -> str:
    parts = []
    if "enum" in o:
        leg = o.get("legacyValues", {})
        vals = ", ".join(f"`{v}`" + (f" ({w['legacy']}" + (f" → `{leg[v]}`" if leg[v] else "") + ")" if v in leg else "")
                         for v in o["enum"])
        parts.append(f"{vals} {w['one_of']}" if lang == "ko" else f"one of {vals}")
        if o.get("openEnum"):
            parts[-1] += f" ({w['open']})"
    if "const" in o:
        parts.append(f"`{o['const']}`")
    for lo, hi, unit in (("minimum", "maximum", ""), ("minLength", "maxLength", "chars"),
                         ("minItems", "maxItems", "items")):
        u = {"chars": " " + w["chars"], "items": " " + w["n_items"]}.get(unit, "")
        if lo in o and hi in o:
            parts.append(f"{o[lo]}–{o[hi]}{u}")
        elif lo in o:
            parts.append(f"≥ {o[lo]}{u}")
        elif hi in o:
            parts.append(f"≤ {o[hi]}{u}")
    if "format" in o:
        parts.append(o["format"])
    for flag in ("required", "nullable", "deprecated"):
        if o.get(flag) and not (flag == "deprecated" and o.get("lifecycle")):
            parts.append(w[flag])
    if o.get("lifecycle"):
        rep = o.get("replacement")
        rep = rep if isinstance(rep, list) else [rep] if rep else []
        parts.append(w.get(o["lifecycle"], o["lifecycle"]) + (" → " + ", ".join(f"`{x}`" for x in rep) if rep else ""))
    return "; ".join(parts) or "—"


def summary(lang: str, inv: dict, done: dict) -> str:
    head = {"en": "| Product | Endpoints | Options | Deprecated | Measured | Issue |",
            "ko": "| 제품 | 엔드포인트 | 옵션 | 폐기 예정 | 실측 | 이슈 |"}[lang]
    # A table must follow a blank line: right after the begin comment, kramdown reads it as a paragraph.
    # 표는 빈 줄 뒤에 와야 한다. 시작 주석 바로 다음 줄이면 kramdown 이 문단으로 읽는다.
    lines = ["", head, "|---|---|---|---|---|---|"]
    tot = [0, 0, 0, 0]
    for p in PRODUCTS:
        eps = [e for e in inv["endpoints"] if e["product"] == p]
        opts = [(e["path"], o) for e in eps for o in e["options"]]
        dep = sum(1 for _, o in opts if o.get("deprecated") or o.get("lifecycle") == "deprecated")
        meas = sum(1 for path, o in opts if (path, o["path"]) in done)
        for i, n in enumerate((len(eps), len(opts), dep, meas)):
            tot[i] += n
        url = "{{ '/options/" + p + "/' | relative_url }}"
        lines.append(f"| [{NAMES[p]}]({url}) | {len(eps)} | {len(opts)} | {dep} | {meas} | "
                     f"[#{ISSUES[p]}](https://github.com/litkhai/notes-on-exa/issues/{ISSUES[p]}) |")
    lines.append("| **" + ("Total" if lang == "en" else "합계") + "** | " + " | ".join(f"**{n}**" for n in tot) + " | |")
    return "\n".join(lines) + "\n"


def table(product: str, lang: str, inv: dict, done: dict) -> str:
    if product == "summary":
        return summary(lang, inv, done)
    w = WORDS[lang]
    lines = [f"{w['read']}: {inv['read']} (`exa-spec.json` {inv['spec_version']})", ""]
    for e in inv["endpoints"]:
        if e["product"] != product:
            continue
        lines += [f"#### `{e['method']} {e['path']}` ({w['count'].format(len(e['options']))})", ""]
        lines.append("| " + " | ".join(HEAD[lang]) + " |")
        lines.append("|---|---|---|---|---|")
        for o in e["options"]:
            t = o["type"].replace("|", w["or"]) + (f" of {o['items']}" if o.get("items") and lang == "en" else
                             f" ({w['items']} {o['items']})" if o.get("items") else "")
            d = "—" if "default" not in o else f"`{json.dumps(o['default'], ensure_ascii=False)}`"
            f = done.get((e["path"], o["path"]))
            s = f"[{w['measured']}](https://github.com/litkhai/notes-on-exa/blob/main/options/results/{f})" if f else w["spec"]
            lines.append(f"| `{cell(o['path'])}` | {cell(t)} | {cell(d)} | {cell(limits(o, w, lang))} | {s} |")
        lines.append("")
    return "\n".join(lines)


def render(check: bool) -> list[str]:
    inv = json.loads(INV.read_text())
    done = measured()
    stale = []
    for product in ["summary"] + PRODUCTS:
        page = DOCS / ("options.md" if product == "summary" else f"options-{product}.md")
        if not page.exists():
            stale.append(f"{page.relative_to(ROOT)}: missing")
            continue
        text = page.read_text()
        found = {(m.group(2), m.group(3)) for m in MARK.finditer(text)}
        for lang in ("en", "ko"):
            if (product, lang) not in found:
                stale.append(f"{page.relative_to(ROOT)}: no options markers for {product} {lang}")
        new = MARK.sub(lambda m: m.group(1) + table(m.group(2), m.group(3), inv, done) + "\n" + m.group(5), text)
        if new != text:
            stale.append(f"{page.relative_to(ROOT)}: tables differ from options/inventory.json")
            if not check:
                page.write_text(new)
    return stale


def main() -> int:
    check = "--check" in sys.argv[1:]
    stale = render(check)
    if check:
        print("\n".join(stale) or "options pages match the inventory")
        return 1 if stale else 0
    print("\n".join(s for s in stale if "differ" not in s) or "written")
    return 1 if any("differ" not in s for s in stale) else 0


if __name__ == "__main__":
    sys.exit(main())

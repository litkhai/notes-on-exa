"""List every request option of the Exa API from its OpenAPI spec.

Reads https://exa.ai/docs/exa-spec.json (the docs name the spec the source of truth for
request and response shapes), walks the request body of each endpoint below, and writes
options/inventory.json: one entry per option path with type, default, enum, limits and
whether it is required. Descriptions are not copied; the pages say it in their own words.

Usage: python3 options/inventory.py [--spec FILE] [--check]
  --spec FILE  read a saved spec instead of fetching it
  --check      compare with options/inventory.json; exit 1 if options were added,
               removed or changed (used by scripts/drift.py)

spec 에서 엔드포인트별 요청 옵션을 모두 뽑아 options/inventory.json 에 쓴다.
설명 문구는 옮기지 않는다. --check 는 저장된 목록과 비교만 한다.
"""
from __future__ import annotations

import datetime
import hashlib
import json
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "options" / "inventory.json"
SPEC_URL = "https://exa.ai/docs/exa-spec.json"

# (product page, method, path). Batch is listed too; it is disabled for this team (#8).
# PATCH /monitors/{id} takes the create fields again, so it is not listed twice.
# (제품 페이지, 메서드, 경로). Batch 도 넣는다. 이 팀에는 꺼져 있다(#8).
# PATCH /monitors/{id} 는 생성 필드를 다시 받으므로 두 번 적지 않는다.
ENDPOINTS = [
    ("search", "post", "/search"),
    ("search", "post", "/findSimilar"),
    ("contents", "post", "/contents"),
    ("answer", "post", "/answer"),
    ("agent", "post", "/agent/runs"),
    ("monitors", "post", "/monitors"),
    ("contents", "post", "/batches"),
    ("websets", "post", "/v0/websets"),
    ("websets", "post", "/v0/websets/{webset}/searches"),
    ("websets", "post", "/v0/websets/{webset}/enrichments"),
    ("websets", "post", "/v0/websets/preview"),
    ("websets", "post", "/v0/imports"),
    ("websets", "post", "/v0/webhooks"),
    ("websets", "post", "/v0/monitors"),
]
KEEP = ("type", "default", "enum", "openEnum", "legacyValues", "minimum", "maximum", "minLength", "maxLength",
        "minItems", "maxItems", "format", "const", "deprecated")


def resolve(spec: dict, node, seen: tuple = ()):
    while isinstance(node, dict) and "$ref" in node:
        ref = node["$ref"]
        if ref in seen:
            return {"type": "object", "recursive": ref.rsplit("/", 1)[-1]}, seen
        seen = seen + (ref,)
        cur = spec
        for part in ref.lstrip("#/").split("/"):
            cur = cur[part]
        node = {**cur, **{k: v for k, v in node.items() if k != "$ref"}}
    return node, seen


def norm(spec: dict, node, seen: tuple = ()):
    """Resolve refs, merge allOf, unwrap `X | null`, turn a union of string consts into an enum.
    ref 해석, allOf 병합, `X | null` 풀기, 문자열 const 합집합은 enum 으로."""
    node, seen = resolve(spec, node, seen)
    if not isinstance(node, dict):
        return {}, seen
    if "allOf" in node:
        merged = {k: v for k, v in node.items() if k != "allOf"}
        props, req = dict(merged.get("properties", {})), list(merged.get("required", []))
        for sub in node["allOf"]:
            sub, _ = norm(spec, sub, seen)
            props.update(sub.get("properties", {}))
            req += sub.get("required", [])
            for k, v in sub.items():
                if k not in ("properties", "required") and k not in merged:
                    merged[k] = v
        merged["properties"], merged["required"] = props, req
        node = merged
    key = "oneOf" if "oneOf" in node else "anyOf" if "anyOf" in node else None
    if key:
        variants = [norm(spec, v, seen)[0] for v in node[key]]
        rest = {k: v for k, v in node.items() if k != key}
        nonnull = [v for v in variants if v.get("type") != "null"]
        if len(nonnull) < len(variants):
            rest["nullable"] = True
        consts = [v["const"] for v in nonnull if isinstance(v.get("const"), str)]
        plain = [v for v in nonnull if "const" not in v]
        if consts and all(set(v) <= {"type", "description", "title"} and v.get("type") == "string" for v in plain):
            out = {**rest, "type": "string", "enum": consts}
            legacy = {v["const"]: v.get("x-exa-replacement") for v in nonnull
                      if isinstance(v.get("const"), str) and v.get("x-exa-lifecycle") == "legacy"}
            if legacy:
                out["legacyValues"] = legacy
            if plain:
                out["openEnum"] = True
            return out, seen
        if len(nonnull) == 1:
            inner = nonnull[0]
            return {**inner, **{k: v for k, v in rest.items() if k not in ("type",)}}, seen
        rest["variants"] = nonnull
        node = rest
    return node, seen


def tname(node) -> str:
    if "variants" in node:
        return "|".join(dict.fromkeys(tname(v) for v in node["variants"]))
    t = node.get("type")
    if isinstance(t, list):
        return "|".join(x for x in t if x != "null")
    return t or ("const" if "const" in node else "object" if "properties" in node else "any")


def walk(spec, node, path, required, out, seen=()):
    node, seen = norm(spec, node, seen)
    if path:
        entry = {"path": path, "required": required, "type": tname(node)}
        for k in KEEP:
            if k in node and k != "type":
                entry[k] = node[k]
        if node.get("nullable"):
            entry["nullable"] = True
        if node.get("x-exa-lifecycle"):
            entry["lifecycle"] = node["x-exa-lifecycle"]
            if node.get("x-exa-replacement"):
                entry["replacement"] = node["x-exa-replacement"]
        if node.get("type") == "array":
            item, _ = norm(spec, node.get("items", {}), seen)
            entry["items"] = tname(item)
            if "enum" in item:
                entry["enum"] = item["enum"]
        if node.get("recursive"):
            entry["recursive"] = node["recursive"]
        prev = next((o for o in out if o["path"] == path), None)
        if prev is None:
            out.append(entry)
        elif "const" in entry and ("const" in prev or "enum" in prev):
            # the same field in another variant: collect its values. 다른 변형의 같은 필드: 값을 모은다.
            vals = prev.pop("enum", None) or [prev.pop("const")]
            if entry["const"] not in vals:
                vals.append(entry["const"])
            prev["enum"] = vals
    walk_children(spec, node, path, out, seen)


def walk_children(spec, node, path, out, seen):
    req = set(node.get("required", []))
    for name, sub in node.get("properties", {}).items():
        walk(spec, sub, f"{path}.{name}" if path else name, name in req, out, seen)
    if node.get("type") == "array":
        item, s2 = norm(spec, node.get("items", {}), seen)
        if item.get("properties") or item.get("variants"):
            walk_children(spec, item, path + "[]", out, s2)
    for v in node.get("variants", []):
        if not (v.get("properties") or v.get("variants")):
            continue
        const = v.get("properties", {}).get("type", {}).get("const")
        if const is None:
            t, _ = norm(spec, v.get("properties", {}).get("type", {}), seen)
            const = (t.get("enum") or [None])[0] if t.get("enum") and len(t["enum"]) == 1 else None
        sub = f"{path}[type={const}]" if const and not path else path
        walk_children(spec, v, sub, out, seen)


def build(spec: dict) -> dict:
    endpoints = []
    for product, method, path in ENDPOINTS:
        op = spec["paths"][path][method]
        body = op.get("requestBody", {}).get("content", {}).get("application/json", {}).get("schema")
        options: list[dict] = []
        if body:
            walk_children(spec, norm(spec, body)[0], "", options, ())
        endpoints.append({"product": product, "method": method.upper(), "path": path,
                          "operationId": op.get("operationId"), "options": options})
    return {"spec_url": SPEC_URL, "spec_version": spec.get("info", {}).get("version"),
            "endpoints": endpoints}


def main() -> int:
    args = sys.argv[1:]
    if "--spec" in args:
        raw = Path(args[args.index("--spec") + 1]).read_bytes()
    else:
        req = urllib.request.Request(SPEC_URL, headers={"User-Agent": "notes-on-exa-options"})
        with urllib.request.urlopen(req, timeout=60) as r:
            raw = r.read()
    inv = build(json.loads(raw))
    if "--check" in args:
        old = json.loads(OUT.read_text())
        diff = []
        for a, b in zip([old], [inv]):
            olds = {(e["path"], o["path"]): o for e in a["endpoints"] for o in e["options"]}
            news = {(e["path"], o["path"]): o for e in b["endpoints"] for o in e["options"]}
            diff += [f"added   {k[0]} {k[1]}" for k in news.keys() - olds.keys()]
            diff += [f"removed {k[0]} {k[1]}" for k in olds.keys() - news.keys()]
            diff += [f"changed {k[0]} {k[1]}" for k in news.keys() & olds.keys() if news[k] != olds[k]]
        print("\n".join(sorted(diff)) or "no change")
        return 1 if diff else 0
    inv = {"read": datetime.date.today().isoformat(), "spec_sha256": hashlib.sha256(raw).hexdigest(), **inv}
    OUT.write_text(json.dumps(inv, ensure_ascii=False, indent=2) + "\n")
    n = sum(len(e["options"]) for e in inv["endpoints"])
    for e in inv["endpoints"]:
        print(f"  {e['method']:5} {e['path']:40} {len(e['options']):4}")
    print(f"  -> {OUT.relative_to(ROOT)}  {n} options, spec {inv['spec_version']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

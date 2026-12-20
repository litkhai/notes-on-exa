"""Render terminal-style PNGs of a lab's details from its result file (numbers unchanged).

  python3 scripts/render-detail-shots.py monitors   contents/results/06-monitors-webhooks.json
  python3 scripts/render-detail-shots.py exa-js     integrations/results/06-exa-js.json
  python3 scripts/render-detail-shots.py drift      <report written by drift.py --report>

Output: docs/assets/shots/detail-<name>.png, with the same look as render-shots.py.
결과 파일의 세부 내용을 render-shots.py 와 같은 터미널 모양 PNG 로 만든다(숫자는 그대로).
"""
from __future__ import annotations

import html
import importlib.util
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("rs", ROOT / "scripts" / "render-shots.py")
rs = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rs)
e = html.escape


def shoot(name: str, title: str, lines: list[str]) -> None:
    doc = (f'<!doctype html><meta charset="utf-8"><style>{rs.CSS}</style><div class="win"><div class="bar">'
           f'<i></i><i></i><i></i><span>{e(title)}</span></div><pre>{chr(10).join(lines)}</pre></div>')
    height = 60 + 22 * len(lines) + 20
    png = rs.OUT / f"detail-{name}.png"
    with tempfile.NamedTemporaryFile("w", suffix=".html", delete=False) as f:
        f.write(doc); tmp = f.name
    subprocess.run([rs.CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars",
                    "--force-device-scale-factor=1", f"--window-size=980,{height}",
                    f"--screenshot={png}", f"file://{tmp}"], check=True, capture_output=True)
    os.unlink(tmp)
    print(png.relative_to(ROOT), file=sys.stderr)


def monitors(path: str) -> None:
    n = json.loads(Path(path).read_text())["notes"]
    L = ['<span class="p">$</span> <span class="h">vercel logs -p &lt;receiver&gt; --json</span>  '
         '<span class="dim"># lines the receiver logged</span>']
    for d in n["deliveries"]:
        ok = '<span class="ok">verified</span>' if d["verified"] else '<span class="err">rejected</span>'
        L.append(f'  {e(d["at"][11:19])}  {ok}  {e(str(d["type"] or "(curl probe)")):<24} '
                 f'secret #{d["secretIndex"] if d["secretIndex"] is not None else "-"}  '
                 f'results {d["results"] if d["results"] is not None else "-":>2}  '
                 f'content {e(str(d["contentType"] or "-")):<6}  {d["bytes"]:>6} B  {e(d["region"] or "")}')
    L += ["", '<span class="p">$</span> <span class="h">GET /monitors/{id}/runs/{runId}</span>']
    for k, r in n["runs"].items():
        rep = r.get("repeated_urls")
        L.append(f'  {k}  <span class="ok">{e(r["status"])}</span>  {r["wall_s"]:>5} s  results {r["results"]}  '
                 f'content {e(r["content_type"]):<4}  grounding {len(r["grounding"])}  '
                 f'cost field {"none" if r["cost"] is None else r["cost"]}'
                 + (f'  <span class="c">repeated from A1: {len(rep)}</span>' if rep is not None else ""))
    a = n["A_after"]
    L += ["", f'  <span class="dim">monitor A after runs: status {e(a["status"])}, nextRunAt {e(str(a["nextRunAt"]))}</span>',
          f'  <span class="dim">monitors left after delete: {n["monitors_left"]}</span>']
    shoot("monitors", "notes-on-exa · contents 06 · Monitors webhooks and runs", L)


def exajs(path: str) -> None:
    n = json.loads(Path(path).read_text())["notes"]
    L = [f'<span class="p">$</span> <span class="h">python3 integrations/labs.py 06</span>  '
         f'<span class="dim"># exa-js {e(n["exaJs"])}, node {e(n["node"])}</span>',
         f'  <span class="dim">{"case":<32} {"SDK body":<44} {"chars":>7} {"cost":>7}  same as plain</span>']
    for c in n["cases"]:
        body = {k: v for k, v in c["sdkBody"].items() if k not in ("query", "urls")}
        bj = json.dumps(body, separators=(",", ":"))
        bj = bj if len(bj) <= 44 else bj[:43] + "…"
        name = c["name"][:32]
        L.append(f'  {e(f"{name:<32}")} {e(f"{bj:<44}")} {c["sdk"]["chars"]:>7} '
                 f'<span class="c">${c["sdk"]["cost"]:.3f}</span>  '
                 + ('<span class="ok">yes</span>' if c["sameUrls"] and c["sdk"]["cost"] == c["plain"]["cost"] else '<span class="err">no</span>'))
    L += ["", f'  <span class="dim">headers sent: {e(", ".join(n["cases"][0]["sdkHeaders"]))} '
              f'(User-Agent {e(n["cases"][0]["userAgent"])})</span>']
    shoot("exa-js", "notes-on-exa · integrations 06 · exa-js against plain HTTP", L)


def drift(path: str) -> None:
    L = ['<span class="p">$</span> <span class="h">python3 scripts/drift.py</span>  '
         '<span class="dim"># baseline edited by hand to check the check fires</span>']
    for line in Path(path).read_text().splitlines():
        cls = "h" if line.startswith("###") else ("err" if "removed" in line else ("ok" if "added" in line else ""))
        L.append(f'  <span class="{cls}">{e(line)}</span>' if cls else f"  {e(line)}")
    L += ['<span class="dim">exit 1</span>', "",
          '<span class="p">$</span> <span class="h">python3 scripts/drift.py</span>  <span class="dim"># real baseline</span>',
          "  No drift.", '<span class="dim">exit 0</span>']
    shoot("drift", "notes-on-exa · scripts/drift.py · fault injected, then the real baseline", L)


def _fit(s: str, n: int) -> str:
    """Cut and pad to n terminal columns; East Asian wide characters take two."""
    import unicodedata
    w = lambda ch: 2 if unicodedata.east_asian_width(ch) in "WF" else 1
    out, used = "", 0
    for ch in s:
        if used + w(ch) > n - 1 and sum(map(w, s)) > n:
            out += "…"; used += 1; break
        out += ch; used += w(ch)
    return out + " " * max(0, n - used)


def _host(u: str) -> str:
    return u.split("/")[2] if "//" in u else u


def _cmd(lab: str, note: str = "") -> str:
    return (f'<span class="p">$</span> <span class="h">python3 integrations/labs.py {lab}</span>'
            + (f'  <span class="dim"># {e(note)}</span>' if note else ""))


def mcp(path: str) -> None:
    n = json.loads(Path(path).read_text())["notes"]
    s = n["server"]
    L = [_cmd("01", "no key sent" if not n["key_sent"] else "key sent"),
         f'  initialize   server {e(s["name"])} {e(s["version"])}, protocol {e(n["protocolVersion"])}, '
         f'session header {"yes" if n["session_header"] else "no"}  <span class="dim">{n["init_ms"]} ms</span>',
         f'  tools/list   <span class="dim">{n["list_ms"]} ms</span>']
    for tl in n["tools"]:
        L.append(f'    <span class="ok">{e(tl["name"]):<16}</span> ({e(", ".join(tl["args"]))})')
    L.append("")
    for c in n["calls"]:
        err = '<span class="err">isError: true</span>' if c["isError"] else '<span class="ok">ok</span>'
        L.append(f'  tools/call {e(c["tool"])} "{e(c["query"])}"  {err}  {c["text_chars"]:>5} chars  '
                 f'{len(c["urls"])} URLs  <span class="dim">{c["client_ms"]} ms</span>')
    shoot("mcp", "notes-on-exa · integrations 01 · Exa MCP without a key", L)


def tooluse(path: str) -> None:
    n = json.loads(Path(path).read_text())["notes"]
    L = [_cmd("02", "Claude tool runner, one web_search tool backed by Exa /search"),
         f'  <span class="dim">{"question":<46} {"turns":>5} {"srch":>4} {"in tok":>6} {"out":>4} {"Exa":>7} {"model":>7} {"wall":>6}</span>']
    for r in n["rows"]:
        L.append(f'  {e(_fit(r["question"], 46))} {r["turns"]:>5} {r["searches"]:>4} {r["input_tokens"]:>6} {r["output_tokens"]:>4} '
                 f'<span class="c">${r["exa_cost"]:.3f}</span> ${r["model_cost"]:.4f} {r["wall_s"]:>5}s')
    for r in n["rows"]:
        L.append(f'  <span class="dim">search: "{e(r["search_log"][0]["query"])}" → {len(r["search_log"][0]["results"])} results</span>')
    L.append(f'  <span class="dim">model {e(n["rows"][0]["model"])}, effort {e(n["rows"][0]["effort"])}; answers cite the URLs they used</span>')
    shoot("tool-use", "notes-on-exa · integrations 02 · Claude tool use with Exa", L)


def langfuse(path: str) -> None:
    n = json.loads(Path(path).read_text())["notes"]
    f = n["fee_model"]
    L = [_cmd("03", "local Langfuse, one search tool + one search-fee generation per search"),
         f'  fee model {e(f["name"])}: ${f["requests"]} per request',
         f'  <span class="dim">{"query":<48} {"status":>6} {"ms":>5} {"costDollars":>11}</span>']
    for r in n["rows"]:
        L.append(f'  {e(f"{r[chr(113)+chr(117)+chr(101)+chr(114)+chr(121)]:<48}")} {r["status"]:>6} {r["client_ms"]:>5} <span class="c">{r["costDollars"]:>11.3f}</span>')
    L += ["", f'  read back {n["observations_read"]} observations through the public API',
          f'  Langfuse fee total  <span class="c">${n["langfuse_fee_total"]:.3f}</span>   Exa costDollars total  <span class="c">${n["exa_costDollars_total"]:.3f}</span>  '
          + ('<span class="ok">equal</span>' if abs(n["langfuse_fee_total"] - n["exa_costDollars_total"]) < 1e-9 else '<span class="err">differ</span>'),
          f'  control tool observation with cost_details: stored cost {e(str(n["control_costs"]))}']
    shoot("langfuse", "notes-on-exa · integrations 03 · Tracing search fees in Langfuse", L)


def vercel(path: str) -> None:
    n = json.loads(Path(path).read_text())["notes"]
    L = [f'<span class="p">$</span> <span class="h">curl -H "authorization: Bearer $LAB04_TOKEN" $LAB04_URL</span>  '
         f'<span class="dim"># {e(n["package"])}</span>',
         f'  <span class="dim">{"question":<46} {"steps":>5} {"srch":>4} {"chars":>6} {"Exa":>7} {"ms":>6} region</span>']
    for r in n["rows"]:
        L.append(f'  {e(_fit(r["question"], 46))} {r["steps"]:>5} {r["searches"]:>4} {sum(r["resultChars"]):>6} '
                 f'<span class="c">${sum(r["exaCost"]):.3f}</span> {r["ms"]:>6} {e(r["region"])}')
    L += ["", f'  without the token: <span class="err">{n["no_token_status"]}</span>',
          '  <span class="dim">deployment removed after the run</span>']
    shoot("vercel", "notes-on-exa · integrations 04 · AI SDK on Vercel", L)


def openai(path: str) -> None:
    n = json.loads(Path(path).read_text())["notes"]
    L = ['<span class="p">$</span> <span class="h">python3 integrations/labs.py 05</span>  '
         '<span class="dim"># OpenAI client, base_url https://api.exa.ai</span>']
    for r in n["rows"]:
        st = f'<span class="ok">{r["status"]}</span>' if r["status"] == 200 else f'<span class="err">{r["status"]}</span>'
        L.append(f'  chat.completions model={e(r["model"]):<13} {st}  <span class="dim">{r["client_ms"]} ms</span>  keys: {e(", ".join(r["keys"]))}')
        if r["status"] == 200:
            L.append(f'    citations {r["citations"]}, usage {e(json.dumps(r["usage"]))}, costDollars {e(str(r["costDollars"]))}')
        else:
            L.append(f'    tag <span class="err">{e(r["error"]["tag"])}</span>')
    shoot("openai", "notes-on-exa · integrations 05 · OpenAI SDK compatibility", L)


def exapy(path: str) -> None:
    n = json.loads(Path(path).read_text())["notes"]
    L = [_cmd("07", f'exa-py {n["exaPy"]}, python {n["python"]}'),
         f'  <span class="dim">{"case":<32} {"SDK body":<44} {"chars":>7} {"cost":>7}  same as plain</span>']
    for c in n["cases"]:
        body = {k: v for k, v in c["sdkBody"].items() if k not in ("query", "urls")}
        bj = json.dumps(body, separators=(",", ":"))
        bj = bj if len(bj) <= 44 else bj[:43] + "…"
        name = c["name"][:32]
        same = c.get("sameUrls", True) and c["sdk"]["cost"] == c["plain"]["cost"]
        L.append(f'  {e(f"{name:<32}")} {e(f"{bj:<44}")} {c["sdk"]["chars"] or 0:>7} '
                 f'<span class="c">${c["sdk"]["cost"]:.3f}</span>  '
                 + ('<span class="ok">yes</span>' if same else '<span class="err">no</span>'))
    L += ["", f'  <span class="dim">headers sent: {e(", ".join(n["cases"][0]["sdkHeaders"]))} '
              f'(User-Agent {e(n["cases"][0]["userAgent"])})</span>']
    shoot("exa-py", "notes-on-exa · integrations 07 · exa-py against plain HTTP", L)


def frameworks(path: str) -> None:
    n = json.loads(Path(path).read_text())["notes"]
    L = [_cmd("08", "each retriever once, no LLM, then the same body with urllib")]
    for r in n["runs"]:
        v = ", ".join(f"{k} {x}" for k, x in r["versions"].items())
        w = r["wrapper"]
        L += ["", f'  <span class="h">{e(r["framework"])}</span>  <span class="dim">{e(v)}</span>',
              f'    {e(r["call"])}',
              f'    body sent  {e(json.dumps({k: x for k, x in r["sdkBody"].items() if k != "query"}, separators=(",", ":")))}',
              f'    User-Agent {e(r["userAgent"])} · HTTP calls {r["httpCalls"]} · documents {w["documents"]} · '
              + (f'page chars {e(str(w["page_content_chars"]))}' if "page_content_chars" in w else f'text chars {e(str(w.get("text_chars")))}'),
              f'    metadata keys {e(str(w.get("metadata_keys")))}',
              f'    plain repeat: <span class="c">${r["plain"]["cost"]:.3f}</span>, same URLs '
              + ('<span class="dim">n/a: documents carry no URL</span>' if not any(w["urls"])
                 else '<span class="ok">yes</span>' if r["sameUrls"] else '<span class="err">no</span>')]
        for wn in r.get("pythonWarnings") or []:
            L.append(f'    <span class="err">{e(wn.split(" Use ")[0])}</span>')
    shoot("frameworks", "notes-on-exa · integrations 08 · LangChain and LlamaIndex", L)


def apiclients(path: str) -> None:
    d = json.loads(Path(path).read_text())
    L = ['<span class="p">$</span> <span class="h">python3 integrations/api-clients/lab.py run</span>  '
         f'<span class="dim"># spec sha256 {e(d["spec_sha256_16"])}…, newman and bru</span>']
    names = [r["name"] for r in d["clients"]["postman"]["requests"]]
    L.append(f'  <span class="dim">{"request":<18} {"Postman (newman)":<22} {"Bruno (bru)":<22}</span>')
    by = {k: {r["name"]: r for r in v["requests"]} for k, v in d["clients"].items()}
    def cell(r):
        ok = all(t["passed"] for t in r.get("tests", []))
        s = f'{r["status"]} {"pass" if ok else "fail"}'
        return f'<span class="{"ok" if ok else "err"}">{e(f"{s:<22}")}</span>'
    for nm in names:
        L.append(f'  {e(f"{nm:<18}")} {cell(by["postman"][nm])} {cell(by["bruno"][nm])}')
    for k, v in d["clients"].items():
        L.append(f'  <span class="dim">{k}: exit {v["exit_code"]}, {v["wall_s"]} s, ${v["cost"]:.3f}, agent polls {v["agent_polls"]}</span>')
    shoot("api-clients", "notes-on-exa · integrations 10 · Postman and Bruno from the OpenAPI spec", L)


if __name__ == "__main__":
    {"monitors": monitors, "exa-js": exajs, "drift": drift, "mcp": mcp, "tool-use": tooluse,
     "langfuse": langfuse, "vercel": vercel, "openai": openai, "exa-py": exapy, "frameworks": frameworks,
     "api-clients": apiclients}[sys.argv[1]](sys.argv[2])

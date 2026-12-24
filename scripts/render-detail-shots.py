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
                 + ('<span class="err">no</span>' if not c["sameUrlSet"] or c["sdk"]["cost"] != c["plain"]["cost"]
                    else '<span class="ok">yes</span>' if c["sameUrls"] else '<span class="c">yes, other order</span>'))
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


def _calls(n: dict) -> list[str]:
    L = []
    for c in n["calls"]:
        if c["host"] == "exa":
            b = {k: v for k, v in (c.get("body") or {}).items() if k != "query"}
            L.append(f'    <span class="h">exa</span>       {e(c["method"])} {e(c["path"]):<10} {c["status"]}  '
                     f'<span class="c">${c.get("costDollars") or 0:.3f}</span>  {e(_fit(json.dumps(b, separators=(",", ":")), 58))}')
            L.append(f'                <span class="dim">query: {e(_fit((c.get("body") or {}).get("query", ""), 70))}</span>')
        else:
            u = c.get("usage") or {}
            if c["path"].endswith("count_tokens"):
                L.append(f'    <span class="dim">anthropic POST {e(c["path"])} {c["status"]}</span>')
                continue
            cw = u.get("cache_creation_input_tokens") or 0
            cr = u.get("cache_read_input_tokens") or 0
            L.append(f'    <span class="h">anthropic</span> POST /v1/messages {c["status"]}  in {u.get("input_tokens")}'
                     + (f' · cache write {cw}' if cw else "") + (f' · cache read {cr}' if cr else "")
                     + f' · out {u.get("output_tokens")}  <span class="dim">stream {c.get("stream")}</span>')
    return L


def agentfw(path: str) -> None:
    d = json.loads(Path(path).read_text()); n = d["notes"]
    num = d["lab"].split("-")[0]
    v = ", ".join(f"{k} {x}" for k, x in n["versions"].items())
    L = [_cmd(num, f'{n["framework"]}, model {n["model"]}'), f'  <span class="dim">{e(v)} · Python {e(n["python"])}</span>',
         f'  <span class="dim">{e(_fit(n["setup"], 92))}</span>', ""]
    L += _calls(n)
    cl = n["claude"]
    L += ["", f'  Exa <span class="c">${n["exa_cost"]:.3f}</span> · Claude {cl["requests"]} requests, '
              f'<span class="c">${cl["cost_usd_list_price"]:.3f}</span> at list price · {n["seconds"]} s',
          f'  <span class="dim">answer:</span> {e(_fit((n["answer"] or "").split(chr(10))[0], 86))}']
    shoot(f"agentfw-{n['framework']}", f'notes-on-exa · integrations {num} · {n["framework"]} with Exa', L)


def assisttools(path: str) -> None:
    n = json.loads(Path(path).read_text())["notes"]
    L = [_cmd("14", "the guide's two tools, Claude via the anthropic SDK")]
    for r in n["answer"]:
        L += ["", f'  <span class="h">Q</span> {e(_fit(r["question"], 88))}']
        for t in r["tool_calls"]:
            L.append(f'    <span class="h">{e(t["tool"])}</span> {e(_fit(json.dumps(t["input"], separators=(",", ":")), 80))}')
            head = t["result_head"].split(chr(10))
            err = next((h for h in head if h.startswith("ERROR")), None)
            L.append(f'      <span class="{"err" if err else "dim"}">-> {e(_fit(err or " | ".join(head[:3]), 84))}</span>')
        L.append(f'    <span class="dim">answer:</span> {e(_fit(r["answer"].split(chr(10))[0], 84))}')
    cl = n["claude"]
    L += ["", f'  Exa <span class="c">${n["exa_cost"]:.3f}</span> · Claude {cl["requests"]} requests, <span class="c">${cl["cost_usd_list_price"]:.3f}</span>']
    shoot("assistant-tools", "notes-on-exa · integrations 14 · Search and fetch tools for assistants", L)


def n8n(path: str) -> None:
    n = json.loads(Path(path).read_text())["notes"]
    L = ['<span class="p">$</span> <span class="h">integrations/n8n/run.sh</span>  <span class="dim"># n8n in Docker, CLI only</span>',
         f'  <span class="dim">{e(_fit("n8n " + n["n8n"], 92))}</span>', f'  <span class="dim">{e(_fit(n["node_package"], 92))}</span>', ""]
    for name, nd in n["nodes"].items():
        L.append(f'  <span class="h">{e(name)}</span>  {e(nd["status"])} · {nd["ms"]} ms · {nd["items"]} item(s)')
        for it in nd["output"][:3]:
            if "content" in it:
                import textwrap
                L += [f'    {e(x)}' for x in textwrap.wrap(it["content"], 84)]
                for g in it.get("grounding") or []:
                    L.append(f'    <span class="dim">grounding: {len(g["citations"])} citations, confidence {e(g.get("confidence"))}</span>')
            elif "url" in it:
                L.append(f'    <span class="dim">{e(_fit(it.get("title") or "", 46))}</span>  {e(_fit(_host(it["url"]) + "/…", 36))}')
    L += ["", f'  <span class="dim">{e(n["dashboard"])}</span>']
    shoot("n8n", "notes-on-exa · integrations 15 · n8n with the Exa node", L)


def payments(path: str) -> None:
    n = json.loads(Path(path).read_text())["notes"]
    L = [_cmd("16", "keyless POST, no payment header sent")]
    for r in n["rows"]:
        pr = r["decoded"]["payment-required"]
        L += ["", f'  <span class="h">POST {e(r["path"])}</span>  <span class="err">{r["status"]}</span>  tag {e(r["response"].get("tag"))}',
              f'    <span class="dim">payment-required (x402 v{pr["x402Version"]}), extensions: {e(", ".join(pr.get("extensions") or {}))}</span>']
        for a in pr["accepts"]:
            L.append(f'    x402  {e(a["network"][:24]):<24} {e(a["extra"].get("acceptId", "")):<24} '
                     f'<span class="c">${int(a["amount"]) / 1e6:.3f}</span>  timeout {a["maxTimeoutSeconds"]} s')
        w = r["headers"].get("www-authenticate", "")
        meth = w.split('method="')[1].split('"')[0] if 'method="' in w else "?"
        L.append(f'    MPP   WWW-Authenticate: Payment method="{e(meth)}" intent="charge"')
    shoot("payments-402", "notes-on-exa · integrations 16 · the 402 challenge for x402, MPP and AgentKit", L)


def aigateway(path: str) -> None:
    n = json.loads(Path(path).read_text())["notes"]
    L = ['<span class="p">$</span> <span class="h">node integrations/ai-gateway/lab.mjs ' + e(n["model"]) + '</span>  <span class="dim"># gateway.tools.exaSearch</span>',
         f'  <span class="dim">ai {e(n["versions"]["ai"])}, @ai-sdk/gateway {e(n["versions"]["@ai-sdk/gateway"])} · auth {e(n["auth"])}</span>']
    for a in n["earlier_attempts"]:
        L.append(f'  <span class="err">{e(a["model"])}: {a["status"]} {e(a["message"])}</span>')
    for r in n["runs"]:
        L += ["", f'  <span class="h">{e(r["label"])}</span>  <span class="dim">{r["seconds"]} s</span>']
        for s, g in zip(r["steps"], r["generationInfo"]):
            for t in s["toolCalls"]:
                L.append(f'    model asked  {e(_fit(json.dumps({k: v for k, v in t["input"].items() if k != "query"}, separators=(",", ":")), 62))}')
            for t in s["toolResults"]:
                hl = sum(x["highlightChars"] for x in t["results"]); tx = sum(x["textChars"] for x in t["results"])
                L.append(f'    exa ran      {len(t["results"])} results, text {tx:,} chars, highlights {hl:,} chars · '
                         f'<span class="c">${t["costDollars"]["total"]:.3f}</span>')
            legs = ", ".join(str(a["toolLoopLegIndex"]) for a in s["gateway"]["providerAttempts"])
            L.append(f'    gateway      legs {legs} · {g["promptTokens"]:,} in, {g["completionTokens"] + g["reasoningTokens"]} out · '
                     f'<span class="c">${g["totalCost"]:.6f}</span>')
        L.append(f'    <span class="dim">answer:</span> {e(_fit(r["answer"].split(chr(10))[0], 84))}')
    cb, cl = n["creditsBefore"], n["creditsLater"]
    L += ["", f'  credits: balance {e(cb["balance"])} -> {e(cl["balance"])}, totalUsed {e(cb["totalUsed"])} -> {e(cl["totalUsed"])}',
          f'  <span class="dim">Exa request history: neither request listed; the gateway calls Exa with its own account</span>']
    shoot("ai-gateway", "notes-on-exa · integrations 21 · Exa through Vercel AI Gateway", L)


def monitorweek(path: str) -> None:
    n = json.loads(Path(path).read_text())["notes"]
    L = ['<span class="p">$</span> <span class="h">python3 contents/labs.py 08 stop</span>  '
         '<span class="dim"># GET /monitors/{id}/runs, then DELETE</span>']
    total = 0
    for i, r in enumerate(n["runs"], 1):
        res = r["results"]; total += len(res)
        hl = sum(1 for x in res if x["highlights"])
        rep = r["repeats_earlier_url"]
        L.append(f'  run {i}  {e(r["startedAt"][:10])} {e(r["startedAt"][11:19])}  <span class="ok">{e(r["status"])}</span>  '
                 f'{r["durationMs"] / 1000:>5.1f} s  results {len(res)}  with highlights {hl}  '
                 + (f'<span class="c">repeats {rep}</span>' if rep else 'repeats 0'))
        L.append(f'         <span class="dim">{e(res[0]["url"][:96])}</span>')
    L += ["", f'  {len(n["runs"])} runs, {total} results, {len({x["url"] for r in n["runs"] for x in r["results"]})} distinct URLs',
          f'  <span class="dim">DELETE /monitors/{{id}}</span>  <span class="ok">{n["delete"]["status"]}</span>']
    shoot("monitor-week", "notes-on-exa · contents 08 · a daily monitor for a week (UTC)", L)


def urlmonitor(path: str) -> None:
    n = json.loads(Path(path).read_text())["notes"]
    L = ['<span class="p">$</span> <span class="h">python3 contents/labs.py 10 start</span>  '
         '<span class="dim"># then 10 check, 10 check, 10 stop (times UTC)</span>']
    for i, r in enumerate(n["runs"], 1):
        L += ["", f'  <span class="h">run {i}</span>  {e(r["createdAt"][11:19])}  <span class="ok">{e(r["status"])}</span>  '
                  f'{r["durationMs"] / 1000:.1f} s']
        for x in r["results"]:
            prev = x["previousFetchedAt"]
            against = ("none (baseline)" if not prev else "the same copy" if prev == x["fetchedAt"]
                       else f"copy of {prev[11:19]}")
            L.append(f'    {e(_fit(x["url"].split("//")[1], 38)):<38}  fetched {e(x["fetchedAt"][11:19])}  vs {against:<17}  '
                     + (f'<span class="c">changed</span>: +{x["lines_added"]} -{x["lines_removed"]} lines'
                        if x["hasChange"] else '<span class="dim">no change</span>'))
            if x["hasChange"]:
                L.append(f'      <span class="dim">summary {x["content_chars"]:,} chars, diff {x["diff_chars"]:,} chars</span>')
    L += ["", f'  <span class="dim">DELETE /monitors/{{id}}</span>  <span class="ok">{n["delete"]["status"]}</span>']
    shoot("url-monitor", "notes-on-exa · contents 10 · a URL monitor", L)


def agentbrowse(path: str) -> None:
    n = json.loads(Path(path).read_text())["notes"]
    L = ['<span class="p">$</span> <span class="h">python3 agent/labs.py 10</span>  '
         '<span class="dim"># effort auto, maxCostDollars 1, the same question twice</span>']
    for name, r in n["rows"].items():
        c, sc = r["costDollars"], r["score"]
        L += ["", f'  <span class="h">browse {name}</span>  <span class="ok">{e(r["status"])}</span>  {r["run_s"]} s  '
                  f'{e(r["stopReason"])}']
        for x in r["steps"]:
            ev = x["event"].removeprefix("agent_run.")
            if ev == "output_item.added" and x["tool"] != "finish":
                L.append(f'    {x["s"]:>5} s  calls <span class="c">{e(x["tool"])}</span>')
            elif ev == "source.added":
                L.append(f'    {x["s"]:>5} s  read  {e(_fit(x["url"].split("//")[1], 84))}')
            elif ev == "tool.code_started":
                L.append(f'    {x["s"]:>5} s  runs code')
            elif ev == "completed":
                L.append(f'    {x["s"]:>5} s  completed')
        L.append(f'    <span class="ok">{sc["total"]} of {sc["possible"]} fields correct</span>  compute ${c["agentCompute"]:.4f}  '
                 f'searches {r["usage"]["searches"]}  browse {"-" if "browse" not in c else "$%.4f" % c["browse"]}  '
                 f'total ${c["total"]:.4f}')
    shoot("agent-browse", "notes-on-exa · agent 10 · browse off and on", L)


def cliagents(path: str) -> None:
    """Integrations 17-19: each run's calls to Claude and Exa, from the proxy's record."""
    d = json.loads(Path(path).read_text()); n = d["notes"]
    num, slug = d["lab"].split("-", 1)
    v = ", ".join(f"{k} {x}" for k, x in n["versions"].items())
    L = [f'<span class="p">$</span> <span class="h">integrations/cli-agents/run.sh</span>', f'  <span class="dim">{e(v)} · {e(n["model"])}</span>']
    for r in n["runs"].values():
        L += ["", f'  <span class="h">{e(r["setup"])}</span>']
        for c in r["calls"]:
            if c["kind"] == "anthropic":
                u = c["usage"]
                tok = (u.get("input_tokens") or 0) + (u.get("cache_creation_input_tokens") or 0) + (u.get("cache_read_input_tokens") or 0)
                asks = ", ".join(t["name"] for t in c["tool_calls"]) or c["stop_reason"]
                L.append(f'    claude  in {tok:>6,}  out {u.get("output_tokens"):>4}  <span class="c">${c["cost"]:.4f}</span>  -> {e(asks)}')
            elif c["kind"] == "exa":
                b = {k: x for k, x in (c.get("body") or {}).items() if k not in ("query", "urls")}
                L.append(f'    <span class="ok">exa</span>     POST {e(c["path"]):<10} {c["status"]}  <span class="c">${c["cost"]:.3f}</span>  '
                         f'{e(_fit(json.dumps(b, separators=(",", ":")), 62))}')
            else:
                rpc = "".join(x["method"] + (f' {x["tool"]}' if x.get("tool") else "") for x in c["rpc"]) or c["method"]
                L.append(f'    <span class="ok">exa mcp</span> {e(_fit(rpc, 30))} <span class="{"err" if c["status"] >= 400 else "dim"}">{c["status"]}</span>  '
                         f'<span class="dim">{"key sent" if c["key_header"] else "no key"}</span>')
        pages = sum(k for h, k in r["other_hosts"].items() if any(x in h for x in ("wikipedia", "startpage", "mojeek", "brave", "yahoo", "duckduckgo", "grokipedia")))
        if pages:
            L.append(f'    <span class="err">other</span>   {pages} requests to general search sites, none to Exa')
        L.append(f'    <span class="dim">{r["seconds"]} s · Exa ${r["exa_cost"]:.3f} · Claude ${r["claude_cost_usd_list_price"]:.3f}</span>')
    shoot(f"cli-{slug}", f'notes-on-exa · integrations {num} · {n["tool"]} with Exa', L)


if __name__ == "__main__":
    {"monitors": monitors, "exa-js": exajs, "drift": drift, "mcp": mcp, "tool-use": tooluse,
     "langfuse": langfuse, "vercel": vercel, "openai": openai, "exa-py": exapy, "frameworks": frameworks,
     "api-clients": apiclients, "agentfw": agentfw, "assistant-tools": assisttools, "n8n": n8n,
     "payments": payments, "ai-gateway": aigateway,
     "monitor-week": monitorweek, "url-monitor": urlmonitor, "agent-browse": agentbrowse, "cli-agents": cliagents}[sys.argv[1]](sys.argv[2])

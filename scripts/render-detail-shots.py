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


if __name__ == "__main__":
    {"monitors": monitors, "exa-js": exajs, "drift": drift}[sys.argv[1]](sys.argv[2])

"""Render each track's lab runs from results/ledger.csv as a terminal-style PNG.

Output: docs/assets/shots/run-<track>.png, via headless Chrome (CHROME env to override).
Poll rows are left out; the numbers are the ledger's, unchanged.

results/ledger.csv 의 실습 실행 기록을 트랙별 터미널 모양 PNG 로 만든다(폴링 줄 제외, 숫자는 장부 그대로).
"""
from __future__ import annotations

import csv
import html
import os
import subprocess
import sys
import tempfile
from collections import OrderedDict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "docs" / "assets" / "shots"
CHROME = os.environ.get("CHROME", "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")
SKIP = ("poll", "list runs #", "_probe")

CSS = """
body{margin:0;background:#0c0c10;font:14px/1.55 ui-monospace,Menlo,monospace;color:#d8d9e6;width:980px}
.win{margin:0;border:1px solid #2a2a36;border-radius:10px;overflow:hidden;background:#111118}
.bar{display:flex;gap:7px;padding:10px 14px;background:#1a1a24;border-bottom:1px solid #2a2a36;align-items:center}
.bar i{width:11px;height:11px;border-radius:50%;background:#3a3a48;display:block}
.bar span{margin-left:10px;color:#8b8da3;font-size:12px}
pre{margin:0;padding:14px 18px 16px;white-space:pre}
.p{color:#98b6fc}.h{color:#ececf3;font-weight:600}.ok{color:#7ad19a}.err{color:#ff8a7a}.dim{color:#7c7e94}.c{color:#e9c46a}
"""


def rows_by_lab(track: str) -> "OrderedDict[str, list[dict]]":
    labs: "OrderedDict[str, list[dict]]" = OrderedDict()
    with (ROOT / "results" / "ledger.csv").open() as f:
        for r in csv.DictReader(f):
            if r["track"] != track or any(s in r["lab"] + r["label"] for s in SKIP):
                continue
            labs.setdefault(r["lab"], []).append(r)
    # Keep only the latest run of each lab. 실습마다 마지막 실행만 남긴다.
    for lab, rs in labs.items():
        last, cur = [], []
        prev_utc = None
        for r in rs:
            if prev_utc and r["utc"] < prev_utc:
                cur = []
            cur.append(r)
            prev_utc = r["utc"]
        labs[lab] = cur
    return labs


def split_runs(rs: list[dict]) -> list[dict]:
    """A lab run again later starts a new block; keep the last block. 마지막 실행 묶음만."""
    blocks, cur, seen = [], [], set()
    for r in rs:
        key = r["label"]
        if key in seen:
            blocks.append(cur); cur, seen = [], set()
        cur.append(r); seen.add(key)
    blocks.append(cur)
    return blocks[-1]


def render(track: str) -> Path | None:
    labs = rows_by_lab(track)
    if not labs:
        return None
    lines = []
    total = 0.0
    for lab, rs in labs.items():
        num = lab.split("-")[0]
        if not num.isdigit():  # other scripts' runs, not labs.py / labs.py 가 아닌 스크립트의 실행
            continue
        rs = split_runs(rs)
        lines.append(f'<span class="p">$</span> <span class="h">python3 {track}/labs.py {num}</span>')
        lines.append(f'<span class="dim">{html.escape(track)} {num}</span>')
        sub = 0.0
        for r in rs:
            st = int(r["status"] or 0)
            cls = "ok" if 0 < st < 400 else ("err" if st >= 400 else "dim")
            cost = float(r["cost"] or 0); sub += cost
            label = html.escape(r["label"][:44])
            ms = f'{int(r["client_ms"]):>7} ms' if r["client_ms"] not in ("", "0") else " " * 10
            stx = str(st) if st else "  -"
            lines.append(f'  {label:<44} <span class="{cls}">{stx}</span>  {ms}  <span class="c">${cost:.4f}</span>')
        total += sub
        lines.append(f'  <span class="dim">-&gt; {track}/results/{html.escape(lab)}.json</span>  <span class="c">${sub:.4f}</span>')
        lines.append("")
    lines.append(f'<span class="dim">track total</span> <span class="c">${total:.4f}</span>')
    doc = (f'<!doctype html><meta charset="utf-8"><style>{CSS}</style><div class="win"><div class="bar">'
           f'<i></i><i></i><i></i><span>notes-on-exa · {track} labs · from results/ledger.csv</span></div>'
           f'<pre>{chr(10).join(lines)}</pre></div>')
    height = 60 + 22 * len(lines) + 20
    OUT.mkdir(parents=True, exist_ok=True)
    png = OUT / f"run-{track}.png"
    with tempfile.NamedTemporaryFile("w", suffix=".html", delete=False) as f:
        f.write(doc); tmp = f.name
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars",
                    "--force-device-scale-factor=1", f"--window-size=980,{height}",
                    f"--screenshot={png}", f"file://{tmp}"], check=True, capture_output=True)
    os.unlink(tmp)
    print(png.relative_to(ROOT), file=sys.stderr)
    return png


if __name__ == "__main__":
    for t in sys.argv[1:] or ["search", "contents", "agent", "websets", "integrations"]:
        render(t)

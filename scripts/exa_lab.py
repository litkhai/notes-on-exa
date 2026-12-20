"""Shared runner for the labs: one HTTP call, timed, costed and recorded.

Every call appends a row to results/ledger.csv (repository root) and the lab's
summary to <track>/results/<lab>.json. Page text is never stored: only URLs,
titles and character counts, so third-party content stays out of the repository.
The ledger stops further calls once its total reaches EXA_BUDGET (default $20.00).

실습 공용 실행기. 호출마다 시간·비용을 재고 results/ledger.csv 와
<track>/results/<lab>.json 에 남긴다. 페이지 본문은 저장하지 않는다(URL·제목·글자 수만).
장부 합계가 EXA_BUDGET(기본 $20.00)에 닿으면 더 호출하지 않는다.
"""
from __future__ import annotations

import csv
import datetime as dt
import json
import os
import shlex
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LEDGER = ROOT / "results" / "ledger.csv"
API = "https://api.exa.ai"


def load_env() -> None:
    env = ROOT / ".env"
    if not env.exists():
        return
    for line in env.read_text().splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        v = v.strip().strip('"').strip("'")
        if v and k.strip() not in os.environ:
            os.environ[k.strip()] = v


load_env()


def spent() -> float:
    if not LEDGER.exists():
        return 0.0
    with LEDGER.open() as f:
        return sum(float(r["cost"] or 0) for r in csv.DictReader(f))


def budget() -> float:
    return float(os.environ.get("EXA_BUDGET", "20.00"))


def now() -> str:
    return dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def cost_of(body: dict | None) -> float:
    if not isinstance(body, dict):
        return 0.0
    c = body.get("costDollars")
    if isinstance(c, dict):
        t = c.get("total")
        if isinstance(t, (int, float)):
            return float(t)
    return 0.0


def shape(results: list | None) -> list[dict]:
    """URLs, titles and sizes of results, without their text."""
    out = []
    for r in results or []:
        hl = r.get("highlights") or []
        out.append({
            "url": r.get("url"),
            "title": (r.get("title") or "")[:120],
            "publishedDate": r.get("publishedDate"),
            "text_chars": len(r.get("text") or ""),
            "highlights": len(hl),
            "highlight_chars": sum(len(h) for h in hl),
            "summary_chars": len(r.get("summary") or ""),
        })
    return out


class Lab:
    def __init__(self, track: str, name: str):
        self.track, self.name = track, name
        self.calls: list[dict] = []
        self.notes: dict = {}
        self.out = ROOT / track / "results" / f"{name}.json"

    def call(self, method: str, path: str, body: dict | None = None,
             headers: dict | None = None, label: str = "", expect_error: bool = False,
             keyless: bool = False) -> tuple[int, dict | None, float]:
        if spent() >= budget():
            sys.exit(f"budget reached: ledger ${spent():.4f} >= ${budget():.2f}")
        key = os.environ.get("EXA_API_KEY", "")
        if not key and not keyless:
            sys.exit("EXA_API_KEY is not set (.env)")
        h = {"Content-Type": "application/json", "User-Agent": "notes-on-exa-labs"}
        if key and not keyless:
            h["x-api-key"] = key
        h.update(headers or {})
        data = json.dumps(body).encode() if body is not None else None
        url = path if path.startswith("http") else API + path
        req = urllib.request.Request(url, data=data, method=method, headers=h)
        t0 = time.perf_counter()
        try:
            with urllib.request.urlopen(req, timeout=300) as r:
                status, raw = r.status, r.read()
        except urllib.error.HTTPError as e:
            status, raw = e.code, e.read()
        ms = (time.perf_counter() - t0) * 1000
        try:
            resp = json.loads(raw) if raw else None
        except json.JSONDecodeError:
            resp = {"_raw": raw[:500].decode("utf-8", "replace")}
        # A GET, cancel or stop response repeats the cost of the run it reports on;
        # only the call that starts the work is charged to the ledger.
        # GET·취소·중지 응답은 그 실행의 비용을 반복하므로 장부에는 작업을 시작한 호출만 올린다.
        repeat = method == "GET" or path.rstrip("/").endswith(("/cancel", "/stop"))
        cost = 0.0 if repeat else cost_of(resp)
        rec = {"label": label, "method": method, "path": path.replace(API, ""),
               "status": status, "client_ms": round(ms), "cost": cost,
               "requestId": (resp or {}).get("requestId") if isinstance(resp, dict) else None}
        if isinstance(resp, dict):
            for k in ("searchTime", "resolvedSearchType"):
                if k in resp:
                    rec[k] = resp[k]
            if isinstance(resp.get("costDollars"), dict):
                rec["costDollars"] = resp["costDollars"]
            if status >= 400:
                rec["error"] = {k: resp.get(k) for k in ("error", "tag", "message", "code") if k in resp}
        self.calls.append(rec)
        self._ledger(rec)
        flag = "" if (status < 400) != expect_error else "  <-- unexpected"
        print(f"  {label or path:<42} {status}  {ms:7.0f} ms  ${cost:.4f}{flag}", file=sys.stderr)
        return status, resp, ms

    def charge(self, amount: float, label: str) -> None:
        """Ledger entry for a cost read from a nested field (Websets searches).
        중첩 필드에서 읽은 비용(Websets 검색)을 장부에 올린다."""
        rec = {"label": label, "method": "-", "path": "-", "status": 0, "client_ms": 0, "cost": float(amount)}
        self.calls.append(rec)
        self._ledger(rec)

    def _ledger(self, rec: dict) -> None:
        LEDGER.parent.mkdir(exist_ok=True)
        new = not LEDGER.exists()
        with LEDGER.open("a", newline="") as f:
            w = csv.writer(f)
            if new:
                w.writerow(["utc", "track", "lab", "label", "method", "path", "status", "client_ms", "cost"])
            w.writerow([now(), self.track, self.name, rec["label"], rec["method"],
                        rec["path"], rec["status"], rec["client_ms"], f"{rec['cost']:.6f}"])

    def save(self) -> Path:
        self.out.parent.mkdir(parents=True, exist_ok=True)
        total = round(sum(c["cost"] for c in self.calls), 6)
        doc = {"track": self.track, "lab": self.name, "ran_utc": now(),
               "calls": len(self.calls), "cost_total": total,
               "notes": self.notes, "log": self.calls}
        self.out.write_text(json.dumps(doc, ensure_ascii=False, indent=2) + "\n")
        shown = self.out.relative_to(ROOT) if self.out.resolve().is_relative_to(ROOT.resolve()) else self.out
        print(f"  -> {shown}  ${total:.4f}  (ledger ${spent():.4f})", file=sys.stderr)
        hook = os.environ.get("EXA_OBS_HOOK")
        if hook:
            # Optional post-save hook, e.g. a script that loads saved results into an observability stack
            # (integrations/observability/bin/exa-obs-push --auto). Started detached and not awaited: a slow or
            # unreachable stack never blocks or fails a lab run. Where it sends and with what credentials stays
            # in the local, untracked .env and the machine's own config, not in this repository.
            subprocess.Popen(shlex.split(hook) + [str(ROOT)], start_new_session=True,
                             stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            print("  -> post-save hook started", file=sys.stderr)
        return self.out

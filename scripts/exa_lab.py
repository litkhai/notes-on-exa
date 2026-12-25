"""Shared runner for the labs: one HTTP call, timed, costed and recorded.

Every call appends a row to results/ledger.csv (repository root) and the lab's
summary to <track>/results/<lab>.json. Page text is never stored: only URLs,
titles and character counts, so third-party content stays out of the repository.
The ledger stops further calls once its total reaches EXA_BUDGET (default $20.00).

실습 공용 실행기. 호출마다 시간·비용을 재고 results/ledger.csv 와
<track>/results/<lab>.json 에 남긴다. 페이지 본문은 저장하지 않는다(URL·제목·글자 수만).
장부 합계가 EXA_BUDGET(기본 $20.00)에 닿으면 더 호출하지 않는다.

With EXA_OBS_CALLS set to a private directory, each /search, /contents, /answer
and /findSimilar call is also logged there with its request and result titles,
for integrations/observability. Off by default; never inside the repository.
EXA_OBS_CALLS 에 비공개 디렉터리를 주면 검색 계열 호출의 요청과 결과 제목도 그곳에 남긴다.
"""
from __future__ import annotations

import atexit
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
import uuid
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


def _sum(ledger: Path) -> float:
    if not ledger.exists():
        return 0.0
    with ledger.open() as f:
        return sum(float(r["cost"] or 0) for r in csv.DictReader(f))


def calls_dir() -> Path | None:
    """Private call log, or None when EXA_OBS_CALLS is unset. Refuses a path inside the repository."""
    v = os.environ.get("EXA_OBS_CALLS")
    if not v:
        return None
    d = Path(v).expanduser().resolve()
    if d.is_relative_to(ROOT.resolve()):
        sys.exit("EXA_OBS_CALLS must be outside the repository")
    return d


def spent() -> float:
    """Repository ledger plus the private one, so EXA_BUDGET caps both together."""
    d = calls_dir()
    return _sum(LEDGER) + (_sum(d / "ledger.csv") if d else 0.0)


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


LOGGED = ("search", "contents", "answer", "findSimilar")


def log_call(run: str, job: str, rec: dict, body: dict | None, resp: dict | None, start: str) -> bool:
    """Append one non-Agent call to the private log. Agent runs are imported from result files instead."""
    d = calls_dir()
    path = rec["path"]
    if not d or not path.startswith("/") or path.strip("/").split("/")[0].split("?")[0] not in LOGGED:
        return False
    resp = resp if isinstance(resp, dict) else {}
    found = resp.get("results") or resp.get("citations") or []
    line = {"run": run, "job": job, "start": start, "ms": rec["client_ms"], "path": path,
            "status": rec["status"], "cost": rec["cost"], "label": rec["label"], "requestId": rec["requestId"],
            "request": body, "error": rec.get("error"),
            "results": [{"title": r.get("title"), "url": r.get("url"), "date": r.get("publishedDate"),
                         "excerpt": " ".join((" ".join(r.get("highlights") or []) or r.get("text") or "").split())[:400]}
                        for r in found if isinstance(r, dict)]}
    if isinstance(resp.get("answer"), str):
        line["answer"] = resp["answer"][:2000]
    d.mkdir(parents=True, exist_ok=True, mode=0o700)
    fd = os.open(d / f"{start[:7]}.jsonl", os.O_WRONLY | os.O_CREAT | os.O_APPEND, 0o600)
    with os.fdopen(fd, "ab") as f:
        f.write((json.dumps(line, ensure_ascii=False) + "\n").encode())
    return True


def start_hook() -> None:
    """Optional post-save hook, e.g. a script that loads saved results into an observability stack
    (integrations/observability/bin/exa-obs-push --auto). Started detached and not awaited: a slow or
    unreachable stack never blocks or fails a lab run. Where it sends and with what credentials stays
    in the local, untracked .env and the machine's own config, not in this repository."""
    hook = os.environ.get("EXA_OBS_HOOK")
    if hook:
        subprocess.Popen(shlex.split(hook) + [str(ROOT)], start_new_session=True,
                         stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        print("  -> post-save hook started", file=sys.stderr)


class Lab:
    """private=True: research that does not belong in the public repository. The ledger row and the result
    file go to EXA_OBS_CALLS instead; EXA_BUDGET still applies.
    private=True 면 장부와 결과 파일을 저장소 대신 EXA_OBS_CALLS 에 둔다. 예산 상한은 그대로 적용된다."""

    def __init__(self, track: str, name: str, private: bool = False):
        if private and not calls_dir():
            sys.exit("a private lab needs EXA_OBS_CALLS (.env)")
        self.track, self.name = track, name
        self.run = uuid.uuid4().hex
        self.ledger = calls_dir() / "ledger.csv" if private else LEDGER
        self.unsent = False
        atexit.register(self._push_unsent)
        self.calls: list[dict] = []
        self.notes: dict = {}
        self.out = (calls_dir() / "private" if private else ROOT / track / "results") / f"{name}.json"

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
        start = dt.datetime.now(dt.timezone.utc).isoformat(timespec="milliseconds")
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
        try:
            self.unsent |= log_call(self.run, f"{self.track}/{self.name}", rec, body, resp, start)
        except OSError as e:  # the log is optional: a full disk must not lose a paid result
            print(f"  call log failed: {e}", file=sys.stderr)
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
        self.ledger.parent.mkdir(parents=True, exist_ok=True)
        new = not self.ledger.exists()
        with self.ledger.open("a", newline="") as f:
            w = csv.writer(f)
            if new:
                w.writerow(["utc", "track", "lab", "label", "method", "path", "status", "client_ms", "cost"])
            w.writerow([now(), self.track, self.name, rec["label"], rec["method"],
                        rec["path"], rec["status"], rec["client_ms"], f"{rec['cost']:.6f}"])

    def _push_unsent(self) -> None:
        """At exit: calls logged after the last save() (or with no save at all) still get pushed."""
        if self.unsent:
            start_hook()

    def save(self) -> Path:
        self.out.parent.mkdir(parents=True, exist_ok=True)
        total = round(sum(c["cost"] for c in self.calls), 6)
        doc = {"track": self.track, "lab": self.name, "ran_utc": now(),
               "calls": len(self.calls), "cost_total": total,
               "notes": self.notes, "log": self.calls}
        self.out.write_text(json.dumps(doc, ensure_ascii=False, indent=2) + "\n")
        shown = self.out.relative_to(ROOT) if self.out.resolve().is_relative_to(ROOT.resolve()) else self.out
        print(f"  -> {shown}  ${total:.4f}  (ledger ${spent():.4f})", file=sys.stderr)
        self.unsent = False
        start_hook()
        return self.out

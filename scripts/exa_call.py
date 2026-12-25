#!/usr/bin/env python3
"""One private Exa call from the command line: capped, costed and logged, but not in the public ledger.

  python3 scripts/exa_call.py JOB /search '{"query": "...", "numResults": 5}'

Needs EXA_OBS_CALLS (a private directory) in .env. Prints the response as JSON. In a script, use
Lab("research", "JOB", private=True) instead.

명령줄에서 한 번 부르는 비공개 Exa 호출. 상한과 비용 기록은 그대로이고, 공개 장부에는 넣지 않는다.
"""
import json
import sys

from exa_lab import LOGGED, Lab

if len(sys.argv) != 4 or sys.argv[2].strip("/") not in LOGGED:
    sys.exit(__doc__)
job, path, body = sys.argv[1], "/" + sys.argv[2].strip("/"), json.loads(sys.argv[3])
status, resp, _ = Lab("research", job, private=True).call("POST", path, body)
print(json.dumps(resp, ensure_ascii=False, indent=2))
sys.exit(status >= 400)

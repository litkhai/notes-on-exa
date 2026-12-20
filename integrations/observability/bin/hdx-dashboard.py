#!/usr/bin/env python3
"""Create or update the "Exa Agent runs" HyperDX dashboard from hyperdx/exa-agent-dashboard.json.

    HDX_API=http://127.0.0.1:13080/api/api/v2 python3 bin/hdx-dashboard.py [--validate-only]

- Uses the ClickStack external API v2 (raw SQL tiles, configType "sql"). Through the HyperDX app port the
  API sits under /api/api/v2 (the app proxies /api to the API server, which mounts /api/v2).
- Auth: an org API key from HyperDX Team settings, read from HDX_API_KEY or asked for without echo.
- The tiles query the Langfuse tables (langfuse.events_full, langfuse.scores) through the HyperDX
  ClickHouse connection named by HDX_CONNECTION (default "exa-obs ClickHouse"); "$CONNECTION_ID" in the
  JSON is replaced with that connection's id.
- Idempotent: a dashboard with the same name is updated in place (PUT), otherwise created (POST).
Standard library only.
"""
import getpass, json, os, sys, urllib.error, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
SPEC = os.path.join(HERE, "..", "hyperdx", "exa-agent-dashboard.json")
API = os.environ.get("HDX_API", "http://127.0.0.1:13080/api/api/v2").rstrip("/")
CONN = os.environ.get("HDX_CONNECTION", "exa-obs ClickHouse")


def call(method, path, key, body=None):
    req = urllib.request.Request(API + path, method=method,
                                 data=json.dumps(body).encode() if body is not None else None,
                                 headers={"Authorization": "Bearer " + key, "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.status, json.loads(r.read() or b"{}")
    except urllib.error.HTTPError as e:
        raw = e.read() or b"{}"
        try:
            return e.code, json.loads(raw)
        except ValueError:
            return e.code, {"body": raw[:300].decode("utf-8", "replace")}


def main():
    key = os.environ.get("HDX_API_KEY") or getpass.getpass("HyperDX org API key: ")
    st, conns = call("GET", "/connections", key)
    if st != 200:
        sys.exit("connections: HTTP %s %s" % (st, conns))
    ids = [c["id"] for c in conns.get("data", []) if c.get("name") == CONN]
    if len(ids) != 1:
        sys.exit("expected one connection named %r, found %d" % (CONN, len(ids)))
    spec = json.loads(open(SPEC).read().replace("$CONNECTION_ID", ids[0]))

    st, val = call("POST", "/dashboards/validate", key, spec)
    if st != 200 or not val.get("valid"):
        sys.exit("validate: HTTP %s %s" % (st, json.dumps(val)[:2000]))
    print("valid: %d tiles" % len(spec["tiles"]))
    if "--validate-only" in sys.argv:
        return

    st, lst = call("GET", "/dashboards", key)
    same = [d["id"] for d in lst.get("data", []) if d.get("name") == spec["name"]]
    if same:
        st, res = call("PUT", "/dashboards/" + same[0], key, spec)
    else:
        st, res = call("POST", "/dashboards", key, spec)
    if st != 200:
        sys.exit("save: HTTP %s %s" % (st, json.dumps(res)[:2000]))
    print("%s dashboard %s" % ("updated" if same else "created", res["data"]["id"]))


if __name__ == "__main__":
    main()

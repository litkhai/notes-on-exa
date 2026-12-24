#!/bin/bash
# Run one CLI agent behind the recording proxy. Usage: run.sh <out dir> <run name> <docker run args…>
# The proxy has the keys and the caps (CAP_EXA, CAP_CLAUDE); the agent container joins its network.
# 기록 프록시 뒤에서 CLI 에이전트 하나를 돌린다. 키와 상한은 프록시에만 있다.
set -euo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
out="$(mkdir -p "$1" && cd "$1" && pwd)"; run="$2"; shift 2
key() { sed -n "s/^$1=//p" "$here/../../.env" | tail -1 | tr -d "\"' "; }
REAL_EXA="$(key EXA_API_KEY)"; REAL_ANTHROPIC="$(key ANTHROPIC_API_KEY)"; export REAL_EXA REAL_ANTHROPIC
[ -n "$REAL_EXA" ] && [ -n "$REAL_ANTHROPIC" ] || { echo "EXA_API_KEY and ANTHROPIC_API_KEY must be in .env" >&2; exit 1; }
export CAP_EXA="${CAP_EXA:-0.30}" CAP_CLAUDE="${CAP_CLAUDE:-1.50}"
trap 'docker rm -f exa-lab-spy >/dev/null 2>&1 || true' EXIT
docker rm -f exa-lab-spy >/dev/null 2>&1 || true
echo "$run" > "$out/current"
docker run -d --name exa-lab-spy --cap-add NET_ADMIN -e REAL_EXA -e REAL_ANTHROPIC -e CAP_EXA -e CAP_CLAUDE \
  -v "$out:/out" -v "$out/ca:/ca" exa-lab-spy >/dev/null
for _ in $(seq 50); do [ -s "$out/ca/mitmproxy-ca-cert.pem" ] && break; sleep 0.2; done
sleep 2
# System roots plus the proxy's certificate, for every runtime's own way of finding them.
docker run --rm --entrypoint sh -v "$out/ca:/ca" exa-lab-spy -c \
  'cat /etc/ssl/certs/ca-certificates.crt /ca/mitmproxy-ca-cert.pem > /ca/bundle.pem && chmod 644 /ca/bundle.pem /ca/mitmproxy-ca-cert.pem'
c=/ca/bundle.pem
docker run --rm --network container:exa-lab-spy -v "$out/ca/bundle.pem:$c:ro" -v "$out/ca/bundle.pem:/etc/ssl/certs/ca-certificates.crt:ro" \
  -e NODE_EXTRA_CA_CERTS=$c -e SSL_CERT_FILE=$c -e REQUESTS_CA_BUNDLE=$c -e CURL_CA_BUNDLE=$c \
  -e ANTHROPIC_API_KEY=sk-ant-api03-placeholder-held-by-the-lab-proxy "$@"

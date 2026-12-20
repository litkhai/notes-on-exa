#!/usr/bin/env bash
# Integrations 15: n8n self-hosted in Docker with the community Exa node, run from the CLI (no UI,
# no n8n account). Usage: integrations/n8n/run.sh <data-dir>   (EXA_API_KEY in the environment)
# The data dir holds n8n's database and encryption key; delete it afterwards.
# 통합 15: Docker 의 n8n 에 Exa 커뮤니티 노드를 설치하고 CLI 로 실행한다(UI, n8n 계정 없음).
set -euo pipefail
D="$(cd "$1" && pwd)"; HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
IMG=docker.n8n.io/n8nio/n8n:latest
CD="$(printf '/%s/%s/.n8n' home node)"   # n8n data dir inside the container
: "${EXA_API_KEY:?set EXA_API_KEY}"
docker run --rm -v "$D":$CD --entrypoint sh "$IMG" -c \
  'mkdir -p ~/.n8n/nodes && cd ~/.n8n/nodes && npm init -y >/dev/null && npm install --no-fund --no-audit n8n-nodes-exa-official'
cp "$HERE/workflow.json" "$D/workflow.json"
# n8n 3.x imports credentials only after a first server start has set up its encryption key.
docker run -d --name exa-n8n-lab -p 127.0.0.1:5678:5678 -v "$D":$CD "$IMG" >/dev/null
until curl -sf http://127.0.0.1:5678/healthz >/dev/null; do sleep 3; done
umask 077
python3 -c 'import json,os;json.dump([{"id":"exalab15cred01","name":"Exa API","type":"exaApi","data":{"apiKey":os.environ["EXA_API_KEY"]}}],open(os.sys.argv[1],"w"))' "$D/cred.json"
chmod 644 "$D/cred.json"   # the container's node user must read it
docker exec exa-n8n-lab n8n import:credentials --input=$CD/cred.json; rm -f "$D/cred.json"
docker exec exa-n8n-lab n8n import:workflow --input=$CD/workflow.json
docker stop exa-n8n-lab >/dev/null; docker rm exa-n8n-lab >/dev/null   # execute can't share the task broker port
docker run --rm -v "$D":$CD "$IMG" execute --id=exalab15wf0001 --rawOutput

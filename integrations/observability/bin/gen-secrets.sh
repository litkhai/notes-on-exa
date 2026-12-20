#!/bin/bash
# Writes secrets/stack.env once (mode 600). Refuses to overwrite: the data volumes depend on these values.
set -euo pipefail
cd "$(dirname "$0")/.."
f=secrets/stack.env
[ -e "$f" ] && { echo "$f exists, not overwriting"; exit 1; }
umask 077; mkdir -p secrets
r() { openssl rand -hex "${1:-24}"; }
cat > "$f" <<ENV
CH_ADMIN_PASSWORD=$(r)
CH_LANGFUSE_PASSWORD=$(r)
CH_OTEL_PASSWORD=$(r)
CH_READER_PASSWORD=$(r)
POSTGRES_PASSWORD=$(r)
REDIS_PASSWORD=$(r)
MINIO_ROOT_PASSWORD=$(r)
LF_SALT=$(r)
LF_ENCRYPTION_KEY=$(r 32)
LF_NEXTAUTH_SECRET=$(r)
LF_PUBLIC_KEY=pk-lf-$(r 16)
LF_SECRET_KEY=sk-lf-$(r 16)
LF_USER_EMAIL=${LF_USER_EMAIL:?set LF_USER_EMAIL}
LF_USER_PASSWORD=$(r 12)
HDX_SESSION_SECRET=$(r)
HDX_TOKEN_KEY=$(r 32)
OTLP_AUTH_TOKEN=$(r)
ENV
echo "wrote $f"

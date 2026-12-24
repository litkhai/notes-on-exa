FROM debian:bookworm-slim
RUN apt-get update && apt-get install -y --no-install-recommends ca-certificates curl bash git && rm -rf /var/lib/apt/lists/*
# fx's own installer (https://fx.sh/setup.sh), with the version pinned.
RUN curl -fsSL https://fx.sh/setup.sh -o /tmp/setup.sh && FX_INSTALL_DIR=/usr/local/bin bash /tmp/setup.sh v0.0.21
WORKDIR /work

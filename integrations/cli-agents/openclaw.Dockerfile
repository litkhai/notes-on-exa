FROM node:26-bookworm-slim
RUN apt-get update && apt-get install -y --no-install-recommends ca-certificates git && rm -rf /var/lib/apt/lists/*
RUN npm install -g openclaw@2026.12.20
ENV CLAWHUB_DISABLE_TELEMETRY=1 DO_NOT_TRACK=1
RUN openclaw plugins install @openclaw/exa-plugin@2026.12.20
WORKDIR /work

FROM golang:1.24.13-bookworm AS build
WORKDIR /src
COPY go.mod ./
COPY cmd/ ./cmd/
RUN CGO_ENABLED=0 GOTOOLCHAIN=local GOPROXY=off go build -trimpath -o /out/leonagent-core ./cmd/leonagent-core

FROM debian:bookworm-slim AS runtime
RUN apt-get update && apt-get install -y --no-install-recommends ca-certificates curl git libstdc++6 zstd \
    && rm -rf /var/lib/apt/lists/*
RUN mkdir -p /opt/ollama \
    && curl --fail --show-error --silent --location --proto '=https' --max-time 300 \
       https://github.com/ollama/ollama/releases/download/v0.40.19/ollama-linux-amd64.tar.zst -o /tmp/ollama.tar.zst \
    && echo '8eb99f9dd91c82f4c51a2c891415bfbdf07bd43f627d82514c47dfd613d2070f  /tmp/ollama.tar.zst' | sha256sum --check \
    && tar --zstd -xf /tmp/ollama.tar.zst -C /opt/ollama \
       --exclude='*cuda*' --exclude='*rocm*' --exclude='*vulkan*' \
    && rm /tmp/ollama.tar.zst
COPY --from=build /out/leonagent-core /usr/local/bin/leonagent-core
COPY cloud-run-smoke.sh /usr/local/bin/cloud-run-smoke
USER 65532:65532
ENTRYPOINT ["/bin/sh", "/usr/local/bin/cloud-run-smoke"]

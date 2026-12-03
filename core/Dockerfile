FROM golang:1.24.13-bookworm AS build
WORKDIR /src
COPY go.mod ./
COPY cmd/ ./cmd/
RUN CGO_ENABLED=0 GOPROXY=off GOTOOLCHAIN=local go build -trimpath -o /out/leonagent-core ./cmd/leonagent-core

FROM debian:bookworm-slim
RUN apt-get update && apt-get install -y --no-install-recommends ca-certificates git python3 \
    && rm -rf /var/lib/apt/lists/*
COPY --from=build /out/leonagent-core /usr/local/bin/leonagent-core
COPY colab/runner.py /opt/leonagent/runner.py
USER 65532:65532
ENTRYPOINT ["python3", "/opt/leonagent/runner.py"]

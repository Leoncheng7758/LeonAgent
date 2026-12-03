#!/bin/sh
# One task; no background service, public port, API key or paid model fallback.
set -eu
umask 077
tmp="$(mktemp -d)"
pid=
cleanup() {
  if [ -n "$pid" ]; then
    kill "$pid" 2>/dev/null || true
    wait "$pid" 2>/dev/null || true
  fi
  rm -rf "$tmp"
}
trap cleanup EXIT
trap 'exit 143' TERM
trap 'exit 130' INT

CORE_BIN="${CORE_BIN:-/usr/local/bin/leonagent-core}"
OLLAMA_BIN="${OLLAMA_BIN:-/opt/ollama/bin/ollama}"
export HOME="$tmp/home"
export OLLAMA_MODELS="${MODEL_CACHE_DIR:-$tmp/models}"
export OLLAMA_HOST=127.0.0.1:11434 OLLAMA_NO_CLOUD=1
export CUDA_VISIBLE_DEVICES=-1 OLLAMA_CONTEXT_LENGTH=2048 OLLAMA_NUM_PARALLEL=1
export NO_PROXY=127.0.0.1,localhost no_proxy=127.0.0.1,localhost
model=qwen2.5-coder:0.5b
mkdir -p "$HOME" "$OLLAMA_MODELS"
"$OLLAMA_BIN" serve >"$tmp/ollama.log" 2>&1 &
pid=$!
n=0
until curl --noproxy '*' --silent --fail --max-time 2 http://127.0.0.1:11434/api/version; do
  if ! kill -0 "$pid" 2>/dev/null || [ "$n" -ge 30 ]; then
    tail -n 20 "$tmp/ollama.log" >&2
    exit 1
  fi
  n=$((n + 1)); sleep 1
done
printf '\n'
if [ -z "${MODEL_CACHE_DIR:-}" ]; then
  if ! timeout 240 "$OLLAMA_BIN" pull "$model" >"$tmp/pull.log" 2>&1; then
    echo "Model pull failed; no substitute model or paid endpoint was used." >&2
    exit 1
  fi
fi
manifest="$OLLAMA_MODELS/manifests/registry.ollama.ai/library/qwen2.5-coder/0.5b"
digest=20693aeb02c63304e263a72453b6ab89e1c700a87c6948cac523ac1e6f7cade0
grep -Fq "sha256:$digest" "$manifest"
echo "$digest  $OLLAMA_MODELS/blobs/sha256-$digest" | sha256sum --check
rc=0
"$CORE_BIN" -repo https://github.com/Leoncheng7758/LeonAgent.git \
  -commit 089d1d41a7db5a1e1d342ee63df3437792167f13 \
  -file core-smoke.txt -ollama http://127.0.0.1:11434 -model "$model" \
  -task 'Create core-smoke.txt. The file content must be exactly OK.' \
  -out "$tmp/result" -max-tokens 80 -timeout 3m \
  -- sh -c 'git diff --check && test "$(cat core-smoke.txt)" = OK' || rc=$?
for name in result.json test.log changes.patch; do
  if [ -f "$tmp/result/$name" ]; then
    printf '\n--- %s ---\n' "$name"
    cat "$tmp/result/$name"
  fi
done
"$OLLAMA_BIN" ps || true
exit "$rc"

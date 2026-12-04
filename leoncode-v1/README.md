# LeonCode v0.1 · Local Python / 7B

A clean Python implementation. Does not import, invoke or depend on the repository's earlier Go program. On this branch, use only the files in this directory. LeonAgent remains a separate product.

## Setup

1. Install Python 3.10+, Git, and [Ollama](https://docs.ollama.com/). Start Ollama on the same computer that runs LeonCode. Keep its default loopback binding.
2. If you want to disable all Ollama cloud features, set `OLLAMA_NO_CLOUD=1` in the Ollama **server** environment before starting it ([Ollama FAQ](https://docs.ollama.com/faq)).
3. Download once with `ollama pull qwen2.5-coder:7b`. This is the one supported model. Ollama is a separately installed inference runtime, not part of the Python source. The app uses no API key and has no alternative model or provider fallback.
4. Prepare an authorized local Git clone, run `git fetch`, and locate a full SHA on a remote-tracking branch. This release edits a snapshot of one existing small UTF-8 text file, not your working tree.

## Try it

From this directory in a shell:

    python3 leoncode.py submit --repo /path/to/your/clone \
      --commit FULL_COMMIT_SHA --file example.py \
      --task 'Add an is_even(n) function' \
      --criteria 'Return a bool for positive, zero and negative integers' --require-gpu

Copy the printed job ID:

    python3 leoncode.py run JOB_ID
    python3 leoncode.py show JOB_ID
    python3 leoncode.py export JOB_ID change.patch

`--require-gpu` requests a model preload and checks Ollama's residency figures before requesting code, then checks them again afterward. It stops without exporting if full GPU loading cannot be verified. Omit this flag only when local mixed/CPU execution is acceptable. Loading the model to measure GPU residency may briefly allocate host memory; LeonCode cannot change or configure the Ollama GPU scheduler.

Status and output persist in the local SQLite file. `run` runs a single queued job; a background worker, web UI, repository writeback and production deployment are not in this release. A terminal or process that was force-killed can leave a job marked running; submit a fresh job after resolving that interruption. No application repo is changed. Apply only after reviewing the patch and checking it against the original commit. Only Python compilation is checked; project tests are always labeled **not_run**.

Keep the source checkout and SQLite file private; it stores selected source text and task details unencrypted. Use only an authorized repository and never select a file containing credentials. The model does not receive tools, choose paths or commands, or operate on your working tree. This is a single-user local tool.

## Try the included sample

After cloning this branch from GitHub, from this directory run:

    JOB=$(python3 leoncode.py submit --repo .. --commit "$(git rev-parse HEAD)" \
      --file leoncode-v1/example.py --task 'Add an is_even(n) function' \
      --criteria 'Use modulo; return a bool' --require-gpu)
    python3 leoncode.py run "$JOB"
    python3 leoncode.py show "$JOB"

## Tests

    python3 -m unittest -v

The test suite uses a temporary local Git repository and a simulated local Ollama HTTP server. It does not download weights or require a GPU. To validate the actual 7B model/hardware, use the real workflow above and inspect the job report's model name and GPU mode.

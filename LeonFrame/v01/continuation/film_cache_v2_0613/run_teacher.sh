#!/usr/bin/env bash
set -euo pipefail
export PYTHONPATH=deps CUDA_VISIBLE_DEVICES=-1 TF_CPP_MIN_LOG_LEVEL=2 TF_ENABLE_ONEDNN_OPTS=1 TF_DETERMINISTIC_OPS=1 OMP_NUM_THREADS=3 OPENBLAS_NUM_THREADS=3
mkdir -p tempmpl
export MPLCONFIGDIR="$PWD/tempmpl"
.tfenv/bin/python -u film_motion.py

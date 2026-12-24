#!/usr/bin/env bash
# From a clean clone, inside WSL2 Ubuntu. Prerequisites: uv, an NVIDIA GPU, the model in ../../.models (E000022 README 2.7), and a C compiler for Triton:
# either `sudo apt install build-essential`, or nothing (without gcc/cc this script falls back to the versioned tools/zigcc shim, no sudo).
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."
if [ -z "${CC:-}" ] && ! command -v gcc >/dev/null 2>&1 && ! command -v cc >/dev/null 2>&1; then
  export CC="$(cd ../.. && pwd)/tools/zigcc"
fi
export HF_HOME="${HF_HOME:-../../.models}"
uv run --frozen python -m src.main --stage final
uv run --frozen python scripts/analyze.py
# Optional: the lab repository sums the run times with tools/sum_runtime.py; here the runs are in logs/runs.jsonl.
if [ -f ../../tools/sum_runtime.py ]; then python3 ../../tools/sum_runtime.py "$(basename "$PWD")"; fi
#!/usr/bin/env bash
# MeditationBench: one command scores a model with the keyword rubric over 3 inference seeds.
# usage: bash eval/run_eval.sh <base|adapter_dir|hf_repo> [seeds]   (needs 1 GPU; run inside the Halo image)
set -euo pipefail
cd "$(dirname "$0")/.."
M=${1:-base}; S=${2:-42,43,44}; OUT=eval/gen_$(echo "$M" | tr '/' '_').jsonl
python eval/generate.py "$M" eval/meditationbench.jsonl "$OUT" "$S"
python eval/score_bench.py "$OUT"

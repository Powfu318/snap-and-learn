#!/bin/bash
# Usage: ANTHROPIC_API_KEY=... ./run_api.sh   (3 runs, then evaluate)
set -e
cd "$(dirname "$0")"
for r in 1 2 3; do
  python3 src/pipeline.py generate --model claude-sonnet-5-5 --judge-model claude-sonnet-5-5 --out results_v2/run$r
  python3 src/pipeline.py judge --model claude-opus-5-5 --repeats 3 --out results_v2/run$r
done
python3 src/evaluate.py results_v2/run1 results_v2/run2 results_v2/run3 --out results_v2

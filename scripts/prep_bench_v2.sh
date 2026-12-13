#!/bin/bash
# v2 prerequisites: copy the (frozen, v1) synthetic doorbell sets into data/bench_v2 (paths rewritten), build positives.
set -e
cd "$(dirname "$0")/.."
for s in val test; do
  mkdir -p data/bench_v2/$s
  cp -r data/bench/$s/synth_src data/bench_v2/$s/
  sed 's#data/bench/#data/bench_v2/#' data/bench/$s/synth_manifest.csv > data/bench_v2/$s/synth_manifest.csv
done
.venv/bin/python scripts/build_positives_v2.py

#!/bin/bash
# v2 embedding caches (BEATs w2/hop1, PANNs CNN14 2s/0.5s). Waits for the test stream build.
cd "$(dirname "$0")/.."
export DOORBELL_BENCH=v2
G="systemd-run --user --scope -p MemoryMax=20G -q"
$G .venv/bin/python scripts/extract_strong_embeddings.py --model beats --out-name beats_w2 --win 2.0 --hop 1.0 --procs 7 --sets val_clips test_clips val_long_stream > logs/v2_extract_beats_a.log 2>&1
until grep -q "^real" logs/v2_build_test_stream.log; do sleep 20; done
$G .venv/bin/python scripts/extract_strong_embeddings.py --model beats --out-name beats_w2 --win 2.0 --hop 1.0 --procs 7 --sets test_stream > logs/v2_extract_beats_b.log 2>&1
$G .venv/bin/python scripts/extract_panns_embeddings.py --procs 4 --threads 2 --sets val_clips test_clips val_long_stream test_stream > logs/v2_extract_panns.log 2>&1
echo ALLDONE > logs/v2_extract_done.txt

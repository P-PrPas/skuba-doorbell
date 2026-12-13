#!/bin/bash
# framing probe: first 12 chunks (2 h) of val_long, W in 4,6,10 s, hop 1 s, for the model $1
cd "$(dirname "$0")/.."
export DOORBELL_BENCH=v2
for w in 4 10; do
  systemd-run --user --scope -p MemoryMax=12G -q .venv/bin/python scripts/sed_extract.py --model $1 --sets val_long_stream --mode stream --win $w --hop 1 --tag p$w --nchunks 12 --procs 4 > logs/v2_sed_framing_$1_w$w.log 2>&1
done

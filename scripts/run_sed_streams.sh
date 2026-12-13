#!/bin/bash
# causal streaming, W=10 s, hop 1 s (last-second frames, lag 0) for the best screened models. usage: run_sed_streams.sh MODEL...
cd "$(dirname "$0")/.."
export DOORBELL_BENCH=v2
for k in "$@"; do
  systemd-run --user --scope -p MemoryMax=20G -q .venv/bin/python scripts/sed_extract.py --model $k --sets val_long_stream test_stream --mode stream --win 10 --hop 1 --tag s10 --procs 5 > logs/v2_sed_stream_${k}_s10.log 2>&1
done
echo done > logs/v2_sed_streams_done_$1.txt

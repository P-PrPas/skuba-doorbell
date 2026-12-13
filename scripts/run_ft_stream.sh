#!/bin/bash
# usage: run_ft_stream.sh CKPT TAG DEVICE [SETS...]  -> data/cache/v2/sed_fpasst_TAG/{val_long_stream,...}  (causal W=10 s, hop 1 s, GPU)
cd "$(dirname "$0")/.."; source scripts/gpu_env.sh; export DOORBELL_BENCH=v2
C=$1; T=$2; D=$3; shift 3; S=${@:-val_long_stream}
systemd-run --user --scope -p MemoryMax=20G -q .venv/bin/python scripts/sed_extract.py --model fpasst --sets $S --mode stream --win 10 --hop 1 --tag $T --ckpt $C --device $D --procs 2 > logs/v2_ftstream_$T.log 2>&1
tail -n 2 logs/v2_ftstream_$T.log | cut -c1-200

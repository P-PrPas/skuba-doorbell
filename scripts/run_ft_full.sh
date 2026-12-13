#!/bin/bash
# usage: run_ft_full.sh CKPT TAG DEVICE  -> clip10 (val,test clips) + test stream (causal W=10 s hop 1 s) for a fine-tuned SED ckpt (val_long stream done earlier by run_ft_stream.sh)
cd "$(dirname "$0")/.."; source scripts/gpu_env.sh; export DOORBELL_BENCH=v2
C=$1; T=$2; D=$3; P="systemd-run --user --scope -p MemoryMax=20G -q .venv/bin/python scripts/sed_extract.py --model fpasst --ckpt $C --device $D"
$P --sets val_clips test_clips --mode clip10 --tag ${T}_clip --procs 2 > logs/v2_ftclip_$T.log 2>&1
$P --sets test_stream --mode stream --win 10 --hop 1 --tag $T --procs 2 > logs/v2_fttest_$T.log 2>&1
echo FULLDONE >> logs/v2_fttest_$T.log

#!/bin/bash
# Trial 5 (b): continue fPaSST FT n4 on the CURATED mixture (DOORBELL_CURATED=1: not_doorbell removed from positives / bell-like ones -> hard negatives, handbell w 0.5), same mined windows (r1) as T4b.
# usage: run_t5_sed.sh [STEPS]  -> data/sed_ft/ft_fpasst_n4_cur/{last,...}.pt, stream caches tags n4cur_last (val_long, val_long2 on cuda:0; test stream + clips on cuda:1)
cd "$(dirname "$0")/.."; source scripts/gpu_env.sh; export DOORBELL_BENCH=v2 DOORBELL_CURATED=1
ST=${1:-8000}; G="systemd-run --user --scope -p MemoryMax=20G -q"
$G .venv/bin/python scripts/sed_finetune.py --model fpasst --name ft_fpasst_n4_cur --device cuda:0 --blocks 4 --steps $ST --init data/sed_ft/ft_fpasst_n4/last.pt --mined results/trials/t4/mined_sed_r1.csv --mined-frac 0.3 \
   --warmup 200 --eval-every 2000 --save-every 2000 --workers 5 > logs/t5_sed_ft.log 2>&1
C=data/sed_ft/ft_fpasst_n4_cur/last.pt; T=n4cur_last
(bash scripts/run_ft_full.sh $C $T cuda:1) &
bash scripts/run_ft_stream.sh $C $T cuda:0 val_long_stream val_long2_stream
wait
echo T5SEDDONE >> logs/t5_sed_ft.log

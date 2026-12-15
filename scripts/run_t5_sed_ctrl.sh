#!/bin/bash
# Trial 5 (b) control: IDENTICAL to run_t5_sed.sh (init, steps, seed, mined windows r1, 30% mined) but the UNCURATED mixture (DOORBELL_CURATED unset) -> attributes the gain to curation. cuda:1 train, then stream extraction.
# usage: run_t5_sed_ctrl.sh [STEPS]
cd "$(dirname "$0")/.."; source scripts/gpu_env.sh; export DOORBELL_BENCH=v2; unset DOORBELL_CURATED
ST=${1:-8000}; G="systemd-run --user --scope -p MemoryMax=20G -q"
$G .venv/bin/python scripts/sed_finetune.py --model fpasst --name ft_fpasst_n4_unc --device cuda:1 --blocks 4 --steps $ST --init data/sed_ft/ft_fpasst_n4/last.pt --mined results/trials/t4/mined_sed_r1.csv --mined-frac 0.3 \
   --warmup 200 --eval-every 2000 --save-every 2000 --workers 3 > logs/t5_sed_ctrl_ft.log 2>&1
C=data/sed_ft/ft_fpasst_n4_unc/last.pt; T=n4unc_last
bash scripts/run_ft_stream.sh $C $T cuda:1 val_long_stream val_long2_stream
bash scripts/run_ft_full.sh $C $T cuda:1
echo T5CTRLDONE >> logs/t5_sed_ctrl_ft.log

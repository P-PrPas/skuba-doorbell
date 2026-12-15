#!/bin/bash
# Trial 4 (b) one mining round for fPaSST FT.  usage: run_t4_sed_round.sh R PREV_CKPT PREV_TAG STEPS [PREV_MINED_CSV]
#   1. FA frames of PREV model on the mining stream (cache sed_fpasst_PREV_TAG/mine_neg_stream_tmax3.npy) -> results/trials/t4/mined_sed_rR.csv (cumulative with PREV_MINED_CSV)
#   2. continue fine-tuning from PREV_CKPT on cuda:0 with 30% mined windows -> data/sed_ft/ft_fpasst_n4_mine_rR/{last,best,step*.pt}
#   3. causal stream extraction of the new last.pt on val_long, val_long2 (cuda:0) and the mining stream (cuda:1) -> tag n4m<R>_last
cd "$(dirname "$0")/.."; source scripts/gpu_env.sh; export DOORBELL_BENCH=v2
R=$1; PREV=$2; PTAG=$3; STEPS=$4; PM=$5; G="systemd-run --user --scope -p MemoryMax=20G -q"
.venv/bin/python scripts/t4_mine_sed.py --tag $PTAG --K 3000 --out results/trials/t4/mined_sed_r$R.csv ${PM:+--append-from $PM} > logs/t4_sed_r${R}_mine.log 2>&1
cat logs/t4_sed_r${R}_mine.log | tail -n 2
$G .venv/bin/python scripts/sed_finetune.py --model fpasst --name ft_fpasst_n4_mine_r$R --device cuda:0 --blocks 4 --steps $STEPS --init $PREV --mined results/trials/t4/mined_sed_r$R.csv --mined-frac 0.3 \
   --warmup 200 --eval-every 1500 --save-every 3000 --workers 5 > logs/t4_sed_r${R}_ft.log 2>&1
T=n4m${R}_last
bash scripts/run_ft_stream.sh data/sed_ft/ft_fpasst_n4_mine_r$R/last.pt $T cuda:0 val_long_stream val_long2_stream
bash scripts/run_ft_stream.sh data/sed_ft/ft_fpasst_n4_mine_r$R/last.pt $T cuda:0 mine_neg_stream
echo ROUNDDONE >> logs/t4_sed_r${R}_ft.log

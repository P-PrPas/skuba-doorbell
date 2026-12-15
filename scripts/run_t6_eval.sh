#!/bin/bash
# usage: run_t6_eval.sh NAME CKPT "LABEL" [KEY=frame_mn10] [W=10] [DEVICE=cuda:0]  -> scores (results/scores_v2/NAME), v2 report + leaderboard row (val_union-tuned, results/leaderboards/v2_t4_runs.md), curated row json, diagnostics
cd "$(dirname "$0")/.."; source scripts/gpu_env.sh; export DOORBELL_BENCH=v2
N=$1; C=$2; L=$3; K=${4:-frame_mn10}; W=${5:-10}; D=${6:-cuda:0}
systemd-run --user --scope -p MemoryMax=20G -q .venv/bin/python scripts/t6_student_scores.py --ckpt $C --name $N --key $K --W $W --device $D > logs/t6_scores_$N.log 2>&1 || exit 1
.venv/bin/python scripts/evaluate.py --model $N --reuse-scores --hop 1.0 --tune-stream val_union --label "$L" > logs/t6_eval_$N.log 2>&1
.venv/bin/python scripts/curated_rows.py --only-extra --out results/trials/t6/_row_$N.md --extra "$N=$L=$(git rev-parse --short HEAD)" > logs/t6_cur_$N.log 2>&1
.venv/bin/python scripts/t5_diagnose.py $N --out results/trials/t6/diag_$N.md > logs/t6_diag_$N.log 2>&1
tail -n 2 logs/t6_eval_$N.log | cut -c1-250; grep -h "^| \[" results/trials/t6/_row_$N.md | cut -c1-300

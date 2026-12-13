#!/bin/bash
# usage: run_v2_sed_row.sh MODEL STAG NAME "LABEL" [CLIP_TAG]   (scores from cached SED outputs -> harness -> leaderboard row)
cd "$(dirname "$0")/.."; export DOORBELL_BENCH=v2
.venv/bin/python scripts/sed_scores.py --model $1 --stag $2 --lag 0 --name $3 ${5:+--clip-tag $5} > logs/v2_row_$3.log 2>&1
.venv/bin/python scripts/evaluate.py --model $3 --reuse-scores --hop 1.0 --label "$4" >> logs/v2_row_$3.log 2>&1
tail -n 3 logs/v2_row_$3.log | cut -c1-200

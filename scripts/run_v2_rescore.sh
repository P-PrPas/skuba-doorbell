#!/bin/bash
# Recompute the 5 first v2 rows under the real-only headline from saved scores (no inference). Rewrites results/leaderboards/v2_official.md rows.
cd "$(dirname "$0")/.."
export DOORBELL_BENCH=v2
P=".venv/bin/python scripts/evaluate.py --reuse-scores"
$P --model cnn14_zs --hop 0.5 --label "PANNs CNN14 zero-shot" > logs/v2_rescore_cnn14_zs.log 2>&1
$P --model beats_w2_zs --hop 1.0 --label "BEATs AS2M zero-shot (2s/1s)" > logs/v2_rescore_beats_zs.log 2>&1
$P --model beats_w2_mlp_0 --hop 1.0 --label "BEATs w2 + mlp_0 (trainmix v1)" > logs/v2_rescore_mlp_0.log 2>&1
$P --model beats_w2_mlp_res_hn --hop 1.0 --label "BEATs w2 + mlp_res_hn (trainmix v1)" > logs/v2_rescore_mlp_res_hn.log 2>&1
$P --model ens_cnn14_mlp_0 --hop 1.0 --label "ensemble: CNN14 zero-shot + BEATs w2 mlp_0 (logit mean)" > logs/v2_rescore_ens.log 2>&1

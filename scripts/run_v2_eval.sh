#!/bin/bash
# Re-run key models on v2 (inference on cached embeddings + existing heads; no training). Post-processing tuned on v2 val_long.
cd "$(dirname "$0")/.."
export DOORBELL_BENCH=v2
P=".venv/bin/python scripts/evaluate.py"
S=results/scores_v2
$P --model cnn14_zs --head orig --backbone panns --label "PANNs CNN14 zero-shot" > logs/v2_eval_cnn14_zs.log 2>&1
$P --model beats_w2_zs --head orig --backbone beats_w2 --label "BEATs AS2M zero-shot (2s/1s)" > logs/v2_eval_beats_zs.log 2>&1
$P --model beats_w2_mlp_0 --head data/heads/beats_w2_mlp_0.npz --backbone beats_w2 --label "BEATs w2 + mlp_0 (trainmix v1)" > logs/v2_eval_mlp_0.log 2>&1
$P --model beats_w2_mlp_res_hn --head data/heads/beats_w2_mlp_res_hn.npz --backbone beats_w2 --label "BEATs w2 + mlp_res_hn (trainmix v1)" > logs/v2_eval_mlp_res_hn.log 2>&1
.venv/bin/python scripts/ensemble_scores.py --a $S/cnn14_zs --b $S/beats_w2_mlp_0 --out $S/ens_cnn14_mlp_0 > logs/v2_ens.log 2>&1
$P --model ens_cnn14_mlp_0 --reuse-scores --hop 1.0 --label "ensemble: CNN14 zero-shot + BEATs w2 mlp_0 (logit mean)" >> logs/v2_ens.log 2>&1

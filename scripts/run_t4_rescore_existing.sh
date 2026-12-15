#!/bin/bash
# Trial 4: existing rows re-tuned on val_long + val_long2 (36 h) from saved scores; rows -> results/leaderboards/v2_t4_runs.md, reports results/v2/NAME_t4
cd "$(dirname "$0")/.."; export DOORBELL_BENCH=v2
P=".venv/bin/python scripts/evaluate.py --tune-stream val_union"
$P --model cnn14_zs --head orig --backbone panns --label "[T3] PANNs CNN14 zero-shot" > logs/t4_re_cnn14.log 2>&1
$P --model beats_w2_zs --head orig --backbone beats_w2 --label "[T3] BEATs AS2M zero-shot (2s/1s)" > logs/t4_re_beats_zs.log 2>&1
$P --model beats_w2_mlp_0 --head data/heads/beats_w2_mlp_0.npz --backbone beats_w2 --label "[T3] BEATs w2 + mlp_0 (trainmix v1)" > logs/t4_re_mlp0.log 2>&1
$P --model beats_w2_mlp_res_hn --head data/heads/beats_w2_mlp_res_hn.npz --backbone beats_w2 --label "[T3] BEATs w2 + mlp_res_hn" > logs/t4_re_mlpres.log 2>&1
$P --model ens_cnn14_mlp_0 --reuse-scores --hop 1.0 --label "[T3] ensemble: CNN14 zs + BEATs mlp_0" > logs/t4_re_ens1.log 2>&1
$P --model sed_ft_fpasst_n4_w10 --reuse-scores --hop 1.0 --label "[T3] SED fPaSST FT n4 (24k)" > logs/t4_re_n4.log 2>&1
$P --model sed_ft_fpasst_n8_w10 --reuse-scores --hop 1.0 --label "[T3] SED fPaSST FT n8 (18k)" > logs/t4_re_n8.log 2>&1
$P --model ens_mlp0_ftn4 --reuse-scores --hop 1.0 --label "[T3] ensemble: mlp_0 0.75 + FT n4 0.25" > logs/t4_re_ens2.log 2>&1
echo REDONE > logs/t4_re_done.txt

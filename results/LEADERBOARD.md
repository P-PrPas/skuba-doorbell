# Leaderboard (SKUBA-DB-Bench v1)

One row per experiment, newest last.

| date | model | commit | stream recall@<=1FA/h (val-tuned) | test FA/h | median latency (s) | clip AUPRC (hard) | recall@1%FPR (hard) | recall@snr0 | recall synth-unseen |
|--|--|--|--|--|--|--|--|--|--|
| 2026-12-12 | random | 2590b2f-dirty | 0.000 | 0.33 | nan | 0.430 | 0.010 | 0.004 | 0.007 |
| 2026-12-12 | band_energy | 2590b2f-dirty | 0.000 | 0.33 | nan | 0.543 | 0.021 | 0.015 | 0.025 |
| 2026-12-12 | yamnet | 04daa06 | 0.075 | 0.00 | 3.09 | 0.590 | 0.069 | 0.048 | 0.018 |
| 2026-12-12 | yamnet_db | 04daa06 | 0.075 | 0.00 | 3.09 | 0.590 | 0.069 | 0.048 | 0.018 |
| 2026-12-12 | effat_mn10 | 8223888 | 0.119 | 4.67 | 1.29 | 0.683 | 0.063 | 0.011 | 0.034 |
| 2026-12-12 | effat_mn10_db | 1d4ad2c | 0.119 | 4.67 | 1.29 | 0.684 | 0.062 | 0.015 | 0.044 |
| 2026-12-12 | panns_cnn14 | 93911ba | 0.313 | 0.83 | 1.31 | 0.749 | 0.187 | 0.206 | 0.146 |
| 2026-12-12 | panns_cnn14_db | 66b709d | 0.299 | 0.67 | 1.34 | 0.760 | 0.187 | 0.261 | 0.183 |
| 2026-12-12 | panns_cnn14 (val_long tuning) | e7b115f | 0.321 | 1.00 | 1.10 | 0.749 | 0.187 | 0.206 | 0.146 |
| 2026-12-12 | panns_cnn14 emb + mlp_1 (trainmix v1, val_long tuning) | 5dd6f25 | 0.246 | 1.33 | 1.39 | 0.749 | 0.153 | 0.132 | 0.083 |
| 2026-12-12 | panns_cnn14 emb + lr_emb_2 (trainmix v1, val_long tuning) | 5dd6f25 | 0.254 | 1.00 | 1.71 | 0.760 | 0.178 | 0.184 | 0.148 |

Note: rows after commit e7b115f tune post-processing on the 12 h `val_long` stream (new default; earlier rows used the 3 h `val` stream).
| 2026-12-13 | beats AS2M zero-shot (win2s hop1s) | ce08722 | 0.276 | 2.50 | 1.66 | 0.772 | 0.257 | 0.250 | 0.133 |
| 2026-12-13 | beats w2 emb + mlp_res_hn (trainmix v1, grouped-CV sel, val_long tuning) | ce08722 | 0.381 | 3.17 | 1.39 | 0.825 | 0.278 | 0.279 | 0.260 |
| 2026-12-13 | beats w2 emb + mlp_0 (trainmix v1, grouped-CV sel, val_long tuning) | ce08722 | 0.373 | 1.83 | 1.56 | 0.823 | 0.268 | 0.250 | 0.177 |
| 2026-12-13 | ensemble: CNN14 zero-shot + beats w2 mlp_0 (logit mean) | ce08722-dirty | 0.351 | 1.33 | 2.09 | 0.813 | 0.286 | 0.228 | 0.154 |
| 2026-12-13 | ensemble: CNN14 zero-shot + beats w2 mlp_res_hn (logit mean) | ce08722-dirty | 0.403 | 1.50 | 2.04 | 0.805 | 0.268 | 0.217 | 0.165 |

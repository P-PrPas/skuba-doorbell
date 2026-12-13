# SUPERSEDED leaderboard (SKUBA-DB-Bench v2) - OLD headline: all-events recall, post-processing tuned on all val_long events (archived 2026-12-13; see LEADERBOARD_v2.md)

One row per experiment, newest last. Stream: test 24 h; post-processing tuned on val_long (12 h). Oracle = diagnostic (test curve).

| date | model | commit | stream recall@<=1FA/h val-tuned [95% CI by source] | test FA/h [Poisson 95% CI] | oracle recall @0.5/1/2 FA/h | median latency (s) | clip AUPRC (hard) [CI] | recall@1%FPR (hard) [CI] | recall@snr0 | recall speaker | recall synth-unseen | knock FPR clip / stream |
|--|--|--|--|--|--|--|--|--|--|--|--|--|
| 2026-12-13 | PANNs CNN14 zero-shot | 0b8c986 | 0.216 [0.17, 0.27] | 1.21 [0.81, 1.74] | 0.17 / 0.21 / 0.26 | 1.29 | 0.747 [0.72, 0.77] | 0.184 [0.14, 0.23] | 0.179 | 0.289 | 0.139 | 0.000 / 0.000 |
| 2026-12-13 | BEATs AS2M zero-shot (2s/1s) | 0b8c986 | 0.210 [0.16, 0.26] | 0.50 [0.26, 0.87] | 0.21 / 0.23 / 0.29 | 1.25 | 0.767 [0.74, 0.80] | 0.233 [0.18, 0.28] | 0.238 | 0.277 | 0.127 | 0.006 / 0.013 |
| 2026-12-13 | BEATs w2 + mlp_0 (trainmix v1) | 0b8c986 | 0.245 [0.19, 0.30] | 1.58 [1.12, 2.17] | 0.14 / 0.20 / 0.26 | 1.25 | 0.825 [0.80, 0.85] | 0.239 [0.19, 0.29] | 0.272 | 0.328 | 0.207 | 0.000 / 0.013 |
| 2026-12-13 | BEATs w2 + mlp_res_hn (trainmix v1) | 0b8c986 | 0.249 [0.20, 0.30] | 1.83 [1.33, 2.46] | 0.13 / 0.21 / 0.25 | 1.14 | 0.827 [0.80, 0.85] | 0.231 [0.18, 0.28] | 0.306 | 0.366 | 0.253 | 0.000 / 0.013 |
| 2026-12-13 | ensemble: CNN14 zero-shot + BEATs w2 mlp_0 (logit mean) | 0b8c986 | 0.288 [0.23, 0.35] | 1.62 [1.16, 2.22] | 0.20 / 0.25 / 0.29 | 1.07 | 0.816 [0.79, 0.84] | 0.240 [0.19, 0.30] | 0.217 | 0.289 | 0.140 | 0.000 / 0.013 |

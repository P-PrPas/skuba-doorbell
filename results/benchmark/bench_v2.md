# SKUBA-DB-Bench v2 (design, sizes, results)

v1 (`data/bench`, `results/benchmark/bench_v1.md`, `results/leaderboards/v1.md`) is untouched. v2 lives in `data/bench_v2/`; checksums in `data/bench_v2/CHECKSUMS.txt`; full generated stats in `results/benchmark/bench_v2_generated.md`.
Build: `scripts/prep_bench_v2.sh` -> `DOORBELL_BENCH=v2 scripts/build_bench_clips.py {val,test}` -> `DOORBELL_BENCH=v2 scripts/build_bench_stream.py {val_long,test}` -> `DOORBELL_BENCH=v2 scripts/bench_report.py`; embeddings `scripts/run_v2_extract.sh`; eval `scripts/run_v2_eval.sh`. Code is shared with v1 via the `DOORBELL_BENCH` env switch (`src/doorbell/benchver.py`).

## What changed vs v1
- Positives (human labels only): AudioSet clips must be in the AudioSet Strong set AND carry a Doorbell/Ding-dong strong segment; cropped to the union span +0.2 s. FSD50K kept entirely (human verified, incl. model-audit-flagged). Train AudioSet clips not in strong set kept as `weak`; val/test not in strong dropped. In-strong-without-doorbell clips dropped (not used as negatives). v1 split membership unchanged; leakage assertions in `build_positives_v2.py`.
- 9th clip condition `speaker` (loudspeaker chain: HP 200-300 Hz, LP 6.5-7.8 kHz, 2-3 resonant peaks +5..12 dB, mild tanh clipping; then real RIR; SNR U(0,15)); negatives draw it too.
- Streams: test 24 h (518 events, 1431 distractors), val_long 12 h (259 events). Event conditions 40% plain/25% reverb/15% cheapmic/20% speaker, SNR U(-5,20), onset spacing 90-240 s; sources 50% real / 50% synthetic (as v1), reused (212 distinct sources in test, median 2 events per source, max 9). New `tonal_music` scene (MUSAN music bed or room tone + a tonal-instrument/bell/chime FSD/AudioSet clip every 3-15 s from the split's pool): music-heavy scenes (music+crowd_music+tonal_music) = 45% of scenes, 47% of test time.
- Harness: FA/h exact Poisson CI, recall bootstrap CI by positive source (2000 reps), oracle recall @0.5/1/2 FA/h (diagnostic only), recall by condition / label_quality, FA attribution (distractor / scene kind), knock FPR (clip + stream trigger rate). One-line knock switch: `EXCLUDE_KNOCK_FROM_NEG` in `src/doorbell/eval.py` (or env `DOORBELL_EXCLUDE_KNOCK=1`). Clip CIs: bootstrap by positive source clip (negatives by item), 300 reps.

Built by `scripts/build_positives_v2.py` from `data/splits/split_assignment.csv` (v1 split membership) + AudioSet Strong TSVs (`data/raw/audioset_strong/`).

## Decisions per split (all v1 doorbell rows with split in train/val/test)

| split   |   drop_not_in_strong |   drop_strong_no_doorbell |   fsd_verified |   strong |   weak |
|:--------|---------------------:|--------------------------:|---------------:|---------:|-------:|
| test    |                    5 |                        32 |             37 |       48 |      0 |
| train   |                    0 |                       244 |             86 |      215 |     15 |
| val     |                    2 |                         9 |             16 |       15 |      0 |

## Kept positives per split x label_quality

| split   |   fsd_verified |   strong |   weak |
|:--------|---------------:|---------:|-------:|
| test    |             37 |       48 |      0 |
| train   |             86 |      215 |     15 |
| val     |             16 |       15 |      0 |

## v1 real positives per split x corpus (for comparison)

| split   |   audioset |   fsd50k |
|:--------|-----------:|---------:|
| test    |         85 |       37 |
| train   |        474 |       86 |
| val     |         26 |       16 |

Strong crops: n=278, median crop 3.06 s, mean 4.23 s, segments per clip median 1.

Cross-check vs eval framed_posneg (clips with PRESENT doorbell/ding-dong frames): strong-kept eval-test clips flagged present in framed file: 45 / 48.

Leakage check passed: no source group in more than one split among kept positives; no train positive group is assigned to test.

## Sizes
- Clips val: 3925 items (pos 1179 = 31 real sources x 9 conditions + 100 synth x 9; neg 2746). Clips test: 8334 (pos 2115 = 85 real x 9 + 150 synth x 9; neg 6219; hard negatives 2563 + knock 156 all kept).
- v1 real positives test 122 -> 85 (37 fsd_verified + 48 strong); val 42 -> 31 (16 + 15); train 560 -> 316 (86 fsd_verified, 215 strong, 15 weak).
- Streams: val_long 12 h / 259 events; test 24 h / 518 events.

## Loudness-only AUROC (positive vs all negatives; 0.5 = no info)
Final clip RMS: val 0.527, test 0.553 (v1 test 0.548); max-400 ms loudness: val 0.560, test 0.566; pre-norm RMS (not model-visible): test 0.691. Same residual as v1 (+0.05); not exactly 0.5 because positives are sparse events inside a loudness-normalised mix.

## Manifest checksums (sha256)
```
e480892609944937735a65c999562b77c4aaafc696ea70eed2206a648be9cc62  positives.csv
38928f99735144c555c1edde866f16d68f535c117d7d66d6aebfd25d3eac7651  test/manifest.csv
02f84b559a71e4d359c02b5bb6d8f3bd077157613a2b44594cdc340bb8e0496c  val/manifest.csv
c8e29160ecc650dbe7436e276f002541ba2179033ab5c14863f7a7a1ab287f04  test/synth_manifest.csv
387d0d13d69ac1a4ba365dba170ad5aeea32b3f298f7925ce213474917788a04  val/synth_manifest.csv
d4809af3822a81aec747f4259721908fd03dbe2e39a20b4ee2474f672b6b60e0  test/stream/distractors.csv
db9cf3fc78bf46740ab36451960e18d2b9a90f537bd1db91ea8fe8b0e2a45ea1  test/stream/events.csv
602dd34e49652e4bb1721cf73e848ae3e846e731fd42ded80f83d94baa37bdc9  test/stream/scenes.csv
ce136570aa5b2847e9cf44ca974f30db0818b701ffc2d2c1ec4aadc529e31466  val_long/stream/distractors.csv
c2b001be3730f4f130d2b82ff5eb89b058e26ae19e1503273d3c66427a042aa3  val_long/stream/events.csv
85d7fbf640b3298eef7ec40c56be0dd588e24aa9d0802dfd2818aae8569d75fb  val_long/stream/scenes.csv
```

# Results (v2)
| date | model | commit | stream recall@<=1FA/h val-tuned [95% CI by source] | test FA/h [Poisson 95% CI] | oracle recall @0.5/1/2 FA/h | median latency (s) | clip AUPRC (hard) [CI] | recall@1%FPR (hard) [CI] | recall@snr0 | recall speaker | recall synth-unseen | knock FPR clip / stream |
|--|--|--|--|--|--|--|--|--|--|--|--|--|
| 2026-12-13 | PANNs CNN14 zero-shot | 0b8c986 | 0.216 [0.17, 0.27] | 1.21 [0.81, 1.74] | 0.17 / 0.21 / 0.26 | 1.29 | 0.747 [0.72, 0.77] | 0.184 [0.14, 0.23] | 0.179 | 0.289 | 0.139 | 0.000 / 0.000 |
| 2026-12-13 | BEATs AS2M zero-shot (2s/1s) | 0b8c986 | 0.210 [0.16, 0.26] | 0.50 [0.26, 0.87] | 0.21 / 0.23 / 0.29 | 1.25 | 0.767 [0.74, 0.80] | 0.233 [0.18, 0.28] | 0.238 | 0.277 | 0.127 | 0.006 / 0.013 |
| 2026-12-13 | BEATs w2 + mlp_0 (trainmix v1) | 0b8c986 | 0.245 [0.19, 0.30] | 1.58 [1.12, 2.17] | 0.14 / 0.20 / 0.26 | 1.25 | 0.825 [0.80, 0.85] | 0.239 [0.19, 0.29] | 0.272 | 0.328 | 0.207 | 0.000 / 0.013 |
| 2026-12-13 | BEATs w2 + mlp_res_hn (trainmix v1) | 0b8c986 | 0.249 [0.20, 0.30] | 1.83 [1.33, 2.46] | 0.13 / 0.21 / 0.25 | 1.14 | 0.827 [0.80, 0.85] | 0.231 [0.18, 0.28] | 0.306 | 0.366 | 0.253 | 0.000 / 0.013 |
| 2026-12-13 | ensemble: CNN14 zero-shot + BEATs w2 mlp_0 (logit mean) | 0b8c986 | 0.288 [0.23, 0.35] | 1.62 [1.16, 2.22] | 0.20 / 0.25 / 0.29 | 1.07 | 0.816 [0.79, 0.84] | 0.240 [0.19, 0.30] | 0.217 | 0.289 | 0.140 | 0.000 / 0.013 |

Oracle columns are diagnostic only (best recall on the test curve). All heads were trained on trainmix v1 (no new training); post-processing tuned on v2 val_long.

## Clip recall by condition (test, val FPR1% threshold)
| model            |   cheapmic |   clean |   reverb |   snr-5 |   snr0 |   snr10 |   snr20 |   snr5 |   speaker |
|:-----------------|-----------:|--------:|---------:|--------:|-------:|--------:|--------:|-------:|----------:|
| CNN14 zs         |      0.255 |   0.23  |    0.221 |   0.128 |  0.179 |   0.243 |   0.268 |  0.238 |     0.289 |
| BEATs zs         |      0.379 |   0.323 |    0.298 |   0.192 |  0.238 |   0.281 |   0.311 |  0.311 |     0.277 |
| BEATs mlp_0      |      0.4   |   0.464 |    0.332 |   0.217 |  0.272 |   0.34  |   0.357 |  0.336 |     0.328 |
| BEATs mlp_res_hn |      0.387 |   0.472 |    0.362 |   0.23  |  0.306 |   0.336 |   0.421 |  0.374 |     0.366 |
| ens              |      0.332 |   0.328 |    0.268 |   0.136 |  0.217 |   0.294 |   0.336 |  0.268 |     0.289 |

## Stream recall by condition (test)
| model            |   cheapmic |   plain |   reverb |   speaker |
|:-----------------|-----------:|--------:|---------:|----------:|
| CNN14 zs         |      0.208 |   0.212 |    0.207 |     0.242 |
| BEATs zs         |      0.222 |   0.203 |    0.23  |     0.192 |
| BEATs mlp_0      |      0.222 |   0.241 |    0.281 |     0.222 |
| BEATs mlp_res_hn |      0.25  |   0.255 |    0.274 |     0.202 |
| ens              |      0.306 |   0.259 |    0.319 |     0.293 |

## Clip recall by label_quality (n source clips)
| model            | fsd_verified   | strong     | synthetic   |
|:-----------------|:---------------|:-----------|:------------|
| CNN14 zs         | 0.276 (37)     | 0.468 (48) | 0.139 (150) |
| BEATs zs         | 0.457 (37)     | 0.671 (48) | 0.127 (150) |
| BEATs mlp_0      | 0.399 (37)     | 0.704 (48) | 0.207 (150) |
| BEATs mlp_res_hn | 0.417 (37)     | 0.660 (48) | 0.253 (150) |
| ens              | 0.366 (37)     | 0.623 (48) | 0.140 (150) |

## Stream recall by label_quality (n events)
| model            | fsd_verified   | strong      | synthetic   |
|:-----------------|:---------------|:------------|:------------|
| CNN14 zs         | 0.254 (114)    | 0.373 (134) | 0.122 (270) |
| BEATs zs         | 0.307 (114)    | 0.448 (134) | 0.052 (270) |
| BEATs mlp_0      | 0.342 (114)    | 0.522 (134) | 0.067 (270) |
| BEATs mlp_res_hn | 0.333 (114)    | 0.463 (134) | 0.107 (270) |
| ens              | 0.368 (114)    | 0.522 (134) | 0.137 (270) |

## Knock / FA attribution / chosen post-processing
| model            | clip_knock                                        | stream_knock                      |   hard_trig | fa_attr                           | fa_scene                                                                                                 | chosen                                                     |   real |
|:-----------------|:--------------------------------------------------|:----------------------------------|------------:|:----------------------------------|:---------------------------------------------------------------------------------------------------------|:-----------------------------------------------------------|-------:|
| CNN14 zs         | {"n": 156, "fpr": 0.0, "n_fa": 0}                 | {"n": 80, "trigger_rate": 0.0}    |      0.0178 | {"hard_negative": 21, "none": 8}  | {"speech": 11, "tonal_music": 6, "crowd_music": 4, "household": 4, "babble": 3, "quiet": 1}              | {"k": 2, "thr": 0.482, "recall": 0.197, "fa_per_h": 1.0}   | 0.3185 |
| BEATs zs         | {"n": 156, "fpr": 0.00641025641025641, "n_fa": 1} | {"n": 80, "trigger_rate": 0.0125} |      0.0059 | {"none": 7, "hard_negative": 5}   | {"tonal_music": 6, "babble": 3, "music": 1, "crowd_music": 1, "speech": 1}                               | {"k": 1, "thr": 0.525, "recall": 0.239, "fa_per_h": 0.75}  | 0.3831 |
| BEATs mlp_0      | {"n": 156, "fpr": 0.0, "n_fa": 0}                 | {"n": 80, "trigger_rate": 0.0125} |      0.0096 | {"none": 24, "hard_negative": 14} | {"tonal_music": 10, "babble": 8, "quiet": 8, "household": 6, "speech": 3, "crowd_music": 2, "music": 1}  | {"k": 1, "thr": 0.998, "recall": 0.351, "fa_per_h": 0.917} | 0.4395 |
| BEATs mlp_res_hn | {"n": 156, "fpr": 0.0, "n_fa": 0}                 | {"n": 80, "trigger_rate": 0.0125} |      0.0104 | {"none": 32, "hard_negative": 12} | {"household": 13, "tonal_music": 12, "quiet": 7, "babble": 6, "speech": 4, "crowd_music": 1, "music": 1} | {"k": 1, "thr": 0.96, "recall": 0.351, "fa_per_h": 1.0}    | 0.4032 |
| ens              | {"n": 156, "fpr": 0.0, "n_fa": 0}                 | {"n": 80, "trigger_rate": 0.0125} |      0.0155 | {"none": 21, "hard_negative": 18} | {"household": 16, "tonal_music": 9, "quiet": 5, "babble": 4, "speech": 3, "crowd_music": 2}              | {"k": 1, "thr": 0.886, "recall": 0.305, "fa_per_h": 1.0}   | 0.4516 |

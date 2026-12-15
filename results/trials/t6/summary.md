# Trial 6: distillation of the ensemble into one small causal student

Constraint: one model, <=300 MB VRAM, <=15 ms GPU per 1 s hop (streaming, causal), CPU fallback. Code: `src/doorbell/{teacher,student}.py`, `scripts/t6_*.py`, `scripts/run_t6_eval.sh`. Rows: `results/leaderboards/v2_curated.md` (curated headline + deploy columns), `results/leaderboards/v2_t4_runs.md` (official), reports `results/v2/t6_*_t4/`, diagnostics `results/trials/t6/diag_*.md`, selection logs `results/trials/t6/select_*.json`. Release candidate: `data/release_candidate/` (gitignored).

## Teacher
Chosen by val_union (36 h) curated recall at <=1 FA/h (`results/trials/t6/teacher_select.json`): T4 ensemble 0.463 vs T5 curated ensemble 0.436 (val-only searches over mixed T4/T5 members gave 0.449-0.479, within noise, and need 2 fPaSST checkpoints) -> **T4-ens = 0.6 BEATs-MLP(D_r3) + 0.2 fPaSST FT(mined r1) + 0.2 CNN14 zs, logit mean**. `Teacher` wrapper: exact stream parity with the saved scores (max |dp| 1e-4); 261 M params.

## Distillation data (TRAIN split only), teacher compute
| part | windows | teacher | time |
|--|--|--|--|
| curated SedMix mixtures (seed 6006) + GT 40 ms frame targets | 80 000 | 10 bins/window (BEATs/CNN14 per bin; fPaSST one pass per window) | ~75 min on 1.5 V100 (17 win/s/GPU) |
| 48 h mining stream (negatives only): teacher causal stream scores for all 172 800 s, then 18 000 windows: 7 000 top-score (NMS 6 s), 4 000 mid (95-99.9 % quantile), 7 000 random | 18 000 | exact causal stream targets | 90 min (cuda:1, shared) |
| iteration 2: + 30 000 mixtures (seed 6007) + 11 166 student-mined windows (top student scores / largest student-minus-teacher gap on the mining stream, teacher targets from the stored stream scores) | 41 166 | as above | ~35 min |
Storage: int16 audio memmap 31 GB (iter 1, 98 000 windows) / 44 GB (iter 2, 139 166 windows) + float labels; precomputed (not online). Note the mining stream was used to train the teacher members, so the teacher is already suppressed there (9 frames >= its val threshold in 48 h).

## Students / training
frame_mn10 (3.83 M params; 2.97 M deployed, head sliced to the 2 target rows) and frame_mn06 (1.62 M / 1.10 M), PretrainedSED AS-strong init, no sequence model (conv only). Binary frame logit = logsumexp(Doorbell, Ding-dong), 1 s score = max over its 25 frames, streaming = last W seconds, hop 1 s, last bin.
Loss: lam_gt*frame-BCE(GT) + alpha*[soft-BCE vs sigmoid(teacher logit) + beta*Huber(logit)] with bin weights (ramp, last second x2, tail weight 1+4*p_teacher on bins without GT doorbell) + 0.02*KD of the 445 other AudioSet outputs to the original student; AdamW, fp16 autocast, bs 64, cosine; random context crops (last 4-10 s) with p=0.5.
Run 1 (16 000 steps, ~83 min each): s1 mn10 (lr 1e-3, lam_gt .5, beta .05), s2 mn06; mixture-only ablation s0 (6 000 steps). Iteration 2 (16 000 steps from s1, lr 5e-4, 139 k windows): s3 (as s1) and s4 (lam_gt .2, beta .2) on the other GPU.

## Val (val_union 36 h, curated recall at <=1 FA/h; teacher 0.463; "good enough" >= 0.417)
| run / ckpt | W=10 | W=4 |
|--|--|--|
| s0 mixture only, 4k steps | 0.329 | |
| s1 mn10 run 1: 4k / 8k / 12k / 14k / 16k | 0.323 / 0.348 / **0.373** / 0.359 / 0.370 | 12k: 0.400 |
| s2 mn06 run 1: 8k / 12k / 16k | 0.323 / 0.312 / 0.340 | 16k: 0.367 |
| s3 mn10 iter 2: 8k / 12k / 16k | 0.375 / 0.378 / 0.375 | 12k: 0.389 |
| s4 mn10 iter 2: 8k / 12k / 16k | **0.384** / 0.373 / 0.381 | 8k **0.438**, 16k 0.416 |
Window length (s4 8k): W=2 0.419, 3 0.436, **4 0.438**, 5 0.433, 6 0.419, 8 0.384, 10 0.384 (`select_s4_W*.json`). Shorter streaming windows are better for every checkpoint tested (+0.03 on average): the student was trained with crops and the long left context only adds false alarms. Selection (checkpoint and W, val only, 14 checkpoints x a few W; val has 365 curated events so differences of ~0.02 are noise): **s4 step 8000, W=4: 0.438 = 94.6 % of the teacher** (criterion met; at W=10 the best was 0.384 = 83 %).

## Test (24 h, 248 real / 217 curated events; thresholds from val_union; CIs bootstrap by source)
| model | params | curated recall @FA/h [CI] | official recall @FA/h [CI] | near-arena (SNR>=5) recall | speaker | knock FPR clip/stream |
|--|--|--|--|--|--|--|
| T4-ens (teacher) | 261 M | 0.544 [0.44, 0.65] @0.88 | 0.488 [0.39, 0.58] @0.88 | 0.564 | 0.315 | 0.000 / 0.013 |
| T5-ens | 261 M | 0.521 [0.42, 0.62] @0.50 | 0.464 [0.37, 0.56] @0.50 | 0.544 | 0.336 | 0.000 / 0.013 |
| **student mn10 s4-8k, W=4 (release candidate)** | 2.97 M | **0.516 [0.42, 0.62] @0.92** | **0.468 [0.37, 0.56] @0.92** | 0.564 | 0.285 | 0.000 / 0.013 |
| student mn10 s1-12k (run 1), W=10 | 2.97 M | 0.502 [0.40, 0.60] @0.38 | 0.444 [0.35, 0.54] @0.38 | 0.530 | 0.277 | 0.000 / 0.013 |
| student mn10 s4-8k, W=10 | 2.97 M | 0.493 [0.39, 0.59] @0.62 | 0.440 [0.34, 0.53] @0.62 | 0.550 | 0.285 | 0.000 / 0.013 |
| student mn10 s3-12k, W=10 | 2.97 M | 0.507 [0.41, 0.60] @0.71 | 0.448 [0.35, 0.54] @0.71 | 0.537 | 0.264 | 0.000 / 0.013 |
| student mn10 s4-16k, W=10 | 2.97 M | 0.512 [0.41, 0.61] @0.83 | 0.456 [0.36, 0.55] @0.83 | 0.557 | 0.302 | 0.000 / 0.000 |
| student mn06 s2-16k, W=10 | 1.10 M | 0.493 [0.40, 0.59] @0.71 | 0.435 [0.34, 0.53] @0.71 | 0.537 | 0.332 | 0.000 / 0.000 |
Release candidate per subtype (hit/n events): chime_dingdong 15/22, electronic_melody 11/13, ringing_bell_electric 7/26, buzzer 0/8, mechanical_handbell 5/14, audioset_strong 74/134 (teacher: 16/22, 10/13, 7/26, 0/8, 7/14, 78/134). Same weaknesses as the teacher (buzzers 0/8, ringing_bell 27 %); the student does not fix them and the test CIs of student and teacher overlap completely. Full per-condition numbers: `results/v2/t6_s4_mn10_it2b_8k_W4_t4/report.md`, diagnostics `results/trials/t6/diag_t6_s4_mn10_it2b_8k_W4.md`.
Iteration 2 vs run 1 on test is not distinguishable (0.49-0.52 vs 0.50); the large effect is the streaming window length, not more data/mining.

## Deployability (V100, fp16, batch 1, median of 200 after 50 warm-up; `results/trials/t6/deploy_*.json`)
| model | params | VRAM peak (weights+act, no CUDA ctx) | V100 ms / hop | RTX 3050 est. (x3-4) | CPU ms/hop 1 thr / 4 thr |
|--|--|--|--|--|--|
| teacher T4/T5 ensemble | 261 M | ~560 MB (BEATs+fPaSST) + CNN14 ~155 MB fp16 weights | 38.5 eager (BEATs 22.1, fPaSST 11.9, CNN14 4.5) | 116-154 | 1365 / 489 |
| **student mn10, W=4** | 2.97 M | **21 MB** (weights 7 MB fp16) | 11.6 eager / **1.6 CUDA graph** | **4.9-6.5 (graph)**; eager would be ~35-46 | 50 / 29 (torch); ONNX Runtime 33 / 11 |
| student mn10, W=10 | 2.97 M | 27 MB | 12.8 eager / 2.1 graph | 6.2-8.3 (graph) | 98 / 45 |
| student mn06, W=4 / 10 | 1.10 M | 16 / 20 MB | 11.4 / 12.2 eager; 1.4 / 1.8 graph | 4.2-5.6 / 5.3-7.1 (graph) | 27 / 26 and 62 / 37 |
The 3050 factor is an assumption, not measured. Eager python dispatch (~11-12 ms here) is launch-bound and would not fit 15 ms on the laptop: the robot must run the student through a CUDA graph / TensorRT / ONNX Runtime-CUDA (pure GPU time 1.6 ms on V100). The CUDA context (~250-400 MB per process) is not in the VRAM column; weights+activations are two orders of magnitude below the 300 MB budget.
ONNX (waveform W s -> last-second logit; the mel front end is re-implemented with conv1d/matmul, `MelFast`, verified to 2e-4 against the PretrainedSED mel): max |torch - onnxruntime| = 2.4e-6 on 50 random 4 s windows (`data/release_candidate/student_frame_mn10_W4.parity.json`).

## Recommendation
Release the **frame_mn10 student, W=4 s hop 1 s, k=1, thr 0.376, cooldown 3 s** (`data/release_candidate/{student_frame_mn10_W4.onnx,.pt,postproc.json}`): 3 M params, 21 MB VRAM, 1.6 ms (graph) per hop, curated 0.516 / official 0.468 at 0.92 FA/h on the frozen test (teacher 0.544 / 0.488 at 0.88; difference inside the CIs), 95 % of the teacher on val. Caveats: (1) checkpoint and W were chosen on val among a few dozen candidates, so the val ratio of 94.6 % is optimistic; the safer statement is "about 90-95 % of the teacher"; (2) at W=10 the student is only 83 % of the teacher on val and 91-93 % on test; (3) the thresholds are tuned for <=1 FA/h on val and gave 0.92 FA/h on test; (4) it inherits the teacher's blind spots (buzzers, bell-type electric ringers, low SNR). Further gains need new/other training positives, not more distillation compute.
Leftover (not run): the T5 SED control (`n4unc`) clip + test-stream extraction was interrupted in Trial 5 and is still missing; only its val streams were finished.

# Leaderboard (SKUBA-DB-Bench v2)

> **Trial 5 addendum (curated headline, parallel to the official one).** The official headline column below is UNCHANGED. A second, *curated* headline is reported in
> `results/LEADERBOARD_v2_curated.md` (computed from the same saved scores, no re-inference): real events whose Freesound metadata subtype (rules in `configs/doorbell_curation.yaml`,
> output `results/curation/doorbell_subtypes.csv`) is not `not_doorbell` (bicycle bells, clocks, airplane chimes, train/PA chimes, shop-door bells ... ). `not_doorbell` events stay in the stream
> (a detection inside one is neither a hit nor a FA) and are not turned into negatives. Post-processing for the curated column is tuned on CURATED val events. Recall per subtype is listed there too.
> Curation uses human metadata only, never model scores.

**Headline change (2026-12-13, lead decision).** RoboCup@Home's rulebook says "any traditional doorbell sound", so the v2 headline is now **real-only stream recall**:
event recall over events whose source is a real recording (fsd_verified + strong; 248 of 518 test events, 131 of 259 val_long events) at the val-tuned operating
point (post-processing k, threshold chosen on val_long to maximise REAL-event recall at <= 1 FA/h). FA/h is still counted over the whole 24 h stream (FAs do not depend on
event type; the 270 synthetic events still count as events a detection can fall in, so they are never FAs). The all-events recall and the synthetic-event recall are kept as
diagnostic columns, and an all-events recall tuned on all events (the old headline) is archived in `results/LEADERBOARD_v2_old_headline.md`. Oracle columns are real-event recall on
the test curve (diagnostic only). CIs: bootstrap by positive source (2000 reps); FA/h exact Poisson.
All rows below are recomputed/evaluated under the new tuning (the 5 first rows re-scored from saved scores, no re-inference).
Stream: test 24 h; post-processing tuned on val_long (12 h).

| date | model | commit | **real stream recall @<=1FA/h val-tuned [95% CI by source]** | all-events stream recall [CI] | synthetic-event stream recall | test FA/h [Poisson 95% CI] | oracle real recall @0.5/1/2 FA/h | median latency (s) | clip AUPRC (hard) [CI] | recall@1%FPR (hard) [CI] | recall@1%FPR (hard, real pos only) | recall@snr0 | recall speaker | recall synth-unseen | knock FPR clip / stream |
|--|--|--|--|--|--|--|--|--|--|--|--|--|--|--|--|
| 2026-12-13 | PANNs CNN14 zero-shot | cb9211d | **0.310** [0.23, 0.39] | 0.208 [0.16, 0.26] | 0.115 | 1.21 [0.81, 1.74] | 0.26 / 0.30 / 0.38 | 1.45 | 0.747 [0.72, 0.77] | 0.184 [0.14, 0.23] | 0.331 | 0.179 | 0.289 | 0.139 | 0.000 / 0.000 |
| 2026-12-13 | BEATs AS2M zero-shot (2s/1s) | cb9211d | **0.383** [0.29, 0.47] | 0.210 [0.16, 0.26] | 0.052 | 0.50 [0.26, 0.87] | 0.38 / 0.40 / 0.48 | 1.25 | 0.767 [0.74, 0.80] | 0.233 [0.18, 0.28] | 0.502 | 0.238 | 0.277 | 0.127 | 0.006 / 0.013 |
| 2026-12-13 | BEATs w2 + mlp_0 (trainmix v1) | cb9211d | **0.440** [0.35, 0.53] | 0.245 [0.19, 0.30] | 0.067 | 1.58 [1.12, 2.17] | 0.27 / 0.38 / 0.45 | 1.25 | 0.825 [0.80, 0.85] | 0.239 [0.19, 0.29] | 0.486 | 0.272 | 0.328 | 0.207 | 0.000 / 0.013 |
| 2026-12-13 | BEATs w2 + mlp_res_hn (trainmix v1) | cb9211d | **0.403** [0.31, 0.49] | 0.249 [0.20, 0.30] | 0.107 | 1.83 [1.33, 2.46] | 0.25 / 0.36 / 0.41 | 1.14 | 0.827 [0.80, 0.85] | 0.231 [0.18, 0.28] | 0.437 | 0.306 | 0.366 | 0.253 | 0.000 / 0.013 |
| 2026-12-13 | ensemble: CNN14 zero-shot + BEATs w2 mlp_0 (logit mean) | cb9211d | **0.448** [0.35, 0.54] | 0.278 [0.22, 0.34] | 0.122 | 1.33 [0.91, 1.88] | 0.36 / 0.43 / 0.46 | 1.15 | 0.816 [0.79, 0.84] | 0.240 [0.19, 0.30] | 0.478 | 0.217 | 0.289 | 0.140 | 0.000 / 0.013 |
| 2026-12-13 | SED fPaSST AS-strong zero-shot (causal W=10 s, hop 1 s) | d696567 | **0.254** [0.18, 0.33] | 0.158 [0.12, 0.20] | 0.070 | 0.62 [0.35, 1.03] | 0.25 / 0.31 / 0.42 | 1.38 | 0.852 [0.83, 0.88] | 0.310 [0.24, 0.40] | 0.528 | 0.268 | 0.400 | 0.207 | 0.000 / 0.000 |
| 2026-12-13 | SED ATST-F AS-strong zero-shot (causal W=10 s, hop 1 s) | d696567 | **0.274** [0.20, 0.34] | 0.166 [0.13, 0.21] | 0.067 | 0.38 [0.17, 0.71] | 0.28 / 0.34 / 0.46 | 1.28 | 0.824 [0.80, 0.85] | 0.288 [0.23, 0.35] | 0.545 | 0.230 | 0.349 | 0.140 | 0.000 / 0.000 |
| 2026-12-13 | SED BEATs AS-strong zero-shot (causal W=10 s, hop 1 s) | d696567 | **0.246** [0.17, 0.32] | 0.143 [0.11, 0.18] | 0.048 | 0.54 [0.29, 0.93] | 0.24 / 0.31 / 0.38 | 2.23 | 0.847 [0.82, 0.87] | 0.317 [0.25, 0.39] | 0.591 | 0.281 | 0.417 | 0.189 | 0.000 / 0.000 |
| 2026-12-13 | SED M2D AS-strong zero-shot (causal W=10 s, hop 1 s) | d696567 | **0.230** [0.16, 0.30] | 0.120 [0.08, 0.16] | 0.019 | 0.29 [0.12, 0.60] | 0.30 / 0.36 / 0.45 | 1.50 | 0.843 [0.82, 0.87] | 0.334 [0.28, 0.40] | 0.596 | 0.260 | 0.336 | 0.167 | 0.000 / 0.000 |
| 2026-12-13 | SED fPaSST fine-tuned n4 (24k steps, causal W=10 s, hop 1 s) | 1c9fda2 | **0.363** [0.27, 0.46] | 0.187 [0.13, 0.24] | 0.026 | 0.29 [0.12, 0.60] | 0.37 / 0.44 / 0.50 | 1.28 | 0.835 [0.81, 0.86] | 0.257 [0.20, 0.31] | 0.532 | 0.272 | 0.294 | 0.113 | 0.000 / 0.000 |
| 2026-12-13 | SED fPaSST fine-tuned n8 (step 18k, causal W=10 s, hop 1 s) | 1c9fda2 | **0.343** [0.26, 0.42] | 0.189 [0.14, 0.24] | 0.048 | 0.54 [0.29, 0.93] | 0.30 / 0.40 / 0.46 | 1.38 | 0.834 [0.81, 0.86] | 0.283 [0.23, 0.37] | 0.524 | 0.332 | 0.366 | 0.217 | 0.000 / 0.000 |
| 2026-12-13 | ensemble: BEATs w2 mlp_0 (0.75) + SED fPaSST FT n4 (0.25) (logit mean; weight val_long-selected) | 1c9fda2 | **0.480** [0.38, 0.57] | 0.290 [0.23, 0.36] | 0.115 | 2.04 [1.51, 2.70] | 0.37 / 0.44 / 0.48 | 1.04 | 0.846 [0.82, 0.87] | 0.272 [0.22, 0.33] | 0.544 | 0.272 | 0.311 | 0.166 | 0.000 / 0.013 |

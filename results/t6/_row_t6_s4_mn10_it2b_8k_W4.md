# Leaderboard v2 -- curated headline (Trial 5)

See results/curation/summary.md for the subtype definitions. Computed from saved scores, no re-inference.
Official = real events (fsd_verified + strong) incl. not_doorbell items. Curated = real events whose subtype != not_doorbell (`not_doorbell` events stay in the stream: a detection inside one is neither a hit nor a FA).
Test: 248 real events (217 curated), 24 h. CIs: bootstrap by source (2000). Post-processing for the curated column is tuned on CURATED val events (val_union 36 h: 398 real / 365 curated events).

| model | commit | tuning | **OFFICIAL real recall @<=1FA/h [CI]** (tuned on real val) | FA/h | **CURATED real recall @<=1FA/h [CI]** (tuned on curated val) | FA/h [Poisson CI] | curated recall at the official op. point | val curated recall (in-sample) | recall chime_dingdong (hit/n events; n src) | recall electronic_melody (hit/n events; n src) | recall ringing_bell_electric (hit/n events; n src) | recall buzzer (hit/n events; n src) | recall mechanical_handbell (hit/n events; n src) | recall audioset_strong (hit/n events; n src) | recall unknown (hit/n events; n src) | recall not_doorbell (excluded) | k, thr |
|--|--|--|--|--|--|--|--|--|--|--|--|--|--|--|--|--|--|
| [T6] distilled student frame_mn10 (iter 2, step 8k), 4 s streaming window [RELEASE CANDIDATE] | 0ed2a38 | val_union | 0.468 [0.37, 0.56] | 0.92 | **0.516** [0.42, 0.62] | 0.92 [0.57, 1.39] | 0.516 | 0.438 | 0.68 (15/22; 8) | 0.85 (11/13; 4) | 0.27 (7/26; 6) | 0.00 (0/8; 2) | 0.36 (5/14; 4) | 0.55 (74/134; 46) | - | 0.13 (4/31; 10) | 1, 0.376 |

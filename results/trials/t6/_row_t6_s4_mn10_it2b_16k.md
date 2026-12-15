# Leaderboard v2 -- curated headline (Trial 5)

See results/curation/summary.md for the subtype definitions. Computed from saved scores, no re-inference.
Official = real events (fsd_verified + strong) incl. not_doorbell items. Curated = real events whose subtype != not_doorbell (`not_doorbell` events stay in the stream: a detection inside one is neither a hit nor a FA).
Test: 248 real events (217 curated), 24 h. CIs: bootstrap by source (2000). Post-processing for the curated column is tuned on CURATED val events (val_union 36 h: 398 real / 365 curated events).

| model | commit | tuning | **OFFICIAL real recall @<=1FA/h [CI]** (tuned on real val) | FA/h | **CURATED real recall @<=1FA/h [CI]** (tuned on curated val) | FA/h [Poisson CI] | curated recall at the official op. point | val curated recall (in-sample) | recall chime_dingdong (hit/n events; n src) | recall electronic_melody (hit/n events; n src) | recall ringing_bell_electric (hit/n events; n src) | recall buzzer (hit/n events; n src) | recall mechanical_handbell (hit/n events; n src) | recall audioset_strong (hit/n events; n src) | recall unknown (hit/n events; n src) | recall not_doorbell (excluded) | k, thr |
|--|--|--|--|--|--|--|--|--|--|--|--|--|--|--|--|--|--|
| [T6] distilled student frame_mn10 (iter 2, lam_gt .2 beta .2, step 16k) | 0ed2a38 | val_union | 0.456 [0.36, 0.55] | 0.83 | **0.512** [0.41, 0.61] | 0.83 [0.51, 1.29] | 0.512 | 0.381 | 0.73 (16/22; 8) | 0.77 (10/13; 4) | 0.27 (7/26; 6) | 0.00 (0/8; 2) | 0.43 (6/14; 4) | 0.54 (72/134; 46) | - | 0.06 (2/31; 10) | 1, 0.418 |

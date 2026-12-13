# SKUBA-DB-Bench v2: real positive lists (human-label filtering)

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
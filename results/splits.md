# SKUBA-DB-Bench v1 splits

Assignment by **source_group** (FSD50K uploader / AudioSet ytid / ESC-50 freesound id / MUSAN file / DEMAND environment / RIR room).
File: `data/splits/split_assignment.csv` (column `split` in train/val/test/drop, `drop_reason`). Built by `scripts/make_splits.py` (seed 20240611).

## Rules actually applied
- Doorbell: test = FSD50K eval + AudioSet eval; val = FSD50K dev_val + 30% of AudioSet bal_train groups; train = rest.
- Negatives (hard/knock/general): test = FSD50K eval + AudioSet eval + ESC-50 fold5; val = FSD50K dev_val + ESC-50 fold4 + 50% of AudioSet bal_train groups; train = rest.
- Group crossing: any group with a clip in test -> its non-test clips are dropped. FSD50K dev uploaders spread over train/val (926 groups) are moved *whole* to val (p=0.10) or train (instead of dropping, to keep val size).
- Dropped: FSD50K 151893 (silent) and doorbells with peak < 0.01; RIRS_NOISES point-source noises (byte-identical copies of MUSAN noise/free-sound); near-duplicate positives (below).
- DEMAND by environment: test = ['DLIVING', 'OMEETING', 'PCAFETER', 'STRAFFIC']; val = ['DKITCHEN', 'OHALLWAY', 'PSTATION']; train = other 10.
- MUSAN 70/10/20 by file stratified by sub-corpus (speaker/artist ids are not in MUSAN metadata; file is the finest available unit). RIRs: real RIRs by room (RVB2014/RWCP/AIR), simulated by room (600 rooms), 70/10/20; isotropic noises follow their room's split.

## Log
- group-crossing groups resolved: {'positives_crossing_groups': 0, 'negatives_crossing_groups': 928}
- dropped silent/low-peak doorbells: 1
- cross-split pair similarity quantiles: {0.5: 0.58, 0.9: 0.776, 0.99: 0.884, 0.999: 0.938, 1.0: 0.998}
- pairs >= 0.8: 6958, >= 0.9: 579, >= 0.95: 45
- near-duplicate positives removed from non-test side: 26 (pairs flagged 45)
- within-test duplicate pairs (kept, info): 9

## Counts per role x split

| role             |   ('clips', 'test') |   ('clips', 'train') |   ('clips', 'val') |   ('minutes', 'test') |   ('minutes', 'train') |   ('minutes', 'val') |   ('groups', 'test') |   ('groups', 'train') |   ('groups', 'val') |
|:-----------------|--------------------:|---------------------:|-------------------:|----------------------:|-----------------------:|---------------------:|---------------------:|----------------------:|--------------------:|
| doorbell         |                 122 |                  560 |                 42 |                  20   |                   85.3 |                  6.5 |                  117 |                   508 |                  40 |
| general_negative |                9431 |                36045 |               3603 |                1490.6 |                 4135.6 |                490.1 |                 2516 |                  4220 |                1641 |
| hard_negative    |                2565 |                 3132 |                887 |                 441.6 |                  423.7 |                143.1 |                 2027 |                  1431 |                 820 |
| knock            |                 156 |                  293 |                 61 |                  20.2 |                   22.3 |                  8   |                  145 |                   123 |                  53 |
| music_bg         |                 132 |                  461 |                 67 |                 523.4 |                 1748.8 |                284.7 |                  132 |                   461 |                  67 |
| noise_bg         |                 270 |                  873 |                151 |                 397.2 |                 1105.3 |                276.4 |                  252 |                   818 |                 142 |
| rir              |               12054 |                42241 |               6030 |                 237.2 |                  818   |                119.7 |                  139 |                   485 |                  69 |
| speech_bg        |                  86 |                  298 |                 42 |                 721   |                 2526.2 |                379.7 |                   86 |                   298 |                  42 |

Dropped rows: {'dup_of_musan_free_sound': 843, 'near_duplicate_of_higher_split': 26, 'group_in_test': 2, 'silent_or_peak<0.01': 1}
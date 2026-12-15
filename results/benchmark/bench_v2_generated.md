# SKUBA-DB-Bench v2

Frozen benchmark (val + test). v2 build: `scripts/prep_bench_v2.sh` -> `DOORBELL_BENCH=v2 build_bench_clips.py {val,test}` -> `DOORBELL_BENCH=v2 build_bench_stream.py {val_long,test}` -> `DOORBELL_BENCH=v2 bench_report.py`.
Audio lives in the bench dir (gitignored); CHECKSUMS.txt there has sha256 of every manifest/audio file. Test must not be changed; changes = new version.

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

## Clip benchmark: val

Items: 3925 (pos 1179, neg 2746); each item 10 s, 16 kHz mono FLAC.

Positives per condition x source:

| condition   |   doorbell |   doorbell_synth |
|:------------|-----------:|-----------------:|
| cheapmic    |         31 |              100 |
| clean       |         31 |              100 |
| reverb      |         31 |              100 |
| snr-5       |         31 |              100 |
| snr0        |         31 |              100 |
| snr10       |         31 |              100 |
| snr20       |         31 |              100 |
| snr5        |         31 |              100 |
| speaker     |         31 |              100 |

Negatives per condition x role:

| condition   |   background |   general_negative |   hard_negative |   knock |
|:------------|-------------:|-------------------:|----------------:|--------:|
| bgonly      |          226 |                  0 |               0 |       0 |
| cheapmic    |           74 |                148 |             114 |       9 |
| clean       |            0 |                165 |              96 |      12 |
| reverb      |            0 |                164 |             103 |       2 |
| snr-5       |            0 |                195 |             122 |       6 |
| snr0        |            0 |                175 |              89 |       7 |
| snr10       |            0 |                155 |              98 |      10 |
| snr20       |            0 |                151 |              87 |       6 |
| snr5        |            0 |                167 |              85 |       4 |
| speaker     |            0 |                178 |              93 |       5 |

Positive items per source corpus: {"synth": 900, "fsd50k": 144, "audioset": 135}

Positive source clips (distinct): {"audioset": 15, "fsd50k": 16, "synth": 100}

Background types: {"noise": 901, "babble": 862, "music": 696, "speech": 511, "machine": 511, "roomtone": 444}

Mix-derived SNR (dB, active-region power, from stems before loudness normalisation) of positives; bins (-10,-2.5,2.5,7.5,12.5,22.5,45]: [131, 152, 296, 310, 159, 131]

Single-feature AUROC (positive vs ALL negatives; 0.5 = no information):

|       |   rms |   peak |   crest |   st_max |   st_range |   frac_active |   centroid |   pre_norm_dbfs |   src_active_s |
|:------|------:|-------:|--------:|---------:|-----------:|--------------:|-----------:|----------------:|---------------:|
| AUROC | 0.527 |  0.443 |   0.432 |     0.56 |      0.641 |         0.405 |      0.513 |           0.594 |          0.264 |

Per-condition AUROC of loudness features (rms = final clip RMS dBFS (post-normalisation); st_max = max 400 ms loudness; pre_norm_dbfs = RMS before normalisation, NOT available to a model):

|          |   rms |   st_max |   pre_norm_dbfs |
|:---------|------:|---------:|----------------:|
| cheapmic | 0.468 |    0.516 |           0.558 |
| clean    | 0.571 |    0.614 |           0.63  |
| reverb   | 0.593 |    0.635 |           0.664 |
| snr-5    | 0.498 |    0.501 |           0.717 |
| snr0     | 0.479 |    0.473 |           0.718 |
| snr10    | 0.565 |    0.596 |           0.672 |
| snr20    | 0.555 |    0.578 |           0.706 |
| snr5     | 0.513 |    0.527 |           0.685 |
| speaker  | 0.546 |    0.569 |           0.659 |

Loudness (final clip RMS dBFS) mean/std per label: {"mean": {"0": -26.13, "1": -25.61}, "std": {"0": 5.52, "1": 5.31}}

## Clip benchmark: test

Items: 8334 (pos 2115, neg 6219); each item 10 s, 16 kHz mono FLAC.

Positives per condition x source:

| condition   |   doorbell |   doorbell_synth |
|:------------|-----------:|-----------------:|
| cheapmic    |         85 |              150 |
| clean       |         85 |              150 |
| reverb      |         85 |              150 |
| snr-5       |         85 |              150 |
| snr0        |         85 |              150 |
| snr10       |         85 |              150 |
| snr20       |         85 |              150 |
| snr5        |         85 |              150 |
| speaker     |         85 |              150 |

Negatives per condition x role:

| condition   |   background |   general_negative |   hard_negative |   knock |
|:------------|-------------:|-------------------:|----------------:|--------:|
| bgonly      |          411 |                  0 |               0 |       0 |
| cheapmic    |           89 |                317 |             304 |      17 |
| clean       |            0 |                338 |             274 |      19 |
| reverb      |            0 |                368 |             281 |      13 |
| snr-5       |            0 |                316 |             283 |      23 |
| snr0        |            0 |                330 |             314 |      16 |
| snr10       |            0 |                321 |             260 |      18 |
| snr20       |            0 |                313 |             297 |      17 |
| snr5        |            0 |                340 |             267 |      16 |
| speaker     |            0 |                357 |             283 |      17 |

Positive items per source corpus: {"synth": 1350, "audioset": 432, "fsd50k": 333}

Positive source clips (distinct): {"audioset": 48, "fsd50k": 37, "synth": 150}

Background types: {"noise": 1871, "babble": 1851, "music": 1506, "speech": 1100, "machine": 1085, "roomtone": 921}

Mix-derived SNR (dB, active-region power, from stems before loudness normalisation) of positives; bins (-10,-2.5,2.5,7.5,12.5,22.5,45]: [235, 261, 553, 552, 279, 235]

Single-feature AUROC (positive vs ALL negatives; 0.5 = no information):

|       |   rms |   peak |   crest |   st_max |   st_range |   frac_active |   centroid |   pre_norm_dbfs |   src_active_s |
|:------|------:|-------:|--------:|---------:|-----------:|--------------:|-----------:|----------------:|---------------:|
| AUROC | 0.553 |  0.415 |   0.359 |    0.566 |      0.582 |         0.431 |      0.519 |           0.691 |          0.306 |

Per-condition AUROC of loudness features (rms = final clip RMS dBFS (post-normalisation); st_max = max 400 ms loudness; pre_norm_dbfs = RMS before normalisation, NOT available to a model):

|          |   rms |   st_max |   pre_norm_dbfs |
|:---------|------:|---------:|----------------:|
| cheapmic | 0.566 |    0.586 |           0.675 |
| clean    | 0.593 |    0.589 |           0.745 |
| reverb   | 0.586 |    0.618 |           0.76  |
| snr-5    | 0.51  |    0.499 |           0.784 |
| snr0     | 0.522 |    0.5   |           0.787 |
| snr10    | 0.556 |    0.553 |           0.762 |
| snr20    | 0.593 |    0.608 |           0.723 |
| snr5     | 0.556 |    0.56  |           0.783 |
| speaker  | 0.542 |    0.571 |           0.756 |

Loudness (final clip RMS dBFS) mean/std per label: {"mean": {"0": -26.23, "1": -25.17}, "std": {"0": 5.45, "1": 5.54}}

## Stream benchmark: val_long

720 min = 12.0 h in 72 chunks; 259 doorbell events, 722 distractors, 607 scenes.

Events by condition: {"plain": 89, "reverb": 66, "speaker": 58, "cheapmic": 46}

Events by source type: {"synth": 128, "audioset": 67, "fsd50k": 64}

Events by label_quality: {"synthetic": 128, "strong": 67, "fsd_verified": 64}; distinct positive sources 96; events per source median 2, max 7

Event SNR histogram (bins -5,0,5,10,15,20): [53, 57, 41, 52, 56]

Event duration (s) active region: median 2.9, max 10.3

Distractors by role: {"hard_negative": 689, "knock": 33}; per hour: 60.2

Scenes (count): {"household": 123, "music": 105, "babble": 94, "tonal_music": 81, "speech": 72, "quiet": 69, "crowd_music": 63}; share of time by kind: {"babble": 0.163, "crowd_music": 0.106, "household": 0.206, "music": 0.174, "quiet": 0.103, "speech": 0.115, "tonal_music": 0.133}

## Stream benchmark: test

1440 min = 24.0 h in 144 chunks; 518 doorbell events, 1431 distractors, 1226 scenes.

Events by condition: {"plain": 212, "reverb": 135, "speaker": 99, "cheapmic": 72}

Events by source type: {"synth": 270, "audioset": 134, "fsd50k": 114}

Events by label_quality: {"synthetic": 270, "strong": 134, "fsd_verified": 114}; distinct positive sources 212; events per source median 2, max 9

Event SNR histogram (bins -5,0,5,10,15,20): [109, 101, 94, 91, 123]

Event duration (s) active region: median 3.8, max 11.2

Distractors by role: {"hard_negative": 1351, "knock": 80}; per hour: 59.6

Scenes (count): {"music": 240, "babble": 220, "tonal_music": 197, "household": 195, "speech": 132, "crowd_music": 132, "quiet": 110}; share of time by kind: {"babble": 0.182, "crowd_music": 0.11, "household": 0.148, "music": 0.199, "quiet": 0.093, "speech": 0.108, "tonal_music": 0.16}

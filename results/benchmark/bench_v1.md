# SKUBA-DB-Bench v1 — design notes (read first)

**What it is.** Frozen val + test benchmark for "is a doorbell sounding now?" on 16 kHz mono audio. Two parts: (A) 10 s *clip* items (val 3882, test 8395) and (B) *continuous streams* (val 3 h, test 6 h, 600 s FLAC chunks + `events.csv`, `distractors.csv`, `scenes.csv`). Split assignment: `results/benchmark/splits.md`. Harness: `scripts/evaluate.py` (+ `src/doorbell/eval.py`). Leaderboard: `results/leaderboards/v1.md`.

## Design decisions
- **Splits by source group** (FSD50K uploader, AudioSet ytid, ESC-50 freesound id, MUSAN file, DEMAND environment, RIR room). Test noise/speech/music/RIR pools are disjoint from val/train pools. Thresholds/post-processing are chosen on val only.
- **Positives**: real = FSD50K eval + AudioSet eval doorbells (122 clips after dedup); synthetic = 150 clips of the *held-out* family `electronic` (never in training families dingdong/westminster/buzzer/intercom). Val: 42 real (FSD dev_val + 30% of AudioSet bal_train groups) + 100 synthetic (20 per family, different seed range; includes `electronic`, which is allowed to be tuned on).
- **Every positive source clip appears under all 8 conditions**: clean (room tone only, nominal 40 dB), snr20/10/5/0/-5 (random background type), reverb (real RIR from split's room pool + SNR 10), cheapmic (SNR 5 mix, then band-limit ~150-350..3500-6000 Hz, random tilt +-6 dB/oct, tanh compression/clipping).
- **Negatives** (hard negatives, knock, general; 1 item each, random condition from the same list) + pure-background items (condition `bgonly`, or `cheapmic` for 20%). General negatives capped (test 3000, val 1500) by water-filling over first-label classes; all hard negatives and knocks kept (test: 2563+156; 2 hard negatives dropped as near-silent).
- **SNR definition**: active region = frames within 25 dB of the loudest 25 ms frame of the (reverberated) source; SNR = mean power of source over region / mean power of background over the same region. `snr_db` in manifest is measured from stems before loudness normalisation (so it equals the nominal value to <0.5 dB by construction; backgrounds that were near-silent in the region are re-drawn). `onset_s/offset_s` = active region.
- **Loudness**: all final mixes (pos AND neg) are normalised to a random RMS target U(-35,-15) dBFS (peak-limited at 0.98) so absolute level carries no label information. Pre-normalisation, positives were louder (AUROC of pre-norm RMS 0.68 on test), which is why normalisation is applied unconditionally.
- **Stream**: scenes 20-120 s (babble, single talker, music, household/DEMAND/MUSAN noise, quiet room tone, crowd+music), 2 s cross-fades, slowly varying level (+-4 dB), 70% of speech/music scenes reverberated with a split RIR (real or simulated). Distractors (hard negatives + knocks from the split's pool, 30% reverberated) ~1 per minute at SNR U(-2,15) dB vs local background. Doorbell events every 90-240 s (onset-to-onset), SNR U(-5,20) vs local background (power over the event region, floored at 10% of the +-10 s mean), 50% reverb, 20% cheapmic (applied to the event stem only), source 50% real / 50% synthetic; events never overlap each other nor straddle chunk boundaries, but may overlap distractors. A soft limiter above |x|>0.9 touches a handful of samples.
- **Event matching**: hit if a detection time (end of the frame window) in [onset, offset+1 s]; extra detections inside an event are not FAs; cooldown 3 s; smoothing = trailing moving average of k frames; (k, threshold) grid-searched on the val stream to maximise recall s.t. FA/h <= 1, then applied unchanged to test.
- **Clip metrics**: clip score = max frame score. Val-chosen clip threshold = FPR 1% over all val negatives; per-condition/source recall at that threshold. AUPRC / recall@FPR1% vs hard (hard_negative+knock) and vs all negatives, on test.

## Caveats / things that weaken the benchmark (see also the worker report)
- Real positives are few: test 122 distinct clips (37 FSD + 85 AudioSet), val 42. Per-condition real-source recall has +-4-9 pt binomial error; val-stream threshold selection uses 66 events and 3 FA = 1 FA/h (coarse).
- AudioSet positives are weakly labelled 10 s YouTube clips: the doorbell may occupy a small part and the "active region"/SNR then refers to whatever is loudest (speech etc.). The effective SNR of the doorbell itself is lower than nominal for those items. FSD50K clips are cleaner.
- Synthetic positives have no synthetic negatives (a "pure synthetic tone" cue could separate them from real negatives; only relevant for the unseen-family number).
- Dedup of positives is by fingerprint (0.95 threshold) only; commonly used stock doorbell sounds (similar but not identical recordings; ~530 cross-split pairs with similarity 0.90-0.95) will still be present in train and test.
- Stream events reuse each real source clip ~1-2x (134 events from 122 real + 150 synthetic sources).
- Duration/crest-factor cues remain (see sanity table): positives have shorter active regions than negatives (AUROC of active duration 0.39) and lower crest factor (0.35).
- ESC-50 / FSD50K negatives may share Freesound recordings (not checked; negatives only).

# SKUBA-DB-Bench v1

Frozen benchmark (val + test). Build: `scripts/make_splits.py` -> `build_synth_sets.py` -> `build_bench_clips.py {val,test}` -> `build_bench_stream.py {val,test}` -> `bench_report.py`.
Audio lives in `data/bench/` (gitignored); `data/bench/CHECKSUMS.txt` has sha256 of every manifest/audio file. Test must not be changed; changes = v2.

## Manifest checksums (sha256)

```
6a19f48db4821ccb02f905da978963ed0995c055e1665a6ad6dd6dc4b42b08d4  test/manifest.csv
885ad0d557e17a346f3e4d6f7c58bcd60bd5e004030c4601011db6953c0df300  val/manifest.csv
203d407a07f0c895d22f2cc3fe0c57c7fcf8d7ba3827310d7ea2f83d11ec5f7f  test/synth_manifest.csv
774794810dec0fafec7fa9865f668f10d31259d253335ef667167465f3605d76  val/synth_manifest.csv
6c3d625f215ba31e2101a0ac571f6cbaf2ea47a57bb89424cd3ac51bfd8e9e92  test/stream/distractors.csv
b04b3ec835a1df0c2c62136b2f3dc0dc0d2554b5bc0052edd9d2bbe80dd51fff  test/stream/events.csv
4dc34525cb22e498fb563b1166b04fca706fcc93ca0e521934e86c2b2bac26a9  test/stream/scenes.csv
adb442ebf3c5ef746062f407a42e84df62809283f7319c5470e410c47f227f5c  val/stream/distractors.csv
ff31c154fb2a9eb79d00bf221e28c540f591059dd4f0feae3b55aac5aaee3f91  val/stream/events.csv
4c1d7ec96d3404dd435f79bce41947f7d81ce25bab2d42f24c4217868e8c0be2  val/stream/scenes.csv
```

## Clip benchmark: val

Items: 3882 (pos 1136, neg 2746); each item 10 s, 16 kHz mono FLAC.

Positives per condition x source:

| condition   |   doorbell |   doorbell_synth |
|:------------|-----------:|-----------------:|
| cheapmic    |         42 |              100 |
| clean       |         42 |              100 |
| reverb      |         42 |              100 |
| snr-5       |         42 |              100 |
| snr0        |         42 |              100 |
| snr10       |         42 |              100 |
| snr20       |         42 |              100 |
| snr5        |         42 |              100 |

Negatives per condition x role:

| condition   |   background |   general_negative |   hard_negative |   knock |
|:------------|-------------:|-------------------:|----------------:|--------:|
| bgonly      |          234 |                  0 |               0 |       0 |
| cheapmic    |           66 |                183 |             112 |       7 |
| clean       |            0 |                166 |             134 |       6 |
| reverb      |            0 |                213 |             103 |      12 |
| snr-5       |            0 |                156 |              91 |       6 |
| snr0        |            0 |                190 |             116 |       9 |
| snr10       |            0 |                194 |             112 |       6 |
| snr20       |            0 |                190 |             111 |       6 |
| snr5        |            0 |                206 |             108 |       9 |

Positive items per source corpus: {"synth": 800, "audioset": 208, "fsd50k": 128}

Positive source clips (distinct): {"audioset": 26, "fsd50k": 16, "synth": 100}

Background types: {"babble": 857, "noise": 839, "music": 681, "speech": 533, "machine": 488, "roomtone": 484}

Mix-derived SNR (dB, active-region power, from stems before loudness normalisation) of positives; bins (-10,-2.5,2.5,7.5,12.5,22.5,45]: [142, 142, 284, 284, 142, 142]

Single-feature AUROC (positive vs ALL negatives; 0.5 = no information):

|       |   rms |   peak |   crest |   st_max |   st_range |   frac_active |   centroid |   pre_norm_dbfs |   src_active_s |
|:------|------:|-------:|--------:|---------:|-----------:|--------------:|-----------:|----------------:|---------------:|
| AUROC | 0.534 |  0.457 |   0.441 |    0.556 |      0.616 |         0.437 |      0.541 |           0.597 |          0.339 |

Per-condition AUROC of loudness features (rms = final clip RMS dBFS (post-normalisation); st_max = max 400 ms loudness; pre_norm_dbfs = RMS before normalisation, NOT available to a model):

|          |   rms |   st_max |   pre_norm_dbfs |
|:---------|------:|---------:|----------------:|
| cheapmic | 0.525 |    0.566 |           0.56  |
| clean    | 0.608 |    0.64  |           0.646 |
| reverb   | 0.474 |    0.5   |           0.673 |
| snr-5    | 0.502 |    0.503 |           0.71  |
| snr0     | 0.525 |    0.507 |           0.699 |
| snr10    | 0.549 |    0.568 |           0.691 |
| snr20    | 0.541 |    0.553 |           0.644 |
| snr5     | 0.591 |    0.594 |           0.683 |

Loudness (final clip RMS dBFS) mean/std per label: {"mean": {"0": -26.18, "1": -25.51}, "std": {"0": 5.51, "1": 5.42}}

## Clip benchmark: test

Items: 8395 (pos 2176, neg 6219); each item 10 s, 16 kHz mono FLAC.

Positives per condition x source:

| condition   |   doorbell |   doorbell_synth |
|:------------|-----------:|-----------------:|
| cheapmic    |        122 |              150 |
| clean       |        122 |              150 |
| reverb      |        122 |              150 |
| snr-5       |        122 |              150 |
| snr0        |        122 |              150 |
| snr10       |        122 |              150 |
| snr20       |        122 |              150 |
| snr5        |        122 |              150 |

Negatives per condition x role:

| condition   |   background |   general_negative |   hard_negative |   knock |
|:------------|-------------:|-------------------:|----------------:|--------:|
| bgonly      |          403 |                  0 |               0 |       0 |
| cheapmic    |           97 |                377 |             312 |      15 |
| clean       |            0 |                353 |             327 |      25 |
| reverb      |            0 |                361 |             323 |      26 |
| snr-5       |            0 |                347 |             330 |      17 |
| snr0        |            0 |                381 |             287 |      22 |
| snr10       |            0 |                397 |             311 |      14 |
| snr20       |            0 |                397 |             323 |      15 |
| snr5        |            0 |                387 |             350 |      22 |

Positive items per source corpus: {"synth": 1200, "audioset": 680, "fsd50k": 296}

Positive source clips (distinct): {"audioset": 85, "fsd50k": 37, "synth": 150}

Background types: {"babble": 1878, "noise": 1799, "music": 1468, "speech": 1117, "machine": 1110, "roomtone": 1023}

Mix-derived SNR (dB, active-region power, from stems before loudness normalisation) of positives; bins (-10,-2.5,2.5,7.5,12.5,22.5,45]: [272, 272, 544, 544, 272, 272]

Single-feature AUROC (positive vs ALL negatives; 0.5 = no information):

|       |   rms |   peak |   crest |   st_max |   st_range |   frac_active |   centroid |   pre_norm_dbfs |   src_active_s |
|:------|------:|-------:|--------:|---------:|-----------:|--------------:|-----------:|----------------:|---------------:|
| AUROC | 0.548 |  0.405 |   0.349 |    0.544 |      0.548 |         0.457 |      0.535 |            0.68 |          0.394 |

Per-condition AUROC of loudness features (rms = final clip RMS dBFS (post-normalisation); st_max = max 400 ms loudness; pre_norm_dbfs = RMS before normalisation, NOT available to a model):

|          |   rms |   st_max |   pre_norm_dbfs |
|:---------|------:|---------:|----------------:|
| cheapmic | 0.521 |    0.528 |           0.672 |
| clean    | 0.555 |    0.539 |           0.739 |
| reverb   | 0.557 |    0.565 |           0.741 |
| snr-5    | 0.526 |    0.524 |           0.756 |
| snr0     | 0.555 |    0.547 |           0.779 |
| snr10    | 0.591 |    0.572 |           0.755 |
| snr20    | 0.574 |    0.551 |           0.727 |
| snr5     | 0.537 |    0.516 |           0.752 |

Loudness (final clip RMS dBFS) mean/std per label: {"mean": {"0": -26.25, "1": -25.29}, "std": {"0": 5.44, "1": 5.53}}

## Stream benchmark: val

180 min = 3.0 h in 18 chunks; 66 doorbell events, 183 distractors, 148 scenes.

Events by condition: {"plain": 27, "reverb": 25, "cheapmic": 7, "reverb+cheapmic": 7}

Events by source type: {"synth": 35, "audioset": 19, "fsd50k": 12}

Event SNR histogram (bins -5,0,5,10,15,20): [14, 12, 15, 10, 15]

Event duration (s) active region: median 4.1, max 10.5

Distractors by role: {"hard_negative": 174, "knock": 9}; per hour: 61.0

Scenes: {"babble": 29, "music": 28, "crowd_music": 27, "household": 24, "speech": 24, "quiet": 16}

## Stream benchmark: test

360 min = 6.0 h in 36 chunks; 134 doorbell events, 358 distractors, 302 scenes.

Events by condition: {"reverb": 53, "plain": 52, "cheapmic": 15, "reverb+cheapmic": 14}

Events by source type: {"synth": 73, "audioset": 38, "fsd50k": 23}

Event SNR histogram (bins -5,0,5,10,15,20): [21, 34, 22, 31, 26]

Event duration (s) active region: median 4.6, max 10.3

Distractors by role: {"hard_negative": 343, "knock": 15}; per hour: 59.7

Scenes: {"household": 64, "babble": 61, "music": 59, "crowd_music": 48, "quiet": 36, "speech": 34}

## Splits / dedup summary
See `results/benchmark/splits.md`. Near-duplicate positives: 45 cross-split pairs above 0.95 (log-mel patch cross-correlation) -> 26 train/val clips removed; 9 pairs inside test kept (info only).

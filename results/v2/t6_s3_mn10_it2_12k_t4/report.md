# t6_s3_mn10_it2_12k
date 2026-12-14, commit 0ed2a38

## Clip level (test; threshold = FPR 1% on val negatives)

| negatives | n_pos | n_neg | AUPRC | prevalence | AUROC | recall@FPR1% |
|--|--|--|--|--|--|--|
| hard | 2115 | 2719 | 0.840 | 0.438 | 0.854 | 0.250 |
| all | 2115 | 6219 | 0.809 | 0.254 | 0.909 | 0.343 |

95% CI (bootstrap by positive source clip; negatives by item): AUPRC(hard) [0.814, 0.864], recall@FPR1%(hard) [0.196, 0.313], recall@val-thr [0.214, 0.313], recall@snr0 [0.183, 0.294]

Knock FPR at val threshold: {"n": 156, "fpr": 0.0, "n_fa": 0} (knocks excluded from negative metrics: False)

Recall by label_quality: {"fsd_verified": {"recall": 0.4294, "n_sources": 37}, "strong": {"recall": 0.7106, "n_sources": 48}, "synthetic": {"recall": 0.0778, "n_sources": 150}}

Recall by label_quality/condition: {"fsd_verified/cheapmic": 0.4595, "fsd_verified/clean": 0.4324, "fsd_verified/reverb": 0.4595, "fsd_verified/snr-5": 0.4054, "fsd_verified/snr0": 0.3784, "fsd_verified/snr10": 0.4324, "fsd_verified/snr20": 0.4324, "fsd_verified/snr5": 0.4595, "fsd_verified/speaker": 0.4054, "strong/cheapmic": 0.75, "strong/clean": 0.8333, "strong/reverb": 0.7083, "strong/snr-5": 0.5417, "strong/snr0": 0.6667, "strong/snr10": 0.75, "strong/snr20": 0.7708, "strong/snr5": 0.7083, "strong/speaker": 0.6667, "synthetic/cheapmic": 0.12, "synthetic/clean": 0.0667, "synthetic/reverb": 0.1133, "synthetic/snr-5": 0.0467, "synthetic/snr0": 0.0667, "synthetic/snr10": 0.0667, "synthetic/snr20": 0.0467, "synthetic/snr5": 0.0733, "synthetic/speaker": 0.1}

Recall by condition: {"cheapmic": 0.3021, "clean": 0.2809, "reverb": 0.2894, "snr-5": 0.2043, "snr0": 0.2383, "snr10": 0.2638, "snr20": 0.2553, "snr5": 0.2638, "speaker": 0.2638}

Recall by source: {"real": 0.5882, "synthetic_unseen": 0.0778}

Recall by source/condition: {"real/cheapmic": 0.6235, "real/clean": 0.6588, "real/reverb": 0.6, "real/snr-5": 0.4824, "real/snr0": 0.5412, "real/snr10": 0.6118, "real/snr20": 0.6235, "real/snr5": 0.6, "real/speaker": 0.5529, "synthetic_unseen/cheapmic": 0.12, "synthetic_unseen/clean": 0.0667, "synthetic_unseen/reverb": 0.1133, "synthetic_unseen/snr-5": 0.0467, "synthetic_unseen/snr0": 0.0667, "synthetic_unseen/snr10": 0.0667, "synthetic_unseen/snr20": 0.0467, "synthetic_unseen/snr5": 0.0733, "synthetic_unseen/speaker": 0.1}

Recall by corpus: {"audioset": 0.7106, "fsd50k": 0.4294, "synth": 0.0778}

FPR by negative role: {"background": 0.002, "general_negative": 0.0017, "hard_negative": 0.0129, "knock": 0.0}

Worst negative classes (FPR): {"Tubular bells": 0.078, "Shout": 0.067, "Fire": 0.062, "Musical_instrument": 0.062, "Train": 0.059, "Alarm clock": 0.058, "Yell": 0.056, "Female_speech_and_woman_speaking": 0.05, "Marimba, xylophone": 0.038, "Marimba_and_xylophone": 0.038, "Glockenspiel": 0.038, "Alarm": 0.033}

## Stream

Post-processing tuned on stream: **val_union** (36.0 h)

Val-chosen post-processing: {"k": 1, "thr": 0.46217620372772217, "recall": 0.34673366834170855, "recall_all": 0.30612244897959184, "recall_real": 0.34673366834170855, "recall_synth": 0.26424870466321243, "fa": 34, "fa_per_h": 0.9444444444444444, "lat_median": 1.3111088217056022, "lat_p90": 2.8403983645141118, "n_events": 784}

Headline: recall over real-source events (fsd_verified+strong). Test all-events recall 0.234, real 0.448, synthetic 0.037.

Test (24.0 h, 518 events): headline recall 0.448, FA/h 0.71 (17 FAs), latency median 1.15s p90 2.46s

Recall by SNR: {"[-5,0)": {"n": 109, "recall": 0.1559633027522936}, "[0,5)": {"n": 101, "recall": 0.16831683168316833}, "[5,10)": {"n": 94, "recall": 0.24468085106382978}, "[10,15)": {"n": 91, "recall": 0.3076923076923077}, "[15,20)": {"n": 123, "recall": 0.2926829268292683}}

Recall by source: {"real": 0.4476, "synthetic_unseen": 0.037}

Recall by condition: {"cheapmic": 0.2222, "plain": 0.217, "reverb": 0.2741, "speaker": 0.2222}

Recall 95% CI of all events [0.177, 0.295]; synthetic events [0.011, 0.068]

Headline recall 95% CI (bootstrap by positive source, 80 sources): [0.351, 0.539]; FA/h exact Poisson 95% CI: [0.41, 1.13]

ORACLE (diagnostic only, best recall on the test curve at FA/h <= x): {"0.5": 0.3951612903225806, "1": 0.4475806451612903, "2": 0.5040322580645161}

NEAR-ARENA diagnostic (not for selection): real-event recall at SNR>=5 dB 0.537 (n=149, CI 0.42-0.66); FA/h excluding tonal_music+crowd_music scenes 0.57 (10 FAs / 17.5 h)

Recall by label_quality: {"fsd_verified": {"recall": 0.3509, "n_events": 114, "n_sources": 34}, "strong": {"recall": 0.5299, "n_events": 134, "n_sources": 46}, "synthetic": {"recall": 0.037, "n_events": 270, "n_sources": 132}}

Distractor trigger rate (fraction of distractors with a detection inside; knock = stream knock FPR): {"hard_negative": {"n": 1351, "trigger_rate": 0.011843079200592153}, "knock": {"n": 80, "trigger_rate": 0.0125}}

FA attribution (inside hard_negative / knock distractor, or none): {"hard_negative": 9, "none": 8}

FA by scene kind: {"tonal_music": 7, "household": 3, "speech": 3, "babble": 3, "quiet": 1}  scene hours: {"babble": 4.37, "crowd_music": 2.63, "household": 3.55, "music": 4.78, "quiet": 2.24, "speech": 2.59, "tonal_music": 3.84}

![curve](recall_vs_fa.png)
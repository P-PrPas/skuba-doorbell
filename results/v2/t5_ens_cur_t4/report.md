# t5_ens_cur
date 2026-12-14, commit 1eed88d

## Clip level (test; threshold = FPR 1% on val negatives)

| negatives | n_pos | n_neg | AUPRC | prevalence | AUROC | recall@FPR1% |
|--|--|--|--|--|--|--|
| hard | 2115 | 2719 | 0.846 | 0.438 | 0.853 | 0.318 |
| all | 2115 | 6219 | 0.816 | 0.254 | 0.909 | 0.416 |

95% CI (bootstrap by positive source clip; negatives by item): AUPRC(hard) [0.820, 0.868], recall@FPR1%(hard) [0.262, 0.377], recall@val-thr [0.267, 0.363], recall@snr0 [0.225, 0.336]

Knock FPR at val threshold: {"n": 156, "fpr": 0.0, "n_fa": 0} (knocks excluded from negative metrics: False)

Recall by label_quality: {"fsd_verified": {"recall": 0.4054, "n_sources": 37}, "strong": {"recall": 0.7384, "n_sources": 48}, "synthetic": {"recall": 0.1548, "n_sources": 150}}

Recall by label_quality/condition: {"fsd_verified/cheapmic": 0.4054, "fsd_verified/clean": 0.4595, "fsd_verified/reverb": 0.4324, "fsd_verified/snr-5": 0.3784, "fsd_verified/snr0": 0.3514, "fsd_verified/snr10": 0.4054, "fsd_verified/snr20": 0.4324, "fsd_verified/snr5": 0.4054, "fsd_verified/speaker": 0.3784, "strong/cheapmic": 0.7917, "strong/clean": 0.9375, "strong/reverb": 0.7083, "strong/snr-5": 0.5417, "strong/snr0": 0.6458, "strong/snr10": 0.7708, "strong/snr20": 0.8125, "strong/snr5": 0.7292, "strong/speaker": 0.7083, "synthetic/cheapmic": 0.2467, "synthetic/clean": 0.0933, "synthetic/reverb": 0.1467, "synthetic/snr-5": 0.1067, "synthetic/snr0": 0.1467, "synthetic/snr10": 0.1733, "synthetic/snr20": 0.1333, "synthetic/snr5": 0.14, "synthetic/speaker": 0.2067}

Recall by condition: {"cheapmic": 0.383, "clean": 0.3234, "reverb": 0.3064, "snr-5": 0.2383, "snr0": 0.2809, "snr10": 0.3319, "snr20": 0.3191, "snr5": 0.3021, "speaker": 0.3362}

Recall by source: {"real": 0.5935, "synthetic_unseen": 0.1548}

Recall by source/condition: {"real/cheapmic": 0.6235, "real/clean": 0.7294, "real/reverb": 0.5882, "real/snr-5": 0.4706, "real/snr0": 0.5176, "real/snr10": 0.6118, "real/snr20": 0.6471, "real/snr5": 0.5882, "real/speaker": 0.5647, "synthetic_unseen/cheapmic": 0.2467, "synthetic_unseen/clean": 0.0933, "synthetic_unseen/reverb": 0.1467, "synthetic_unseen/snr-5": 0.1067, "synthetic_unseen/snr0": 0.1467, "synthetic_unseen/snr10": 0.1733, "synthetic_unseen/snr20": 0.1333, "synthetic_unseen/snr5": 0.14, "synthetic_unseen/speaker": 0.2067}

Recall by corpus: {"audioset": 0.7384, "fsd50k": 0.4054, "synth": 0.1548}

FPR by negative role: {"background": 0.0, "general_negative": 0.0007, "hard_negative": 0.0094, "knock": 0.0}

Worst negative classes (FPR): {"Piano": 0.059, "Yell": 0.056, "Tubular bells": 0.039, "Marimba, xylophone": 0.038, "Marimba_and_xylophone": 0.038, "Keyboard_(musical)": 0.032, "Female_speech_and_woman_speaking": 0.025, "Glockenspiel": 0.025, "Alarm": 0.025, "Church bell": 0.022, "Vibraphone": 0.022, "Wind chime": 0.021}

## Stream

Post-processing tuned on stream: **val_union** (36.0 h)

Val-chosen post-processing: {"k": 1, "thr": 0.45236432552337646, "recall": 0.39949748743718594, "recall_all": 0.38137755102040816, "recall_real": 0.39949748743718594, "recall_synth": 0.3626943005181347, "fa": 36, "fa_per_h": 1.0, "lat_median": 1.2830975258548278, "lat_p90": 2.692559286323376, "n_events": 784}

Headline: recall over real-source events (fsd_verified+strong). Test all-events recall 0.261, real 0.464, synthetic 0.074.

Test (24.0 h, 518 events): headline recall 0.464, FA/h 0.50 (12 FAs), latency median 1.20s p90 3.06s

Recall by SNR: {"[-5,0)": {"n": 109, "recall": 0.1743119266055046}, "[0,5)": {"n": 101, "recall": 0.16831683168316833}, "[5,10)": {"n": 94, "recall": 0.32978723404255317}, "[10,15)": {"n": 91, "recall": 0.2967032967032967}, "[15,20)": {"n": 123, "recall": 0.3333333333333333}}

Recall by source: {"real": 0.4637, "synthetic_unseen": 0.0741}

Recall by condition: {"cheapmic": 0.2778, "plain": 0.2358, "reverb": 0.2741, "speaker": 0.2828}

Recall 95% CI of all events [0.202, 0.323]; synthetic events [0.039, 0.116]

Headline recall 95% CI (bootstrap by positive source, 80 sources): [0.366, 0.556]; FA/h exact Poisson 95% CI: [0.26, 0.87]

ORACLE (diagnostic only, best recall on the test curve at FA/h <= x): {"0.5": 0.4596774193548387, "1": 0.5, "2": 0.5604838709677419}

NEAR-ARENA diagnostic (not for selection): real-event recall at SNR>=5 dB 0.544 (n=149, CI 0.43-0.66); FA/h excluding tonal_music+crowd_music scenes 0.46 (8 FAs / 17.5 h)

Recall by label_quality: {"fsd_verified": {"recall": 0.3596, "n_events": 114, "n_sources": 34}, "strong": {"recall": 0.5522, "n_events": 134, "n_sources": 46}, "synthetic": {"recall": 0.0741, "n_events": 270, "n_sources": 132}}

Distractor trigger rate (fraction of distractors with a detection inside; knock = stream knock FPR): {"hard_negative": {"n": 1351, "trigger_rate": 0.009622501850481125}, "knock": {"n": 80, "trigger_rate": 0.0125}}

FA attribution (inside hard_negative / knock distractor, or none): {"hard_negative": 10, "none": 2}

FA by scene kind: {"tonal_music": 3, "speech": 3, "babble": 3, "household": 1, "crowd_music": 1, "quiet": 1}  scene hours: {"babble": 4.37, "crowd_music": 2.63, "household": 3.55, "music": 4.78, "quiet": 2.24, "speech": 2.59, "tonal_music": 3.84}

![curve](recall_vs_fa.png)
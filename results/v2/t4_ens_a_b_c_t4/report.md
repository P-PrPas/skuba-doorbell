# t4_ens_a_b_c
date 2026-12-14, commit bb2f1a9

## Clip level (test; threshold = FPR 1% on val negatives)

| negatives | n_pos | n_neg | AUPRC | prevalence | AUROC | recall@FPR1% |
|--|--|--|--|--|--|--|
| hard | 2115 | 2719 | 0.832 | 0.438 | 0.837 | 0.286 |
| all | 2115 | 6219 | 0.804 | 0.254 | 0.901 | 0.374 |

95% CI (bootstrap by positive source clip; negatives by item): AUPRC(hard) [0.806, 0.857], recall@FPR1%(hard) [0.232, 0.338], recall@val-thr [0.239, 0.330], recall@snr0 [0.213, 0.321]

Knock FPR at val threshold: {"n": 156, "fpr": 0.0, "n_fa": 0} (knocks excluded from negative metrics: False)

Recall by label_quality: {"fsd_verified": {"recall": 0.4054, "n_sources": 37}, "strong": {"recall": 0.6991, "n_sources": 48}, "synthetic": {"recall": 0.1178, "n_sources": 150}}

Recall by label_quality/condition: {"fsd_verified/cheapmic": 0.4324, "fsd_verified/clean": 0.4595, "fsd_verified/reverb": 0.4595, "fsd_verified/snr-5": 0.2703, "fsd_verified/snr0": 0.3514, "fsd_verified/snr10": 0.4324, "fsd_verified/snr20": 0.4324, "fsd_verified/snr5": 0.4054, "fsd_verified/speaker": 0.4054, "strong/cheapmic": 0.7083, "strong/clean": 0.875, "strong/reverb": 0.6875, "strong/snr-5": 0.4375, "strong/snr0": 0.6667, "strong/snr10": 0.75, "strong/snr20": 0.7917, "strong/snr5": 0.7083, "strong/speaker": 0.6667, "synthetic/cheapmic": 0.18, "synthetic/clean": 0.06, "synthetic/reverb": 0.1267, "synthetic/snr-5": 0.06, "synthetic/snr0": 0.12, "synthetic/snr10": 0.1267, "synthetic/snr20": 0.1067, "synthetic/snr5": 0.1, "synthetic/speaker": 0.18}

Recall by condition: {"cheapmic": 0.3277, "clean": 0.2894, "reverb": 0.2936, "snr-5": 0.1702, "snr0": 0.2681, "snr10": 0.3021, "snr20": 0.2979, "snr5": 0.2723, "speaker": 0.3149}

Recall by source: {"real": 0.5712, "synthetic_unseen": 0.1178}

Recall by source/condition: {"real/cheapmic": 0.5882, "real/clean": 0.6941, "real/reverb": 0.5882, "real/snr-5": 0.3647, "real/snr0": 0.5294, "real/snr10": 0.6118, "real/snr20": 0.6353, "real/snr5": 0.5765, "real/speaker": 0.5529, "synthetic_unseen/cheapmic": 0.18, "synthetic_unseen/clean": 0.06, "synthetic_unseen/reverb": 0.1267, "synthetic_unseen/snr-5": 0.06, "synthetic_unseen/snr0": 0.12, "synthetic_unseen/snr10": 0.1267, "synthetic_unseen/snr20": 0.1067, "synthetic_unseen/snr5": 0.1, "synthetic_unseen/speaker": 0.18}

Recall by corpus: {"audioset": 0.6991, "fsd50k": 0.4054, "synth": 0.1178}

FPR by negative role: {"background": 0.002, "general_negative": 0.001, "hard_negative": 0.0094, "knock": 0.0}

Worst negative classes (FPR): {"Shout": 0.067, "Marimba, xylophone": 0.058, "Yell": 0.056, "Trumpet": 0.053, "Female_speech_and_woman_speaking": 0.05, "Tubular bells": 0.039, "Alarm clock": 0.038, "Alarm": 0.033, "Keyboard_(musical)": 0.032, "Glockenspiel": 0.025, "Church bell": 0.022, "Microwave_oven": 0.019}

## Stream

Post-processing tuned on stream: **val_union** (36.0 h)

Val-chosen post-processing: {"k": 1, "thr": 0.39558996094339555, "recall": 0.42462311557788945, "recall_all": 0.35586734693877553, "recall_real": 0.42462311557788945, "recall_synth": 0.2849740932642487, "fa": 35, "fa_per_h": 0.9722222222222222, "lat_median": 1.2820685581391444, "lat_p90": 2.5890751208382454, "n_events": 784}

Headline: recall over real-source events (fsd_verified+strong). Test all-events recall 0.288, real 0.488, synthetic 0.104.

Test (24.0 h, 518 events): headline recall 0.488, FA/h 0.88 (21 FAs), latency median 1.25s p90 2.55s

Recall by SNR: {"[-5,0)": {"n": 109, "recall": 0.1926605504587156}, "[0,5)": {"n": 101, "recall": 0.19801980198019803}, "[5,10)": {"n": 94, "recall": 0.35106382978723405}, "[10,15)": {"n": 91, "recall": 0.32967032967032966}, "[15,20)": {"n": 123, "recall": 0.36585365853658536}}

Recall by source: {"real": 0.4879, "synthetic_unseen": 0.1037}

Recall by condition: {"cheapmic": 0.2778, "plain": 0.2594, "reverb": 0.3111, "speaker": 0.3232}

Recall 95% CI of all events [0.228, 0.350]; synthetic events [0.059, 0.152]

Headline recall 95% CI (bootstrap by positive source, 80 sources): [0.388, 0.580]; FA/h exact Poisson 95% CI: [0.54, 1.34]

ORACLE (diagnostic only, best recall on the test curve at FA/h <= x): {"0.5": 0.43548387096774194, "1": 0.49193548387096775, "2": 0.5120967741935484}

NEAR-ARENA diagnostic (not for selection): real-event recall at SNR>=5 dB 0.564 (n=149, CI 0.45-0.68); FA/h excluding tonal_music+crowd_music scenes 0.74 (13 FAs / 17.5 h)

Recall by label_quality: {"fsd_verified": {"recall": 0.3772, "n_events": 114, "n_sources": 34}, "strong": {"recall": 0.5821, "n_events": 134, "n_sources": 46}, "synthetic": {"recall": 0.1037, "n_events": 270, "n_sources": 132}}

Distractor trigger rate (fraction of distractors with a detection inside; knock = stream knock FPR): {"hard_negative": {"n": 1351, "trigger_rate": 0.012583271650629163}, "knock": {"n": 80, "trigger_rate": 0.0125}}

FA attribution (inside hard_negative / knock distractor, or none): {"hard_negative": 14, "none": 7}

FA by scene kind: {"tonal_music": 6, "babble": 5, "household": 3, "quiet": 2, "speech": 2, "crowd_music": 2, "music": 1}  scene hours: {"babble": 4.37, "crowd_music": 2.63, "household": 3.55, "music": 4.78, "quiet": 2.24, "speech": 2.59, "tonal_music": 3.84}

![curve](recall_vs_fa.png)
# beats_w2_zs
date 2026-12-14, commit d582bac

## Clip level (test; threshold = FPR 1% on val negatives)

| negatives | n_pos | n_neg | AUPRC | prevalence | AUROC | recall@FPR1% |
|--|--|--|--|--|--|--|
| hard | 2115 | 2719 | 0.767 | 0.438 | 0.781 | 0.233 |
| all | 2115 | 6219 | 0.717 | 0.254 | 0.840 | 0.299 |

95% CI (bootstrap by positive source clip; negatives by item): AUPRC(hard) [0.737, 0.795], recall@FPR1%(hard) [0.179, 0.278], recall@val-thr [0.244, 0.332], recall@snr0 [0.187, 0.294]

Knock FPR at val threshold: {"n": 156, "fpr": 0.00641025641025641, "n_fa": 1} (knocks excluded from negative metrics: False)

Recall by label_quality: {"fsd_verified": {"recall": 0.4565, "n_sources": 37}, "strong": {"recall": 0.6713, "n_sources": 48}, "synthetic": {"recall": 0.1267, "n_sources": 150}}

Recall by label_quality/condition: {"fsd_verified/cheapmic": 0.5405, "fsd_verified/clean": 0.5135, "fsd_verified/reverb": 0.5405, "fsd_verified/snr-5": 0.3514, "fsd_verified/snr0": 0.4324, "fsd_verified/snr10": 0.4054, "fsd_verified/snr20": 0.4595, "fsd_verified/snr5": 0.4865, "fsd_verified/speaker": 0.3784, "strong/cheapmic": 0.6875, "strong/clean": 0.875, "strong/reverb": 0.625, "strong/snr-5": 0.4792, "strong/snr0": 0.5625, "strong/snr10": 0.6875, "strong/snr20": 0.7917, "strong/snr5": 0.7292, "strong/speaker": 0.6042, "synthetic/cheapmic": 0.24, "synthetic/clean": 0.1, "synthetic/reverb": 0.1333, "synthetic/snr-5": 0.06, "synthetic/snr0": 0.0867, "synthetic/snr10": 0.12, "synthetic/snr20": 0.12, "synthetic/snr5": 0.1333, "synthetic/speaker": 0.1467}

Recall by condition: {"cheapmic": 0.3787, "clean": 0.3234, "reverb": 0.2979, "snr-5": 0.1915, "snr0": 0.2383, "snr10": 0.2809, "snr20": 0.3106, "snr5": 0.3106, "speaker": 0.2766}

Recall by source: {"real": 0.5778, "synthetic_unseen": 0.1267}

Recall by source/condition: {"real/cheapmic": 0.6235, "real/clean": 0.7176, "real/reverb": 0.5882, "real/snr-5": 0.4235, "real/snr0": 0.5059, "real/snr10": 0.5647, "real/snr20": 0.6471, "real/snr5": 0.6235, "real/speaker": 0.5059, "synthetic_unseen/cheapmic": 0.24, "synthetic_unseen/clean": 0.1, "synthetic_unseen/reverb": 0.1333, "synthetic_unseen/snr-5": 0.06, "synthetic_unseen/snr0": 0.0867, "synthetic_unseen/snr10": 0.12, "synthetic_unseen/snr20": 0.12, "synthetic_unseen/snr5": 0.1333, "synthetic_unseen/speaker": 0.1467}

Recall by corpus: {"audioset": 0.6713, "fsd50k": 0.4565, "synth": 0.1267}

FPR by negative role: {"background": 0.0, "general_negative": 0.0013, "hard_negative": 0.0187, "knock": 0.0064}

Worst negative classes (FPR): {"Marimba_and_xylophone": 0.115, "Marimba, xylophone": 0.096, "Glockenspiel": 0.075, "Shout": 0.067, "Ringtone": 0.06, "Engine": 0.059, "Female_singing": 0.059, "Alarm clock": 0.058, "Fixed-wing_aircraft_and_airplane": 0.056, "Yell": 0.056, "Cutlery_and_silverware": 0.048, "Alarm": 0.041}

## Stream

Post-processing tuned on stream: **val_union** (36.0 h)

Val-chosen post-processing: {"k": 1, "thr": 0.5143454074859619, "recall": 0.36180904522613067, "recall_all": 0.20535714285714285, "recall_real": 0.36180904522613067, "recall_synth": 0.04404145077720207, "fa": 33, "fa_per_h": 0.9166666666666666, "lat_median": 1.3993085650233468, "lat_p90": 4.141091261082693, "n_events": 784}

Headline: recall over real-source events (fsd_verified+strong). Test all-events recall 0.214, real 0.387, synthetic 0.056.

Test (24.0 h, 518 events): headline recall 0.387, FA/h 0.50 (12 FAs), latency median 1.25s p90 3.50s

Recall by SNR: {"[-5,0)": {"n": 109, "recall": 0.11926605504587157}, "[0,5)": {"n": 101, "recall": 0.16831683168316833}, "[5,10)": {"n": 94, "recall": 0.24468085106382978}, "[10,15)": {"n": 91, "recall": 0.17582417582417584}, "[15,20)": {"n": 123, "recall": 0.34146341463414637}}

Recall by source: {"real": 0.3871, "synthetic_unseen": 0.0556}

Recall by condition: {"cheapmic": 0.2222, "plain": 0.2075, "reverb": 0.237, "speaker": 0.1919}

Recall 95% CI of all events [0.159, 0.270]; synthetic events [0.025, 0.092]

Headline recall 95% CI (bootstrap by positive source, 80 sources): [0.297, 0.475]; FA/h exact Poisson 95% CI: [0.26, 0.87]

ORACLE (diagnostic only, best recall on the test curve at FA/h <= x): {"0.5": 0.375, "1": 0.4032258064516129, "2": 0.4798387096774194}

NEAR-ARENA diagnostic (not for selection): real-event recall at SNR>=5 dB 0.443 (n=149, CI 0.34-0.56); FA/h excluding tonal_music+crowd_music scenes 0.29 (5 FAs / 17.5 h)

Recall by label_quality: {"fsd_verified": {"recall": 0.307, "n_events": 114, "n_sources": 34}, "strong": {"recall": 0.4552, "n_events": 134, "n_sources": 46}, "synthetic": {"recall": 0.0556, "n_events": 270, "n_sources": 132}}

Distractor trigger rate (fraction of distractors with a detection inside; knock = stream knock FPR): {"hard_negative": {"n": 1351, "trigger_rate": 0.005921539600296077}, "knock": {"n": 80, "trigger_rate": 0.0125}}

FA attribution (inside hard_negative / knock distractor, or none): {"none": 7, "hard_negative": 5}

FA by scene kind: {"tonal_music": 6, "babble": 3, "music": 1, "crowd_music": 1, "speech": 1}  scene hours: {"babble": 4.37, "crowd_music": 2.63, "household": 3.55, "music": 4.78, "quiet": 2.24, "speech": 2.59, "tonal_music": 3.84}

![curve](recall_vs_fa.png)
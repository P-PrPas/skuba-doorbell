# t4_sed_n4ctrl
date 2026-12-14, commit bb2f1a9

## Clip level (test; threshold = FPR 1% on val negatives)

| negatives | n_pos | n_neg | AUPRC | prevalence | AUROC | recall@FPR1% |
|--|--|--|--|--|--|--|
| hard | 2115 | 2719 | 0.831 | 0.438 | 0.850 | 0.255 |
| all | 2115 | 6219 | 0.787 | 0.254 | 0.899 | 0.331 |

95% CI (bootstrap by positive source clip; negatives by item): AUPRC(hard) [0.806, 0.855], recall@FPR1%(hard) [0.200, 0.316], recall@val-thr [0.231, 0.326], recall@snr0 [0.221, 0.340]

Knock FPR at val threshold: {"n": 156, "fpr": 0.0, "n_fa": 0} (knocks excluded from negative metrics: False)

Recall by label_quality: {"fsd_verified": {"recall": 0.4054, "n_sources": 37}, "strong": {"recall": 0.6782, "n_sources": 48}, "synthetic": {"recall": 0.1178, "n_sources": 150}}

Recall by label_quality/condition: {"fsd_verified/cheapmic": 0.3784, "fsd_verified/clean": 0.4595, "fsd_verified/reverb": 0.4054, "fsd_verified/snr-5": 0.3514, "fsd_verified/snr0": 0.4595, "fsd_verified/snr10": 0.3784, "fsd_verified/snr20": 0.4595, "fsd_verified/snr5": 0.4054, "fsd_verified/speaker": 0.3514, "strong/cheapmic": 0.6875, "strong/clean": 0.7708, "strong/reverb": 0.6875, "strong/snr-5": 0.5208, "strong/snr0": 0.6875, "strong/snr10": 0.6458, "strong/snr20": 0.7292, "strong/snr5": 0.75, "strong/speaker": 0.625, "synthetic/cheapmic": 0.1267, "synthetic/clean": 0.0533, "synthetic/reverb": 0.1333, "synthetic/snr-5": 0.0867, "synthetic/snr0": 0.1067, "synthetic/snr10": 0.1133, "synthetic/snr20": 0.12, "synthetic/snr5": 0.1333, "synthetic/speaker": 0.1867}

Recall by condition: {"cheapmic": 0.2809, "clean": 0.2638, "reverb": 0.2894, "snr-5": 0.217, "snr0": 0.2809, "snr10": 0.2638, "snr20": 0.2979, "snr5": 0.3021, "speaker": 0.3021}

Recall by source: {"real": 0.5595, "synthetic_unseen": 0.1178}

Recall by source/condition: {"real/cheapmic": 0.5529, "real/clean": 0.6353, "real/reverb": 0.5647, "real/snr-5": 0.4471, "real/snr0": 0.5882, "real/snr10": 0.5294, "real/snr20": 0.6118, "real/snr5": 0.6, "real/speaker": 0.5059, "synthetic_unseen/cheapmic": 0.1267, "synthetic_unseen/clean": 0.0533, "synthetic_unseen/reverb": 0.1333, "synthetic_unseen/snr-5": 0.0867, "synthetic_unseen/snr0": 0.1067, "synthetic_unseen/snr10": 0.1133, "synthetic_unseen/snr20": 0.12, "synthetic_unseen/snr5": 0.1333, "synthetic_unseen/speaker": 0.1867}

Recall by corpus: {"audioset": 0.6782, "fsd50k": 0.4054, "synth": 0.1178}

FPR by negative role: {"background": 0.002, "general_negative": 0.0017, "hard_negative": 0.0137, "knock": 0.0}

Worst negative classes (FPR): {"Glass": 0.1, "Marimba_and_xylophone": 0.077, "Piano": 0.059, "Waves_and_surf": 0.059, "Tubular bells": 0.059, "Acoustic_guitar": 0.059, "Ding": 0.056, "Yell": 0.056, "Glockenspiel": 0.05, "Tick": 0.045, "Church bell": 0.043, "Vibraphone": 0.043}

## Stream

Post-processing tuned on stream: **val_union** (36.0 h)

Val-chosen post-processing: {"k": 1, "thr": 0.9734434485435486, "recall": 0.23869346733668342, "recall_all": 0.20280612244897958, "recall_real": 0.23869346733668342, "recall_synth": 0.16580310880829016, "fa": 34, "fa_per_h": 0.9444444444444444, "lat_median": 1.3582285131706158, "lat_p90": 2.5995497141346333, "n_events": 784}

Headline: recall over real-source events (fsd_verified+strong). Test all-events recall 0.180, real 0.347, synthetic 0.026.

Test (24.0 h, 518 events): headline recall 0.347, FA/h 0.21 (5 FAs), latency median 1.28s p90 2.13s

Recall by SNR: {"[-5,0)": {"n": 109, "recall": 0.14678899082568808}, "[0,5)": {"n": 101, "recall": 0.13861386138613863}, "[5,10)": {"n": 94, "recall": 0.19148936170212766}, "[10,15)": {"n": 91, "recall": 0.23076923076923078}, "[15,20)": {"n": 123, "recall": 0.1951219512195122}}

Recall by source: {"real": 0.3468, "synthetic_unseen": 0.0259}

Recall by condition: {"cheapmic": 0.1389, "plain": 0.2028, "reverb": 0.1778, "speaker": 0.1616}

Recall 95% CI of all events [0.129, 0.234]; synthetic events [0.010, 0.048]

Headline recall 95% CI (bootstrap by positive source, 80 sources): [0.261, 0.434]; FA/h exact Poisson 95% CI: [0.07, 0.49]

ORACLE (diagnostic only, best recall on the test curve at FA/h <= x): {"0.5": 0.3629032258064516, "1": 0.43548387096774194, "2": 0.47580645161290325}

NEAR-ARENA diagnostic (not for selection): real-event recall at SNR>=5 dB 0.389 (n=149, CI 0.29-0.49); FA/h excluding tonal_music+crowd_music scenes 0.11 (2 FAs / 17.5 h)

Recall by label_quality: {"fsd_verified": {"recall": 0.2193, "n_events": 114, "n_sources": 34}, "strong": {"recall": 0.4552, "n_events": 134, "n_sources": 46}, "synthetic": {"recall": 0.0259, "n_events": 270, "n_sources": 132}}

Distractor trigger rate (fraction of distractors with a detection inside; knock = stream knock FPR): {"hard_negative": {"n": 1351, "trigger_rate": 0.006661732050333087}, "knock": {"n": 80, "trigger_rate": 0.0}}

FA attribution (inside hard_negative / knock distractor, or none): {"none": 3, "hard_negative": 2}

FA by scene kind: {"tonal_music": 3, "babble": 1, "music": 1}  scene hours: {"babble": 4.37, "crowd_music": 2.63, "household": 3.55, "music": 4.78, "quiet": 2.24, "speech": 2.59, "tonal_music": 3.84}

![curve](recall_vs_fa.png)
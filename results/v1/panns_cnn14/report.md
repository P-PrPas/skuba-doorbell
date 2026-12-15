# panns_cnn14
date 2026-12-12, commit 93911ba

## Clip level (test; threshold = FPR 1% on val negatives)

| negatives | n_pos | n_neg | AUPRC | prevalence | AUROC | recall@FPR1% |
|--|--|--|--|--|--|--|
| hard | 2176 | 2719 | 0.749 | 0.445 | 0.757 | 0.187 |
| all | 2176 | 6219 | 0.708 | 0.259 | 0.841 | 0.271 |

Recall by condition: {"cheapmic": 0.2574, "clean": 0.2132, "reverb": 0.2647, "snr-5": 0.1066, "snr0": 0.2059, "snr10": 0.2537, "snr20": 0.2904, "snr5": 0.2096}

Recall by source: {"real": 0.3227, "synthetic_unseen": 0.1458}

Recall by source/condition: {"real/cheapmic": 0.3115, "real/clean": 0.418, "real/reverb": 0.3279, "real/snr-5": 0.1475, "real/snr0": 0.2869, "real/snr10": 0.377, "real/snr20": 0.4098, "real/snr5": 0.3033, "synthetic_unseen/cheapmic": 0.2133, "synthetic_unseen/clean": 0.0467, "synthetic_unseen/reverb": 0.2133, "synthetic_unseen/snr-5": 0.0733, "synthetic_unseen/snr0": 0.14, "synthetic_unseen/snr10": 0.1533, "synthetic_unseen/snr20": 0.1933, "synthetic_unseen/snr5": 0.1333}

FPR by negative role: {"background": 0.0, "general_negative": 0.001, "hard_negative": 0.0164, "knock": 0.0}

Worst negative classes (FPR): {"Marimba, xylophone": 0.096, "Glockenspiel": 0.088, "Car alarm": 0.06, "Screaming": 0.059, "Accordion": 0.056, "Harp": 0.053, "Alarm clock": 0.038, "Ding": 0.037, "Bell": 0.036, "Chime": 0.036, "Ringtone": 0.034, "Beep, bleep": 0.024}

## Stream

Val-chosen post-processing: {"k": 2, "thr": 0.40816549886656395, "recall": 0.15151515151515152, "fa": 3, "fa_per_h": 1.0, "lat_median": 1.145874796956388, "lat_p90": 3.237110514318192, "n_events": 66}

Test (6.0 h, 134 events): recall 0.313, FA/h 0.83 (5 FAs), latency median 1.31s p90 8.87s

Recall by SNR: {"[-5,0)": {"n": 21, "recall": 0.19047619047619047}, "[0,5)": {"n": 34, "recall": 0.20588235294117646}, "[5,10)": {"n": 22, "recall": 0.4090909090909091}, "[10,15)": {"n": 31, "recall": 0.45161290322580644}, "[15,20)": {"n": 26, "recall": 0.3076923076923077}}

Recall by source: {"real": 0.4754, "synthetic_unseen": 0.1781}

Recall by condition: {"cheapmic": 0.2667, "plain": 0.3269, "reverb": 0.3208, "reverb+cheapmic": 0.2857}

![curve](recall_vs_fa.png)
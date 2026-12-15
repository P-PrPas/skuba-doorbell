# panns_cnn14_db
date 2026-12-12, commit 66b709d

## Clip level (test; threshold = FPR 1% on val negatives)

| negatives | n_pos | n_neg | AUPRC | prevalence | AUROC | recall@FPR1% |
|--|--|--|--|--|--|--|
| hard | 2176 | 2719 | 0.760 | 0.445 | 0.765 | 0.187 |
| all | 2176 | 6219 | 0.721 | 0.259 | 0.844 | 0.278 |

Recall by condition: {"cheapmic": 0.2941, "clean": 0.25, "reverb": 0.3125, "snr-5": 0.1324, "snr0": 0.261, "snr10": 0.3088, "snr20": 0.3199, "snr5": 0.2647}

Recall by source: {"real": 0.3719, "synthetic_unseen": 0.1833}

Recall by source/condition: {"real/cheapmic": 0.3607, "real/clean": 0.4672, "real/reverb": 0.377, "real/snr-5": 0.1885, "real/snr0": 0.377, "real/snr10": 0.418, "real/snr20": 0.4344, "real/snr5": 0.3525, "synthetic_unseen/cheapmic": 0.24, "synthetic_unseen/clean": 0.0733, "synthetic_unseen/reverb": 0.26, "synthetic_unseen/snr-5": 0.0867, "synthetic_unseen/snr0": 0.1667, "synthetic_unseen/snr10": 0.22, "synthetic_unseen/snr20": 0.2267, "synthetic_unseen/snr5": 0.1933}

FPR by negative role: {"background": 0.0, "general_negative": 0.001, "hard_negative": 0.0187, "knock": 0.0}

Worst negative classes (FPR): {"Marimba, xylophone": 0.115, "Glockenspiel": 0.1, "Wind chime": 0.064, "Car alarm": 0.06, "Screaming": 0.059, "Accordion": 0.056, "Chink_and_clink": 0.053, "Harp": 0.053, "Beep, bleep": 0.049, "Alarm clock": 0.038, "Bell": 0.036, "Chime": 0.036}

## Stream

Val-chosen post-processing: {"k": 2, "thr": 0.4132364736883444, "recall": 0.15151515151515152, "fa": 2, "fa_per_h": 0.6666666666666666, "lat_median": 1.145874796956388, "lat_p90": 3.237110514318192, "n_events": 66}

Test (6.0 h, 134 events): recall 0.299, FA/h 0.67 (4 FAs), latency median 1.34s p90 8.02s

Recall by SNR: {"[-5,0)": {"n": 21, "recall": 0.19047619047619047}, "[0,5)": {"n": 34, "recall": 0.17647058823529413}, "[5,10)": {"n": 22, "recall": 0.4090909090909091}, "[10,15)": {"n": 31, "recall": 0.41935483870967744}, "[15,20)": {"n": 26, "recall": 0.3076923076923077}}

Recall by source: {"real": 0.4426, "synthetic_unseen": 0.1781}

Recall by condition: {"cheapmic": 0.2, "plain": 0.3077, "reverb": 0.3208, "reverb+cheapmic": 0.2857}

![curve](recall_vs_fa.png)
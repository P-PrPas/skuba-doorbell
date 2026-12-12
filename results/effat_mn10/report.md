# effat_mn10
date 2026-12-12, commit 8223888

## Clip level (test; threshold = FPR 1% on val negatives)

| negatives | n_pos | n_neg | AUPRC | prevalence | AUROC | recall@FPR1% |
|--|--|--|--|--|--|--|
| hard | 2176 | 2719 | 0.683 | 0.445 | 0.738 | 0.063 |
| all | 2176 | 6219 | 0.529 | 0.259 | 0.771 | 0.053 |

Recall by condition: {"cheapmic": 0.011, "clean": 0.1324, "reverb": 0.0074, "snr-5": 0.0074, "snr0": 0.011, "snr10": 0.0184, "snr20": 0.0441, "snr5": 0.0}

Recall by source: {"real": 0.0225, "synthetic_unseen": 0.0342}

Recall by source/condition: {"real/cheapmic": 0.0082, "real/clean": 0.123, "real/reverb": 0.0, "real/snr-5": 0.0, "real/snr0": 0.0164, "real/snr10": 0.0164, "real/snr20": 0.0164, "real/snr5": 0.0, "synthetic_unseen/cheapmic": 0.0133, "synthetic_unseen/clean": 0.14, "synthetic_unseen/reverb": 0.0133, "synthetic_unseen/snr-5": 0.0133, "synthetic_unseen/snr0": 0.0067, "synthetic_unseen/snr10": 0.02, "synthetic_unseen/snr20": 0.0667, "synthetic_unseen/snr5": 0.0}

FPR by negative role: {"background": 0.0, "general_negative": 0.0083, "hard_negative": 0.0066, "knock": 0.0}

Worst negative classes (FPR): {"Toilet_flush": 0.176, "Steelpan": 0.16, "Chicken_and_rooster": 0.133, "Cough": 0.118, "Hands": 0.091, "Aircraft": 0.077, "Frog": 0.062, "Bird": 0.062, "Growling": 0.062, "Trickle_and_dribble": 0.059, "Human_voice": 0.059, "Burping_and_eructation": 0.056}

## Stream

Val-chosen post-processing: {"k": 2, "thr": 0.12921925506976795, "recall": 0.07575757575757576, "fa": 3, "fa_per_h": 1.0, "lat_median": 2.1562277528764753, "lat_p90": 4.558622712704892, "n_events": 66}

Test (6.0 h, 134 events): recall 0.119, FA/h 4.67 (28 FAs), latency median 1.29s p90 3.94s

Recall by SNR: {"[-5,0)": {"n": 21, "recall": 0.047619047619047616}, "[0,5)": {"n": 34, "recall": 0.058823529411764705}, "[5,10)": {"n": 22, "recall": 0.22727272727272727}, "[10,15)": {"n": 31, "recall": 0.12903225806451613}, "[15,20)": {"n": 26, "recall": 0.15384615384615385}}

Recall by source: {"real": 0.0656, "synthetic_unseen": 0.1644}

Recall by condition: {"cheapmic": 0.0667, "plain": 0.1154, "reverb": 0.1321, "reverb+cheapmic": 0.1429}

![curve](recall_vs_fa.png)
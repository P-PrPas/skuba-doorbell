# effat_mn10_db
date 2026-12-12, commit 1d4ad2c

## Clip level (test; threshold = FPR 1% on val negatives)

| negatives | n_pos | n_neg | AUPRC | prevalence | AUROC | recall@FPR1% |
|--|--|--|--|--|--|--|
| hard | 2176 | 2719 | 0.684 | 0.445 | 0.737 | 0.062 |
| all | 2176 | 6219 | 0.522 | 0.259 | 0.764 | 0.054 |

Recall by condition: {"cheapmic": 0.0184, "clean": 0.1544, "reverb": 0.0147, "snr-5": 0.011, "snr0": 0.0147, "snr10": 0.0184, "snr20": 0.0699, "snr5": 0.0074}

Recall by source: {"real": 0.0318, "synthetic_unseen": 0.0442}

Recall by source/condition: {"real/cheapmic": 0.0082, "real/clean": 0.1475, "real/reverb": 0.0082, "real/snr-5": 0.0, "real/snr0": 0.0164, "real/snr10": 0.0164, "real/snr20": 0.0492, "real/snr5": 0.0082, "synthetic_unseen/cheapmic": 0.0267, "synthetic_unseen/clean": 0.16, "synthetic_unseen/reverb": 0.02, "synthetic_unseen/snr-5": 0.02, "synthetic_unseen/snr0": 0.0133, "synthetic_unseen/snr10": 0.02, "synthetic_unseen/snr20": 0.0867, "synthetic_unseen/snr5": 0.0067}

FPR by negative role: {"background": 0.0, "general_negative": 0.0097, "hard_negative": 0.0074, "knock": 0.0}

Worst negative classes (FPR): {"Toilet_flush": 0.176, "Steelpan": 0.16, "Chicken_and_rooster": 0.133, "Cough": 0.118, "Trickle_and_dribble": 0.118, "Hands": 0.091, "Aircraft": 0.077, "Bird": 0.062, "Growling": 0.062, "Frog": 0.062, "Human_voice": 0.059, "Crumpling_and_crinkling": 0.059}

## Stream

Val-chosen post-processing: {"k": 2, "thr": 0.1287405399398213, "recall": 0.06060606060606061, "fa": 2, "fa_per_h": 0.6666666666666666, "lat_median": 1.645874796956388, "lat_p90": 4.660186402208729, "n_events": 66}

Test (6.0 h, 134 events): recall 0.119, FA/h 4.67 (28 FAs), latency median 1.29s p90 3.94s

Recall by SNR: {"[-5,0)": {"n": 21, "recall": 0.047619047619047616}, "[0,5)": {"n": 34, "recall": 0.058823529411764705}, "[5,10)": {"n": 22, "recall": 0.22727272727272727}, "[10,15)": {"n": 31, "recall": 0.12903225806451613}, "[15,20)": {"n": 26, "recall": 0.15384615384615385}}

Recall by source: {"real": 0.0656, "synthetic_unseen": 0.1644}

Recall by condition: {"cheapmic": 0.0667, "plain": 0.1154, "reverb": 0.1321, "reverb+cheapmic": 0.1429}

![curve](recall_vs_fa.png)
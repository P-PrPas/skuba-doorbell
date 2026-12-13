# trial2_beats_w2_zs
date 2026-12-13, commit ce08722

## Clip level (test; threshold = FPR 1% on val negatives)

| negatives | n_pos | n_neg | AUPRC | prevalence | AUROC | recall@FPR1% |
|--|--|--|--|--|--|--|
| hard | 2176 | 2719 | 0.772 | 0.445 | 0.777 | 0.257 |
| all | 2176 | 6219 | 0.723 | 0.259 | 0.836 | 0.303 |

Recall by condition: {"cheapmic": 0.364, "clean": 0.3382, "reverb": 0.3162, "snr-5": 0.1912, "snr0": 0.25, "snr10": 0.3125, "snr20": 0.3566, "snr5": 0.3015}

Recall by source: {"real": 0.5143, "synthetic_unseen": 0.1325}

Recall by source/condition: {"real/cheapmic": 0.5656, "real/clean": 0.623, "real/reverb": 0.5246, "real/snr-5": 0.3361, "real/snr0": 0.4344, "real/snr10": 0.5246, "real/snr20": 0.6066, "real/snr5": 0.5, "synthetic_unseen/cheapmic": 0.2, "synthetic_unseen/clean": 0.1067, "synthetic_unseen/reverb": 0.1467, "synthetic_unseen/snr-5": 0.0733, "synthetic_unseen/snr0": 0.1, "synthetic_unseen/snr10": 0.14, "synthetic_unseen/snr20": 0.1533, "synthetic_unseen/snr5": 0.14}

Recall by corpus: {"audioset": 0.5397, "fsd50k": 0.4561, "synth": 0.1325}

FPR by negative role: {"background": 0.0, "general_negative": 0.0017, "hard_negative": 0.0234, "knock": 0.0}

Worst negative classes (FPR): {"Marimba, xylophone": 0.096, "Glockenspiel": 0.075, "Bicycle bell": 0.073, "Musical_instrument": 0.062, "Bowed_string_instrument": 0.059, "Piano": 0.059, "Alarm clock": 0.058, "Ding": 0.056, "Accordion": 0.056, "Chink_and_clink": 0.053, "Alarm": 0.049, "Bicycle_bell": 0.048}

## Stream

Post-processing tuned on stream: **val_long** (12.0 h)

Val-chosen post-processing: {"k": 2, "thr": 0.25778375105579193, "recall": 0.26765799256505574, "fa": 12, "fa_per_h": 1.0, "lat_median": 2.754777993280186, "lat_p90": 7.6023556138196, "n_events": 269}

Test (6.0 h, 134 events): recall 0.276, FA/h 2.50 (15 FAs), latency median 1.66s p90 8.04s

Recall by SNR: {"[-5,0)": {"n": 21, "recall": 0.2857142857142857}, "[0,5)": {"n": 34, "recall": 0.23529411764705882}, "[5,10)": {"n": 22, "recall": 0.4090909090909091}, "[10,15)": {"n": 31, "recall": 0.25806451612903225}, "[15,20)": {"n": 26, "recall": 0.23076923076923078}}

Recall by source: {"real": 0.4754, "synthetic_unseen": 0.1096}

Recall by condition: {"cheapmic": 0.2, "plain": 0.3269, "reverb": 0.2264, "reverb+cheapmic": 0.3571}

![curve](recall_vs_fa.png)
# trial1_lr_emb_2
date 2026-12-12, commit 5dd6f25

## Clip level (test; threshold = FPR 1% on val negatives)

| negatives | n_pos | n_neg | AUPRC | prevalence | AUROC | recall@FPR1% |
|--|--|--|--|--|--|--|
| hard | 2176 | 2719 | 0.760 | 0.445 | 0.775 | 0.178 |
| all | 2176 | 6219 | 0.719 | 0.259 | 0.856 | 0.243 |

Recall by condition: {"cheapmic": 0.2684, "clean": 0.2978, "reverb": 0.25, "snr-5": 0.125, "snr0": 0.1838, "snr10": 0.2721, "snr20": 0.3088, "snr5": 0.2169}

Recall by source: {"real": 0.3535, "synthetic_unseen": 0.1483}

Recall by source/condition: {"real/cheapmic": 0.377, "real/clean": 0.5164, "real/reverb": 0.3033, "real/snr-5": 0.1967, "real/snr0": 0.2787, "real/snr10": 0.3934, "real/snr20": 0.4508, "real/snr5": 0.3115, "synthetic_unseen/cheapmic": 0.18, "synthetic_unseen/clean": 0.12, "synthetic_unseen/reverb": 0.2067, "synthetic_unseen/snr-5": 0.0667, "synthetic_unseen/snr0": 0.1067, "synthetic_unseen/snr10": 0.1733, "synthetic_unseen/snr20": 0.1933, "synthetic_unseen/snr5": 0.14}

FPR by negative role: {"background": 0.002, "general_negative": 0.002, "hard_negative": 0.0215, "knock": 0.0}

Worst negative classes (FPR): {"Marimba, xylophone": 0.173, "Glockenspiel": 0.15, "Wind chime": 0.064, "Mechanisms": 0.059, "Door": 0.059, "Alarm clock": 0.058, "Harp": 0.053, "Slam": 0.05, "Buzzer": 0.043, "Tubular bells": 0.039, "Marimba_and_xylophone": 0.038, "Squeak": 0.037}

## Stream

Post-processing tuned on stream: **val_long** (12.0 h)

Val-chosen post-processing: {"k": 3, "thr": 0.9753747051092331, "recall": 0.26022304832713755, "fa": 11, "fa_per_h": 0.9166666666666666, "lat_median": 2.5100388386445047, "lat_p90": 7.5059306466755515, "n_events": 269}

Test (6.0 h, 134 events): recall 0.254, FA/h 1.00 (6 FAs), latency median 1.71s p90 7.61s

Recall by SNR: {"[-5,0)": {"n": 21, "recall": 0.09523809523809523}, "[0,5)": {"n": 34, "recall": 0.17647058823529413}, "[5,10)": {"n": 22, "recall": 0.3181818181818182}, "[10,15)": {"n": 31, "recall": 0.3870967741935484}, "[15,20)": {"n": 26, "recall": 0.2692307692307692}}

Recall by source: {"real": 0.3934, "synthetic_unseen": 0.137}

Recall by condition: {"cheapmic": 0.2667, "plain": 0.3077, "reverb": 0.1887, "reverb+cheapmic": 0.2857}

![curve](recall_vs_fa.png)
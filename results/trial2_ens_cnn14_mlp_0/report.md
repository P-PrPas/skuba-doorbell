# trial2_ens_cnn14_mlp_0
date 2026-12-13, commit ce08722-dirty

## Clip level (test; threshold = FPR 1% on val negatives)

| negatives | n_pos | n_neg | AUPRC | prevalence | AUROC | recall@FPR1% |
|--|--|--|--|--|--|--|
| hard | 2176 | 2719 | 0.813 | 0.445 | 0.816 | 0.286 |
| all | 2176 | 6219 | 0.787 | 0.259 | 0.887 | 0.348 |

Recall by condition: {"cheapmic": 0.3162, "clean": 0.3235, "reverb": 0.3088, "snr-5": 0.1471, "snr0": 0.2279, "snr10": 0.3125, "snr20": 0.3272, "snr5": 0.2757}

Recall by source: {"real": 0.4344, "synthetic_unseen": 0.1542}

Recall by source/condition: {"real/cheapmic": 0.459, "real/clean": 0.5246, "real/reverb": 0.4262, "real/snr-5": 0.2705, "real/snr0": 0.3607, "real/snr10": 0.4918, "real/snr20": 0.5246, "real/snr5": 0.418, "synthetic_unseen/cheapmic": 0.2, "synthetic_unseen/clean": 0.16, "synthetic_unseen/reverb": 0.2133, "synthetic_unseen/snr-5": 0.0467, "synthetic_unseen/snr0": 0.12, "synthetic_unseen/snr10": 0.1667, "synthetic_unseen/snr20": 0.1667, "synthetic_unseen/snr5": 0.16}

Recall by corpus: {"audioset": 0.4544, "fsd50k": 0.3885, "synth": 0.1542}

FPR by negative role: {"background": 0.0, "general_negative": 0.0, "hard_negative": 0.0101, "knock": 0.0}

Worst negative classes (FPR): {"Marimba, xylophone": 0.096, "Alarm clock": 0.038, "Glockenspiel": 0.038, "Ringtone": 0.026, "Bicycle bell": 0.024, "Jingle, tinkle": 0.024, "Telephone bell ringing": 0.024, "Vibraphone": 0.022, "Wind chime": 0.021, "Tubular bells": 0.02, "Ding": 0.019, "Alarm": 0.016}

## Stream

Post-processing tuned on stream: **val_long** (12.0 h)

Val-chosen post-processing: {"k": 2, "thr": 0.7272976826880349, "recall": 0.30855018587360594, "fa": 12, "fa_per_h": 1.0, "lat_median": 2.4153929795756994, "lat_p90": 7.808939736071624, "n_events": 269}

Test (6.0 h, 134 events): recall 0.351, FA/h 1.33 (8 FAs), latency median 2.09s p90 8.83s

Recall by SNR: {"[-5,0)": {"n": 21, "recall": 0.2857142857142857}, "[0,5)": {"n": 34, "recall": 0.3235294117647059}, "[5,10)": {"n": 22, "recall": 0.4090909090909091}, "[10,15)": {"n": 31, "recall": 0.41935483870967744}, "[15,20)": {"n": 26, "recall": 0.3076923076923077}}

Recall by source: {"real": 0.5738, "synthetic_unseen": 0.1644}

Recall by condition: {"cheapmic": 0.3333, "plain": 0.3654, "reverb": 0.3019, "reverb+cheapmic": 0.5}

![curve](recall_vs_fa.png)
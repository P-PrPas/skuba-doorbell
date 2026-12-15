# trial2_beats_w2_mlp_0
date 2026-12-13, commit ce08722

## Clip level (test; threshold = FPR 1% on val negatives)

| negatives | n_pos | n_neg | AUPRC | prevalence | AUROC | recall@FPR1% |
|--|--|--|--|--|--|--|
| hard | 2176 | 2719 | 0.823 | 0.445 | 0.826 | 0.268 |
| all | 2176 | 6219 | 0.795 | 0.259 | 0.889 | 0.365 |

Recall by condition: {"cheapmic": 0.3382, "clean": 0.4044, "reverb": 0.2684, "snr-5": 0.1838, "snr0": 0.25, "snr10": 0.3235, "snr20": 0.3309, "snr5": 0.2868}

Recall by source: {"real": 0.4477, "synthetic_unseen": 0.1767}

Recall by source/condition: {"real/cheapmic": 0.5, "real/clean": 0.5328, "real/reverb": 0.3934, "real/snr-5": 0.3115, "real/snr0": 0.4016, "real/snr10": 0.4836, "real/snr20": 0.5082, "real/snr5": 0.4508, "synthetic_unseen/cheapmic": 0.2067, "synthetic_unseen/clean": 0.3, "synthetic_unseen/reverb": 0.1667, "synthetic_unseen/snr-5": 0.08, "synthetic_unseen/snr0": 0.1267, "synthetic_unseen/snr10": 0.1933, "synthetic_unseen/snr20": 0.1867, "synthetic_unseen/snr5": 0.1533}

Recall by corpus: {"audioset": 0.475, "fsd50k": 0.3851, "synth": 0.1767}

FPR by negative role: {"background": 0.0, "general_negative": 0.0007, "hard_negative": 0.0144, "knock": 0.0}

Worst negative classes (FPR): {"Door": 0.059, "Tubular bells": 0.059, "Piano": 0.059, "Marimba, xylophone": 0.058, "Church_bell": 0.05, "Telephone bell ringing": 0.048, "Ringtone": 0.043, "Alarm clock": 0.038, "Glockenspiel": 0.038, "Chime": 0.036, "Alarm": 0.033, "Chatter": 0.031}

## Stream

Post-processing tuned on stream: **val_long** (12.0 h)

Val-chosen post-processing: {"k": 1, "thr": 0.9921609521727086, "recall": 0.3680297397769517, "fa": 12, "fa_per_h": 1.0, "lat_median": 1.4427078616499784, "lat_p90": 5.984066874475321, "n_events": 269}

Test (6.0 h, 134 events): recall 0.373, FA/h 1.83 (11 FAs), latency median 1.56s p90 9.00s

Recall by SNR: {"[-5,0)": {"n": 21, "recall": 0.38095238095238093}, "[0,5)": {"n": 34, "recall": 0.3235294117647059}, "[5,10)": {"n": 22, "recall": 0.4090909090909091}, "[10,15)": {"n": 31, "recall": 0.45161290322580644}, "[15,20)": {"n": 26, "recall": 0.3076923076923077}}

Recall by source: {"real": 0.6557, "synthetic_unseen": 0.137}

Recall by condition: {"cheapmic": 0.2667, "plain": 0.4038, "reverb": 0.3019, "reverb+cheapmic": 0.6429}

![curve](recall_vs_fa.png)
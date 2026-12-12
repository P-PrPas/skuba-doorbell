# trial1_mlp_1
date 2026-12-12, commit 5dd6f25

## Clip level (test; threshold = FPR 1% on val negatives)

| negatives | n_pos | n_neg | AUPRC | prevalence | AUROC | recall@FPR1% |
|--|--|--|--|--|--|--|
| hard | 2176 | 2719 | 0.749 | 0.445 | 0.778 | 0.153 |
| all | 2176 | 6219 | 0.703 | 0.259 | 0.860 | 0.198 |

Recall by condition: {"cheapmic": 0.1875, "clean": 0.2574, "reverb": 0.2022, "snr-5": 0.1029, "snr0": 0.1324, "snr10": 0.2316, "snr20": 0.2721, "snr5": 0.1581}

Recall by source: {"real": 0.3289, "synthetic_unseen": 0.0825}

Recall by source/condition: {"real/cheapmic": 0.3279, "real/clean": 0.4918, "real/reverb": 0.3115, "real/snr-5": 0.1475, "real/snr0": 0.2131, "real/snr10": 0.4016, "real/snr20": 0.4508, "real/snr5": 0.2869, "synthetic_unseen/cheapmic": 0.0733, "synthetic_unseen/clean": 0.0667, "synthetic_unseen/reverb": 0.1133, "synthetic_unseen/snr-5": 0.0667, "synthetic_unseen/snr0": 0.0667, "synthetic_unseen/snr10": 0.0933, "synthetic_unseen/snr20": 0.1267, "synthetic_unseen/snr5": 0.0533}

FPR by negative role: {"background": 0.002, "general_negative": 0.0027, "hard_negative": 0.0183, "knock": 0.0}

Worst negative classes (FPR): {"Bass_guitar": 0.095, "Glockenspiel": 0.088, "Marimba, xylophone": 0.077, "Door": 0.059, "Acoustic_guitar": 0.059, "Piano": 0.059, "Accordion": 0.056, "Slam": 0.05, "Telephone bell ringing": 0.048, "Tick": 0.045, "Wind chime": 0.043, "Ping": 0.041}

## Stream

Post-processing tuned on stream: **val_long** (12.0 h)

Val-chosen post-processing: {"k": 2, "thr": 0.9889453477155099, "recall": 0.275092936802974, "fa": 11, "fa_per_h": 0.9166666666666666, "lat_median": 2.2572763502425914, "lat_p90": 6.497402077926201, "n_events": 269}

Test (6.0 h, 134 events): recall 0.246, FA/h 1.33 (8 FAs), latency median 1.39s p90 8.69s

Recall by SNR: {"[-5,0)": {"n": 21, "recall": 0.09523809523809523}, "[0,5)": {"n": 34, "recall": 0.14705882352941177}, "[5,10)": {"n": 22, "recall": 0.2727272727272727}, "[10,15)": {"n": 31, "recall": 0.3870967741935484}, "[15,20)": {"n": 26, "recall": 0.3076923076923077}}

Recall by source: {"real": 0.4262, "synthetic_unseen": 0.0959}

Recall by condition: {"cheapmic": 0.2, "plain": 0.3077, "reverb": 0.2075, "reverb+cheapmic": 0.2143}

![curve](recall_vs_fa.png)
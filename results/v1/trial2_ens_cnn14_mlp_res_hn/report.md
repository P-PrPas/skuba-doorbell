# trial2_ens_cnn14_mlp_res_hn
date 2026-12-13, commit ce08722-dirty

## Clip level (test; threshold = FPR 1% on val negatives)

| negatives | n_pos | n_neg | AUPRC | prevalence | AUROC | recall@FPR1% |
|--|--|--|--|--|--|--|
| hard | 2176 | 2719 | 0.805 | 0.445 | 0.811 | 0.268 |
| all | 2176 | 6219 | 0.775 | 0.259 | 0.880 | 0.330 |

Recall by condition: {"cheapmic": 0.3309, "clean": 0.3125, "reverb": 0.3272, "snr-5": 0.136, "snr0": 0.2169, "snr10": 0.3125, "snr20": 0.3088, "snr5": 0.2757}

Recall by source: {"real": 0.416, "synthetic_unseen": 0.165}

Recall by source/condition: {"real/cheapmic": 0.4672, "real/clean": 0.5328, "real/reverb": 0.4098, "real/snr-5": 0.2295, "real/snr0": 0.3443, "real/snr10": 0.4672, "real/snr20": 0.4672, "real/snr5": 0.4098, "synthetic_unseen/cheapmic": 0.22, "synthetic_unseen/clean": 0.1333, "synthetic_unseen/reverb": 0.26, "synthetic_unseen/snr-5": 0.06, "synthetic_unseen/snr0": 0.1133, "synthetic_unseen/snr10": 0.1867, "synthetic_unseen/snr20": 0.18, "synthetic_unseen/snr5": 0.1667}

Recall by corpus: {"audioset": 0.4294, "fsd50k": 0.3851, "synth": 0.165}

FPR by negative role: {"background": 0.0, "general_negative": 0.0007, "hard_negative": 0.0133, "knock": 0.0}

Worst negative classes (FPR): {"Marimba, xylophone": 0.115, "Glockenspiel": 0.075, "Accordion": 0.056, "Chink_and_clink": 0.053, "Harp": 0.053, "Vibraphone": 0.043, "Wind chime": 0.043, "Alarm clock": 0.038, "Chime": 0.036, "Ringtone": 0.034, "Jingle, tinkle": 0.024, "Bicycle bell": 0.024}

## Stream

Post-processing tuned on stream: **val_long** (12.0 h)

Val-chosen post-processing: {"k": 2, "thr": 0.512684509809271, "recall": 0.30111524163568776, "fa": 12, "fa_per_h": 1.0, "lat_median": 2.5163479635402837, "lat_p90": 8.30913983793289, "n_events": 269}

Test (6.0 h, 134 events): recall 0.403, FA/h 1.50 (9 FAs), latency median 2.04s p90 8.30s

Recall by SNR: {"[-5,0)": {"n": 21, "recall": 0.23809523809523808}, "[0,5)": {"n": 34, "recall": 0.4117647058823529}, "[5,10)": {"n": 22, "recall": 0.5}, "[10,15)": {"n": 31, "recall": 0.45161290322580644}, "[15,20)": {"n": 26, "recall": 0.38461538461538464}}

Recall by source: {"real": 0.6066, "synthetic_unseen": 0.2329}

Recall by condition: {"cheapmic": 0.3333, "plain": 0.4615, "reverb": 0.3396, "reverb+cheapmic": 0.5}

![curve](recall_vs_fa.png)
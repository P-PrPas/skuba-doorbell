# trial2_beats_w2_mlp_res_hn
date 2026-12-13, commit ce08722

## Clip level (test; threshold = FPR 1% on val negatives)

| negatives | n_pos | n_neg | AUPRC | prevalence | AUROC | recall@FPR1% |
|--|--|--|--|--|--|--|
| hard | 2176 | 2719 | 0.825 | 0.445 | 0.828 | 0.278 |
| all | 2176 | 6219 | 0.791 | 0.259 | 0.884 | 0.391 |

Recall by condition: {"cheapmic": 0.4338, "clean": 0.4559, "reverb": 0.3456, "snr-5": 0.2206, "snr0": 0.2794, "snr10": 0.3824, "snr20": 0.4228, "snr5": 0.3493}

Recall by source: {"real": 0.4857, "synthetic_unseen": 0.26}

Recall by source/condition: {"real/cheapmic": 0.5738, "real/clean": 0.5492, "real/reverb": 0.4672, "real/snr-5": 0.3361, "real/snr0": 0.4508, "real/snr10": 0.5082, "real/snr20": 0.541, "real/snr5": 0.459, "synthetic_unseen/cheapmic": 0.32, "synthetic_unseen/clean": 0.38, "synthetic_unseen/reverb": 0.2467, "synthetic_unseen/snr-5": 0.1267, "synthetic_unseen/snr0": 0.14, "synthetic_unseen/snr10": 0.28, "synthetic_unseen/snr20": 0.3267, "synthetic_unseen/snr5": 0.26}

Recall by corpus: {"audioset": 0.5147, "fsd50k": 0.4189, "synth": 0.26}

FPR by negative role: {"background": 0.002, "general_negative": 0.001, "hard_negative": 0.0199, "knock": 0.0064}

Worst negative classes (FPR): {"Marimba, xylophone": 0.135, "Ding": 0.074, "Keyboard_(musical)": 0.065, "Wind_instrument_and_woodwind_instrument": 0.059, "Piano": 0.059, "Church_bell": 0.05, "Glockenspiel": 0.05, "Beep, bleep": 0.049, "Bass_guitar": 0.048, "Telephone bell ringing": 0.048, "Ringtone": 0.043, "Tubular bells": 0.039}

## Stream

Post-processing tuned on stream: **val_long** (12.0 h)

Val-chosen post-processing: {"k": 1, "thr": 0.930304765701294, "recall": 0.41263940520446096, "fa": 10, "fa_per_h": 0.8333333333333334, "lat_median": 1.693442880823568, "lat_p90": 6.99696887853861, "n_events": 269}

Test (6.0 h, 134 events): recall 0.381, FA/h 3.17 (19 FAs), latency median 1.39s p90 7.42s

Recall by SNR: {"[-5,0)": {"n": 21, "recall": 0.2857142857142857}, "[0,5)": {"n": 34, "recall": 0.3235294117647059}, "[5,10)": {"n": 22, "recall": 0.45454545454545453}, "[10,15)": {"n": 31, "recall": 0.5161290322580645}, "[15,20)": {"n": 26, "recall": 0.3076923076923077}}

Recall by source: {"real": 0.5738, "synthetic_unseen": 0.2192}

Recall by condition: {"cheapmic": 0.2667, "plain": 0.4615, "reverb": 0.283, "reverb+cheapmic": 0.5714}

![curve](recall_vs_fa.png)
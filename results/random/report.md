# random
date 2026-12-12, commit 2590b2f-dirty

## Clip level (test; threshold = FPR 1% on val negatives)

| negatives | n_pos | n_neg | AUPRC | prevalence | AUROC | recall@FPR1% |
|--|--|--|--|--|--|--|
| hard | 2176 | 2719 | 0.430 | 0.445 | 0.480 | 0.010 |
| all | 2176 | 6219 | 0.250 | 0.259 | 0.482 | 0.010 |

Recall by condition: {"cheapmic": 0.011, "clean": 0.0037, "reverb": 0.0147, "snr-5": 0.011, "snr0": 0.0037, "snr10": 0.0074, "snr20": 0.0184, "snr5": 0.0074}

Recall by source: {"real": 0.0123, "synthetic_unseen": 0.0075}

Recall by source/condition: {"real/cheapmic": 0.0, "real/clean": 0.0082, "real/reverb": 0.0328, "real/snr-5": 0.0082, "real/snr0": 0.0082, "real/snr10": 0.0164, "real/snr20": 0.0164, "real/snr5": 0.0082, "synthetic_unseen/cheapmic": 0.02, "synthetic_unseen/clean": 0.0, "synthetic_unseen/reverb": 0.0, "synthetic_unseen/snr-5": 0.0133, "synthetic_unseen/snr0": 0.0, "synthetic_unseen/snr10": 0.0, "synthetic_unseen/snr20": 0.02, "synthetic_unseen/snr5": 0.0067}

FPR by negative role: {"background": 0.012, "general_negative": 0.008, "hard_negative": 0.009, "knock": 0.0064}

Worst negative classes (FPR): {"Acoustic_guitar": 0.176, "Crying_and_sobbing": 0.062, "Plucked_string_instrument": 0.062, "Sigh": 0.059, "Scratching_(performance_technique)": 0.059, "Rattle_(instrument)": 0.059, "Printer": 0.059, "Fireworks": 0.059, "Whoosh_and_swoosh_and_swish": 0.059, "Fart": 0.056, "Boiling": 0.056, "Accordion": 0.056}

## Stream

Val-chosen post-processing: {"k": 5, "thr": 0.9479994744310744, "recall": 0.015151515151515152, "fa": 1, "fa_per_h": 0.3333333333333333, "lat_median": 8.47150564882395, "lat_p90": 8.47150564882395, "n_events": 66}

Test (6.0 h, 134 events): recall 0.000, FA/h 0.33 (2 FAs), latency median nans p90 nans

Recall by SNR: {"[-5,0)": {"n": 21, "recall": 0.0}, "[0,5)": {"n": 34, "recall": 0.0}, "[5,10)": {"n": 22, "recall": 0.0}, "[10,15)": {"n": 31, "recall": 0.0}, "[15,20)": {"n": 26, "recall": 0.0}}

Recall by source: {"real": 0.0, "synthetic_unseen": 0.0}

Recall by condition: {"cheapmic": 0.0, "plain": 0.0, "reverb": 0.0, "reverb+cheapmic": 0.0}

![curve](recall_vs_fa.png)
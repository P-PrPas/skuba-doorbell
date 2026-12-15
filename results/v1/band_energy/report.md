# band_energy
date 2026-12-12, commit 2590b2f-dirty

## Clip level (test; threshold = FPR 1% on val negatives)

| negatives | n_pos | n_neg | AUPRC | prevalence | AUROC | recall@FPR1% |
|--|--|--|--|--|--|--|
| hard | 2176 | 2719 | 0.543 | 0.445 | 0.617 | 0.021 |
| all | 2176 | 6219 | 0.336 | 0.259 | 0.616 | 0.018 |

Recall by condition: {"cheapmic": 0.0074, "clean": 0.0, "reverb": 0.0147, "snr-5": 0.0404, "snr0": 0.0147, "snr10": 0.0037, "snr20": 0.0257, "snr5": 0.0221}

Recall by source: {"real": 0.0051, "synthetic_unseen": 0.025}

Recall by source/condition: {"real/cheapmic": 0.0082, "real/clean": 0.0, "real/reverb": 0.0, "real/snr-5": 0.0082, "real/snr0": 0.0, "real/snr10": 0.0, "real/snr20": 0.0164, "real/snr5": 0.0082, "synthetic_unseen/cheapmic": 0.0067, "synthetic_unseen/clean": 0.0, "synthetic_unseen/reverb": 0.0267, "synthetic_unseen/snr-5": 0.0667, "synthetic_unseen/snr0": 0.0267, "synthetic_unseen/snr10": 0.0067, "synthetic_unseen/snr20": 0.0333, "synthetic_unseen/snr5": 0.0333}

FPR by negative role: {"background": 0.014, "general_negative": 0.0077, "hard_negative": 0.0059, "knock": 0.0}

Worst negative classes (FPR): {"Water_tap_and_faucet": 0.118, "Snare_drum": 0.118, "Race_car_and_auto_racing": 0.1, "Explosion": 0.062, "Harmonica": 0.059, "Fill_(with_liquid)": 0.059, "Gasp": 0.059, "Rain": 0.059, "Splash_and_splatter": 0.059, "Wind_instrument_and_woodwind_instrument": 0.059, "Laughter": 0.059, "Whoosh_and_swoosh_and_swish": 0.059}

## Stream

Val-chosen post-processing: {"k": 8, "thr": 0.9999999887033326, "recall": 0.0, "fa": 1, "fa_per_h": 0.3333333333333333, "lat_median": NaN, "lat_p90": NaN, "n_events": 66}

Test (6.0 h, 134 events): recall 0.000, FA/h 0.33 (2 FAs), latency median nans p90 nans

Recall by SNR: {"[-5,0)": {"n": 21, "recall": 0.0}, "[0,5)": {"n": 34, "recall": 0.0}, "[5,10)": {"n": 22, "recall": 0.0}, "[10,15)": {"n": 31, "recall": 0.0}, "[15,20)": {"n": 26, "recall": 0.0}}

Recall by source: {"real": 0.0, "synthetic_unseen": 0.0}

Recall by condition: {"cheapmic": 0.0, "plain": 0.0, "reverb": 0.0, "reverb+cheapmic": 0.0}

![curve](recall_vs_fa.png)
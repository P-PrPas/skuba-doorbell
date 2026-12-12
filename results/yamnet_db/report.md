# yamnet_db
date 2026-12-12, commit 04daa06-dirty

## Clip level (test; threshold = FPR 1% on val negatives)

| negatives | n_pos | n_neg | AUPRC | prevalence | AUROC | recall@FPR1% |
|--|--|--|--|--|--|--|
| hard | 2176 | 2719 | 0.590 | 0.445 | 0.633 | 0.069 |
| all | 2176 | 6219 | 0.512 | 0.259 | 0.735 | 0.090 |

Recall by condition: {"cheapmic": 0.0588, "clean": 0.2132, "reverb": 0.0809, "snr-5": 0.0515, "snr0": 0.0478, "snr10": 0.0625, "snr20": 0.1287, "snr5": 0.0662}

Recall by source: {"real": 0.1752, "synthetic_unseen": 0.0183}

Recall by source/condition: {"real/cheapmic": 0.123, "real/clean": 0.4262, "real/reverb": 0.1393, "real/snr-5": 0.0984, "real/snr0": 0.0902, "real/snr10": 0.123, "real/snr20": 0.2705, "real/snr5": 0.1311, "synthetic_unseen/cheapmic": 0.0067, "synthetic_unseen/clean": 0.04, "synthetic_unseen/reverb": 0.0333, "synthetic_unseen/snr-5": 0.0133, "synthetic_unseen/snr0": 0.0133, "synthetic_unseen/snr10": 0.0133, "synthetic_unseen/snr20": 0.0133, "synthetic_unseen/snr5": 0.0133}

FPR by negative role: {"background": 0.002, "general_negative": 0.0013, "hard_negative": 0.0222, "knock": 0.0}

Worst negative classes (FPR): {"Marimba, xylophone": 0.115, "Tubular bells": 0.078, "Glockenspiel": 0.075, "Explosion": 0.062, "Bell": 0.06, "Harmonica": 0.059, "Harp": 0.053, "Bicycle bell": 0.049, "Beep, bleep": 0.049, "Vibraphone": 0.043, "Ringtone": 0.043, "Tabla": 0.04}

## Stream

Val-chosen post-processing: {"k": 5, "thr": 0.14339618537032525, "recall": 0.045454545454545456, "fa": 1, "fa_per_h": 0.3333333333333333, "lat_median": 3.3681258185698084, "lat_p90": 4.506864821810916, "n_events": 66}

Test (6.0 h, 134 events): recall 0.075, FA/h 0.00 (0 FAs), latency median 3.09s p90 10.15s

Recall by SNR: {"[-5,0)": {"n": 21, "recall": 0.047619047619047616}, "[0,5)": {"n": 34, "recall": 0.0}, "[5,10)": {"n": 22, "recall": 0.22727272727272727}, "[10,15)": {"n": 31, "recall": 0.12903225806451613}, "[15,20)": {"n": 26, "recall": 0.0}}

Recall by source: {"real": 0.1639, "synthetic_unseen": 0.0}

Recall by condition: {"cheapmic": 0.0, "plain": 0.1154, "reverb": 0.0755, "reverb+cheapmic": 0.0}

![curve](recall_vs_fa.png)
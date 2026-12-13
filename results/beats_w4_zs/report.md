# beats_w4_zs
date 2026-12-13, commit f759792-dirty

## Clip level (test; threshold = FPR 1% on val negatives)

| negatives | n_pos | n_neg | AUPRC | prevalence | AUROC | recall@FPR1% |
|--|--|--|--|--|--|--|
| hard | 2176 | 2719 | 0.792 | 0.445 | 0.797 | 0.263 |
| all | 2176 | 6219 | 0.747 | 0.259 | 0.851 | 0.319 |

Recall by condition: {"cheapmic": 0.3529, "clean": 0.3529, "reverb": 0.2904, "snr-5": 0.1801, "snr0": 0.2426, "snr10": 0.3235, "snr20": 0.3493, "snr5": 0.3051}

Recall by source: {"real": 0.5184, "synthetic_unseen": 0.1217}

Recall by source/condition: {"real/cheapmic": 0.5738, "real/clean": 0.6311, "real/reverb": 0.5164, "real/snr-5": 0.3197, "real/snr0": 0.4426, "real/snr10": 0.5492, "real/snr20": 0.6066, "real/snr5": 0.5082, "synthetic_unseen/cheapmic": 0.1733, "synthetic_unseen/clean": 0.1267, "synthetic_unseen/reverb": 0.1067, "synthetic_unseen/snr-5": 0.0667, "synthetic_unseen/snr0": 0.08, "synthetic_unseen/snr10": 0.14, "synthetic_unseen/snr20": 0.14, "synthetic_unseen/snr5": 0.14}

Recall by corpus: {"audioset": 0.5559, "fsd50k": 0.4324, "synth": 0.1217}

FPR by negative role: {"background": 0.0, "general_negative": 0.0007, "hard_negative": 0.0172, "knock": 0.0}

Worst negative classes (FPR): {"Marimba, xylophone": 0.135, "Piano": 0.059, "Door": 0.059, "Ding": 0.056, "Female_speech_and_woman_speaking": 0.05, "Glockenspiel": 0.05, "Bicycle bell": 0.049, "Bicycle_bell": 0.048, "Fire alarm": 0.043, "Wind chime": 0.043, "Marimba_and_xylophone": 0.038, "Ringtone": 0.026}

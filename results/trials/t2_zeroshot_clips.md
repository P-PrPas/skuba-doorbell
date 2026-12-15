# Trial 2 step 1: zero-shot clip-level (common subset: val 3882 / test 8395 clips)

| model    |   n_val |   n_test |   auprc_hard |   rec1_hard |   auroc_hard |   auprc_all |   rec_real |   rec_synth |   rec_snr0 |   rec_clean |   val_auprc_hard |
|:---------|--------:|---------:|-------------:|------------:|-------------:|------------:|-----------:|------------:|-----------:|------------:|-----------------:|
| panns    |    3882 |     8395 |        0.749 |       0.187 |        0.757 |       0.708 |     0.3227 |      0.1458 |     0.2059 |      0.2132 |            0.77  |
| beats    |    3882 |     8395 |        0.792 |       0.263 |        0.797 |       0.747 |     0.5184 |      0.1217 |     0.2426 |      0.3529 |            0.818 |
| beats_w2 |    3882 |     8395 |        0.772 |       0.257 |        0.777 |       0.723 |     0.5143 |      0.1325 |     0.25   |      0.3382 |            0.803 |

## panns
by corpus: {"audioset": 0.3338, "fsd50k": 0.2973, "synth": 0.1458}

by source/condition: {"real/cheapmic": 0.3115, "real/clean": 0.418, "real/reverb": 0.3279, "real/snr-5": 0.1475, "real/snr0": 0.2869, "real/snr10": 0.377, "real/snr20": 0.4098, "real/snr5": 0.3033, "synthetic_unseen/cheapmic": 0.2133, "synthetic_unseen/clean": 0.0467, "synthetic_unseen/reverb": 0.2133, "synthetic_unseen/snr-5": 0.0733, "synthetic_unseen/snr0": 0.14, "synthetic_unseen/snr10": 0.1533, "synthetic_unseen/snr20": 0.1933, "synthetic_unseen/snr5": 0.1333}

worst negative classes: {"Marimba, xylophone": 0.096, "Glockenspiel": 0.088, "Car alarm": 0.06, "Screaming": 0.059, "Accordion": 0.056, "Harp": 0.053, "Alarm clock": 0.038, "Ding": 0.037, "Bell": 0.036, "Chime": 0.036, "Ringtone": 0.034, "Beep, bleep": 0.024}

## beats
by corpus: {"audioset": 0.5559, "fsd50k": 0.4324, "synth": 0.1217}

by source/condition: {"real/cheapmic": 0.5738, "real/clean": 0.6311, "real/reverb": 0.5164, "real/snr-5": 0.3197, "real/snr0": 0.4426, "real/snr10": 0.5492, "real/snr20": 0.6066, "real/snr5": 0.5082, "synthetic_unseen/cheapmic": 0.1733, "synthetic_unseen/clean": 0.1267, "synthetic_unseen/reverb": 0.1067, "synthetic_unseen/snr-5": 0.0667, "synthetic_unseen/snr0": 0.08, "synthetic_unseen/snr10": 0.14, "synthetic_unseen/snr20": 0.14, "synthetic_unseen/snr5": 0.14}

worst negative classes: {"Marimba, xylophone": 0.135, "Piano": 0.059, "Door": 0.059, "Ding": 0.056, "Female_speech_and_woman_speaking": 0.05, "Glockenspiel": 0.05, "Bicycle bell": 0.049, "Bicycle_bell": 0.048, "Fire alarm": 0.043, "Wind chime": 0.043, "Marimba_and_xylophone": 0.038, "Ringtone": 0.026}

## beats_w2
by corpus: {"audioset": 0.5397, "fsd50k": 0.4561, "synth": 0.1325}

by source/condition: {"real/cheapmic": 0.5656, "real/clean": 0.623, "real/reverb": 0.5246, "real/snr-5": 0.3361, "real/snr0": 0.4344, "real/snr10": 0.5246, "real/snr20": 0.6066, "real/snr5": 0.5, "synthetic_unseen/cheapmic": 0.2, "synthetic_unseen/clean": 0.1067, "synthetic_unseen/reverb": 0.1467, "synthetic_unseen/snr-5": 0.0733, "synthetic_unseen/snr0": 0.1, "synthetic_unseen/snr10": 0.14, "synthetic_unseen/snr20": 0.1533, "synthetic_unseen/snr5": 0.14}

worst negative classes: {"Marimba, xylophone": 0.096, "Glockenspiel": 0.075, "Bicycle bell": 0.073, "Musical_instrument": 0.062, "Bowed_string_instrument": 0.059, "Piano": 0.059, "Alarm clock": 0.058, "Ding": 0.056, "Accordion": 0.056, "Chink_and_clink": 0.053, "Alarm": 0.049, "Bicycle_bell": 0.048}

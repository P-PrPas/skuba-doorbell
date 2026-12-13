# Trial 2 step 1: zero-shot clip-level (common subset: val 3882 / test 2099 clips)

| model    |   n_val |   n_test |   auprc_hard |   rec1_hard |   auroc_hard |   auprc_all |   rec_real |   rec_synth |   rec_snr0 |   rec_clean |   val_auprc_hard |
|:---------|--------:|---------:|-------------:|------------:|-------------:|------------:|-----------:|------------:|-----------:|------------:|-----------------:|
| panns    |    3882 |     2099 |        0.744 |       0.239 |        0.757 |       0.706 |     0.3347 |      0.1391 |     0.1974 |      0.2576 |            0.77  |
| beats    |    3882 |     2099 |        0.789 |       0.279 |        0.801 |       0.75  |     0.4876 |      0.1126 |     0.2237 |      0.3182 |            0.818 |
| beats_w2 |    3882 |     2099 |        0.769 |       0.25  |        0.783 |       0.725 |     0.4711 |      0.1556 |     0.2632 |      0.303  |            0.803 |
| ast      |    3882 |     2099 |        0.8   |       0.316 |        0.811 |       0.766 |     0.4256 |      0.298  |     0.2895 |      0.3939 |            0.804 |

## panns
by corpus: {"audioset": 0.3631, "fsd50k": 0.2703, "synth": 0.1391}

by source/condition: {"real/cheapmic": 0.3333, "real/clean": 0.5517, "real/reverb": 0.2903, "real/snr-5": 0.1212, "real/snr0": 0.2812, "real/snr10": 0.5, "real/snr20": 0.3, "real/snr5": 0.3548, "synthetic_unseen/cheapmic": 0.1515, "synthetic_unseen/clean": 0.027, "synthetic_unseen/reverb": 0.25, "synthetic_unseen/snr-5": 0.0714, "synthetic_unseen/snr0": 0.1364, "synthetic_unseen/snr10": 0.2069, "synthetic_unseen/snr20": 0.2105, "synthetic_unseen/snr5": 0.0769}

worst negative classes: {"Marimba, xylophone": 0.143, "Vibraphone": 0.091, "Car alarm": 0.071, "Bell": 0.05, "Cowbell": 0.029, "Ringtone": 0.029, "Beep, bleep": 0.0, "Alarm clock": 0.0, "Alarm": 0.0, "Buzzer": 0.0, "Ding": 0.0, "Church bell": 0.0}

## beats
by corpus: {"audioset": 0.5536, "fsd50k": 0.3378, "synth": 0.1126}

by source/condition: {"real/cheapmic": 0.6667, "real/clean": 0.6207, "real/reverb": 0.4516, "real/snr-5": 0.2424, "real/snr0": 0.4375, "real/snr10": 0.6154, "real/snr20": 0.4333, "real/snr5": 0.4839, "synthetic_unseen/cheapmic": 0.2424, "synthetic_unseen/clean": 0.0811, "synthetic_unseen/reverb": 0.075, "synthetic_unseen/snr-5": 0.0714, "synthetic_unseen/snr0": 0.0682, "synthetic_unseen/snr10": 0.1724, "synthetic_unseen/snr20": 0.0789, "synthetic_unseen/snr5": 0.1538}

worst negative classes: {"Male_speech_and_man_speaking": 0.067, "Wind chime": 0.067, "Bell": 0.05, "Gong": 0.048, "Glockenspiel": 0.038, "Telephone": 0.038, "Ringtone": 0.029, "Alarm clock": 0.0, "Alarm": 0.0, "Buzzer": 0.0, "Beep, bleep": 0.0, "Church bell": 0.0}

## beats_w2
by corpus: {"audioset": 0.5179, "fsd50k": 0.3649, "synth": 0.1556}

by source/condition: {"real/cheapmic": 0.6667, "real/clean": 0.5862, "real/reverb": 0.4194, "real/snr-5": 0.2424, "real/snr0": 0.4375, "real/snr10": 0.6154, "real/snr20": 0.4333, "real/snr5": 0.4194, "synthetic_unseen/cheapmic": 0.2727, "synthetic_unseen/clean": 0.0811, "synthetic_unseen/reverb": 0.2, "synthetic_unseen/snr-5": 0.0714, "synthetic_unseen/snr0": 0.1364, "synthetic_unseen/snr10": 0.1724, "synthetic_unseen/snr20": 0.1316, "synthetic_unseen/snr5": 0.2051}

worst negative classes: {"Wind chime": 0.133, "Bell": 0.1, "Alarm clock": 0.083, "Tubular bells": 0.083, "Telephone": 0.077, "Male_speech_and_man_speaking": 0.067, "Gong": 0.048, "Glockenspiel": 0.038, "Alarm": 0.0, "Buzzer": 0.0, "Beep, bleep": 0.0, "Church bell": 0.0}

## ast
by corpus: {"audioset": 0.4881, "fsd50k": 0.2838, "synth": 0.298}

by source/condition: {"real/cheapmic": 0.5, "real/clean": 0.6207, "real/reverb": 0.2581, "real/snr-5": 0.2424, "real/snr0": 0.375, "real/snr10": 0.6154, "real/snr20": 0.4333, "real/snr5": 0.4194, "synthetic_unseen/cheapmic": 0.3636, "synthetic_unseen/clean": 0.2162, "synthetic_unseen/reverb": 0.35, "synthetic_unseen/snr-5": 0.2857, "synthetic_unseen/snr0": 0.2273, "synthetic_unseen/snr10": 0.3448, "synthetic_unseen/snr20": 0.2895, "synthetic_unseen/snr5": 0.3333}

worst negative classes: {"Glockenspiel": 0.115, "Telephone bell ringing": 0.091, "Ringtone": 0.086, "Marimba_and_xylophone": 0.077, "Alarm": 0.074, "Male_speech_and_man_speaking": 0.067, "Cowbell": 0.029, "Knock": 0.026, "Alarm clock": 0.0, "Buzzer": 0.0, "Bell": 0.0, "Beep, bleep": 0.0}

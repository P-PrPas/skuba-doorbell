# sed_ft_fpasst_n8_w10
date 2026-12-14, commit d582bac

## Clip level (test; threshold = FPR 1% on val negatives)

| negatives | n_pos | n_neg | AUPRC | prevalence | AUROC | recall@FPR1% |
|--|--|--|--|--|--|--|
| hard | 2115 | 2719 | 0.834 | 0.438 | 0.845 | 0.283 |
| all | 2115 | 6219 | 0.789 | 0.254 | 0.889 | 0.386 |

95% CI (bootstrap by positive source clip; negatives by item): AUPRC(hard) [0.809, 0.859], recall@FPR1%(hard) [0.232, 0.367], recall@val-thr [0.314, 0.412], recall@snr0 [0.268, 0.387]

Knock FPR at val threshold: {"n": 156, "fpr": 0.0, "n_fa": 0} (knocks excluded from negative metrics: False)

Recall by label_quality: {"fsd_verified": {"recall": 0.4745, "n_sources": 37}, "strong": {"recall": 0.7315, "n_sources": 48}, "synthetic": {"recall": 0.217, "n_sources": 150}}

Recall by label_quality/condition: {"fsd_verified/cheapmic": 0.5135, "fsd_verified/clean": 0.5135, "fsd_verified/reverb": 0.4054, "fsd_verified/snr-5": 0.5405, "fsd_verified/snr0": 0.4865, "fsd_verified/snr10": 0.4324, "fsd_verified/snr20": 0.4865, "fsd_verified/snr5": 0.4595, "fsd_verified/speaker": 0.4324, "strong/cheapmic": 0.7083, "strong/clean": 0.7708, "strong/reverb": 0.7083, "strong/snr-5": 0.625, "strong/snr0": 0.6875, "strong/snr10": 0.8125, "strong/snr20": 0.8125, "strong/snr5": 0.75, "strong/speaker": 0.7083, "synthetic/cheapmic": 0.28, "synthetic/clean": 0.18, "synthetic/reverb": 0.1933, "synthetic/snr-5": 0.18, "synthetic/snr0": 0.18, "synthetic/snr10": 0.24, "synthetic/snr20": 0.2467, "synthetic/snr5": 0.2133, "synthetic/speaker": 0.24}

Recall by condition: {"cheapmic": 0.4043, "clean": 0.3532, "reverb": 0.3319, "snr-5": 0.3277, "snr0": 0.3319, "snr10": 0.3872, "snr20": 0.4, "snr5": 0.3617, "speaker": 0.366}

Recall by source: {"real": 0.6196, "synthetic_unseen": 0.217}

Recall by source/condition: {"real/cheapmic": 0.6235, "real/clean": 0.6588, "real/reverb": 0.5765, "real/snr-5": 0.5882, "real/snr0": 0.6, "real/snr10": 0.6471, "real/snr20": 0.6706, "real/snr5": 0.6235, "real/speaker": 0.5882, "synthetic_unseen/cheapmic": 0.28, "synthetic_unseen/clean": 0.18, "synthetic_unseen/reverb": 0.1933, "synthetic_unseen/snr-5": 0.18, "synthetic_unseen/snr0": 0.18, "synthetic_unseen/snr10": 0.24, "synthetic_unseen/snr20": 0.2467, "synthetic_unseen/snr5": 0.2133, "synthetic_unseen/speaker": 0.24}

Recall by corpus: {"audioset": 0.7315, "fsd50k": 0.4745, "synth": 0.217}

FPR by negative role: {"background": 0.002, "general_negative": 0.0017, "hard_negative": 0.0183, "knock": 0.0}

Worst negative classes (FPR): {"Glass": 0.1, "Tubular bells": 0.098, "Marimba_and_xylophone": 0.077, "Insect": 0.062, "Piano": 0.059, "Alarm": 0.057, "Yell": 0.056, "Dishes_and_pots_and_pans": 0.053, "Glockenspiel": 0.05, "Female_speech_and_woman_speaking": 0.05, "Tick": 0.045, "Church bell": 0.043}

## Stream

Post-processing tuned on stream: **val_union** (36.0 h)

Val-chosen post-processing: {"k": 1, "thr": 0.9884431154143976, "recall": 0.21105527638190955, "recall_all": 0.2512755102040816, "recall_real": 0.21105527638190955, "recall_synth": 0.2927461139896373, "fa": 32, "fa_per_h": 0.8888888888888888, "lat_median": 1.481606789297075, "lat_p90": 2.533818570827134, "n_events": 784}

Headline: recall over real-source events (fsd_verified+strong). Test all-events recall 0.185, real 0.335, synthetic 0.048.

Test (24.0 h, 518 events): headline recall 0.335, FA/h 0.54 (13 FAs), latency median 1.39s p90 2.41s

Recall by SNR: {"[-5,0)": {"n": 109, "recall": 0.12844036697247707}, "[0,5)": {"n": 101, "recall": 0.12871287128712872}, "[5,10)": {"n": 94, "recall": 0.1702127659574468}, "[10,15)": {"n": 91, "recall": 0.26373626373626374}, "[15,20)": {"n": 123, "recall": 0.23577235772357724}}

Recall by source: {"real": 0.3347, "synthetic_unseen": 0.0481}

Recall by condition: {"cheapmic": 0.2222, "plain": 0.1792, "reverb": 0.1926, "speaker": 0.1616}

Recall 95% CI of all events [0.140, 0.235]; synthetic events [0.023, 0.074]

Headline recall 95% CI (bootstrap by positive source, 80 sources): [0.255, 0.413]; FA/h exact Poisson 95% CI: [0.29, 0.93]

ORACLE (diagnostic only, best recall on the test curve at FA/h <= x): {"0.5": 0.29838709677419356, "1": 0.4032258064516129, "2": 0.4637096774193548}

NEAR-ARENA diagnostic (not for selection): real-event recall at SNR>=5 dB 0.403 (n=149, CI 0.30-0.51); FA/h excluding tonal_music+crowd_music scenes 0.51 (9 FAs / 17.5 h)

Recall by label_quality: {"fsd_verified": {"recall": 0.2456, "n_events": 114, "n_sources": 34}, "strong": {"recall": 0.4104, "n_events": 134, "n_sources": 46}, "synthetic": {"recall": 0.0481, "n_events": 270, "n_sources": 132}}

Distractor trigger rate (fraction of distractors with a detection inside; knock = stream knock FPR): {"hard_negative": {"n": 1351, "trigger_rate": 0.011102886750555145}, "knock": {"n": 80, "trigger_rate": 0.0}}

FA attribution (inside hard_negative / knock distractor, or none): {"hard_negative": 9, "none": 4}

FA by scene kind: {"tonal_music": 4, "speech": 4, "babble": 2, "quiet": 2, "music": 1}  scene hours: {"babble": 4.37, "crowd_music": 2.63, "household": 3.55, "music": 4.78, "quiet": 2.24, "speech": 2.59, "tonal_music": 3.84}

![curve](recall_vs_fa.png)
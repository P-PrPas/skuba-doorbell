# cnn14_zs
date 2026-12-14, commit d582bac

## Clip level (test; threshold = FPR 1% on val negatives)

| negatives | n_pos | n_neg | AUPRC | prevalence | AUROC | recall@FPR1% |
|--|--|--|--|--|--|--|
| hard | 2115 | 2719 | 0.747 | 0.438 | 0.763 | 0.184 |
| all | 2115 | 6219 | 0.707 | 0.254 | 0.847 | 0.247 |

95% CI (bootstrap by positive source clip; negatives by item): AUPRC(hard) [0.715, 0.772], recall@FPR1%(hard) [0.142, 0.225], recall@val-thr [0.193, 0.266], recall@snr0 [0.132, 0.232]

Knock FPR at val threshold: {"n": 156, "fpr": 0.0, "n_fa": 0} (knocks excluded from negative metrics: False)

Recall by label_quality: {"fsd_verified": {"recall": 0.2763, "n_sources": 37}, "strong": {"recall": 0.4676, "n_sources": 48}, "synthetic": {"recall": 0.1393, "n_sources": 150}}

Recall by label_quality/condition: {"fsd_verified/cheapmic": 0.2703, "fsd_verified/clean": 0.4595, "fsd_verified/reverb": 0.2973, "fsd_verified/snr-5": 0.0811, "fsd_verified/snr0": 0.1892, "fsd_verified/snr10": 0.2432, "fsd_verified/snr20": 0.4054, "fsd_verified/snr5": 0.3243, "fsd_verified/speaker": 0.2162, "strong/cheapmic": 0.3958, "strong/clean": 0.6042, "strong/reverb": 0.4167, "strong/snr-5": 0.2292, "strong/snr0": 0.3958, "strong/snr10": 0.5625, "strong/snr20": 0.5417, "strong/snr5": 0.5417, "strong/speaker": 0.5208, "synthetic/cheapmic": 0.2067, "synthetic/clean": 0.0533, "synthetic/reverb": 0.14, "synthetic/snr-5": 0.1067, "synthetic/snr0": 0.1067, "synthetic/snr10": 0.14, "synthetic/snr20": 0.1467, "synthetic/snr5": 0.12, "synthetic/speaker": 0.2333}

Recall by condition: {"cheapmic": 0.2553, "clean": 0.2298, "reverb": 0.2213, "snr-5": 0.1277, "snr0": 0.1787, "snr10": 0.2426, "snr20": 0.2681, "snr5": 0.2383, "speaker": 0.2894}

Recall by source: {"real": 0.3843, "synthetic_unseen": 0.1393}

Recall by source/condition: {"real/cheapmic": 0.3412, "real/clean": 0.5412, "real/reverb": 0.3647, "real/snr-5": 0.1647, "real/snr0": 0.3059, "real/snr10": 0.4235, "real/snr20": 0.4824, "real/snr5": 0.4471, "real/speaker": 0.3882, "synthetic_unseen/cheapmic": 0.2067, "synthetic_unseen/clean": 0.0533, "synthetic_unseen/reverb": 0.14, "synthetic_unseen/snr-5": 0.1067, "synthetic_unseen/snr0": 0.1067, "synthetic_unseen/snr10": 0.14, "synthetic_unseen/snr20": 0.1467, "synthetic_unseen/snr5": 0.12, "synthetic_unseen/speaker": 0.2333}

Recall by corpus: {"audioset": 0.4676, "fsd50k": 0.2763, "synth": 0.1393}

FPR by negative role: {"background": 0.0, "general_negative": 0.0013, "hard_negative": 0.0187, "knock": 0.0}

Worst negative classes (FPR): {"Marimba, xylophone": 0.173, "Car alarm": 0.1, "Shout": 0.067, "Fire": 0.062, "Glockenspiel": 0.062, "Wind_instrument_and_woodwind_instrument": 0.059, "Tubular bells": 0.059, "Wind_chime": 0.057, "Ding": 0.056, "Fixed-wing_aircraft_and_airplane": 0.056, "Yell": 0.056, "Dishes_and_pots_and_pans": 0.053}

## Stream

Post-processing tuned on stream: **val_union** (36.0 h)

Val-chosen post-processing: {"k": 3, "thr": 0.4841553521145029, "recall": 0.28391959798994976, "recall_all": 0.1683673469387755, "recall_real": 0.28391959798994976, "recall_synth": 0.04922279792746114, "fa": 32, "fa_per_h": 0.8888888888888888, "lat_median": 1.505161290811884, "lat_p90": 5.324530831560697, "n_events": 784}

Headline: recall over real-source events (fsd_verified+strong). Test all-events recall 0.199, real 0.302, synthetic 0.104.

Test (24.0 h, 518 events): headline recall 0.302, FA/h 0.92 (22 FAs), latency median 1.50s p90 3.26s

Recall by SNR: {"[-5,0)": {"n": 109, "recall": 0.09174311926605505}, "[0,5)": {"n": 101, "recall": 0.0891089108910891}, "[5,10)": {"n": 94, "recall": 0.23404255319148937}, "[10,15)": {"n": 91, "recall": 0.25274725274725274}, "[15,20)": {"n": 123, "recall": 0.3170731707317073}}

Recall by source: {"real": 0.3024, "synthetic_unseen": 0.1037}

Recall by condition: {"cheapmic": 0.2083, "plain": 0.1934, "reverb": 0.1852, "speaker": 0.2222}

Recall 95% CI of all events [0.154, 0.246]; synthetic events [0.065, 0.148]

Headline recall 95% CI (bootstrap by positive source, 80 sources): [0.225, 0.379]; FA/h exact Poisson 95% CI: [0.57, 1.39]

ORACLE (diagnostic only, best recall on the test curve at FA/h <= x): {"0.5": 0.2620967741935484, "1": 0.3024193548387097, "2": 0.38306451612903225}

NEAR-ARENA diagnostic (not for selection): real-event recall at SNR>=5 dB 0.396 (n=149, CI 0.29-0.50); FA/h excluding tonal_music+crowd_music scenes 1.03 (18 FAs / 17.5 h)

Recall by label_quality: {"fsd_verified": {"recall": 0.2281, "n_events": 114, "n_sources": 34}, "strong": {"recall": 0.3657, "n_events": 134, "n_sources": 46}, "synthetic": {"recall": 0.1037, "n_events": 270, "n_sources": 132}}

Distractor trigger rate (fraction of distractors with a detection inside; knock = stream knock FPR): {"hard_negative": {"n": 1351, "trigger_rate": 0.014063656550703183}, "knock": {"n": 80, "trigger_rate": 0.0}}

FA attribution (inside hard_negative / knock distractor, or none): {"hard_negative": 17, "none": 5}

FA by scene kind: {"speech": 10, "babble": 5, "tonal_music": 2, "crowd_music": 2, "household": 2, "quiet": 1}  scene hours: {"babble": 4.37, "crowd_music": 2.63, "household": 3.55, "music": 4.78, "quiet": 2.24, "speech": 2.59, "tonal_music": 3.84}

![curve](recall_vs_fa.png)
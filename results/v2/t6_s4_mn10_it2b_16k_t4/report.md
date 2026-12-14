# t6_s4_mn10_it2b_16k
date 2026-12-14, commit 0ed2a38

## Clip level (test; threshold = FPR 1% on val negatives)

| negatives | n_pos | n_neg | AUPRC | prevalence | AUROC | recall@FPR1% |
|--|--|--|--|--|--|--|
| hard | 2115 | 2719 | 0.832 | 0.438 | 0.841 | 0.268 |
| all | 2115 | 6219 | 0.804 | 0.254 | 0.904 | 0.350 |

95% CI (bootstrap by positive source clip; negatives by item): AUPRC(hard) [0.807, 0.856], recall@FPR1%(hard) [0.216, 0.335], recall@val-thr [0.250, 0.352], recall@snr0 [0.209, 0.326]

Knock FPR at val threshold: {"n": 156, "fpr": 0.0, "n_fa": 0} (knocks excluded from negative metrics: False)

Recall by label_quality: {"fsd_verified": {"recall": 0.4354, "n_sources": 37}, "strong": {"recall": 0.7222, "n_sources": 48}, "synthetic": {"recall": 0.1304, "n_sources": 150}}

Recall by label_quality/condition: {"fsd_verified/cheapmic": 0.4595, "fsd_verified/clean": 0.4324, "fsd_verified/reverb": 0.4595, "fsd_verified/snr-5": 0.4054, "fsd_verified/snr0": 0.4324, "fsd_verified/snr10": 0.4324, "fsd_verified/snr20": 0.4324, "fsd_verified/snr5": 0.4595, "fsd_verified/speaker": 0.4054, "strong/cheapmic": 0.75, "strong/clean": 0.8333, "strong/reverb": 0.6875, "strong/snr-5": 0.5, "strong/snr0": 0.6875, "strong/snr10": 0.8333, "strong/snr20": 0.8125, "strong/snr5": 0.7292, "strong/speaker": 0.6667, "synthetic/cheapmic": 0.2267, "synthetic/clean": 0.1267, "synthetic/reverb": 0.12, "synthetic/snr-5": 0.0733, "synthetic/snr0": 0.0867, "synthetic/snr10": 0.1267, "synthetic/snr20": 0.14, "synthetic/snr5": 0.1133, "synthetic/speaker": 0.16}

Recall by condition: {"cheapmic": 0.3702, "clean": 0.3191, "reverb": 0.2894, "snr-5": 0.2128, "snr0": 0.2638, "snr10": 0.3191, "snr20": 0.3234, "snr5": 0.2936, "speaker": 0.3021}

Recall by source: {"real": 0.5974, "synthetic_unseen": 0.1304}

Recall by source/condition: {"real/cheapmic": 0.6235, "real/clean": 0.6588, "real/reverb": 0.5882, "real/snr-5": 0.4588, "real/snr0": 0.5765, "real/snr10": 0.6588, "real/snr20": 0.6471, "real/snr5": 0.6118, "real/speaker": 0.5529, "synthetic_unseen/cheapmic": 0.2267, "synthetic_unseen/clean": 0.1267, "synthetic_unseen/reverb": 0.12, "synthetic_unseen/snr-5": 0.0733, "synthetic_unseen/snr0": 0.0867, "synthetic_unseen/snr10": 0.1267, "synthetic_unseen/snr20": 0.14, "synthetic_unseen/snr5": 0.1133, "synthetic_unseen/speaker": 0.16}

Recall by corpus: {"audioset": 0.7222, "fsd50k": 0.4354, "synth": 0.1304}

FPR by negative role: {"background": 0.002, "general_negative": 0.0013, "hard_negative": 0.0133, "knock": 0.0}

Worst negative classes (FPR): {"Tubular bells": 0.098, "Shout": 0.067, "Keyboard_(musical)": 0.065, "Fire": 0.062, "Yell": 0.056, "Female_speech_and_woman_speaking": 0.05, "Marimba, xylophone": 0.038, "Marimba_and_xylophone": 0.038, "Alarm clock": 0.038, "Glockenspiel": 0.038, "Alarm": 0.033, "Bell": 0.024}

## Stream

Post-processing tuned on stream: **val_union** (36.0 h)

Val-chosen post-processing: {"k": 1, "thr": 0.4176812171936035, "recall": 0.3492462311557789, "recall_all": 0.30739795918367346, "recall_real": 0.3492462311557789, "recall_synth": 0.26424870466321243, "fa": 35, "fa_per_h": 0.9722222222222222, "lat_median": 1.2420087429827618, "lat_p90": 2.709631499601528, "n_events": 784}

Headline: recall over real-source events (fsd_verified+strong). Test all-events recall 0.241, real 0.456, synthetic 0.044.

Test (24.0 h, 518 events): headline recall 0.456, FA/h 0.83 (20 FAs), latency median 1.12s p90 2.38s

Recall by SNR: {"[-5,0)": {"n": 109, "recall": 0.13761467889908258}, "[0,5)": {"n": 101, "recall": 0.1782178217821782}, "[5,10)": {"n": 94, "recall": 0.26595744680851063}, "[10,15)": {"n": 91, "recall": 0.3076923076923077}, "[15,20)": {"n": 123, "recall": 0.3170731707317073}}

Recall by source: {"real": 0.4556, "synthetic_unseen": 0.0444}

Recall by condition: {"cheapmic": 0.2361, "plain": 0.2217, "reverb": 0.2741, "speaker": 0.2424}

Recall 95% CI of all events [0.183, 0.301]; synthetic events [0.016, 0.079]

Headline recall 95% CI (bootstrap by positive source, 80 sources): [0.359, 0.550]; FA/h exact Poisson 95% CI: [0.51, 1.29]

ORACLE (diagnostic only, best recall on the test curve at FA/h <= x): {"0.5": 0.43548387096774194, "1": 0.4596774193548387, "2": 0.4879032258064516}

NEAR-ARENA diagnostic (not for selection): real-event recall at SNR>=5 dB 0.557 (n=149, CI 0.43-0.68); FA/h excluding tonal_music+crowd_music scenes 0.80 (14 FAs / 17.5 h)

Recall by label_quality: {"fsd_verified": {"recall": 0.3596, "n_events": 114, "n_sources": 34}, "strong": {"recall": 0.5373, "n_events": 134, "n_sources": 46}, "synthetic": {"recall": 0.0444, "n_events": 270, "n_sources": 132}}

Distractor trigger rate (fraction of distractors with a detection inside; knock = stream knock FPR): {"hard_negative": {"n": 1351, "trigger_rate": 0.014063656550703183}, "knock": {"n": 80, "trigger_rate": 0.0}}

FA attribution (inside hard_negative / knock distractor, or none): {"hard_negative": 13, "none": 7}

FA by scene kind: {"babble": 6, "tonal_music": 5, "household": 4, "quiet": 2, "speech": 2, "crowd_music": 1}  scene hours: {"babble": 4.37, "crowd_music": 2.63, "household": 3.55, "music": 4.78, "quiet": 2.24, "speech": 2.59, "tonal_music": 3.84}

![curve](recall_vs_fa.png)
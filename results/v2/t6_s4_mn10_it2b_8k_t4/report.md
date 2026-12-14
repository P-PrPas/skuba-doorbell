# t6_s4_mn10_it2b_8k
date 2026-12-14, commit 0ed2a38

## Clip level (test; threshold = FPR 1% on val negatives)

| negatives | n_pos | n_neg | AUPRC | prevalence | AUROC | recall@FPR1% |
|--|--|--|--|--|--|--|
| hard | 2115 | 2719 | 0.822 | 0.438 | 0.834 | 0.252 |
| all | 2115 | 6219 | 0.793 | 0.254 | 0.899 | 0.323 |

95% CI (bootstrap by positive source clip; negatives by item): AUPRC(hard) [0.795, 0.847], recall@FPR1%(hard) [0.198, 0.303], recall@val-thr [0.231, 0.331], recall@snr0 [0.198, 0.311]

Knock FPR at val threshold: {"n": 156, "fpr": 0.0, "n_fa": 0} (knocks excluded from negative metrics: False)

Recall by label_quality: {"fsd_verified": {"recall": 0.4324, "n_sources": 37}, "strong": {"recall": 0.7222, "n_sources": 48}, "synthetic": {"recall": 0.1007, "n_sources": 150}}

Recall by label_quality/condition: {"fsd_verified/cheapmic": 0.4595, "fsd_verified/clean": 0.4324, "fsd_verified/reverb": 0.4595, "fsd_verified/snr-5": 0.4054, "fsd_verified/snr0": 0.4054, "fsd_verified/snr10": 0.4324, "fsd_verified/snr20": 0.4324, "fsd_verified/snr5": 0.4595, "fsd_verified/speaker": 0.4054, "strong/cheapmic": 0.7708, "strong/clean": 0.8333, "strong/reverb": 0.6667, "strong/snr-5": 0.5208, "strong/snr0": 0.6875, "strong/snr10": 0.8333, "strong/snr20": 0.8125, "strong/snr5": 0.7083, "strong/speaker": 0.6667, "synthetic/cheapmic": 0.1733, "synthetic/clean": 0.1067, "synthetic/reverb": 0.0867, "synthetic/snr-5": 0.04, "synthetic/snr0": 0.0733, "synthetic/snr10": 0.0867, "synthetic/snr20": 0.12, "synthetic/snr5": 0.0867, "synthetic/speaker": 0.1333}

Recall by condition: {"cheapmic": 0.3404, "clean": 0.3064, "reverb": 0.2638, "snr-5": 0.1957, "snr0": 0.2511, "snr10": 0.2936, "snr20": 0.3106, "snr5": 0.2723, "speaker": 0.2851}

Recall by source: {"real": 0.5961, "synthetic_unseen": 0.1007}

Recall by source/condition: {"real/cheapmic": 0.6353, "real/clean": 0.6588, "real/reverb": 0.5765, "real/snr-5": 0.4706, "real/snr0": 0.5647, "real/snr10": 0.6588, "real/snr20": 0.6471, "real/snr5": 0.6, "real/speaker": 0.5529, "synthetic_unseen/cheapmic": 0.1733, "synthetic_unseen/clean": 0.1067, "synthetic_unseen/reverb": 0.0867, "synthetic_unseen/snr-5": 0.04, "synthetic_unseen/snr0": 0.0733, "synthetic_unseen/snr10": 0.0867, "synthetic_unseen/snr20": 0.12, "synthetic_unseen/snr5": 0.0867, "synthetic_unseen/speaker": 0.1333}

Recall by corpus: {"audioset": 0.7222, "fsd50k": 0.4324, "synth": 0.1007}

FPR by negative role: {"background": 0.002, "general_negative": 0.0013, "hard_negative": 0.0164, "knock": 0.0}

Worst negative classes (FPR): {"Tubular bells": 0.098, "Shout": 0.067, "Keyboard_(musical)": 0.065, "Fire": 0.062, "Alarm clock": 0.058, "Yell": 0.056, "Female_speech_and_woman_speaking": 0.05, "Marimba_and_xylophone": 0.038, "Marimba, xylophone": 0.038, "Glockenspiel": 0.038, "Ringtone": 0.034, "Alarm": 0.033}

## Stream

Post-processing tuned on stream: **val_union** (36.0 h)

Val-chosen post-processing: {"k": 1, "thr": 0.44572246074676514, "recall": 0.35175879396984927, "recall_all": 0.288265306122449, "recall_real": 0.35175879396984927, "recall_synth": 0.22279792746113988, "fa": 36, "fa_per_h": 1.0, "lat_median": 1.254057119529989, "lat_p90": 2.5639279223087215, "n_events": 784}

Headline: recall over real-source events (fsd_verified+strong). Test all-events recall 0.228, real 0.440, synthetic 0.033.

Test (24.0 h, 518 events): headline recall 0.440, FA/h 0.62 (15 FAs), latency median 1.09s p90 2.05s

Recall by SNR: {"[-5,0)": {"n": 109, "recall": 0.11926605504587157}, "[0,5)": {"n": 101, "recall": 0.1485148514851485}, "[5,10)": {"n": 94, "recall": 0.24468085106382978}, "[10,15)": {"n": 91, "recall": 0.3076923076923077}, "[15,20)": {"n": 123, "recall": 0.3170731707317073}}

Recall by source: {"real": 0.4395, "synthetic_unseen": 0.0333}

Recall by condition: {"cheapmic": 0.25, "plain": 0.2123, "reverb": 0.2519, "speaker": 0.2121}

Recall 95% CI of all events [0.172, 0.288]; synthetic events [0.011, 0.060]

Headline recall 95% CI (bootstrap by positive source, 80 sources): [0.345, 0.532]; FA/h exact Poisson 95% CI: [0.35, 1.03]

ORACLE (diagnostic only, best recall on the test curve at FA/h <= x): {"0.5": 0.41935483870967744, "1": 0.45564516129032256, "2": 0.49193548387096775}

NEAR-ARENA diagnostic (not for selection): real-event recall at SNR>=5 dB 0.550 (n=149, CI 0.43-0.67); FA/h excluding tonal_music+crowd_music scenes 0.63 (11 FAs / 17.5 h)

Recall by label_quality: {"fsd_verified": {"recall": 0.3596, "n_events": 114, "n_sources": 34}, "strong": {"recall": 0.5075, "n_events": 134, "n_sources": 46}, "synthetic": {"recall": 0.0333, "n_events": 270, "n_sources": 132}}

Distractor trigger rate (fraction of distractors with a detection inside; knock = stream knock FPR): {"hard_negative": {"n": 1351, "trigger_rate": 0.010362694300518135}, "knock": {"n": 80, "trigger_rate": 0.0125}}

FA attribution (inside hard_negative / knock distractor, or none): {"hard_negative": 10, "none": 5}

FA by scene kind: {"babble": 5, "tonal_music": 4, "household": 2, "quiet": 2, "speech": 2}  scene hours: {"babble": 4.37, "crowd_music": 2.63, "household": 3.55, "music": 4.78, "quiet": 2.24, "speech": 2.59, "tonal_music": 3.84}

![curve](recall_vs_fa.png)
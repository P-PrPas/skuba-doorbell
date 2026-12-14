# t6_s4_mn10_it2b_8k_W4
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

Val-chosen post-processing: {"k": 1, "thr": 0.3757746330408809, "recall": 0.4020100502512563, "recall_all": 0.3405612244897959, "recall_real": 0.4020100502512563, "recall_synth": 0.2772020725388601, "fa": 36, "fa_per_h": 1.0, "lat_median": 1.1559924069551926, "lat_p90": 2.4799332573835273, "n_events": 784}

Headline: recall over real-source events (fsd_verified+strong). Test all-events recall 0.247, real 0.468, synthetic 0.044.

Test (24.0 h, 518 events): headline recall 0.468, FA/h 0.92 (22 FAs), latency median 1.05s p90 2.22s

Recall by SNR: {"[-5,0)": {"n": 109, "recall": 0.14678899082568808}, "[0,5)": {"n": 101, "recall": 0.1782178217821782}, "[5,10)": {"n": 94, "recall": 0.2553191489361702}, "[10,15)": {"n": 91, "recall": 0.32967032967032966}, "[15,20)": {"n": 123, "recall": 0.3252032520325203}}

Recall by source: {"real": 0.4677, "synthetic_unseen": 0.0444}

Recall by condition: {"cheapmic": 0.2778, "plain": 0.2311, "reverb": 0.2741, "speaker": 0.2222}

Recall 95% CI of all events [0.190, 0.309]; synthetic events [0.014, 0.077]

Headline recall 95% CI (bootstrap by positive source, 80 sources): [0.371, 0.557]; FA/h exact Poisson 95% CI: [0.57, 1.39]

ORACLE (diagnostic only, best recall on the test curve at FA/h <= x): {"0.5": 0.4112903225806452, "1": 0.4637096774193548, "2": 0.5120967741935484}

NEAR-ARENA diagnostic (not for selection): real-event recall at SNR>=5 dB 0.564 (n=149, CI 0.45-0.68); FA/h excluding tonal_music+crowd_music scenes 0.57 (10 FAs / 17.5 h)

Recall by label_quality: {"fsd_verified": {"recall": 0.3684, "n_events": 114, "n_sources": 34}, "strong": {"recall": 0.5522, "n_events": 134, "n_sources": 46}, "synthetic": {"recall": 0.0444, "n_events": 270, "n_sources": 132}}

Distractor trigger rate (fraction of distractors with a detection inside; knock = stream knock FPR): {"hard_negative": {"n": 1351, "trigger_rate": 0.012583271650629163}, "knock": {"n": 80, "trigger_rate": 0.0125}}

FA attribution (inside hard_negative / knock distractor, or none): {"hard_negative": 12, "none": 10}

FA by scene kind: {"tonal_music": 11, "babble": 4, "household": 2, "quiet": 2, "speech": 2, "crowd_music": 1}  scene hours: {"babble": 4.37, "crowd_music": 2.63, "household": 3.55, "music": 4.78, "quiet": 2.24, "speech": 2.59, "tonal_music": 3.84}

![curve](recall_vs_fa.png)
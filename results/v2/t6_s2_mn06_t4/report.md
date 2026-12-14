# t6_s2_mn06
date 2026-12-14, commit e056ae0-dirty

## Clip level (test; threshold = FPR 1% on val negatives)

| negatives | n_pos | n_neg | AUPRC | prevalence | AUROC | recall@FPR1% |
|--|--|--|--|--|--|--|
| hard | 2115 | 2719 | 0.840 | 0.438 | 0.849 | 0.268 |
| all | 2115 | 6219 | 0.809 | 0.254 | 0.905 | 0.374 |

95% CI (bootstrap by positive source clip; negatives by item): AUPRC(hard) [0.814, 0.864], recall@FPR1%(hard) [0.202, 0.336], recall@val-thr [0.253, 0.351], recall@snr0 [0.213, 0.321]

Knock FPR at val threshold: {"n": 156, "fpr": 0.0, "n_fa": 0} (knocks excluded from negative metrics: False)

Recall by label_quality: {"fsd_verified": {"recall": 0.4294, "n_sources": 37}, "strong": {"recall": 0.7176, "n_sources": 48}, "synthetic": {"recall": 0.1304, "n_sources": 150}}

Recall by label_quality/condition: {"fsd_verified/cheapmic": 0.4595, "fsd_verified/clean": 0.4324, "fsd_verified/reverb": 0.4595, "fsd_verified/snr-5": 0.4324, "fsd_verified/snr0": 0.4054, "fsd_verified/snr10": 0.4324, "fsd_verified/snr20": 0.4324, "fsd_verified/snr5": 0.4324, "fsd_verified/speaker": 0.3784, "strong/cheapmic": 0.75, "strong/clean": 0.8542, "strong/reverb": 0.6667, "strong/snr-5": 0.5208, "strong/snr0": 0.7083, "strong/snr10": 0.8125, "strong/snr20": 0.7917, "strong/snr5": 0.6667, "strong/speaker": 0.6875, "synthetic/cheapmic": 0.2, "synthetic/clean": 0.1067, "synthetic/reverb": 0.1333, "synthetic/snr-5": 0.08, "synthetic/snr0": 0.0867, "synthetic/snr10": 0.1333, "synthetic/snr20": 0.12, "synthetic/snr5": 0.1067, "synthetic/speaker": 0.2067}

Recall by condition: {"cheapmic": 0.3532, "clean": 0.3106, "reverb": 0.2936, "snr-5": 0.2255, "snr0": 0.2638, "snr10": 0.3191, "snr20": 0.3064, "snr5": 0.2723, "speaker": 0.3319}

Recall by source: {"real": 0.5922, "synthetic_unseen": 0.1304}

Recall by source/condition: {"real/cheapmic": 0.6235, "real/clean": 0.6706, "real/reverb": 0.5765, "real/snr-5": 0.4824, "real/snr0": 0.5765, "real/snr10": 0.6471, "real/snr20": 0.6353, "real/snr5": 0.5647, "real/speaker": 0.5529, "synthetic_unseen/cheapmic": 0.2, "synthetic_unseen/clean": 0.1067, "synthetic_unseen/reverb": 0.1333, "synthetic_unseen/snr-5": 0.08, "synthetic_unseen/snr0": 0.0867, "synthetic_unseen/snr10": 0.1333, "synthetic_unseen/snr20": 0.12, "synthetic_unseen/snr5": 0.1067, "synthetic_unseen/speaker": 0.2067}

Recall by corpus: {"audioset": 0.7176, "fsd50k": 0.4294, "synth": 0.1304}

FPR by negative role: {"background": 0.0, "general_negative": 0.0007, "hard_negative": 0.0129, "knock": 0.0}

Worst negative classes (FPR): {"Tubular bells": 0.118, "Wind_instrument_and_woodwind_instrument": 0.059, "Alarm clock": 0.058, "Yell": 0.056, "Female_speech_and_woman_speaking": 0.05, "Alarm": 0.049, "Marimba_and_xylophone": 0.038, "Glockenspiel": 0.038, "Keyboard_(musical)": 0.032, "Bell": 0.024, "Church bell": 0.022, "Marimba, xylophone": 0.019}

## Stream

Post-processing tuned on stream: **val_union** (36.0 h)

Val-chosen post-processing: {"k": 1, "thr": 0.5299669504165649, "recall": 0.31155778894472363, "recall_all": 0.27040816326530615, "recall_real": 0.31155778894472363, "recall_synth": 0.22797927461139897, "fa": 34, "fa_per_h": 0.9444444444444444, "lat_median": 1.3356561890122975, "lat_p90": 2.934600083568512, "n_events": 784}

Headline: recall over real-source events (fsd_verified+strong). Test all-events recall 0.232, real 0.435, synthetic 0.044.

Test (24.0 h, 518 events): headline recall 0.435, FA/h 0.71 (17 FAs), latency median 1.27s p90 2.64s

Recall by SNR: {"[-5,0)": {"n": 109, "recall": 0.12844036697247707}, "[0,5)": {"n": 101, "recall": 0.15841584158415842}, "[5,10)": {"n": 94, "recall": 0.2553191489361702}, "[10,15)": {"n": 91, "recall": 0.2967032967032967}, "[15,20)": {"n": 123, "recall": 0.3170731707317073}}

Recall by source: {"real": 0.4355, "synthetic_unseen": 0.0444}

Recall by condition: {"cheapmic": 0.2361, "plain": 0.2217, "reverb": 0.2667, "speaker": 0.202}

Recall 95% CI of all events [0.175, 0.290]; synthetic events [0.015, 0.077]

Headline recall 95% CI (bootstrap by positive source, 80 sources): [0.339, 0.528]; FA/h exact Poisson 95% CI: [0.41, 1.13]

ORACLE (diagnostic only, best recall on the test curve at FA/h <= x): {"0.5": 0.3346774193548387, "1": 0.43951612903225806, "2": 0.5040322580645161}

NEAR-ARENA diagnostic (not for selection): real-event recall at SNR>=5 dB 0.537 (n=149, CI 0.42-0.66); FA/h excluding tonal_music+crowd_music scenes 0.80 (14 FAs / 17.5 h)

Recall by label_quality: {"fsd_verified": {"recall": 0.3421, "n_events": 114, "n_sources": 34}, "strong": {"recall": 0.5149, "n_events": 134, "n_sources": 46}, "synthetic": {"recall": 0.0444, "n_events": 270, "n_sources": 132}}

Distractor trigger rate (fraction of distractors with a detection inside; knock = stream knock FPR): {"hard_negative": {"n": 1351, "trigger_rate": 0.011843079200592153}, "knock": {"n": 80, "trigger_rate": 0.0}}

FA attribution (inside hard_negative / knock distractor, or none): {"hard_negative": 14, "none": 3}

FA by scene kind: {"speech": 5, "babble": 4, "tonal_music": 3, "household": 2, "quiet": 2, "music": 1}  scene hours: {"babble": 4.37, "crowd_music": 2.63, "household": 3.55, "music": 4.78, "quiet": 2.24, "speech": 2.59, "tonal_music": 3.84}

![curve](recall_vs_fa.png)
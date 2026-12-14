# t6_s1_mn10
date 2026-12-14, commit e056ae0-dirty

## Clip level (test; threshold = FPR 1% on val negatives)

| negatives | n_pos | n_neg | AUPRC | prevalence | AUROC | recall@FPR1% |
|--|--|--|--|--|--|--|
| hard | 2115 | 2719 | 0.826 | 0.438 | 0.839 | 0.240 |
| all | 2115 | 6219 | 0.792 | 0.254 | 0.900 | 0.326 |

95% CI (bootstrap by positive source clip; negatives by item): AUPRC(hard) [0.800, 0.850], recall@FPR1%(hard) [0.195, 0.302], recall@val-thr [0.221, 0.323], recall@snr0 [0.187, 0.298]

Knock FPR at val threshold: {"n": 156, "fpr": 0.0, "n_fa": 0} (knocks excluded from negative metrics: False)

Recall by label_quality: {"fsd_verified": {"recall": 0.4354, "n_sources": 37}, "strong": {"recall": 0.7269, "n_sources": 48}, "synthetic": {"recall": 0.0807, "n_sources": 150}}

Recall by label_quality/condition: {"fsd_verified/cheapmic": 0.4324, "fsd_verified/clean": 0.4865, "fsd_verified/reverb": 0.4595, "fsd_verified/snr-5": 0.4054, "fsd_verified/snr0": 0.4054, "fsd_verified/snr10": 0.4324, "fsd_verified/snr20": 0.4324, "fsd_verified/snr5": 0.4595, "fsd_verified/speaker": 0.4054, "strong/cheapmic": 0.7708, "strong/clean": 0.8333, "strong/reverb": 0.6667, "strong/snr-5": 0.5625, "strong/snr0": 0.7083, "strong/snr10": 0.7917, "strong/snr20": 0.8333, "strong/snr5": 0.7083, "strong/speaker": 0.6667, "synthetic/cheapmic": 0.14, "synthetic/clean": 0.06, "synthetic/reverb": 0.1067, "synthetic/snr-5": 0.04, "synthetic/snr0": 0.0533, "synthetic/snr10": 0.08, "synthetic/snr20": 0.0533, "synthetic/snr5": 0.0733, "synthetic/speaker": 0.12}

Recall by condition: {"cheapmic": 0.3149, "clean": 0.2851, "reverb": 0.2766, "snr-5": 0.2043, "snr0": 0.2426, "snr10": 0.2809, "snr20": 0.2723, "snr5": 0.2638, "speaker": 0.2766}

Recall by source: {"real": 0.6, "synthetic_unseen": 0.0807}

Recall by source/condition: {"real/cheapmic": 0.6235, "real/clean": 0.6824, "real/reverb": 0.5765, "real/snr-5": 0.4941, "real/snr0": 0.5765, "real/snr10": 0.6353, "real/snr20": 0.6588, "real/snr5": 0.6, "real/speaker": 0.5529, "synthetic_unseen/cheapmic": 0.14, "synthetic_unseen/clean": 0.06, "synthetic_unseen/reverb": 0.1067, "synthetic_unseen/snr-5": 0.04, "synthetic_unseen/snr0": 0.0533, "synthetic_unseen/snr10": 0.08, "synthetic_unseen/snr20": 0.0533, "synthetic_unseen/snr5": 0.0733, "synthetic_unseen/speaker": 0.12}

Recall by corpus: {"audioset": 0.7269, "fsd50k": 0.4354, "synth": 0.0807}

FPR by negative role: {"background": 0.0, "general_negative": 0.001, "hard_negative": 0.0133, "knock": 0.0}

Worst negative classes (FPR): {"Tubular bells": 0.078, "Shout": 0.067, "Door": 0.059, "Yell": 0.056, "Female_speech_and_woman_speaking": 0.05, "Alarm": 0.041, "Alarm clock": 0.038, "Marimba_and_xylophone": 0.038, "Glockenspiel": 0.038, "Keyboard_(musical)": 0.032, "Bell": 0.024, "Buzzer": 0.022}

## Stream

Post-processing tuned on stream: **val_union** (36.0 h)

Val-chosen post-processing: {"k": 1, "thr": 0.48252031207084656, "recall": 0.3417085427135678, "recall_all": 0.2997448979591837, "recall_real": 0.3417085427135678, "recall_synth": 0.25647668393782386, "fa": 34, "fa_per_h": 0.9444444444444444, "lat_median": 1.3467585974285612, "lat_p90": 2.7462670254477413, "n_events": 784}

Headline: recall over real-source events (fsd_verified+strong). Test all-events recall 0.236, real 0.444, synthetic 0.044.

Test (24.0 h, 518 events): headline recall 0.444, FA/h 0.38 (9 FAs), latency median 1.14s p90 2.84s

Recall by SNR: {"[-5,0)": {"n": 109, "recall": 0.13761467889908258}, "[0,5)": {"n": 101, "recall": 0.18811881188118812}, "[5,10)": {"n": 94, "recall": 0.2553191489361702}, "[10,15)": {"n": 91, "recall": 0.2967032967032967}, "[15,20)": {"n": 123, "recall": 0.3008130081300813}}

Recall by source: {"real": 0.4435, "synthetic_unseen": 0.0444}

Recall by condition: {"cheapmic": 0.25, "plain": 0.2311, "reverb": 0.2519, "speaker": 0.2121}

Recall 95% CI of all events [0.179, 0.296]; synthetic events [0.012, 0.085]

Headline recall 95% CI (bootstrap by positive source, 80 sources): [0.347, 0.541]; FA/h exact Poisson 95% CI: [0.17, 0.71]

ORACLE (diagnostic only, best recall on the test curve at FA/h <= x): {"0.5": 0.4435483870967742, "1": 0.4475806451612903, "2": 0.5282258064516129}

NEAR-ARENA diagnostic (not for selection): real-event recall at SNR>=5 dB 0.530 (n=149, CI 0.41-0.65); FA/h excluding tonal_music+crowd_music scenes 0.40 (7 FAs / 17.5 h)

Recall by label_quality: {"fsd_verified": {"recall": 0.3509, "n_events": 114, "n_sources": 34}, "strong": {"recall": 0.5224, "n_events": 134, "n_sources": 46}, "synthetic": {"recall": 0.0444, "n_events": 270, "n_sources": 132}}

Distractor trigger rate (fraction of distractors with a detection inside; knock = stream knock FPR): {"hard_negative": {"n": 1351, "trigger_rate": 0.011102886750555145}, "knock": {"n": 80, "trigger_rate": 0.0125}}

FA attribution (inside hard_negative / knock distractor, or none): {"hard_negative": 8, "none": 1}

FA by scene kind: {"babble": 3, "tonal_music": 2, "speech": 2, "music": 1, "quiet": 1}  scene hours: {"babble": 4.37, "crowd_music": 2.63, "household": 3.55, "music": 4.78, "quiet": 2.24, "speech": 2.59, "tonal_music": 3.84}

![curve](recall_vs_fa.png)
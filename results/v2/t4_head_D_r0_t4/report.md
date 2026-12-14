# t4_head_D_r0
date 2026-12-14, commit d582bac

## Clip level (test; threshold = FPR 1% on val negatives)

| negatives | n_pos | n_neg | AUPRC | prevalence | AUROC | recall@FPR1% |
|--|--|--|--|--|--|--|
| hard | 2115 | 2719 | 0.777 | 0.438 | 0.771 | 0.252 |
| all | 2115 | 6219 | 0.733 | 0.254 | 0.847 | 0.305 |

95% CI (bootstrap by positive source clip; negatives by item): AUPRC(hard) [0.746, 0.804], recall@FPR1%(hard) [0.185, 0.304], recall@val-thr [0.213, 0.307], recall@snr0 [0.194, 0.296]

Knock FPR at val threshold: {"n": 156, "fpr": 0.0, "n_fa": 0} (knocks excluded from negative metrics: False)

Recall by label_quality: {"fsd_verified": {"recall": 0.3994, "n_sources": 37}, "strong": {"recall": 0.669, "n_sources": 48}, "synthetic": {"recall": 0.0948, "n_sources": 150}}

Recall by label_quality/condition: {"fsd_verified/cheapmic": 0.4324, "fsd_verified/clean": 0.4324, "fsd_verified/reverb": 0.4595, "fsd_verified/snr-5": 0.2703, "fsd_verified/snr0": 0.3514, "fsd_verified/snr10": 0.4324, "fsd_verified/snr20": 0.4595, "fsd_verified/snr5": 0.4054, "fsd_verified/speaker": 0.3514, "strong/cheapmic": 0.6667, "strong/clean": 0.8125, "strong/reverb": 0.6875, "strong/snr-5": 0.5, "strong/snr0": 0.6458, "strong/snr10": 0.7083, "strong/snr20": 0.7708, "strong/snr5": 0.7083, "strong/speaker": 0.5208, "synthetic/cheapmic": 0.14, "synthetic/clean": 0.06, "synthetic/reverb": 0.0933, "synthetic/snr-5": 0.06, "synthetic/snr0": 0.0933, "synthetic/snr10": 0.0933, "synthetic/snr20": 0.0933, "synthetic/snr5": 0.1, "synthetic/speaker": 0.12}

Recall by condition: {"cheapmic": 0.2936, "clean": 0.2723, "reverb": 0.2723, "snr-5": 0.183, "snr0": 0.2468, "snr10": 0.2723, "snr20": 0.2894, "snr5": 0.2723, "speaker": 0.2383}

Recall by source: {"real": 0.5516, "synthetic_unseen": 0.0948}

Recall by source/condition: {"real/cheapmic": 0.5647, "real/clean": 0.6471, "real/reverb": 0.5882, "real/snr-5": 0.4, "real/snr0": 0.5176, "real/snr10": 0.5882, "real/snr20": 0.6353, "real/snr5": 0.5765, "real/speaker": 0.4471, "synthetic_unseen/cheapmic": 0.14, "synthetic_unseen/clean": 0.06, "synthetic_unseen/reverb": 0.0933, "synthetic_unseen/snr-5": 0.06, "synthetic_unseen/snr0": 0.0933, "synthetic_unseen/snr10": 0.0933, "synthetic_unseen/snr20": 0.0933, "synthetic_unseen/snr5": 0.1, "synthetic_unseen/speaker": 0.12}

Recall by corpus: {"audioset": 0.669, "fsd50k": 0.3994, "synth": 0.0948}

FPR by negative role: {"background": 0.004, "general_negative": 0.0023, "hard_negative": 0.0121, "knock": 0.0}

Worst negative classes (FPR): {"Accordion": 0.111, "Shout": 0.067, "Piano": 0.059, "Tubular bells": 0.059, "Alarm clock": 0.058, "Yell": 0.056, "Trumpet": 0.053, "Female_speech_and_woman_speaking": 0.05, "Chatter": 0.047, "Alarm": 0.033, "Keyboard_(musical)": 0.032, "Ringtone": 0.026}

## Stream

Post-processing tuned on stream: **val_union** (36.0 h)

Val-chosen post-processing: {"k": 1, "thr": 0.7111091017723083, "recall": 0.3693467336683417, "recall_all": 0.33163265306122447, "recall_real": 0.3693467336683417, "recall_synth": 0.2927461139896373, "fa": 36, "fa_per_h": 1.0, "lat_median": 1.34970199255622, "lat_p90": 3.525839077240743, "n_events": 784}

Headline: recall over real-source events (fsd_verified+strong). Test all-events recall 0.234, real 0.431, synthetic 0.052.

Test (24.0 h, 518 events): headline recall 0.431, FA/h 0.50 (12 FAs), latency median 1.28s p90 3.95s

Recall by SNR: {"[-5,0)": {"n": 109, "recall": 0.09174311926605505}, "[0,5)": {"n": 101, "recall": 0.1782178217821782}, "[5,10)": {"n": 94, "recall": 0.2978723404255319}, "[10,15)": {"n": 91, "recall": 0.26373626373626374}, "[15,20)": {"n": 123, "recall": 0.3333333333333333}}

Recall by source: {"real": 0.4315, "synthetic_unseen": 0.0519}

Recall by condition: {"cheapmic": 0.25, "plain": 0.2217, "reverb": 0.2593, "speaker": 0.2121}

Recall 95% CI of all events [0.178, 0.294]; synthetic events [0.020, 0.091]

Headline recall 95% CI (bootstrap by positive source, 80 sources): [0.339, 0.522]; FA/h exact Poisson 95% CI: [0.26, 0.87]

ORACLE (diagnostic only, best recall on the test curve at FA/h <= x): {"0.5": 0.3387096774193548, "1": 0.43548387096774194, "2": 0.5}

NEAR-ARENA diagnostic (not for selection): real-event recall at SNR>=5 dB 0.537 (n=149, CI 0.42-0.66); FA/h excluding tonal_music+crowd_music scenes 0.34 (6 FAs / 17.5 h)

Recall by label_quality: {"fsd_verified": {"recall": 0.3246, "n_events": 114, "n_sources": 34}, "strong": {"recall": 0.5224, "n_events": 134, "n_sources": 46}, "synthetic": {"recall": 0.0519, "n_events": 270, "n_sources": 132}}

Distractor trigger rate (fraction of distractors with a detection inside; knock = stream knock FPR): {"hard_negative": {"n": 1351, "trigger_rate": 0.005921539600296077}, "knock": {"n": 80, "trigger_rate": 0.0125}}

FA attribution (inside hard_negative / knock distractor, or none): {"none": 7, "hard_negative": 5}

FA by scene kind: {"tonal_music": 5, "babble": 3, "speech": 2, "music": 1, "crowd_music": 1}  scene hours: {"babble": 4.37, "crowd_music": 2.63, "household": 3.55, "music": 4.78, "quiet": 2.24, "speech": 2.59, "tonal_music": 3.84}

![curve](recall_vs_fa.png)
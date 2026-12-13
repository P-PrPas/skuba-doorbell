# sed_m2d_zs_w10
date 2026-12-13, commit d696567

## Clip level (test; threshold = FPR 1% on val negatives)

| negatives | n_pos | n_neg | AUPRC | prevalence | AUROC | recall@FPR1% |
|--|--|--|--|--|--|--|
| hard | 2115 | 2719 | 0.843 | 0.438 | 0.846 | 0.334 |
| all | 2115 | 6219 | 0.822 | 0.254 | 0.909 | 0.428 |

95% CI (bootstrap by positive source clip; negatives by item): AUPRC(hard) [0.819, 0.868], recall@FPR1%(hard) [0.278, 0.402], recall@val-thr [0.268, 0.361], recall@snr0 [0.206, 0.315]

Knock FPR at val threshold: {"n": 156, "fpr": 0.0, "n_fa": 0} (knocks excluded from negative metrics: False)

Recall by label_quality: {"fsd_verified": {"recall": 0.4144, "n_sources": 37}, "strong": {"recall": 0.6875, "n_sources": 48}, "synthetic": {"recall": 0.1674, "n_sources": 150}}

Recall by label_quality/condition: {"fsd_verified/cheapmic": 0.4324, "fsd_verified/clean": 0.4595, "fsd_verified/reverb": 0.4324, "fsd_verified/snr-5": 0.3784, "fsd_verified/snr0": 0.3514, "fsd_verified/snr10": 0.4054, "fsd_verified/snr20": 0.4324, "fsd_verified/snr5": 0.4054, "fsd_verified/speaker": 0.4324, "strong/cheapmic": 0.6875, "strong/clean": 0.7917, "strong/reverb": 0.6667, "strong/snr-5": 0.5417, "strong/snr0": 0.625, "strong/snr10": 0.75, "strong/snr20": 0.7708, "strong/snr5": 0.6875, "strong/speaker": 0.6667, "synthetic/cheapmic": 0.2067, "synthetic/clean": 0.2, "synthetic/reverb": 0.2, "synthetic/snr-5": 0.06, "synthetic/snr0": 0.12, "synthetic/snr10": 0.1667, "synthetic/snr20": 0.2, "synthetic/snr5": 0.1467, "synthetic/speaker": 0.2067}

Recall by condition: {"cheapmic": 0.3404, "clean": 0.3617, "reverb": 0.3319, "snr-5": 0.2085, "snr0": 0.2596, "snr10": 0.3234, "snr20": 0.3532, "snr5": 0.2979, "speaker": 0.3362}

Recall by source: {"real": 0.5686, "synthetic_unseen": 0.1674}

Recall by source/condition: {"real/cheapmic": 0.5765, "real/clean": 0.6471, "real/reverb": 0.5647, "real/snr-5": 0.4706, "real/snr0": 0.5059, "real/snr10": 0.6, "real/snr20": 0.6235, "real/snr5": 0.5647, "real/speaker": 0.5647, "synthetic_unseen/cheapmic": 0.2067, "synthetic_unseen/clean": 0.2, "synthetic_unseen/reverb": 0.2, "synthetic_unseen/snr-5": 0.06, "synthetic_unseen/snr0": 0.12, "synthetic_unseen/snr10": 0.1667, "synthetic_unseen/snr20": 0.2, "synthetic_unseen/snr5": 0.1467, "synthetic_unseen/speaker": 0.2067}

Recall by corpus: {"audioset": 0.6875, "fsd50k": 0.4144, "synth": 0.1674}

FPR by negative role: {"background": 0.002, "general_negative": 0.0003, "hard_negative": 0.009, "knock": 0.0}

Worst negative classes (FPR): {"Marimba_and_xylophone": 0.077, "Glockenspiel": 0.062, "Alarm clock": 0.058, "Harp": 0.053, "Alarm": 0.033, "Chatter": 0.031, "Vibraphone": 0.022, "Church bell": 0.022, "Tubular bells": 0.02, "Ding": 0.019, "Cowbell": 0.018, "Ringtone": 0.009}

## Stream

Post-processing tuned on stream: **val_long** (12.0 h)

Val-chosen post-processing: {"k": 1, "thr": 0.381089771529121, "recall": 0.20610687022900764, "recall_all": 0.12355212355212356, "recall_real": 0.20610687022900764, "recall_synth": 0.0390625, "fa": 12, "fa_per_h": 1.0, "lat_median": 1.3871588225139106, "lat_p90": 2.395347052466241, "n_events": 259}

Headline: recall over real-source events (fsd_verified+strong). Test all-events recall 0.120, real 0.230, synthetic 0.019.

Test (24.0 h, 518 events): headline recall 0.230, FA/h 0.29 (7 FAs), latency median 1.50s p90 3.51s

Recall by SNR: {"[-5,0)": {"n": 109, "recall": 0.03669724770642202}, "[0,5)": {"n": 101, "recall": 0.0297029702970297}, "[5,10)": {"n": 94, "recall": 0.09574468085106383}, "[10,15)": {"n": 91, "recall": 0.17582417582417584}, "[15,20)": {"n": 123, "recall": 0.24390243902439024}}

Recall by source: {"real": 0.2298, "synthetic_unseen": 0.0185}

Recall by condition: {"cheapmic": 0.1111, "plain": 0.1132, "reverb": 0.1407, "speaker": 0.1111}

Recall 95% CI of all events [0.084, 0.158]; synthetic events [0.004, 0.035]

Headline recall 95% CI (bootstrap by positive source, 80 sources): [0.160, 0.299]; FA/h exact Poisson 95% CI: [0.12, 0.60]

ORACLE (diagnostic only, best recall on the test curve at FA/h <= x): {"0.5": 0.3024193548387097, "1": 0.3629032258064516, "2": 0.4475806451612903}

Recall by label_quality: {"fsd_verified": {"recall": 0.2193, "n_events": 114, "n_sources": 34}, "strong": {"recall": 0.2388, "n_events": 134, "n_sources": 46}, "synthetic": {"recall": 0.0185, "n_events": 270, "n_sources": 132}}

Distractor trigger rate (fraction of distractors with a detection inside; knock = stream knock FPR): {"hard_negative": {"n": 1351, "trigger_rate": 0.0044411547002220575}, "knock": {"n": 80, "trigger_rate": 0.0}}

FA attribution (inside hard_negative / knock distractor, or none): {"none": 5, "hard_negative": 2}

FA by scene kind: {"tonal_music": 2, "quiet": 2, "babble": 1, "household": 1, "speech": 1}  scene hours: {"babble": 4.37, "crowd_music": 2.63, "household": 3.55, "music": 4.78, "quiet": 2.24, "speech": 2.59, "tonal_music": 3.84}

![curve](recall_vs_fa.png)
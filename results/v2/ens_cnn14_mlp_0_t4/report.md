# ens_cnn14_mlp_0
date 2026-12-14, commit d582bac

## Clip level (test; threshold = FPR 1% on val negatives)

| negatives | n_pos | n_neg | AUPRC | prevalence | AUROC | recall@FPR1% |
|--|--|--|--|--|--|--|
| hard | 2115 | 2719 | 0.816 | 0.438 | 0.824 | 0.240 |
| all | 2115 | 6219 | 0.789 | 0.254 | 0.893 | 0.346 |

95% CI (bootstrap by positive source clip; negatives by item): AUPRC(hard) [0.790, 0.840], recall@FPR1%(hard) [0.190, 0.304], recall@val-thr [0.233, 0.318], recall@snr0 [0.159, 0.268]

Knock FPR at val threshold: {"n": 156, "fpr": 0.0, "n_fa": 0} (knocks excluded from negative metrics: False)

Recall by label_quality: {"fsd_verified": {"recall": 0.3664, "n_sources": 37}, "strong": {"recall": 0.6227, "n_sources": 48}, "synthetic": {"recall": 0.14, "n_sources": 150}}

Recall by label_quality/condition: {"fsd_verified/cheapmic": 0.4054, "fsd_verified/clean": 0.4324, "fsd_verified/reverb": 0.4054, "fsd_verified/snr-5": 0.1622, "fsd_verified/snr0": 0.3514, "fsd_verified/snr10": 0.3784, "fsd_verified/snr20": 0.4595, "fsd_verified/snr5": 0.3514, "fsd_verified/speaker": 0.3514, "strong/cheapmic": 0.625, "strong/clean": 0.7917, "strong/reverb": 0.5833, "strong/snr-5": 0.3333, "strong/snr0": 0.5833, "strong/snr10": 0.6875, "strong/snr20": 0.7292, "strong/snr5": 0.6875, "strong/speaker": 0.5833, "synthetic/cheapmic": 0.22, "synthetic/clean": 0.1533, "synthetic/reverb": 0.1333, "synthetic/snr-5": 0.0667, "synthetic/snr0": 0.0667, "synthetic/snr10": 0.1467, "synthetic/snr20": 0.18, "synthetic/snr5": 0.1133, "synthetic/speaker": 0.18}

Recall by condition: {"cheapmic": 0.3319, "clean": 0.3277, "reverb": 0.2681, "snr-5": 0.1362, "snr0": 0.217, "snr10": 0.2936, "snr20": 0.3362, "snr5": 0.2681, "speaker": 0.2894}

Recall by source: {"real": 0.5111, "synthetic_unseen": 0.14}

Recall by source/condition: {"real/cheapmic": 0.5294, "real/clean": 0.6353, "real/reverb": 0.5059, "real/snr-5": 0.2588, "real/snr0": 0.4824, "real/snr10": 0.5529, "real/snr20": 0.6118, "real/snr5": 0.5412, "real/speaker": 0.4824, "synthetic_unseen/cheapmic": 0.22, "synthetic_unseen/clean": 0.1533, "synthetic_unseen/reverb": 0.1333, "synthetic_unseen/snr-5": 0.0667, "synthetic_unseen/snr0": 0.0667, "synthetic_unseen/snr10": 0.1467, "synthetic_unseen/snr20": 0.18, "synthetic_unseen/snr5": 0.1133, "synthetic_unseen/speaker": 0.18}

Recall by corpus: {"audioset": 0.6227, "fsd50k": 0.3664, "synth": 0.14}

FPR by negative role: {"background": 0.002, "general_negative": 0.0013, "hard_negative": 0.014, "knock": 0.0}

Worst negative classes (FPR): {"Marimba, xylophone": 0.154, "Shout": 0.067, "Fire": 0.062, "Tubular bells": 0.059, "Alarm clock": 0.058, "Yell": 0.056, "Fixed-wing_aircraft_and_airplane": 0.056, "Trumpet": 0.053, "Ding": 0.037, "Chime": 0.036, "Ringtone": 0.034, "Keyboard_(musical)": 0.032}

## Stream

Post-processing tuned on stream: **val_union** (36.0 h)

Val-chosen post-processing: {"k": 1, "thr": 0.8971404433250427, "recall": 0.3944723618090452, "recall_all": 0.27168367346938777, "recall_real": 0.3944723618090452, "recall_synth": 0.14507772020725387, "fa": 36, "fa_per_h": 1.0, "lat_median": 1.2599014219058517, "lat_p90": 3.876929915521762, "n_events": 784}

Headline: recall over real-source events (fsd_verified+strong). Test all-events recall 0.278, real 0.448, synthetic 0.122.

Test (24.0 h, 518 events): headline recall 0.448, FA/h 1.33 (32 FAs), latency median 1.15s p90 4.23s

Recall by SNR: {"[-5,0)": {"n": 109, "recall": 0.1651376146788991}, "[0,5)": {"n": 101, "recall": 0.16831683168316833}, "[5,10)": {"n": 94, "recall": 0.3191489361702128}, "[10,15)": {"n": 91, "recall": 0.31868131868131866}, "[15,20)": {"n": 123, "recall": 0.4065040650406504}}

Recall by source: {"real": 0.4476, "synthetic_unseen": 0.1222}

Recall by condition: {"cheapmic": 0.3056, "plain": 0.2547, "reverb": 0.2889, "speaker": 0.2929}

Recall 95% CI of all events [0.219, 0.339]; synthetic events [0.071, 0.180]

Headline recall 95% CI (bootstrap by positive source, 80 sources): [0.349, 0.541]; FA/h exact Poisson 95% CI: [0.91, 1.88]

ORACLE (diagnostic only, best recall on the test curve at FA/h <= x): {"0.5": 0.3588709677419355, "1": 0.4274193548387097, "2": 0.4637096774193548}

NEAR-ARENA diagnostic (not for selection): real-event recall at SNR>=5 dB 0.544 (n=149, CI 0.42-0.66); FA/h excluding tonal_music+crowd_music scenes 1.31 (23 FAs / 17.5 h)

Recall by label_quality: {"fsd_verified": {"recall": 0.3684, "n_events": 114, "n_sources": 34}, "strong": {"recall": 0.5149, "n_events": 134, "n_sources": 46}, "synthetic": {"recall": 0.1222, "n_events": 270, "n_sources": 132}}

Distractor trigger rate (fraction of distractors with a detection inside; knock = stream knock FPR): {"hard_negative": {"n": 1351, "trigger_rate": 0.013323464100666173}, "knock": {"n": 80, "trigger_rate": 0.0125}}

FA attribution (inside hard_negative / knock distractor, or none): {"hard_negative": 16, "none": 16}

FA by scene kind: {"household": 13, "tonal_music": 8, "quiet": 4, "babble": 3, "speech": 3, "crowd_music": 1}  scene hours: {"babble": 4.37, "crowd_music": 2.63, "household": 3.55, "music": 4.78, "quiet": 2.24, "speech": 2.59, "tonal_music": 3.84}

![curve](recall_vs_fa.png)
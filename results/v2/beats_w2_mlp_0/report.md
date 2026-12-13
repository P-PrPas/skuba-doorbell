# beats_w2_mlp_0
date 2026-12-13, commit 2790279-dirty

## Clip level (test; threshold = FPR 1% on val negatives)

| negatives | n_pos | n_neg | AUPRC | prevalence | AUROC | recall@FPR1% |
|--|--|--|--|--|--|--|
| hard | 2115 | 2719 | 0.825 | 0.438 | 0.835 | 0.239 |
| all | 2115 | 6219 | 0.794 | 0.254 | 0.895 | 0.321 |

95% CI (bootstrap by positive source clip; negatives by item): AUPRC(hard) [0.798, 0.849], recall@FPR1%(hard) [0.187, 0.294], recall@val-thr [0.293, 0.386], recall@snr0 [0.213, 0.321]

Knock FPR at val threshold: {"n": 156, "fpr": 0.0, "n_fa": 0} (knocks excluded from negative metrics: False)

Recall by label_quality: {"fsd_verified": {"recall": 0.3994, "n_sources": 37}, "strong": {"recall": 0.7037, "n_sources": 48}, "synthetic": {"recall": 0.2067, "n_sources": 150}}

Recall by label_quality/condition: {"fsd_verified/cheapmic": 0.3784, "fsd_verified/clean": 0.5135, "fsd_verified/reverb": 0.4324, "fsd_verified/snr-5": 0.2703, "fsd_verified/snr0": 0.4054, "fsd_verified/snr10": 0.3514, "fsd_verified/snr20": 0.4324, "fsd_verified/snr5": 0.4054, "fsd_verified/speaker": 0.4054, "strong/cheapmic": 0.7292, "strong/clean": 0.8333, "strong/reverb": 0.7292, "strong/snr-5": 0.5417, "strong/snr0": 0.625, "strong/snr10": 0.7292, "strong/snr20": 0.7708, "strong/snr5": 0.75, "strong/speaker": 0.625, "synthetic/cheapmic": 0.3, "synthetic/clean": 0.3333, "synthetic/reverb": 0.18, "synthetic/snr-5": 0.1, "synthetic/snr0": 0.1267, "synthetic/snr10": 0.2133, "synthetic/snr20": 0.2067, "synthetic/snr5": 0.1867, "synthetic/speaker": 0.2133}

Recall by condition: {"cheapmic": 0.4, "clean": 0.4638, "reverb": 0.3319, "snr-5": 0.217, "snr0": 0.2723, "snr10": 0.3404, "snr20": 0.3574, "snr5": 0.3362, "speaker": 0.3277}

Recall by source: {"real": 0.5712, "synthetic_unseen": 0.2067}

Recall by source/condition: {"real/cheapmic": 0.5765, "real/clean": 0.6941, "real/reverb": 0.6, "real/snr-5": 0.4235, "real/snr0": 0.5294, "real/snr10": 0.5647, "real/snr20": 0.6235, "real/snr5": 0.6, "real/speaker": 0.5294, "synthetic_unseen/cheapmic": 0.3, "synthetic_unseen/clean": 0.3333, "synthetic_unseen/reverb": 0.18, "synthetic_unseen/snr-5": 0.1, "synthetic_unseen/snr0": 0.1267, "synthetic_unseen/snr10": 0.2133, "synthetic_unseen/snr20": 0.2067, "synthetic_unseen/snr5": 0.1867, "synthetic_unseen/speaker": 0.2133}

Recall by corpus: {"audioset": 0.7037, "fsd50k": 0.3994, "synth": 0.2067}

FPR by negative role: {"background": 0.006, "general_negative": 0.0027, "hard_negative": 0.0226, "knock": 0.0}

Worst negative classes (FPR): {"Tubular bells": 0.098, "Marimba, xylophone": 0.077, "Alarm clock": 0.077, "Chime": 0.071, "Shout": 0.067, "Wind chime": 0.064, "Fire": 0.062, "Ringtone": 0.06, "Door": 0.059, "Engine": 0.059, "Yell": 0.056, "Accordion": 0.056}

## Stream

Post-processing tuned on stream: **val_long** (12.0 h)

Val-chosen post-processing: {"k": 1, "thr": 0.9976591892413936, "recall": 0.4122137404580153, "recall_all": 0.35135135135135137, "recall_real": 0.4122137404580153, "recall_synth": 0.2890625, "fa": 11, "fa_per_h": 0.9166666666666666, "lat_median": 1.1893636248787516, "lat_p90": 3.9187545195018174, "n_events": 259}

Headline: recall over real-source events (fsd_verified+strong). Test all-events recall 0.245, real 0.440, synthetic 0.067.

Test (24.0 h, 518 events): headline recall 0.440, FA/h 1.58 (38 FAs), latency median 1.25s p90 3.68s

Recall by SNR: {"[-5,0)": {"n": 109, "recall": 0.13761467889908258}, "[0,5)": {"n": 101, "recall": 0.18811881188118812}, "[5,10)": {"n": 94, "recall": 0.2872340425531915}, "[10,15)": {"n": 91, "recall": 0.26373626373626374}, "[15,20)": {"n": 123, "recall": 0.34146341463414637}}

Recall by source: {"real": 0.4395, "synthetic_unseen": 0.0667}

Recall by condition: {"cheapmic": 0.2222, "plain": 0.2406, "reverb": 0.2815, "speaker": 0.2222}

Recall 95% CI of all events [0.188, 0.303]; synthetic events [0.029, 0.109]

Headline recall 95% CI (bootstrap by positive source, 80 sources): [0.348, 0.528]; FA/h exact Poisson 95% CI: [1.12, 2.17]

ORACLE (diagnostic only, best recall on the test curve at FA/h <= x): {"0.5": 0.27419354838709675, "1": 0.375, "2": 0.4475806451612903}

Recall by label_quality: {"fsd_verified": {"recall": 0.3421, "n_events": 114, "n_sources": 34}, "strong": {"recall": 0.5224, "n_events": 134, "n_sources": 46}, "synthetic": {"recall": 0.0667, "n_events": 270, "n_sources": 132}}

Distractor trigger rate (fraction of distractors with a detection inside; knock = stream knock FPR): {"hard_negative": {"n": 1351, "trigger_rate": 0.009622501850481125}, "knock": {"n": 80, "trigger_rate": 0.0125}}

FA attribution (inside hard_negative / knock distractor, or none): {"none": 24, "hard_negative": 14}

FA by scene kind: {"tonal_music": 10, "babble": 8, "quiet": 8, "household": 6, "speech": 3, "crowd_music": 2, "music": 1}  scene hours: {"babble": 4.37, "crowd_music": 2.63, "household": 3.55, "music": 4.78, "quiet": 2.24, "speech": 2.59, "tonal_music": 3.84}

![curve](recall_vs_fa.png)
# sed_fpasst_zs_w10
date 2026-12-13, commit d696567

## Clip level (test; threshold = FPR 1% on val negatives)

| negatives | n_pos | n_neg | AUPRC | prevalence | AUROC | recall@FPR1% |
|--|--|--|--|--|--|--|
| hard | 2115 | 2719 | 0.852 | 0.438 | 0.854 | 0.310 |
| all | 2115 | 6219 | 0.830 | 0.254 | 0.913 | 0.419 |

95% CI (bootstrap by positive source clip; negatives by item): AUPRC(hard) [0.828, 0.876], recall@FPR1%(hard) [0.235, 0.400], recall@val-thr [0.288, 0.382], recall@snr0 [0.206, 0.323]

Knock FPR at val threshold: {"n": 156, "fpr": 0.0, "n_fa": 0} (knocks excluded from negative metrics: False)

Recall by label_quality: {"fsd_verified": {"recall": 0.3994, "n_sources": 37}, "strong": {"recall": 0.6713, "n_sources": 48}, "synthetic": {"recall": 0.2067, "n_sources": 150}}

Recall by label_quality/condition: {"fsd_verified/cheapmic": 0.4054, "fsd_verified/clean": 0.4595, "fsd_verified/reverb": 0.4054, "fsd_verified/snr-5": 0.3243, "fsd_verified/snr0": 0.3514, "fsd_verified/snr10": 0.4324, "fsd_verified/snr20": 0.4595, "fsd_verified/snr5": 0.3784, "fsd_verified/speaker": 0.3784, "strong/cheapmic": 0.6667, "strong/clean": 0.8333, "strong/reverb": 0.6667, "strong/snr-5": 0.4583, "strong/snr0": 0.625, "strong/snr10": 0.7083, "strong/snr20": 0.7708, "strong/snr5": 0.625, "strong/speaker": 0.6875, "synthetic/cheapmic": 0.22, "synthetic/clean": 0.18, "synthetic/reverb": 0.2667, "synthetic/snr-5": 0.0867, "synthetic/snr0": 0.1333, "synthetic/snr10": 0.22, "synthetic/snr20": 0.2467, "synthetic/snr5": 0.1933, "synthetic/speaker": 0.3133}

Recall by condition: {"cheapmic": 0.3404, "clean": 0.3574, "reverb": 0.3702, "snr-5": 0.2, "snr0": 0.2681, "snr10": 0.3532, "snr20": 0.3872, "snr5": 0.3106, "speaker": 0.4}

Recall by source: {"real": 0.5529, "synthetic_unseen": 0.2067}

Recall by source/condition: {"real/cheapmic": 0.5529, "real/clean": 0.6706, "real/reverb": 0.5529, "real/snr-5": 0.4, "real/snr0": 0.5059, "real/snr10": 0.5882, "real/snr20": 0.6353, "real/snr5": 0.5176, "real/speaker": 0.5529, "synthetic_unseen/cheapmic": 0.22, "synthetic_unseen/clean": 0.18, "synthetic_unseen/reverb": 0.2667, "synthetic_unseen/snr-5": 0.0867, "synthetic_unseen/snr0": 0.1333, "synthetic_unseen/snr10": 0.22, "synthetic_unseen/snr20": 0.2467, "synthetic_unseen/snr5": 0.1933, "synthetic_unseen/speaker": 0.3133}

Recall by corpus: {"audioset": 0.6713, "fsd50k": 0.3994, "synth": 0.2067}

FPR by negative role: {"background": 0.002, "general_negative": 0.001, "hard_negative": 0.0113, "knock": 0.0}

Worst negative classes (FPR): {"Glockenspiel": 0.075, "Shout": 0.067, "Fire": 0.062, "Acoustic_guitar": 0.059, "Yell": 0.056, "Tick": 0.045, "Wind chime": 0.043, "Alarm clock": 0.038, "Marimba_and_xylophone": 0.038, "Female_speech_and_woman_speaking": 0.025, "Alarm": 0.025, "Telephone bell ringing": 0.024}

## Stream

Post-processing tuned on stream: **val_long** (12.0 h)

Val-chosen post-processing: {"k": 1, "thr": 0.3095746237667102, "recall": 0.1984732824427481, "recall_all": 0.15057915057915058, "recall_real": 0.1984732824427481, "recall_synth": 0.1015625, "fa": 10, "fa_per_h": 0.8333333333333334, "lat_median": 1.3621307939174585, "lat_p90": 3.7051866796711734, "n_events": 259}

Headline: recall over real-source events (fsd_verified+strong). Test all-events recall 0.158, real 0.254, synthetic 0.070.

Test (24.0 h, 518 events): headline recall 0.254, FA/h 0.62 (15 FAs), latency median 1.38s p90 2.92s

Recall by SNR: {"[-5,0)": {"n": 109, "recall": 0.06422018348623854}, "[0,5)": {"n": 101, "recall": 0.0594059405940594}, "[5,10)": {"n": 94, "recall": 0.14893617021276595}, "[10,15)": {"n": 91, "recall": 0.21978021978021978}, "[15,20)": {"n": 123, "recall": 0.2845528455284553}}

Recall by source: {"real": 0.254, "synthetic_unseen": 0.0704}

Recall by condition: {"cheapmic": 0.125, "plain": 0.1226, "reverb": 0.2519, "speaker": 0.1313}

Recall 95% CI of all events [0.119, 0.200]; synthetic events [0.041, 0.103]

Headline recall 95% CI (bootstrap by positive source, 80 sources): [0.183, 0.326]; FA/h exact Poisson 95% CI: [0.35, 1.03]

ORACLE (diagnostic only, best recall on the test curve at FA/h <= x): {"0.5": 0.2540322580645161, "1": 0.31048387096774194, "2": 0.4153225806451613}

Recall by label_quality: {"fsd_verified": {"recall": 0.2368, "n_events": 114, "n_sources": 34}, "strong": {"recall": 0.2687, "n_events": 134, "n_sources": 46}, "synthetic": {"recall": 0.0704, "n_events": 270, "n_sources": 132}}

Distractor trigger rate (fraction of distractors with a detection inside; knock = stream knock FPR): {"hard_negative": {"n": 1351, "trigger_rate": 0.012583271650629163}, "knock": {"n": 80, "trigger_rate": 0.0}}

FA attribution (inside hard_negative / knock distractor, or none): {"hard_negative": 9, "none": 6}

FA by scene kind: {"speech": 5, "music": 4, "tonal_music": 3, "quiet": 2, "household": 1}  scene hours: {"babble": 4.37, "crowd_music": 2.63, "household": 3.55, "music": 4.78, "quiet": 2.24, "speech": 2.59, "tonal_music": 3.84}

![curve](recall_vs_fa.png)
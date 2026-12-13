# sed_atstf_zs_w10
date 2026-12-13, commit d696567

## Clip level (test; threshold = FPR 1% on val negatives)

| negatives | n_pos | n_neg | AUPRC | prevalence | AUROC | recall@FPR1% |
|--|--|--|--|--|--|--|
| hard | 2115 | 2719 | 0.824 | 0.438 | 0.827 | 0.288 |
| all | 2115 | 6219 | 0.796 | 0.254 | 0.895 | 0.379 |

95% CI (bootstrap by positive source clip; negatives by item): AUPRC(hard) [0.796, 0.850], recall@FPR1%(hard) [0.230, 0.354], recall@val-thr [0.239, 0.340], recall@snr0 [0.181, 0.292]

Knock FPR at val threshold: {"n": 156, "fpr": 0.0, "n_fa": 0} (knocks excluded from negative metrics: False)

Recall by label_quality: {"fsd_verified": {"recall": 0.3994, "n_sources": 37}, "strong": {"recall": 0.6551, "n_sources": 48}, "synthetic": {"recall": 0.14, "n_sources": 150}}

Recall by label_quality/condition: {"fsd_verified/cheapmic": 0.4324, "fsd_verified/clean": 0.4595, "fsd_verified/reverb": 0.4324, "fsd_verified/snr-5": 0.3243, "fsd_verified/snr0": 0.3514, "fsd_verified/snr10": 0.4324, "fsd_verified/snr20": 0.4054, "fsd_verified/snr5": 0.4054, "fsd_verified/speaker": 0.3514, "strong/cheapmic": 0.6458, "strong/clean": 0.75, "strong/reverb": 0.6875, "strong/snr-5": 0.5208, "strong/snr0": 0.625, "strong/snr10": 0.6458, "strong/snr20": 0.75, "strong/snr5": 0.6667, "strong/speaker": 0.6042, "synthetic/cheapmic": 0.12, "synthetic/clean": 0.1533, "synthetic/reverb": 0.2467, "synthetic/snr-5": 0.0333, "synthetic/snr0": 0.0733, "synthetic/snr10": 0.1133, "synthetic/snr20": 0.1333, "synthetic/snr5": 0.12, "synthetic/speaker": 0.2667}

Recall by condition: {"cheapmic": 0.2766, "clean": 0.3234, "reverb": 0.366, "snr-5": 0.1787, "snr0": 0.2298, "snr10": 0.2723, "snr20": 0.3021, "snr5": 0.2766, "speaker": 0.3489}

Recall by source: {"real": 0.5438, "synthetic_unseen": 0.14}

Recall by source/condition: {"real/cheapmic": 0.5529, "real/clean": 0.6235, "real/reverb": 0.5765, "real/snr-5": 0.4353, "real/snr0": 0.5059, "real/snr10": 0.5529, "real/snr20": 0.6, "real/snr5": 0.5529, "real/speaker": 0.4941, "synthetic_unseen/cheapmic": 0.12, "synthetic_unseen/clean": 0.1533, "synthetic_unseen/reverb": 0.2467, "synthetic_unseen/snr-5": 0.0333, "synthetic_unseen/snr0": 0.0733, "synthetic_unseen/snr10": 0.1133, "synthetic_unseen/snr20": 0.1333, "synthetic_unseen/snr5": 0.12, "synthetic_unseen/speaker": 0.2667}

Recall by corpus: {"audioset": 0.6551, "fsd50k": 0.3994, "synth": 0.14}

FPR by negative role: {"background": 0.004, "general_negative": 0.001, "hard_negative": 0.0098, "knock": 0.0}

Worst negative classes (FPR): {"Shout": 0.067, "Fire": 0.062, "Harp": 0.053, "Tick": 0.045, "Church bell": 0.043, "Tubular bells": 0.039, "Alarm clock": 0.038, "Marimba_and_xylophone": 0.038, "Glockenspiel": 0.038, "Ringtone": 0.026, "Alarm": 0.025, "Marimba, xylophone": 0.019}

## Stream

Post-processing tuned on stream: **val_long** (12.0 h)

Val-chosen post-processing: {"k": 1, "thr": 0.3894807696342468, "recall": 0.2366412213740458, "recall_all": 0.13513513513513514, "recall_real": 0.2366412213740458, "recall_synth": 0.03125, "fa": 10, "fa_per_h": 0.8333333333333334, "lat_median": 1.1132490663276258, "lat_p90": 1.8313705792799742, "n_events": 259}

Headline: recall over real-source events (fsd_verified+strong). Test all-events recall 0.166, real 0.274, synthetic 0.067.

Test (24.0 h, 518 events): headline recall 0.274, FA/h 0.38 (9 FAs), latency median 1.28s p90 2.39s

Recall by SNR: {"[-5,0)": {"n": 109, "recall": 0.06422018348623854}, "[0,5)": {"n": 101, "recall": 0.0297029702970297}, "[5,10)": {"n": 94, "recall": 0.20212765957446807}, "[10,15)": {"n": 91, "recall": 0.25274725274725274}, "[15,20)": {"n": 123, "recall": 0.2764227642276423}}

Recall by source: {"real": 0.2742, "synthetic_unseen": 0.0667}

Recall by condition: {"cheapmic": 0.2083, "plain": 0.1415, "reverb": 0.2, "speaker": 0.1414}

Recall 95% CI of all events [0.126, 0.211]; synthetic events [0.030, 0.104]

Headline recall 95% CI (bootstrap by positive source, 80 sources): [0.200, 0.344]; FA/h exact Poisson 95% CI: [0.17, 0.71]

ORACLE (diagnostic only, best recall on the test curve at FA/h <= x): {"0.5": 0.28225806451612906, "1": 0.3387096774193548, "2": 0.4637096774193548}

Recall by label_quality: {"fsd_verified": {"recall": 0.2281, "n_events": 114, "n_sources": 34}, "strong": {"recall": 0.3134, "n_events": 134, "n_sources": 46}, "synthetic": {"recall": 0.0667, "n_events": 270, "n_sources": 132}}

Distractor trigger rate (fraction of distractors with a detection inside; knock = stream knock FPR): {"hard_negative": {"n": 1351, "trigger_rate": 0.008142116950407105}, "knock": {"n": 80, "trigger_rate": 0.0}}

FA attribution (inside hard_negative / knock distractor, or none): {"hard_negative": 5, "none": 4}

FA by scene kind: {"speech": 3, "quiet": 2, "babble": 1, "tonal_music": 1, "music": 1, "household": 1}  scene hours: {"babble": 4.37, "crowd_music": 2.63, "household": 3.55, "music": 4.78, "quiet": 2.24, "speech": 2.59, "tonal_music": 3.84}

![curve](recall_vs_fa.png)
# beats_w2_mlp_res_hn
date 2026-12-13, commit 2790279-dirty

## Clip level (test; threshold = FPR 1% on val negatives)

| negatives | n_pos | n_neg | AUPRC | prevalence | AUROC | recall@FPR1% |
|--|--|--|--|--|--|--|
| hard | 2115 | 2719 | 0.827 | 0.438 | 0.839 | 0.231 |
| all | 2115 | 6219 | 0.790 | 0.254 | 0.892 | 0.338 |

95% CI (bootstrap by positive source clip; negatives by item): AUPRC(hard) [0.801, 0.850], recall@FPR1%(hard) [0.184, 0.278], recall@val-thr [0.312, 0.407], recall@snr0 [0.245, 0.362]

Knock FPR at val threshold: {"n": 156, "fpr": 0.0, "n_fa": 0} (knocks excluded from negative metrics: False)

Recall by label_quality: {"fsd_verified": {"recall": 0.4174, "n_sources": 37}, "strong": {"recall": 0.6597, "n_sources": 48}, "synthetic": {"recall": 0.2526, "n_sources": 150}}

Recall by label_quality/condition: {"fsd_verified/cheapmic": 0.4865, "fsd_verified/clean": 0.5135, "fsd_verified/reverb": 0.4595, "fsd_verified/snr-5": 0.2973, "fsd_verified/snr0": 0.4054, "fsd_verified/snr10": 0.3243, "fsd_verified/snr20": 0.4324, "fsd_verified/snr5": 0.4324, "fsd_verified/speaker": 0.4054, "strong/cheapmic": 0.625, "strong/clean": 0.7292, "strong/reverb": 0.7292, "strong/snr-5": 0.4375, "strong/snr0": 0.625, "strong/snr10": 0.6667, "strong/snr20": 0.8125, "strong/snr5": 0.7083, "strong/speaker": 0.6042, "synthetic/cheapmic": 0.2867, "synthetic/clean": 0.38, "synthetic/reverb": 0.22, "synthetic/snr-5": 0.1467, "synthetic/snr0": 0.18, "synthetic/snr10": 0.2333, "synthetic/snr20": 0.2933, "synthetic/snr5": 0.2533, "synthetic/speaker": 0.28}

Recall by condition: {"cheapmic": 0.3872, "clean": 0.4723, "reverb": 0.3617, "snr-5": 0.2298, "snr0": 0.3064, "snr10": 0.3362, "snr20": 0.4213, "snr5": 0.3745, "speaker": 0.366}

Recall by source: {"real": 0.5542, "synthetic_unseen": 0.2526}

Recall by source/condition: {"real/cheapmic": 0.5647, "real/clean": 0.6353, "real/reverb": 0.6118, "real/snr-5": 0.3765, "real/snr0": 0.5294, "real/snr10": 0.5176, "real/snr20": 0.6471, "real/snr5": 0.5882, "real/speaker": 0.5176, "synthetic_unseen/cheapmic": 0.2867, "synthetic_unseen/clean": 0.38, "synthetic_unseen/reverb": 0.22, "synthetic_unseen/snr-5": 0.1467, "synthetic_unseen/snr0": 0.18, "synthetic_unseen/snr10": 0.2333, "synthetic_unseen/snr20": 0.2933, "synthetic_unseen/snr5": 0.2533, "synthetic_unseen/speaker": 0.28}

Recall by corpus: {"audioset": 0.6597, "fsd50k": 0.4174, "synth": 0.2526}

FPR by negative role: {"background": 0.002, "general_negative": 0.0027, "hard_negative": 0.0261, "knock": 0.0}

Worst negative classes (FPR): {"Marimba, xylophone": 0.135, "Glass": 0.1, "Ringtone": 0.078, "Alarm clock": 0.077, "Telephone bell ringing": 0.071, "Shout": 0.067, "Keyboard_(musical)": 0.065, "Fire": 0.062, "Chuckle_and_chortle": 0.059, "Female_singing": 0.059, "Tubular bells": 0.059, "Engine": 0.059}

## Stream

Post-processing tuned on stream: **val_long** (12.0 h)

Val-chosen post-processing: {"k": 1, "thr": 0.9603089897129008, "recall": 0.3969465648854962, "recall_all": 0.35135135135135137, "recall_real": 0.3969465648854962, "recall_synth": 0.3046875, "fa": 12, "fa_per_h": 1.0, "lat_median": 1.1893636248787516, "lat_p90": 3.80439226917224, "n_events": 259}

Headline: recall over real-source events (fsd_verified+strong). Test all-events recall 0.249, real 0.403, synthetic 0.107.

Test (24.0 h, 518 events): headline recall 0.403, FA/h 1.83 (44 FAs), latency median 1.14s p90 3.71s

Recall by SNR: {"[-5,0)": {"n": 109, "recall": 0.11926605504587157}, "[0,5)": {"n": 101, "recall": 0.21782178217821782}, "[5,10)": {"n": 94, "recall": 0.2127659574468085}, "[10,15)": {"n": 91, "recall": 0.3076923076923077}, "[15,20)": {"n": 123, "recall": 0.37398373983739835}}

Recall by source: {"real": 0.4032, "synthetic_unseen": 0.1074}

Recall by condition: {"cheapmic": 0.25, "plain": 0.2547, "reverb": 0.2741, "speaker": 0.202}

Recall 95% CI of all events [0.196, 0.305]; synthetic events [0.069, 0.147]

Headline recall 95% CI (bootstrap by positive source, 80 sources): [0.312, 0.494]; FA/h exact Poisson 95% CI: [1.33, 2.46]

ORACLE (diagnostic only, best recall on the test curve at FA/h <= x): {"0.5": 0.24596774193548387, "1": 0.3588709677419355, "2": 0.40725806451612906}

Recall by label_quality: {"fsd_verified": {"recall": 0.3333, "n_events": 114, "n_sources": 34}, "strong": {"recall": 0.4627, "n_events": 134, "n_sources": 46}, "synthetic": {"recall": 0.1074, "n_events": 270, "n_sources": 132}}

Distractor trigger rate (fraction of distractors with a detection inside; knock = stream knock FPR): {"hard_negative": {"n": 1351, "trigger_rate": 0.010362694300518135}, "knock": {"n": 80, "trigger_rate": 0.0125}}

FA attribution (inside hard_negative / knock distractor, or none): {"none": 32, "hard_negative": 12}

FA by scene kind: {"household": 13, "tonal_music": 12, "quiet": 7, "babble": 6, "speech": 4, "crowd_music": 1, "music": 1}  scene hours: {"babble": 4.37, "crowd_music": 2.63, "household": 3.55, "music": 4.78, "quiet": 2.24, "speech": 2.59, "tonal_music": 3.84}

![curve](recall_vs_fa.png)
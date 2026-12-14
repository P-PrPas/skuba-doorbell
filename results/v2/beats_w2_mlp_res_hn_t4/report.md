# beats_w2_mlp_res_hn
date 2026-12-14, commit d582bac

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

Post-processing tuned on stream: **val_union** (36.0 h)

Val-chosen post-processing: {"k": 1, "thr": 0.9705019138922201, "recall": 0.2663316582914573, "recall_all": 0.2538265306122449, "recall_real": 0.2663316582914573, "recall_synth": 0.24093264248704663, "fa": 34, "fa_per_h": 0.9444444444444444, "lat_median": 1.2650375664670719, "lat_p90": 3.691854494395377, "n_events": 784}

Headline: recall over real-source events (fsd_verified+strong). Test all-events recall 0.207, real 0.347, synthetic 0.078.

Test (24.0 h, 518 events): headline recall 0.347, FA/h 0.92 (22 FAs), latency median 1.23s p90 4.67s

Recall by SNR: {"[-5,0)": {"n": 109, "recall": 0.10091743119266056}, "[0,5)": {"n": 101, "recall": 0.16831683168316833}, "[5,10)": {"n": 94, "recall": 0.1702127659574468}, "[10,15)": {"n": 91, "recall": 0.24175824175824176}, "[15,20)": {"n": 123, "recall": 0.3333333333333333}}

Recall by source: {"real": 0.3468, "synthetic_unseen": 0.0778}

Recall by condition: {"cheapmic": 0.1667, "plain": 0.2123, "reverb": 0.237, "speaker": 0.1818}

Recall 95% CI of all events [0.158, 0.257]; synthetic events [0.046, 0.111]

Headline recall 95% CI (bootstrap by positive source, 80 sources): [0.263, 0.432]; FA/h exact Poisson 95% CI: [0.57, 1.39]

ORACLE (diagnostic only, best recall on the test curve at FA/h <= x): {"0.5": 0.24596774193548387, "1": 0.3588709677419355, "2": 0.40725806451612906}

NEAR-ARENA diagnostic (not for selection): real-event recall at SNR>=5 dB 0.416 (n=149, CI 0.31-0.52); FA/h excluding tonal_music+crowd_music scenes 0.86 (15 FAs / 17.5 h)

Recall by label_quality: {"fsd_verified": {"recall": 0.3158, "n_events": 114, "n_sources": 34}, "strong": {"recall": 0.3731, "n_events": 134, "n_sources": 46}, "synthetic": {"recall": 0.0778, "n_events": 270, "n_sources": 132}}

Distractor trigger rate (fraction of distractors with a detection inside; knock = stream knock FPR): {"hard_negative": {"n": 1351, "trigger_rate": 0.008882309400444115}, "knock": {"n": 80, "trigger_rate": 0.0}}

FA attribution (inside hard_negative / knock distractor, or none): {"hard_negative": 12, "none": 10}

FA by scene kind: {"tonal_music": 6, "household": 4, "quiet": 3, "babble": 3, "speech": 3, "music": 2, "crowd_music": 1}  scene hours: {"babble": 4.37, "crowd_music": 2.63, "household": 3.55, "music": 4.78, "quiet": 2.24, "speech": 2.59, "tonal_music": 3.84}

![curve](recall_vs_fa.png)
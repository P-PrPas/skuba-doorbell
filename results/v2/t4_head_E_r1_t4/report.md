# t4_head_E_r1
date 2026-12-14, commit c2e7175

## Clip level (test; threshold = FPR 1% on val negatives)

| negatives | n_pos | n_neg | AUPRC | prevalence | AUROC | recall@FPR1% |
|--|--|--|--|--|--|--|
| hard | 2115 | 2719 | 0.767 | 0.438 | 0.765 | 0.242 |
| all | 2115 | 6219 | 0.721 | 0.254 | 0.842 | 0.290 |

95% CI (bootstrap by positive source clip; negatives by item): AUPRC(hard) [0.734, 0.795], recall@FPR1%(hard) [0.183, 0.289], recall@val-thr [0.196, 0.286], recall@snr0 [0.174, 0.281]

Knock FPR at val threshold: {"n": 156, "fpr": 0.0, "n_fa": 0} (knocks excluded from negative metrics: False)

Recall by label_quality: {"fsd_verified": {"recall": 0.3303, "n_sources": 37}, "strong": {"recall": 0.6343, "n_sources": 48}, "synthetic": {"recall": 0.0963, "n_sources": 150}}

Recall by label_quality/condition: {"fsd_verified/cheapmic": 0.3514, "fsd_verified/clean": 0.3514, "fsd_verified/reverb": 0.3784, "fsd_verified/snr-5": 0.2432, "fsd_verified/snr0": 0.3243, "fsd_verified/snr10": 0.3514, "fsd_verified/snr20": 0.3784, "fsd_verified/snr5": 0.3243, "fsd_verified/speaker": 0.2703, "strong/cheapmic": 0.6667, "strong/clean": 0.7917, "strong/reverb": 0.6667, "strong/snr-5": 0.4583, "strong/snr0": 0.5833, "strong/snr10": 0.7083, "strong/snr20": 0.7083, "strong/snr5": 0.625, "strong/speaker": 0.5, "synthetic/cheapmic": 0.1533, "synthetic/clean": 0.08, "synthetic/reverb": 0.0867, "synthetic/snr-5": 0.0467, "synthetic/snr0": 0.0933, "synthetic/snr10": 0.1, "synthetic/snr20": 0.0933, "synthetic/snr5": 0.1133, "synthetic/speaker": 0.1}

Recall by condition: {"cheapmic": 0.2894, "clean": 0.2681, "reverb": 0.2511, "snr-5": 0.1617, "snr0": 0.2298, "snr10": 0.2638, "snr20": 0.2638, "snr5": 0.2511, "speaker": 0.2085}

Recall by source: {"real": 0.502, "synthetic_unseen": 0.0963}

Recall by source/condition: {"real/cheapmic": 0.5294, "real/clean": 0.6, "real/reverb": 0.5412, "real/snr-5": 0.3647, "real/snr0": 0.4706, "real/snr10": 0.5529, "real/snr20": 0.5647, "real/snr5": 0.4941, "real/speaker": 0.4, "synthetic_unseen/cheapmic": 0.1533, "synthetic_unseen/clean": 0.08, "synthetic_unseen/reverb": 0.0867, "synthetic_unseen/snr-5": 0.0467, "synthetic_unseen/snr0": 0.0933, "synthetic_unseen/snr10": 0.1, "synthetic_unseen/snr20": 0.0933, "synthetic_unseen/snr5": 0.1133, "synthetic_unseen/speaker": 0.1}

Recall by corpus: {"audioset": 0.6343, "fsd50k": 0.3303, "synth": 0.0963}

FPR by negative role: {"background": 0.002, "general_negative": 0.0017, "hard_negative": 0.0109, "knock": 0.0}

Worst negative classes (FPR): {"Accordion": 0.111, "Piano": 0.059, "Alarm clock": 0.058, "Yell": 0.056, "Gong": 0.043, "Tubular bells": 0.039, "Marimba, xylophone": 0.038, "Keyboard_(musical)": 0.032, "Chatter": 0.031, "Alarm": 0.025, "Church bell": 0.022, "Microwave_oven": 0.019}

## Stream

Post-processing tuned on stream: **val_union** (36.0 h)

Val-chosen post-processing: {"k": 1, "thr": 0.5693213811272136, "recall": 0.32663316582914576, "recall_all": 0.3520408163265306, "recall_real": 0.32663316582914576, "recall_synth": 0.37823834196891193, "fa": 33, "fa_per_h": 0.9166666666666666, "lat_median": 1.3341760067651194, "lat_p90": 3.2311453633883502, "n_events": 784}

Headline: recall over real-source events (fsd_verified+strong). Test all-events recall 0.208, real 0.371, synthetic 0.059.

Test (24.0 h, 518 events): headline recall 0.371, FA/h 0.38 (9 FAs), latency median 1.39s p90 4.44s

Recall by SNR: {"[-5,0)": {"n": 109, "recall": 0.06422018348623854}, "[0,5)": {"n": 101, "recall": 0.16831683168316833}, "[5,10)": {"n": 94, "recall": 0.26595744680851063}, "[10,15)": {"n": 91, "recall": 0.2087912087912088}, "[15,20)": {"n": 123, "recall": 0.3252032520325203}}

Recall by source: {"real": 0.371, "synthetic_unseen": 0.0593}

Recall by condition: {"cheapmic": 0.2361, "plain": 0.1981, "reverb": 0.2296, "speaker": 0.1818}

Recall 95% CI of all events [0.154, 0.264]; synthetic events [0.024, 0.104]

Headline recall 95% CI (bootstrap by positive source, 80 sources): [0.282, 0.456]; FA/h exact Poisson 95% CI: [0.17, 0.71]

ORACLE (diagnostic only, best recall on the test curve at FA/h <= x): {"0.5": 0.38306451612903225, "1": 0.4435483870967742, "2": 0.4798387096774194}

NEAR-ARENA diagnostic (not for selection): real-event recall at SNR>=5 dB 0.463 (n=149, CI 0.35-0.58); FA/h excluding tonal_music+crowd_music scenes 0.29 (5 FAs / 17.5 h)

Recall by label_quality: {"fsd_verified": {"recall": 0.2719, "n_events": 114, "n_sources": 34}, "strong": {"recall": 0.4552, "n_events": 134, "n_sources": 46}, "synthetic": {"recall": 0.0593, "n_events": 270, "n_sources": 132}}

Distractor trigger rate (fraction of distractors with a detection inside; knock = stream knock FPR): {"hard_negative": {"n": 1351, "trigger_rate": 0.005921539600296077}, "knock": {"n": 80, "trigger_rate": 0.0125}}

FA attribution (inside hard_negative / knock distractor, or none): {"hard_negative": 5, "none": 4}

FA by scene kind: {"babble": 4, "tonal_music": 3, "speech": 1, "crowd_music": 1}  scene hours: {"babble": 4.37, "crowd_music": 2.63, "household": 3.55, "music": 4.78, "quiet": 2.24, "speech": 2.59, "tonal_music": 3.84}

![curve](recall_vs_fa.png)
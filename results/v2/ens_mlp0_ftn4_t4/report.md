# ens_mlp0_ftn4
date 2026-12-14, commit d582bac

## Clip level (test; threshold = FPR 1% on val negatives)

| negatives | n_pos | n_neg | AUPRC | prevalence | AUROC | recall@FPR1% |
|--|--|--|--|--|--|--|
| hard | 2115 | 2719 | 0.846 | 0.438 | 0.854 | 0.272 |
| all | 2115 | 6219 | 0.820 | 0.254 | 0.911 | 0.356 |

95% CI (bootstrap by positive source clip; negatives by item): AUPRC(hard) [0.821, 0.868], recall@FPR1%(hard) [0.218, 0.329], recall@val-thr [0.262, 0.356], recall@snr0 [0.213, 0.323]

Knock FPR at val threshold: {"n": 156, "fpr": 0.0, "n_fa": 0} (knocks excluded from negative metrics: False)

Recall by label_quality: {"fsd_verified": {"recall": 0.4054, "n_sources": 37}, "strong": {"recall": 0.6852, "n_sources": 48}, "synthetic": {"recall": 0.1659, "n_sources": 150}}

Recall by label_quality/condition: {"fsd_verified/cheapmic": 0.4054, "fsd_verified/clean": 0.4324, "fsd_verified/reverb": 0.4595, "fsd_verified/snr-5": 0.3243, "fsd_verified/snr0": 0.3784, "fsd_verified/snr10": 0.4054, "fsd_verified/snr20": 0.4324, "fsd_verified/snr5": 0.4054, "fsd_verified/speaker": 0.4054, "strong/cheapmic": 0.7292, "strong/clean": 0.7917, "strong/reverb": 0.7083, "strong/snr-5": 0.5208, "strong/snr0": 0.6458, "strong/snr10": 0.7083, "strong/snr20": 0.75, "strong/snr5": 0.7083, "strong/speaker": 0.6042, "synthetic/cheapmic": 0.22, "synthetic/clean": 0.2667, "synthetic/reverb": 0.1333, "synthetic/snr-5": 0.0867, "synthetic/snr0": 0.1267, "synthetic/snr10": 0.1533, "synthetic/snr20": 0.1467, "synthetic/snr5": 0.1667, "synthetic/speaker": 0.1933}

Recall by condition: {"cheapmic": 0.3532, "clean": 0.4, "reverb": 0.3021, "snr-5": 0.2128, "snr0": 0.2723, "snr10": 0.3064, "snr20": 0.3149, "snr5": 0.3149, "speaker": 0.3106}

Recall by source: {"real": 0.5634, "synthetic_unseen": 0.1659}

Recall by source/condition: {"real/cheapmic": 0.5882, "real/clean": 0.6353, "real/reverb": 0.6, "real/snr-5": 0.4353, "real/snr0": 0.5294, "real/snr10": 0.5765, "real/snr20": 0.6118, "real/snr5": 0.5765, "real/speaker": 0.5176, "synthetic_unseen/cheapmic": 0.22, "synthetic_unseen/clean": 0.2667, "synthetic_unseen/reverb": 0.1333, "synthetic_unseen/snr-5": 0.0867, "synthetic_unseen/snr0": 0.1267, "synthetic_unseen/snr10": 0.1533, "synthetic_unseen/snr20": 0.1467, "synthetic_unseen/snr5": 0.1667, "synthetic_unseen/speaker": 0.1933}

Recall by corpus: {"audioset": 0.6852, "fsd50k": 0.4054, "synth": 0.1659}

FPR by negative role: {"background": 0.004, "general_negative": 0.0023, "hard_negative": 0.0152, "knock": 0.0}

Worst negative classes (FPR): {"Tubular bells": 0.098, "Chime": 0.071, "Shout": 0.067, "Keyboard_(musical)": 0.065, "Fire": 0.062, "Door": 0.059, "Alarm clock": 0.058, "Accordion": 0.056, "Yell": 0.056, "Trumpet": 0.053, "Telephone bell ringing": 0.048, "Chatter": 0.047}

## Stream

Post-processing tuned on stream: **val_union** (36.0 h)

Val-chosen post-processing: {"k": 1, "thr": 0.9906373364461891, "recall": 0.38190954773869346, "recall_all": 0.35714285714285715, "recall_real": 0.38190954773869346, "recall_synth": 0.3316062176165803, "fa": 35, "fa_per_h": 0.9722222222222222, "lat_median": 1.270984990022498, "lat_p90": 3.004746604381398, "n_events": 784}

Headline: recall over real-source events (fsd_verified+strong). Test all-events recall 0.266, real 0.464, synthetic 0.085.

Test (24.0 h, 518 events): headline recall 0.464, FA/h 1.54 (37 FAs), latency median 1.09s p90 3.11s

Recall by SNR: {"[-5,0)": {"n": 109, "recall": 0.1651376146788991}, "[0,5)": {"n": 101, "recall": 0.18811881188118812}, "[5,10)": {"n": 94, "recall": 0.2978723404255319}, "[10,15)": {"n": 91, "recall": 0.31868131868131866}, "[15,20)": {"n": 123, "recall": 0.35772357723577236}}

Recall by source: {"real": 0.4637, "synthetic_unseen": 0.0852}

Recall by condition: {"cheapmic": 0.2639, "plain": 0.25, "reverb": 0.2889, "speaker": 0.2727}

Recall 95% CI of all events [0.208, 0.331]; synthetic events [0.040, 0.140]

Headline recall 95% CI (bootstrap by positive source, 80 sources): [0.366, 0.556]; FA/h exact Poisson 95% CI: [1.09, 2.12]

ORACLE (diagnostic only, best recall on the test curve at FA/h <= x): {"0.5": 0.3709677419354839, "1": 0.43548387096774194, "2": 0.47580645161290325}

NEAR-ARENA diagnostic (not for selection): real-event recall at SNR>=5 dB 0.550 (n=149, CI 0.43-0.67); FA/h excluding tonal_music+crowd_music scenes 1.43 (25 FAs / 17.5 h)

Recall by label_quality: {"fsd_verified": {"recall": 0.3684, "n_events": 114, "n_sources": 34}, "strong": {"recall": 0.5448, "n_events": 134, "n_sources": 46}, "synthetic": {"recall": 0.0852, "n_events": 270, "n_sources": 132}}

Distractor trigger rate (fraction of distractors with a detection inside; knock = stream knock FPR): {"hard_negative": {"n": 1351, "trigger_rate": 0.012583271650629163}, "knock": {"n": 80, "trigger_rate": 0.0125}}

FA attribution (inside hard_negative / knock distractor, or none): {"none": 20, "hard_negative": 17}

FA by scene kind: {"tonal_music": 11, "babble": 8, "household": 7, "quiet": 7, "speech": 3, "crowd_music": 1}  scene hours: {"babble": 4.37, "crowd_music": 2.63, "household": 3.55, "music": 4.78, "quiet": 2.24, "speech": 2.59, "tonal_music": 3.84}

![curve](recall_vs_fa.png)
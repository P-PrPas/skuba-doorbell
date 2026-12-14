# t4_sed_n4m1
date 2026-12-14, commit d582bac

## Clip level (test; threshold = FPR 1% on val negatives)

| negatives | n_pos | n_neg | AUPRC | prevalence | AUROC | recall@FPR1% |
|--|--|--|--|--|--|--|
| hard | 2115 | 2719 | 0.852 | 0.438 | 0.869 | 0.294 |
| all | 2115 | 6219 | 0.803 | 0.254 | 0.905 | 0.365 |

95% CI (bootstrap by positive source clip; negatives by item): AUPRC(hard) [0.830, 0.873], recall@FPR1%(hard) [0.240, 0.353], recall@val-thr [0.268, 0.363], recall@snr0 [0.251, 0.370]

Knock FPR at val threshold: {"n": 156, "fpr": 0.0, "n_fa": 0} (knocks excluded from negative metrics: False)

Recall by label_quality: {"fsd_verified": {"recall": 0.4114, "n_sources": 37}, "strong": {"recall": 0.7199, "n_sources": 48}, "synthetic": {"recall": 0.1585, "n_sources": 150}}

Recall by label_quality/condition: {"fsd_verified/cheapmic": 0.4324, "fsd_verified/clean": 0.4595, "fsd_verified/reverb": 0.4595, "fsd_verified/snr-5": 0.4054, "fsd_verified/snr0": 0.4324, "fsd_verified/snr10": 0.3784, "fsd_verified/snr20": 0.3784, "fsd_verified/snr5": 0.4324, "fsd_verified/speaker": 0.3243, "strong/cheapmic": 0.7292, "strong/clean": 0.8542, "strong/reverb": 0.6875, "strong/snr-5": 0.625, "strong/snr0": 0.6458, "strong/snr10": 0.8125, "strong/snr20": 0.7708, "strong/snr5": 0.7083, "strong/speaker": 0.6458, "synthetic/cheapmic": 0.2067, "synthetic/clean": 0.0733, "synthetic/reverb": 0.14, "synthetic/snr-5": 0.1467, "synthetic/snr0": 0.1667, "synthetic/snr10": 0.1733, "synthetic/snr20": 0.14, "synthetic/snr5": 0.16, "synthetic/speaker": 0.22}

Recall by condition: {"cheapmic": 0.3489, "clean": 0.2936, "reverb": 0.3021, "snr-5": 0.2851, "snr0": 0.3064, "snr10": 0.3362, "snr20": 0.3064, "snr5": 0.3149, "speaker": 0.3234}

Recall by source: {"real": 0.5856, "synthetic_unseen": 0.1585}

Recall by source/condition: {"real/cheapmic": 0.6, "real/clean": 0.6824, "real/reverb": 0.5882, "real/snr-5": 0.5294, "real/snr0": 0.5529, "real/snr10": 0.6235, "real/snr20": 0.6, "real/snr5": 0.5882, "real/speaker": 0.5059, "synthetic_unseen/cheapmic": 0.2067, "synthetic_unseen/clean": 0.0733, "synthetic_unseen/reverb": 0.14, "synthetic_unseen/snr-5": 0.1467, "synthetic_unseen/snr0": 0.1667, "synthetic_unseen/snr10": 0.1733, "synthetic_unseen/snr20": 0.14, "synthetic_unseen/snr5": 0.16, "synthetic_unseen/speaker": 0.22}

Recall by corpus: {"audioset": 0.7199, "fsd50k": 0.4114, "synth": 0.1585}

FPR by negative role: {"background": 0.002, "general_negative": 0.0023, "hard_negative": 0.0144, "knock": 0.0}

Worst negative classes (FPR): {"Glass": 0.1, "Marimba_and_xylophone": 0.077, "Female_speech_and_woman_speaking": 0.075, "Door": 0.059, "Tubular bells": 0.059, "Piano": 0.059, "Bowed_string_instrument": 0.059, "Acoustic_guitar": 0.059, "Trumpet": 0.053, "Tick": 0.045, "Alarm": 0.041, "Ding": 0.037}

## Stream

Post-processing tuned on stream: **val_union** (36.0 h)

Val-chosen post-processing: {"k": 1, "thr": 0.845158576965332, "recall": 0.27638190954773867, "recall_all": 0.24107142857142858, "recall_real": 0.27638190954773867, "recall_synth": 0.20466321243523317, "fa": 36, "fa_per_h": 1.0, "lat_median": 1.355702878383454, "lat_p90": 2.7468779330027253, "n_events": 784}

Headline: recall over real-source events (fsd_verified+strong). Test all-events recall 0.230, real 0.411, synthetic 0.063.

Test (24.0 h, 518 events): headline recall 0.411, FA/h 0.75 (18 FAs), latency median 1.27s p90 2.10s

Recall by SNR: {"[-5,0)": {"n": 109, "recall": 0.1559633027522936}, "[0,5)": {"n": 101, "recall": 0.1485148514851485}, "[5,10)": {"n": 94, "recall": 0.2553191489361702}, "[10,15)": {"n": 91, "recall": 0.3076923076923077}, "[15,20)": {"n": 123, "recall": 0.2845528455284553}}

Recall by source: {"real": 0.4113, "synthetic_unseen": 0.063}

Recall by condition: {"cheapmic": 0.2222, "plain": 0.2217, "reverb": 0.2519, "speaker": 0.2222}

Recall 95% CI of all events [0.175, 0.286]; synthetic events [0.035, 0.095]

Headline recall 95% CI (bootstrap by positive source, 80 sources): [0.317, 0.504]; FA/h exact Poisson 95% CI: [0.44, 1.19]

ORACLE (diagnostic only, best recall on the test curve at FA/h <= x): {"0.5": 0.3387096774193548, "1": 0.4475806451612903, "2": 0.5}

NEAR-ARENA diagnostic (not for selection): real-event recall at SNR>=5 dB 0.490 (n=149, CI 0.38-0.60); FA/h excluding tonal_music+crowd_music scenes 0.91 (16 FAs / 17.5 h)

Recall by label_quality: {"fsd_verified": {"recall": 0.3246, "n_events": 114, "n_sources": 34}, "strong": {"recall": 0.4851, "n_events": 134, "n_sources": 46}, "synthetic": {"recall": 0.063, "n_events": 270, "n_sources": 132}}

Distractor trigger rate (fraction of distractors with a detection inside; knock = stream knock FPR): {"hard_negative": {"n": 1351, "trigger_rate": 0.013323464100666173}, "knock": {"n": 80, "trigger_rate": 0.0}}

FA attribution (inside hard_negative / knock distractor, or none): {"hard_negative": 17, "none": 1}

FA by scene kind: {"babble": 6, "speech": 5, "music": 4, "crowd_music": 1, "tonal_music": 1, "household": 1}  scene hours: {"babble": 4.37, "crowd_music": 2.63, "household": 3.55, "music": 4.78, "quiet": 2.24, "speech": 2.59, "tonal_music": 3.84}

![curve](recall_vs_fa.png)
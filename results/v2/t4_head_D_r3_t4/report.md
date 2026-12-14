# t4_head_D_r3
date 2026-12-14, commit d582bac

## Clip level (test; threshold = FPR 1% on val negatives)

| negatives | n_pos | n_neg | AUPRC | prevalence | AUROC | recall@FPR1% |
|--|--|--|--|--|--|--|
| hard | 2115 | 2719 | 0.775 | 0.438 | 0.771 | 0.239 |
| all | 2115 | 6219 | 0.730 | 0.254 | 0.845 | 0.289 |

95% CI (bootstrap by positive source clip; negatives by item): AUPRC(hard) [0.745, 0.803], recall@FPR1%(hard) [0.179, 0.288], recall@val-thr [0.223, 0.316], recall@snr0 [0.185, 0.289]

Knock FPR at val threshold: {"n": 156, "fpr": 0.0, "n_fa": 0} (knocks excluded from negative metrics: False)

Recall by label_quality: {"fsd_verified": {"recall": 0.4114, "n_sources": 37}, "strong": {"recall": 0.6921, "n_sources": 48}, "synthetic": {"recall": 0.0993, "n_sources": 150}}

Recall by label_quality/condition: {"fsd_verified/cheapmic": 0.4324, "fsd_verified/clean": 0.4324, "fsd_verified/reverb": 0.4595, "fsd_verified/snr-5": 0.2973, "fsd_verified/snr0": 0.3784, "fsd_verified/snr10": 0.4324, "fsd_verified/snr20": 0.4865, "fsd_verified/snr5": 0.4054, "fsd_verified/speaker": 0.3784, "strong/cheapmic": 0.7083, "strong/clean": 0.8542, "strong/reverb": 0.7083, "strong/snr-5": 0.5417, "strong/snr0": 0.6042, "strong/snr10": 0.75, "strong/snr20": 0.7917, "strong/snr5": 0.7083, "strong/speaker": 0.5625, "synthetic/cheapmic": 0.1467, "synthetic/clean": 0.06, "synthetic/reverb": 0.1267, "synthetic/snr-5": 0.06, "synthetic/snr0": 0.0933, "synthetic/snr10": 0.0933, "synthetic/snr20": 0.0933, "synthetic/snr5": 0.1, "synthetic/speaker": 0.12}

Recall by condition: {"cheapmic": 0.3064, "clean": 0.2809, "reverb": 0.2979, "snr-5": 0.1957, "snr0": 0.2426, "snr10": 0.2809, "snr20": 0.2979, "snr5": 0.2723, "speaker": 0.2511}

Recall by source: {"real": 0.5699, "synthetic_unseen": 0.0993}

Recall by source/condition: {"real/cheapmic": 0.5882, "real/clean": 0.6706, "real/reverb": 0.6, "real/snr-5": 0.4353, "real/snr0": 0.5059, "real/snr10": 0.6118, "real/snr20": 0.6588, "real/snr5": 0.5765, "real/speaker": 0.4824, "synthetic_unseen/cheapmic": 0.1467, "synthetic_unseen/clean": 0.06, "synthetic_unseen/reverb": 0.1267, "synthetic_unseen/snr-5": 0.06, "synthetic_unseen/snr0": 0.0933, "synthetic_unseen/snr10": 0.0933, "synthetic_unseen/snr20": 0.0933, "synthetic_unseen/snr5": 0.1, "synthetic_unseen/speaker": 0.12}

Recall by corpus: {"audioset": 0.6921, "fsd50k": 0.4114, "synth": 0.0993}

FPR by negative role: {"background": 0.004, "general_negative": 0.0027, "hard_negative": 0.0168, "knock": 0.0}

Worst negative classes (FPR): {"Piano": 0.118, "Accordion": 0.111, "Alarm clock": 0.077, "Female_speech_and_woman_speaking": 0.075, "Shout": 0.067, "Tubular bells": 0.059, "Yell": 0.056, "Trumpet": 0.053, "Alarm": 0.049, "Chatter": 0.047, "Marimba, xylophone": 0.038, "Bell": 0.036}

## Stream

Post-processing tuned on stream: **val_union** (36.0 h)

Val-chosen post-processing: {"k": 1, "thr": 0.5551428168906368, "recall": 0.38190954773869346, "recall_all": 0.3596938775510204, "recall_real": 0.38190954773869346, "recall_synth": 0.33678756476683935, "fa": 35, "fa_per_h": 0.9722222222222222, "lat_median": 1.314675115972932, "lat_p90": 3.20962380288911, "n_events": 784}

Headline: recall over real-source events (fsd_verified+strong). Test all-events recall 0.237, real 0.427, synthetic 0.063.

Test (24.0 h, 518 events): headline recall 0.427, FA/h 0.79 (19 FAs), latency median 1.26s p90 3.67s

Recall by SNR: {"[-5,0)": {"n": 109, "recall": 0.07339449541284404}, "[0,5)": {"n": 101, "recall": 0.18811881188118812}, "[5,10)": {"n": 94, "recall": 0.30851063829787234}, "[10,15)": {"n": 91, "recall": 0.26373626373626374}, "[15,20)": {"n": 123, "recall": 0.34959349593495936}}

Recall by source: {"real": 0.4274, "synthetic_unseen": 0.063}

Recall by condition: {"cheapmic": 0.2639, "plain": 0.2217, "reverb": 0.2593, "speaker": 0.2222}

Recall 95% CI of all events [0.182, 0.296]; synthetic events [0.027, 0.109]

Headline recall 95% CI (bootstrap by positive source, 80 sources): [0.335, 0.517]; FA/h exact Poisson 95% CI: [0.48, 1.24]

ORACLE (diagnostic only, best recall on the test curve at FA/h <= x): {"0.5": 0.4112903225806452, "1": 0.43548387096774194, "2": 0.5201612903225806}

NEAR-ARENA diagnostic (not for selection): real-event recall at SNR>=5 dB 0.537 (n=149, CI 0.42-0.66); FA/h excluding tonal_music+crowd_music scenes 0.63 (11 FAs / 17.5 h)

Recall by label_quality: {"fsd_verified": {"recall": 0.3158, "n_events": 114, "n_sources": 34}, "strong": {"recall": 0.5224, "n_events": 134, "n_sources": 46}, "synthetic": {"recall": 0.063, "n_events": 270, "n_sources": 132}}

Distractor trigger rate (fraction of distractors with a detection inside; knock = stream knock FPR): {"hard_negative": {"n": 1351, "trigger_rate": 0.009622501850481125}, "knock": {"n": 80, "trigger_rate": 0.0125}}

FA attribution (inside hard_negative / knock distractor, or none): {"none": 10, "hard_negative": 9}

FA by scene kind: {"tonal_music": 7, "babble": 6, "music": 2, "speech": 2, "household": 1, "crowd_music": 1}  scene hours: {"babble": 4.37, "crowd_music": 2.63, "household": 3.55, "music": 4.78, "quiet": 2.24, "speech": 2.59, "tonal_music": 3.84}

![curve](recall_vs_fa.png)
# t5_sed_cur
date 2026-12-14, commit 1eed88d

## Clip level (test; threshold = FPR 1% on val negatives)

| negatives | n_pos | n_neg | AUPRC | prevalence | AUROC | recall@FPR1% |
|--|--|--|--|--|--|--|
| hard | 2115 | 2719 | 0.846 | 0.438 | 0.864 | 0.287 |
| all | 2115 | 6219 | 0.796 | 0.254 | 0.901 | 0.362 |

95% CI (bootstrap by positive source clip; negatives by item): AUPRC(hard) [0.823, 0.866], recall@FPR1%(hard) [0.238, 0.356], recall@val-thr [0.286, 0.387], recall@snr0 [0.260, 0.381]

Knock FPR at val threshold: {"n": 156, "fpr": 0.0, "n_fa": 0} (knocks excluded from negative metrics: False)

Recall by label_quality: {"fsd_verified": {"recall": 0.4234, "n_sources": 37}, "strong": {"recall": 0.7431, "n_sources": 48}, "synthetic": {"recall": 0.177, "n_sources": 150}}

Recall by label_quality/condition: {"fsd_verified/cheapmic": 0.4595, "fsd_verified/clean": 0.4595, "fsd_verified/reverb": 0.4595, "fsd_verified/snr-5": 0.4865, "fsd_verified/snr0": 0.4324, "fsd_verified/snr10": 0.3784, "fsd_verified/snr20": 0.4054, "fsd_verified/snr5": 0.4054, "fsd_verified/speaker": 0.3243, "strong/cheapmic": 0.75, "strong/clean": 0.8542, "strong/reverb": 0.7083, "strong/snr-5": 0.6667, "strong/snr0": 0.6667, "strong/snr10": 0.7917, "strong/snr20": 0.7917, "strong/snr5": 0.75, "strong/speaker": 0.7083, "synthetic/cheapmic": 0.2467, "synthetic/clean": 0.06, "synthetic/reverb": 0.1667, "synthetic/snr-5": 0.1933, "synthetic/snr0": 0.18, "synthetic/snr10": 0.2, "synthetic/snr20": 0.1467, "synthetic/snr5": 0.1533, "synthetic/speaker": 0.2467}

Recall by condition: {"cheapmic": 0.383, "clean": 0.2851, "reverb": 0.3234, "snr-5": 0.3362, "snr0": 0.3191, "snr10": 0.3489, "snr20": 0.3191, "snr5": 0.3149, "speaker": 0.3532}

Recall by source: {"real": 0.6039, "synthetic_unseen": 0.177}

Recall by source/condition: {"real/cheapmic": 0.6235, "real/clean": 0.6824, "real/reverb": 0.6, "real/snr-5": 0.5882, "real/snr0": 0.5647, "real/snr10": 0.6118, "real/snr20": 0.6235, "real/snr5": 0.6, "real/speaker": 0.5412, "synthetic_unseen/cheapmic": 0.2467, "synthetic_unseen/clean": 0.06, "synthetic_unseen/reverb": 0.1667, "synthetic_unseen/snr-5": 0.1933, "synthetic_unseen/snr0": 0.18, "synthetic_unseen/snr10": 0.2, "synthetic_unseen/snr20": 0.1467, "synthetic_unseen/snr5": 0.1533, "synthetic_unseen/speaker": 0.2467}

Recall by corpus: {"audioset": 0.7431, "fsd50k": 0.4234, "synth": 0.177}

FPR by negative role: {"background": 0.002, "general_negative": 0.003, "hard_negative": 0.0156, "knock": 0.0}

Worst negative classes (FPR): {"Piano": 0.118, "Glass": 0.1, "Marimba_and_xylophone": 0.077, "Door": 0.059, "Acoustic_guitar": 0.059, "Tubular bells": 0.059, "Yell": 0.056, "Trumpet": 0.053, "Female_speech_and_woman_speaking": 0.05, "Tick": 0.045, "Cowbell": 0.045, "Vibraphone": 0.043}

## Stream

Post-processing tuned on stream: **val_union** (36.0 h)

Val-chosen post-processing: {"k": 1, "thr": 0.862005889415741, "recall": 0.2638190954773869, "recall_all": 0.22831632653061223, "recall_real": 0.2638190954773869, "recall_synth": 0.19170984455958548, "fa": 36, "fa_per_h": 1.0, "lat_median": 1.3750090800044745, "lat_p90": 4.179540910343352, "n_events": 784}

Headline: recall over real-source events (fsd_verified+strong). Test all-events recall 0.208, real 0.379, synthetic 0.052.

Test (24.0 h, 518 events): headline recall 0.379, FA/h 0.62 (15 FAs), latency median 1.32s p90 2.14s

Recall by SNR: {"[-5,0)": {"n": 109, "recall": 0.14678899082568808}, "[0,5)": {"n": 101, "recall": 0.13861386138613863}, "[5,10)": {"n": 94, "recall": 0.22340425531914893}, "[10,15)": {"n": 91, "recall": 0.2967032967032967}, "[15,20)": {"n": 123, "recall": 0.24390243902439024}}

Recall by source: {"real": 0.379, "synthetic_unseen": 0.0519}

Recall by condition: {"cheapmic": 0.2083, "plain": 0.2075, "reverb": 0.2296, "speaker": 0.1818}

Recall 95% CI of all events [0.157, 0.263]; synthetic events [0.025, 0.079]

Headline recall 95% CI (bootstrap by positive source, 80 sources): [0.289, 0.470]; FA/h exact Poisson 95% CI: [0.35, 1.03]

ORACLE (diagnostic only, best recall on the test curve at FA/h <= x): {"0.5": 0.3467741935483871, "1": 0.4274193548387097, "2": 0.49193548387096775}

NEAR-ARENA diagnostic (not for selection): real-event recall at SNR>=5 dB 0.456 (n=149, CI 0.35-0.56); FA/h excluding tonal_music+crowd_music scenes 0.74 (13 FAs / 17.5 h)

Recall by label_quality: {"fsd_verified": {"recall": 0.2719, "n_events": 114, "n_sources": 34}, "strong": {"recall": 0.4701, "n_events": 134, "n_sources": 46}, "synthetic": {"recall": 0.0519, "n_events": 270, "n_sources": 132}}

Distractor trigger rate (fraction of distractors with a detection inside; knock = stream knock FPR): {"hard_negative": {"n": 1351, "trigger_rate": 0.011843079200592153}, "knock": {"n": 80, "trigger_rate": 0.0}}

FA attribution (inside hard_negative / knock distractor, or none): {"hard_negative": 13, "none": 2}

FA by scene kind: {"babble": 5, "music": 4, "speech": 2, "household": 2, "crowd_music": 1, "tonal_music": 1}  scene hours: {"babble": 4.37, "crowd_music": 2.63, "household": 3.55, "music": 4.78, "quiet": 2.24, "speech": 2.59, "tonal_music": 3.84}

![curve](recall_vs_fa.png)
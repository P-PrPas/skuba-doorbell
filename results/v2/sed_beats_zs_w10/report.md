# sed_beats_zs_w10
date 2026-12-13, commit d696567

## Clip level (test; threshold = FPR 1% on val negatives)

| negatives | n_pos | n_neg | AUPRC | prevalence | AUROC | recall@FPR1% |
|--|--|--|--|--|--|--|
| hard | 2115 | 2719 | 0.847 | 0.438 | 0.847 | 0.317 |
| all | 2115 | 6219 | 0.826 | 0.254 | 0.907 | 0.452 |

95% CI (bootstrap by positive source clip; negatives by item): AUPRC(hard) [0.821, 0.873], recall@FPR1%(hard) [0.248, 0.395], recall@val-thr [0.295, 0.387], recall@snr0 [0.226, 0.334]

Knock FPR at val threshold: {"n": 156, "fpr": 0.0, "n_fa": 0} (knocks excluded from negative metrics: False)

Recall by label_quality: {"fsd_verified": {"recall": 0.4384, "n_sources": 37}, "strong": {"recall": 0.7361, "n_sources": 48}, "synthetic": {"recall": 0.1889, "n_sources": 150}}

Recall by label_quality/condition: {"fsd_verified/cheapmic": 0.4324, "fsd_verified/clean": 0.4595, "fsd_verified/reverb": 0.4324, "fsd_verified/snr-5": 0.3784, "fsd_verified/snr0": 0.4054, "fsd_verified/snr10": 0.4595, "fsd_verified/snr20": 0.5135, "fsd_verified/snr5": 0.4054, "fsd_verified/speaker": 0.4595, "strong/cheapmic": 0.6667, "strong/clean": 0.7708, "strong/reverb": 0.7292, "strong/snr-5": 0.6667, "strong/snr0": 0.7083, "strong/snr10": 0.7708, "strong/snr20": 0.8333, "strong/snr5": 0.7708, "strong/speaker": 0.7083, "synthetic/cheapmic": 0.2867, "synthetic/clean": 0.12, "synthetic/reverb": 0.1933, "synthetic/snr-5": 0.0867, "synthetic/snr0": 0.1133, "synthetic/snr10": 0.1733, "synthetic/snr20": 0.22, "synthetic/snr5": 0.1933, "synthetic/speaker": 0.3133}

Recall by condition: {"cheapmic": 0.3872, "clean": 0.3064, "reverb": 0.3404, "snr-5": 0.2511, "snr0": 0.2809, "snr10": 0.3404, "snr20": 0.3915, "snr5": 0.3447, "speaker": 0.417}

Recall by source: {"real": 0.6065, "synthetic_unseen": 0.1889}

Recall by source/condition: {"real/cheapmic": 0.5647, "real/clean": 0.6353, "real/reverb": 0.6, "real/snr-5": 0.5412, "real/snr0": 0.5765, "real/snr10": 0.6353, "real/snr20": 0.6941, "real/snr5": 0.6118, "real/speaker": 0.6, "synthetic_unseen/cheapmic": 0.2867, "synthetic_unseen/clean": 0.12, "synthetic_unseen/reverb": 0.1933, "synthetic_unseen/snr-5": 0.0867, "synthetic_unseen/snr0": 0.1133, "synthetic_unseen/snr10": 0.1733, "synthetic_unseen/snr20": 0.22, "synthetic_unseen/snr5": 0.1933, "synthetic_unseen/speaker": 0.3133}

Recall by corpus: {"audioset": 0.7361, "fsd50k": 0.4384, "synth": 0.1889}

FPR by negative role: {"background": 0.0, "general_negative": 0.0003, "hard_negative": 0.0125, "knock": 0.0}

Worst negative classes (FPR): {"Dishes_and_pots_and_pans": 0.053, "Female_speech_and_woman_speaking": 0.05, "Vibraphone": 0.043, "Alarm": 0.041, "Tubular bells": 0.039, "Alarm clock": 0.038, "Ding": 0.037, "Ringtone": 0.034, "Chatter": 0.031, "Cowbell": 0.027, "Glockenspiel": 0.025, "Telephone bell ringing": 0.024}

## Stream

Post-processing tuned on stream: **val_long** (12.0 h)

Val-chosen post-processing: {"k": 2, "thr": 0.34752634872186605, "recall": 0.17557251908396945, "recall_all": 0.1274131274131274, "recall_real": 0.17557251908396945, "recall_synth": 0.078125, "fa": 11, "fa_per_h": 0.9166666666666666, "lat_median": 2.087509041215526, "lat_p90": 2.66661875307218, "n_events": 259}

Headline: recall over real-source events (fsd_verified+strong). Test all-events recall 0.143, real 0.246, synthetic 0.048.

Test (24.0 h, 518 events): headline recall 0.246, FA/h 0.54 (13 FAs), latency median 2.23s p90 3.34s

Recall by SNR: {"[-5,0)": {"n": 109, "recall": 0.045871559633027525}, "[0,5)": {"n": 101, "recall": 0.039603960396039604}, "[5,10)": {"n": 94, "recall": 0.13829787234042554}, "[10,15)": {"n": 91, "recall": 0.17582417582417584}, "[15,20)": {"n": 123, "recall": 0.2926829268292683}}

Recall by source: {"real": 0.246, "synthetic_unseen": 0.0481}

Recall by condition: {"cheapmic": 0.1111, "plain": 0.1415, "reverb": 0.1852, "speaker": 0.1111}

Recall 95% CI of all events [0.106, 0.184]; synthetic events [0.023, 0.076]

Headline recall 95% CI (bootstrap by positive source, 80 sources): [0.172, 0.317]; FA/h exact Poisson 95% CI: [0.29, 0.93]

ORACLE (diagnostic only, best recall on the test curve at FA/h <= x): {"0.5": 0.24193548387096775, "1": 0.3064516129032258, "2": 0.38306451612903225}

Recall by label_quality: {"fsd_verified": {"recall": 0.2368, "n_events": 114, "n_sources": 34}, "strong": {"recall": 0.2537, "n_events": 134, "n_sources": 46}, "synthetic": {"recall": 0.0481, "n_events": 270, "n_sources": 132}}

Distractor trigger rate (fraction of distractors with a detection inside; knock = stream knock FPR): {"hard_negative": {"n": 1351, "trigger_rate": 0.005921539600296077}, "knock": {"n": 80, "trigger_rate": 0.0}}

FA attribution (inside hard_negative / knock distractor, or none): {"none": 9, "hard_negative": 4}

FA by scene kind: {"babble": 4, "speech": 3, "household": 2, "music": 2, "tonal_music": 1, "quiet": 1}  scene hours: {"babble": 4.37, "crowd_music": 2.63, "household": 3.55, "music": 4.78, "quiet": 2.24, "speech": 2.59, "tonal_music": 3.84}

![curve](recall_vs_fa.png)
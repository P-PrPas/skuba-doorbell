<div align="center">

<img src="results/report/skuba_logo.png" width="120" alt="SKUBA logo">

# Doorbell Detection

**A small streaming doorbell detector for the RoboCup@Home Receptionist task.**

SKUBA · Kasetsart University

![Python](https://img.shields.io/badge/python-3.11-111411?style=flat-square&logo=python&logoColor=1EE826)
![ONNX](https://img.shields.io/badge/ONNX-opset%2017-111411?style=flat-square&logo=onnx&logoColor=1EE826)
![Params](https://img.shields.io/badge/params-2.97M-1EE826?style=flat-square)
![CPU](https://img.shields.io/badge/CPU-~15%20ms%20%2F%201%20s%20audio-1EE826?style=flat-square)
![Benchmark](https://img.shields.io/badge/test%20stream-24%20h-0B8F15?style=flat-square)

[Report (PDF)](results/report/SKUBA_Doorbell_Detection_Report.pdf) ·
[Leaderboard](results/leaderboards/v2_curated.md) ·
[Model card](release/doorbell_v1/README.md) ·
[Data](data/README.md)

</div>

---

## At a glance

Every second, `doorbell_v1` scores the last 4 s of microphone audio and says whether a doorbell rang. It is a 2.97M-parameter CNN distilled from a 261M-parameter ensemble. It runs on a CPU, so the robot's GPU stays free for the speech models.

| | Doorbells found ¹ | False alarms / hour | Params | CPU per 1 s of audio |
|---|:---:|:---:|:---:|:---:|
| PANNs CNN14 zero-shot (baseline) | 34.1% | 0.92 | 81M | 70 ms |
| T4 ensemble (best, teacher) | 54.4% | 0.88 | 261M | 489 ms |
| **doorbell_v1 (deployed)** | **51.6%** | **0.92** | **2.97M** | **14 ms** ² |

¹ The test set is a 24-hour stream of noisy home and arena sound with 217 real doorbells inside. Thresholds are chosen on a separate 36-hour validation stream. The 95% CI for doorbell_v1 is 42–62%.
² Measured with onnxruntime on 4 CPU threads. The other rows were measured with PyTorch on 4 threads. With PyTorch, doorbell_v1 takes 29 ms.

<p align="center"><img src="results/report/fig/progression.png" width="88%" alt="Doorbells found per experiment"></p>

## Quick start

```bash
git lfs install && git clone https://github.com/P-PrPas/skuba-doorbell.git
pip install onnxruntime numpy scipy soundfile
```

```python
import sys; sys.path.insert(0, "release/doorbell_v1")
from doorbell_detector import DoorbellDetector

det = DoorbellDetector("release/doorbell_v1/student_frame_mn10_W4.onnx", preset="balanced")
for chunk in mic_chunks():                    # any chunk length, any sample rate, mono or multi-channel
    for d in det.push(chunk, sr=16000):
        print(f"doorbell at {d.time:.0f} s (score {d.score:.2f})")
```

| Preset | Threshold | Doorbells found | False alarms / h |
|---|:---:|:---:|:---:|
| `strict` | 0.470 | 47.0% | 0.42 |
| **`balanced`** (default) | **0.376** | **51.6%** | **0.92** |
| `sensitive` | 0.288 | 57.6% | 1.71 |
| `very_sensitive` | 0.183 | 64.1% | 4.67 |

Before a competition, record 10–30 minutes of the venue through the robot's mic. Then use [`calibrate.py`](release/doorbell_v1/calibrate.py) to pick the threshold. The [model card](release/doorbell_v1/README.md) has the full API, the latency numbers and the parity tests.

## How it works

<p align="center"><img src="results/report/fig/architecture.png" width="100%" alt="Model pipeline"></p>

1. The last **4 s** of 16 kHz audio become a **log-mel spectrogram** (128 mel bins × 400 frames).
2. **frame_mn10** reads it. This is a MobileNetV3 pre-trained on AudioSet-Strong ([PretrainedSED](https://github.com/fschmid56/PretrainedSED)). It keeps the time axis, so it outputs one feature every **40 ms**.
3. A 2-class head (Doorbell, Ding-dong), combined with logsumexp, gives a logit for each frame. The decision uses the **maximum over the last second** of frames.
4. If the score passes the threshold, that is a detection. A 3 s cooldown stops one ring from firing many times.

During training, the student learns from frame-level labels and from the teacher ensemble's scores. It also learns from false alarms mined on 48 hours of audio with no doorbells in it.

## Data

<p align="center"><img src="results/report/fig/spectrograms.png" width="100%" alt="One example of every doorbell type"></p>

| Doorbells | Backgrounds and negatives |
|---|---|
| AudioSet clips with human strong labels (278) · FSD50K human-verified clips (139) · our Freesound harvest (300, training only) · 5 synthetic doorbell styles | MUSAN speech and music · DEMAND · FSD50K everyday sounds · 32 bell-like AudioSet classes and knocks · 693 real rooms of reverb |

The repository tracks only the **manifests**: inventory, splits, benchmark manifests and checksums. The audio is about 57 GB and several sources cannot be redistributed. [`data/README.md`](data/README.md) explains where to download each corpus and how to rebuild the benchmark exactly.

## Benchmark: SKUBA-DB-Bench v2

A model scores well here only if it finds doorbells in long, realistic audio **without** false alarms.

- **Streams:** 24 h test, 36 h validation. Background scenes include speech, babble, music, bell-heavy music, household noise and quiet rooms. About one bell-like distractor or knock plays per minute.
- **Doorbells:** played at −5 to +20 dB SNR. Recording conditions are plain, reverberant, cheap mic and **played through a loudspeaker**.
- **No leakage:**
  - Data is split by source: uploader, YouTube video, synthetic style, noise file, room.
  - Near-duplicates are removed by audio fingerprint.
  - The test set is used only for the final report.

<p align="center"><img src="results/report/fig/timeline.png" width="92%" alt="Ten minutes of the test stream"></p>

## Results

<p align="center">
  <img src="results/report/fig/curves.png" width="48%" alt="Recall vs false alarms">
  <img src="results/report/fig/by_snr.png" width="48%" alt="Recall by SNR">
</p>

<p align="center"><img src="results/report/fig/subtypes.png" width="60%" alt="Recall by doorbell type"></p>

- doorbell_v1 follows the teacher's curve at every operating point, and their confidence intervals overlap.
- Chimes and electronic melodies are found 68–85% of the time.
- **Buzzers (0/8) and ringing electric bells (27%) are the gaps** for every model. Closing them needs more real recordings, not more trials.

## Experiments

| Trial | What we tried | Best | Outcome |
|---|---|:---:|---|
| T1 | Pre-trained taggers (YAMNet, CNN14, EfficientAT) plus small heads | — | Validation did not predict test, so we rebuilt the benchmark (v2) |
| T2 | BEATs embeddings plus an MLP head, with grouped cross-validation | 48.8% | +14.7 pp over the baseline |
| T3 | Frame-level SED models (fPaSST, ATST-F, M2D), fine-tuning, ensembles | 51.6% | Fine-tuning alone lost; ensembles won |
| T4 | False-alarm mining on 48 h of audio, then a 3-model ensemble | **54.4%** | Best accuracy; became the teacher |
| T5 | Label curation from Freesound metadata | 52.1% | No gain; revealed which doorbell types are missed |
| T6 | Distil the teacher into frame_mn10 | **51.6%** | 95% of the teacher at 88× smaller |
| T7 | ONNX export, presets, calibration tool | — | Released as `doorbell_v1` |

All numbers are in [`results/leaderboards/v2_curated.md`](results/leaderboards/v2_curated.md). The notes for each trial are in [`results/trials/`](results/trials/).

## Repository layout

```
release/doorbell_v1/   deployable model (ONNX + PyTorch, Git LFS), streaming detector, presets, calibration, tests
src/doorbell/          library: benchmark harness, synthesis/mixing, models, distillation teacher/student
scripts/               data, benchmark, training and evaluation entry points (see scripts/README.md)
configs/               label roles, Freesound rules, doorbell-type curation rules
data/                  manifests only (inventory, splits, benchmark manifests + checksums); audio is downloaded
results/
  leaderboards/        v2_curated.md (headline), v2_official.md, v2_t4_runs.md, v1.md
  benchmark/           benchmark specs, data inventory, splits, label audit, Freesound attribution
  trials/              notes and selection logs for trials T1–T7
  v1/ v2/ curated/     per-model reports (recall-vs-false-alarm curves, breakdowns)
  report/              PDF report and the scripts that build it
docs/PLAN.md           project spec: constraints, leakage rules, metrics
```

## Reproduce

```bash
uv venv -p 3.11 && uv pip install -e .    # torch 2.11 (cu126 wheels: https://download.pytorch.org/whl/cu126)
source scripts/gpu_env.sh                 # before GPU jobs
# 1. download the corpora into data/raw/ (see data/README.md) and rebuild the benchmark
# 2. run a model on the benchmark, e.g. a pre-trained tagger:
DOORBELL_BENCH=v2 python scripts/evaluate.py --help
# 3. recompute the curated leaderboard from saved scores:
DOORBELL_BENCH=v2 python scripts/curated_rows.py
```

The full pipeline for each trial is listed in [`scripts/README.md`](scripts/README.md). Thresholds are always chosen on validation streams only.

## Limitations

- Buzzer doorbells and ringing electric bells are rarely detected. A doorbell played through a loudspeaker is the hardest recording condition.
- **Knocking counts as not-a-doorbell.**
- The benchmark scenes are synthetic. Calibrate at the venue.
- Latency on the robot's RTX 3050 laptop GPU has not been measured yet. The 8–15 ms figure is an estimate.

## Acknowledgements

- Pre-trained models: [PretrainedSED / EfficientAT](https://github.com/fschmid56/PretrainedSED) (Florian Schmid et al., MIT), [BEATs](https://github.com/microsoft/unilm/tree/master/beats), [PANNs](https://github.com/qiuqiangkong/audioset_tagging_cnn).
- Data: FSD50K, AudioSet, MUSAN, RIRS_NOISES, DEMAND, ESC-50 and Freesound contributors. See [`results/benchmark/freesound_attribution.md`](results/benchmark/freesound_attribution.md).

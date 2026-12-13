# SKUBA Doorbell Detection — Project Plan & Spec

Owner: lead (reviewer). Work is done by workers; every worker reads this file first.
Scope: **model training + evaluation only** (ROS 2 deployment is out of scope).

## Hard constraints
- Machine: **2× NVIDIA V100 (32 GB on cuda:0, 16 GB on cuda:1)**, 8 CPU cores, 32 GB RAM. Use the GPU for all model inference/training (nvidia-smi is not installed; check with torch.cuda). Still cache
  embeddings/features to disk and avoid recomputing.
- **Memory guard (mandatory)**: the agent session shares a 32 GB cgroup with your jobs; an OOM kills the whole session.
  Run every heavy Python job as `systemd-run --user --scope -p MemoryMax=20G -q <cmd>` (only the job dies if it overflows).
  Stream data instead of loading whole corpora; keep thread pools small when each task holds large buffers.
- Python via `uv` (project venv at `.venv`). Pin deps in `pyproject.toml`.
- Audio standard: **16 kHz, mono, float32**.
- Everything must be reproducible: fixed seeds, scripts not notebooks, manifests (CSV/JSON) list every file used.
- Large data lives in `data/` (gitignored). Code in `src/doorbell/`, scripts in `scripts/`, results in `results/`.

## Task definition
Binary sound event detection: "is a doorbell sounding now?" on a streaming 16 kHz signal.
Doorbell = any door bell / chime / ding-dong / buzzer / electronic melody doorbell / intercom chime.
**Knocking is NOT a doorbell** (negative). Phone ringtones, alarms, microwave beeps, church bells, wind chimes,
music with bells/glockenspiel, bicycle bells = **hard negatives**.

## Benchmark: SKUBA-DB-Bench v1 (the thing we optimize)
Philosophy: if a model passes this, it should work in a noisy RoboCup arena with an unknown doorbell.

### Leakage rules (non-negotiable)
1. Splits are by **source group** (Freesound uploader / YouTube id / synthetic family / noise corpus file / RIR room), never by clip.
2. Noise, speech, music and RIR files used to build the test set are disjoint from those used in train/val.
3. Exact/near-duplicate check (audio hash on resampled waveform) across splits for positives.
4. Thresholds are chosen on **val**, never on test. Test is touched only for reporting.
5. Test set is frozen once built (`data/bench/test/` + `manifest.csv` + checksums). Changing it = new version (v2), and old results must be re-run.

### Components
- **Positives (test)**: held-out real doorbell clips (FSD50K eval Doorbell/Ding-dong, AudioSet eval if obtainable, any other source),
  + a held-out *family* of synthetic doorbells (a synthesis style never used in training).
- **Hard negatives (test)**: bell-like/tonal non-doorbell sounds (see above) + knocking.
- **General negatives (test)**: speech, crowd/babble, music, household, machine/fan/motor (robot ego-noise proxy), silence/room tone.
- **Conditions** applied to every positive (and to negatives so the model can't use "degradation" as a cue):
  clean, additive noise at SNR {20, 10, 5, 0, -5} dB, reverb (real RIRs), cheap-mic coloration (band-limit/EQ, mild clipping), gain ±.
- **Stream test** (the headline): ≥ 2 hours of continuous realistic background built from held-out material
  (babble, speech, music, household noise, hard negatives occurring naturally) with doorbell events inserted at random times / SNRs / reverb.

### Metrics
- Headline: **Stream event recall @ ≤ 1 false alarm / hour** (threshold & smoothing tuned on the *val* stream, applied to test),
  plus false alarms/hour and median detection latency at that operating point.
- Clip-level: AUPRC, recall @ FPR = 1% (on hard negatives), per-SNR and per-condition recall breakdown, per-source breakdown.
- Event hit rule: a detection whose time falls within [onset, offset + 1.0 s] counts as a hit; detections outside any event are FAs;
  multiple detections in one event count once; detection merging/cooldown is part of the post-processing being evaluated.
- "Pass" target (initial, may be tightened): stream recall ≥ 0.95 @ ≤ 1 FA/h, and ≥ 0.90 recall at 0 dB SNR.

## Phases
1. Data acquisition + inventory
2. Build benchmark (val + test, clip + stream) and evaluation harness
3. Baselines: zero-shot pretrained taggers (YAMNet, PANNs CNN14, others) using their doorbell/ding-dong classes
4. Training: frozen-embedding heads → augmentation-heavy training → fine-tuning / distillation; iterate
5. If 2–3 trials stall: literature/SOTA research, then continue

Results log: `results/LEADERBOARD.md` (one row per experiment, newest last, with git commit hash).

## Hardware update (2026-12-13)
2x V100 GPU available (32 GB at 03:00.0, 16 GB at 82:00.0; driver 580.95.05); use GPU for all model inference/training once usable.
STATUS: /dev/nvidia0, /dev/nvidia1 exist in this environment but the user-space driver (libcuda.so) is NOT installed (only libnvidia-ml 550); a cu124 torch wheel reports "Found no NVIDIA driver", torch.cuda.is_available()=False. Needs libcuda 580.95.05 on the library path (host mount via the container runtime, or extracting the NVIDIA .run user-space libs) before GPU jobs work. `scripts/sed_extract.py --device cuda:0` is wired but untested.

# scripts

Every script runs from the repository root. Put `DOORBELL_BENCH=v2` in front of a command to use SKUBA-DB-Bench v2; without it, scripts use v1. Run `source scripts/gpu_env.sh` before any GPU job.

## Data

| Script | What it does |
|---|---|
| `fetch_audioset_hf.py` | Downloads AudioSet doorbell and hard-negative clips from the Hugging Face mirror, filtered by label. |
| `setup_pretrained.sh` | Fetches third-party pretrained models into `data/pretrained/`. |
| `build_inventory.py`, `summarize_inventory.py` | Write `data/inventory/*.csv` (one row per audio file) and a summary. |
| `sanity_doorbell.py` | Decodes and checks a sample of doorbell files from each corpus. |
| `freesound_search.py` → `freesound_candidates.py` → `freesound_download.py` → `freesound_score.py` → `freesound_dupcheck.py` → `freesound_finalize.py` | The Freesound harvest pipeline, used for training data only. Needs a Freesound API key. |
| `curation_fetch_meta.py`, `curation_build.py` | Sort the doorbell clips into subtypes using their metadata and `configs/doorbell_curation.yaml`. |
| `label_audit.py`, `localize_audioset_pos.py` | Audit the labels and localize doorbells in AudioSet clips. |

## Benchmark (SKUBA-DB-Bench)

| Script | What it does |
|---|---|
| `make_splits.py` | Splits the data by source group and writes `data/splits/split_assignment.csv`. |
| `build_synth_sets.py` | Builds the fixed synthetic doorbell sets for val and test. |
| `build_positives_v2.py`, `prep_bench_v2.sh` | v2 positives: AudioSet clips filtered with the human strong labels and cropped. |
| `build_bench_clips.py {val,test}` | Builds the clip benchmark: 9 conditions per positive. |
| `build_bench_stream.py {val_long,val_long2,test,...}` | Builds the continuous streams: test is 24 h, val_union is 36 h. |
| `bench_report.py` | Writes checksums and sanity statistics. |

## Evaluation

| Script | What it does |
|---|---|
| `evaluate.py` | Runs the harness on clips and streams and writes a leaderboard row. The headline metric is recall at ≤ 1 false alarm per hour, with the threshold tuned on val. |
| `curated_rows.py` | Recomputes rows under the curated headline from saved scores. |
| `diagnose_stream.py`, `stream_val.py`, `t5_diagnose.py` | Diagnostics: false-alarm attribution, recall by SNR, by doorbell subtype and by source. |
| `check_alignment.py`, `check_cache_repro.py`, `probe_window.py` | Checks causality, cache reproducibility and the analysis window length. |

## Models and trials

| Stage | Scripts |
|---|---|
| Zero-shot taggers (T1) | `run_pretrained.py`, `sanity_pretrained.py`, `zeroshot_clips.py` |
| Embedding heads (T1–T2) | `build_trainmix.py`, `extract_panns_embeddings.py`, `extract_strong_embeddings.py`, `embed_trainmix.py`, `train_heads.py`, `cv_select.py`, `trial2_summary.py` |
| Frame-level SED (T3) | `sed_extract.py`, `sed_scores.py`, `sed_screen.py`, `sed_sanity.py`, `sed_framing_*.py`, `sed_finetune.py`, `run_sed_*.sh`, `run_ft_*.sh`, `run_v2_*.sh` |
| Ensembles | `ensemble_logit.py`, `ensemble_scores.py`, `t4_ens_select.py`, `t5_make_ens.py` |
| Hard-negative mining (T4) | `gpu_extract.py`, `build_t4_trainwin.py`, `t4_head_rounds.py`, `t4_mine_sed.py`, `t4_*.py`, `run_t4_*.sh` |
| Label curation (T5) | `run_t5_*.sh`, `t5_diagnose.py` |
| Distillation (T6) | `t6_gen_mix.py`, `t6_gen_mine.py`, `t6_consolidate.py`, `t6_student_train.py`, `t6_student_mine.py`, `t6_student_select.py`, `t6_student_scores.py`, `t6_teacher_check.py`, `t6_deploy.py`, `t6_leaderboard.py`, `run_t6_eval.sh` |
| Release (T7) | `t6_onnx.py` exports the ONNX model; `t7_presets.py` computes the threshold presets. |

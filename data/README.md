# data/

The audio is **not** in this repository. It totals about 57 GB of raw corpora, plus about 180 GB of caches and training windows that the scripts regenerate. Several sources also cannot be redistributed, for example AudioSet (YouTube audio) and some non-commercial FSD50K clips.

What *is* tracked here are the small manifests that pin down exactly which files the experiments used, so the benchmark can be rebuilt bit for bit:

| Path | What it is |
|---|---|
| `inventory/*.csv`, `inventory/SUMMARY.md` | One row per audio file in each corpus: duration, labels, source group and role. |
| `splits/split_assignment.csv`, `splits/SPLITS.md` | The train / val / test assignment, made by source group (uploader, YouTube ID, noise file, room). |
| `splits/dup_pairs_*.csv` | Near-duplicate pairs found by audio fingerprint across splits. |
| `bench_v2/positives*.csv` | v2 doorbell positives after human strong-label filtering, with crop times. |
| `bench_v2/{val,test}/manifest.csv` | Clip benchmark: every item, its source, condition and SNR. |
| `bench_v2/*/stream/{events,distractors,scenes}.csv` | Stream benchmark: doorbell events, distractors and background scenes. |
| `bench_v2/CHECKSUMS.txt` | sha256 of every generated benchmark file. Rebuilt files must match it. |
| `raw/freesound/freesound_*.csv` | The Freesound harvest (IDs, licences, attribution), used for training only. |

The three largest CSVs are stored with Git LFS.

## Download the corpora

Place each corpus at the path shown. The inventory and split CSVs refer to files by these relative paths.

| Corpus | Size | Get it from | Put it in |
|---|---|---|---|
| FSD50K | 33 GB | [zenodo.org/records/4060432](https://zenodo.org/records/4060432): dev + eval audio, ground truth, metadata | `raw/fsd50k/FSD50K.dev_audio/`, `raw/fsd50k/FSD50K.eval_audio/` |
| AudioSet (doorbell + hard-negative clips) | 5 GB | Hugging Face mirror [`agkphysics/AudioSet`](https://huggingface.co/datasets/agkphysics/AudioSet). Run `python scripts/fetch_audioset_hf.py scan`, then `plan`, then `fetch`. It downloads only the needed row groups. | `raw/audioset/` |
| AudioSet Strong labels | 88 MB | [research.google.com/audioset/download_strong.html](https://research.google.com/audioset/download_strong.html): `audioset_{train,eval}_strong.tsv`, `audioset_eval_strong_framed_posneg.tsv`, `mid_to_display_name.tsv` | `raw/audioset_strong/` |
| MUSAN | 12 GB | [openslr.org/17](https://www.openslr.org/17/) | `raw/musan/musan/` |
| RIRS_NOISES | 3.6 GB | [openslr.org/28](https://www.openslr.org/28/) | `raw/rirs_noises/RIRS_NOISES/` |
| DEMAND (16 kHz) | 2.5 GB | [zenodo.org/records/1227121](https://zenodo.org/records/1227121) | `raw/demand/ex/<ENV>/ch01.wav` … |
| ESC-50 | 0.8 GB | [github.com/karolpiczak/ESC-50](https://github.com/karolpiczak/ESC-50) | `raw/esc50/ESC-50-master/` |
| Freesound harvest | 0.9 GB | Freesound API. Put your key in `secrets/freesound_api_key` (gitignored), then run the `scripts/freesound_*.py` pipeline. The clip IDs are in `raw/freesound/freesound_*.csv`. | `raw/freesound/flac/` |
| Pretrained models | 2.8 GB | `bash scripts/setup_pretrained.sh` | `pretrained/` |

## Rebuild the benchmark

```bash
python scripts/build_inventory.py                 # optional: the inventory CSVs are already tracked
python scripts/build_synth_sets.py                # synthetic doorbell sets (fixed seeds)
bash   scripts/prep_bench_v2.sh                   # v2 positives (strong-label crops)
DOORBELL_BENCH=v2 python scripts/build_bench_clips.py val
DOORBELL_BENCH=v2 python scripts/build_bench_clips.py test
for s in val_long val_long2 test; do DOORBELL_BENCH=v2 python scripts/build_bench_stream.py $s; done
DOORBELL_BENCH=v2 python scripts/bench_report.py  # checks against bench_v2/CHECKSUMS.txt
```

Run heavy jobs under a memory cap, as in `docs/PLAN.md`: `systemd-run --user --scope -p MemoryMax=20G -q <cmd>`.

## Licences

Every source keeps its own licence:

- FSD50K: CC0 / CC BY / CC BY-NC per clip
- AudioSet: CC BY 4.0 labels, YouTube audio
- MUSAN, RIRS_NOISES, DEMAND, ESC-50: see their pages
- Freesound: per clip; see `results/benchmark/freesound_attribution.md`

Check the licences before any commercial use of a model trained on this data.

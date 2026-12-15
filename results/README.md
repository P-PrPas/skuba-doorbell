# results

| Folder | Contents |
|---|---|
| [`leaderboards/`](leaderboards/) | [`v2_curated.md`](leaderboards/v2_curated.md) is the **headline** leaderboard: real doorbell recall at ≤ 1 false alarm/h on the 24 h test stream, with params, VRAM and latency columns. The folder also holds `v2_official.md` (the same before label curation), `v2_t4_runs.md` (Trial 4 runs re-tuned on the 36 h validation stream) and `v1.md` (SKUBA-DB-Bench v1). |
| [`benchmark/`](benchmark/) | Benchmark specs (`bench_v1.md`, `bench_v2.md`, generated stats), the data inventory, splits, label audit, and the Freesound harvest with its attribution. |
| [`trials/`](trials/) | Notes and selection logs for each trial: `t1_*` … `t3_*`, `t4/` … `t7/`. |
| [`v1/`](v1/), [`v2/`](v2/) | One report per model and benchmark version: `report.md` / `report.json` and a recall-vs-false-alarm curve. Folders ending in `_t4` are re-tuned on the 36 h validation stream. |
| [`curated/`](curated/), [`curation/`](curation/) | Curated-headline rows (JSON) and the doorbell-subtype curation (`doorbell_subtypes.csv`). |
| [`report/`](report/) | The PDF report and the scripts that build it. |

Per-frame score files (`scores/`, `scores_v2/`, `*.npy`) are not tracked. The evaluation scripts write them.

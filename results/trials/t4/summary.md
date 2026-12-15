# Trial 4: KWS-style long-stream hard-negative mining (summary)

Code commit for all evaluated rows: bb2f1a9 (clean tree). Tuning stream for every Trial-4 row: val_long + val_long2 (36 h, real-event recall @<=1 FA/h). Rows: `results/leaderboards/v2_t4_runs.md`; reports `results/v2/*_t4/`.
Data: val_long2 and mining streams `data/bench_v2/val_long2`, `data/mining/mine_neg` (gitignored). Stats: `results/trials/t4/stream_stats.md`. Per-round logs: `results/trials/t4/heads_*.json|log`, val FA attribution `results/trials/t4/val_table.log`.
Test table (val_union-tuned operating points): `results/trials/t4/test_table.md`. 12 h vs 36 h ranking: `results/trials/t4/rank_compare_12h_vs_36h.txt`.

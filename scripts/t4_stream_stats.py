#!/usr/bin/env python
"""Trial 4: summary statistics of the new streams (val_long2, mine_neg, mine_pos if present) -> results/trials/t4/stream_stats.md"""
from pathlib import Path
import pandas as pd, numpy as np
ROOT = Path(__file__).resolve().parents[1]
L = []
for name, d in (("val_long (reference)", "data/bench_v2/val_long/stream"), ("val_long2", "data/bench_v2/val_long2/stream"), ("test (reference)", "data/bench_v2/test/stream"), ("mine_neg", "data/mining/mine_neg/stream"), ("mine_pos", "data/mining/mine_pos/stream")):
    p = ROOT / d
    if not (p / "scenes.csv").exists(): continue
    sc = pd.read_csv(p / "scenes.csv"); ds = pd.read_csv(p / "distractors.csv"); ev = pd.read_csv(p / "events.csv") if (p / "events.csv").stat().st_size > 5 else pd.DataFrame()
    hours = len(list(p.glob("chunk_*.flac"))) * 600 / 3600
    L += [f"## {name}: {hours:.0f} h, {len(sc)} scenes, {len(ev)} doorbell events, {len(ds)} distractors ({len(ds)/hours:.1f}/h)", "",
          "scene hours by kind: " + ", ".join(f"{k} {v:.1f}" for k, v in (sc.groupby('kind').dur_s.sum() / 3600).round(1).items()),
          "distractors by role: " + str(ds.role.value_counts().to_dict()), "top distractor classes: " + str(ds.source_class.value_counts().head(14).to_dict())]
    if len(ev):
        real = ~ev.source.astype(str).str.startswith("synth")
        L += [f"events: real {int(real.sum())} / synthetic {int((~real).sum())}; by condition {ev.condition.value_counts().to_dict()}; distinct real sources {ev.source[real].nunique()}; SNR range {ev.snr_db.min():.1f}..{ev.snr_db.max():.1f}"]
    L.append("")
(ROOT / "results/trials/t4/stream_stats.md").write_text("\n".join(L)); print("\n".join(L))

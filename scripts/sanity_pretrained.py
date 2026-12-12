#!/usr/bin/env python
"""Sanity: top-5 AudioSet classes (max over frames) on val positives (clean cond.) and hard negatives. usage: sanity_pretrained.py FACTORY [n]"""
import sys, importlib
from pathlib import Path
import numpy as np, pandas as pd, soundfile as sf
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT / "src"))
mod, fn = sys.argv[1].split(":"); n = int(sys.argv[2]) if len(sys.argv) > 2 else 10
m = getattr(importlib.import_module(mod), fn)()
B = ROOT / "data/bench/val"; man = pd.read_csv(B / "manifest.csv")
rng = np.random.default_rng(0)
pos = man[(man.label == 1) & (man.condition == "clean") & (man.role == "doorbell")]
pos = pd.concat([pos.sample(min(n // 2, len(pos)), random_state=0), man[(man.label == 1) & (man.condition == "clean") & (man.role == "doorbell_synth")].sample(n - n // 2, random_state=0)])
neg = man[man.role == "hard_negative"].sample(n, random_state=0)
m._ensure(); print("target idx", m.tidx, [m.labels[i] for i in m.tidx])
for name, df in (("POS", pos), ("HARDNEG", neg)):
    for _, r in df.iterrows():
        x, _ = sf.read(B / "clips" / f"{r.item_id}.flac", dtype="float32")
        p = m.probs(x).max(0); top = np.argsort(-p)[:5]
        print(f"{name} {r.role}/{r.source_class}: " + "; ".join(f"{m.labels[i]} {p[i]:.2f}" for i in top) + f" | target max {p[m.tidx].max():.2f}")

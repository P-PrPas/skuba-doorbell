#!/usr/bin/env python
"""Causality / timing check. (1) frame i must depend only on samples < (i+1)*hop: scores(wave[:T]) == scores(wave)[:T//hop] (up to tol);
(2) impulse response in time: scores of a tone burst starting at t0 -> first frame whose score rises > 50% of its peak.
usage: check_alignment.py FACTORY"""
import sys, importlib
from pathlib import Path
import numpy as np, soundfile as sf, pandas as pd
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT / "src"))
mod, fn = sys.argv[1].split(":"); m = getattr(importlib.import_module(mod), fn)()
man = pd.read_csv(ROOT / "data/bench/val/manifest.csv")
x = np.concatenate([sf.read(ROOT / "data/bench/val/clips" / f"{i}.flac", dtype="float32")[0] for i in man[man.role == "doorbell"][man.condition == "clean"].item_id[:2]])  # 20 s
s_full = m.scores(x); hop = m.hop_s
for T in (7.3, 13.1):
    s_cut = m.scores(x[: int(T * 16000)]); n = len(s_cut)
    print(f"causality T={T}: n={n} max|diff| first {n} frames = {np.abs(s_cut - s_full[:n]).max():.2e}; last-frame diff {abs(s_cut[-1]-s_full[n-1]):.2e}")
# onset test: bell-like tone burst in silence (-60 dBFS noise floor)
rng = np.random.default_rng(0); t = np.arange(16000 * 12) / 16000
y = rng.normal(0, 1e-3, len(t)).astype(np.float32)
t0 = 6.0; seg = (t >= t0) & (t < t0 + 1.5)
env = np.exp(-(t[seg] - t0) * 2.5)
y[seg] += (0.3 * env * (np.sin(2 * np.pi * 880 * t[seg]) + 0.5 * np.sin(2 * np.pi * 1320 * t[seg]))).astype(np.float32)
r = m.raw(y) if hasattr(m, "raw") else m.scores(y)[:, None]
sc = r.max(1); base = np.median(sc[: int(5 / hop)])
print("burst at 6.0 s; frame end times and scores around onset:")
for i in range(int(4.5 / hop), int(9 / hop)): print(f"  frame {i} ends {(i+1)*hop:.2f}s  score {sc[i]:.3f}" + (" <- first frame containing burst" if (i + 1) * hop > t0 and i * hop <= t0 + hop else ""))

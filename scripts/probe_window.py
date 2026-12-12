#!/usr/bin/env python
"""Probe sliding-window choice for PANNs CNN14 on a fixed random subset of val clips (clip-level max-frame score, AUROC/AUPRC/recall@1%FPR vs all neg).
usage: probe_window.py WIN_S HOP_S [N=800]"""
import sys
from pathlib import Path
import numpy as np, pandas as pd, soundfile as sf
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT / "src"))
from doorbell import eval as E
from doorbell.models_pretrained import PANNsCnn14
win, hop = float(sys.argv[1]), float(sys.argv[2]); N = int(sys.argv[3]) if len(sys.argv) > 3 else 800
man = pd.read_csv(E.BENCH / "val/manifest.csv"); idx = np.random.default_rng(0).choice(len(man), N, replace=False); idx.sort()
m = PANNsCnn14(win, hop, threads=8)
sc = np.array([m.scores(sf.read(E.BENCH / "val/clips" / f"{man.item_id[i]}.flac", dtype="float32")[0]).max() for i in idx])
y = man.label.values[idx]; p, n = sc[y == 1], sc[y == 0]
print(f"win {win} hop {hop} N={N} (pos {len(p)}): AUROC {E.auroc(p, n):.3f} AUPRC {E.auprc(p, n):.3f} recall@FPR1% {E.recall_at_fpr(p, n, 0.01):.3f} recall@FPR5% {E.recall_at_fpr(p, n, 0.05):.3f}")

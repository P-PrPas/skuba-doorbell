#!/usr/bin/env python
"""Compare clip scoring framings of one SED model on a val-clip subset (stride): single 10 s pass (clip10) vs causal sliding windows W s / hop 1 s (clipcausal caches tagged cw<W>).
Metrics on the subset (val only): AUPRC (hard negs, all pos), recall@1%FPR vs hard negs for real positives and for all positives. Pooling over bins: last-bin max ('b1'), max over last 2 bins ('b2' i.e. 2 s of frames).
usage: sed_framing_probe.py MODEL W1 W2 ... """
import sys
from pathlib import Path
import numpy as np, pandas as pd
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT / "src"))
from doorbell import eval as E
from doorbell.benchver import CACHE_ROOT
sig = lambda z: 1 / (1 + np.exp(-z.astype(np.float32)))
key = sys.argv[1]; Ws = sys.argv[2:]
m = pd.read_csv(E.BENCH / "val/manifest.csv")
def rep(name, s, idx):
    d = m.iloc[idx]; sc = s.max(1) if s.ndim > 1 else s
    hard = d[d.role.isin(["hard_negative", "knock"])].index; pos = d[d.label == 1]
    pi = {k: i for i, k in enumerate(d.index)}
    sn = sc[[pi[i] for i in hard]]; real = pos[pos.role != "doorbell_synth"]
    sp, sr = sc[[pi[i] for i in pos.index]], sc[[pi[i] for i in real.index]]
    print(f"{name:34s} AUPRC_hard {E.auprc(sp, sn):.3f}  rec@1%FPR all-pos {E.recall_at_fpr(sp, sn):.3f}  real-pos {E.recall_at_fpr(sr, sn):.3f}  (n_pos {len(sp)}, real {len(sr)}, hard neg {len(sn)})")
base = CACHE_ROOT / f"sed_{key}_cw{Ws[0]}"; idx = np.load(base / "val_clips_idx.npy")
full = sig(np.load(CACHE_ROOT / f"sed_{key}/val_clips_tmax.npy")).max(-1)[idx]  # [n,10]
rep("clip10 (one 10 s pass) fmax", full, idx)
for w in Ws:
    t = sig(np.load(CACHE_ROOT / f"sed_{key}_cw{w}/val_clips_tmax.npy")).max(-1)  # [n,10], bin j = last second of window ending at j+1
    rep(f"causal W={w}s hop 1s, last-1s max", t, idx)
    rep(f"causal W={w}s, skip first {int(w)-1} s (full ctx)", t[:, max(int(w) - 1, 0):], idx)

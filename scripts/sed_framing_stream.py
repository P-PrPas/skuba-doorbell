#!/usr/bin/env python
"""Framing probe on the first N chunks (2 h) of val_long: real-event recall at <=1 FA/h (harness grid search) per cached tag/lag. usage: sed_framing_stream.py MODEL TAG[:lag] ... (tags like p4 p10)"""
import sys; from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT / "src"))
from doorbell import eval as E
from doorbell.benchver import CACHE_ROOT
sig = lambda z: 1 / (1 + np.exp(-z.astype(np.float32)))
ev = E.load_events("val_long")
for spec in sys.argv[2:]:
    tag = spec
    t3 = np.load(CACHE_ROOT / f"sed_{sys.argv[1]}_{tag}/val_long_stream_tmax3.npy"); n = len(t3); e = ev[ev.off_g < n].reset_index(drop=True)
    for L in (0, 1, 2):
        s = sig(t3[:, 2 - L]).max(-1); r = E.grid_search(s, e, 1.0, n / 3600, ks=(1, 2, 3, 5))
        print(f"{sys.argv[1]} {tag} lag{L}: {n/3600:.1f} h, {len(e)} events ({E.real_mask(e).sum()} real): real recall {r['recall_real']:.3f} all {r['recall_all']:.3f} FA/h {r['fa_per_h']:.2f} k={r['k']}")

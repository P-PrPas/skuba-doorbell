#!/usr/bin/env python
"""Sanity: verify Doorbell/Ding-dong indices from the model's own class list and print top-5 strong classes (max over frames, sigmoid) on a few val
positives (real, clean) and hard negatives. usage: sed_sanity.py MODEL [n]"""
import sys
from pathlib import Path
import numpy as np, pandas as pd, soundfile as sf
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT / "src"))
from doorbell.models_sed import SED
from doorbell.benchver import BENCH
key = sys.argv[1]; n = int(sys.argv[2]) if len(sys.argv) > 2 else 5
s = SED(key, 4); print(key, "Doorbell idx", s.labels.index("Doorbell"), "Ding-dong idx", s.labels.index("Ding-dong"), "n classes", len(s.labels))
m = pd.read_csv(BENCH / "val/manifest.csv")
sets = {"real doorbell clean": m[(m.role == "doorbell") & (m.condition == "clean")].head(n), "hard negative clean": m[(m.role == "hard_negative") & (m.condition == "clean")].head(n)}
for nm, d in sets.items():
    print("==", nm)
    for _, r in d.iterrows():
        x, _ = sf.read(BENCH / "val/clips" / f"{r.item_id}.flac", dtype="float32")
        e, l = s.frames(x[None]); p = 1 / (1 + np.exp(-l[0])); mx = p.max(0); top = np.argsort(-mx)[:5]
        print(f"  {r.item_id} {r.source_class[:22]:22s} db={mx[s.tidx[0]]:.2f} dd={mx[s.tidx[1]]:.2f} | " + ", ".join(f"{s.labels[i][:16]} {mx[i]:.2f}" for i in top))

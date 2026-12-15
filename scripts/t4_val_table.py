#!/usr/bin/env python
"""Trial 4: val_union (val_long + val_long2, 36 h) operating point, real recall and FA attribution for score dirs (hop 1 s).  usage: t4_val_table.py NAME... -> results/trials/t4/val_table.json"""
import sys, json
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT / "src"))
from doorbell import t4heads as T
from doorbell.benchver import SCORES
VU = T.ValUnion.__new__(T.ValUnion)
from doorbell import eval as E
import pandas as pd
from doorbell.benchver import BENCH
VU.ev = E.load_events("val_union"); VU.dis = E.load_distractors("val_union"); VU.ign = E.knock_ign("val_union"); VU.rm = E.real_mask(VU.ev)
s2 = pd.read_csv(BENCH / "val_long2/stream/scenes.csv"); s2["start_s"] += E.UNION_SHIFT_S
VU.scenes = pd.concat([pd.read_csv(BENCH / "val_long/stream/scenes.csv"), s2], ignore_index=True)
out = {}
for n in sys.argv[1:]:
    s = np.concatenate([np.load(SCORES / n / "val_long_stream.npy"), np.load(SCORES / n / "val_long2_stream.npy")])
    b = VU.select(s); out[n] = b
    top = dict(list(b["fa_classes"].items())[:8])
    print(f"{n:28s} real recall {b['recall_real']:.3f} (long {b['recall_real_val_long']:.3f}/long2 {b['recall_real_val_long2']:.3f}) k={b['k']} thr={b['thr']:.4f} FA/h {b['fa_per_h']:.2f} ({b['fa']} FAs) top FA: {top}", flush=True)
p = ROOT / "results/trials/t4/val_table.json"; old = json.load(open(p)) if p.exists() else {}; old.update(out); json.dump(old, open(p, "w"), indent=1, default=float)

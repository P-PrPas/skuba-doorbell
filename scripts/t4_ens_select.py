#!/usr/bin/env python
"""Trial 4: select a logit-mean ensemble on val_long + val_long2 only (real recall @<=1 FA/h, harness post-processing grid).
usage: DOORBELL_BENCH=v2 t4_ens_select.py --members a=DIR b=DIR c=DIR:hop05 --combos "a:.75,b:.25" "a:.5,c:.5" ...  [--save NAME_OF_BEST_COMBO_DIR]
A member directory with suffix ':hop05' (hop 0.5 s score files, e.g. cnn14_zs) is subsampled [1::2] to hop 1 s.  Prints one line per combo; writes results/trials/t4/ens_select.json."""
import argparse, json, sys
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT / "src"))
from doorbell import t4heads as T
ap = argparse.ArgumentParser(); ap.add_argument("--members", nargs="+", required=True); ap.add_argument("--combos", nargs="+", required=True); ap.add_argument("--out", default="results/trials/t4/ens_select.json"); ap.add_argument("--curated", action="store_true", help="select on CURATED val_union recall (Trial 5)")
a = ap.parse_args()
lg = lambda p: np.log(np.clip(p, 1e-6, 1 - 1e-6) / (1 - np.clip(p, 1e-6, 1 - 1e-6)))
M = {}
for m in a.members:
    k, v = m.split("="); hop05 = v.endswith(":hop05"); d = Path(v.replace(":hop05", ""))
    x = np.concatenate([np.load(d / "val_long_stream.npy"), np.load(d / "val_long2_stream.npy")])
    M[k] = lg(x[1::2] if hop05 else x)
VU = T.ValUnion.__new__(T.ValUnion)
from doorbell import eval as E
VU.ev = E.load_events("val_union"); VU.dis = E.load_distractors("val_union"); VU.ign = E.knock_ign("val_union"); VU.rm = E.real_mask(VU.ev)
from doorbell.curation import curated_mask
VU.cm = curated_mask(VU.ev)
import pandas as pd
from doorbell.benchver import BENCH
s2 = pd.read_csv(BENCH / "val_long2/stream/scenes.csv"); s2["start_s"] += E.UNION_SHIFT_S
VU.scenes = pd.concat([pd.read_csv(BENCH / "val_long/stream/scenes.csv"), s2], ignore_index=True)
res = []
for c in a.combos:
    w = {p.split(":")[0]: float(p.split(":")[1]) for p in c.split(",")}
    z = sum(w[k] * M[k] for k in w) / sum(w.values()); sc = 1 / (1 + np.exp(-z))
    b = VU.select(sc, curated=a.curated); b["combo"] = c; res.append(b)
    print(f"{c:40s} val_union curated {b['recall_cur']:.3f} real {b['recall_real']:.3f} (long {b['recall_real_val_long']:.3f}/long2 {b['recall_real_val_long2']:.3f}) k={b['k']} thr={b['thr']:.4f} FA/h {b['fa_per_h']:.2f}", flush=True)
json.dump(res, open(ROOT / a.out, "w"), indent=1, default=float)

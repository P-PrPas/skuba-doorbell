#!/usr/bin/env python
"""val_long-only stream analysis of score dirs in results/scores_v2/NAME/val_long_stream.npy (hop 1 s): real-event recall at <=1 FA/h (grid over k, thr as in the harness),
FA attribution by overlapping distractor class/role, and per-event real-peak stats.  usage: DOORBELL_BENCH=v2 stream_val.py NAME [NAME...] [--fa]"""
import sys, json
from pathlib import Path
import numpy as np, pandas as pd
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT / "src"))
from doorbell import eval as E
from doorbell.benchver import SCORES
fa_detail = "--fa" in sys.argv; names = [n for n in sys.argv[1:] if not n.startswith("--")]
ev = E.load_events("val_long"); ign = E.knock_ign("val_long"); dis = E.load_distractors("val_long"); rm = E.real_mask(ev)
for n in names:
    sc = np.load(SCORES / n / "val_long_stream.npy"); hours = len(sc) / 3600
    b = E.grid_search(sc, ev, 1.0, hours, ign=ign)
    d = E.detect(E.smooth(sc, b["k"]), b["thr"], 1.0)
    hit, lat, fa, used = E.match(d, ev.on_g.values, ev.off_g.values, ign=ign, return_used=True)
    fa_t = d[~used]
    cls = []
    for t in fa_t:
        m = dis[(dis.on_g <= t) & (dis.off_g + E.TOL_S >= t)]
        cls.append(";".join(m.source_class.astype(str)) if len(m) else "-")
    # per real event peak of raw score in [on, off+1] ; background level: 99.9th pct of score
    pk = np.array([sc[int(a):int(b_ + E.TOL_S) + 1].max() if int(a) < len(sc) else 0 for a, b_ in zip(ev.on_g, ev.off_g)])
    print(f"{n}: k={b['k']} thr={b['thr']:.3f} real_recall={b['recall_real']:.3f} (n={rm.sum()}) all={b['recall_all']:.3f} synth={b['recall_synth']:.3f} FA={b['fa']} ({b['fa_per_h']:.2f}/h) lat={b['lat_median']:.2f}"
          f"  | real-event peak median {np.median(pk[rm]):.3f} p25 {np.percentile(pk[rm],25):.3f}; score p99.9 {np.quantile(sc,0.999):.3f} p99.99 {np.quantile(sc,0.9999):.4f}; frac score>0.5 {np.mean(sc>0.5):.5f}")
    print("   FA classes:", pd.Series(cls).value_counts().to_dict())
    if fa_detail: print("   FA times:", [round(x) for x in fa_t])

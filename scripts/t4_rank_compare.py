#!/usr/bin/env python
"""Trial 4: how much do the rankings of the existing rows change between the 12 h val_long and the 36 h val_long + val_long2 tuning stream?
For each score dir: best real-event recall at <=1 FA/h (post-processing grid as in the harness) on val_long (12 h), val_long2 (24 h) and the union (36 h), plus the val_long2 recall of the val_long-tuned
operating point (out-of-sample transfer: recall and FA/h).  Writes results/trials/t4/rank_compare.json and prints a table + Spearman/Kendall between the 12 h and 36 h rankings.
usage: DOORBELL_BENCH=v2 t4_rank_compare.py NAME[:hop] ..."""
import sys, json
from pathlib import Path
import numpy as np, pandas as pd
from scipy.stats import spearmanr, kendalltau
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT / "src"))
from doorbell import eval as E
from doorbell.benchver import SCORES
ev1, ev2, evu = E.load_events("val_long"), E.load_events("val_long2"), E.load_events("val_union")
rows = []
for spec in sys.argv[1:]:
    n, hop = (spec.split(":") + ["1.0"])[:2]; hop = float(hop)
    s1, s2 = np.load(SCORES / n / "val_long_stream.npy"), np.load(SCORES / n / "val_long2_stream.npy"); su = np.concatenate([s1, s2])
    h1, h2 = len(s1) * hop / 3600, len(s2) * hop / 3600
    b1 = E.grid_search(s1, ev1, hop, h1); b2 = E.grid_search(s2, ev2, hop, h2); bu = E.grid_search(su, evu, hop, h1 + h2)
    x = E.evaluate_pp(s2, ev2, hop, b1["k"], b1["thr"], h2)   # val_long-tuned op. applied to val_long2 (out of sample)
    rows.append(dict(model=n, r12=b1["recall_real"], fa12=b1["fa_per_h"], r_vl2=b2["recall_real"], fa_vl2=b2["fa_per_h"], r36=bu["recall_real"], fa36=bu["fa_per_h"], k36=bu["k"], thr36=bu["thr"],
                     vl2_at_vl_op_recall=x["recall_real"], vl2_at_vl_op_fa=x["fa_per_h"]))
    print(rows[-1], flush=True)
d = pd.DataFrame(rows); d["rank12"] = d.r12.rank(ascending=False, method="min"); d["rank36"] = d.r36.rank(ascending=False, method="min"); d["rank_vl2"] = d.r_vl2.rank(ascending=False, method="min")
print(d.round(3).to_string())
print("Spearman 12h vs 36h", spearmanr(d.r12, d.r36)[0], "Kendall", kendalltau(d.r12, d.r36)[0], "| 12h vs val_long2", spearmanr(d.r12, d.r_vl2)[0], "| val_long2 vs 36h", spearmanr(d.r_vl2, d.r36)[0])
d.to_csv(ROOT / "results/trials/t4/rank_compare.csv", index=False)

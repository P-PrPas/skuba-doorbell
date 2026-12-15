#!/usr/bin/env python
"""Stream diagnostics at the val-chosen operating point: false-alarm attribution (overlapping distractor class / scene kind) and
frame-timing alignment (peak of raw score vs event onset). usage: diagnose_stream.py NAME HOP_S [split=test]"""
import sys, json
from pathlib import Path
import numpy as np, pandas as pd
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT / "src"))
from doorbell import eval as E
name, hop = sys.argv[1], float(sys.argv[2]); split = sys.argv[3] if len(sys.argv) > 3 else "test"
rep = json.load(open(ROOT / "results" / "v1" / name / "report.json"))["stream"]["chosen_on_val"]
sc = np.load(ROOT / "results/scores" / name / f"{split}_stream.npy")
ev = E.load_events(split); hours = len(sc) * hop / 3600
d = E.detect(E.smooth(sc, rep["k"]), rep["thr"], hop)
hit, lat, fa = E.match(d, ev.on_g.values, ev.off_g.values)
print(f"{name} {split}: k={rep['k']} thr={rep['thr']:.4f} recall={hit.mean():.3f} FA={fa} ({fa/hours:.2f}/h) lat_median={np.nanmedian(lat) if hit.any() else float('nan'):.2f}")
# FA attribution
used = np.zeros(len(d), bool)
for a, b in zip(ev.on_g, ev.off_g): used |= (d >= a) & (d <= b + E.TOL_S)
dis = pd.read_csv(E.BENCH / split / "stream/distractors.csv"); dis["on_g"] = dis.chunk_idx * 600 + dis.onset_s; dis["off_g"] = dis.chunk_idx * 600 + dis.offset_s
scn = pd.read_csv(E.BENCH / split / "stream/scenes.csv")
rows = []
for t in d[~used]:
    m = dis[(dis.on_g - 0.0 <= t) & (dis.off_g + 0.5 >= t)]
    k = scn[(scn.start_s <= t)].iloc[-1].kind
    rows.append((round(t, 1), ";".join(m.source_class.astype(str)) or "-", ";".join(m.role) or "-", k))
fa_df = pd.DataFrame(rows, columns=["t", "distractor_class", "role", "scene"])
print(fa_df.to_string() if len(fa_df) <= 40 else fa_df.head(40).to_string())
if len(fa_df):
    print("FA by distractor class:", fa_df.distractor_class.value_counts().to_dict()); print("FA by scene:", fa_df.scene.value_counts().to_dict())
# alignment: argmax of raw (k=1) score in [on-1, off+2] vs onset, for events whose peak is in the top half of event peaks
pk = []
for a, b in zip(ev.on_g, ev.off_g):
    i0, i1 = int(max(a - 1, 0) / hop), int((b + 2) / hop)
    seg = sc[i0:i1 + 1]; j = int(np.argmax(seg)); pk.append((seg[j], (i0 + j + 1) * hop - a))
pk = np.array(pk); top = pk[pk[:, 0] >= np.median(pk[:, 0])]
print(f"alignment: peak-time minus onset, top-half-by-peak events (n={len(top)}): median {np.median(top[:,1]):.2f}s  IQR [{np.percentile(top[:,1],25):.2f},{np.percentile(top[:,1],75):.2f}]  (event dur median {np.median(ev.off_g-ev.on_g):.2f}s)")

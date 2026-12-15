#!/usr/bin/env python
"""Trial 5 diagnostics for one scored row (results/scores_v2/NAME) at the CURATED val_union-tuned operating point (test only for reporting):
per-subtype recall, curated sources never detected (Freesound name / AudioSet ytid, subtype, #events, SNR range), stream recall by SNR bucket (real, curated).
usage: DOORBELL_BENCH=v2 t5_diagnose.py NAME [--out results/trials/t5/diag_NAME.md]"""
import argparse, sys, json
from pathlib import Path
import numpy as np, pandas as pd
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT / "src"))
from doorbell import eval as E, curated_eval as C
from doorbell.curation import event_subtypes, curated_mask
ap = argparse.ArgumentParser(); ap.add_argument("name"); ap.add_argument("--out", default=None); a = ap.parse_args()
vs, ts, hop = C.load_scores(a.name); ev_v, ev_t = E.load_events("val_union"), E.load_events("test")
cm_v = curated_mask(ev_v); b = E.grid_search(vs, ev_v, hop, len(vs) * hop / 3600, tune_mask=cm_v)
r = E.evaluate_pp(ts, ev_t, hop, b["k"], b["thr"], len(ts) * hop / 3600); hit = r["hit"]
st = event_subtypes(ev_t).values; cm = curated_mask(ev_t); rm = E.real_mask(ev_t); snr = ev_t.snr_db.values
meta = pd.read_csv(ROOT / "results/curation/doorbell_subtypes.csv"); meta = meta[meta.source.isin(["fsd50k", "audioset"])].set_index("path")
out = [f"# Diagnostics: {a.name}\n", f"curated-tuned op point k={b['k']} thr={b['thr']:.4f}; test FA/h {r['fa_per_h']:.2f}; curated recall {hit[cm].mean():.3f} ({hit[cm].sum()}/{cm.sum()} events); official real recall {hit[rm].mean():.3f}\n"]
out.append("## Per-subtype recall (test events)\n\n| subtype | hit/n events | recall | n sources | sources hit |\n|--|--|--|--|--|")
src = ev_t.source.values
for s in C.SUBTYPES:
    m = st == s
    if m.any(): out.append(f"| {s} | {hit[m].sum()}/{m.sum()} | {hit[m].mean():.3f} | {len(set(src[m]))} | {len(set(src[m & hit]))} |")
out.append("\n## Stream recall by SNR bucket (event-level)\n\n| SNR dB | real n | real recall | curated n | curated recall | synthetic n | synthetic recall |\n|--|--|--|--|--|--|--|")
for lo, hi in [(-5, 0), (0, 5), (5, 10), (10, 15), (15, 20)]:
    s = (snr >= lo) & (snr < hi); f = lambda m: (int((s & m).sum()), float(hit[s & m].mean()) if (s & m).any() else float("nan"))
    (nr, rr), (nc, rc), (ns, rs) = f(rm), f(cm), f(~rm)
    out.append(f"| [{lo},{hi}) | {nr} | {rr:.3f} | {nc} | {rc:.3f} | {ns} | {rs:.3f} |")
d = pd.DataFrame(dict(src=src, st=st, hit=hit, snr=snr, cond=ev_t.condition.values))[cm]
g = d.groupby("src").agg(subtype=("st", "first"), n_events=("hit", "size"), n_hit=("hit", "sum"), snr_min=("snr", "min"), snr_max=("snr", "max"), cond=("cond", lambda x: ",".join(sorted(set(x)))))
miss = g[g.n_hit == 0].copy()
def nm(p):
    p = p.split(":", 1)[1]; r_ = meta.loc[p] if p in meta.index else None
    if r_ is None: return p
    return f"{r_['name']} [{r_['id']}] tags={r_['tags']}" if r_['source'] == "fsd50k" else f"ytid {r_['id']}"
miss["name"] = [nm(p) for p in miss.index]
out.append(f"\n## Curated test sources never detected: {len(miss)} of {len(g)} curated sources ({int(miss.n_events.sum())} of {len(d)} events)\n\n| subtype | source | events | SNR range | name / tags |\n|--|--|--|--|--|")
for p, x in miss.sort_values(["subtype", "name"]).iterrows(): out.append(f"| {x.subtype} | {p.split(':',1)[1].split('/')[-1]} | {x.n_events} | {x.snr_min:.0f}..{x.snr_max:.0f} | {str(x['name'])[:110]} |")
out.append("\n## Source-level detection (any event hit) by subtype\n\n| subtype | sources detected / total |\n|--|--|")
for s, x in g.groupby("subtype"): out.append(f"| {s} | {(x.n_hit > 0).sum()}/{len(x)} |")
txt = "\n".join(out) + "\n"; print(txt)
if a.out: Path(a.out).parent.mkdir(parents=True, exist_ok=True); Path(a.out).write_text(txt)

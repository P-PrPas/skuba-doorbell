#!/usr/bin/env python
"""Zero-shot clip-level comparison of cached taggers on val/test clips (optionally the common subset when a cache was built with --stride).
usage: zeroshot_clips.py beats ast panns [--out results/trials/t2_zeroshot_clips.md]
Score = max over frames of max(P[Doorbell], P[Ding-dong]) from cached logits; threshold = FPR 1% over all val negatives (as the harness)."""
import argparse, json, sys
from pathlib import Path
import numpy as np, pandas as pd
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT / "src"))
from doorbell import eval as E
from doorbell.heads import CACHE_ROOT, doorbell_idx, sigmoid

ap = argparse.ArgumentParser(); ap.add_argument("models", nargs="+"); ap.add_argument("--out", default=None); a = ap.parse_args()
di = doorbell_idx()
man = {s: pd.read_csv(E.BENCH / s / "manifest.csv") for s in ("val", "test")}
sc, idxs = {}, {}
for m in a.models:
    for s in ("val", "test"):
        lg = np.load(CACHE_ROOT / m / f"{s}_clips_logit.npy", mmap_mode="r")
        ip = CACHE_ROOT / m / f"{s}_clips_idx.npy"
        idxs[m, s] = np.load(ip) if ip.exists() else np.arange(len(lg))
        sc[m, s] = sigmoid(np.asarray(lg[..., di], np.float32)).max(-1)  # [N,F]
# common subset
common = {s: sorted(set.intersection(*[set(idxs[m, s]) for m in a.models])) for s in ("val", "test")}
rows, extra = [], {}
for m in a.models:
    rep = {}
    rs = {}
    for s in ("val", "test"):
        pos = {i: k for k, i in enumerate(idxs[m, s])}
        rs[s] = sc[m, s][[pos[i] for i in common[s]]]
    mv, mt = man["val"].iloc[common["val"]].reset_index(drop=True), man["test"].iloc[common["test"]].reset_index(drop=True)
    rep = E.clip_report(rs["val"], mv, rs["test"], mt)
    h = rep["vs_hard"]
    rows.append(dict(model=m, n_val=len(mv), n_test=len(mt), auprc_hard=round(h["auprc"], 3), rec1_hard=round(h["recall_at_fpr1"], 3), auroc_hard=round(h["auroc"], 3),
                     auprc_all=round(rep["vs_all"]["auprc"], 3), rec_real=rep["recall_by_source"].get("real"), rec_synth=rep["recall_by_source"].get("synthetic_unseen"),
                     rec_snr0=rep["recall_snr0"], rec_clean=rep["recall_by_condition"].get("clean")))
    extra[m] = dict(by_corpus=rep["recall_by_corpus"], by_cond=rep["recall_by_condition"], by_src_cond=rep["recall_by_source_condition"],
                    worst_neg=rep["fpr_by_negative_class_top"])
    # val-only metric (val clips as 'test' split role): AUPRC hard on val
    cs = rs["val"].max(1); y = mv.label.values; hard = mv.role.isin(["hard_negative", "knock"]).values
    rows[-1]["val_auprc_hard"] = round(E.auprc(cs[y == 1], cs[hard]), 3)
df = pd.DataFrame(rows); print(df.to_string())
for m in a.models: print(m, json.dumps(extra[m]["by_corpus"]), json.dumps(extra[m]["by_cond"]))
if a.out:
    L = ["# Trial 2 step 1: zero-shot clip-level (common subset: val %d / test %d clips)" % (len(common["val"]), len(common["test"])), "", df.to_markdown(index=False), ""]
    for m in a.models:
        L += [f"## {m}", "by corpus: " + json.dumps(extra[m]["by_corpus"]), "", "by source/condition: " + json.dumps(extra[m]["by_src_cond"]), "", "worst negative classes: " + json.dumps(extra[m]["worst_neg"]), ""]
    Path(a.out).write_text("\n".join(L))

#!/usr/bin/env python
"""Model-selection protocol (Trial 2, step 3): grouped 5-fold CV over source groups of the training mixture + val clips.
For each head config: train K times on the windows of the other folds (fixed epoch budget, no early stopping on held-out data), score the held-out
fold windows (real full positives vs hard/knock negatives, per-fold AUPRC/recall@1%FPR averaged), then train once on all windows and score the
val clips (AUPRC vs hard negatives, positives = real + unseen-family synth). selection_score = mean(CV AUPRC real-hard, val AUPRC sel).
usage: cv_select.py --backbone panns|beats|ast --train-dir data/cache/trainmix/v1 --configs lr_emb mlp_1 ... [--out results/trials/t2_cv_panns.csv] [--save-full]
Config names are defined in CONFIGS below ('orig' = zero-shot classifier, no training)."""
import argparse, json, sys, time
from pathlib import Path
import numpy as np, pandas as pd
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT / "src"))
from doorbell import eval as E
from doorbell import headtrain as H
from doorbell.heads import load_feats, doorbell_idx, sigmoid

CONFIGS = {
    "lr_emb": dict(feats="emb", wd=1e-4, epochs=13),
    "lr_emb_logit": dict(feats="emb+logit", wd=1e-4, epochs=4),
    "mlp_1": dict(feats="emb", hidden=(512, 256), drop=0.5, in_drop=0.2, wd=1e-2, epochs=13),
    "mlp_0": dict(feats="emb", hidden=(512,), drop=0.5, in_drop=0.2, wd=1e-2, epochs=12),
    "lr_res": dict(feats="emb+logit", residual=True, wd=1e-4, epochs=6),
    "lr_res_ls": dict(feats="emb+logit", residual=True, wd=1e-4, epochs=6, label_smooth=0.1),
    "mlp_res": dict(feats="emb+logit", residual=True, hidden=(512,), drop=0.5, in_drop=0.2, wd=1e-2, epochs=8),
    "mlp_res_mix": dict(feats="emb+logit", residual=True, hidden=(512,), drop=0.5, in_drop=0.2, wd=1e-2, epochs=8, mixup=0.4, label_smooth=0.05),
    "mlp_mix": dict(feats="emb", hidden=(512,), drop=0.5, in_drop=0.2, wd=1e-2, epochs=12, mixup=0.4, label_smooth=0.05),
    "mlp2_mix": dict(feats="emb", hidden=(512, 256), drop=0.5, in_drop=0.2, wd=1e-2, epochs=12, mixup=0.4, label_smooth=0.05),
    "lr_res_lo": dict(feats="emb+logit", residual=True, wd=1e-3, lr=1e-4, epochs=3),
    "lr_res_lo2": dict(feats="emb+logit", residual=True, wd=1e-3, lr=3e-5, epochs=4, label_smooth=0.05),
    "lr_res_lo_mix": dict(feats="emb+logit", residual=True, wd=1e-3, lr=1e-4, epochs=3, mixup=0.4),
    "mlp_res_lo": dict(feats="emb+logit", residual=True, hidden=(256,), drop=0.5, in_drop=0.3, wd=1e-1, lr=1e-4, epochs=4, mixup=0.4, label_smooth=0.05),
    "mlp_res_hn": dict(feats="emb+logit", residual=True, hidden=(512,), drop=0.5, in_drop=0.2, wd=1e-2, lr=3e-4, epochs=5, hn_w=3.0, label_smooth=0.05),
    "mlp_hn": dict(feats="emb", hidden=(512,), drop=0.5, in_drop=0.2, wd=1e-2, epochs=12, hn_w=3.0),
    "mlp_hn_ls": dict(feats="emb", hidden=(512,), drop=0.5, in_drop=0.2, wd=1e-2, epochs=12, hn_w=3.0, label_smooth=0.05),
    "mlp_res_hn2": dict(feats="emb+logit", residual=True, hidden=(512,), drop=0.5, in_drop=0.2, wd=1e-2, lr=3e-4, epochs=8, hn_w=3.0, label_smooth=0.05),
    "mlp_wide_hn": dict(feats="emb", hidden=(1024,), drop=0.5, in_drop=0.3, wd=1e-2, epochs=12, hn_w=3.0),
    "mlp_long": dict(feats="emb", hidden=(512,), drop=0.5, in_drop=0.2, wd=1e-2, epochs=20),
    "lr_ls": dict(feats="emb", wd=1e-4, epochs=10, label_smooth=0.1),
    "lr_mix": dict(feats="emb", wd=1e-4, epochs=10, mixup=0.4),
}
ap = argparse.ArgumentParser()
ap.add_argument("--backbone", required=True); ap.add_argument("--train-dir", required=True); ap.add_argument("--configs", nargs="+", required=True)
ap.add_argument("--k", type=int, default=5); ap.add_argument("--threads", type=int, default=4); ap.add_argument("--out", default=None)
ap.add_argument("--save-full", action="store_true", help="save the all-data head to data/heads/{backbone}_{config}.npz")
ap.add_argument("--max-n", type=int, default=0, help="use only the first N windows (embedded subset)")
a = ap.parse_args()

Etr, Ltr, M = H.load_train(a.train_dir)
if a.max_n: Etr, Ltr, M = Etr[:a.max_n], Ltr[:a.max_n], M.iloc[:a.max_n]
y = M.label.values; roles = M.role.values
grp = H.window_groups(M); fold = H.fold_ids(grp, a.k)
print(f"{len(M)} windows, {len(set(grp))} groups, fold sizes {np.bincount(fold).tolist()}, real-pos per fold "
      f"{[int(H.real_pos_mask(M)[fold == k].sum()) for k in range(a.k)]}", flush=True)
mv = pd.read_csv(E.BENCH / "val/manifest.csv")
Ev, Lv = load_feats("val_clips", mmap=False, backbone=a.backbone)
Ev, Lv = np.asarray(Ev), np.asarray(Lv)
iv = Path(ROOT / f"data/cache/{a.backbone}/val_clips_idx.npy")
if iv.exists(): mv = mv.iloc[np.load(iv)].reset_index(drop=True)

rows = []
for name in a.configs:
    t0 = time.time()
    if name == "orig":
        di = doorbell_idx()
        sf = lambda Ee, Le: sigmoid(np.asarray(Le, np.float32)[..., di]).max(-1)
        per = [H.window_metrics(sf(Etr[fold == k], Ltr[fold == k]), M, np.flatnonzero(fold == k)) for k in range(a.k)]
        full = H.val_clip_metrics(sf, Ev, Lv, mv)
    else:
        cfg = dict(CONFIGS[name]); per = []
        for k in range(a.k):
            tr, te = fold != k, fold == k
            f = H.fit(Etr[tr], Ltr[tr], y[tr], roles=roles[tr], threads=a.threads, seed=k, **cfg)
            per.append(H.window_metrics(f["score_fn"](Etr[te], Ltr[te]), M, np.flatnonzero(te)))
        f = H.fit(Etr, Ltr, y, roles=roles, threads=a.threads, seed=99, **cfg)
        full = H.val_clip_metrics(f["score_fn"], Ev, Lv, mv)
        if a.save_full:
            Path(ROOT / "data/heads").mkdir(exist_ok=True); H.export(ROOT / f"data/heads/{a.backbone}_{name}.npz", f)
    cv = {k: float(np.mean([p[k] for p in per])) for k in ("auprc_real", "rec1_real", "auprc_allpos")}
    cv_sd = float(np.std([p["auprc_real"] for p in per]))
    r = dict(backbone=a.backbone, config=name, cv_auprc_real=round(cv["auprc_real"], 4), cv_auprc_sd=round(cv_sd, 4), cv_rec1_real=round(cv["rec1_real"], 4),
             cv_auprc_allpos=round(cv["auprc_allpos"], 4), val_auprc_hard=round(full["val_auprc_hard"], 4), val_auprc_sel=round(full["val_auprc_sel"], 4), val_rec1_sel=round(full["val_rec1_sel"], 4),
             selection_score=round(0.5 * (cv["auprc_real"] + full["val_auprc_sel"]), 4), secs=round(time.time() - t0))
    print(json.dumps(r), flush=True); rows.append(r)
df = pd.DataFrame(rows); print(df.to_string())
if a.out:
    p = Path(a.out)
    if p.exists(): df = pd.concat([pd.read_csv(p), df]).drop_duplicates(["backbone", "config"], keep="last")
    df.to_csv(p, index=False)

#!/usr/bin/env python
"""Trial 4 (a): round-based hard-negative mining for BEATs-2 s + MLP head. TRAIN-split material only for training/mining; selection by real-event recall @<=1 FA/h on val_long+val_long2.
Round 0 = head on trainmix v1 + Trial-4 extra windows (no mining).  Round r: score the 48 h negative-only mining stream with the round r-1 head, take the top-K false-alarm frames
(NMS 3 s), add their embeddings (+ neighbours +-1 s) as negatives with weight hn_w to the training set (cumulative), retrain from scratch.
usage: DOORBELL_BENCH=v2 t4_head_rounds.py --tag A --rounds 3 --K 4000 --hn-w 5 [--topk-frac 0.05 --topk-lam 1.0] [--device cuda:1]"""
import argparse, json, sys, time
from pathlib import Path
import numpy as np, pandas as pd
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT / "src"))
from doorbell import t4heads as T
from doorbell import eval as E
from doorbell.benchver import SCORES

ap = argparse.ArgumentParser()
ap.add_argument("--tag", required=True); ap.add_argument("--rounds", type=int, default=3); ap.add_argument("--K", type=int, default=4000); ap.add_argument("--hn-w", type=float, default=5.0)
ap.add_argument("--topk-frac", type=float, default=0.0); ap.add_argument("--topk-lam", type=float, default=0.0); ap.add_argument("--device", default="cuda:1"); ap.add_argument("--seed", type=int, default=0)
ap.add_argument("--no-extra", action="store_true"); ap.add_argument("--curated", action="store_true", help="Trial 5 metadata curation of train positives"); ap.add_argument("--neigh", type=int, default=1)
a = ap.parse_args()
t0 = time.time()
Eb, yb, rb, wb = T.load_base(a.curated); Ex, yx, rx, wx, _ = T.load_extra(curated=a.curated)
if a.no_extra: Ex, yx, rx, wx = Ex[:0], yx[:0], rx[:0], wx[:0]
E0, y0 = np.concatenate([Eb, Ex]), np.concatenate([yb, yx]); q0 = np.concatenate([wb, wx])
pw = float((y0 == 0).sum() / (y0 == 1).sum()); w0 = np.where(y0 == 1, pw * q0, 1.0).astype(np.float32)
print(f"train: base {len(Eb)} extra {len(Ex)}  pos {int(y0.sum())} pos_weight {pw:.2f}", flush=True)
M = np.load(ROOT / "data/cache/mining/beats_w2/mine_neg_stream_emb.npy", mmap_mode="r"); M = np.asarray(M)
dis = pd.read_csv(ROOT / "data/mining/mine_neg/stream/distractors.csv"); dis["on_g"] = dis.chunk_idx * 600 + dis.onset_s; dis["off_g"] = dis.chunk_idx * 600 + dis.offset_s
scn = pd.read_csv(ROOT / "data/mining/mine_neg/stream/scenes.csv")
VU = T.ValUnion(); print("val_union loaded", VU.emb.shape, f"{time.time()-t0:.0f}s", flush=True)
hours_m = len(M) / 3600
res, mined = [], np.zeros(0, int)
head = None
for r in range(a.rounds + 1):
    info = dict(round=r, tag=a.tag)
    if r > 0:
        sm = T.score(head, M, a.device)
        fr = T.mine_frames(sm, a.K)
        cls = T.attribute_mined(fr, dis, scn)
        info.update(mined_top_score=float(sm[fr[0]]), mined_min_score=float(sm[fr[-1]]), mined_classes_top=pd.Series(cls).value_counts().head(12).to_dict(),
                    mine_fa_per_h_at_0p97=float((sm >= 0.97).sum() / hours_m), mine_frames_ge_0p9=int((sm >= 0.9).sum()))
        add = np.unique(np.clip(np.concatenate([fr + d for d in range(-a.neigh, a.neigh + 1)]), 0, len(M) - 1))
        mined = np.union1d(mined, add)
        info["n_mined_total"] = int(len(mined))
        print(f"[r{r}] mined {len(fr)} frames (+neighbours -> {len(add)}), cumulative {len(mined)}; score range {sm[fr[0]]:.3f}..{sm[fr[-1]]:.3f}; classes {info['mined_classes_top']}", flush=True)
    Etr = np.concatenate([E0, M[mined]]) if len(mined) else E0
    ytr = np.concatenate([y0, np.zeros(len(mined), np.float32)]); wtr = np.concatenate([w0, np.full(len(mined), a.hn_w, np.float32)])
    head = T.train_head(Etr, ytr, wtr, a.device, seed=a.seed, topk_frac=a.topk_frac, topk_lam=a.topk_lam)
    name = f"t4_head_{a.tag}_r{r}"
    T.export(ROOT / f"data/heads/{name}.npz", head)
    sc = T.score(head, VU.emb, a.device)
    sd = SCORES / name; sd.mkdir(parents=True, exist_ok=True); np.save(sd / "val_long_stream.npy", sc[:43200]); np.save(sd / "val_long2_stream.npy", sc[43200:])
    sel = VU.select(sc, curated=a.curated)
    info.update(name=name, val=sel, mine_fa_per_h_at_val_thr=float((T.score(head, M, a.device) >= sel["thr"]).sum() / hours_m), secs=time.time() - t0)
    print(f"[r{r}] {name}: val_union curated recall {sel['recall_cur']:.3f} real {sel['recall_real']:.3f} (long {sel['recall_real_val_long']:.3f} / long2 {sel['recall_real_val_long2']:.3f}) k={sel['k']} thr={sel['thr']:.4f} FA/h {sel['fa_per_h']:.2f}  FA classes {sel['fa_classes']}  {time.time()-t0:.0f}s", flush=True)
    res.append(info); json.dump(res, open(ROOT / f"results/trials/t4/heads_{a.tag}.json", "w"), indent=1, default=float)

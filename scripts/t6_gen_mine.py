#!/usr/bin/env python
"""Trial 6 distillation data (b): teacher over the 48 h negative-only TRAIN mining stream (data/mining/mine_neg/stream, 288 x 600 s chunks).
 stage score : exact causal stream teacher scores -> data/distill/mine_scores.npz  (tz [172800] ensemble logit, tparts [172800,P], per second)
 stage cut   : 10 s windows [s, s+10) cut inside a chunk, targets = stream scores of seconds s..s+9 (exact causal teacher values), same shard format as t6_gen_mix
               (gt = 0).  Selection: top-scoring frames (NMS 6 s, peak placed at a random bin of the window), random windows, and medium-score (teacher logit quantile 95-99.9 %) windows.
usage: t6_gen_mine.py score --device cuda:1 | cut [--n-top 7000 --n-rand 7000 --n-mid 4000]"""
import argparse, json, sys, time, os
from pathlib import Path
import numpy as np, soundfile as sf
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT / "src"))
ap = argparse.ArgumentParser(); ap.add_argument("stage", choices=["score", "cut"]); ap.add_argument("--device", default="cuda:1"); ap.add_argument("--spec", default="t4")
ap.add_argument("--n-top", type=int, default=7000); ap.add_argument("--n-rand", type=int, default=7000); ap.add_argument("--n-mid", type=int, default=4000); ap.add_argument("--seed", type=int, default=77)
a = ap.parse_args()
D = ROOT / "data/mining/mine_neg/stream"; OUT = ROOT / "data/distill"; files = sorted(D.glob("chunk_*.flac"))
if a.stage == "score":
    from doorbell.teacher import Teacher
    T = Teacher(a.spec, a.device); Z, P = [], []; t0 = time.time()
    for i, f in enumerate(files):
        x, sr = sf.read(str(f), dtype="float32"); assert sr == 16000
        z, parts = T.stream(x, members=True); Z.append(z); P.append(np.stack([parts[n] for n in sorted(parts)], 1))
        if i % 20 == 0: print(i, len(files), len(x) / 16000, f"{time.time()-t0:.0f}s", flush=True)
    np.savez(OUT / "mine_scores.npz", tz=np.concatenate(Z), tparts=np.concatenate(P), parts=json.dumps(sorted(parts)), nsec=np.array([len(z) for z in Z])); print("done")
else:
    z = np.load(OUT / "mine_scores.npz"); tz, tp, nsec = z["tz"], z["tparts"], z["nsec"]; off = np.concatenate([[0], np.cumsum(nsec)])
    rng = np.random.default_rng(a.seed); N = len(tz)
    def nms_top(k, nms=6):
        order = np.argsort(-tz, kind="stable"); taken = np.zeros(N, bool); out = []
        for i in order:
            if len(out) >= k: break
            if taken[max(i - nms + 1, 0):i + nms].any(): continue
            taken[i] = True; out.append(int(i))
        return np.array(out)
    top = nms_top(a.n_top); q99, q999 = np.quantile(tz, [0.95, 0.999]); midpool = np.flatnonzero((tz >= q99) & (tz < q999))
    mid = rng.choice(midpool, a.n_mid, replace=False); rnd = rng.choice(N, a.n_rand, replace=False)
    sel = [(int(f), "top") for f in top] + [(int(f), "mid") for f in mid] + [(int(f), "rand") for f in rnd]
    wins = []
    for f, kind in sel:
        c = int(np.searchsorted(off, f, side="right") - 1); lo, hi = off[c], off[c + 1]       # chunk c covers seconds [lo, hi)
        u = int(rng.integers(1, 10)) if kind != "rand" else int(rng.integers(0, 10))          # bin position of the frame in the window
        s = int(np.clip(f - u, lo, hi - 10)); wins.append((c, s - lo, s, kind))
    print(f"selected {len(wins)} windows; top thr logit {tz[top].min():.2f}; q95 {q99:.2f} q99.9 {q999:.2f}", flush=True)
    by = {}
    for j, (c, so, s_, kind) in enumerate(wins): by.setdefault(c, []).append(j)
    A = [None] * len(wins)
    for c in sorted(by):                                   # decode every chunk once
        x = sf.read(str(files[c]), dtype="int16")[0]
        for j in by[c]: A[j] = x[wins[j][1] * 16000:(wins[j][1] + 10) * 16000]
    perm = rng.permutation(len(wins)); SS = 1000; (OUT / "mine").mkdir(exist_ok=True)
    for k in range(0, (len(wins) + SS - 1) // SS):
        ids = perm[k * SS:(k + 1) * SS]; n = len(ids)
        M = [dict(role="mine_" + wins[j][3], chunk=int(wins[j][0]), start_s=int(wins[j][1]), snr=float("nan")) for j in ids]
        np.savez(OUT / "mine" / f"shard_{k:04d}.npz", audio=np.stack([A[j] for j in ids]), gt=np.zeros((n, 250), np.uint8), w=np.ones(n, np.float32),
                 tz=np.stack([tz[wins[j][2]:wins[j][2] + 10] for j in ids]).astype(np.float32), tparts=np.stack([tp[wins[j][2]:wins[j][2] + 10].T for j in ids]).astype(np.float32),
                 meta=json.dumps(M), parts=str(z["parts"])); print("shard", k, n, flush=True)

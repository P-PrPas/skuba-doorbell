#!/usr/bin/env python
"""Trial 6 iteration 2: student-driven hard-negative mining on the 48 h TRAIN mining stream. Runs the student (causal W=10, hop 1 s), takes the frames where the student exceeds the teacher by the most
(student logit - teacher logit; and top student scores), NMS 6 s, and cuts 10 s windows (peak at a random bin 1..9) with the exact stream-teacher targets (data/distill/mine_scores.npz).
usage: t6_student_mine.py --ckpt data/students/s1_mn10/last.pt --key frame_mn10 --n-top 6000 --n-gap 6000 --out data/distill/mine2"""
import argparse, json, sys, os
from pathlib import Path
import numpy as np, soundfile as sf
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT / "src"))
from doorbell.student import Student
ap = argparse.ArgumentParser(); ap.add_argument("--ckpt", required=True); ap.add_argument("--key", default="frame_mn10"); ap.add_argument("--device", default="cuda:0")
ap.add_argument("--n-top", type=int, default=6000); ap.add_argument("--n-gap", type=int, default=6000); ap.add_argument("--out", default="data/distill/mine2"); ap.add_argument("--seed", type=int, default=99); a = ap.parse_args()
D = ROOT / "data/distill"; OUT = ROOT / a.out; OUT.mkdir(parents=True, exist_ok=True); files = sorted((ROOT / "data/mining/mine_neg/stream").glob("chunk_*.flac"))
z = np.load(D / "mine_scores.npz"); tz, tp, nsec = z["tz"], z["tparts"], z["nsec"]; off = np.concatenate([[0], np.cumsum(nsec)])
S = Student(a.key, a.ckpt, a.device).eval(); sz = np.concatenate([S.stream(sf.read(str(f), dtype="float32")[0], W=10) for f in files]); assert len(sz) == len(tz)
np.save(OUT / "student_stream_logit.npy", sz.astype(np.float16)); rng = np.random.default_rng(a.seed)
def nms(sc, k, w=6):
    order = np.argsort(-sc, kind="stable"); taken = np.zeros(len(sc), bool); out = []
    for i in order:
        if len(out) >= k: break
        if taken[max(i - w + 1, 0):i + w].any(): continue
        taken[i] = True; out.append(int(i))
    return out
top = nms(sz, a.n_top); gap = nms(sz - tz, a.n_gap)
print(f"student stream FA/h at logit>=0: {(sz >= 0).sum() / 48:.1f}; top student logit {sz.max():.2f}; n_top {len(top)} (min logit {sz[top].min():.2f}) n_gap {len(gap)} (min gap {(sz-tz)[gap].min():.2f})", flush=True)
sel = {}
for f in top: sel[f] = "s_top"
for f in gap: sel.setdefault(f, "s_gap")
wins = []
for f, kind in sel.items():
    c = int(np.searchsorted(off, f, side="right") - 1); lo, hi = off[c], off[c + 1]; u = int(rng.integers(1, 10)); s = int(np.clip(f - u, lo, hi - 10)); wins.append((c, s - lo, s, kind))
by = {}
for j, w in enumerate(wins): by.setdefault(w[0], []).append(j)
A = [None] * len(wins)
for c in sorted(by):
    x = sf.read(str(files[c]), dtype="int16")[0]
    for j in by[c]: A[j] = x[wins[j][1] * 16000:(wins[j][1] + 10) * 16000]
perm = rng.permutation(len(wins)); SS = 1000
for k in range((len(wins) + SS - 1) // SS):
    ids = perm[k * SS:(k + 1) * SS]; n = len(ids)
    M = [dict(role="mine_" + wins[j][3], chunk=int(wins[j][0]), start_s=int(wins[j][1]), snr=float("nan")) for j in ids]
    np.savez(OUT / f"shard_{k:04d}.npz", audio=np.stack([A[j] for j in ids]), gt=np.zeros((n, 250), np.uint8), w=np.ones(n, np.float32), tz=np.stack([tz[wins[j][2]:wins[j][2] + 10] for j in ids]).astype(np.float32),
             tparts=np.stack([tp[wins[j][2]:wins[j][2] + 10].T for j in ids]).astype(np.float32), meta=json.dumps(M), parts=str(z["parts"]))
print("windows", len(wins))

#!/usr/bin/env python
"""Average (in logit space) cached score files of two models whose frame ends align (model A hop 0.5 -> every 2nd frame (index 1,3,..), model B hop 1.0).
usage: ensemble_scores.py --a results/scores/panns_cnn14_vl --b results/scores/X --out results/scores/NAME [--wa 0.5]
Clip files: A [N,20] -> A[:,1::2] [N,10]; B [N,10]. Streams: A[1::2] aligned with B (len(B) = len(A)//2)."""
import argparse, numpy as np
from pathlib import Path
ap = argparse.ArgumentParser(); ap.add_argument("--a"); ap.add_argument("--b"); ap.add_argument("--out"); ap.add_argument("--wa", type=float, default=0.5); a = ap.parse_args()
lg = lambda p: np.log(np.clip(p, 1e-6, 1 - 1e-6) / (1 - np.clip(p, 1e-6, 1 - 1e-6)))
sg = lambda z: 1 / (1 + np.exp(-z))
out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
for n in ("val_clips", "test_clips", "val_long_stream", "val_long2_stream", "test_stream"):
    if not (Path(a.a) / f"{n}.npy").exists(): continue
    A, B = np.load(Path(a.a) / f"{n}.npy"), np.load(Path(a.b) / f"{n}.npy")
    A = A[..., 1::2][..., : B.shape[-1]] if A.ndim == 2 and "clips" in n else A[1::2][: len(B)]
    assert A.shape == B.shape, (n, A.shape, B.shape)
    np.save(out / f"{n}.npy", sg(a.wa * lg(A) + (1 - a.wa) * lg(B)).astype(np.float32))
print("ok")

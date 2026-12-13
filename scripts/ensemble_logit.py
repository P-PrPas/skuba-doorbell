#!/usr/bin/env python
"""Logit-space weighted mean of score dirs with aligned frame ends (hop-0.5 dirs, e.g. cnn14_zs, are subsampled [1::2] to hop 1 s).
usage: ensemble_logit.py --out results/scores_v2/NAME --in DIR:W [DIR:W ...]"""
import argparse, numpy as np
from pathlib import Path
ap = argparse.ArgumentParser(); ap.add_argument("--out", required=True); ap.add_argument("--inp", nargs="+", required=True); a = ap.parse_args()
lg = lambda p: np.log(np.clip(p, 1e-6, 1 - 1e-6) / (1 - np.clip(p, 1e-6, 1 - 1e-6)))
out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
specs = [(Path(s.split(":")[0]), float(s.split(":")[1]) if ":" in s else 1.0) for s in a.inp]
for n in ("val_clips", "test_clips", "val_long_stream", "val_long2_stream", "test_stream"):
    if not all((d / f"{n}.npy").exists() for d, _ in specs): continue
    arrs = [np.load(d / f"{n}.npy") for d, _ in specs]
    L = min(x.shape[-1] if "clips" in n else (len(x) if x.shape[0] == len(arrs[0]) else len(x) // 2) for x in arrs)
    tgt = 10 if "clips" in n else None
    B = []
    for x in arrs:
        if "clips" in n: x = x[:, 1::2] if x.shape[1] == 20 else x
        else:
            ref = min(len(y) for y in arrs)
            x = x[1::2] if len(x) > ref * 1.5 else x
        B.append(x)
    m = min(x.shape[-1] if "clips" in n else len(x) for x in B)
    z = sum(w * lg(x[..., :m] if "clips" in n else x[:m]) for x, (_, w) in zip(B, specs)) / sum(w for _, w in specs)
    np.save(out / f"{n}.npy", (1 / (1 + np.exp(-z))).astype(np.float32)); print(n, z.shape)

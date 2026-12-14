#!/usr/bin/env python
"""Logit-mean ensemble score dir from member score dirs. usage: t5_make_ens.py OUT a=DIR:w b=DIR:w c=DIR:w:hop05 (hop05 members: hop 0.5 s -> every 2nd frame [1::2])"""
import sys, numpy as np
from pathlib import Path
lg = lambda p: np.log(np.clip(p, 1e-6, 1 - 1e-6) / (1 - np.clip(p, 1e-6, 1 - 1e-6))); sg = lambda z: 1 / (1 + np.exp(-z))
out = Path("results/scores_v2") / sys.argv[1]; out.mkdir(parents=True, exist_ok=True); mem = []
for m in sys.argv[2:]:
    p = m.split(":"); mem.append((Path(p[0]), float(p[1]), len(p) > 2))
for n in ("val_clips", "test_clips", "val_long_stream", "val_long2_stream", "test_stream"):
    zs = []
    for d, w, h in mem:
        x = np.load(d / f"{n}.npy")
        if h: x = x[..., 1::2] if "clips" in n else x[1::2]
        zs.append((w, lg(x)))
    L = min(z.shape[-1] if "clips" in n else len(z) for _, z in zs)
    zs = [(w, z[..., :L] if "clips" in n else z[:L]) for w, z in zs]
    assert len({z.shape for _, z in zs}) == 1, (n, [z.shape for _, z in zs])
    np.save(out / f"{n}.npy", sg(sum(w * z for w, z in zs) / sum(w for w, _ in zs)).astype(np.float32)); print(n, zs[0][1].shape)

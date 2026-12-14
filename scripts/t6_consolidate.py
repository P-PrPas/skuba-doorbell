#!/usr/bin/env python
"""Merge data/distill/{mix,mine}/shard_*.npz into data/distill/audio.npy (int16 memmap [N,160000]) + labels.npz (gt uint8 [N,250], w, tz [N,10], tparts, kind, meta). Idempotent."""
import json, sys, glob, os
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[1]; D = ROOT / os.environ.get("DISTILL_DIR", "data/distill")
files = sorted(glob.glob(str(D / "mix/shard_*.npz"))) + sorted(glob.glob(str(D / "mine/shard_*.npz")))
sizes = []
for f in files:
    z = np.load(f); sizes.append(len(z["w"]))
N = sum(sizes); print(len(files), "shards", N, "windows")
A = np.lib.format.open_memmap(D / "audio.npy", mode="w+", dtype=np.int16, shape=(N, 160000))
G, W, Z, P, K, M = [], [], [], [], [], []; o = 0
for f, n in zip(files, sizes):
    z = np.load(f); A[o:o + n] = z["audio"]; o += n
    G.append(z["gt"]); W.append(z["w"]); Z.append(z["tz"]); P.append(z["tparts"]); m = json.loads(str(z["meta"])); M += m; K += [r["role"] for r in m]
A.flush()
np.savez(D / "labels.npz", gt=np.concatenate(G), w=np.concatenate(W), tz=np.concatenate(Z), tparts=np.concatenate(P), kind=np.array(K), parts=str(np.load(files[0])["parts"]))
json.dump(M, open(D / "meta.json", "w")); import collections; print(collections.Counter(K))

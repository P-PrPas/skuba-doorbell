#!/usr/bin/env python
"""Turn cached SED outputs into harness score files results/scores_v2/NAME/{val_clips,test_clips,val_long_stream,test_stream}.npy (per 1 s frame, Doorbell/Ding-dong max prob).
Clips: from data/cache/v2/sed_<model>/{val,test}_clips_tmax.npy (clip10 pass; [N,10]).  Streams: from sed_<model>[_<stag>]/{val_long,test}_stream_tmax3.npy [T,3,2]; lag L = take bin (2-L) of the
window ending at t (L=0: last second of the window; L=1: the second before; L=2: two seconds before; all assigned to the window END time t -> causal, detection delayed by L s of lookahead).
usage: sed_scores.py --model beats --stag s10 --lag 1 --name sed_beats_w10_lag1 [--clip-tag ''] [--no-clips]"""
import argparse, sys
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT / "src"))
from doorbell.benchver import CACHE_ROOT, SCORES
sig = lambda z: 1 / (1 + np.exp(-np.asarray(z, np.float32)))
ap = argparse.ArgumentParser(); ap.add_argument("--model", required=True); ap.add_argument("--stag", default="s10"); ap.add_argument("--lag", type=int, default=0)
ap.add_argument("--name", required=True); ap.add_argument("--clip-tag", default=""); ap.add_argument("--no-clips", action="store_true"); ap.add_argument("--sets", nargs="*", default=["val_long_stream", "test_stream"])
a = ap.parse_args()
out = SCORES / a.name; out.mkdir(parents=True, exist_ok=True)
if not a.no_clips:
    cd = CACHE_ROOT / f"sed_{a.model}{('_' + a.clip_tag) if a.clip_tag else ''}"
    for sp in ("val", "test"): np.save(out / f"{sp}_clips.npy", sig(np.load(cd / f"{sp}_clips_tmax.npy")).max(-1))
sd = CACHE_ROOT / f"sed_{a.model}_{a.stag}"
for s in a.sets:
    t3 = np.load(sd / f"{s}_tmax3.npy"); np.save(out / f"{s}.npy", sig(t3[:, 2 - a.lag]).max(-1)); print(s, t3.shape)

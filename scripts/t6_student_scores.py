#!/usr/bin/env python
"""Score the benchmark with a distilled student -> results/scores_v2/NAME/{val_clips,test_clips,val_long_stream,val_long2_stream,test_stream}.npy (probabilities, hop 1 s).
Streams: causal windows of W s per 1 s hop, last second only (like fPaSST W=10 in the leaderboard rows).  Clips: one non-causal pass over the 10 s clip.
usage: t6_student_scores.py --ckpt data/students/s1/last.pt --name t6_s1 [--key frame_mn10 --W 10 --device cuda:0 --sets val_long_stream val_long2_stream test_stream val_clips test_clips]"""
import argparse, sys, time, os
from pathlib import Path
import numpy as np, soundfile as sf
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT / "src")); sys.path.insert(0, str(ROOT / "scripts"))
os.environ.setdefault("DOORBELL_BENCH", "v2")
import torch
from doorbell.student import Student
from doorbell.benchver import SCORES
from extract_panns_embeddings import files_for
ap = argparse.ArgumentParser(); ap.add_argument("--ckpt", required=True); ap.add_argument("--name", required=True); ap.add_argument("--key", default="frame_mn10"); ap.add_argument("--W", type=int, default=10)
ap.add_argument("--device", default="cuda:0"); ap.add_argument("--sets", nargs="+", default=["val_long_stream", "val_long2_stream", "val_clips", "test_clips", "test_stream"]); a = ap.parse_args()
S = Student(a.key, a.ckpt, a.device).eval(); out = SCORES / a.name; out.mkdir(parents=True, exist_ok=True); sig = lambda z: 1 / (1 + np.exp(-z))
for name in a.sets:
    t0 = time.time(); files, is_clip = files_for(name)
    if is_clip:
        X = np.zeros((len(files), 160000), np.float32)
        for i, f in enumerate(files): x, sr = sf.read(f, dtype="float32"); X[i, :min(len(x), 160000)] = x[:160000]
        r = sig(S.clip10(X))
    else:
        r = np.concatenate([sig(S.stream(sf.read(f, dtype="float32")[0], W=a.W)) for f in files])
    np.save(out / f"{name}.npy", r.astype(np.float32)); print(name, r.shape, f"{time.time()-t0:.0f}s", flush=True)

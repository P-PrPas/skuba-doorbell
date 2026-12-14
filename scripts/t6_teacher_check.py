#!/usr/bin/env python
"""Parity of doorbell.teacher.Teacher.stream vs the saved ensemble scores (results/scores_v2/t4_ens_a_b_c) on the first chunks of val_long + speed + windows10 consistency."""
import sys, time, numpy as np, soundfile as sf
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT / "src"))
import torch
from doorbell.teacher import Teacher
spec = sys.argv[1] if len(sys.argv) > 1 else "t4"; ref = np.load(ROOT / "results/scores_v2/t4_ens_a_b_c/val_long_stream.npy"); nch = 2
T = Teacher(spec, "cuda:0")
x = np.concatenate([sf.read(str(ROOT / f"data/bench_v2/val_long/stream/chunk_{i:03d}.flac"), dtype="float32")[0] for i in range(nch)])
z = np.concatenate([T.stream(sf.read(str(ROOT / f"data/bench_v2/val_long/stream/chunk_{i:03d}.flac"), dtype="float32")[0]) for i in range(nch)])
torch.cuda.synchronize(); t = time.time(); T.stream(x[:600 * 16000]); torch.cuda.synchronize(); print("stream 600 s: %.1f s" % (time.time() - t))
p = 1 / (1 + np.exp(-z)); r = ref[:len(p)]
print("stream parity: max|dp| %.4f mean|dp| %.5f  corr(logit) %.5f" % (np.abs(p - r).max(), np.abs(p - r).mean(), np.corrcoef(z, np.log(np.clip(r, 1e-6, 1 - 1e-6) / (1 - np.clip(r, 1e-6, 1 - 1e-6))))[0, 1]))
X = x[:100 * 160000].reshape(100, 160000); torch.cuda.synchronize(); t = time.time(); w, parts = T.windows10(X, members=True); torch.cuda.synchronize(); print("windows10 100 x 10 s: %.1f s" % (time.time() - t))
zz = z[:1000].reshape(100, 10); print("windows10 vs stream (ensemble logit): mean|d| %.3f corr %.4f" % (np.abs(w - zz).mean(), np.corrcoef(w.ravel(), zz.ravel())[0, 1]))
print("bins 1-9 only: mean|d| %.3f ; bin 9 only: %.3f" % (np.abs(w[:, 1:] - zz[:, 1:]).mean(), np.abs(w[:, 9] - zz[:, 9]).mean()))

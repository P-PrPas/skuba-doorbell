"""Near-duplicate check of downloaded Freesound doorbell candidates vs all v2 val+test positive sources (fingerprint sim >= 0.90 -> drop).
Writes data/raw/freesound/dupcheck.csv (id, max_sim, best_match)."""
import sys
import numpy as np, pandas as pd, soundfile as sf, librosa
sys.path.insert(0, "src")
from doorbell.fingerprint import logmel_floor, similarity
P = pd.read_csv("data/bench_v2/positives.csv"); P = P[P.split.isin(["val", "test"])]
ref = []
for r in P.itertuples():
    x, sr = sf.read(r.path, dtype="float32")
    if x.ndim > 1: x = x.mean(1)
    if sr != 16000: x = librosa.resample(x, orig_sr=sr, target_sr=16000)
    if pd.notna(r.crop_start_s): x = x[int(r.crop_start_s * 16000): int(r.crop_end_s * 16000)]
    if len(x) > 1600 and np.abs(x).max() > 0: ref.append((r.path, logmel_floor(x)))
print("refs", len(ref))
sel = pd.read_csv("data/raw/freesound/selection.csv"); sel = sel[sel.group == "doorbell"]
out = []
for i, r in enumerate(sel.itertuples()):
    try: x, _ = sf.read(f"data/raw/freesound/flac/{r.id}.flac", dtype="float32")
    except Exception: continue
    if len(x) < 1600 or np.abs(x).max() == 0: out.append((r.id, 0.0, "")); continue
    A = logmel_floor(x); best = (0.0, "")
    for p, B in ref:
        s = similarity(A, B)
        if s > best[0]: best = (s, p)
    out.append((r.id, best[0], best[1]))
    if i % 50 == 0: print(i, flush=True)
pd.DataFrame(out, columns=["id", "max_sim", "best_match"]).to_csv("data/raw/freesound/dupcheck.csv", index=False)
d = pd.DataFrame(out, columns=["id", "max_sim", "best_match"]); print((d.max_sim >= 0.9).sum(), (d.max_sim >= 0.8).sum(), len(d))

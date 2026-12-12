"""Decode ~20 random doorbell files per corpus: duration, sr, peak/RMS, silence flag. Seeded.
Run: .venv/bin/python scripts/sanity_doorbell.py"""
import sys
from pathlib import Path
import numpy as np, pandas as pd, soundfile as sf
ROOT = Path(__file__).resolve().parents[1]
rows = []
for c in ["fsd50k", "audioset"]:
    df = pd.read_csv(ROOT / "data/inventory" / f"{c}.csv")
    d = df[df.role == "doorbell"]
    for r in d.sample(min(20, len(d)), random_state=0).itertuples():
        x, sr = sf.read(ROOT / r.path, dtype="float32", always_2d=True)
        x = x.mean(1)
        rms = float(np.sqrt((x ** 2).mean()))
        rows.append(dict(corpus=c, file=Path(r.path).name, dur=len(x) / sr, sr=sr, peak=float(np.abs(x).max()),
                         rms_db=20 * np.log10(rms + 1e-9), silent=bool(np.abs(x).max() < 1e-3), nan=bool(np.isnan(x).any())))
o = pd.DataFrame(rows)
print(o.round(3).to_string())
print(o.groupby("corpus").agg(n=("file", "size"), dur_min=("dur", "min"), dur_max=("dur", "max"), sr=("sr", lambda s: sorted(set(s))),
                              silent=("silent", "sum"), nan=("nan", "sum"), rms_db_min=("rms_db", "min")))

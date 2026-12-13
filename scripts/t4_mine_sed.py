#!/usr/bin/env python
"""Trial 4 (b): false-alarm frames of a (fine-tuned) SED model on the negative-only mining stream -> CSV for sed_finetune.py --mined.
Scores = sigmoid(max of the two tmax channels) of the last second of every causal W=10 s window (cache data/cache/mining/sed_fpasst_TAG/mine_neg_stream_tmax3.npy, lag 0).
usage: t4_mine_sed.py --tag n4_last --K 3000 --out results/t4/mined_sed_r1.csv [--append-from prev.csv]"""
import argparse, sys
from pathlib import Path
import numpy as np, pandas as pd
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT / "src"))
from doorbell import t4heads as T
ap = argparse.ArgumentParser(); ap.add_argument("--tag", required=True); ap.add_argument("--K", type=int, default=3000); ap.add_argument("--out", required=True); ap.add_argument("--nms", type=int, default=3)
ap.add_argument("--append-from", default="")
a = ap.parse_args()
t3 = np.load(ROOT / f"data/cache/mining/sed_fpasst_{a.tag}/mine_neg_stream_tmax3.npy")
sc = (1 / (1 + np.exp(-t3[:, 2].astype(np.float32)))).max(-1)
fr = T.mine_frames(sc, a.K, a.nms)
dis = pd.read_csv(ROOT / "data/mining/mine_neg/stream/distractors.csv"); dis["on_g"] = dis.chunk_idx * 600 + dis.onset_s; dis["off_g"] = dis.chunk_idx * 600 + dis.offset_s
scn = pd.read_csv(ROOT / "data/mining/mine_neg/stream/scenes.csv")
cls = T.attribute_mined(fr, dis, scn)
df = pd.DataFrame(dict(file=[str(ROOT / f"data/mining/mine_neg/stream/chunk_{f // 600:03d}.flac") for f in fr], t_end=(fr % 600) + 1.0, score=sc[fr], cls=cls, frame=fr, src=a.tag))
if a.append_from: df = pd.concat([pd.read_csv(a.append_from), df], ignore_index=True)
df.to_csv(a.out, index=False)
print(f"{len(df)} mined windows; score range {sc[fr[0]]:.3f}..{sc[fr[-1]]:.3f}; FA/h at 0.97: {(sc >= 0.97).sum() / (len(sc) / 3600):.2f}; classes {pd.Series(cls).value_counts().head(12).to_dict()}")

#!/usr/bin/env python
"""Trial 6 distillation data (a): curated SedMix 10 s training mixtures (TRAIN split pools only, DOORBELL_CURATED=1) labelled by the teacher on GPU.
Shard k (SHARD windows): data/distill/mix/shard_{k:04d}.npz = audio int16 [N,160000], gt uint8 [N,250] (40 ms frame targets), w f32, tz f32 [N,10] (teacher ensemble logit per second bin),
tparts f32 [N,P,10] (member logits), meta json (role, snr, speaker, reverb, cheap, src, bg_type ...).  Deterministic in (seed, index); resumable (existing shards skipped).
usage: t6_gen_mix.py --shards 0-39 --device cuda:0 [--spec t4 --seed 6006 --workers 5]"""
import argparse, json, sys, time, os
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT / "src"))
os.environ["DOORBELL_BENCH"] = "v2"; os.environ["DOORBELL_CURATED"] = "1"
import torch
from torch.utils.data import Dataset, DataLoader
ap = argparse.ArgumentParser(); ap.add_argument("--shards", required=True, help="a-b inclusive"); ap.add_argument("--device", default="cuda:0"); ap.add_argument("--spec", default="t4")
ap.add_argument("--seed", type=int, default=6006); ap.add_argument("--workers", type=int, default=5); ap.add_argument("--shard-size", type=int, default=1000); ap.add_argument("--out", default="data/distill/mix"); ap.add_argument("--bs", type=int, default=50)
a = ap.parse_args()
s0, s1 = map(int, a.shards.split("-")); OUT = ROOT / a.out; OUT.mkdir(parents=True, exist_ok=True); SS = a.shard_size

class DS(Dataset):
    def __init__(self, idx): self.idx = idx; self.mix = None
    def __len__(self): return len(self.idx)
    def __getitem__(self, j):
        if self.mix is None:
            from doorbell.sedmix import SedMix; self.mix = SedMix(a.seed, curated=True)
        x, f, w, m = self.mix.make(int(self.idx[j]))
        m = {k: (v.item() if hasattr(v, "item") else v) for k, v in m.items()}
        return x, f, w, m
coll = lambda b: ([i[0] for i in b], [i[1] for i in b], [i[2] for i in b], [i[3] for i in b])

def main():
    from doorbell.teacher import Teacher
    T = Teacher(a.spec, a.device); t0 = time.time()
    for k in range(s0, s1 + 1):
        fn = OUT / f"shard_{k:04d}.npz"
        if fn.exists(): continue
        idx = np.arange(k * SS, (k + 1) * SS)
        dl = DataLoader(DS(idx), batch_size=a.bs, num_workers=a.workers, collate_fn=coll, prefetch_factor=4)
        A, G, W, Z, P, M = [], [], [], [], [], []
        for xs, fs, ws, ms in dl:
            X = np.stack(xs); z, parts = T.windows10(X, members=True)
            A.append(np.clip(np.round(X * 32767), -32768, 32767).astype(np.int16)); G.append(np.stack(fs).astype(np.uint8)); W.append(np.array(ws, np.float32)); Z.append(z)
            P.append(np.stack([parts[n] for n in sorted(parts)], 1)); M += ms
        np.savez(str(fn) + ".tmp.npz", audio=np.concatenate(A), gt=np.concatenate(G), w=np.concatenate(W), tz=np.concatenate(Z), tparts=np.concatenate(P).astype(np.float32),
                 meta=json.dumps(M), parts=json.dumps(sorted(parts)))
        os.rename(str(fn) + ".tmp.npz", fn)
        print(f"shard {k} done  {time.time()-t0:.0f}s  ({(k-s0+1)*SS/(time.time()-t0):.1f} win/s)", flush=True)

if __name__ == "__main__":
    main()

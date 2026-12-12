#!/usr/bin/env python
"""Generate training-mixture windows (src/doorbell/trainmix.py), embed with PANNs CNN14 and store shards.
usage: build_trainmix.py --out data/cache/trainmix/v1 --n 100000 [--procs 6] [--shard 250] [--no-embed] [--seed 1234]
Shard k = windows [k*shard, (k+1)*shard): audio int16 [S,32000], emb f16 [S,2048], logit f16 [S,527], meta csv. Resumable. `merge` joins them."""
import argparse, sys, time
from pathlib import Path
import numpy as np, pandas as pd
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT / "src"))
_tm = _emb = None

def _init(seed, threads, embed):
    global _tm, _emb
    import torch; torch.set_num_threads(threads)
    from doorbell.trainmix import TrainMix
    _tm = TrainMix(seed)
    if embed:
        from doorbell.panns_embed import PANNsEmbedder
        _emb = PANNsEmbedder(threads=threads, batch=32); _emb._ensure_loaded()

def _shard(args):
    k, S, out, n = args
    p = out / f"shard_{k:04d}.npz"
    if p.exists():
        return k, 0.0, 0.0
    t0 = time.time()
    ids = range(k * S, min((k + 1) * S, n))
    res = [_tm.make(i) for i in ids]
    t1 = time.time()
    wav = np.stack([r[0] for r in res]); meta = pd.DataFrame([r[1] for r in res])
    if _emb is not None:
        e, l = _emb.embed_windows(wav.astype(np.float32) / 32768.0)
        e, l = e.astype(np.float16), l.astype(np.float16)
    else:
        e = l = np.zeros((0,), np.float16)
    tmp = out / f"tmp_{k:04d}.npz"
    np.savez(tmp, wav=wav, emb=e, logit=l, meta=meta.to_json(orient="records"))
    tmp.rename(p)
    return k, t1 - t0, time.time() - t1

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True); ap.add_argument("--n", type=int, default=100000)
    ap.add_argument("--procs", type=int, default=6); ap.add_argument("--threads", type=int, default=1)
    ap.add_argument("--shard", type=int, default=250); ap.add_argument("--seed", type=int, default=1234)
    ap.add_argument("--no-embed", action="store_true")
    a = ap.parse_args()
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    import multiprocessing as mp
    from tqdm import tqdm
    ns = (a.n + a.shard - 1) // a.shard
    t0 = time.time(); tg = te = 0.0
    with mp.get_context("spawn").Pool(a.procs, initializer=_init, initargs=(a.seed, a.threads, not a.no_embed)) as pool:
        for k, g, e in tqdm(pool.imap_unordered(_shard, [(k, a.shard, out, a.n) for k in range(ns)]), total=ns, mininterval=30):
            tg += g; te += e
    print(f"done {time.time()-t0:.0f}s wall; cpu-s generate {tg:.0f}, embed {te:.0f}")

if __name__ == "__main__":
    main()

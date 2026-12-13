#!/usr/bin/env python
"""Embed the stored trainmix windows (data/cache/trainmix/v1/shard_*.npz 'wav' int16 [S,32000], 2 s) with BEATs/AST (win = window length, default 2 s).
Output shards data/cache/trainmix_{name}/shard_k.npz with emb f16 [S,768], logit f16 [S,527], meta (same json as source shard). Resumable.
usage: embed_trainmix.py --model beats --out-name beats_w2 [--shards 0 400] [--procs 6]"""
import argparse, sys, time
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT / "src"))
_m = None

def _init(model, win, threads):
    global _m
    import torch; torch.set_num_threads(threads)
    from doorbell.models_strong import BEATsTagger, ASTTagger
    _m = dict(beats=BEATsTagger, ast=ASTTagger)[model](win_s=win, hop_s=win, threads=threads, batch=16); _m._ensure()

def _work(args):
    src, dst = args
    if Path(dst).exists(): return 0.0
    t0 = time.time()
    z = np.load(src)
    w = z["wav"].astype(np.float32) / 32768.0
    if _m.win_s != 2.0:  # longer window: causal zero-pad on the left is NOT applied here; caller must use win 2.0 (stored windows are 2 s)
        raise ValueError("stored windows are 2 s")
    E, L = [], []
    for s in range(0, len(w), 16):
        e, l = _m.features(w[s:s + 16]); E.append(e); L.append(l)
    tmp = Path(dst).with_name("tmp_" + Path(dst).name)
    np.savez(tmp, emb=np.concatenate(E).astype(np.float16), logit=np.concatenate(L).astype(np.float16), meta=z["meta"])
    tmp.rename(dst)
    return time.time() - t0

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="beats"); ap.add_argument("--out-name", required=True); ap.add_argument("--src", default="data/cache/trainmix/v1")
    ap.add_argument("--win", type=float, default=2.0); ap.add_argument("--shards", type=int, nargs=2, default=None); ap.add_argument("--procs", type=int, default=6)
    a = ap.parse_args()
    import multiprocessing as mp
    from tqdm import tqdm
    out = ROOT / f"data/cache/trainmix_{a.out_name}"; out.mkdir(parents=True, exist_ok=True)
    srcs = sorted((ROOT / a.src).glob("shard_*.npz"))
    if a.shards: srcs = srcs[a.shards[0]:a.shards[1]]
    jobs = [(str(s), str(out / s.name)) for s in srcs]
    t0 = time.time()
    with mp.get_context("spawn").Pool(a.procs, initializer=_init, initargs=(a.model, a.win, 1)) as pool:
        r = list(tqdm(pool.imap_unordered(_work, jobs), total=len(jobs), mininterval=60))
    print(f"done {len(jobs)} shards, {time.time()-t0:.0f}s wall, {sum(r):.0f} cpu-s")

if __name__ == "__main__":
    main()

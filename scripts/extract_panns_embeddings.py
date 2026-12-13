#!/usr/bin/env python
"""Cache PANNs CNN14 embeddings (2048) + logits (527), float16, same 2 s/0.5 s framing as the baseline, for the benchmark.
usage: extract_panns_embeddings.py [--sets val_clips test_clips val_stream val_long_stream test_stream] [--procs 4 --threads 2]
Output: data/cache/panns/{set}_emb.npy [N,F,2048] (clips; F=20) or [T,2048] (streams), {set}_logit.npy likewise."""
import argparse, sys, time
from pathlib import Path
import numpy as np, pandas as pd, soundfile as sf
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT / "src"))
from doorbell.benchver import BENCH, CACHE_ROOT; OUT = CACHE_ROOT / "panns"
_m = None

def _init(threads):
    global _m
    from doorbell.panns_embed import PANNsEmbedder
    _m = PANNsEmbedder(threads=threads); _m._ensure_loaded()

def _work(path):
    x, sr = sf.read(path, dtype="float32"); assert sr == 16000
    e, l = _m.embed_wave(x)
    return e.astype(np.float16), l.astype(np.float16)

def files_for(name):
    split, kind = name.rsplit("_", 1) if name.endswith("_clips") else (name[:-len("_stream")], "stream")
    if kind == "clips":
        ids = pd.read_csv(BENCH / split / "manifest.csv").item_id
        return [str(BENCH / split / "clips" / f"{i}.flac") for i in ids], True
    base = ROOT / "data/mining" if split.startswith("mine_") else BENCH  # Trial 4 mining streams (train pools) live in data/mining
    return [str(f) for f in sorted((base / split / "stream").glob("chunk_*.flac"))], False

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sets", nargs="+", default=["val_clips", "test_clips", "val_stream", "val_long_stream", "test_stream"])
    ap.add_argument("--procs", type=int, default=4); ap.add_argument("--threads", type=int, default=2)
    ap.add_argument("--limit", type=int, default=0)
    a = ap.parse_args()
    import multiprocessing as mp
    from tqdm import tqdm
    OUT.mkdir(parents=True, exist_ok=True)
    ctx = mp.get_context("spawn"); t0 = time.time()
    with ctx.Pool(a.procs, initializer=_init, initargs=(a.threads,)) as pool:
        for name in a.sets:
            if (OUT / f"{name}_emb.npy").exists() and not a.limit:
                print("skip", name); continue
            files, is_clip = files_for(name)
            if a.limit: files = files[: a.limit]
            ts = time.time()
            res = list(tqdm(pool.imap(_work, files, chunksize=4 if is_clip else 1), total=len(files), desc=name, mininterval=60))
            E, L = [r[0] for r in res], [r[1] for r in res]
            E, L = (np.stack(E), np.stack(L)) if is_clip else (np.concatenate(E), np.concatenate(L))
            print(f"{name}: {E.shape} {time.time()-ts:.0f}s", flush=True)
            if not a.limit:
                np.save(OUT / f"{name}_emb.npy", E); np.save(OUT / f"{name}_logit.npy", L)
    print("done", time.time() - t0)

if __name__ == "__main__":
    main()

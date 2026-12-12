#!/usr/bin/env python
"""Run a pretrained tagger over val/test clips + streams (multi-process), save raw (doorbell, ding-dong) per-frame probs,
then write results/scores/NAME/*.npy (max) and results/scores/NAME_db/*.npy (doorbell only) for `evaluate.py --reuse-scores`.
usage: run_pretrained.py --name N --factory pkg.mod:fn [--procs 4 --threads 2] [--limit K]"""
import argparse, importlib, os, sys, time
from pathlib import Path
import numpy as np, pandas as pd, soundfile as sf
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT / "src"))
BENCH = ROOT / "data/bench"

_m = None
def _init(factory, threads):
    global _m
    mod, fn = factory.split(":")
    _m = getattr(importlib.import_module(mod), fn)()
    _m.threads = threads
    _m._ensure()

def _work(path):
    x, sr = sf.read(path, dtype="float32"); assert sr == 16000
    return _m.raw(x)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--name", required=True); ap.add_argument("--factory", required=True)
    ap.add_argument("--procs", type=int, default=4); ap.add_argument("--threads", type=int, default=2)
    ap.add_argument("--limit", type=int, default=0, help="debug: only first K files per set, nothing saved")
    a = ap.parse_args()
    import multiprocessing as mp
    raw = ROOT / "results/scores" / (a.name + "_raw"); raw.mkdir(parents=True, exist_ok=True)
    ctx = mp.get_context("spawn")
    t0 = time.time(); audio_s = 0.0
    with ctx.Pool(a.procs, initializer=_init, initargs=(a.factory, a.threads)) as pool:
        for split in ("val", "test"):
            for kind in ("clips", "stream"):
                out = raw / f"{split}_{kind}.npy"
                if out.exists() and not a.limit:
                    continue
                if kind == "clips":
                    ids = pd.read_csv(BENCH / split / "manifest.csv").item_id
                    files = [str(BENCH / split / "clips" / f"{i}.flac") for i in ids]
                else:
                    files = [str(f) for f in sorted((BENCH / split / "stream").glob("chunk_*.flac"))]
                if a.limit: files = files[: a.limit]
                from tqdm import tqdm
                res = list(tqdm(pool.imap(_work, files, chunksize=1 if kind == "stream" else 8), total=len(files), desc=f"{a.name}/{split}/{kind}", mininterval=30))
                dur = sum(sf.info(f).duration for f in files); audio_s += dur
                arr = np.stack(res) if kind == "clips" else np.concatenate(res)
                print(f"{split}/{kind}: {arr.shape}  elapsed {time.time()-t0:.0f}s  speed {audio_s/(time.time()-t0):.1f}x realtime", flush=True)
                if not a.limit: np.save(out, arr)
    if a.limit: return
    for suffix, fn in (("", lambda r: r.max(-1)), ("_db", lambda r: r[..., 0])):
        d = ROOT / "results/scores" / (a.name + suffix); d.mkdir(parents=True, exist_ok=True)
        for split in ("val", "test"):
            for kind in ("clips", "stream"):
                np.save(d / f"{split}_{kind}.npy", fn(np.load(raw / f"{split}_{kind}.npy")).astype(np.float32))
    print("done", time.time() - t0)

if __name__ == "__main__":
    main()

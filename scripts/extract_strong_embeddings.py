#!/usr/bin/env python
"""Cache embeddings (768) + AudioSet logits (527), float16, of BEATs / AST on the benchmark (causal framing, win/hop configurable).
usage: extract_strong_embeddings.py --model beats|ast --sets val_clips test_clips [val_long_stream test_stream ...] --hop 2.0 [--win 4.0] [--procs 8]
Output: data/cache/{model}/{set}_emb.npy [N,F,768] (clips) or [T,768] (streams), {set}_logit.npy likewise, meta.json {win,hop}.
Clip sets and stream sets can use different hops: pass --hop-stream (default = --hop)."""
import argparse, json, sys, time
from pathlib import Path
import numpy as np, soundfile as sf
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT / "src")); sys.path.insert(0, str(ROOT / "scripts"))
from extract_panns_embeddings import files_for
_m = None

def _init(model, win, hop, threads):
    global _m
    import torch; torch.set_num_threads(threads)
    from doorbell.models_strong import BEATsTagger, ASTTagger
    _m = dict(beats=BEATsTagger, ast=ASTTagger)[model](win_s=win, hop_s=hop, threads=threads, batch=8 if model == "ast" else 16); _m._ensure()

def _work(path):
    x, sr = sf.read(path, dtype="float32"); assert sr == 16000
    e, l = _m.embed_wave(x)
    return e.astype(np.float16), l.astype(np.float16)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True); ap.add_argument("--sets", nargs="+", required=True)
    ap.add_argument("--win", type=float, default=4.0); ap.add_argument("--hop", type=float, default=2.0); ap.add_argument("--hop-stream", type=float, default=None)
    ap.add_argument("--procs", type=int, default=8); ap.add_argument("--threads", type=int, default=1); ap.add_argument("--limit", type=int, default=0); ap.add_argument("--out-name", default=None, help="cache dir name under data/cache (default: model)")
    ap.add_argument("--stride", type=int, default=1, help="process every stride-th file (subset); saves {set}_idx.npy with the manifest/file row indices")
    a = ap.parse_args()
    import multiprocessing as mp
    from tqdm import tqdm
    from doorbell.benchver import CACHE_ROOT
    out = CACHE_ROOT / (a.out_name or a.model); out.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    for name in a.sets:
        if (out / f"{name}_emb.npy").exists() and not a.limit:
            print("skip", name); continue
        files, is_clip = files_for(name)
        hop = a.hop if is_clip else (a.hop_stream or a.hop)
        if a.limit: files = files[: a.limit]
        idx = np.arange(len(files))[:: a.stride]; files = [files[i] for i in idx]
        ts = time.time()
        with mp.get_context("spawn").Pool(a.procs, initializer=_init, initargs=(a.model, a.win, hop, a.threads)) as pool:
            res = list(tqdm(pool.imap(_work, files, chunksize=4 if is_clip else 1), total=len(files), desc=name, mininterval=60))
        E, L = [r[0] for r in res], [r[1] for r in res]
        E, L = (np.stack(E), np.stack(L)) if is_clip else (np.concatenate(E), np.concatenate(L))
        print(f"{name}: {E.shape} hop {hop} {time.time()-ts:.0f}s ({(time.time()-ts)/len(files):.2f}s/file)", flush=True)
        if not a.limit:
            np.save(out / f"{name}_emb.npy", E); np.save(out / f"{name}_logit.npy", L); np.save(out / f"{name}_idx.npy", idx)
            json.dump(dict(win=a.win, hop=hop), open(out / f"{name}_meta.json", "w"))
    print("done", time.time() - t0)

if __name__ == "__main__":
    main()

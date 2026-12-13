#!/usr/bin/env python
"""Cache PretrainedSED (AudioSet-Strong frame-level SED) outputs on the benchmark, per 1 s bin (25 frames of 40 ms).
Per bin: emb (mean of the strong-head input over the bin's frames, D), logit (mean of the 447 strong logits), tmax (max over the bin's frames of
the [Doorbell, Ding-dong] logits).  Output data/cache/<bench>/sed_<model>[_tag]/{set}_{emb,logit,tmax}.npy (fp16), meta.json.
Modes:
  --mode clip10     one pass over the whole 10 s clip (non-causal context inside the clip) -> [N,10,*]   (screening)
  --mode clipcausal causal sliding windows (W s, hop 1 s, window ending at end of second j, reflect left pad) -> [N,10,*]; use --stride for a subset
  --mode stream     per 600 s chunk, causal sliding windows W s, hop H s; stores the LAST H bins of each window as the frame scores (+ tmax of the
                    last 3 bins of every window in {set}_tmax3.npy [T,3,2] for 'delayed' variants). Frame i ends at (i+1)*1 s (H=1) .
usage: sed_extract.py --model beats --sets val_clips test_clips --mode clip10 [--procs 7] [--win 10] [--hop 1] [--tag x] [--stride k]"""
import argparse, json, sys, time
from pathlib import Path
import numpy as np, soundfile as sf
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT / "src")); sys.path.insert(0, str(ROOT / "scripts"))
from extract_panns_embeddings import files_for
_m = None; _cfg = None

def _init(key, cfg):
    global _m, _cfg
    from doorbell.models_sed import SED
    _m = SED(key, 1, device=cfg.get("device", "cpu"), ckpt=cfg.get("ckpt") or None); _cfg = cfg

def _pool(e, l, tidx, nb):  # e [B,25*nb,D], l [B,25*nb,447] -> per 1 s bin
    B = e.shape[0]
    e = e.reshape(B, nb, 25, -1); l = l.reshape(B, nb, 25, -1)
    t = l[..., tidx]
    if _m.bin_lse:  # fine-tuned: both tmax channels = logsumexp(Doorbell, Ding-dong) so that max over channels = the trained binary logit
        z = np.logaddexp(t[..., 0].astype(np.float32), t[..., 1].astype(np.float32)); t = np.stack([z, z], -1)
    return e.mean(2), l.mean(2), t.max(2)

def _windows(x, W, H):
    """causal windows ending at (j+1)*H s, j=0..n-1 (reflect left pad). -> array [n, W*16000]"""
    sr = 16000; h, w = int(H * sr), int(W * sr); n = len(x) // h
    x = np.asarray(x[: n * h], np.float32)
    x = np.pad(x, (w - h, 0), mode="reflect") if len(x) > w - h else np.concatenate([np.zeros(w - h, np.float32), x])
    return n, x, h, w

def _work(path):
    x, sr = sf.read(path, dtype="float32"); assert sr == 16000
    mode, W, H, bs = _cfg["mode"], _cfg["win"], _cfg["hop"], _cfg["batch"]; ti = _m.tidx
    if mode == "clip10":
        e, l = _m.frames(x[None]); nb = len(x) // 16000
        pe, pl, pt = _pool(e, l, ti, nb); return pe[0].astype(np.float16), pl[0].astype(np.float16), pt[0].astype(np.float16)
    n, xp, h, w = _windows(x, W, H); E, L, T, T3 = [], [], [], []
    nbo = int(round(H))  # bins kept per window
    for s in range(0, n, bs):
        b = np.stack([xp[i * h: i * h + w] for i in range(s, min(n, s + bs))])
        e, l = _m.frames(b); nb = int(W)
        pe, pl, pt = _pool(e, l, ti, nb)
        E.append(pe[:, -nbo:]); L.append(pl[:, -nbo:]); T.append(pt[:, -nbo:]); T3.append(pt[:, -3:])
    E, L, T, T3 = [np.concatenate(a) for a in (E, L, T, T3)]
    if mode == "clipcausal": return E[:, -1].astype(np.float16), L[:, -1].astype(np.float16), T[:, -1].astype(np.float16)
    # stream, H bins per window: windows j cover frames [j*H, (j+1)*H) -> flatten
    return (E.reshape(-1, E.shape[-1]).astype(np.float16), L.reshape(-1, L.shape[-1]).astype(np.float16), T.reshape(-1, 2).astype(np.float16),
            T3.astype(np.float16))

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True); ap.add_argument("--sets", nargs="+", required=True)
    ap.add_argument("--mode", default="clip10", choices=["clip10", "clipcausal", "stream"])
    ap.add_argument("--win", type=float, default=10.0); ap.add_argument("--hop", type=float, default=1.0)
    ap.add_argument("--procs", type=int, default=7); ap.add_argument("--batch", type=int, default=2)
    ap.add_argument("--nchunks", type=int, default=0, help="stream: only the first N 600 s chunks (framing probes)"); ap.add_argument("--device", default="cpu", help="cpu | cuda:0 | cuda:1 (needs a working CUDA torch + libcuda; see PLAN.md)"); ap.add_argument("--tag", default=""); ap.add_argument("--ckpt", default="", help="fine-tuned checkpoint (Trial 3b); output dir sed_<model>_<tag>"); ap.add_argument("--stride", type=int, default=1); ap.add_argument("--limit", type=int, default=0)
    a = ap.parse_args()
    import multiprocessing as mp
    from tqdm import tqdm
    from doorbell.benchver import CACHE_ROOT
    out = CACHE_ROOT / f"sed_{a.model}{('_' + a.tag) if a.tag else ''}"; out.mkdir(parents=True, exist_ok=True)
    cfg = dict(mode=a.mode, win=a.win, hop=a.hop, batch=a.batch, device=a.device, ckpt=a.ckpt); t0 = time.time()
    for name in a.sets:
        if (out / f"{name}_emb.npy").exists() and not a.limit:
            print("skip", name); continue
        files, is_clip = files_for(name)
        assert is_clip == (a.mode != "stream"), (name, a.mode)
        idx = np.arange(len(files))[:: a.stride]; files = [files[i] for i in idx]
        if a.limit: files = files[: a.limit]
        if a.nchunks: files = files[: a.nchunks]; idx = idx[: a.nchunks]
        ts = time.time()
        with mp.get_context("spawn").Pool(a.procs, initializer=_init, initargs=(a.model, cfg)) as pool:
            res = list(tqdm(pool.imap(_work, files, chunksize=2 if is_clip else 1), total=len(files), desc=name, mininterval=60))
        cat = (lambda r: np.stack(r)) if is_clip else (lambda r: np.concatenate(r))
        E, L, T = cat([r[0] for r in res]), cat([r[1] for r in res]), cat([r[2] for r in res])
        print(f"{name}: emb {E.shape} {time.time()-ts:.0f}s ({(time.time()-ts)/len(files):.2f}s/file, {len(files)} files, procs {a.procs})", flush=True)
        if not a.limit:
            np.save(out / f"{name}_emb.npy", E); np.save(out / f"{name}_logit.npy", L); np.save(out / f"{name}_tmax.npy", T)
            if a.mode == "stream": np.save(out / f"{name}_tmax3.npy", np.concatenate([r[3] for r in res]))
            np.save(out / f"{name}_idx.npy", idx)
            json.dump(dict(win=a.win, hop=a.hop, mode=a.mode, bin_s=1.0, stride=a.stride), open(out / f"{name}_meta.json", "w"))
    print("done", time.time() - t0)

if __name__ == "__main__":
    main()

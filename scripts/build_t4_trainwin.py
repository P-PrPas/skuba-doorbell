#!/usr/bin/env python
"""Trial 4: extra 2 s BEATs training windows for the head family, from the Trial-3b 10 s mixture (src/doorbell/sedmix.py, TRAIN pools only: Freesound positives/hard negatives,
AudioSet strong crops, synth_neg, ...). Each 10 s SedMix window is cut into <= 3 random 2 s windows (40 ms aligned); label 1 if >= 8 target frames (0.32 s) of doorbell inside,
label 0 if none, partial windows dropped. Windows are embedded on GPU (BEATs AS2M, 2 s) immediately (no wav is stored).
Output data/cache/t4_trainwin_beats_w2/shard_XXXX.npz: emb f16 [n,768], logit f16 [n,527], meta json (role, label, w, snr, src, idx).  Resumable per shard.
usage: build_t4_trainwin.py --n 24000 --procs 4 --device cuda:1"""
import argparse, sys, time, json
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT / "src")); sys.path.insert(0, str(ROOT / "scripts"))
SHARD = 500
_mix = None


def _init(seed):
    global _mix
    from doorbell.sedmix import SedMix
    _mix = SedMix(seed)


def _work(sh):
    out = []
    for i in range(sh * SHARD, (sh + 1) * SHARD):
        x, f, w, meta = _mix.make(i)
        rng = np.random.default_rng([4242, i])
        act = np.flatnonzero(f > 0)
        starts = []
        if len(act):  # one window around the target, 2 random ones
            c = int(rng.choice(act)) * 0.04; starts.append(np.clip(c - rng.uniform(0.2, 1.8), 0, 8.0))
        while len(starts) < 3: starts.append(rng.uniform(0, 8.0))
        for s0 in starts:
            f0 = int(round(s0 / 0.04)); n_act = int(f[f0:f0 + 50].sum())
            if 0 < n_act < 8: continue
            a = int(round(f0 * 0.04 * 16000))
            out.append((np.round(np.clip(x[a:a + 32000], -1, 1) * 32767).astype(np.int16), int(n_act >= 8), float(w) if n_act >= 8 else 1.0, meta["role"], float(meta["snr"]) if meta["snr"] == meta["snr"] else np.nan, meta["src"][:200], i))
    return sh, out


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--n", type=int, default=24000); ap.add_argument("--procs", type=int, default=4); ap.add_argument("--device", default="cuda:1"); ap.add_argument("--seed", type=int, default=777)
    ap.add_argument("--out", default="data/cache/t4_trainwin_beats_w2")
    a = ap.parse_args()
    import torch, multiprocessing as mp
    from gpu_extract import build
    out = ROOT / a.out; out.mkdir(parents=True, exist_ok=True)
    todo = [s for s in range(a.n // SHARD) if not (out / f"shard_{s:04d}.npz").exists()]
    feats, _, _, bs = build("beats", torch.device(a.device)); t0 = time.time()
    with mp.get_context("spawn").Pool(a.procs, initializer=_init, initargs=(a.seed,)) as pool:
        for k, (sh, res) in enumerate(pool.imap_unordered(_work, todo)):
            W = np.stack([r[0] for r in res]).astype(np.float32) / 32768
            E, L = [], []
            for s in range(0, len(W), bs):
                e, l = feats(W[s:s + bs]); E.append(e); L.append(l)
            meta = [dict(label=r[1], w=r[2], role=r[3], snr=r[4], src=r[5], idx=r[6]) for r in res]
            np.savez(out / f"tmp_{sh:04d}.npz", emb=np.concatenate(E).astype(np.float16), logit=np.concatenate(L).astype(np.float16), meta=json.dumps(meta))
            (out / f"tmp_{sh:04d}.npz").rename(out / f"shard_{sh:04d}.npz")
            print(f"shard {sh} done ({k+1}/{len(todo)}) {time.time()-t0:.0f}s n={len(res)}", flush=True)
    print("done", time.time() - t0)

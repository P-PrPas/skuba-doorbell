#!/usr/bin/env python
"""Pseudo-localize AudioSet *train* doorbell clips (weak 10 s labels) with the zero-shot PANNs CNN14 doorbell score (teacher, 2 s window,
0.25 s hop) + energy. Writes data/cache/trainmix/as_pos_loc.csv (span, teacher max, decision) and as_pos_teacher.npz (frame scores).
Decision: keep if teacher max >= BAR; else keep only if energy localizes a compact event (frames within 15 dB of peak <= 30% of clip) else drop."""
import sys
from pathlib import Path
import numpy as np, pandas as pd
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT / "src"))
OUT = ROOT / "data/cache/trainmix"
BAR = 0.05
HOP = 0.25
_m = None

def _init():
    global _m
    from doorbell.panns_embed import PANNsEmbedder
    _m = PANNsEmbedder(hop_s=HOP, threads=1); _m._ensure_loaded()

def _work(path):
    from doorbell.audio_io import load_16k_mono
    from doorbell.heads import sigmoid, doorbell_idx
    x = load_16k_mono(ROOT / path)
    e, l = _m.embed_wave(x)
    return path, sigmoid(l[:, doorbell_idx()]).max(1), len(x)

def main():
    from doorbell.bgpool import load_assignment
    from doorbell import mixing as M
    from doorbell.audio_io import load_16k_mono
    import multiprocessing as mp
    a = load_assignment()
    a = a[(a.split == "train") & (a.role == "doorbell") & (a.corpus == "audioset")]
    paths = list(a.path)
    with mp.get_context("spawn").Pool(3, initializer=_init) as pool:
        res = pool.map(_work, paths, chunksize=4)
    rows, T = [], {}
    for p, s, n in res:
        T[p] = s
        dur = n / 16000
        nb = int(np.ceil(dur / HOP))
        # support per 0.25 s bin = mean score of the 2 s windows containing it (window j covers bins j+1-8 .. j)
        sup = np.zeros(nb); cnt = np.zeros(nb)
        for j, v in enumerate(s):
            lo, hi = max(j + 1 - 8, 0), min(j + 1, nb)
            sup[lo:hi] += v; cnt[lo:hi] += 1
        sup = sup / np.maximum(cnt, 1)
        tmax = float(s.max()) if len(s) else 0.0
        x = load_16k_mono(ROOT / p)
        fd, idx = M.frame_db(x)
        frac15 = float(np.mean(fd >= fd.max() - 15))
        if tmax >= BAR:
            thr = max(0.5 * sup.max(), 0.5 * BAR)
            on = np.flatnonzero(sup >= thr)
            st, en = on[0] * HOP, min((on[-1] + 1) * HOP, dur)
            dec, why = "keep", "teacher"
        elif frac15 <= 0.30:
            m = fd >= fd.max() - 15
            a_ = np.flatnonzero(m)
            st, en = max(idx[a_[0]] / 16000 - 0.25, 0), min(idx[a_[-1]] / 16000 + 0.65, dur)
            dec, why = "keep", "energy_only"
        else:
            st, en, dec, why = 0.0, dur, "drop", "teacher_below_bar_and_no_compact_energy"
        rows.append(dict(path=p, dur_s=dur, teacher_max=tmax, frac15=frac15, span_start=st, span_end=en, decision=dec, reason=why))
    df = pd.DataFrame(rows)
    df.to_csv(OUT / "as_pos_loc.csv", index=False)
    np.savez(OUT / "as_pos_teacher.npz", **{str(i): T[p] for i, p in enumerate(paths)})
    print(df.decision.value_counts().to_dict(), df.reason.value_counts().to_dict())
    print(df.teacher_max.describe(percentiles=[.05, .1, .25, .5, .75]).round(3).to_dict())
    print("span length", (df.span_end - df.span_start)[df.decision == "keep"].describe().round(2).to_dict())

if __name__ == "__main__":
    main()

#!/usr/bin/env python
"""Phase 2C: build clip benchmark. usage: build_bench_clips.py {val|test}"""
import sys, multiprocessing as mp
from pathlib import Path
import numpy as np, pandas as pd
from tqdm import tqdm
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from doorbell import mixing as M
from doorbell.audio_io import load_16k_mono, write_flac
from doorbell.bgpool import BGPool, load_assignment
from doorbell.bench import render_clip, waterfill
from doorbell.roles import matched_classes

SPLIT = sys.argv[1]
SEED = {"val": 777, "test": 888}[SPLIT]
CAP_GN = {"val": 1500, "test": 3000}[SPLIT]
N_BG = {"val": 300, "test": 500}[SPLIT]
OUT = ROOT / f"data/bench/{SPLIT}"
_pool = None


def src_class(r):
    if r.corpus == "audioset" and isinstance(r.mids, str):
        m = matched_classes(r.mids.split(","), r.role if r.role in ("hard_negative", "knock") else "hard_negative")
        if m: return m[0]
    return str(r.labels).replace(",", "|").split("|")[0]


def init():
    global _pool
    _pool = BGPool(SPLIT)


def work(spec):
    rng = np.random.default_rng([SEED, spec["idx"]])
    if spec["kind"] == "bg":
        src = None
    else:
        src = load_16k_mono(ROOT / spec["path"])
        src = M.crop_loudest(src, 10.0)
        if len(src) < 1600 or np.abs(src).max() < 1e-4:
            return None
    mix, info = render_clip(src, spec["cond"], _pool, rng)
    write_flac(OUT / "clips" / f"{spec['item_id']}.flac", mix)
    row = {k: spec[k] for k in ["item_id", "split", "label", "role", "source_corpus", "source_path", "source_group", "source_class", "synth_family"]}
    row.update(snr_db=info["snr_db"], condition=info["condition"], bg_type=info["bg_type"], bg_source=info["bg_source"],
               rir_source=info["rir_source"], onset_s=info["onset_s"], offset_s=info["offset_s"],
               pre_norm_dbfs=info["pre_norm_dbfs"], target_dbfs=info["target_dbfs"],
               src_active_s=(info["offset_s"] - info["onset_s"]) if src is not None else np.nan)
    return row


def main():
    rng = np.random.default_rng(SEED)
    a = load_assignment(); a = a[a.split == SPLIT]
    specs = []

    def add(kind, label, role, corpus, path, group, cls, fam, cond):
        specs.append(dict(kind=kind, label=label, role=role, source_corpus=corpus, source_path=path, path=path, source_group=group,
                          source_class=cls, synth_family=fam, cond=cond, split=SPLIT))

    for r in a[a.role == "doorbell"].itertuples():
        for c in M.CONDITIONS:
            add("src", 1, "doorbell", r.corpus, r.path, r.source_group, "doorbell", "", c)
    sm = pd.read_csv(OUT / "synth_manifest.csv")
    for r in sm.itertuples():
        for c in M.CONDITIONS:
            add("src", 1, "doorbell_synth", "synth", r.path, f"synth/{r.family}", "doorbell", r.family, c)
    neg = a[a.role.isin(["hard_negative", "knock"])]
    gn = a[a.role == "general_negative"].copy()
    gn["cls"] = [src_class(r) for r in gn.itertuples()]
    alloc = waterfill(gn.cls.value_counts().to_dict(), CAP_GN, rng)
    gsel = pd.concat([g.sample(alloc[k], random_state=SEED) for k, g in gn.groupby("cls") if alloc.get(k, 0) > 0])
    for df in (neg, gsel):
        for r in df.itertuples():
            cls = r.cls if hasattr(r, "cls") else src_class(r)
            add("src", 0, r.role, r.corpus, r.path, r.source_group, cls, "", str(rng.choice(M.CONDITIONS)))
    for i in range(N_BG):
        add("bg", 0, "background", "bg", "", "", "background", "", "bgonly")
    order = rng.permutation(len(specs))
    specs = [specs[i] for i in order]
    for i, s in enumerate(specs):
        s["idx"] = i; s["item_id"] = f"{SPLIT}_{i:05d}"
    print(SPLIT, "items:", len(specs), "pos:", sum(s["label"] for s in specs))
    with mp.Pool(7, initializer=init) as p:
        rows = [r for r in tqdm(p.imap(work, specs, chunksize=16), total=len(specs)) if r is not None]
    m = pd.DataFrame(rows)
    m.to_csv(OUT / "manifest.csv", index=False)
    print(m.groupby(["label", "role"]).size())


if __name__ == "__main__":
    main()

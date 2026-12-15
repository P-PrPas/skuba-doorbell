#!/usr/bin/env python
"""Phase 2A: build data/splits/split_assignment.csv (+ SPLITS.md). Run: python scripts/make_splits.py"""
import sys, itertools
from pathlib import Path
import numpy as np, pandas as pd
from tqdm import tqdm
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from doorbell import splits as S
from doorbell.audio_io import load_16k_mono
from doorbell.fingerprint import logmel_floor, similarity

DUP_THR = float(sys.argv[1]) if len(sys.argv) > 1 else 0.95
out = ROOT / "data/splits"; out.mkdir(parents=True, exist_ok=True)
df = S.load_inventory()
stats = S.assign(df)
log = [f"group-crossing groups resolved: {stats}"]

# --- silent / low-peak doorbells; fingerprints
pos = df[df.role == "doorbell"]
feats, peaks = {}, {}
for r in tqdm(pos.itertuples(), total=len(pos), desc="fingerprints"):
    x = load_16k_mono(ROOT / r.path)
    peaks[r.row_id] = float(np.abs(x).max()) if len(x) else 0.0
    feats[r.row_id] = logmel_floor(x) if len(x) > 1600 and peaks[r.row_id] > 0 else None
silent = [i for i, p in peaks.items() if p < 0.01]
silent += list(pos[pos.path.str.contains("151893")].row_id)
n = S.drop_ids(df, set(silent), "silent_or_peak<0.01")
log.append(f"dropped silent/low-peak doorbells: {n}")

# --- near-duplicate check across splits
live = df[(df.role == "doorbell") & (df.split != "drop")]
ids = {s: list(live[live.split == s].row_id) for s in ["train", "val", "test"]}
pairs = []
for a, b in (("test", "train"), ("test", "val"), ("val", "train")):
    for i, j in tqdm(list(itertools.product(ids[a], ids[b])), desc=f"dups {a}x{b}", mininterval=5):
        if feats[i] is None or feats[j] is None: continue
        pairs.append((i, j, a, b, similarity(feats[i], feats[j])))
P = pd.DataFrame(pairs, columns=["row_a", "row_b", "split_a", "split_b", "sim"])
P.to_csv(out / "dup_pairs_all.csv", index=False)
log.append("cross-split pair similarity quantiles: " + str(P.sim.quantile([.5, .9, .99, .999, 1]).round(3).to_dict()))
log.append(f"pairs >= 0.8: {(P.sim>=.8).sum()}, >= 0.9: {(P.sim>=.9).sum()}, >= {DUP_THR}: {(P.sim>=DUP_THR).sum()}")
dups = P[P.sim >= DUP_THR].copy()
dups["path_a"] = dups.row_a.map(df.path); dups["path_b"] = dups.row_b.map(df.path)
dups.to_csv(out / "dup_pairs_flagged.csv", index=False)
# remove from the non-test side (b side, i.e. the lower-priority split)
nd = S.drop_ids(df, set(dups.row_b), "near_duplicate_of_higher_split")
log.append(f"near-duplicate positives removed from non-test side: {nd} (pairs flagged {len(dups)})")
# within-test duplicates (information only)
tid = ids["test"]; wt = []
for i, j in itertools.combinations(tid, 2):
    if feats[i] is not None and feats[j] is not None:
        s = similarity(feats[i], feats[j])
        if s >= DUP_THR: wt.append((i, j, s))
log.append(f"within-test duplicate pairs (kept, info): {len(wt)}")

keep = [c for c in df.columns if c != "extra"]
df[keep].to_csv(out / "split_assignment.csv", index=False)
t = S.summary_table(df)
md = ["# SKUBA-DB-Bench v1 splits", "", "Assignment by **source_group** (FSD50K uploader / AudioSet ytid / ESC-50 freesound id / MUSAN file / DEMAND environment / RIR room).",
      "File: `data/splits/split_assignment.csv` (column `split` in train/val/test/drop, `drop_reason`). Built by `scripts/make_splits.py` (seed %d)." % S.SEED, "",
      "## Rules actually applied",
      "- Doorbell: test = FSD50K eval + AudioSet eval; val = FSD50K dev_val + 30% of AudioSet bal_train groups; train = rest.",
      "- Negatives (hard/knock/general): test = FSD50K eval + AudioSet eval + ESC-50 fold5; val = FSD50K dev_val + ESC-50 fold4 + 50% of AudioSet bal_train groups; train = rest.",
      "- Group crossing: any group with a clip in test -> its non-test clips are dropped. FSD50K dev uploaders spread over train/val (926 groups) are moved *whole* to val (p=0.10) or train (instead of dropping, to keep val size).",
      "- Dropped: FSD50K 151893 (silent) and doorbells with peak < 0.01; RIRS_NOISES point-source noises (byte-identical copies of MUSAN noise/free-sound); near-duplicate positives (below).",
      "- DEMAND by environment: test = %s; val = %s; train = other 10." % (S.DEMAND_TEST, S.DEMAND_VAL),
      "- MUSAN 70/10/20 by file stratified by sub-corpus (speaker/artist ids are not in MUSAN metadata; file is the finest available unit). RIRs: real RIRs by room (RVB2014/RWCP/AIR), simulated by room (600 rooms), 70/10/20; isotropic noises follow their room's split.",
      "", "## Log", *[f"- {l}" for l in log], "", "## Counts per role x split", "", t.to_markdown(), "",
      "Dropped rows: " + str(df[df.split == 'drop'].drop_reason.value_counts().to_dict())]
(out / "SPLITS.md").write_text("\n".join(md))
(ROOT / "results/benchmark").mkdir(parents=True, exist_ok=True)
(ROOT / "results/benchmark/splits.md").write_text("\n".join(md))
print("\n".join(md))

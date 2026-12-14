#!/usr/bin/env python
"""Trial 4: verify the mining streams use TRAIN-split material only and are group-disjoint from val/test.
Checks (1) every source path recorded in scenes.csv / distractors.csv / events.csv maps to a train row of split_assignment.csv, positives.csv (train) or the Freesound train CSVs;
(2) the set of source groups of everything recorded is disjoint from all val/test source groups (assignment + positives + Freesound files);
(3) Freesound train uploader groups are disjoint from val/test groups of the assignment.  Pools are train-only by construction (BGPool('train'), asg.split=='train')."""
import sys, re
from pathlib import Path
import numpy as np, pandas as pd
ROOT = Path(__file__).resolve().parents[1]
asg = pd.read_csv(ROOT / "data/splits/split_assignment.csv", low_memory=False)
pos = pd.read_csv(ROOT / "data/bench_v2/positives.csv", low_memory=False)
fh = pd.read_csv(ROOT / "data/raw/freesound/freesound_hardnegs.csv"); fd = pd.read_csv(ROOT / "data/raw/freesound/freesound_doorbells.csv")
grp = {}; split = {}
for df, col in ((asg, "source_group"), (pos, "source_group" if "source_group" in pos else None), (fh, "source_group"), (fd, "source_group")):
    if col is None: continue
    for p, g, s in zip(df.path, df[col], df.split):
        grp[p] = g; split[p] = s
vt = set(asg[asg.split.isin(["val", "test"])].source_group.astype(str)) | set(pos[pos.split.isin(["val", "test"])].get("source_group", pd.Series(dtype=str)).astype(str)) \
     | set(fh[fh.split.isin(["val", "test"])].source_group.astype(str)) | set(fd[fd.split.isin(["val", "test"])].source_group.astype(str))
trg = set(asg[asg.split == "train"].source_group.astype(str)) | set(fh[fh.split == "train"].source_group.astype(str)) | set(fd[fd.split == "train"].source_group.astype(str))
print("train groups ∩ (val/test groups) over all pools:", len(trg & vt))
for s in sys.argv[1:]:
    d = ROOT / "data/mining" / s / "stream"; paths = set()
    for f, cols in (("scenes.csv", ["source"]), ("distractors.csv", ["source_path"]), ("events.csv", ["source"])):
        if (d / f).exists():
            try: x = pd.read_csv(d / f)
            except pd.errors.EmptyDataError: continue
            for c in cols:
                if c not in x: continue
                for v in x[c].dropna().astype(str):
                    for t in re.split(r"[&|]|\(\+\d+ tonal clips\)", v):
                        t = t.strip().removeprefix("audioset:").removeprefix("fsd50k:")
                        if t.startswith("data/"): paths.add(t)
    unk = [p for p in paths if p not in split]; nontrain = [p for p in paths if split.get(p) not in (None, "train")]
    g = {str(grp[p]) for p in paths if p in grp}
    print(f"{s}: {len(paths)} distinct recorded source files, {len(g)} groups; not found in any manifest: {len(unk)} (e.g. {unk[:2]}); non-train rows: {len(nontrain)}; groups in val/test: {len(g & vt)}")
x = trg & vt
if x: print("overlapping groups (train∩val/test):", list(x)[:5], [ (df.name if hasattr(df,'name') else '', ) for df in ()])

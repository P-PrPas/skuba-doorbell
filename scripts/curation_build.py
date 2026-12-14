#!/usr/bin/env python
"""Apply configs/doorbell_curation.yaml to all FSD50K doorbell positives (train/val/test/drop), the AudioSet strong crops (kept: audioset_strong),
the Freesound-harvest positives and the harvest exclude list. Writes results/curation/doorbell_subtypes.csv, summary and audit lists.
Human metadata only (data/raw/freesound/meta/curation_meta.csv from scripts/curation_fetch_meta.py)."""
import sys
from pathlib import Path
import pandas as pd
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT / "src"))
from doorbell.curation import classify
import os; os.chdir(ROOT)
meta = pd.read_csv("data/raw/freesound/meta/curation_meta.csv").set_index("id")
rows = []
def add(source, i, path, split, name, tags, desc, found, extra=None):
    st, rule, hn, m = classify(name, tags, desc, found)
    rows.append(dict(source=source, id=i, path=path, split=split, name=name, tags=tags, subtype=st, rule=rule, matched=m, hardneg_if_neg=hn, found=found, **(extra or {})))
p = pd.read_csv("data/bench_v2/positives.csv")
for r in p.itertuples():
    if r.corpus == "audioset":
        rows.append(dict(source="audioset", id=Path(r.path).stem, path=r.path, split=r.split, name="", tags="", subtype="audioset_strong", rule="human_strong_label", matched="", hardneg_if_neg=False, found=True, label_quality=r.label_quality))
    else:
        i = int(Path(r.path).stem); m = meta.loc[i]
        add("fsd50k", i, r.path, r.split, m["name"], m["tags"], m["description"], bool(m["found"]), dict(label_quality=r.label_quality))
a = pd.read_csv("data/splits/split_assignment.csv", low_memory=False); d = a[(a.role == "doorbell") & (a.corpus == "fsd50k") & (a.split == "drop")]
for r in d.itertuples():
    i = int(Path(r.path).stem); m = meta.loc[i]; add("fsd50k", i, r.path, "drop", m["name"], m["tags"], m["description"], bool(m["found"]), dict(label_quality="fsd_dropped"))
h = pd.read_csv("data/raw/freesound/freesound_doorbells.csv")
for r in h.itertuples():
    m = meta.loc[r.id]; add("freesound_harvest", r.id, r.path, r.split, m["name"] if m["found"] else r.name, m["tags"] if m["found"] else r.tags, m["description"], True, dict(label_quality=r.train_quality))
x = pd.read_csv("data/raw/freesound/freesound_excluded_possible_hardnegs.csv")
for r in x.itertuples():
    add("harvest_excluded", r.id, "", "excluded", r.name, r.tags, r.description, True, dict(label_quality=r.reason))
out = pd.DataFrame(rows); Path("results/curation").mkdir(exist_ok=True)
out.to_csv("results/curation/doorbell_subtypes.csv", index=False)
tab = out.groupby(["source", "split", "subtype"]).size().unstack(fill_value=0)
tab["total"] = tab.sum(1)
with open("results/curation/summary.md", "w") as f:
    f.write("# Doorbell subtype curation (rules: configs/doorbell_curation.yaml; metadata only)\n\nCounts per source x split x subtype\n\n" + tab.to_markdown() + "\n")
print(tab.to_string())
for src, sp in [("fsd50k", "test"), ("fsd50k", "val")]:
    print(f"\n==== {src} {sp} ====")
    for st, g in out[(out.source == src) & (out.split == sp)].groupby("subtype"):
        print(f"-- {st} ({len(g)})")
        for r in g.itertuples(): print(f"   {r.id:>8} [{r.rule}:{r.matched}] {str(r.name)[:60]!r} tags={str(r.tags)[:70]}")

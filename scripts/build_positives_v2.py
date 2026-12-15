#!/usr/bin/env python
"""SKUBA-DB-Bench v2 step 1: human-label based filtering/cropping of real doorbell positives.
Output: data/bench_v2/positives.csv  (split_assignment rows with role==doorbell and split in train/val/test, + label_quality, crop_start_s, crop_end_s, n_strong_seg)
  label_quality: strong (AudioSet strong Doorbell/Ding-dong segment, cropped to the union span +0.2 s) | fsd_verified (FSD50K, human verified) | weak (AudioSet train clip not in strong set)
Rules: AudioSet clip in strong set w/o doorbell segment -> dropped everywhere; not in strong set -> dropped in val/test, kept as 'weak' in train.
Split membership = v1 split_assignment.csv (unchanged). Counts -> results/benchmark/bench_v2_positives.md"""
import sys
from pathlib import Path
import numpy as np, pandas as pd
ROOT = Path(__file__).resolve().parents[1]
S = ROOT / "data/raw/audioset_strong"; AS = ROOT / "data/raw/audioset"
DB = {"/m/03wwcy": "Doorbell", "/m/07r67yg": "Ding-dong"}
MARGIN = 0.2

def starts():
    d = {}
    for f in ("balanced_train_segments.csv", "unbalanced_train_segments.csv", "eval_segments.csv"):
        for l in open(AS / f):
            if l.startswith("#"): continue
            p = l.split(",", 3)
            d.setdefault(p[0].strip(), set()).add(float(p[1]))
    return d

def main():
    a = pd.read_csv(ROOT / "data/splits/split_assignment.csv", low_memory=False)
    pos = a[(a.role == "doorbell") & (a.split.isin(["train", "val", "test"]))].copy()
    st = starts()
    tr = pd.read_csv(S / "audioset_train_strong.tsv", sep="\t"); ev = pd.read_csv(S / "audioset_eval_strong.tsv", sep="\t")
    sg = pd.concat([tr.assign(src="train"), ev.assign(src="eval")], ignore_index=True)
    sg["ytid"] = sg.segment_id.str.rsplit("_", n=1).str[0]; sg["start_ms"] = sg.segment_id.str.rsplit("_", n=1).str[1].astype(int)
    in_strong = {(y, s) for y, s in zip(sg.ytid, sg.start_ms)}
    dbs = sg[sg.label.isin(DB)]
    segs = {k: g for k, g in dbs.groupby("segment_id")}
    fp = pd.read_csv(S / "audioset_eval_strong_framed_posneg.tsv", sep="\t")
    fp_db = set(fp[fp.label.isin(DB) & (fp.present == "PRESENT")].segment_id)
    rows, log = [], dict(start_mismatch=0)
    for r in pos.itertuples():
        d = r._asdict(); d.pop("Index")
        if r.corpus == "fsd50k":
            d.update(label_quality="fsd_verified", crop_start_s=np.nan, crop_end_s=np.nan, n_strong_seg=0, strong_in_framed=np.nan)
        else:
            cands = [s for s in st.get(r.source_group, []) if (r.source_group, int(round(s * 1000))) in in_strong]
            if not cands:
                if r.split == "train": d.update(label_quality="weak", crop_start_s=np.nan, crop_end_s=np.nan, n_strong_seg=0, strong_in_framed=np.nan)
                else: d.update(label_quality="drop_not_in_strong")
            else:
                sid = f"{r.source_group}_{int(round(cands[0] * 1000))}"
                if sid in segs:
                    g = segs[sid]
                    d.update(label_quality="strong", crop_start_s=max(g.start_time_seconds.min() - MARGIN, 0.0), crop_end_s=min(g.end_time_seconds.max() + MARGIN, 10.0),
                             n_strong_seg=len(g), strong_in_framed=float(sid in fp_db))
                else:
                    d.update(label_quality="drop_strong_no_doorbell")
        rows.append(d)
    P = pd.DataFrame(rows)
    kept = P[~P.label_quality.str.startswith("drop")].copy()
    # leakage check: no source group in two splits (within the kept positives and vs all test-assigned rows)
    g = kept.groupby("source_group").split.nunique(); assert (g == 1).all(), "group crosses splits"
    tst = set(a[a.split == "test"].source_group); trn_pos = set(kept[kept.split == "train"].source_group)
    assert not (tst & trn_pos), "train positive group present in test"
    kept.to_csv(ROOT / "data/bench_v2/positives.csv", index=False)
    P.to_csv(ROOT / "data/bench_v2/positives_all_decisions.csv", index=False)
    v1 = pos.assign(src=pos.corpus).groupby(["split", "corpus"]).size().unstack(fill_value=0)
    cnt = P.groupby(["split", "label_quality"]).size().unstack(fill_value=0)
    cnt_k = kept.groupby(["split", "label_quality"]).size().unstack(fill_value=0)
    cs = kept[kept.label_quality == "strong"]
    L = ["# SKUBA-DB-Bench v2: real positive lists (human-label filtering)", "",
         "Built by `scripts/build_positives_v2.py` from `data/splits/split_assignment.csv` (v1 split membership) + AudioSet Strong TSVs (`data/raw/audioset_strong/`).", "",
         "## Decisions per split (all v1 doorbell rows with split in train/val/test)", "", cnt.to_markdown(), "",
         "## Kept positives per split x label_quality", "", cnt_k.to_markdown(), "",
         "## v1 real positives per split x corpus (for comparison)", "", v1.to_markdown(), "",
         f"Strong crops: n={len(cs)}, median crop {np.median(cs.crop_end_s - cs.crop_start_s):.2f} s, mean {np.mean(cs.crop_end_s - cs.crop_start_s):.2f} s, "
         f"segments per clip median {cs.n_strong_seg.median():.0f}.", "",
         f"Cross-check vs eval framed_posneg (clips with PRESENT doorbell/ding-dong frames): strong-kept eval-test clips flagged present in framed file: {int(cs[cs.split=='test'].strong_in_framed.sum())} / {int((cs.split=='test').sum())}.", "",
         "Leakage check passed: no source group in more than one split among kept positives; no train positive group is assigned to test."]
    (ROOT / "results/benchmark/bench_v2_positives.md").write_text("\n".join(L)); print("\n".join(L))

if __name__ == "__main__":
    main()

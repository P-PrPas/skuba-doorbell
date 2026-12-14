"""Rule-based doorbell subtype curation from Freesound metadata (configs/doorbell_curation.yaml). Human metadata only; no model scores."""
import re
from functools import lru_cache
from pathlib import Path
import numpy as np
import pandas as pd
import yaml

ROOT = Path(__file__).resolve().parents[2]
CFG = ROOT / "configs" / "doorbell_curation.yaml"


@lru_cache(maxsize=1)
def load_rules(path=CFG):
    cfg = yaml.safe_load(Path(path).read_text())
    for r in cfg["rules"]:
        r["_re"] = [re.compile(p, re.I) for p in r["any"]]
    return cfg


def fields_of(name, tags, desc):
    name = "" if pd.isna(name) else str(name)
    name = re.sub(r"\.(wav|mp3|flac|aiff?|ogg|m4a)$", "", name, flags=re.I)
    tags = "" if pd.isna(tags) else str(tags).replace("|", " ")
    desc = "" if pd.isna(desc) else str(desc)
    return dict(name=re.sub(r"[_]+", " ", name), tags=tags, desc=desc)


def classify(name, tags, desc, found=True):
    """-> (subtype, rule_id, hardneg:bool, matched_text)"""
    if not found:
        return "unknown", "missing_metadata", False, ""
    cfg = load_rules(); f = fields_of(name, tags, desc)
    for r in cfg["rules"]:
        if r.get("unless_name") and re.search(r["unless_name"], f["name"], re.I):
            continue
        for fld in r["fields"]:
            for rx in r["_re"]:
                m = rx.search(f[fld])
                if m:
                    return r["subtype"], r["id"], bool(r.get("hardneg", False)), f"{fld}:{m.group(0)}"
    return "unknown", "no_rule", False, ""


# ------------------------------------------------------------------ benchmark-event helpers (evaluation subsets/filters on frozen manifests)
@lru_cache(maxsize=1)
def _subtype_by_path():
    d = pd.read_csv(ROOT / "results/curation/doorbell_subtypes.csv")
    d = d[d.source.isin(["fsd50k", "audioset"])]
    return dict(zip(d.path, d.subtype))


def event_subtypes(ev):
    """subtype per stream event (frozen events.csv `source`): curated subtype for FSD50K, audioset_strong, `synthetic` for synth. Unknown path -> KeyError."""
    m = _subtype_by_path(); out = []
    for s in ev.source.astype(str):
        if s.startswith("synth"):
            out.append("synthetic")
        else:
            out.append(m[s.split(":", 1)[1]])
    return pd.Series(out, index=ev.index)


def curated_mask(ev):
    """real events whose subtype != not_doorbell (not_doorbell events stay in the stream: a detection inside is neither hit nor FA)."""
    st = event_subtypes(ev)
    return ((st != "synthetic") & (st != "not_doorbell")).values


# ------------------------------------------------------------------ TRAIN-side use (Trial 5)
HANDBELL_W = 0.5


@lru_cache(maxsize=1)
def train_map():
    """path -> (subtype, hardneg_if_neg) for FSD50K-train and Freesound-harvest positives (only these two sources are curated by metadata)."""
    d = pd.read_csv(ROOT / "results/curation/doorbell_subtypes.csv")
    d = d[(d.split == "train") & d.source.isin(["fsd50k", "freesound_harvest"])]
    return {r.path: (r.subtype, bool(r.hardneg_if_neg)) for r in d.itertuples()}


def curated_train_negatives():
    """not_doorbell train items that are bell-like (hardneg flag) -> DataFrame(path, id, source, subtype, rule) to be used as train hard negatives."""
    d = pd.read_csv(ROOT / "results/curation/doorbell_subtypes.csv")
    return d[(d.split == "train") & d.source.isin(["fsd50k", "freesound_harvest"]) & (d.subtype == "not_doorbell") & d.hardneg_if_neg.astype(bool)].reset_index(drop=True)


def relabel_windows(label, w, srcs):
    """Embedding-window label fix. label/w arrays, srcs = per-window 'path|path|' strings of the POSITIVE events.
    all events not_doorbell: -> label 0 (weight 1, a hard negative) if any is bell-like, else dropped; mixed not_doorbell + valid -> dropped;
    mechanical_handbell events weight x0.5 (averaged over the window's events). -> (label, w, keep, stats)"""
    M = train_map(); label = np.array(label, np.float32); w = np.array(w, np.float32); keep = np.ones(len(label), bool)
    st = dict(to_neg=0, dropped_allbad=0, dropped_mixed=0, handbell_down=0)
    for i in np.flatnonzero(label == 1):
        parts = [p for p in str(srcs[i]).split("|") if p]
        sub = [M[p] for p in parts if p in M]
        if not sub:
            continue
        bad = [s for s in sub if s[0] == "not_doorbell"]
        if not bad:
            f = sum(HANDBELL_W if s[0] == "mechanical_handbell" else 1.0 for s in sub) + (len(parts) - len(sub))
            if f < len(parts):
                w[i] *= f / len(parts); st["handbell_down"] += 1
        elif len(bad) == len(parts):
            if any(s[1] for s in bad): label[i] = 0; w[i] = 1.0; st["to_neg"] += 1
            else: keep[i] = False; st["dropped_allbad"] += 1
        else:
            keep[i] = False; st["dropped_mixed"] += 1
    return label, w, keep, st

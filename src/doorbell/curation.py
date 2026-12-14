"""Rule-based doorbell subtype curation from Freesound metadata (configs/doorbell_curation.yaml). Human metadata only; no model scores."""
import re
from functools import lru_cache
from pathlib import Path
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

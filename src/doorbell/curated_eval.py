"""Curated stream evaluation from SAVED scores (no re-inference). Official headline = real-event recall, tuned on real val events;
curated headline = recall over real events with subtype != not_doorbell, tuned on curated val events (val_union 36 h, or val_long 12 h if val_long2 scores are missing)."""
import json
from pathlib import Path
import numpy as np, pandas as pd
from . import eval as E
from .curation import event_subtypes, curated_mask
from .benchver import SCORES

SUBTYPES = ["chime_dingdong", "electronic_melody", "ringing_bell_electric", "buzzer", "mechanical_handbell", "audioset_strong", "unknown", "not_doorbell", "synthetic"]


def load_scores(name, tune="val_union"):
    d = SCORES / name
    ts = np.load(d / "test_stream.npy"); hop = 86400.0 / len(ts)
    if tune == "val_union":
        v = np.concatenate([np.load(d / "val_long_stream.npy"), np.load(d / "val_long2_stream.npy")])
    else:
        v = np.load(d / "val_long_stream.npy")
    assert abs(len(v) * hop - (36 if tune == "val_union" else 12) * 3600) < 1.0, (name, len(v), hop)
    return v, ts, hop


def _boot(hit, src, m):
    return E.boot_recall_by_source(hit[m], src[m])[:2]


def curated_row(name, tune="val_union"):
    vs, ts, hop = load_scores(name, tune)
    ev_v, ev_t = E.load_events(tune), E.load_events("test")
    hv, ht = len(vs) * hop / 3600, len(ts) * hop / 3600
    rm_v, rm_t = E.real_mask(ev_v), E.real_mask(ev_t); cm_v, cm_t = curated_mask(ev_v), curated_mask(ev_t)
    st_t = event_subtypes(ev_t).values; src_t = ev_t.source.values
    out = dict(model=name, tune=tune, hop=hop, n_real_test=int(rm_t.sum()), n_cur_test=int(cm_t.sum()), n_real_val=int(rm_v.sum()), n_cur_val=int(cm_v.sum()))
    for key, tm in (("official", rm_v), ("curated", cm_v)):
        b = E.grid_search(vs, ev_v, hop, hv, tune_mask=tm)
        r = E.evaluate_pp(ts, ev_t, hop, b["k"], b["thr"], ht)
        hit = r["hit"]
        o = dict(k=b["k"], thr=b["thr"], val_recall_in_sample=float(b["hit"][tm].mean()), val_fa_h=b["fa_per_h"], fa=r["fa"], fa_h=r["fa_per_h"], fa_h_ci=E.poisson_ci(r["fa"], ht),
                 real_recall=float(hit[rm_t].mean()), real_ci=_boot(hit, src_t, rm_t), cur_recall=float(hit[cm_t].mean()), cur_ci=_boot(hit, src_t, cm_t), lat_median=r["lat_median"])
        o["by_subtype"] = {s: dict(recall=float(hit[st_t == s].mean()), n_events=int((st_t == s).sum()), n_sources=int(len(set(src_t[st_t == s]))), n_hit=int(hit[st_t == s].sum())) for s in SUBTYPES if (st_t == s).any()}
        # sources never detected (any event hit) at this op point
        d = pd.DataFrame(dict(src=src_t, st=st_t, hit=hit, snr=ev_t.snr_db.values, cond=ev_t.condition.values))
        g = d[(st_t != "synthetic")].groupby("src").agg(st=("st", "first"), n=("hit", "size"), n_hit=("hit", "sum"))
        o["never_detected_sources"] = g[g.n_hit == 0].reset_index().to_dict("records")
        o["n_sources_real"] = int(len(g)); o["n_sources_curated"] = int((g.st != "not_doorbell").sum())
        out[key] = o
    return out

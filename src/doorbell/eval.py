"""Evaluation harness: clip metrics + stream metrics with val-tuned post-processing."""
import json
import numpy as np
import pandas as pd
import soundfile as sf
from pathlib import Path

import os
from .benchver import ROOT, BENCH  # DOORBELL_BENCH=v1|v2 selects data/bench or data/bench_v2
# ONE-LINE SWITCH: knock clips are a negative role. True (or env DOORBELL_EXCLUDE_KNOCK=1) -> knocks are removed from all negative metrics
# (clip thresholds/AUPRC/FPR and stream FAs: detections inside a knock distractor are ignored). Knock FPR / trigger rate is always reported separately.
EXCLUDE_KNOCK_FROM_NEG = os.environ.get("DOORBELL_EXCLUDE_KNOCK", "0") == "1"
CHUNK_S = 600.0
COOLDOWN_S = 3.0
TOL_S = 1.0


# ------------------------------------------------------------------ basic metrics
def auroc(pos, neg):
    from scipy.stats import rankdata
    s = np.concatenate([pos, neg])
    r = rankdata(s)
    return float((r[: len(pos)].sum() - len(pos) * (len(pos) + 1) / 2) / (len(pos) * len(neg)))


def auprc(pos, neg):
    s = np.concatenate([pos, neg]); y = np.concatenate([np.ones(len(pos)), np.zeros(len(neg))])
    o = np.argsort(-s, kind="stable"); y = y[o]; s = s[o]
    tp = np.cumsum(y); fp = np.cumsum(1 - y)
    last = np.r_[s[1:] != s[:-1], True]  # distinct thresholds
    tp, fp = tp[last], fp[last]
    prec = tp / (tp + fp); rec = tp / y.sum()
    return float(np.sum(np.diff(np.r_[0, rec]) * prec))


def thr_at_fpr(neg, fpr=0.01):
    """smallest threshold t with mean(neg >= t) <= fpr (detections are score >= t)."""
    s = np.sort(neg)[::-1]
    k = int(np.floor(fpr * len(s)))
    return float(np.nextafter(s[k], np.inf)) if k < len(s) else float(s[-1])


def recall_at_fpr(pos, neg, fpr=0.01):
    return float(np.mean(pos >= thr_at_fpr(neg, fpr)))


# ------------------------------------------------------------------ model running
def run_clips(model, split, progress=True):
    m = pd.read_csv(BENCH / split / "manifest.csv")
    out = []
    it = m.item_id
    if progress:
        from tqdm import tqdm
        it = tqdm(it, desc=f"clips/{split}", mininterval=10)
    for iid in it:
        x, sr = sf.read(BENCH / split / "clips" / f"{iid}.flac", dtype="float32")
        assert sr == model.sr
        out.append(np.asarray(model.scores(x), np.float32))
    n = {len(o) for o in out}
    assert len(n) == 1, f"variable frame counts {n}"
    return np.stack(out)


def run_stream(model, split, progress=True):
    files = sorted((BENCH / split / "stream").glob("chunk_*.flac"))
    out = []
    it = files
    if progress:
        from tqdm import tqdm
        it = tqdm(files, desc=f"stream/{split}", mininterval=10)
    for f in it:
        x, sr = sf.read(f, dtype="float32")
        out.append(np.asarray(model.scores(x), np.float32))
    return np.concatenate(out)  # contiguous 600 s chunks -> global timeline


# ------------------------------------------------------------------ clip metrics
N_BOOT_CLIP = 300


def _boot_clip(pos, neg_hard, thr, n=N_BOOT_CLIP, seed=0):
    """95% bootstrap CIs: positives resampled by SOURCE clip (all conditions of a source move together), negatives by item."""
    rng = np.random.default_rng(seed)
    g = {k: v for k, v in pos.groupby("source_path").indices.items()}
    keys = list(g)
    ps, hit, cond = pos.score.values, (pos.score.values >= thr), pos.condition.values
    ns = neg_hard.score.values
    out = {"auprc_hard": [], "recall_at_fpr1_hard": [], "recall": [], "recall_snr0": []}
    for _ in range(n):
        idx = np.concatenate([g[keys[i]] for i in rng.integers(len(keys), size=len(keys))])
        nn = ns[rng.integers(len(ns), size=len(ns))]
        out["auprc_hard"].append(auprc(ps[idx], nn)); out["recall_at_fpr1_hard"].append(recall_at_fpr(ps[idx], nn, 0.01))
        out["recall"].append(hit[idx].mean()); m = cond[idx] == "snr0"
        out["recall_snr0"].append(hit[idx][m].mean() if m.any() else np.nan)
    return {k: [float(np.nanpercentile(v, 2.5)), float(np.nanpercentile(v, 97.5))] for k, v in out.items()}


def clip_report(sc_val, man_val, sc_test, man_test, boot=True):
    cs_v, cs_t = sc_val.max(1), sc_test.max(1)
    rep = {"exclude_knock_from_neg": EXCLUDE_KNOCK_FROM_NEG}
    nv = (man_val.label.values == 0) & ~(man_val.role.values == "knock") if EXCLUDE_KNOCK_FROM_NEG else (man_val.label.values == 0)
    thr = thr_at_fpr(cs_v[nv], 0.01)  # val-chosen: FPR=1% over all val negatives (knock excluded if switch on)
    rep["val_threshold_fpr1pct"] = thr
    t = man_test.copy(); t["score"] = cs_t
    if "label_quality" not in t: t["label_quality"] = "na"
    pos = t[t.label == 1]
    hardroles = ["hard_negative"] if EXCLUDE_KNOCK_FROM_NEG else ["hard_negative", "knock"]
    allneg = (t.label == 0) & ~((t.role == "knock") & EXCLUDE_KNOCK_FROM_NEG)
    for name, negm in (("hard", t.role.isin(hardroles)), ("all", allneg)):
        neg = t[negm & (t.label == 0)]
        rep[f"vs_{name}"] = dict(n_pos=len(pos), n_neg=len(neg), auprc=auprc(pos.score.values, neg.score.values),
                                 prevalence=len(pos) / (len(pos) + len(neg)),
                                 auroc=auroc(pos.score.values, neg.score.values),
                                 recall_at_fpr1=recall_at_fpr(pos.score.values, neg.score.values, 0.01))
    posr = pos[pos.role != "doorbell_synth"]  # real positives only (RoboCup: any traditional doorbell sound -> real sources are the headline)
    hardneg = t[t.role.isin(hardroles) & (t.label == 0)]
    rep["real_pos"] = dict(n_pos=len(posr), auprc_hard=auprc(posr.score.values, hardneg.score.values),
                           recall_at_fpr1_hard=recall_at_fpr(posr.score.values, hardneg.score.values, 0.01), recall_val_thr=float((posr.score >= thr).mean()))
    pos = pos.assign(hit=pos.score >= thr)
    rep["recall"] = float(pos.hit.mean())
    rep["recall_by_condition"] = pos.groupby("condition").hit.mean().round(4).to_dict()
    rep["recall_by_label_quality"] = {k: dict(recall=round(float(g.hit.mean()), 4), n_sources=int(g.source_path.nunique())) for k, g in pos.groupby("label_quality")}
    rep["recall_by_label_quality_condition"] = {f"{k[0]}/{k[1]}": round(v, 4) for k, v in pos.groupby(["label_quality", "condition"]).hit.mean().items()}
    pos = pos.assign(src=np.where(pos.role == "doorbell_synth", "synthetic_unseen", "real"))
    rep["recall_by_source"] = pos.groupby("src").hit.mean().round(4).to_dict()
    rep["recall_by_source_condition"] = {f"{k[0]}/{k[1]}": round(v, 4) for k, v in pos.groupby(["src", "condition"]).hit.mean().items()}
    rep["recall_by_corpus"] = pos.groupby("source_corpus").hit.mean().round(4).to_dict()
    negall = t[t.label == 0].assign(fa=lambda d: d.score >= thr)
    rep["fpr_by_negative_role"] = negall.groupby("role").fa.mean().round(4).to_dict()
    kn = negall[negall.role == "knock"]
    rep["knock_fpr"] = dict(n=len(kn), fpr=float(kn.fa.mean()) if len(kn) else float("nan"), n_fa=int(kn.fa.sum()))
    neg = negall[~((negall.role == "knock") & EXCLUDE_KNOCK_FROM_NEG)]
    rep["fpr_by_negative_class_top"] = neg.groupby("source_class").fa.agg(["mean", "size"]).query("size>=10").sort_values("mean", ascending=False).head(12)["mean"].round(3).to_dict()
    if "condition" in neg:
        rep["fpr_by_negative_condition"] = neg.groupby("condition").fa.mean().round(4).to_dict()
    rep["recall_snr0"] = rep["recall_by_condition"].get("snr0", float("nan"))
    rep["recall_synth_unseen"] = rep["recall_by_source"].get("synthetic_unseen", float("nan"))
    if boot:
        rep["ci95"] = _boot_clip(pos, t[t.role.isin(hardroles) & (t.label == 0)], thr)
    return rep


# ------------------------------------------------------------------ stream post-processing
def smooth(s, k):
    if k <= 1:
        return s
    c = np.concatenate([[0.0], np.cumsum(s, dtype=np.float64)])
    out = np.empty_like(s, dtype=np.float64)
    i = np.arange(len(s))
    lo = np.maximum(i + 1 - k, 0)
    out = (c[i + 1] - c[lo]) / (i + 1 - lo)  # trailing mean (shorter at the start)
    return out


def detect(s_smooth, thr, hop_s, cooldown_s=COOLDOWN_S):
    cand = np.flatnonzero(s_smooth >= thr)
    cool = int(round(cooldown_s / hop_s))
    dets = []
    while len(cand):
        d = cand[0]
        dets.append(d)
        cand = cand[np.searchsorted(cand, d + cool, side="left"):]
    return (np.array(dets) + 1) * hop_s  # frame i ends at (i+1)*hop_s


def match(dets, ev_on, ev_off, tol=TOL_S, ign=None, return_used=False):
    """-> hit[bool per event], latency[per event (nan if miss)], n_false_alarms
    ign: optional [(on, off)] intervals (knock distractors when EXCLUDE_KNOCK_FROM_NEG): detections in [on, off+tol] are neither hits nor FAs."""
    hit = np.zeros(len(ev_on), bool); lat = np.full(len(ev_on), np.nan)
    used = np.zeros(len(dets), bool)
    if ign is not None and len(ign):
        for a, b in ign:
            used |= (dets >= a) & (dets <= b + tol)
    for j, (a, b) in enumerate(zip(ev_on, ev_off)):
        m = (dets >= a) & (dets <= b + tol)
        used |= m
        if m.any():
            hit[j] = True; lat[j] = dets[m].min() - a
    if return_used:
        return hit, lat, int((~used).sum()), used
    return hit, lat, int((~used).sum())


# Trial 4: "val_union" = val_long (12 h) followed by val_long2 (24 h) as one 36 h tuning stream (events/distractors shifted by the length of the first part).
UNION = {"val_union": ("val_long", "val_long2")}
UNION_SHIFT_S = 12 * 3600.0


def _load_csv_g(split, name):
    d = pd.read_csv(BENCH / split / "stream" / name)
    d["on_g"] = d.chunk_idx * CHUNK_S + d.onset_s
    d["off_g"] = d.chunk_idx * CHUNK_S + d.offset_s
    return d


def _union(split, name):
    parts = []
    for i, p in enumerate(UNION[split]):
        d = _load_csv_g(p, name); d["on_g"] += i * UNION_SHIFT_S; d["off_g"] += i * UNION_SHIFT_S; d["part"] = p; parts.append(d)
    return pd.concat(parts, ignore_index=True)


def load_events(split):
    return _union(split, "events.csv") if split in UNION else _load_csv_g(split, "events.csv")


def load_distractors(split):
    return _union(split, "distractors.csv") if split in UNION else _load_csv_g(split, "distractors.csv")


def knock_ign(split):
    if not EXCLUDE_KNOCK_FROM_NEG:
        return None
    ds = load_distractors(split)
    return list(zip(ds[ds.role == "knock"].on_g, ds[ds.role == "knock"].off_g))


# HEADLINE (v2): recall over REAL-source events only (RoboCup: "any traditional doorbell sound"); synthetic-event recall is a diagnostic column.
# Post-processing is tuned on val_long real-event recall at <=1 FA/h (FAs are counted over the whole stream, independent of event type). v1 unchanged.
from .benchver import V2 as TUNE_ON_REAL


def real_mask(ev):
    return (~ev.source.astype(str).str.startswith("synth")).values


def evaluate_pp(scores, ev, hop_s, k, thr, hours, ign=None, tune_mask=None):
    d = detect(smooth(scores, k), thr, hop_s)
    hit, lat, fa = match(d, ev.on_g.values, ev.off_g.values, ign=ign)
    rm = real_mask(ev)
    rec_all = float(hit.mean()); rec_real = float(hit[rm].mean()) if rm.any() else float("nan"); rec_syn = float(hit[~rm].mean()) if (~rm).any() else float("nan")
    rec_tune = float(hit[tune_mask].mean()) if tune_mask is not None and tune_mask.any() else None  # Trial 5: curated tuning (mask over events)
    return dict(k=int(k), thr=float(thr), recall=rec_tune if rec_tune is not None else (rec_real if TUNE_ON_REAL else rec_all), recall_all=rec_all, recall_real=rec_real, recall_synth=rec_syn,
                fa=int(fa), fa_per_h=fa / hours,
                lat_median=float(np.nanmedian(lat)) if hit.any() else float("nan"),
                lat_p90=float(np.nanpercentile(lat, 90)) if hit.any() else float("nan"), n_events=len(ev), hit=hit)


def grid_search(scores, ev, hop_s, hours, ks=(1, 2, 3, 5, 8, 12, 20, 30), max_fa_h=1.0, ign=None, tune_mask=None):
    best = None
    for k in ks:
        s = smooth(scores, k)
        qs = 1 - np.logspace(-6, -0.5, 140)
        cands = np.unique(np.r_[np.quantile(s, qs), np.linspace(s.min(), s.max(), 60)[1:-1]])
        for thr in cands:
            r = evaluate_pp(scores, ev, hop_s, k, thr, hours, ign, tune_mask)
            if r["fa_per_h"] > max_fa_h:
                continue
            key = (r["recall"], -r["fa_per_h"], -(r["lat_median"] if r["lat_median"] == r["lat_median"] else 99), -k)
            if best is None or key > best[0]:
                best = (key, r)
    if best is None:  # infeasible: pick minimal FA
        r = evaluate_pp(scores, ev, hop_s, 30, float(scores.max()) + 1e-6, hours, ign)
        return r
    return best[1]


def curve(scores, ev, hop_s, hours, k, ign=None):
    s = smooth(scores, k)
    cands = np.unique(np.quantile(s, 1 - np.logspace(-6, -0.3, 120)))
    pts = []
    for thr in cands:
        r = evaluate_pp(scores, ev, hop_s, k, thr, hours, ign)
        pts.append((r["fa_per_h"], r["recall"], float(thr), r["recall_all"]))  # col 1 = headline recall (real-only in v2); col 3 = all events
    return pts


TUNE_STREAM_DEFAULT = "val_long"  # stream used to tune post-processing (k, thr); "val" = the original 3 h stream


def poisson_ci(n, hours, alpha=0.05):
    """exact (Garwood) CI of a rate n/hours."""
    from scipy.stats import chi2
    lo = 0.0 if n == 0 else chi2.ppf(alpha / 2, 2 * n) / 2
    hi = chi2.ppf(1 - alpha / 2, 2 * n + 2) / 2
    return float(lo / hours), float(hi / hours)


def boot_recall_by_source(hit, source, n=2000, seed=0):
    """95% CI of event recall, resampling positive SOURCES (clips) with replacement (all events of a source move together)."""
    src = pd.factorize(np.asarray(source))[0]
    h = np.bincount(src, weights=np.asarray(hit, float)); c = np.bincount(src).astype(float)
    rng = np.random.default_rng(seed)
    ids = rng.integers(len(h), size=(n, len(h)))
    r = h[ids].sum(1) / c[ids].sum(1)
    return float(np.percentile(r, 2.5)), float(np.percentile(r, 97.5)), int(len(h))


def stream_report(model_hop, val_scores, test_scores, tune_stream=TUNE_STREAM_DEFAULT):
    """val_scores = scores on the `tune_stream` stream (val: 3 h, val_long: 12 h); test_scores on the frozen test stream."""
    hop = model_hop
    ev_v, ev_t = load_events(tune_stream), load_events("test")
    ign_v, ign_t = knock_ign(tune_stream), knock_ign("test")
    h_v, h_t = len(val_scores) * hop / 3600, len(test_scores) * hop / 3600
    best = grid_search(val_scores, ev_v, hop, h_v, ign=ign_v)
    rt = evaluate_pp(test_scores, ev_t, hop, best["k"], best["thr"], h_t, ign_t)
    rv = {k: v for k, v in best.items() if k != "hit"}
    hit = rt.pop("hit")
    ev_t = ev_t.assign(hit=hit)
    rmask = real_mask(ev_t) if TUNE_ON_REAL else np.ones(len(ev_t), bool)
    by_snr = {}
    for lo, hi in ((-5, 0), (0, 5), (5, 10), (10, 15), (15, 20.01)):
        m = (ev_t.snr_db >= lo) & (ev_t.snr_db < hi)
        by_snr[f"[{lo},{int(hi)})"] = dict(n=int(m.sum()), recall=float(ev_t.hit[m].mean()) if m.any() else None)
    ev_t["src"] = np.where(ev_t.source.str.startswith("synth"), "synthetic_unseen", "real")
    rep = dict(tune_stream=tune_stream, chosen_on_val=rv, test=rt, test_hours=h_t, val_hours=h_v, recall_by_snr=by_snr,
               exclude_knock_from_neg=EXCLUDE_KNOCK_FROM_NEG,
               recall_by_source=ev_t.groupby("src").hit.mean().round(4).to_dict(),
               recall_by_condition=ev_t.groupby("condition").hit.mean().round(4).to_dict())
    rep["fa_per_h_ci95"] = poisson_ci(rt["fa"], h_t)
    lo, hi, ns = boot_recall_by_source(hit[rmask], ev_t.source.values[rmask])  # headline CI: real events (all events in v1)
    rep["recall_ci95_bootstrap_by_source"] = [lo, hi]; rep["n_positive_sources"] = ns
    lo, hi, ns = boot_recall_by_source(hit, ev_t.source.values); rep["recall_all_ci95_bootstrap_by_source"] = [lo, hi]
    rm_all = real_mask(ev_t)
    if (~rm_all).any():
        lo, hi, _ = boot_recall_by_source(hit[~rm_all], ev_t.source.values[~rm_all]); rep["recall_synth_ci95_bootstrap_by_source"] = [lo, hi]
    rep["headline"] = "recall over real-source events (fsd_verified+strong)" if TUNE_ON_REAL else "recall over all events"
    rep["n_events_real"] = int(rm_all.sum())
    rep["n_events_by_condition"] = ev_t.condition.value_counts().to_dict()
    if "label_quality" in ev_t:
        rep["recall_by_label_quality"] = {k: dict(recall=round(float(g.hit.mean()), 4), n_events=len(g), n_sources=int(g.source.nunique())) for k, g in ev_t.groupby("label_quality")}
    rep["curve_test"] = curve(test_scores, ev_t, hop, h_t, best["k"], ign_t)
    rep["curve_val"] = curve(val_scores, ev_v, hop, h_v, best["k"], ign_v)
    ct = np.array(rep["curve_test"])
    rep["oracle_recall_at_fa_h"] = {str(x): float(ct[ct[:, 0] <= x][:, 1].max()) if (ct[:, 0] <= x).any() else 0.0 for x in (0.5, 1, 2)}  # DIAGNOSTIC ONLY (test-curve oracle; headline recall)
    # --- false-alarm / distractor attribution at the val-chosen operating point
    d = detect(smooth(test_scores, best["k"]), best["thr"], hop)
    dsx = load_distractors("test")
    h2, _, _, used = match(d, ev_t.on_g.values, ev_t.off_g.values, ign=ign_t, return_used=True)
    fa_t = d[~used]
    trig = {}
    for role, g in dsx.groupby("role"):
        trig[role] = dict(n=len(g), trigger_rate=float(np.mean([((d >= a) & (d <= b + TOL_S)).any() for a, b in zip(g.on_g, g.off_g)])))
    rep["distractor_trigger"] = trig  # fraction of distractors of that role inside which a detection fired (knock "FPR" in the stream)
    iv = np.array(sorted(zip(dsx.on_g, dsx.off_g, dsx.role)), dtype=object)
    near = lambda t: next((r for a, b, r in iv if a <= t <= b + TOL_S), "none")
    cls = pd.Series([near(t) for t in fa_t], dtype=object).value_counts().to_dict() if len(fa_t) else {}
    rep["fa_attribution"] = dict(cls)  # FAs inside a hard_negative / knock distractor interval, or 'none' (background)
    sp = BENCH / "test/stream/scenes.csv"
    # NEAR-ARENA DIAGNOSTIC (never used for selection): real-event recall at SNR >= 5 dB, FA/h outside tonal_music / crowd_music scenes (same scores & thresholds)
    if sp.exists():
        scn = pd.read_csv(sp); excl = scn.kind.isin(["tonal_music", "crowd_music"])
        ks = scn.kind.values[np.clip(np.searchsorted(scn.start_s.values, fa_t, side="right") - 1, 0, len(scn) - 1)] if len(fa_t) else np.array([])
        h_na = float(scn.dur_s[~excl].sum() / 3600); n_fa_na = int((~np.isin(ks, ["tonal_music", "crowd_music"])).sum())
        m5 = rmask & (ev_t.snr_db.values >= 5)
        lo5, hi5, _ = boot_recall_by_source(hit[m5], ev_t.source.values[m5]) if m5.any() else (float("nan"),) * 3
        rep["near_arena"] = dict(recall_real_snr5=float(hit[m5].mean()), n_real_snr5=int(m5.sum()), recall_real_snr5_ci95=[lo5, hi5], fa_per_h_excl_music=n_fa_na / h_na, fa_excl_music=n_fa_na,
                                 hours_excl_music=h_na, fa_per_h_ci95=poisson_ci(n_fa_na, h_na))
    if sp.exists() and len(fa_t):
        sc = pd.read_csv(sp); k = np.searchsorted(sc.start_s.values, fa_t, side="right") - 1
        rep["fa_by_scene_kind"] = pd.Series(sc.kind.values[np.clip(k, 0, len(sc) - 1)]).value_counts().to_dict()
        rep["scene_kind_hours"] = (sc.groupby("kind").dur_s.sum() / 3600).round(2).to_dict()
    rep["fa_times_test_s"] = [float(x) for x in fa_t]
    return rep


def plot_curve(rep, path, title=""):
    import matplotlib; matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(5.5, 4))
    for key, c in (("curve_val", "tab:blue"), ("curve_test", "tab:red")):
        p = np.array(rep[key])
        ax.plot(np.maximum(p[:, 0], 1e-2), p[:, 1], color=c, label=key.split("_")[1])
    t = rep["test"]
    ax.plot(max(t["fa_per_h"], 1e-2), t["recall"], "k*", ms=12, label="test @ val-chosen op.")
    ax.axvline(1.0, color="gray", ls=":")
    ax.set_xscale("log"); ax.set_xlabel("false alarms / hour"); ax.set_ylabel("event recall"); ax.set_ylim(0, 1.02)
    ax.set_title(title); ax.legend(); ax.grid(alpha=.3)
    fig.tight_layout(); fig.savefig(path, dpi=120); plt.close(fig)

"""Evaluation harness: clip metrics + stream metrics with val-tuned post-processing."""
import json
import numpy as np
import pandas as pd
import soundfile as sf
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BENCH = ROOT / "data/bench"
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
def clip_report(sc_val, man_val, sc_test, man_test):
    cs_v, cs_t = sc_val.max(1), sc_test.max(1)
    rep = {}
    neg_v = cs_v[man_val.label.values == 0]
    thr = thr_at_fpr(neg_v, 0.01)  # val-chosen: FPR=1% over all val negatives
    rep["val_threshold_fpr1pct"] = thr
    t = man_test.copy(); t["score"] = cs_t
    pos = t[t.label == 1]
    for name, negm in (("hard", t.role.isin(["hard_negative", "knock"])), ("all", t.label == 0)):
        neg = t[negm & (t.label == 0)]
        rep[f"vs_{name}"] = dict(n_pos=len(pos), n_neg=len(neg), auprc=auprc(pos.score.values, neg.score.values),
                                 prevalence=len(pos) / (len(pos) + len(neg)),
                                 auroc=auroc(pos.score.values, neg.score.values),
                                 recall_at_fpr1=recall_at_fpr(pos.score.values, neg.score.values, 0.01))
    pos = pos.assign(hit=pos.score >= thr)
    rep["recall_by_condition"] = pos.groupby("condition").hit.mean().round(4).to_dict()
    pos = pos.assign(src=np.where(pos.role == "doorbell_synth", "synthetic_unseen", "real"))
    rep["recall_by_source"] = pos.groupby("src").hit.mean().round(4).to_dict()
    rep["recall_by_source_condition"] = {f"{k[0]}/{k[1]}": round(v, 4) for k, v in pos.groupby(["src", "condition"]).hit.mean().items()}
    rep["recall_by_corpus"] = pos.groupby("source_corpus").hit.mean().round(4).to_dict()
    neg = t[t.label == 0].assign(fa=lambda d: d.score >= thr)
    rep["fpr_by_negative_role"] = neg.groupby("role").fa.mean().round(4).to_dict()
    rep["fpr_by_negative_class_top"] = neg.groupby("source_class").fa.agg(["mean", "size"]).query("size>=10").sort_values("mean", ascending=False).head(12)["mean"].round(3).to_dict()
    rep["recall_snr0"] = rep["recall_by_condition"].get("snr0", float("nan"))
    rep["recall_synth_unseen"] = rep["recall_by_source"].get("synthetic_unseen", float("nan"))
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


def match(dets, ev_on, ev_off, tol=TOL_S):
    """-> hit[bool per event], latency[per event (nan if miss)], n_false_alarms"""
    hit = np.zeros(len(ev_on), bool); lat = np.full(len(ev_on), np.nan)
    used = np.zeros(len(dets), bool)
    for j, (a, b) in enumerate(zip(ev_on, ev_off)):
        m = (dets >= a) & (dets <= b + tol)
        used |= m
        if m.any():
            hit[j] = True; lat[j] = dets[m].min() - a
    return hit, lat, int((~used).sum())


def load_events(split):
    ev = pd.read_csv(BENCH / split / "stream" / "events.csv")
    ev["on_g"] = ev.chunk_idx * CHUNK_S + ev.onset_s
    ev["off_g"] = ev.chunk_idx * CHUNK_S + ev.offset_s
    return ev


def evaluate_pp(scores, ev, hop_s, k, thr, hours):
    d = detect(smooth(scores, k), thr, hop_s)
    hit, lat, fa = match(d, ev.on_g.values, ev.off_g.values)
    return dict(k=int(k), thr=float(thr), recall=float(hit.mean()), fa=int(fa), fa_per_h=fa / hours,
                lat_median=float(np.nanmedian(lat)) if hit.any() else float("nan"),
                lat_p90=float(np.nanpercentile(lat, 90)) if hit.any() else float("nan"), n_events=len(ev), hit=hit)


def grid_search(scores, ev, hop_s, hours, ks=(1, 2, 3, 5, 8, 12, 20, 30), max_fa_h=1.0):
    best = None
    for k in ks:
        s = smooth(scores, k)
        qs = 1 - np.logspace(-6, -0.5, 140)
        cands = np.unique(np.r_[np.quantile(s, qs), np.linspace(s.min(), s.max(), 60)[1:-1]])
        for thr in cands:
            r = evaluate_pp(scores, ev, hop_s, k, thr, hours)
            if r["fa_per_h"] > max_fa_h:
                continue
            key = (r["recall"], -r["fa_per_h"], -(r["lat_median"] if r["lat_median"] == r["lat_median"] else 99), -k)
            if best is None or key > best[0]:
                best = (key, r)
    if best is None:  # infeasible: pick minimal FA
        r = evaluate_pp(scores, ev, hop_s, 30, float(scores.max()) + 1e-6, hours)
        return r
    return best[1]


def curve(scores, ev, hop_s, hours, k):
    s = smooth(scores, k)
    cands = np.unique(np.quantile(s, 1 - np.logspace(-6, -0.3, 120)))
    pts = []
    for thr in cands:
        r = evaluate_pp(scores, ev, hop_s, k, thr, hours)
        pts.append((r["fa_per_h"], r["recall"], float(thr)))
    return pts


TUNE_STREAM_DEFAULT = "val_long"  # stream used to tune post-processing (k, thr); "val" = the original 3 h stream


def stream_report(model_hop, val_scores, test_scores, tune_stream=TUNE_STREAM_DEFAULT):
    """val_scores = scores on the `tune_stream` stream (val: 3 h, val_long: 12 h); test_scores on the frozen test stream."""
    hop = model_hop
    ev_v, ev_t = load_events(tune_stream), load_events("test")
    h_v, h_t = len(val_scores) * hop / 3600, len(test_scores) * hop / 3600
    best = grid_search(val_scores, ev_v, hop, h_v)
    rt = evaluate_pp(test_scores, ev_t, hop, best["k"], best["thr"], h_t)
    rv = {k: v for k, v in best.items() if k != "hit"}
    hit = rt.pop("hit")
    ev_t = ev_t.assign(hit=hit)
    by_snr = {}
    for lo, hi in ((-5, 0), (0, 5), (5, 10), (10, 15), (15, 20.01)):
        m = (ev_t.snr_db >= lo) & (ev_t.snr_db < hi)
        by_snr[f"[{lo},{int(hi)})"] = dict(n=int(m.sum()), recall=float(ev_t.hit[m].mean()) if m.any() else None)
    ev_t["src"] = np.where(ev_t.source.str.startswith("synth"), "synthetic_unseen", "real")
    rep = dict(tune_stream=tune_stream, chosen_on_val=rv, test=rt, test_hours=h_t, val_hours=h_v, recall_by_snr=by_snr,
               recall_by_source=ev_t.groupby("src").hit.mean().round(4).to_dict(),
               recall_by_condition=ev_t.groupby("condition").hit.mean().round(4).to_dict())
    rep["curve_test"] = curve(test_scores, ev_t, hop, h_t, best["k"])
    rep["curve_val"] = curve(val_scores, ev_v, hop, h_v, best["k"])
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

#!/usr/bin/env python
"""Evaluate a model on SKUBA-DB-Bench v1.
usage: evaluate.py --model NAME [--factory pkg.mod:fn | --head head.npz|orig] [--reuse-scores] [--no-stream] [--no-clips]
       [--tune-stream val_long|val] [--label LEADERBOARD_NAME]
--head: head on cached PANNs CNN14 features (data/cache/panns, see extract_panns_embeddings.py); 'orig' = original classifier.
Post-processing (k, thr) is tuned on --tune-stream (default val_long, 12 h) and applied to the frozen test stream.
Model = object with sr=16000, hop_s, scores(wave)->per-hop-frame probabilities. NAME in {random, band_energy} or --factory."""
import argparse, importlib, json, subprocess, datetime, sys
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
import pandas as pd
from doorbell import eval as E
from doorbell.heads import CACHE_ROOT

ap = argparse.ArgumentParser()
ap.add_argument("--model", required=True)
ap.add_argument("--factory", default=None, help="module:function returning a model instance")
ap.add_argument("--reuse-scores", action="store_true")
ap.add_argument("--no-stream", action="store_true")
ap.add_argument("--no-clips", action="store_true")
ap.add_argument("--no-leaderboard", action="store_true")
ap.add_argument("--head", default=None)
ap.add_argument("--backbone", default="panns", help="cached-feature backbone for --head: panns | beats | ast (data/cache/<name>)")
ap.add_argument("--tune-stream", default=E.TUNE_STREAM_DEFAULT, choices=["val", "val_long"])
ap.add_argument("--hop", type=float, default=None, help="with --reuse-scores: hop of precomputed score files in results/scores/NAME (no model needed)")
ap.add_argument("--label", default=None, help="model name shown in LEADERBOARD.md (default: --model)")
a = ap.parse_args()

sd = ROOT / "results/scores" / a.model; sd.mkdir(parents=True, exist_ok=True)
od = ROOT / "results" / a.model; od.mkdir(parents=True, exist_ok=True)
model = None
def get_model():
    global model
    if model is None:
        if a.factory:
            mod, fn = a.factory.split(":")
            model = getattr(importlib.import_module(mod), fn)()
        else:
            from doorbell.models_ref import get_model as gm
            model = gm(a.model)
        assert model.sr == 16000
    return model

class _CachedModel:  # hop of the cached-feature framing (stream cache hop)
    sr = 16000
    hop_s = 0.5

if a.head:
    from doorbell.heads import Head
    _h = Head.load(a.head if a.head == "orig" else str(Path(a.head).resolve()))
    for _n in ("val_clips", "test_clips", "val_stream", "val_long_stream", "test_stream"):
        np.save(sd / f"{_n}.npy", _h.score_set(_n, a.backbone)) if (CACHE_ROOT / a.backbone / f"{_n}_emb.npy").exists() else None
    a.reuse_scores = True
    model = _CachedModel()
    from doorbell.heads import cache_hop
    model.hop_s = cache_hop("test_stream", a.backbone)

if a.hop and not a.head:
    assert a.reuse_scores
    model = _CachedModel(); model.hop_s = a.hop

def cached(name, fn):
    p = sd / name
    if a.reuse_scores and p.exists():
        return np.load(p)
    x = fn(); np.save(p, x); return x

rep = {"model": a.model, "date": datetime.date.today().isoformat()}
commit = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=ROOT, capture_output=True, text=True).stdout.strip()
dirty = bool(subprocess.run(["git", "status", "--porcelain", "-uno", "--", ".", ":(exclude)results"], cwd=ROOT, capture_output=True, text=True).stdout.strip())
rep["commit"] = commit + ("-dirty" if dirty else "")
hop = None
if not a.no_clips:
    sv = cached("val_clips.npy", lambda: E.run_clips(get_model(), "val"))
    st = cached("test_clips.npy", lambda: E.run_clips(get_model(), "test"))
    hop = get_model().hop_s if not a.reuse_scores else getattr(get_model(), "hop_s", None)
    mv, mt = pd.read_csv(E.BENCH / "val/manifest.csv"), pd.read_csv(E.BENCH / "test/manifest.csv")
    rep["clip"] = E.clip_report(sv, mv, st, mt)
if not a.no_stream:
    hop = get_model().hop_s
    vs = cached(f"{a.tune_stream}_stream.npy", lambda: E.run_stream(get_model(), a.tune_stream))
    ts = cached("test_stream.npy", lambda: E.run_stream(get_model(), "test"))
    rep["stream"] = E.stream_report(hop, vs, ts, a.tune_stream)
    E.plot_curve(rep["stream"], od / "recall_vs_fa.png", a.model)
    json.dump(dict(val=rep["stream"]["curve_val"], test=rep["stream"]["curve_test"]), open(od / "recall_vs_fa.json", "w"))
json.dump(rep, open(od / "report.json", "w"), indent=1, default=float)

# ---------------- markdown
L = [f"# {a.model}", f"date {rep['date']}, commit {rep['commit']}", ""]
if "clip" in rep:
    c = rep["clip"]
    L += ["## Clip level (test; threshold = FPR 1% on val negatives)", "",
          "| negatives | n_pos | n_neg | AUPRC | prevalence | AUROC | recall@FPR1% |", "|--|--|--|--|--|--|--|"]
    for k in ("hard", "all"):
        r = c[f"vs_{k}"]
        L.append(f"| {k} | {r['n_pos']} | {r['n_neg']} | {r['auprc']:.3f} | {r['prevalence']:.3f} | {r['auroc']:.3f} | {r['recall_at_fpr1']:.3f} |")
    L += ["", "Recall by condition: " + json.dumps(c["recall_by_condition"]), "", "Recall by source: " + json.dumps(c["recall_by_source"]),
          "", "Recall by source/condition: " + json.dumps(c["recall_by_source_condition"]), "", "Recall by corpus: " + json.dumps(c["recall_by_corpus"]), "", "FPR by negative role: " + json.dumps(c["fpr_by_negative_role"]),
          "", "Worst negative classes (FPR): " + json.dumps(c["fpr_by_negative_class_top"]), ""]
if "stream" in rep:
    s = rep["stream"]
    L += ["## Stream", "", f"Post-processing tuned on stream: **{s['tune_stream']}** ({s['val_hours']:.1f} h)", "",
          f"Val-chosen post-processing: {json.dumps(s['chosen_on_val'])}", "",
          f"Test ({s['test_hours']:.1f} h, {s['test']['n_events']} events): recall {s['test']['recall']:.3f}, FA/h {s['test']['fa_per_h']:.2f} ({s['test']['fa']} FAs), "
          f"latency median {s['test']['lat_median']:.2f}s p90 {s['test']['lat_p90']:.2f}s", "",
          "Recall by SNR: " + json.dumps(s["recall_by_snr"]), "", "Recall by source: " + json.dumps(s["recall_by_source"]), "",
          "Recall by condition: " + json.dumps(s["recall_by_condition"]), "", "![curve](recall_vs_fa.png)"]
(od / "report.md").write_text("\n".join(L))
print("\n".join(L))

if not a.no_leaderboard and "clip" in rep and "stream" in rep:
    lb = ROOT / "results/LEADERBOARD.md"
    hdr = "| date | model | commit | stream recall@<=1FA/h (val-tuned) | test FA/h | median latency (s) | clip AUPRC (hard) | recall@1%FPR (hard) | recall@snr0 | recall synth-unseen |\n|--|--|--|--|--|--|--|--|--|--|\n"
    if not lb.exists():
        lb.write_text("# Leaderboard (SKUBA-DB-Bench v1)\n\nOne row per experiment, newest last.\n\n" + hdr)
    s, c = rep["stream"]["test"], rep["clip"]
    lb.write_text(lb.read_text().rstrip("\n") + "\n" + f"| {rep['date']} | {a.label or a.model} | {rep['commit']} | {s['recall']:.3f} | {s['fa_per_h']:.2f} | {s['lat_median']:.2f} | "
                  f"{c['vs_hard']['auprc']:.3f} | {c['vs_hard']['recall_at_fpr1']:.3f} | {c['recall_snr0']:.3f} | {c['recall_synth_unseen']:.3f} |\n")

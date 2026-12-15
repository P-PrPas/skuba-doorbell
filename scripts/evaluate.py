#!/usr/bin/env python
"""Evaluate a model on SKUBA-DB-Bench v1 (default) or v2 (env DOORBELL_BENCH=v2: data/bench_v2, cache data/cache/v2, scores results/scores_v2, reports results/v2/NAME, results/leaderboards/v2_official.md).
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
from doorbell import benchver as BV

ap = argparse.ArgumentParser()
ap.add_argument("--model", required=True)
ap.add_argument("--factory", default=None, help="module:function returning a model instance")
ap.add_argument("--reuse-scores", action="store_true")
ap.add_argument("--no-stream", action="store_true")
ap.add_argument("--no-clips", action="store_true")
ap.add_argument("--no-leaderboard", action="store_true")
ap.add_argument("--head", default=None)
ap.add_argument("--backbone", default="panns", help="cached-feature backbone for --head: panns | beats | ast (data/cache/<name>)")
ap.add_argument("--tune-stream", default=E.TUNE_STREAM_DEFAULT, choices=["val", "val_long", "val_union"])
ap.add_argument("--hop", type=float, default=None, help="with --reuse-scores: hop of precomputed score files in results/scores/NAME (no model needed)")
ap.add_argument("--label", default=None, help="model name shown in LEADERBOARD.md (default: --model)")
a = ap.parse_args()

sd = BV.SCORES / a.model; sd.mkdir(parents=True, exist_ok=True)
od = BV.RESULTS / (a.model + ("_t4" if a.tune_stream == "val_union" else "")); od.mkdir(parents=True, exist_ok=True)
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
    for _n in ("val_clips", "test_clips", "val_stream", "val_long_stream", "val_long2_stream", "test_stream"):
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

rep = {"model": a.model, "date": datetime.date.today().isoformat(), "bench": BV.VERSION}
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
    if a.tune_stream == "val_union":  # Trial 4: val_long (12 h) + val_long2 (24 h) concatenated (needs saved scores of both)
        vs = np.concatenate([np.load(sd / "val_long_stream.npy"), np.load(sd / "val_long2_stream.npy")])
    else:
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
    ci = c.get("ci95", {})
    f = lambda k: f" [{ci[k][0]:.3f}, {ci[k][1]:.3f}]" if k in ci else ""
    L += ["", f"95% CI (bootstrap by positive source clip; negatives by item): AUPRC(hard){f('auprc_hard')}, recall@FPR1%(hard){f('recall_at_fpr1_hard')}, recall@val-thr{f('recall')}, recall@snr0{f('recall_snr0')}", "",
          f"Knock FPR at val threshold: {json.dumps(c['knock_fpr'])} (knocks excluded from negative metrics: {c['exclude_knock_from_neg']})", "",
          "Recall by label_quality: " + json.dumps(c["recall_by_label_quality"]), "", "Recall by label_quality/condition: " + json.dumps(c["recall_by_label_quality_condition"]), "",
          "Recall by condition: " + json.dumps(c["recall_by_condition"]), "", "Recall by source: " + json.dumps(c["recall_by_source"]),
          "", "Recall by source/condition: " + json.dumps(c["recall_by_source_condition"]), "", "Recall by corpus: " + json.dumps(c["recall_by_corpus"]), "", "FPR by negative role: " + json.dumps(c["fpr_by_negative_role"]),
          "", "Worst negative classes (FPR): " + json.dumps(c["fpr_by_negative_class_top"]), ""]
if "stream" in rep:
    s = rep["stream"]
    L += ["## Stream", "", f"Post-processing tuned on stream: **{s['tune_stream']}** ({s['val_hours']:.1f} h)", "",
          f"Val-chosen post-processing: {json.dumps(s['chosen_on_val'])}", "",
          f"Headline: {s.get('headline', 'recall over all events')}. Test all-events recall {s['test']['recall_all']:.3f}, real {s['test']['recall_real']:.3f}, synthetic {s['test']['recall_synth']:.3f}.", "",
          f"Test ({s['test_hours']:.1f} h, {s['test']['n_events']} events): headline recall {s['test']['recall']:.3f}, FA/h {s['test']['fa_per_h']:.2f} ({s['test']['fa']} FAs), "
          f"latency median {s['test']['lat_median']:.2f}s p90 {s['test']['lat_p90']:.2f}s", "",
          "Recall by SNR: " + json.dumps(s["recall_by_snr"]), "", "Recall by source: " + json.dumps(s["recall_by_source"]), "",
          "Recall by condition: " + json.dumps(s["recall_by_condition"]), ""]
    L += [f"Recall 95% CI of all events [{s['recall_all_ci95_bootstrap_by_source'][0]:.3f}, {s['recall_all_ci95_bootstrap_by_source'][1]:.3f}]; synthetic events " + (f"[{s['recall_synth_ci95_bootstrap_by_source'][0]:.3f}, {s['recall_synth_ci95_bootstrap_by_source'][1]:.3f}]" if 'recall_synth_ci95_bootstrap_by_source' in s else "n/a"), ""]
    L += [f"Headline recall 95% CI (bootstrap by positive source, {s['n_positive_sources']} sources): [{s['recall_ci95_bootstrap_by_source'][0]:.3f}, {s['recall_ci95_bootstrap_by_source'][1]:.3f}]; "
          f"FA/h exact Poisson 95% CI: [{s['fa_per_h_ci95'][0]:.2f}, {s['fa_per_h_ci95'][1]:.2f}]", "",
          "ORACLE (diagnostic only, best recall on the test curve at FA/h <= x): " + json.dumps(s["oracle_recall_at_fa_h"]), ""]
    if "near_arena" in s:
        na = s["near_arena"]
        L += [f"NEAR-ARENA diagnostic (not for selection): real-event recall at SNR>=5 dB {na['recall_real_snr5']:.3f} (n={na['n_real_snr5']}, CI {na['recall_real_snr5_ci95'][0]:.2f}-{na['recall_real_snr5_ci95'][1]:.2f}); "
              f"FA/h excluding tonal_music+crowd_music scenes {na['fa_per_h_excl_music']:.2f} ({na['fa_excl_music']} FAs / {na['hours_excl_music']:.1f} h)", ""]
    if "recall_by_label_quality" in s: L += ["Recall by label_quality: " + json.dumps(s["recall_by_label_quality"]), ""]
    L += ["Distractor trigger rate (fraction of distractors with a detection inside; knock = stream knock FPR): " + json.dumps(s["distractor_trigger"]), "",
          "FA attribution (inside hard_negative / knock distractor, or none): " + json.dumps(s["fa_attribution"]), "",
          "FA by scene kind: " + json.dumps(s.get("fa_by_scene_kind", {})) + "  scene hours: " + json.dumps(s.get("scene_kind_hours", {})), "", "![curve](recall_vs_fa.png)"]
(od / "report.md").write_text("\n".join(L))
print("\n".join(L))

LB_TOP = """# Leaderboard (SKUBA-DB-Bench v2)

**Headline change (2026-12-13, lead decision).** RoboCup@Home's rulebook says "any traditional doorbell sound", so the v2 headline is now **real-only stream recall**:
event recall over events whose source is a real recording (fsd_verified + strong; 248 of 518 test events, 131 of 259 val_long events) at the val-tuned operating
point (post-processing k, threshold chosen on val_long to maximise REAL-event recall at <= 1 FA/h). FA/h is still counted over the whole 24 h stream (FAs do not depend on
event type; the 270 synthetic events still count as events a detection can fall in, so they are never FAs). The all-events recall and the synthetic-event recall are kept as
diagnostic columns, and an all-events recall tuned on all events (the old headline) is archived in `results/leaderboards/v2_official.md`. Oracle columns are real-event recall on
the test curve (diagnostic only). CIs: bootstrap by positive source (2000 reps); FA/h exact Poisson.
All rows below are recomputed/evaluated under the new tuning (the 5 first rows re-scored from saved scores, no re-inference).
Stream: test 24 h; post-processing tuned on val_long (12 h).

"""
if not a.no_leaderboard and "clip" in rep and "stream" in rep:
    lb = BV.LEADERBOARD
    st, c = rep["stream"], rep["clip"]; s = st["test"]
    if BV.V2 and a.tune_stream == "val_union":  # Trial 4 rows: tuned on val_long + val_long2 (36 h); extra columns = val recall and near-arena diagnostic
        lb = BV.LEADERBOARD.with_name("LEADERBOARD_v2_t4.md")
        ci = lambda x: f"[{x[0]:.2f}, {x[1]:.2f}]"
        hdr = ("| date | model | commit | **real stream recall @<=1FA/h, val_union(36h)-tuned [95% CI by source]** | test FA/h [Poisson 95% CI] | val_union real recall (in-sample) / val FA/h | oracle real recall @0.5/1/2 FA/h | all-events recall | synth-event recall | median latency (s) | "
               "near-arena: real recall SNR>=5 [CI] | near-arena: FA/h excl tonal+crowd music [CI] | recall@snr0 (clip) | clip AUPRC (hard) | recall speaker | recall synth-unseen | knock FPR clip / stream | k, thr |\n|--|--|--|--|--|--|--|--|--|--|--|--|--|--|--|--|--|--|\n")
        if not lb.exists(): lb.write_text("# Leaderboard Trial 4 (SKUBA-DB-Bench v2; post-processing tuned on val_long + val_long2 = 36 h)\n\n" + hdr)
        o, v, na = st["oracle_recall_at_fa_h"], st["chosen_on_val"], st["near_arena"]
        lb.write_text(lb.read_text().rstrip("\n") + "\n" + f"| {rep['date']} | {a.label or a.model} | {rep['commit']} | **{s['recall_real']:.3f}** {ci(st['recall_ci95_bootstrap_by_source'])} | {s['fa_per_h']:.2f} {ci(st['fa_per_h_ci95'])} | "
                      f"{v['recall_real']:.3f} / {v['fa_per_h']:.2f} | {o['0.5']:.2f} / {o['1']:.2f} / {o['2']:.2f} | {s['recall_all']:.3f} | {s['recall_synth']:.3f} | {s['lat_median']:.2f} | "
                      f"{na['recall_real_snr5']:.3f} {ci(na['recall_real_snr5_ci95'])} | {na['fa_per_h_excl_music']:.2f} {ci(na['fa_per_h_ci95'])} | {c['recall_snr0']:.3f} | {c['vs_hard']['auprc']:.3f} | "
                      f"{c['recall_by_condition'].get('speaker', float('nan')):.3f} | {c['recall_synth_unseen']:.3f} | {c['knock_fpr']['fpr']:.3f} / {st['distractor_trigger'].get('knock', {}).get('trigger_rate', float('nan')):.3f} | {v['k']}, {v['thr']:.3f} |\n")
    elif BV.V2:
        ci = lambda x: f"[{x[0]:.2f}, {x[1]:.2f}]"
        hdr = ("| date | model | commit | **real stream recall @<=1FA/h val-tuned [95% CI by source]** | all-events stream recall [CI] | synthetic-event stream recall | test FA/h [Poisson 95% CI] | oracle real recall @0.5/1/2 FA/h | median latency (s) | "
               "clip AUPRC (hard) [CI] | recall@1%FPR (hard) [CI] | recall@1%FPR (hard, real pos only) | recall@snr0 | recall speaker | recall synth-unseen | knock FPR clip / stream |\n|--|--|--|--|--|--|--|--|--|--|--|--|--|--|--|--|\n")
        if not lb.exists():
            lb.write_text(LB_TOP + hdr)
        cc = c.get("ci95", {}); o = st["oracle_recall_at_fa_h"]
        lb.write_text(lb.read_text().rstrip("\n") + "\n" + f"| {rep['date']} | {a.label or a.model} | {rep['commit']} | **{s['recall_real']:.3f}** {ci(st['recall_ci95_bootstrap_by_source'])} | "
                      f"{s['recall_all']:.3f} {ci(st['recall_all_ci95_bootstrap_by_source'])} | {s['recall_synth']:.3f} | "
                      f"{s['fa_per_h']:.2f} {ci(st['fa_per_h_ci95'])} | {o['0.5']:.2f} / {o['1']:.2f} / {o['2']:.2f} | {s['lat_median']:.2f} | "
                      f"{c['vs_hard']['auprc']:.3f} {ci(cc['auprc_hard']) if cc else ''} | {c['vs_hard']['recall_at_fpr1']:.3f} {ci(cc['recall_at_fpr1_hard']) if cc else ''} | {c['real_pos']['recall_at_fpr1_hard']:.3f} | "
                      f"{c['recall_snr0']:.3f} | {c['recall_by_condition'].get('speaker', float('nan')):.3f} | {c['recall_synth_unseen']:.3f} | "
                      f"{c['knock_fpr']['fpr']:.3f} / {st['distractor_trigger'].get('knock', {}).get('trigger_rate', float('nan')):.3f} |\n")
    else:
        hdr = "| date | model | commit | stream recall@<=1FA/h (val-tuned) | test FA/h | median latency (s) | clip AUPRC (hard) | recall@1%FPR (hard) | recall@snr0 | recall synth-unseen |\n|--|--|--|--|--|--|--|--|--|--|\n"
        if not lb.exists():
            lb.write_text("# Leaderboard (SKUBA-DB-Bench v1)\n\nOne row per experiment, newest last.\n\n" + hdr)
        lb.write_text(lb.read_text().rstrip("\n") + "\n" + f"| {rep['date']} | {a.label or a.model} | {rep['commit']} | {s['recall']:.3f} | {s['fa_per_h']:.2f} | {s['lat_median']:.2f} | "
                      f"{c['vs_hard']['auprc']:.3f} | {c['vs_hard']['recall_at_fpr1']:.3f} | {c['recall_snr0']:.3f} | {c['recall_synth_unseen']:.3f} |\n")

#!/usr/bin/env python
"""Label audit of benchmark real positives (val + test): score each *source* doorbell clip (clean, unmixed, full length) with several AudioSet
taggers; flag clips on which all taggers give < --flag-thr to both Doorbell and Ding-dong (candidates for human listening). Does NOT change the benchmark.
usage: label_audit.py --taggers beats ast panns [--flag-thr 0.05] [--out results/benchmark/label_audit.csv] [--diag-scores results/scores/panns_cnn14_vl ...]
Outputs the CSV + results/benchmark/label_audit.md (counts, recall of reference models with/without the flagged clips)."""
import argparse, json, sys
from pathlib import Path
import numpy as np, pandas as pd, soundfile as sf
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT / "src"))
from doorbell import eval as E

ap = argparse.ArgumentParser()
ap.add_argument("--taggers", nargs="+", default=["beats", "ast", "panns"]); ap.add_argument("--flag-thr", type=float, default=0.05)
ap.add_argument("--flag-on", nargs="+", default=None, help="taggers that must ALL be below thr (default: all taggers)")
ap.add_argument("--out", default="results/benchmark/label_audit.csv"); ap.add_argument("--diag-scores", nargs="*", default=["results/scores/panns_cnn14_vl"])
ap.add_argument("--threads", type=int, default=8)
a = ap.parse_args()

def make(name):
    from doorbell.models_strong import BEATsTagger, ASTTagger
    from doorbell.models_pretrained import PANNsCnn14
    return dict(beats=lambda: BEATsTagger(win_s=4.0, hop_s=1.0, threads=a.threads, batch=8), ast=lambda: ASTTagger(win_s=4.0, hop_s=1.0, threads=a.threads, batch=8),
                panns=lambda: PANNsCnn14(win_s=2.0, hop_s=0.5, threads=a.threads))[name]()

mans = []
for s in ("val", "test"):
    m = pd.read_csv(E.BENCH / s / "manifest.csv"); m = m[m.role == "doorbell"]; mans.append(m)
M = pd.concat(mans)
src = M.groupby("source_path").agg(corpus=("source_corpus", "first"), split=("split", "first"), n_items=("item_id", "size"), source_group=("source_group", "first")).reset_index()
print(len(src), "source clips", src.groupby(["split", "corpus"]).size().to_dict(), flush=True)
from doorbell.audio_io import load_16k_mono
waves = [load_16k_mono(ROOT / p).astype(np.float32) for p in src.source_path]
res = {}
for t in a.taggers:
    tg = make(t); tg._ensure(); import torch; torch.set_num_threads(a.threads); lab = tg.labels; di, dd = lab.index("Doorbell"), lab.index("Ding-dong")
    cols = {f"{t}_doorbell": [], f"{t}_dingdong": [], f"{t}_max": [], f"{t}_top3": []}
    for w in waves:
        if len(w) < int(tg.win_s * 16000): w = np.pad(w, (0, int(tg.win_s * 16000) - len(w)))
        p = tg.probs(w)  # [n, 527] causal windows
        cols[f"{t}_doorbell"].append(float(p[:, di].max())); cols[f"{t}_dingdong"].append(float(p[:, dd].max()))
        cols[f"{t}_max"].append(max(cols[f"{t}_doorbell"][-1], cols[f"{t}_dingdong"][-1]))
        top = np.argsort(-p.max(0))[:3]; cols[f"{t}_top3"].append("; ".join(f"{lab[i]}:{p[:, i].max():.2f}" for i in top))
    for k, v in cols.items(): src[k] = v
    print(t, "done", flush=True)
on = a.flag_on or a.taggers
src["flagged"] = (src[[f"{t}_max" for t in on]].max(1) < a.flag_thr)
Path(ROOT / a.out).parent.mkdir(exist_ok=True)
src.rename(columns={"source_path": "source_path"}).to_csv(ROOT / a.out, index=False)

# ---- report
L = [f"# Label audit (flag = all of {on} give max(Doorbell, Ding-dong) < {a.flag_thr} on the clean source clip)", ""]
g = src.groupby(["split", "corpus"]).agg(n_src=("flagged", "size"), n_flag=("flagged", "sum")); L += [g.to_markdown(), ""]
test_items = M[M.split == "test"].merge(src[["source_path", "flagged"]], on="source_path")
L.append(f"test real positive benchmark clip items: {len(test_items)}, belonging to flagged sources: {int(test_items.flagged.sum())} ({test_items.flagged.mean():.1%})")
ev = pd.read_csv(E.BENCH / "test/stream/events.csv"); evr = ev[~ev.source.str.startswith("synth")]
evr = evr.assign(sp=evr.source.str.split(":", n=1).str[1])
evf = evr.merge(src[["source_path", "flagged"]], left_on="sp", right_on="source_path", how="left")
L.append(f"test real stream events: {len(evr)}, flagged: {int(evf.flagged.fillna(False).sum())}; unmatched source names: {int(evf.flagged.isna().sum())}")
# per-tagger distribution
for t in a.taggers:
    v = src[f"{t}_max"]; L.append(f"{t}: fraction of source clips with max score < {a.flag_thr}: {np.mean(v < a.flag_thr):.2f}; <0.3: {np.mean(v < 0.3):.2f}; median {v.median():.2f}")
# diagnostic: recall of reference scores on test real clips with / without flagged
mt = pd.read_csv(E.BENCH / "test/manifest.csv"); mv = pd.read_csv(E.BENCH / "val/manifest.csv")
for d in a.diag_scores:
    try:
        sv, st = np.load(ROOT / d / "val_clips.npy"), np.load(ROOT / d / "test_clips.npy")
    except Exception as e:
        L.append(f"(diag {d}: {e})"); continue
    thr = E.thr_at_fpr(sv.max(1)[mv.label.values == 0], 0.01)
    t = mt.assign(score=st.max(1), hit=st.max(1) >= thr)
    t = t[t.role == "doorbell"].merge(src[["source_path", "flagged"]], left_on="source_path", right_on="source_path")
    allr = t.hit.mean(); keep = t[~t.flagged]
    L.append(f"{d}: real clip recall@val-FPR1% = {allr:.3f} (n={len(t)}); excluding flagged: {keep.hit.mean():.3f} (n={len(keep)}); flagged-only recall {t[t.flagged].hit.mean():.3f}")
    cl = t[t.condition == "clean"]; L.append(f"   clean only: all {cl.hit.mean():.3f}, excluding flagged {cl[~cl.flagged].hit.mean():.3f}")
(ROOT / "results/benchmark/label_audit.md").write_text("\n".join(L)); print("\n".join(L))

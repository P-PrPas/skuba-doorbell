#!/usr/bin/env python
"""Clip-level screening of cached PretrainedSED models (+ reference rows from saved v2 scores) with the v2 harness clip_report.
Score per 1 s bin = sigmoid(max over frames in the bin of max(Doorbell, Ding-dong) logit) ('fmax') or sigmoid(max of bin-mean logits) ('bmean'); clip score = max over bins.
usage: DOORBELL_BENCH=v2 sed_screen.py MODEL[:tag] ... [--ref] [--out results/trials/t3_sed_screening.md]"""
import argparse, json, sys
from pathlib import Path
import numpy as np, pandas as pd
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT / "src"))
from doorbell import eval as E
from doorbell.benchver import CACHE_ROOT, SCORES

sig = lambda z: 1 / (1 + np.exp(-z.astype(np.float32)))
ap = argparse.ArgumentParser(); ap.add_argument("models", nargs="*"); ap.add_argument("--ref", action="store_true"); ap.add_argument("--pool", default="fmax", choices=["fmax", "bmean"])
ap.add_argument("--test-stride", type=int, default=1, help="evaluate every k-th test clip only (common subset for models cached with --stride)"); ap.add_argument("--out", default=None); ap.add_argument("--json", default=None); a = ap.parse_args()
mv, mt = pd.read_csv(E.BENCH / "val/manifest.csv"), pd.read_csv(E.BENCH / "test/manifest.csv")
TI = np.arange(len(mt))[:: a.test_stride]; mt = mt.iloc[TI].reset_index(drop=True)

def load_sed(name, split):
    d = CACHE_ROOT / f"sed_{name}"
    if a.pool == "fmax":
        x = sig(np.load(d / f"{split}_clips_tmax.npy")).max(-1)
        if split == "test":
            ix = np.load(d / "test_clips_idx.npy"); pos = {i: k for k, i in enumerate(ix)}; x = x[[pos[i] for i in TI]]
        return x
    from doorbell.models_sed import PSED  # label idx 135/127
    return sig(np.load(d / f"{split}_clips_logit.npy", mmap_mode="r")[..., [135, 127]]).max(-1)

rows = []
def add(name, sv, st):
    r = E.clip_report(sv, mv, st, mt, boot=True)
    ci = r["ci95"]; rc = r["recall_by_condition"]
    rows.append(dict(model=name, auprc_hard=r["vs_hard"]["auprc"], auprc_ci=ci["auprc_hard"], rec_fpr1_hard=r["vs_hard"]["recall_at_fpr1"], rec_fpr1_ci=ci["recall_at_fpr1_hard"],
                     real_auprc_hard=r["real_pos"]["auprc_hard"], real_rec_fpr1_hard=r["real_pos"]["recall_at_fpr1_hard"], real_rec_valthr=r["real_pos"]["recall_val_thr"],
                     rec_snr0=r["recall_snr0"], rec_speaker=rc.get("speaker"), rec_cheapmic=rc.get("cheapmic"), rec_reverb=rc.get("reverb"), rec_clean=rc.get("clean"), rec_snr_m5=rc.get("snr-5"),
                     synth=r["recall_synth_unseen"], knock_fpr=r["knock_fpr"]["fpr"], fq=r["recall_by_label_quality"]))
if a.ref:
    for n, lab in (("cnn14_zs", "ref PANNs CNN14 zs (2s/.5s)"), ("beats_w2_zs", "ref BEATs AS2M zs (2s/1s)"), ("beats_w2_mlp_res_hn", "ref BEATs w2 mlp_res_hn")):
        add(lab, np.load(SCORES / n / "val_clips.npy"), np.load(SCORES / n / "test_clips.npy")[TI])
for m in a.models:
    add(f"SED {m} [{a.pool}]", load_sed(m, "val"), load_sed(m, "test"))
f = lambda x, ci=None: f"{x:.3f}" + (f" [{ci[0]:.2f}, {ci[1]:.2f}]" if ci else "")
L = ["| model | AUPRC hard [CI] | recall@1%FPR hard [CI] | real-pos recall@1%FPR hard | real-pos AUPRC hard | real recall @val thr | snr0 | snr-5 | clean | reverb | cheapmic | speaker | synth-unseen | knock FPR |", "|--" * 14 + "|"]
for r in rows:
    L.append(f"| {r['model']} | {f(r['auprc_hard'], r['auprc_ci'])} | {f(r['rec_fpr1_hard'], r['rec_fpr1_ci'])} | {r['real_rec_fpr1_hard']:.3f} | {r['real_auprc_hard']:.3f} | {r['real_rec_valthr']:.3f} | "
             f"{r['rec_snr0']:.3f} | {r['rec_snr_m5']:.3f} | {r['rec_clean']:.3f} | {r['rec_reverb']:.3f} | {r['rec_cheapmic']:.3f} | {r['rec_speaker']:.3f} | {r['synth']:.3f} | {r['knock_fpr']:.3f} |")
print("\n".join(L))
if a.out: Path(a.out).write_text("\n".join(L) + "\n")
if a.json: json.dump(rows, open(a.json, "w"), indent=1, default=float)

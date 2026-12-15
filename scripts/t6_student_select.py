#!/usr/bin/env python
"""Checkpoint selection for distilled students on VAL only: val_union (36 h) curated real-event recall at <=1 FA/h (harness post-processing grid), tie-break val clip AUPRC (hard negatives, real positives).
usage: t6_student_select.py --ckpts data/students/s1/step4000.pt data/students/s1/step8000.pt ... --key frame_mn10 --out results/trials/t6/select_s1.json [--W 10 --device cuda:0 --teacher-name t4_ens_a_b_c]"""
import argparse, json, sys, os, time
from pathlib import Path
import numpy as np, pandas as pd, soundfile as sf
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT / "src")); sys.path.insert(0, str(ROOT / "scripts")); os.environ["DOORBELL_BENCH"] = "v2"
import torch
from doorbell import eval as E
from doorbell.benchver import BENCH
from doorbell.student import Student
from doorbell import t4heads as T
from doorbell.curation import curated_mask
from extract_panns_embeddings import files_for
ap = argparse.ArgumentParser(); ap.add_argument("--ckpts", nargs="+", required=True); ap.add_argument("--key", default="frame_mn10"); ap.add_argument("--W", type=int, default=10); ap.add_argument("--out", required=True)
ap.add_argument("--device", default="cuda:0"); ap.add_argument("--save-scores", default="", help="prefix: save val scores of every ckpt as results/scores_v2/<prefix>_<ckpt stem>"); a = ap.parse_args()
sig = lambda z: 1 / (1 + np.exp(-z))
VU = T.ValUnion.__new__(T.ValUnion); VU.ev = E.load_events("val_union"); VU.dis = E.load_distractors("val_union"); VU.ign = E.knock_ign("val_union"); VU.rm = E.real_mask(VU.ev); VU.cm = curated_mask(VU.ev)
s2 = pd.read_csv(BENCH / "val_long2/stream/scenes.csv"); s2["start_s"] += E.UNION_SHIFT_S; VU.scenes = pd.concat([pd.read_csv(BENCH / "val_long/stream/scenes.csv"), s2], ignore_index=True)
mv = pd.read_csv(BENCH / "val/manifest.csv"); cf, _ = files_for("val_clips"); Xc = np.zeros((len(cf), 160000), np.float32)
for i, f in enumerate(cf): x, _ = sf.read(f, dtype="float32"); Xc[i, :min(len(x), 160000)] = x[:160000]
pos = mv.label.values == 1; hard = mv.role.values == "hard_negative"; real = pos & (mv.role.values != "doorbell_synth")
sf_ = files_for("val_long_stream")[0] + files_for("val_long2_stream")[0]; res = []
for ck in a.ckpts:
    t0 = time.time(); S = Student(a.key, ck, a.device).eval()
    sc = np.concatenate([sig(S.stream(sf.read(f, dtype="float32")[0], W=a.W)) for f in sf_])
    cs = sig(S.clip10(Xc)).max(1); b = VU.select(sc, curated=True)
    b.update(ckpt=ck, W=a.W, auprc_hard_real=float(E.auprc(cs[real], cs[hard])), auprc_hard=float(E.auprc(cs[pos], cs[hard])), secs=time.time() - t0); res.append(b)
    print(f"{ck}: val_union curated {b['recall_cur']:.3f} real {b['recall_real']:.3f} (long {b['recall_real_val_long']:.3f}/long2 {b['recall_real_val_long2']:.3f}) k={b['k']} thr={b['thr']:.4f} FA/h {b['fa_per_h']:.2f}  AUPRC hard real {b['auprc_hard_real']:.4f}  {b['secs']:.0f}s", flush=True)
    if a.save_scores:
        d = ROOT / "results/scores_v2" / f"{a.save_scores}_{Path(ck).stem}"; d.mkdir(exist_ok=True); np.save(d / "val_long_stream.npy", sc[:43200]); np.save(d / "val_long2_stream.npy", sc[43200:])
    json.dump(res, open(ROOT / a.out, "w"), indent=1, default=float)

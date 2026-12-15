#!/usr/bin/env python
"""Recompute leaderboard rows with the curated headline from saved scores. usage: DOORBELL_BENCH=v2 curated_rows.py  (registry below; extra rows via --extra name=label=commit[=tune])
Writes results/curated/NAME.json and results/leaderboards/v2_curated.md."""
import argparse, json, sys, subprocess
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT / "src"))
from doorbell import curated_eval as C
REG = [  # (scores dir, label, commit of the evaluated scores, tuning stream)
    ("cnn14_zs", "[T3] PANNs CNN14 zero-shot", "d582bac", "val_union"),
    ("beats_w2_zs", "[T3] BEATs AS2M zero-shot (2s/1s)", "d582bac", "val_union"),
    ("beats_w2_mlp_0", "[T3] BEATs w2 + mlp_0 (trainmix v1)", "d582bac", "val_union"),
    ("beats_w2_mlp_res_hn", "[T3] BEATs w2 + mlp_res_hn", "d582bac", "val_union"),
    ("ens_cnn14_mlp_0", "[T3] ensemble: CNN14 zs + BEATs mlp_0", "d582bac", "val_union"),
    ("sed_ft_fpasst_n4_w10", "[T3] SED fPaSST FT n4 (24k)", "d582bac", "val_union"),
    ("sed_ft_fpasst_n8_w10", "[T3] SED fPaSST FT n8 (18k)", "d582bac", "val_union"),
    ("ens_mlp0_ftn4", "[T3] ensemble: mlp_0 0.75 + FT n4 0.25", "d582bac", "val_union"),
    ("t4_head_D_r3", "[T4a] BEATs w2 + MLP, mined round 3", "d582bac", "val_union"),
    ("t4_head_D_r0", "[T4a-abl] BEATs w2 + MLP, no mining (round 0)", "d582bac", "val_union"),
    ("t4_sed_n4m1", "[T4b] SED fPaSST FT n4 + mined windows, round 1", "d582bac", "val_union"),
    ("t4_sed_n4ctrl", "[T4b-control] SED fPaSST FT n4 +6k steps, no mining", "bb2f1a9", "val_union"),
    ("t4_ens_a_b_c", "[T4-ens] 0.6 BEATs-MLP(mined r3) + 0.2 SED FT(mined r1) + 0.2 CNN14 zs", "bb2f1a9", "val_union"),
    ("t4_head_E_r1", "[T5a] BEATs w2 + MLP, CURATED labels, mined r1 (D config)", "1eed88d", "val_union"),
    ("t5_sed_cur", "[T5b] SED fPaSST FT n4 curated mixture + mined r1 (8k)", "1eed88d", "val_union"),
    ("t5_ens_cur", "[T5-ens] 0.6 BEATs-MLP(cur, mined r1) + 0.3 SED FT(cur) + 0.1 CNN14 zs", "1eed88d", "val_union"),
    ("sed_fpasst_zs_w10", "[T3] SED fPaSST AS-strong zero-shot (val_long-tuned, 12 h)", "d696567", "val_long"),
    ("sed_atstf_zs_w10", "[T3] SED ATST-F zero-shot (val_long-tuned, 12 h)", "d696567", "val_long"),
    ("sed_beats_zs_w10", "[T3] SED BEATs zero-shot (val_long-tuned, 12 h)", "d696567", "val_long"),
    ("sed_m2d_zs_w10", "[T3] SED M2D zero-shot (val_long-tuned, 12 h)", "d696567", "val_long"),
]
ap = argparse.ArgumentParser(); ap.add_argument("--extra", nargs="*", default=[]); ap.add_argument("--only-extra", action="store_true"); ap.add_argument("--out", default="results/leaderboards/v2_curated.md")
a = ap.parse_args()
reg = [] if a.only_extra else list(REG)
for e in a.extra:
    p = e.split("="); reg.append((p[0], p[1], p[2], p[3] if len(p) > 3 else "val_union"))
(ROOT / "results/curated").mkdir(exist_ok=True)
ci = lambda x: f"[{x[0]:.2f}, {x[1]:.2f}]"
SUB = ["chime_dingdong", "electronic_melody", "ringing_bell_electric", "buzzer", "mechanical_handbell", "audioset_strong", "unknown"]
hdr = ("| model | commit | tuning | **OFFICIAL real recall @<=1FA/h [CI]** (tuned on real val) | FA/h | **CURATED real recall @<=1FA/h [CI]** (tuned on curated val) | FA/h [Poisson CI] | curated recall at the official op. point | val curated recall (in-sample) | "
       + " | ".join(f"recall {s} (hit/n events; n src)" for s in SUB) + " | recall not_doorbell (excluded) | k, thr |\n|" + "--|" * (9 + len(SUB) + 2) + "\n")
rows = []
for name, label, commit, tune in reg:
    r = C.curated_row(name, tune); r["label"] = label; r["commit"] = commit
    json.dump(r, open(ROOT / f"results/curated/{name}.json", "w"), indent=1, default=float)
    o, c = r["official"], r["curated"]; bs = c["by_subtype"]
    cell = lambda s: (f"{bs[s]['recall']:.2f} ({bs[s]['n_hit']}/{bs[s]['n_events']}; {bs[s]['n_sources']})" if s in bs else "-")
    rows.append(f"| {label} | {commit} | {tune} | {o['real_recall']:.3f} {ci(o['real_ci'])} | {o['fa_h']:.2f} | **{c['cur_recall']:.3f}** {ci(c['cur_ci'])} | {c['fa_h']:.2f} {ci(c['fa_h_ci'])} | {o['cur_recall']:.3f} | {c['val_recall_in_sample']:.3f} | "
                + " | ".join(cell(s) for s in SUB) + f" | {cell('not_doorbell')} | {c['k']}, {c['thr']:.3f} |")
    print(rows[-1], flush=True)
(ROOT / a.out).write_text(("# Leaderboard v2 -- curated headline (Trial 5)\n\nSee results/curation/summary.md for the subtype definitions. Computed from saved scores, no re-inference.\n"
    "Official = real events (fsd_verified + strong) incl. not_doorbell items. Curated = real events whose subtype != not_doorbell (`not_doorbell` events stay in the stream: a detection inside one is neither a hit nor a FA).\n"
    f"Test: {r['n_real_test']} real events ({r['n_cur_test']} curated), 24 h. CIs: bootstrap by source (2000). Post-processing for the curated column is tuned on CURATED val events (val_union 36 h: {r['n_real_val']} real / {r['n_cur_val']} curated events).\n\n") + hdr + "\n".join(rows) + "\n")

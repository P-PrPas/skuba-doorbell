#!/usr/bin/env python
"""Collect Trial 2 test results into results/trials/t2_summary.md (tables from results/*/report.json)."""
import json, sys
from pathlib import Path
import numpy as np, pandas as pd
ROOT = Path(__file__).resolve().parents[1]
M = [("panns_cnn14_vl", "CNN14 zero-shot (baseline)"), ("trial1_lr_emb_2", "CNN14 emb LR (trial1)"), ("trial2_beats_w2_zs", "BEATs zero-shot (2s/1s)"),
     ("trial2_beats_w2_mlp_res_hn", "BEATs w2 + mlp_res_hn"), ("trial2_beats_w2_mlp_0", "BEATs w2 + mlp_0"),
     ("trial2_ens_cnn14_mlp_0", "ens CNN14 zs + BEATs mlp_0"), ("trial2_ens_cnn14_mlp_res_hn", "ens CNN14 zs + BEATs mlp_res_hn")]
rows, rc, rf = [], [], []
for d, nm in M:
    p = ROOT / "results" / "v1" / d / "report.json"
    if not p.exists(): continue
    r = json.load(open(p)); c, s = r["clip"], r["stream"]; t = s["test"]
    cv = json.load(open(ROOT / "results" / "v1" / d / "recall_vs_fa.json"))["test"]; pt = np.array(cv)
    rows.append(dict(model=nm, stream_recall=round(t["recall"], 3), test_FA_h=round(t["fa_per_h"], 2), lat_med=round(t["lat_median"], 2),
                     rec_at_le1FAh_oracle=round(float(pt[pt[:, 0] <= 1][:, 1].max()) if (pt[:, 0] <= 1).any() else 0, 3),
                     rec_at_le2FAh_oracle=round(float(pt[pt[:, 0] <= 2][:, 1].max()), 3), stream_real=s["recall_by_source"].get("real"), stream_synth_unseen=s["recall_by_source"].get("synthetic_unseen"),
                     clip_auprc_hard=round(c["vs_hard"]["auprc"], 3), rec1fpr_hard=round(c["vs_hard"]["recall_at_fpr1"], 3), rec_snr0=c["recall_snr0"], clip_real=c["recall_by_source"]["real"],
                     clip_synth_unseen=c["recall_by_source"]["synthetic_unseen"], real_clean=c["recall_by_source_condition"]["real/clean"]))
    rc.append(dict(model=nm, **{k: round(v, 3) for k, v in c["recall_by_condition"].items()}))
    rf.append(dict(model=nm, worst_neg=json.dumps(dict(list(c["fpr_by_negative_class_top"].items())[:6])), hard_neg_fpr=c["fpr_by_negative_role"].get("hard_negative")))
L = ["# Trial 2 summary (test; thresholds from val)", "", pd.DataFrame(rows).to_markdown(index=False), "", "## Clip recall by condition (FPR 1% threshold from val)", "",
     pd.DataFrame(rc).to_markdown(index=False), "", "## Worst negative classes (clip FPR at that threshold)", "", pd.DataFrame(rf).to_markdown(index=False), ""]
(ROOT / "results/trials/t2_summary.md").write_text("\n".join(L)); print("\n".join(L))

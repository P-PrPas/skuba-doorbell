#!/usr/bin/env python
"""Trial 4: markdown test table (val_union-tuned operating points) from results/v2/NAME_t4/report.json -> stdout"""
import json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
rows = [("beats_w2_mlp_0", "T3 BEATs mlp_0"), ("ens_cnn14_mlp_0", "T3 CNN14zs+mlp_0"), ("sed_ft_fpasst_n4_w10", "T3 FT n4"), ("ens_mlp0_ftn4", "T3 mlp_0+FT n4"),
        ("t4_head_D_r0", "T4a r0 (no mining, top-k loss)"), ("t4_head_D_r3", "T4a BEATs head, mined r3"), ("t4_sed_n4ctrl", "T4b control (+6k steps, no mining)"), ("t4_sed_n4m1", "T4b FT n4 mined r1"), ("t4_ens_a_b_c", "T4 val-selected ensemble")]
print("| row | real recall [CI] | FA/h [CI] | val recall/FA | oracle@1FA/h | near-arena recall SNR>=5 | near-arena FA/h | plain | reverb | cheapmic | speaker | real | synth | synth-unseen clip recall | knock stream / clip |\n|--|--|--|--|--|--|--|--|--|--|--|--|--|--|--|")
for n, lab in rows:
    p = ROOT / f"results/v2/{n}_t4/report.json"
    if not p.exists(): continue
    r = json.load(open(p)); s = r["stream"]; t = s["test"]; na = s["near_arena"]; c = s["recall_by_condition"]; so = s["recall_by_source"]; v = s["chosen_on_val"]
    f = lambda x: f"{x:.2f}"
    print(f"| {lab} | {t['recall_real']:.3f} [{s['recall_ci95_bootstrap_by_source'][0]:.2f},{s['recall_ci95_bootstrap_by_source'][1]:.2f}] | {t['fa_per_h']:.2f} [{s['fa_per_h_ci95'][0]:.2f},{s['fa_per_h_ci95'][1]:.2f}] | {v['recall_real']:.3f}/{v['fa_per_h']:.2f} | {s['oracle_recall_at_fa_h']['1']:.2f} | "
          f"{na['recall_real_snr5']:.3f} [{na['recall_real_snr5_ci95'][0]:.2f},{na['recall_real_snr5_ci95'][1]:.2f}] | {na['fa_per_h_excl_music']:.2f} [{na['fa_per_h_ci95'][0]:.2f},{na['fa_per_h_ci95'][1]:.2f}] | "
          f"{f(c.get('plain', 0))} | {f(c.get('reverb', 0))} | {f(c.get('cheapmic', 0))} | {f(c.get('speaker', 0))} | {f(so.get('real', 0))} | {f(so.get('synthetic_unseen', 0))} | {r['clip']['recall_synth_unseen']:.2f} | "
          f"{s['distractor_trigger'].get('knock', {}).get('trigger_rate', float('nan')):.3f} / {r['clip']['knock_fpr']['fpr']:.3f} |")

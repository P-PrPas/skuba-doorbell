#!/usr/bin/env python
"""Trial 7 (release packaging): threshold presets of the release student from the SAVED val_union (36 h) scores, curated events (no re-inference).
Each preset = harness grid search (k, thr) maximising CURATED val recall subject to val FA/h <= budget (strict 0.5, balanced 1, sensitive 2, very_sensitive 5).
TEST (24 h) is used for reporting only. -> release/doorbell_v1/presets.json, results/trials/t7/presets.json, results/trials/t7/presets.md
usage: DOORBELL_BENCH=v2 python scripts/t7_presets.py [--name t6_s4_mn10_it2b_8k_W4]"""
import argparse, json, os, sys
from pathlib import Path
import numpy as np, pandas as pd
os.environ["DOORBELL_BENCH"] = "v2"
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT / "src"))
from doorbell import eval as E, curated_eval as C
from doorbell.benchver import BENCH
from doorbell.curation import event_subtypes, curated_mask
ap = argparse.ArgumentParser(); ap.add_argument("--name", default="t6_s4_mn10_it2b_8k_W4"); a = ap.parse_args()
PRESETS = {"strict": 0.5, "balanced": 1.0, "sensitive": 2.0, "very_sensitive": 5.0}
vs, ts, hop = C.load_scores(a.name); ev_v, ev_t = E.load_events("val_union"), E.load_events("test")
hv, ht = len(vs) * hop / 3600, len(ts) * hop / 3600
rm_v, cm_v, rm_t, cm_t = E.real_mask(ev_v), curated_mask(ev_v), E.real_mask(ev_t), curated_mask(ev_t)
st_t, src_t, snr_t, cond_t = event_subtypes(ev_t).values, ev_t.source.values, ev_t.snr_db.values, ev_t.condition.values
scn = pd.read_csv(BENCH / "test/stream/scenes.csv"); excl = scn.kind.isin(["tonal_music", "crowd_music"]); h_na = float(scn.dur_s[~excl].sum() / 3600)
boot = lambda hit, m: [float(x) for x in E.boot_recall_by_source(hit[m], src_t[m])[:2]]
out = {}
for name, budget in PRESETS.items():
    b = E.grid_search(vs, ev_v, hop, hv, max_fa_h=budget, tune_mask=cm_v)
    rv = E.evaluate_pp(vs, ev_v, hop, b["k"], b["thr"], hv, tune_mask=cm_v); rt = E.evaluate_pp(ts, ev_t, hop, b["k"], b["thr"], ht); hit = rt["hit"]
    d = E.detect(E.smooth(ts, b["k"]), b["thr"], hop); _, _, _, used = E.match(d, ev_t.on_g.values, ev_t.off_g.values, return_used=True); fa_t = d[~used]
    ks = scn.kind.values[np.clip(np.searchsorted(scn.start_s.values, fa_t, side="right") - 1, 0, len(scn) - 1)] if len(fa_t) else np.array([])
    n_na = int((~np.isin(ks, ["tonal_music", "crowd_music"])).sum()); na = rm_t & (snr_t >= 5); nac = cm_t & (snr_t >= 5)
    sub = {s: dict(hit=int(hit[st_t == s].sum()), n=int((st_t == s).sum())) for s in ["chime_dingdong", "electronic_melody", "ringing_bell_electric", "buzzer", "mechanical_handbell", "audioset_strong"]}
    cond = {c: dict(recall_real=float(hit[rm_t & (cond_t == c)].mean()), n_real=int((rm_t & (cond_t == c)).sum()), recall_curated=float(hit[cm_t & (cond_t == c)].mean()), n_curated=int((cm_t & (cond_t == c)).sum())) for c in sorted(set(cond_t))}
    snr = {f"[{lo},{hi})": dict(recall_real=float(hit[rm_t & (snr_t >= lo) & (snr_t < hi)].mean()), n=int((rm_t & (snr_t >= lo) & (snr_t < hi)).sum())) for lo, hi in [(-5, 0), (0, 5), (5, 10), (10, 15), (15, 20.01)]}
    out[name] = dict(budget_fa_per_h=budget, k=int(b["k"]), thr=float(b["thr"]), cooldown_s=3.0,
        val=dict(hours=hv, recall_curated=float(rv["hit"][cm_v].mean()), recall_official=float(rv["hit"][rm_v].mean()), fa_per_h=rv["fa_per_h"], n_fa=rv["fa"], n_curated_events=int(cm_v.sum()), n_real_events=int(rm_v.sum())),
        test=dict(hours=ht, recall_curated=float(hit[cm_t].mean()), recall_curated_ci=boot(hit, cm_t), n_curated=int(cm_t.sum()), recall_official=float(hit[rm_t].mean()), recall_official_ci=boot(hit, rm_t), n_real=int(rm_t.sum()),
                  fa_per_h=rt["fa_per_h"], n_fa=rt["fa"], fa_per_h_ci=list(E.poisson_ci(rt["fa"], ht)), near_arena_recall=float(hit[na].mean()), near_arena_ci=boot(hit, na), near_arena_n=int(na.sum()),
                  near_arena_curated_recall=float(hit[nac].mean()), near_arena_curated_n=int(nac.sum()), near_arena_fa_per_h_excl_music=n_na / h_na, near_arena_fa_per_h_excl_music_ci=list(E.poisson_ci(n_na, h_na)),
                  latency_median_s=rt["lat_median"], latency_p90_s=rt["lat_p90"], by_subtype=sub, by_condition=cond, by_snr=snr))
    print(name, f"k={b['k']} thr={b['thr']:.4f} val cur {out[name]['val']['recall_curated']:.3f} FA/h {rv['fa_per_h']:.2f} | test cur {hit[cm_t].mean():.3f} {boot(hit, cm_t)} real {hit[rm_t].mean():.3f} FA/h {rt['fa_per_h']:.2f} near {hit[na].mean():.3f}")
(ROOT / "results/trials/t7").mkdir(exist_ok=True)
json.dump(dict(model=a.name, tuned_on="val_union 36 h, curated events (k, thr by harness grid search at the FA/h budget)", presets=out), open(ROOT / "results/trials/t7/presets.json", "w"), indent=1)
lean = {n: dict(k=p["k"], thr=p["thr"], cooldown_s=p["cooldown_s"], budget_fa_per_h=p["budget_fa_per_h"], val=dict(recall_curated=p["val"]["recall_curated"], fa_per_h=p["val"]["fa_per_h"]),
                test=dict(recall_curated=p["test"]["recall_curated"], recall_curated_ci=p["test"]["recall_curated_ci"], recall_official=p["test"]["recall_official"], recall_official_ci=p["test"]["recall_official_ci"],
                          fa_per_h=p["test"]["fa_per_h"], fa_per_h_ci=p["test"]["fa_per_h_ci"], near_arena_recall=p["test"]["near_arena_recall"], near_arena_ci=p["test"]["near_arena_ci"])) for n, p in out.items()}
json.dump(dict(model="student_frame_mn10_W4.onnx", window_s=4, hop_s=1.0, smoothing="trailing mean over k hops", note="k/thr/cooldown selected on val_union (36 h, curated events) at the FA/h budget; test numbers are reporting only (frozen SKUBA-DB-Bench v2 test, 24 h, synthetic scenes) -> re-calibrate on site (calibrate.py)", presets=lean), open(ROOT / "release/doorbell_v1/presets.json", "w"), indent=1)
L = ["| preset | k, thr | val curated recall | val FA/h | test curated recall [CI] | test official recall [CI] | test FA/h [CI] | near-arena recall (SNR>=5) [CI] | near-arena FA/h excl. music | latency med |", "|--|--|--|--|--|--|--|--|--|--|"]
for n, p in out.items():
    v, t = p["val"], p["test"]
    L.append(f"| {n} | {p['k']}, {p['thr']:.4f} | {v['recall_curated']:.3f} | {v['fa_per_h']:.2f} | {t['recall_curated']:.3f} [{t['recall_curated_ci'][0]:.2f}, {t['recall_curated_ci'][1]:.2f}] | {t['recall_official']:.3f} [{t['recall_official_ci'][0]:.2f}, {t['recall_official_ci'][1]:.2f}] | {t['fa_per_h']:.2f} [{t['fa_per_h_ci'][0]:.2f}, {t['fa_per_h_ci'][1]:.2f}] | {t['near_arena_recall']:.3f} [{t['near_arena_ci'][0]:.2f}, {t['near_arena_ci'][1]:.2f}] | {t['near_arena_fa_per_h_excl_music']:.2f} | {t['latency_median_s']:.2f} s |")
(ROOT / "results/trials/t7/presets.md").write_text("# Release presets (val_union-tuned; test = reporting only)\n\n" + "\n".join(L) + "\n"); print("\n".join(L))

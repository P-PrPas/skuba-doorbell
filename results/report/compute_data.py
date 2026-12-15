"""Numbers behind the report figures -> results/report/data.json (from SAVED scores, no inference).

For the four headline models: curated real-event recall on the 24 h test stream at the curated val_union operating point
(results/curated/*.json), split by SNR bin, recording condition and doorbell subtype; the test recall-vs-FA/h curve
(diagnostic only); and the doorbell_v1 score trace of one 10-minute test chunk.
usage: DOORBELL_BENCH=v2 python results/report/compute_data.py
"""
import json, sys
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
from doorbell import eval as E  # noqa: E402
from doorbell.curated_eval import load_scores  # noqa: E402
from doorbell.curation import curated_mask, event_subtypes  # noqa: E402

MODELS = {"CNN14 zero-shot": "cnn14_zs", "BEATs + MLP": "beats_w2_mlp_0", "T4 ensemble (teacher)": "t4_ens_a_b_c", "doorbell_v1 student": "t6_s4_mn10_it2b_8k_W4"}
BINS = [(-5, 0), (0, 5), (5, 10), (10, 15), (15, 20.01)]
SUBTYPES = ["chime_dingdong", "electronic_melody", "ringing_bell_electric", "buzzer", "mechanical_handbell", "audioset_strong"]
CHUNK = 60

ev = E.load_events("test"); cm = curated_mask(ev); st = event_subtypes(ev).values
snr = ev.snr_db.values; cond = ev.condition.values
out = {}
for label, name in MODELS.items():
    c = json.load(open(ROOT / f"results/curated/{name}.json"))["curated"]
    _, ts, hop = load_scores(name); ht = len(ts) * hop / 3600
    hit = E.evaluate_pp(ts, ev, hop, c["k"], c["thr"], ht)["hit"]
    o = dict(recall=float(hit[cm].mean()), k=c["k"], thr=c["thr"])
    o["fa_h"] = E.evaluate_pp(ts, ev, hop, c["k"], c["thr"], ht)["fa_per_h"]
    o["snr"] = [[f"{a}..{int(b)}", float(hit[cm & (snr >= a) & (snr < b)].mean()), int((cm & (snr >= a) & (snr < b)).sum())] for a, b in BINS]
    o["cond"] = {k: [float(hit[cm & (cond == k)].mean()), int((cm & (cond == k)).sum())] for k in ["plain", "reverb", "cheapmic", "speaker"]}
    o["subtype"] = {s: [float(hit[st == s].mean()), int((st == s).sum())] for s in SUBTYPES}
    sm = E.smooth(ts, c["k"]); curve = []
    for q in np.unique(np.quantile(sm, 1 - np.logspace(-6, -0.5, 90))):
        h, _, fa = E.match(E.detect(sm, q, hop), ev.on_g.values, ev.off_g.values)
        if fa / ht <= 12:
            curve.append([fa / ht, float(h[cm].mean())])
    o["curve"] = sorted(curve)
    out[label] = o
    print(label, round(o["recall"], 3), round(o["fa_h"], 2))

ts = np.load(ROOT / "results/scores_v2/t6_s4_mn10_it2b_8k_W4/test_stream.npy")
e = ev[ev.chunk_idx == CHUNK]
d = pd.read_csv(ROOT / "data/bench_v2/test/stream/distractors.csv"); d = d[d.chunk_idx == CHUNK]
out["timeline"] = dict(chunk=CHUNK, scores=ts[CHUNK * 600:(CHUNK + 1) * 600].tolist(),
                       events=[[float(a), float(b), str(q), float(s)] for a, b, q, s in zip(e.onset_s, e.offset_s, e.label_quality, e.snr_db)],
                       distractors=[[float(a), float(b), str(r)] for a, b, r in zip(d.onset_s, d.offset_s, d.role)])
json.dump(out, open(Path(__file__).resolve().parent / "data.json", "w"))

"""Score downloaded Freesound clips with zero-shot PANNs CNN14 (CPU): max over 2 s windows (0.5 s hop) of Doorbell / Ding-dong prob.
Also records the top non-target class for sanity. Writes data/raw/freesound/scores.csv"""
import sys
from pathlib import Path
import numpy as np, pandas as pd, soundfile as sf
sys.path.insert(0, "src")
import torch; torch.set_num_threads(3)
from doorbell.models_pretrained import PANNsCnn14
D = Path("data/raw/freesound")
sel = pd.read_csv(D / "selection.csv")
m = PANNsCnn14(threads=3); m._ensure()
rows = []
for i, r in enumerate(sel.itertuples()):
    f = D / "flac" / f"{r.id}.flac"
    if not f.exists(): continue
    x, sr = sf.read(f, dtype="float32"); assert sr == 16000
    if len(x) < 32000: x = np.pad(x, (0, 32000 - len(x)))
    p = m.probs(x).max(0)
    t = p[m.tidx]; top = int(np.argmax(p))
    rows.append((r.id, float(t[0]), float(t[1]), float(t.max()), m.labels[top], float(p[top])))
    if i % 100 == 0: print(i, len(sel), flush=True)
pd.DataFrame(rows, columns=["id", "p_doorbell", "p_dingdong", "score", "top_class", "top_p"]).to_csv(D / "scores.csv", index=False)

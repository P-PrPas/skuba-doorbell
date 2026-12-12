#!/usr/bin/env python
"""Fixed synthetic doorbell sets for val/test -> data/bench/{split}/synth_src/*.flac + synth_manifest.csv.
test: 150 clips, ALL from the held-out family (electronic), seeds 2_000_000+.
val : 100 clips, 20 per family (incl. electronic, different seed range 1_000_000+)."""
import sys
from pathlib import Path
import pandas as pd
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from doorbell.synth import synth_doorbell, FAMILIES, TEST_FAMILY, SEED_BASE
from doorbell.audio_io import write_flac

plan = {"test": [(TEST_FAMILY, 150)], "val": [(f, 20) for f in FAMILIES]}
for split, items in plan.items():
    rows, k = [], 0
    for fam, n in items:
        for i in range(n):
            seed = SEED_BASE[split] + k
            x, meta = synth_doorbell(fam, seed)
            rel = f"data/bench/{split}/synth_src/{fam}_{seed}.flac"
            write_flac(ROOT / rel, x)
            rows.append(dict(path=rel, family=fam, seed=seed, dur_s=len(x) / 16000))
            k += 1
    pd.DataFrame(rows).to_csv(ROOT / f"data/bench/{split}/synth_manifest.csv", index=False)
    print(split, len(rows))

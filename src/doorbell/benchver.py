"""Benchmark version switch. DOORBELL_BENCH=v1 (default) | v2  -> data / cache / score / result locations.
v1 stays untouched on disk; v2 lives in data/bench_v2, caches in data/cache/v2, scores in results/scores_v2, per-model results in results/v2."""
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
VERSION = os.environ.get("DOORBELL_BENCH", "v1")
assert VERSION in ("v1", "v2")
V2 = VERSION == "v2"
BENCH = ROOT / ("data/bench_v2" if V2 else "data/bench")
CACHE_ROOT = ROOT / ("data/cache/v2" if V2 else "data/cache")
SCORES = ROOT / ("results/scores_v2" if V2 else "results/scores")
RESULTS = ROOT / ("results/v2" if V2 else "results/v1")
LEADERBOARD = ROOT / ("results/leaderboards/v2_official.md" if V2 else "results/leaderboards/v1.md")

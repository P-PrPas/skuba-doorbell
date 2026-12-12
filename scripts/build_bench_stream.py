#!/usr/bin/env python
"""Phase 2D: continuous stream benchmark. usage: build_bench_stream.py {val|test|val_long}
val 3 h / test 6 h / val_long 12 h (val pools, own seed; extra stream for post-processing tuning), 600 s FLAC chunks + events.csv + distractors.csv + scenes.csv"""
import sys
from pathlib import Path
import numpy as np, pandas as pd
from tqdm import tqdm
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from doorbell import mixing as M
from doorbell.audio_io import load_16k_mono, write_flac
from doorbell.bgpool import BGPool, load_assignment

SPLIT = sys.argv[1]
HOURS = {"val": 3, "test": 6, "val_long": 12}[SPLIT]
SEED = {"val": 4242, "test": 8484, "val_long": 7373}[SPLIT]
POOL_SPLIT = "val" if SPLIT == "val_long" else SPLIT  # val_long uses ONLY the val pools
SR, CH = 16000, 600
OUT = ROOT / f"data/bench/{SPLIT}/stream"
rng = np.random.default_rng(SEED)
N = HOURS * 3600 * SR
pool = BGPool(POOL_SPLIT)
asg = load_assignment(); asg = asg[asg.split == POOL_SPLIT]

SCENES = ["babble", "speech", "music", "household", "quiet", "crowd_music"]
SP = [0.2, 0.15, 0.2, 0.2, 0.1, 0.15]
LEVEL = {"babble": (-42, -30), "speech": (-42, -30), "music": (-42, -30), "household": (-45, -32), "quiet": (-60, -52), "crowd_music": (-42, -30)}
XF = 2.0


def gain_curve(n):
    knots = np.arange(0, n + 5 * SR, 5 * SR)
    g = rng.uniform(-4, 4, len(knots))
    return 10 ** (np.interp(np.arange(n), knots, g) / 20)


def make_scene(kind, dur):
    d = dur + XF
    if kind == "household":
        x, src = pool.noise_seg(d, rng)
    elif kind == "quiet":
        x, src = pool.roomtone(d, rng)
    elif kind == "crowd_music":
        a, s1 = pool.babble(d, rng); b, s2 = pool.music_seg(d, rng)
        x = a / (a.std() + 1e-9) + b / (b.std() + 1e-9) * 10 ** (rng.uniform(-6, 3) / 20); src = s1 + "&" + s2
    else:
        x, src = pool.sample(kind, d, rng)
    x = np.asarray(x, np.float64)
    rir = ""
    if kind in ("babble", "speech", "music", "crowd_music") and rng.random() < 0.7:
        h, rir = pool.random_rir(rng, "real" if rng.random() < 0.6 else "sim")
        x = M.apply_rir(x, h)
    x = x / (x.std() + 1e-9)
    lvl = rng.uniform(*LEVEL[kind])
    x = x * 10 ** (lvl / 20) * gain_curve(len(x))
    return x, src, rir, lvl


# ---- background timeline
bg = np.zeros(N, np.float32)
scenes = []
t = 0
while t < N:
    dur = rng.uniform(20, 120)
    dur = min(dur, (N - t) / SR)
    kind = str(rng.choice(SCENES, p=SP))
    x, src, rir, lvl = make_scene(kind, dur)
    n = min(len(x), N - t)
    w = np.ones(len(x))
    nf = int(XF * SR)
    if t > 0: w[:nf] = np.linspace(0, 1, nf)
    w[-nf:] = np.minimum(w[-nf:], np.linspace(1, 0, nf))
    bg[t:t + n] += (x * w)[:n].astype(np.float32)
    scenes.append(dict(start_s=t / SR, dur_s=dur, kind=kind, level_dbfs=lvl, source=src, rir=rir))
    t += int(dur * SR)

print("scenes", len(scenes), pd.Series([s["kind"] for s in scenes]).value_counts().to_dict())

fg = np.zeros(N, np.float32)


def local_power(on_s, off_s):
    p = float(np.mean(bg[int(on_s * SR):int(off_s * SR)].astype(np.float64) ** 2))
    wide = float(np.mean(bg[max(int((on_s - 10) * SR), 0):int((off_s + 10) * SR)].astype(np.float64) ** 2))
    return max(p, 0.1 * wide) + 1e-14


def chunk_safe(on, off):
    """ensure [on, off] stays inside one 600 s chunk; else shift to next chunk start."""
    if int(on // CH) != int((off + 0.5) // CH):
        on = (int(on // CH) + 1) * CH + rng.uniform(1, 10)
    return on


# ---- doorbell events
real = asg[asg.role == "doorbell"]
synth = pd.read_csv(ROOT / f"data/bench/{POOL_SPLIT}/synth_manifest.csv")
events = []
t_on = rng.uniform(20, 90)
while True:
    if rng.random() < 0.5 and len(real):
        r = real.iloc[int(rng.integers(len(real)))]; path, srcname = r.path, f"{r.corpus}:{r.path}"
    else:
        r = synth.iloc[int(rng.integers(len(synth)))]; path, srcname = r.path, f"synth:{r.family}:{r.seed}"
    x = M.crop_loudest(load_16k_mono(ROOT / path), 10.0).astype(np.float64)
    if np.abs(x).max() < 1e-4:
        continue
    use_rev, use_mic = rng.random() < 0.5, rng.random() < 0.2
    rir = ""
    if use_rev:
        h, rir = pool.random_rir(rng, "real"); x = M.apply_rir(x, h, keep_len=len(x) + len(h))
    if use_mic:
        x, _ = M.cheap_mic(x, rng)
    on_l, off_l = M.active_region(x)
    t_on = chunk_safe(t_on, t_on + (off_l - on_l))
    start = t_on - on_l
    if start < 0: start = 0.0
    i0 = int(round(start * SR)); on_s, off_s = start + on_l, start + off_l
    if off_s + 1.0 >= N / SR:
        break
    snr = rng.uniform(-5, 20)
    g = np.sqrt(local_power(on_s, off_s) * 10 ** (snr / 10) / M.region_power(x, on_l, off_l))
    n = min(len(x), N - i0)
    fg[i0:i0 + n] += (x[:n] * g).astype(np.float32)
    cond = "+".join([c for c, f in (("reverb", use_rev), ("cheapmic", use_mic)) if f]) or "plain"
    events.append(dict(file=f"chunk_{int(on_s // CH):03d}.flac", chunk_idx=int(on_s // CH), onset_s=on_s % CH, offset_s=off_s - int(on_s // CH) * CH,
                       source=srcname, condition=cond, snr_db=snr, rir=rir))
    t_on = on_s + rng.uniform(90, 240)
    # keep event spacing >= 90 s onset-to-onset so events never overlap
print("events", len(events))

# ---- distractors (hard negatives + knocks)
dpool = asg[asg.role.isin(["hard_negative", "knock"])]
dis = []
t_d = rng.uniform(10, 50)
while t_d < N / SR - 12:
    r = dpool.iloc[int(rng.integers(len(dpool)))]
    x = M.crop_loudest(load_16k_mono(ROOT / r.path), 10.0).astype(np.float64)
    if len(x) < 1600 or np.abs(x).max() < 1e-4:
        continue
    if rng.random() < 0.3:
        h, _ = pool.random_rir(rng, "real"); x = M.apply_rir(x, h, keep_len=len(x) + len(h))
    on_l, off_l = M.active_region(x)
    t_on_d = chunk_safe(t_d, t_d + (off_l - on_l))
    start = max(t_on_d - on_l, 0.0)
    on_s, off_s = start + on_l, start + off_l
    i0 = int(round(start * SR))
    if off_s >= N / SR - 1:
        break
    snr = rng.uniform(-2, 15)
    g = np.sqrt(local_power(on_s, off_s) * 10 ** (snr / 10) / M.region_power(x, on_l, off_l))
    n = min(len(x), N - i0)
    fg[i0:i0 + n] += (x[:n] * g).astype(np.float32)
    dis.append(dict(file=f"chunk_{int(on_s // CH):03d}.flac", chunk_idx=int(on_s // CH), onset_s=on_s % CH, offset_s=off_s - int(on_s // CH) * CH,
                    source_path=r.path, role=r.role, source_class=str(r.labels).replace(",", "|").split("|")[0], snr_db=snr))
    t_d = on_s + rng.uniform(40, 80)
print("distractors", len(dis))

# ---- write chunks (soft limiter for rare peaks)
mix = bg + fg
pk = np.abs(mix).max()
over = np.abs(mix) > 0.9
if over.any():
    mix = np.where(over, np.sign(mix) * (0.9 + 0.1 * np.tanh((np.abs(mix) - 0.9) / 0.1)), mix)
print("peak", pk, "samples limited", int(over.sum()))
OUT.mkdir(parents=True, exist_ok=True)
for c in range(N // (CH * SR)):
    write_flac(OUT / f"chunk_{c:03d}.flac", mix[c * CH * SR:(c + 1) * CH * SR])
pd.DataFrame(events).to_csv(OUT / "events.csv", index=False)
pd.DataFrame(dis).to_csv(OUT / "distractors.csv", index=False)
pd.DataFrame(scenes).to_csv(OUT / "scenes.csv", index=False)
print("done")

#!/usr/bin/env python
"""Phase 2D: continuous stream benchmark. usage: [DOORBELL_BENCH=v2] build_bench_stream.py {val|test|val_long}
v1: val 3 h / test 6 h / val_long 12 h (val pools, own seed; extra stream for post-processing tuning), 600 s FLAC chunks + events.csv + distractors.csv + scenes.csv
v2: val_long 12 h / test 24 h; real sources from data/bench_v2/positives.csv (strong crops), event conditions 40% plain / 25% reverb / 15% cheapmic / 20% speaker,
    new `tonal_music` scenes (MUSAN music bed + dense tonal-instrument/bell clips from the split's FSD/AudioSet pool) -> 45% of scenes music-heavy; bg/fg kept in on-disk memmaps (24 h does not fit in RAM comfortably)."""
import sys
from pathlib import Path
import numpy as np, pandas as pd
from tqdm import tqdm
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from doorbell import mixing as M
from doorbell.audio_io import load_16k_mono, write_flac
from doorbell.bgpool import BGPool, load_assignment
from doorbell.benchver import V2, BENCH

SPLIT = sys.argv[1]
# Trial 4: val_long2 (24 h, val pools, new seed, same recipe as val_long) and TRAIN-pool mining streams (train pools only, v2 only):
#   mine_neg 48 h, NO doorbell events (hard-negative mining);  mine_pos 6 h with train doorbells (real train positives + on-the-fly train-family synth, sanity).
#   Mining streams: Freesound train hard negatives are added to the tonal/distractor pools; distractors are denser (every 20-50 s instead of 40-80 s).
HOURS = ({"test": 24, "val_long": 12, "val_long2": 24, "mine_neg": 48, "mine_pos": 6} if V2 else {"val": 3, "test": 6, "val_long": 12})[SPLIT]
SEED = ({"test": 2484, "val_long": 2373, "val_long2": 5151, "mine_neg": 9191, "mine_pos": 9292} if V2 else {"val": 4242, "test": 8484, "val_long": 7373})[SPLIT]
MINE = SPLIT.startswith("mine_")
POOL_SPLIT = "train" if MINE else "val" if SPLIT in ("val_long", "val_long2") else SPLIT  # val_long* use ONLY the val pools; mine_* ONLY the train pools
SR, CH = 16000, 600
OUT = (ROOT / "data/mining" / SPLIT / "stream") if MINE else (BENCH / SPLIT / "stream")
rng = np.random.default_rng(SEED)
N = HOURS * 3600 * SR
pool = BGPool(POOL_SPLIT)
asg = load_assignment(); asg = asg[asg.split == POOL_SPLIT]

SCENES = ["babble", "speech", "music", "household", "quiet", "crowd_music"]
SP = [0.2, 0.15, 0.2, 0.2, 0.1, 0.15]
if V2:
    SCENES = SCENES + ["tonal_music"]
    SP = [0.16, 0.12, 0.20, 0.17, 0.10, 0.10, 0.15]  # music-heavy = music + crowd_music + tonal_music = 45%
TONAL_INSTR = ["marimba", "glockenspiel", "vibraphone", "piano", "harp", "music_box", "mallet", "steelpan", "celesta", "xylophone"]
TONAL_BELL = ["bell", "chime"]
LEVEL = {"tonal_music": (-42, -30), "babble": (-42, -30), "speech": (-42, -30), "music": (-42, -30), "household": (-45, -32), "quiet": (-60, -52), "crowd_music": (-42, -30)}
XF = 2.0


def gain_curve(n):
    knots = np.arange(0, n + 5 * SR, 5 * SR)
    g = rng.uniform(-4, 4, len(knots))
    return 10 ** (np.interp(np.arange(n), knots, g) / 20)


if V2:
    _tp = asg[asg.role.isin(["hard_negative", "general_negative"]) & (asg.corpus != "esc50")]
    FSH = None
    if MINE:  # Freesound train hard negatives (non-ambiguous): usable as tonal clips and as distractors
        _f = pd.read_csv(ROOT / "data/raw/freesound/freesound_hardnegs.csv")
        _f = _f[(_f.split == "train") & (~_f.ambiguous.astype(bool)) & (_f["class"] != "elevator_ambiguous")].copy()
        FSH = pd.DataFrame(dict(path=_f.path.values, labels=_f["class"].values, source_group=_f.source_group.values, corpus="freesound",
                                role=np.where(_f["class"].values == "knock", "knock", "hard_negative")))
        _tp = pd.concat([_tp, FSH[FSH.role == "hard_negative"]], ignore_index=True)
    _tl = _tp.labels.fillna("").str.lower()
    TON_I = _tp[_tl.apply(lambda s: any(k in s for k in TONAL_INSTR))]
    TON_B = _tp[_tl.apply(lambda s: any(k in s for k in TONAL_BELL))]
    print("tonal pool: instruments", len(TON_I), "bells/chimes", len(TON_B))


def tonal_scene(d):
    """MUSAN music bed (70%) + a dense sequence of tonal-instrument (50%) / bell-chime (50%) clips (FSD/AudioSet, split pool), one every 3-15 s."""
    n = int(d * SR)
    if rng.random() < 0.7:
        bed, bsrc = pool.music_seg(d, rng); bed = bed / (bed.std() + 1e-9)
    else:
        bed, bsrc = M.room_tone(n, rng) * 0.05, "roomtone"
    x = np.asarray(bed, np.float64).copy()[:n]
    srcs = []
    t = rng.uniform(0, 4)
    while t < d - 1:
        df = TON_I if rng.random() < 0.5 else TON_B
        r = df.iloc[int(rng.integers(len(df)))]
        c = M.crop_loudest(load_16k_mono(ROOT / r.path), 6.0).astype(np.float64)
        if len(c) < 1600 or np.abs(c).max() < 1e-4:
            continue
        on, off = M.active_region(c)
        g = np.sqrt(max(np.mean(x ** 2), 1e-4) * 10 ** (rng.uniform(-6, 10) / 10) / M.region_power(c, on, off))
        i0 = int(t * SR); m = min(len(c), n - i0)
        if m > 0: x[i0:i0 + m] += c[:m] * g
        srcs.append(r.path)
        t += rng.uniform(3, 15)
    return x, "&".join([bsrc] + srcs[:6]) + f"(+{len(srcs)} tonal clips)"


def make_scene(kind, dur):
    d = dur + XF
    if kind == "household":
        x, src = pool.noise_seg(d, rng)
    elif kind == "quiet":
        x, src = pool.roomtone(d, rng)
    elif kind == "tonal_music":
        x, src = tonal_scene(d)
    elif kind == "crowd_music":
        a, s1 = pool.babble(d, rng); b, s2 = pool.music_seg(d, rng)
        x = a / (a.std() + 1e-9) + b / (b.std() + 1e-9) * 10 ** (rng.uniform(-6, 3) / 20); src = s1 + "&" + s2
    else:
        x, src = pool.sample(kind, d, rng)
    x = np.asarray(x, np.float64)
    rir = ""
    if kind in ("babble", "speech", "music", "crowd_music", "tonal_music") and rng.random() < 0.7:
        h, rir = pool.random_rir(rng, "real" if rng.random() < 0.6 else "sim")
        x = M.apply_rir(x, h)
    x = x / (x.std() + 1e-9)
    lvl = rng.uniform(*LEVEL[kind])
    x = x * 10 ** (lvl / 20) * gain_curve(len(x))
    return x, src, rir, lvl


# ---- background timeline
TMP = OUT.parent / "_tmp"; TMP.mkdir(parents=True, exist_ok=True)
bg = np.lib.format.open_memmap(TMP / "bg.npy", mode="w+", dtype=np.float32, shape=(N,))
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

fg = np.lib.format.open_memmap(TMP / "fg.npy", mode="w+", dtype=np.float32, shape=(N,))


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
if V2:
    real = pd.read_csv(BENCH / "positives.csv", low_memory=False); real = real[real.split == POOL_SPLIT].reset_index(drop=True)
else:
    real = asg[asg.role == "doorbell"]
synth = None if MINE else pd.read_csv(BENCH / POOL_SPLIT / "synth_manifest.csv")
if MINE:
    from doorbell import synth as SYN
events = []
t_on = rng.uniform(20, 90)
while SPLIT != "mine_neg":
    if rng.random() < 0.5 and len(real):
        r = real.iloc[int(rng.integers(len(real)))]; path, srcname = r.path, f"{r.corpus}:{r.path}"
        lq = r.label_quality if V2 else "na"
        x = load_16k_mono(ROOT / path)
    elif MINE:
        fam = SYN.TRAIN_FAMILIES[int(rng.integers(len(SYN.TRAIN_FAMILIES)))]; sd_ = int(rng.integers(0, 1_000_000))
        x = SYN.synth_doorbell(fam, sd_)[0].astype(np.float32); srcname = f"synth:{fam}:{sd_}"; lq = "synthetic"
    else:
        r = synth.iloc[int(rng.integers(len(synth)))]; path, srcname = r.path, f"synth:{r.family}:{r.seed}"
        lq = "synthetic" if V2 else "na"
        x = load_16k_mono(ROOT / path)
    if V2 and lq == "strong":
        x = x[int(r.crop_start_s * SR):int(np.ceil(r.crop_end_s * SR))]
    x = M.crop_loudest(x, 10.0).astype(np.float64)
    if np.abs(x).max() < 1e-4:
        continue
    rir = ""
    if V2:
        u = rng.random()
        ev_cond = "plain" if u < 0.40 else "reverb" if u < 0.65 else "cheapmic" if u < 0.80 else "speaker"
        if ev_cond == "reverb":
            h, rir = pool.random_rir(rng, "real"); x = M.apply_rir(x, h, keep_len=len(x) + len(h))
        elif ev_cond == "cheapmic":
            x, _ = M.cheap_mic(x, rng)
        elif ev_cond == "speaker":
            x, _ = M.loudspeaker(x, rng)
            h, rir = pool.random_rir(rng, "real"); x = M.apply_rir(x, h, keep_len=len(x) + len(h))
    else:
        use_rev, use_mic = rng.random() < 0.5, rng.random() < 0.2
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
    cond = ev_cond if V2 else ("+".join([c for c, f in (("reverb", use_rev), ("cheapmic", use_mic)) if f]) or "plain")
    events.append(dict(label_quality=lq, file=f"chunk_{int(on_s // CH):03d}.flac", chunk_idx=int(on_s // CH), onset_s=on_s % CH, offset_s=off_s - int(on_s // CH) * CH,
                       source=srcname, condition=cond, snr_db=snr, rir=rir))
    t_on = on_s + rng.uniform(90, 240)
    # keep event spacing >= 90 s onset-to-onset so events never overlap
print("events", len(events))

# ---- distractors (hard negatives + knocks)
dpool = asg[asg.role.isin(["hard_negative", "knock"])]
if MINE: dpool = pd.concat([dpool, FSH], ignore_index=True)
DGAP = (20, 50) if MINE else (40, 80)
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
    t_d = on_s + rng.uniform(*DGAP)
print("distractors", len(dis))

# ---- write chunks (soft limiter for rare peaks)
OUT.mkdir(parents=True, exist_ok=True)
pk, nover = 0.0, 0
for c in range(N // (CH * SR)):
    mix = np.asarray(bg[c * CH * SR:(c + 1) * CH * SR]) + np.asarray(fg[c * CH * SR:(c + 1) * CH * SR])
    pk = max(pk, float(np.abs(mix).max())); over = np.abs(mix) > 0.9; nover += int(over.sum())
    if over.any():
        mix = np.where(over, np.sign(mix) * (0.9 + 0.1 * np.tanh((np.abs(mix) - 0.9) / 0.1)), mix)
    write_flac(OUT / f"chunk_{c:03d}.flac", mix)
print("peak", pk, "samples limited", nover)
del bg, fg
for f in TMP.glob("*.npy"): f.unlink()
TMP.rmdir()
pd.DataFrame(events).to_csv(OUT / "events.csv", index=False)
pd.DataFrame(dis).to_csv(OUT / "distractors.csv", index=False)
pd.DataFrame(scenes).to_csv(OUT / "scenes.csv", index=False)
print("done")

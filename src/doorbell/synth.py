"""Procedural doorbell generator. Families:
  dingdong   : 2-3 tone ding-dong, struck bar/bell partials, exponential decay, inharmonic
  westminster: multi-note chime melody (tubular-bell timbre)
  electronic : electronic melody (square/pulse/FM tones, 4-12 notes)   <- held-out family: unseen at test time
  buzzer     : harsh pulse/sawtooth buzzer 0.3-2 s, possibly repeated
  intercom   : digital beep / chime patterns
All randomness comes from a numpy Generator seeded by `seed`.
"""
import numpy as np

SR = 16000
FAMILIES = ["dingdong", "westminster", "electronic", "buzzer", "intercom"]
TRAIN_FAMILIES = ["dingdong", "westminster", "buzzer", "intercom"]
TEST_FAMILY = "electronic"
# disjoint seed ranges
SEED_BASE = {"train": 0, "val": 1_000_000, "test": 2_000_000}

SCALES = {"major": [0, 2, 4, 5, 7, 9, 11], "minor": [0, 2, 3, 5, 7, 8, 10], "penta": [0, 2, 4, 7, 9], "chromatic": list(range(12))}


def _hz(midi):
    return 440.0 * 2 ** ((np.asarray(midi, float) - 69) / 12)


def _t(dur):
    return np.arange(int(dur * SR)) / SR


def _add(out, x, start):
    i = int(start * SR)
    if i >= len(out):
        return
    n = min(len(x), len(out) - i)
    out[i:i + n] += x[:n]


def bell_note(f0, rng, dur, decay, kind="bell"):
    """Struck bar / bell: sum of inharmonic partials with exp decays (higher partials die faster)."""
    t = _t(dur)
    if kind == "bell":  # church/door-bell-like
        ratios = np.array([0.5, 1.0, 1.2 + rng.uniform(-.03, .03), 1.5 + rng.uniform(-.04, .04), 2.0, 2.5 + rng.uniform(-.1, .1), 3.0, 4.2 + rng.uniform(-.2, .2)])
    else:  # free bar (metallophone/chime bar)
        ratios = np.array([1.0, 2.76 + rng.uniform(-.1, .1), 5.40 + rng.uniform(-.2, .2), 8.93 + rng.uniform(-.4, .4), 13.3 + rng.uniform(-.5, .5)])
    ratios = ratios * (1 + rng.uniform(-.004, .004, size=len(ratios)))
    amps = rng.uniform(0.4, 1.0, size=len(ratios)) / (1 + 0.35 * np.arange(len(ratios)) * rng.uniform(0.3, 1.2))
    y = np.zeros_like(t)
    for k, (r, a) in enumerate(zip(ratios, amps)):
        f = f0 * r
        if f > 7500:
            continue
        tau = decay / (1 + k * rng.uniform(0.3, 0.9))
        y += a * np.exp(-t / tau) * np.sin(2 * np.pi * f * t + rng.uniform(0, 6.28))
    # short noise-burst attack (strike)
    na = int(0.006 * SR)
    y[:na] += rng.normal(0, 0.3, na) * np.linspace(1, 0, na)
    y *= np.minimum(1, t / 0.002)
    return y / (np.abs(y).max() + 1e-9)


def gen_dingdong(rng):
    n = int(rng.choice([2, 2, 3]))
    base = rng.uniform(52, 84)
    steps = [0]
    for _ in range(n - 1):
        steps.append(steps[-1] + int(rng.choice([-9, -7, -5, -4, -3, 3, 4, 5, 7])))
    midis = base + np.array(steps)
    spacing = rng.uniform(0.45, 1.1)
    decay = rng.uniform(0.35, 1.6)
    kind = rng.choice(["bell", "bar"])
    reps = int(rng.choice([1, 1, 2]))
    gap = rng.uniform(0.5, 1.5)
    seqdur = (n - 1) * spacing + decay * 3 + 0.2
    out = np.zeros(int((reps * (seqdur + gap)) * SR))
    for r in range(reps):
        for i, m in enumerate(midis):
            _add(out, bell_note(_hz(m), rng, decay * 3, decay, kind) * rng.uniform(0.8, 1.0), r * (seqdur + gap) + i * spacing)
    return out, dict(n_notes=n, kind=str(kind), reps=reps)


def gen_westminster(rng):
    root = rng.uniform(55, 72)
    scale = SCALES[str(rng.choice(["major", "major", "penta", "minor"]))]
    n = int(rng.choice([4, 4, 5, 6, 8]))
    # contour-like melody with small steps (chime-ish)
    deg = [int(rng.integers(0, 7))]
    for _ in range(n - 1):
        deg.append(int(np.clip(deg[-1] + rng.choice([-3, -2, -1, 1, 2, 3, -4, 4]), -3, 9)))
    sc = np.array(scale)
    midis = [root + 12 * (d // len(sc)) + sc[d % len(sc)] for d in deg]
    spacing = rng.uniform(0.38, 0.8)
    decay = rng.uniform(0.7, 2.0)
    kind = rng.choice(["bell", "bar"], p=[0.7, 0.3])
    out = np.zeros(int(((n - 1) * spacing + decay * 3 + 0.3) * SR))
    for i, m in enumerate(midis):
        _add(out, bell_note(_hz(m), rng, decay * 3, decay, kind) * rng.uniform(0.75, 1.0), i * spacing)
    return out, dict(n_notes=n, kind=str(kind))


def _env(n, a, d, s, r):
    e = np.ones(n)
    na, nd, nr = int(a * SR), int(d * SR), int(r * SR)
    na = max(na, 1)
    e[:na] = np.linspace(0, 1, na)
    if nd > 0 and na + nd < n:
        e[na:na + nd] = np.linspace(1, s, nd)
        e[na + nd:] = s
    elif na < n:
        e[na:] = s
    nr = min(nr, n)
    if nr > 0:
        e[-nr:] *= np.linspace(1, 0, nr)
    return e


def _osc(kind, f, t, rng, duty=0.5, fm=None):
    ph = 2 * np.pi * f * t
    if kind == "square":
        y = np.sign(np.sin(ph))
    elif kind == "pulse":
        y = np.where((f * t) % 1.0 < duty, 1.0, -1.0)
    elif kind == "fm":
        ratio, idx = fm
        y = np.sin(ph + idx * np.exp(-t / 0.25) * np.sin(2 * np.pi * f * ratio * t))
    elif kind == "tri":
        y = 2 * np.abs(2 * ((f * t) % 1.0) - 1) - 1
    else:
        y = np.sin(ph)
    return y


def gen_electronic(rng):
    n = int(rng.integers(4, 13))
    root = rng.uniform(60, 84)
    sc = np.array(SCALES[str(rng.choice(list(SCALES)))])
    deg = [int(rng.integers(0, len(sc)))]
    for _ in range(n - 1):
        deg.append(int(np.clip(deg[-1] + rng.integers(-4, 5), -4, 9)))
    midis = [root + 12 * (d // len(sc)) + sc[d % len(sc)] for d in deg]
    kind = str(rng.choice(["square", "pulse", "fm", "tri"]))
    duty = float(rng.uniform(0.12, 0.5))
    fm = (float(rng.choice([1, 2, 3, 3.5, 1.5])), float(rng.uniform(1, 6)))
    tempo = rng.uniform(0.11, 0.4)
    legato = rng.uniform(0.6, 1.0)
    vib = rng.uniform(0, 0.012) * (rng.random() < 0.3)
    reps = int(rng.choice([1, 1, 2]))
    out = np.zeros(int((reps * (n * tempo + 0.7) + 0.5) * SR))
    t0 = 0.0
    for r in range(reps):
        for m in midis:
            dur = tempo * rng.choice([1, 1, 1, 2])
            nd = int(dur * legato * SR) + int(0.05 * SR)
            t = np.arange(nd) / SR
            f = _hz(m) * (1 + vib * np.sin(2 * np.pi * 6 * t))
            f_t = f * 1.0
            y = _osc(kind, f_t, t, rng, duty, fm) * _env(nd, 0.004, rng.uniform(0, 0.1), rng.uniform(0.4, 1.0), 0.04)
            _add(out, y * 0.5, t0)
            t0 += dur
        t0 += 0.5
    return out, dict(n_notes=n, kind=kind, reps=reps)


def gen_buzzer(rng):
    f0 = rng.uniform(120, 900)
    dur = rng.uniform(0.3, 2.0)
    reps = int(rng.choice([1, 1, 2, 3]))
    gap = rng.uniform(0.15, 0.8)
    kind = str(rng.choice(["saw", "square", "pulse", "am"]))
    seg = []
    t = _t(dur)
    if kind == "saw":
        y = 2 * ((f0 * t) % 1.0) - 1
    elif kind == "square":
        y = np.sign(np.sin(2 * np.pi * f0 * t))
    elif kind == "pulse":
        y = np.where((f0 * t) % 1.0 < rng.uniform(0.1, 0.3), 1.0, -1.0)
    else:
        y = np.sign(np.sin(2 * np.pi * f0 * t)) * (0.6 + 0.4 * np.sin(2 * np.pi * rng.choice([50, 60, 100, 120]) * t))
    # two detuned layers for rasp
    y = 0.7 * y + 0.5 * np.sign(np.sin(2 * np.pi * f0 * rng.uniform(1.005, 1.03) * t + 1.0))
    y = y * _env(len(t), 0.01, 0, 1.0, 0.03)
    # simple speaker band-limit: 1-pole LP/HP
    from scipy.signal import butter, sosfilt
    sos = butter(2, [rng.uniform(150, 500), rng.uniform(3000, 6500)], "band", fs=SR, output="sos")
    y = sosfilt(sos, y)
    out = np.zeros(int((reps * (dur + gap) + 0.1) * SR))
    for r in range(reps):
        _add(out, y, r * (dur + gap))
    return out, dict(kind=kind, reps=reps)


def gen_intercom(rng):
    f = rng.uniform(900, 3200)
    pattern = str(rng.choice(["beeps", "updown", "triad", "pair"]))
    wave = str(rng.choice(["sine", "tri", "sine"]))
    blen = rng.uniform(0.08, 0.35)
    gap = rng.uniform(0.04, 0.25)
    if pattern == "beeps":
        freqs = [f] * int(rng.integers(2, 5))
    elif pattern == "updown":
        r = rng.choice([1.25, 1.5, 1.333, 2.0])
        freqs = [f, f * r] if rng.random() < 0.5 else [f * r, f]
    elif pattern == "triad":
        freqs = [f, f * 1.25, f * 1.5]
        if rng.random() < 0.5: freqs = freqs[::-1]
    else:
        freqs = [f, f * rng.choice([0.75, 1.2, 1.33]), f]
    freqs = [min(ff, 6500) for ff in freqs]
    reps = int(rng.choice([1, 1, 2, 3]))
    out = np.zeros(int((reps * (len(freqs) * (blen + gap) + 0.5) + 0.3) * SR))
    t0 = 0.0
    for r in range(reps):
        for ff in freqs:
            nd = int(blen * SR)
            t = np.arange(nd) / SR
            y = _osc(wave, ff, t, rng) * _env(nd, 0.005, 0.0, 1.0, 0.02)
            if rng.random() < 0.3:
                y = y + 0.3 * _osc("sine", ff * 2, t, rng) * _env(nd, 0.005, 0, 1, 0.02)
            _add(out, y * 0.6, t0)
            t0 += blen + gap
        t0 += 0.5
    return out, dict(pattern=pattern, wave=wave, reps=reps)


GEN = dict(dingdong=gen_dingdong, westminster=gen_westminster, electronic=gen_electronic, buzzer=gen_buzzer, intercom=gen_intercom)


def synth_doorbell(family, seed, peak=None):
    """Return (wave float32 @16k, meta dict). Deterministic in (family, seed)."""
    rng = np.random.default_rng([FAMILIES.index(family), int(seed)])
    y, meta = GEN[family](rng)
    # trim trailing silence
    a = np.abs(y)
    idx = np.where(a > 1e-2 * a.max())[0]
    y = y[: idx[-1] + int(0.05 * SR)] if len(idx) else y
    y = y / (np.abs(y).max() + 1e-9) * (peak if peak else rng.uniform(0.5, 0.95))
    meta.update(family=family, seed=int(seed), dur_s=len(y) / SR)
    return y.astype(np.float32), meta


def random_train_synth(rng):
    fam = TRAIN_FAMILIES[int(rng.integers(len(TRAIN_FAMILIES)))]
    return synth_doorbell(fam, int(rng.integers(0, 1_000_000)))

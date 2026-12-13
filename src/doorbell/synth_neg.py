"""Procedural NON-doorbell tonal sounds made with the same primitives as synth.py (bell/bar partials, osc, envelopes), so that
"synthetic tone => doorbell" is not a shortcut in fine-tuning. Families:
  longbeep : one long steady beep / tone (0.6-4 s), sine/square/tri, optional vibrato
  alarm    : alarm-like repeated beeps (same pitch, 4-14 reps at 2-8 Hz) or two-tone siren / escalating beeps
  phone    : phone-like trill: ring bursts of a rapid two-frequency alternation (20-45 Hz) 0.3-1 s on / 0.2-2 s off, or digital ringtone arpeggio
  melody   : random tonal melody (7-22 notes, 0.09-0.32 s spacing) played with marimba (short decay, 4:1 partial) / glockenspiel (free bar, long ring) / music-box timbres
All randomness from a numpy Generator seeded by (family index, seed). Same API as synth.synth_doorbell. Seeds: use train range only.
"""
import numpy as np
from . import synth as S

SR = S.SR
NEG_FAMILIES = ["longbeep", "alarm", "phone", "melody"]


def _tone(kind, f, dur, rng, vib=0.0):
    t = np.arange(int(dur * SR)) / SR
    ff = f * (1 + vib * np.sin(2 * np.pi * rng.uniform(4, 7) * t)) if vib else f
    ph = 2 * np.pi * np.cumsum(ff * np.ones_like(t)) / SR
    if kind == "square":
        return np.sign(np.sin(ph))
    if kind == "tri":
        return 2 * np.abs(2 * ((ph / (2 * np.pi)) % 1.0) - 1) - 1
    return np.sin(ph)


def gen_longbeep(rng):
    dur = rng.uniform(0.6, 4.0)
    f = float(np.exp(rng.uniform(np.log(300), np.log(4500))))
    y = _tone(str(rng.choice(["sine", "square", "tri"])), f, dur, rng, vib=rng.uniform(0, 0.01) * (rng.random() < 0.3))
    if rng.random() < 0.4:
        y = y + 0.3 * _tone("sine", 2 * f, dur, rng)
    y = y * S._env(len(y), rng.uniform(0.003, 0.05), 0, 1.0, rng.uniform(0.01, 0.2))
    return y, dict(kind="longbeep", f=f)


def gen_alarm(rng):
    mode = str(rng.choice(["repeat", "siren", "escalate"]))
    out = np.zeros(int(rng.uniform(2.5, 7.0) * SR))
    wave = str(rng.choice(["sine", "square", "tri"]))
    f = float(np.exp(rng.uniform(np.log(600), np.log(4000))))
    t0 = 0.0
    if mode == "repeat":
        rate = rng.uniform(2, 8); on = rng.uniform(0.35, 0.65) / rate
        for _ in range(int(rng.integers(4, 15))):
            if t0 + on > len(out) / SR: break
            n = _tone(wave, f, on, rng) * S._env(int(on * SR), 0.004, 0, 1.0, 0.01)
            S._add(out, n, t0); t0 += 1 / rate
    elif mode == "siren":
        t = np.arange(len(out)) / SR
        f2 = f * rng.choice([1.25, 1.5, 2.0]); rate = rng.uniform(0.7, 2.5)
        ff = f + (f2 - f) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * rate * t))) if rng.random() < 0.5 else f + (f2 - f) * (0.5 + 0.5 * np.sin(2 * np.pi * rate * t))
        out = (np.sin(2 * np.pi * np.cumsum(ff) / SR) if wave == "sine" else np.sign(np.sin(2 * np.pi * np.cumsum(ff) / SR)))
    else:  # escalating: bursts of 3-4 beeps with growing frequency / shortening gap
        for k in range(int(rng.integers(3, 6))):
            for _ in range(int(rng.integers(2, 5))):
                on = rng.uniform(0.07, 0.2)
                S._add(out, _tone(wave, f * (1 + 0.1 * k), on, rng) * S._env(int(on * SR), 0.003, 0, 1.0, 0.01), t0); t0 += on * 1.6
            t0 += rng.uniform(0.3, 0.8)
            if t0 > len(out) / SR - 0.3: break
    return out, dict(kind="alarm", mode=mode)


def gen_phone(rng):
    mode = str(rng.choice(["trill", "trill", "arp"]))
    out = np.zeros(int(rng.uniform(2.0, 7.0) * SR)); t0 = 0.0
    if mode == "trill":
        fa = float(np.exp(rng.uniform(np.log(400), np.log(1800)))); fb = fa * rng.uniform(1.2, 1.6); alt = rng.uniform(20, 45)
        on, off = rng.uniform(0.3, 1.0), rng.uniform(0.2, 2.0)
        while t0 + on < len(out) / SR:
            t = np.arange(int(on * SR)) / SR
            f = np.where(np.sin(2 * np.pi * alt * t) > 0, fa, fb)
            y = np.sin(2 * np.pi * np.cumsum(f) / SR) * S._env(len(t), 0.005, 0, 1.0, 0.02)
            if rng.random() < 0.5: y = y * (0.7 + 0.3 * np.sign(np.sin(2 * np.pi * rng.uniform(10, 25) * t)))
            S._add(out, y, t0); t0 += on + off
    else:  # digital ringtone: repeating 3-6 note arpeggio, fast, with short silences
        root = rng.uniform(72, 92); steps = rng.integers(0, 12, size=int(rng.integers(3, 7))); nl = rng.uniform(0.06, 0.14)
        kind = str(rng.choice(["square", "tri", "sine"]))
        while t0 < len(out) / SR - 0.6:
            for s in steps:
                y = _tone(kind, float(S._hz(root + s)), nl, rng) * S._env(int(nl * SR), 0.003, 0, 1.0, 0.01)
                S._add(out, y * 0.5, t0); t0 += nl * 1.15
            t0 += rng.uniform(0.3, 1.2)
    return out, dict(kind="phone", mode=mode)


def _marimba_note(f0, rng, dur, decay):
    t = np.arange(int(dur * SR)) / SR
    y = np.zeros_like(t)
    for r, a, k in ((1.0, 1.0, 1.0), (3.9 + rng.uniform(-.1, .1), 0.35, 4.0), (9.2 + rng.uniform(-.3, .3), 0.1, 9.0)):
        if f0 * r < 7500:
            y += a * np.exp(-t / (decay / k)) * np.sin(2 * np.pi * f0 * r * t + rng.uniform(0, 6.28))
    y[:int(0.003 * SR)] += rng.normal(0, 0.15, int(0.003 * SR))
    return y / (np.abs(y).max() + 1e-9)


def gen_melody(rng):
    timbre = str(rng.choice(["marimba", "glockenspiel", "musicbox"]))
    n = int(rng.integers(7, 23)); root = rng.uniform(55, 80)
    sc = np.array(S.SCALES[str(rng.choice(list(S.SCALES)))])
    deg = [int(rng.integers(0, len(sc)))]
    for _ in range(n - 1):
        deg.append(int(np.clip(deg[-1] + rng.integers(-4, 5), -5, 10)))
    midis = [root + 12 * (d // len(sc)) + sc[d % len(sc)] for d in deg]
    sp = rng.uniform(0.09, 0.32); dec = {"marimba": rng.uniform(0.12, 0.45), "glockenspiel": rng.uniform(0.5, 1.4), "musicbox": rng.uniform(0.25, 0.8)}[timbre]
    out = np.zeros(int((n * sp + dec * 3 + 0.3) * SR)); t0 = 0.0
    for m in midis:
        f = float(S._hz(m + (12 if timbre != "marimba" and m < 70 else 0)))
        y = _marimba_note(f, rng, dec * 3, dec) if timbre == "marimba" else S.bell_note(f, rng, dec * 3, dec, "bar")
        S._add(out, y * rng.uniform(0.7, 1.0), t0); t0 += sp * rng.choice([1, 1, 1, 2]) if rng.random() < 0.15 else sp
    return out, dict(kind="melody", timbre=timbre, n_notes=n)


GEN = dict(longbeep=gen_longbeep, alarm=gen_alarm, phone=gen_phone, melody=gen_melody)


def synth_negative(family, seed, peak=None):
    """-> (wave float32 @16k, meta). Deterministic in (family, seed)."""
    rng = np.random.default_rng([100 + NEG_FAMILIES.index(family), int(seed)])
    y, meta = GEN[family](rng)
    a = np.abs(y); idx = np.where(a > 1e-2 * a.max())[0]
    y = y[: idx[-1] + int(0.05 * SR)] if len(idx) else y
    y = y / (np.abs(y).max() + 1e-9) * (peak if peak else rng.uniform(0.5, 0.95))
    meta.update(family=family, seed=int(seed), dur_s=len(y) / SR)
    return y.astype(np.float32), meta

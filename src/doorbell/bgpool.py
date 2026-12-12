"""Split-specific background / RIR / distractor pools."""
from pathlib import Path
import numpy as np
import pandas as pd
from .audio_io import read_segment, load_16k_mono, probe
from . import mixing as M

ROOT = Path(__file__).resolve().parents[2]
SR = 16000
MACHINE_LABELS = ("Mechanical_fan", "Idling", "Hiss", "Drill")
BG_KINDS = ["babble", "speech", "music", "noise", "machine"]
BG_P = [0.25, 0.15, 0.20, 0.25, 0.15]


def load_assignment():
    return pd.read_csv(ROOT / "data/splits/split_assignment.csv", low_memory=False)


def tile_to(x, n):
    if len(x) >= n:
        return x[:n]
    reps = int(np.ceil(n / max(len(x), 1)))
    return np.tile(x, reps)[:n]


class BGPool:
    def __init__(self, split, asg=None):
        a = load_assignment() if asg is None else asg
        a = a[a.split == split]
        self.split = split
        self.speech = a[a.role == "speech_bg"]
        self.music = a[a.role == "music_bg"]
        nz = a[a.role == "noise_bg"]
        self.demand = nz[nz.corpus == "demand"]
        self.musan_noise = nz[nz.corpus == "musan"]
        self.iso_noise = nz[nz.corpus == "rirs_noises"]
        g = a[(a.corpus == "fsd50k") & (a.role == "general_negative")]
        self.machine = g[g.labels.apply(lambda s: any(l in str(s).split(",") for l in MACHINE_LABELS))]
        rir = a[a.role == "rir"]
        self.rir_real = rir[rir.original_split == "real_rirs_isotropic_noises"]
        self.rir_sim = rir[rir.original_split == "simulated_rirs"]

    def _seg(self, row, dur, rng):
        total = row.duration_s
        if total <= dur:
            x = read_segment(ROOT / row.path)
            return tile_to(x, int(dur * SR)).astype(np.float64)
        st = rng.uniform(0, total - dur)
        return tile_to(read_segment(ROOT / row.path, st, dur), int(dur * SR)).astype(np.float64)

    def _pick(self, df, rng, n=1):
        idx = rng.choice(len(df), size=n, replace=n > len(df))
        return [df.iloc[i] for i in idx]

    def speech_seg(self, dur, rng):
        r = self._pick(self.speech, rng)[0]
        return self._seg(r, dur, rng), r.path

    def babble(self, dur, rng, n_spk=None):
        n_spk = n_spk or int(rng.integers(3, 9))
        rows = self._pick(self.speech, rng, n_spk)
        y = np.zeros(int(dur * SR))
        for r in rows:
            s = self._seg(r, dur, rng)
            y += s / (np.std(s) + 1e-9) * 10 ** (rng.uniform(-4, 4) / 20)
        return y, "|".join(r.path for r in rows)

    def music_seg(self, dur, rng):
        r = self._pick(self.music, rng)[0]
        return self._seg(r, dur, rng), r.path

    def noise_seg(self, dur, rng):
        pools, w = [], []
        for p, wt in ((self.demand, .4), (self.musan_noise, .5), (self.iso_noise, .1)):
            if len(p):
                pools.append(p); w.append(wt)
        w = np.array(w) / sum(w)
        p = pools[int(rng.choice(len(pools), p=w))]
        r = self._pick(p, rng)[0]
        return self._seg(r, dur, rng), r.path

    def machine_seg(self, dur, rng):
        if len(self.machine) and rng.random() < 0.5:
            r = self._pick(self.machine, rng)[0]
            x = load_16k_mono(ROOT / r.path).astype(np.float64)
            return tile_to(x, int(dur * SR)), r.path
        return M.motor_noise(int(dur * SR), rng), "synthetic_motor"

    def roomtone(self, dur, rng):
        return M.room_tone(int(dur * SR), rng), "synthetic_roomtone"

    def sample(self, kind, dur, rng):
        """-> (wave float64 normalised to unit RMS, source string)"""
        fn = dict(babble=self.babble, speech=self.speech_seg, music=self.music_seg, noise=self.noise_seg,
                  machine=self.machine_seg, roomtone=self.roomtone)[kind]
        x, src = fn(dur, rng)
        return x / (np.sqrt(np.mean(x ** 2)) + 1e-9), src

    def random_rir(self, rng, kind="real"):
        df = self.rir_real if (kind == "real" and len(self.rir_real)) else self.rir_sim
        r = self._pick(df, rng)[0]
        return M.load_rir(ROOT / r.path), r.path

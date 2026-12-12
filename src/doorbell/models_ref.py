"""Trivial reference models to test the harness end-to-end. Model API:
    model.sr == 16000, model.hop_s, model.scores(wave: float32[N]) -> float[N // hop]
frame i covers a window ENDING at (i+1)*hop_s."""
import numpy as np


class RandomModel:
    sr = 16000
    hop_s = 0.1

    def __init__(self, seed=0):
        self.rng = np.random.default_rng(seed)

    def scores(self, wave):
        return self.rng.random(len(wave) // int(self.hop_s * self.sr)).astype(np.float32)


class BandEnergyModel:
    """Heuristic: narrow-band tonal peak in 400-5000 Hz that rises above the recent background level."""
    sr = 16000
    hop_s = 0.1

    def scores(self, wave):
        hop = int(self.hop_s * self.sr)
        nfr = len(wave) // hop
        if nfr == 0:
            return np.zeros(0, np.float32)
        nfft, sh = 1024, 320
        w = np.asarray(wave, np.float32)
        if len(w) < nfft:
            w = np.pad(w, (0, nfft - len(w)))
        idx = np.arange(0, len(w) - nfft + 1, sh)
        fr = np.lib.stride_tricks.sliding_window_view(w, nfft)[::sh] * np.hanning(nfft).astype(np.float32)
        P = np.abs(np.fft.rfft(fr, axis=1)) ** 2 + 1e-12
        f = np.fft.rfftfreq(nfft, 1 / self.sr)
        band = P[:, (f >= 400) & (f <= 5000)]
        tonal = 10 * np.log10(band.max(1) / band.mean(1))
        e = 10 * np.log10(band.sum(1))
        # onset: energy vs trailing 2 s median (100 stft frames)
        import pandas as pd
        med = pd.Series(e).rolling(101, min_periods=1).median().values
        f_j = 1 / (1 + np.exp(-(0.35 * (tonal - 9) + 0.2 * (e - med - 6))))
        ends = idx + nfft
        out = np.zeros(nfr, np.float32)
        for i in range(nfr):
            E = (i + 1) * hop
            hi = np.searchsorted(ends, E, side="right")
            lo = np.searchsorted(ends, E - int(0.5 * self.sr), side="right")
            out[i] = f_j[lo:hi].max() if hi > lo else 0.0
        return out


def get_model(name):
    if name == "random":
        return RandomModel()
    if name == "band_energy":
        return BandEnergyModel()
    raise KeyError(name)

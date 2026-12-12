"""Cheap near-duplicate fingerprint for doorbell clips (log-mel patch cross-correlation)."""
import numpy as np
import librosa
from scipy.signal import fftconvolve

HOP = 320  # 20 ms at 16 kHz
PATCH = 100  # 2 s


def logmel_floor(x, sr=16000, n_mels=64, floor_db=50.0):
    """Gain-invariant, floor-subtracted dB mel spectrogram (n_mels, T): quiet parts -> 0."""
    m = librosa.feature.melspectrogram(y=x, sr=sr, n_fft=1024, hop_length=HOP, n_mels=n_mels, fmin=50, fmax=7800, power=2.0)
    d = 10 * np.log10(m + 1e-10)
    d = np.maximum(d - (d.max() - floor_db), 0.0)
    return d.astype(np.float32)


def _best_patch(M, L):
    e = (M ** 2).sum(0)
    c = np.concatenate([[0], np.cumsum(e)])
    w = c[L:] - c[:-L]
    i = int(np.argmax(w))
    return M[:, i:i + L]


def _xcorr_max(P, M):
    """max over shifts of cosine(P, M[:, t:t+L])."""
    L = P.shape[1]
    if M.shape[1] < L:
        return 0.0
    num = fftconvolve(M, P[:, ::-1], mode="valid", axes=1).sum(0)
    e = (M ** 2).sum(0)
    c = np.concatenate([[0], np.cumsum(e)])
    pn = np.sqrt((P ** 2).sum()) + 1e-9
    wn = np.maximum(np.sqrt(np.maximum(c[L:] - c[:-L], 0.0)), 0.3 * pn)  # guard near-empty windows
    return float(min(1.0, (num / (wn * pn)).max()))


def similarity(A, B):
    """Symmetric similarity of two floor-subtracted mel arrays (max of both directions)."""
    L = min(PATCH, A.shape[1], B.shape[1])
    if L < 10:
        return 0.0
    return max(_xcorr_max(_best_patch(A, L), B), _xcorr_max(_best_patch(B, L), A))

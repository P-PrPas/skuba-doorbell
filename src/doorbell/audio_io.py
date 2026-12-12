"""Audio probing / loading helpers. Project standard: 16 kHz mono float32."""
import numpy as np
import soundfile as sf

TARGET_SR = 16000


def probe(path):
    """(duration_s, orig_sr, channels) without decoding."""
    i = sf.info(str(path))
    return i.frames / i.samplerate, i.samplerate, i.channels


def load_16k_mono(path, sr=TARGET_SR):
    import soxr
    x, orig = sf.read(str(path), dtype="float32", always_2d=True)
    x = x.mean(1)
    if orig != sr:
        x = soxr.resample(x, orig, sr).astype(np.float32)
    return x

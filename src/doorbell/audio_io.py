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


def read_segment(path, start_s=0.0, dur_s=None, sr=TARGET_SR):
    """Read [start_s, start_s+dur_s) of a file as 16 kHz mono float32 (seeks; no full decode)."""
    import soxr
    with sf.SoundFile(str(path)) as f:
        osr = f.samplerate
        start = int(round(start_s * osr))
        f.seek(min(start, f.frames))
        n = -1 if dur_s is None else int(round(dur_s * osr))
        x = f.read(n, dtype="float32", always_2d=True)
    x = x.mean(1)
    if osr != sr:
        x = soxr.resample(x, osr, sr).astype(np.float32)
    return x


def rms_db(x, eps=1e-10):
    return 10 * np.log10(np.mean(np.asarray(x, np.float64) ** 2) + eps)


def write_flac(path, x, sr=TARGET_SR):
    import os
    os.makedirs(os.path.dirname(str(path)), exist_ok=True)
    sf.write(str(path), np.clip(x, -1, 1), sr, format="FLAC", subtype="PCM_16")

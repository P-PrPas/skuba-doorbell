"""Mixing / augmentation primitives: SNR mixing, RIR convolution, cheap-mic chain, active-region detection, loudness."""
import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfilt, fftconvolve

SR = 16000
CONDITIONS = ["clean", "snr20", "snr10", "snr5", "snr0", "snr-5", "reverb", "cheapmic"]
CONDITIONS_V2 = CONDITIONS + ["speaker"]  # v2: + doorbell played through a small loudspeaker, then a real RIR, SNR U(0,15)
SPEAKER_SNR = (0.0, 15.0)
COND_SNR = {"clean": 40.0, "snr20": 20.0, "snr10": 10.0, "snr5": 5.0, "snr0": 0.0, "snr-5": -5.0, "reverb": 10.0, "cheapmic": 5.0}


def db(p, eps=1e-12):
    return 10 * np.log10(p + eps)


def rms_dbfs(x):
    return db(np.mean(np.asarray(x, np.float64) ** 2), 1e-12)


def frame_db(x, win=400, hop=160):
    """Per-frame power in dB (25 ms / 10 ms)."""
    x = np.asarray(x, np.float64)
    if len(x) < win:
        x = np.pad(x, (0, win - len(x)))
    c = np.concatenate([[0], np.cumsum(x ** 2)])
    idx = np.arange(0, len(x) - win + 1, hop)
    return db((c[idx + win] - c[idx]) / win), idx


def active_region(x, rel_db=-25.0, abs_db=-80.0, sr=SR):
    """(onset_s, offset_s) of frames within rel_db of the loudest frame (and above abs_db)."""
    fd, idx = frame_db(x)
    thr = max(fd.max() + rel_db, abs_db)
    a = np.where(fd >= thr)[0]
    if len(a) == 0:
        return 0.0, len(x) / sr
    return idx[a[0]] / sr, min((idx[a[-1]] + 400) / sr, len(x) / sr)


def crop_loudest(x, max_len, sr=SR):
    """Crop to <= max_len seconds keeping the loudest window."""
    n = int(max_len * sr)
    if len(x) <= n:
        return x
    c = np.concatenate([[0], np.cumsum(np.asarray(x, np.float64) ** 2)])
    w = c[n:] - c[:-n]
    i = int(np.argmax(w))
    return x[i:i + n]


def region_power(x, onset_s, offset_s, sr=SR):
    i0, i1 = int(onset_s * sr), max(int(offset_s * sr), int(onset_s * sr) + 1)
    return float(np.mean(np.asarray(x[i0:i1], np.float64) ** 2)) + 1e-14


def scale_bg_for_snr(sig, bg, onset_s, offset_s, snr_db):
    """Gain to apply to bg so that power(sig over region)/power(bg over region) = snr_db."""
    ps, pb = region_power(sig, onset_s, offset_s), region_power(bg, onset_s, offset_s)
    pb = max(pb, 0.01 * float(np.mean(np.asarray(bg, np.float64) ** 2)))  # floor: bg silent in region -> -20 dB re clip power
    return np.sqrt(ps / (pb * 10 ** (snr_db / 10)))


def measured_snr(sig, bg, onset_s, offset_s):
    return db(region_power(sig, onset_s, offset_s)) - db(region_power(bg, onset_s, offset_s))


def place(x, total_len, rng, margin=0.0, sr=SR):
    """Place x at a random offset inside a zero buffer of total_len samples -> (buffer, start_sample)."""
    n = int(total_len * sr)
    x = x[:n]
    start = int(rng.integers(int(margin * sr), max(int(margin * sr) + 1, n - len(x) - int(margin * sr) + 1)))
    out = np.zeros(n, np.float64)
    out[start:start + len(x)] = x
    return out, start


def load_rir(path, sr=SR, max_len=1.5):
    """Channel 0 of a RIR file, starting at the direct-path peak, energy-normalised."""
    import soxr
    h, osr = sf.read(str(path), dtype="float64", always_2d=True)
    h = h[:, 0]
    if osr != sr:
        h = soxr.resample(h, osr, sr)
    p = int(np.argmax(np.abs(h)))
    h = h[max(p - 8, 0): max(p - 8, 0) + int(max_len * sr)]
    return h / (np.sqrt(np.sum(h ** 2)) + 1e-12)


def apply_rir(x, h, keep_len=None):
    y = fftconvolve(x, h)
    return y[: (keep_len or len(x))]


def cheap_mic(x, rng, sr=SR):
    """Band-limit (~200-5000 Hz), random spectral tilt, mild compression/clipping. Returns (y, params)."""
    lo, hi = rng.uniform(150, 350), rng.uniform(3500, 6000)
    sos = butter(2, [lo, hi], "band", fs=sr, output="sos")
    y = sosfilt(sos, x)
    tilt = rng.uniform(-6, 6)  # dB / octave around 1 kHz
    X = np.fft.rfft(y)
    f = np.maximum(np.fft.rfftfreq(len(y), 1 / sr), 50.0)
    g = np.clip(tilt * np.log2(f / 1000.0), -15, 15)
    y = np.fft.irfft(X * 10 ** (g / 20), len(y))
    drive = rng.uniform(1.5, 4.0)
    r0 = np.sqrt(np.mean(y ** 2)) + 1e-12
    pk = np.abs(y).max() + 1e-12
    y = np.tanh(drive * y / pk) / np.tanh(drive)  # soft clip / compression
    y = y * (r0 / (np.sqrt(np.mean(y ** 2)) + 1e-12))
    return y, dict(lo=float(lo), hi=float(hi), tilt=float(tilt), drive=float(drive))


def _peaking(x, f0, q, gain_db, sr=SR):
    """RBJ peaking biquad."""
    from scipy.signal import sosfilt as _sf
    A = 10 ** (gain_db / 40); w0 = 2 * np.pi * f0 / sr; al = np.sin(w0) / (2 * q); c = np.cos(w0)
    b = np.array([1 + al * A, -2 * c, 1 - al * A]); a = np.array([1 + al / A, -2 * c, 1 - al / A])
    return _sf(np.concatenate([b / a[0], a / a[0]])[None], x)


def loudspeaker(x, rng, sr=SR):
    """Small loudspeaker: high-pass ~200-300 Hz, low-pass ~6.5-7.8 kHz (16 kHz Nyquist = 8 kHz), 2-3 random resonant peaks
    (+5..+12 dB, Q 3..8, 400-4000 Hz), mild soft clipping / compression. Returns (y, params)."""
    hp, lp = rng.uniform(200, 300), rng.uniform(6500, 7800)
    y = sosfilt(butter(2, hp, "high", fs=sr, output="sos"), x)
    y = sosfilt(butter(2, lp, "low", fs=sr, output="sos"), y)
    pk = []
    for _ in range(int(rng.integers(2, 4))):
        f0, q, g = float(np.exp(rng.uniform(np.log(400), np.log(4000)))), rng.uniform(3, 8), rng.uniform(5, 12)
        y = _peaking(y, f0, q, g, sr); pk.append((f0, q, g))
    drive = rng.uniform(1.2, 2.5)
    r0 = np.sqrt(np.mean(y ** 2)) + 1e-12
    p = np.abs(y).max() + 1e-12
    y = np.tanh(drive * y / p) / np.tanh(drive)
    y = y * (r0 / (np.sqrt(np.mean(y ** 2)) + 1e-12))
    return y, dict(hp=float(hp), lp=float(lp), peaks=pk, drive=float(drive))


def set_loudness(x, target_dbfs, peak_limit=0.98):
    x = np.asarray(x, np.float64)
    g = 10 ** ((target_dbfs - rms_dbfs(x)) / 20)
    y = x * g
    pk = np.abs(y).max()
    if pk > peak_limit:
        y = y * (peak_limit / pk)
    return y


# ---- procedural noises (room tone, fan/motor hum)
def pink_noise(n, rng):
    X = np.fft.rfft(rng.normal(size=n))
    f = np.maximum(np.arange(len(X)), 1)
    y = np.fft.irfft(X / np.sqrt(f), n)
    return y / (np.std(y) + 1e-12)


def room_tone(n, rng, sr=SR):
    y = pink_noise(n, rng)
    sos = butter(2, rng.uniform(1500, 5000), "low", fs=sr, output="sos")
    y = sosfilt(sos, y)
    if rng.random() < 0.4:  # mains hum
        t = np.arange(n) / sr
        y = y + rng.uniform(0.05, 0.3) * np.sin(2 * np.pi * rng.choice([50, 60]) * t) * np.std(y)
    return y / (np.std(y) + 1e-12)


def motor_noise(n, rng, sr=SR):
    """Fan/motor-like: broadband filtered noise + slowly wobbling harmonic hum."""
    t = np.arange(n) / sr
    f0 = rng.uniform(60, 300)
    wob = 1 + 0.01 * np.sin(2 * np.pi * rng.uniform(0.1, 1.0) * t + rng.uniform(0, 6))
    ph = 2 * np.pi * np.cumsum(f0 * wob) / sr
    y = sum(rng.uniform(0.2, 1) / h * np.sin(h * ph + rng.uniform(0, 6)) for h in range(1, int(rng.integers(4, 12))))
    nz = pink_noise(n, rng)
    sos = butter(2, rng.uniform(800, 4000), "low", fs=sr, output="sos")
    nz = sosfilt(sos, nz)
    y = y / (np.std(y) + 1e-12) * rng.uniform(0.2, 1.0) + nz / (np.std(nz) + 1e-12)
    return y / (np.std(y) + 1e-12)
